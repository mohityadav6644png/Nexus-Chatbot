"""
test_chat_endpoints.py — NEXUS AI Chat & LLM Endpoints Comprehensive Test Suite

Tests:
  1. GET /health — Service health check
  2. PATCH /chats/{chat_id} — Rename chat (success, blank title, 404, cross-user forbidden)
  3. PATCH /chats/{chat_id}/messages/{message_id} — Edit message (success, empty content, 404, cross-user forbidden)
  4. POST /chats/{chat_id}/messages/{message_id}/regenerate — Regenerate AI reply (OpenRouter mocked)
  5. DELETE /chats/{chat_id}/messages/{message_id} — Delete individual message (success, 404, cross-user forbidden)
  6. GET /chats/search?q=... — Search conversations and message content
  7. POST & DELETE /chats/{chat_id}/share — Share conversation and revoke share link
  8. GET /chats/shared/{share_id} — Public shared view
  9. LLM Service error modes: timeouts, 502 bad gateway, malformed LLM responses
  10. JWT auth, expired tokens, and cross-user isolation
"""

import asyncio
import os
import sys
import uuid
from datetime import datetime, timezone
from unittest.mock import patch, AsyncMock
import pytest
from bson import ObjectId
from fastapi.testclient import TestClient

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import database
from main import app

client = TestClient(app)


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def create_verified_user(email_prefix: str, name: str = "Test User") -> tuple[str, str]:
    """Helper to create and log in a verified user, returns (user_id, token)."""
    email = f"{email_prefix}_{uuid.uuid4().hex[:8]}@example.com"
    pwd = "SecurePassword123!"

    reg = client.post("/user/register", json={"name": name, "email": email, "password": pwd})
    assert reg.status_code == 201, f"Failed to register user: {reg.text}"
    user_id = reg.json()["id"]

    # Directly verify in db via fresh collection
    from motor.motor_asyncio import AsyncIOMotorClient
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        fresh_cli = AsyncIOMotorClient(database.MONGODB_URL)
        from conftest import TEST_DB_NAME
        loop.run_until_complete(fresh_cli[TEST_DB_NAME]["users"].update_one(
            {"email": email.lower()},
            {"$set": {"is_email_verified": True}}
        ))
        fresh_cli.close()
    finally:
        loop.close()

    login = client.post("/user/login", json={"email": email, "password": pwd})
    assert login.status_code == 200, f"Failed to login user: {login.text}"
    token = login.json()["access_token"]
    return user_id, token


# ===========================================================================
# 1. Health Check Suite (GET /health and GET /)
# ===========================================================================
class TestHealthCheck:
    def test_health_check_endpoint(self):
        """Tests GET /health returns status healthy."""
        res = client.get("/health")
        assert res.status_code == 200
        data = res.json()
        assert data.get("status") == "healthy"
        assert "timestamp" in data
        assert data.get("service") == "NEXUS AI Chat Backend"

    def test_root_health_check(self):
        """Tests GET / returns 200 and docs link."""
        res = client.get("/")
        assert res.status_code == 200
        data = res.json()
        assert data.get("status") == "healthy"
        assert "docs_url" in data


# ===========================================================================
# 2. Chat Session Management & Rename (PATCH /chats/{chat_id})
# ===========================================================================
class TestChatRename:
    def test_rename_chat_success(self):
        user_id, token = create_verified_user("rename_ok")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        chat_id = chat["chat_id"]

        res = client.patch(
            f"/chats/{chat_id}",
            json={"title": "Updated Strategy Chat"},
            headers=auth_headers(token)
        )
        assert res.status_code == 200
        data = res.json()
        assert data["chat_id"] == chat_id
        assert data["title"] == "Updated Strategy Chat"

    def test_rename_chat_blank_title_rejected(self):
        user_id, token = create_verified_user("rename_blank")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        res = client.patch(
            f"/chats/{chat['chat_id']}",
            json={"title": "   "},
            headers=auth_headers(token)
        )
        assert res.status_code in [400, 422]

    def test_rename_nonexistent_chat_returns_404(self):
        fake_id = str(ObjectId())
        res = client.patch(f"/chats/{fake_id}", json={"title": "Ghost Chat"})
        assert res.status_code == 404

    def test_cross_user_rename_forbidden(self):
        user_a, token_a = create_verified_user("rename_a")
        user_b, token_b = create_verified_user("rename_b")

        chat_a = client.post("/chats/new", json={"user_id": user_a}, headers=auth_headers(token_a)).json()

        # User B attempts to rename User A's chat
        res = client.patch(
            f"/chats/{chat_a['chat_id']}",
            json={"title": "Hacked Title"},
            headers=auth_headers(token_b)
        )
        assert res.status_code == 403
        assert "do not have permission" in res.json()["detail"]


# ===========================================================================
# 3. Message Operations (Edit, Regenerate, Delete)
# ===========================================================================
class TestMessageOperations:
    def test_edit_message_success(self):
        user_id, token = create_verified_user("msg_edit")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        chat_id = chat["chat_id"]

        with patch("services.llm_service.llm_service.call_openrouter", new_callable=AsyncMock) as mock_llm:
            mock_llm.return_value = "AI greeting"
            client.post(
                "/chats/send",
                json={"chat_id": chat_id, "user_id": user_id, "message": "Initial text"},
                headers=auth_headers(token)
            )

        msgs = client.get(f"/chats/{chat_id}/messages", headers=auth_headers(token)).json()
        user_msg = msgs[0]

        # Edit message
        edit_res = client.patch(
            f"/chats/{chat_id}/messages/{user_msg['id']}",
            json={"content": "Edited text content"},
            headers=auth_headers(token)
        )
        assert edit_res.status_code == 200
        assert edit_res.json()["content"] == "Edited text content"

    def test_edit_message_empty_content_rejected(self):
        user_id, token = create_verified_user("msg_edit_err")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        chat_id = chat["chat_id"]

        res = client.patch(
            f"/chats/{chat_id}/messages/{str(ObjectId())}",
            json={"content": "   "},
            headers=auth_headers(token)
        )
        assert res.status_code in [400, 422]

    def test_edit_nonexistent_message_returns_404(self):
        user_id, token = create_verified_user("msg_edit_404")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        res = client.patch(
            f"/chats/{chat['chat_id']}/messages/{str(ObjectId())}",
            json={"content": "Valid content"},
            headers=auth_headers(token)
        )
        assert res.status_code == 404

    def test_regenerate_ai_reply_success(self):
        user_id, token = create_verified_user("regen_ok")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        chat_id = chat["chat_id"]

        with patch("services.llm_service.llm_service.call_openrouter", new_callable=AsyncMock) as mock_llm:
            mock_llm.return_value = "First reply"
            client.post(
                "/chats/send",
                json={"chat_id": chat_id, "user_id": user_id, "message": "Tell me a joke"},
                headers=auth_headers(token)
            )

            # Get assistant message ID
            msgs = client.get(f"/chats/{chat_id}/messages", headers=auth_headers(token)).json()
            ai_msg = [m for m in msgs if m["role"] == "assistant"][0]

            # Mock new regenerated response
            mock_llm.return_value = "Regenerated joke: Why did the neural network cross the road?"
            regen_res = client.post(
                f"/chats/{chat_id}/messages/{ai_msg['id']}/regenerate",
                headers=auth_headers(token)
            )
            assert regen_res.status_code == 200
            data = regen_res.json()
            assert "Regenerated joke" in data["reply"]
            assert data["role"] == "assistant"

    def test_regenerate_nonexistent_message_returns_404(self):
        user_id, token = create_verified_user("regen_404")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        res = client.post(
            f"/chats/{chat['chat_id']}/messages/{str(ObjectId())}/regenerate",
            headers=auth_headers(token)
        )
        assert res.status_code == 404

    def test_delete_individual_message_success(self):
        user_id, token = create_verified_user("del_msg")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        chat_id = chat["chat_id"]

        with patch("services.llm_service.llm_service.call_openrouter", new_callable=AsyncMock) as mock_llm:
            mock_llm.return_value = "AI answer"
            client.post(
                "/chats/send",
                json={"chat_id": chat_id, "user_id": user_id, "message": "Test message to delete"},
                headers=auth_headers(token)
            )

        msgs = client.get(f"/chats/{chat_id}/messages", headers=auth_headers(token)).json()
        target_id = msgs[0]["id"]

        del_res = client.delete(
            f"/chats/{chat_id}/messages/{target_id}",
            headers=auth_headers(token)
        )
        assert del_res.status_code == 200
        assert del_res.json()["success"] is True

        # Verify message no longer appears in history
        msgs_after = client.get(f"/chats/{chat_id}/messages", headers=auth_headers(token)).json()
        msg_ids = [m["id"] for m in msgs_after]
        assert target_id not in msg_ids

    def test_delete_nonexistent_message_returns_404(self):
        user_id, token = create_verified_user("del_msg_404")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        res = client.delete(
            f"/chats/{chat['chat_id']}/messages/{str(ObjectId())}",
            headers=auth_headers(token)
        )
        assert res.status_code == 404


# ===========================================================================
# 4. Search Conversations (GET /chats/search?q=...)
# ===========================================================================
class TestSearchConversations:
    def test_search_by_query_finds_title_and_message(self):
        user_id, token = create_verified_user("search_user")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        chat_id = chat["chat_id"]

        # Rename chat to match specific title
        client.patch(
            f"/chats/{chat_id}",
            json={"title": "Quantum Algorithm Research"},
            headers=auth_headers(token)
        )

        # Send a message with unique content
        with patch("services.llm_service.llm_service.call_openrouter", new_callable=AsyncMock) as mock_llm:
            mock_llm.return_value = "Superposition enables parallel compute states."
            client.post(
                "/chats/send",
                json={"chat_id": chat_id, "user_id": user_id, "message": "Explain Shor algorithm speedup"},
                headers=auth_headers(token)
            )

        # Search for title match
        s1 = client.get("/chats/search?q=Quantum", headers=auth_headers(token))
        assert s1.status_code == 200
        data1 = s1.json()
        assert data1["count"] >= 1
        assert any("Quantum" in item["title"] for item in data1["results"])

        # Search for message content match
        s2 = client.get("/chats/search?q=Superposition", headers=auth_headers(token))
        assert s2.status_code == 200
        data2 = s2.json()
        assert data2["count"] >= 1
        assert any("Superposition" in (item.get("content") or "") for item in data2["results"])

    def test_search_empty_query_returns_empty_results(self):
        res = client.get("/chats/search?q=  ")
        assert res.status_code == 200
        assert res.json()["count"] == 0
        assert res.json()["results"] == []


# ===========================================================================
# 5. Share Conversation & Revoke Link (POST & DELETE /chats/{chat_id}/share)
# ===========================================================================
class TestShareAndRevoke:
    def test_share_and_revoke_link(self):
        user_id, token = create_verified_user("share_revoke")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        chat_id = chat["chat_id"]

        # 1. Share conversation
        share_res = client.post(f"/chats/{chat_id}/share", headers=auth_headers(token))
        assert share_res.status_code == 201
        share_data = share_res.json()
        share_id = share_data["share_id"]

        # 2. View public link
        view_res = client.get(f"/chats/shared/{share_id}")
        assert view_res.status_code == 200
        assert view_res.json()["share_id"] == share_id

        # 3. Revoke share link
        revoke_res = client.delete(f"/chats/{chat_id}/share", headers=auth_headers(token))
        assert revoke_res.status_code == 200
        assert revoke_res.json()["success"] is True

        # 4. View again -> 404 expired/not found
        expired_view = client.get(f"/chats/shared/{share_id}")
        assert expired_view.status_code == 404

    def test_revoke_nonexistent_share_returns_404(self):
        user_id, token = create_verified_user("revoke_404")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        res = client.delete(f"/chats/{chat['chat_id']}/share", headers=auth_headers(token))
        assert res.status_code == 404
        assert "No active share link found" in res.json()["detail"]

    def test_cross_user_revoke_forbidden(self):
        user_a, token_a = create_verified_user("rev_a")
        user_b, token_b = create_verified_user("rev_b")

        chat_a = client.post("/chats/new", json={"user_id": user_a}, headers=auth_headers(token_a)).json()
        client.post(f"/chats/{chat_a['chat_id']}/share", headers=auth_headers(token_a))

        # User B attempts to revoke User A's share link
        res = client.delete(f"/chats/{chat_a['chat_id']}/share", headers=auth_headers(token_b))
        assert res.status_code == 403


# ===========================================================================
# 6. LLM Service Error Modes & Context Window
# ===========================================================================
class TestOpenRouterIntegration:
    def test_openrouter_network_timeout(self):
        from fastapi import HTTPException
        user_id, token = create_verified_user("llm_timeout")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()

        with patch("services.llm_service.llm_service.call_openrouter", new_callable=AsyncMock) as mock_llm:
            mock_llm.side_effect = HTTPException(status_code=502, detail="Network error connecting to OpenRouter API: ReadTimeout")
            res = client.post(
                "/chats/send",
                json={"chat_id": chat["chat_id"], "user_id": user_id, "message": "Hello"},
                headers=auth_headers(token)
            )
            assert res.status_code == 502
            assert "Network error" in res.json()["detail"] or "OpenRouter" in res.json()["detail"]

    def test_openrouter_provider_502_error(self):
        from fastapi import HTTPException
        user_id, token = create_verified_user("llm_502")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()

        with patch("services.llm_service.llm_service.call_openrouter", new_callable=AsyncMock) as mock_llm:
            mock_llm.side_effect = HTTPException(status_code=502, detail="OpenRouter API Error: Provider unavailable")
            res = client.post(
                "/chats/send",
                json={"chat_id": chat["chat_id"], "user_id": user_id, "message": "Hello"},
                headers=auth_headers(token)
            )
            assert res.status_code == 502
            assert "Provider unavailable" in res.json()["detail"]

    def test_openrouter_malformed_response(self):
        from services.llm_service import llm_service
        from fastapi import HTTPException

        async def _test_malformed():
            mock_resp = AsyncMock()
            mock_resp.status_code = 200
            mock_resp.json.return_value = {"malformed": "no_choices"}

            with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
                mock_post.return_value = mock_resp
                with pytest.raises(HTTPException) as exc_info:
                    await llm_service.call_openrouter(
                        messages=[{"role": "user", "content": "test"}],
                        api_key_override="test_key"
                    )
                assert exc_info.value.status_code == 502
                assert "Invalid or unexpected response structure" in exc_info.value.detail

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(_test_malformed())
        finally:
            loop.close()

    def test_context_window_strictly_last_10_messages(self):
        user_id, token = create_verified_user("ctx_window")
        chat = client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token)).json()
        chat_id = chat["chat_id"]

        captured_messages = []

        async def fake_call_openrouter(messages, **kwargs):
            captured_messages.append(list(messages))
            return "OK"

        with patch("services.llm_service.llm_service.call_openrouter", side_effect=fake_call_openrouter):
            for i in range(7):
                client.post(
                    "/chats/send",
                    json={"chat_id": chat_id, "user_id": user_id, "message": f"Message {i}"},
                    headers=auth_headers(token)
                )

        assert len(captured_messages) == 7
        assert len(captured_messages[-1]) <= 10


# ===========================================================================
# 7. JWT Authentication & Cross-User Security
# ===========================================================================
class TestAuthSecurity:
    def test_invalid_bearer_token_rejected(self):
        res = client.get("/chats/some_user", headers={"Authorization": "Bearer invalid.token.value"})
        assert res.status_code == 401

    def test_expired_jwt_token_rejected(self):
        import jwt
        from datetime import timedelta
        expired_payload = {
            "sub": str(ObjectId()),
            "email": "fake@example.com",
            "exp": datetime.now(timezone.utc) - timedelta(hours=1)
        }
        expired_token = jwt.encode(expired_payload, "my_secret_key_12345_32_bytes_super_secure_key!!", algorithm="HS256")
        res = client.get(f"/chats/{str(ObjectId())}", headers={"Authorization": f"Bearer {expired_token}"})
        assert res.status_code == 401

    def test_user_id_invalid_format_rejected(self):
        """Passing garbage string to /chats/{user_id} returns 400 Bad Request."""
        res = client.get("/chats/invalid_random_string_123")
        assert res.status_code == 400
        assert "Invalid user ID format" in res.json()["detail"]

    def test_user_id_nonexistent_returns_404(self):
        """Passing non-existent valid ObjectId to /chats/{user_id} returns 404 Not Found."""
        fake_id = str(ObjectId())
        res = client.get(f"/chats/{fake_id}")
        assert res.status_code == 404
        assert "User not found" in res.json()["detail"]

    def test_cross_user_get_chats_forbidden(self):
        """User A attempting to fetch User B's chats returns 403 Forbidden."""
        user_a, token_a = create_verified_user("get_a")
        user_b, token_b = create_verified_user("get_b")

        res = client.get(f"/chats/{user_b}", headers=auth_headers(token_a))
        assert res.status_code == 403
        assert "do not have permission" in res.json()["detail"]



# ===========================================================================
# 11. Chat History Pagination (GET /chats/{user_id}?limit=...&skip=...)
# ===========================================================================
class TestChatPagination:
    def test_default_fetch_returns_all_chats(self):
        user_id, token = create_verified_user("page_all")
        for i in range(4):
            client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token))
        res = client.get(f"/chats/{user_id}", headers=auth_headers(token))
        assert res.status_code == 200
        assert len(res.json()) == 4

    def test_limit_parameter(self):
        user_id, token = create_verified_user("page_limit")
        for i in range(4):
            client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token))
        res = client.get(f"/chats/{user_id}?limit=2", headers=auth_headers(token))
        assert res.status_code == 200
        assert len(res.json()) == 2

    def test_skip_parameter(self):
        user_id, token = create_verified_user("page_skip")
        for i in range(4):
            client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token))
        all_res = client.get(f"/chats/{user_id}", headers=auth_headers(token)).json()
        skip_res = client.get(f"/chats/{user_id}?skip=2", headers=auth_headers(token)).json()
        assert len(skip_res) == 2
        assert skip_res[0]["chat_id"] == all_res[2]["chat_id"]

    def test_limit_and_skip_combined(self):
        user_id, token = create_verified_user("page_both")
        for i in range(5):
            client.post("/chats/new", json={"user_id": user_id}, headers=auth_headers(token))
        all_res = client.get(f"/chats/{user_id}", headers=auth_headers(token)).json()
        page2 = client.get(f"/chats/{user_id}?limit=2&skip=2", headers=auth_headers(token)).json()
        assert len(page2) == 2
        assert page2[0]["chat_id"] == all_res[2]["chat_id"]
        assert page2[1]["chat_id"] == all_res[3]["chat_id"]

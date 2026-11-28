"""
test_draft_endpoints.py — Comprehensive Unit & Integration Tests for Persistent Draft Feature

Tests cover:
1. PUT /drafts/{chat_id} — Create new persistent draft
2. GET /drafts/{chat_id} — Retrieve persistent draft
3. PUT /drafts/{chat_id} — Update existing persistent draft
4. DELETE /drafts/{chat_id} — Delete persistent draft
5. GET /drafts/{chat_id} — Returns 404 after deletion or when nonexistent
6. User Isolation — User A cannot view, modify, or delete User B's draft
7. Authentication — Unauthenticated requests return 401
8. Temporary / New Chat identifier — Supports chat_id="new" for unsaved conversations
9. Empty Draft Text — Clears draft from database
10. GET /drafts — Retrieve all drafts for authenticated user
"""

import os
import sys
import uuid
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
    import asyncio
    from motor.motor_asyncio import AsyncIOMotorClient
    from conftest import TEST_DB_NAME

    email = f"{email_prefix}_{uuid.uuid4().hex[:8]}@example.com"
    pwd = "SecurePassword123!"

    reg = client.post("/user/register", json={"name": name, "email": email, "password": pwd})
    assert reg.status_code == 201, f"Failed to register user: {reg.text}"
    user_id = reg.json()["id"]

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        fresh_cli = AsyncIOMotorClient(database.MONGODB_URL)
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


class TestDraftCRUD:
    def test_put_and_get_draft_success(self):
        user_id, token = create_verified_user("draft_crud")
        chat_id = f"chat_{uuid.uuid4().hex[:8]}"
        draft_text = "Hello AI, this is my unsent message draft."

        # 1. PUT draft
        put_res = client.put(
            f"/drafts/{chat_id}",
            json={"draft_text": draft_text},
            headers=auth_headers(token)
        )
        assert put_res.status_code == 200, f"PUT draft failed: {put_res.text}"
        data = put_res.json()
        assert data["user_id"] == user_id
        assert data["chat_id"] == chat_id
        assert data["draft_text"] == draft_text
        assert "updated_at" in data

        # 2. GET draft
        get_res = client.get(f"/drafts/{chat_id}", headers=auth_headers(token))
        assert get_res.status_code == 200, f"GET draft failed: {get_res.text}"
        get_data = get_res.json()
        assert get_data["user_id"] == user_id
        assert get_data["chat_id"] == chat_id
        assert get_data["draft_text"] == draft_text

    def test_update_existing_draft(self):
        user_id, token = create_verified_user("draft_update")
        chat_id = f"chat_{uuid.uuid4().hex[:8]}"

        # Initial draft
        client.put(f"/drafts/{chat_id}", json={"draft_text": "Draft v1"}, headers=auth_headers(token))

        # Updated draft
        updated_text = "Draft v2 - modified text"
        put_res = client.put(f"/drafts/{chat_id}", json={"draft_text": updated_text}, headers=auth_headers(token))
        assert put_res.status_code == 200
        assert put_res.json()["draft_text"] == updated_text

        # Verify GET returns v2
        get_res = client.get(f"/drafts/{chat_id}", headers=auth_headers(token))
        assert get_res.status_code == 200
        assert get_res.json()["draft_text"] == updated_text

    def test_delete_draft_success(self):
        user_id, token = create_verified_user("draft_del")
        chat_id = f"chat_{uuid.uuid4().hex[:8]}"

        # Save draft
        client.put(f"/drafts/{chat_id}", json={"draft_text": "To be deleted"}, headers=auth_headers(token))

        # Delete draft
        del_res = client.delete(f"/drafts/{chat_id}", headers=auth_headers(token))
        assert del_res.status_code == 200
        del_data = del_res.json()
        assert del_data["success"] is True
        assert del_data["chat_id"] == chat_id

        # Verify subsequent GET returns 404
        get_res = client.get(f"/drafts/{chat_id}", headers=auth_headers(token))
        assert get_res.status_code == 404

    def test_delete_nonexistent_draft_is_idempotent(self):
        _, token = create_verified_user("draft_del_idem")
        chat_id = f"nonexistent_{uuid.uuid4().hex[:8]}"

        del_res = client.delete(f"/drafts/{chat_id}", headers=auth_headers(token))
        assert del_res.status_code == 200
        assert del_res.json()["success"] is True

    def test_get_nonexistent_draft_returns_404(self):
        _, token = create_verified_user("draft_404")
        get_res = client.get("/drafts/missing_chat_12345", headers=auth_headers(token))
        assert get_res.status_code == 404


class TestDraftTemporaryIdentifier:
    def test_new_chat_temporary_identifier(self):
        """Verify that temporary identifier 'new' works for unsaved chat drafts."""
        user_id, token = create_verified_user("draft_new_chat")
        draft_text = "Draft for a brand new conversation before creation"

        put_res = client.put("/drafts/new", json={"draft_text": draft_text}, headers=auth_headers(token))
        assert put_res.status_code == 200
        assert put_res.json()["chat_id"] == "new"
        assert put_res.json()["draft_text"] == draft_text

        get_res = client.get("/drafts/new", headers=auth_headers(token))
        assert get_res.status_code == 200
        assert get_res.json()["draft_text"] == draft_text

        del_res = client.delete("/drafts/new", headers=auth_headers(token))
        assert del_res.status_code == 200

    def test_empty_draft_text_cleans_up(self):
        """Saving empty text removes the draft document from database."""
        _, token = create_verified_user("draft_empty")
        chat_id = f"chat_{uuid.uuid4().hex[:8]}"

        # Save non-empty
        client.put(f"/drafts/{chat_id}", json={"draft_text": "Non-empty"}, headers=auth_headers(token))

        # Save empty
        put_empty = client.put(f"/drafts/{chat_id}", json={"draft_text": ""}, headers=auth_headers(token))
        assert put_empty.status_code == 200
        assert put_empty.json()["draft_text"] == ""

        # GET returns 404 because it was cleaned up
        get_res = client.get(f"/drafts/{chat_id}", headers=auth_headers(token))
        assert get_res.status_code == 404


class TestDraftUserIsolation:
    def test_user_cannot_access_other_users_draft(self):
        """Ensure User B cannot read or delete User A's draft."""
        user_a_id, token_a = create_verified_user("user_a")
        user_b_id, token_b = create_verified_user("user_b")
        chat_id = f"shared_conv_{uuid.uuid4().hex[:8]}"

        # User A saves draft
        client.put(
            f"/drafts/{chat_id}",
            json={"draft_text": "Top Secret User A Draft"},
            headers=auth_headers(token_a)
        )

        # User B tries to GET the same chat_id draft -> 404 (not accessible to User B)
        get_b = client.get(f"/drafts/{chat_id}", headers=auth_headers(token_b))
        assert get_b.status_code == 404

        # User B tries to DELETE the same chat_id -> User A's draft remains intact!
        client.delete(f"/drafts/{chat_id}", headers=auth_headers(token_b))

        # User A still has their draft intact
        get_a = client.get(f"/drafts/{chat_id}", headers=auth_headers(token_a))
        assert get_a.status_code == 200
        assert get_a.json()["draft_text"] == "Top Secret User A Draft"

    def test_user_cannot_overwrite_other_users_draft(self):
        """User B writing to same chat_id creates User B's own draft, does not overwrite User A's."""
        user_a_id, token_a = create_verified_user("iso_a")
        user_b_id, token_b = create_verified_user("iso_b")
        chat_id = "new"  # common identifier

        client.put(f"/drafts/{chat_id}", json={"draft_text": "User A Draft for new chat"}, headers=auth_headers(token_a))
        client.put(f"/drafts/{chat_id}", json={"draft_text": "User B Draft for new chat"}, headers=auth_headers(token_b))

        res_a = client.get(f"/drafts/{chat_id}", headers=auth_headers(token_a))
        assert res_a.json()["draft_text"] == "User A Draft for new chat"

        res_b = client.get(f"/drafts/{chat_id}", headers=auth_headers(token_b))
        assert res_b.json()["draft_text"] == "User B Draft for new chat"


class TestDraftAuthentication:
    def test_unauthenticated_requests_rejected(self):
        chat_id = "test_chat_auth"
        # No token
        assert client.put(f"/drafts/{chat_id}", json={"draft_text": "test"}).status_code in (401, 403)
        assert client.get(f"/drafts/{chat_id}").status_code in (401, 403)
        assert client.delete(f"/drafts/{chat_id}").status_code in (401, 403)
        assert client.get("/drafts").status_code in (401, 403)

        # Invalid token
        bad_headers = {"Authorization": "Bearer invalid.fake.token"}
        assert client.put(f"/drafts/{chat_id}", json={"draft_text": "test"}, headers=bad_headers).status_code in (401, 403)
        assert client.get(f"/drafts/{chat_id}", headers=bad_headers).status_code in (401, 403)
        assert client.delete(f"/drafts/{chat_id}", headers=bad_headers).status_code in (401, 403)


class TestGetAllDrafts:
    def test_get_all_drafts_for_user(self):
        user_id, token = create_verified_user("all_drafts")
        cid1 = f"c1_{uuid.uuid4().hex[:6]}"
        cid2 = f"c2_{uuid.uuid4().hex[:6]}"

        client.put(f"/drafts/{cid1}", json={"draft_text": "Draft 1"}, headers=auth_headers(token))
        client.put(f"/drafts/{cid2}", json={"draft_text": "Draft 2"}, headers=auth_headers(token))

        res = client.get("/drafts", headers=auth_headers(token))
        assert res.status_code == 200
        drafts = res.json()
        assert len(drafts) >= 2
        chat_ids = [d["chat_id"] for d in drafts]
        assert cid1 in chat_ids
        assert cid2 in chat_ids


class TestMultiChatDraftIsolation:
    def test_multi_chat_drafts_remain_strictly_isolated(self):
        """
        Verify that an authenticated user's drafts in Chat A, Chat B, and 'new'
        are strictly isolated from each other and never overwrite or leak.
        """
        user_id, token = create_verified_user("multi_chat_iso")
        headers = auth_headers(token)

        cid_a = f"conv_a_{uuid.uuid4().hex[:8]}"
        cid_b = f"conv_b_{uuid.uuid4().hex[:8]}"
        cid_new = "new"

        draft_a_text = "Incomplete draft specifically for Conversation A"
        draft_b_text = "Half-written thought specifically for Conversation B"
        draft_new_text = "Unsent draft for brand new chat before creation"

        # 1. Save draft for Chat A
        put_a = client.put(f"/drafts/{cid_a}", json={"draft_text": draft_a_text}, headers=headers)
        assert put_a.status_code == 200

        # Chat B and new should have NO draft yet
        assert client.get(f"/drafts/{cid_b}", headers=headers).status_code == 404
        assert client.get(f"/drafts/{cid_new}", headers=headers).status_code == 404

        # 2. Save draft for Chat B
        put_b = client.put(f"/drafts/{cid_b}", json={"draft_text": draft_b_text}, headers=headers)
        assert put_b.status_code == 200

        # Chat A draft must still be exactly draft_a_text (no cross-chat overwrite)
        get_a1 = client.get(f"/drafts/{cid_a}", headers=headers)
        assert get_a1.status_code == 200
        assert get_a1.json()["draft_text"] == draft_a_text

        # 3. Save draft for 'new'
        put_new = client.put(f"/drafts/{cid_new}", json={"draft_text": draft_new_text}, headers=headers)
        assert put_new.status_code == 200

        # Verify all 3 have their own respective drafts independently
        res_a = client.get(f"/drafts/{cid_a}", headers=headers).json()
        res_b = client.get(f"/drafts/{cid_b}", headers=headers).json()
        res_new = client.get(f"/drafts/{cid_new}", headers=headers).json()

        assert res_a["draft_text"] == draft_a_text
        assert res_b["draft_text"] == draft_b_text
        assert res_new["draft_text"] == draft_new_text

        # 4. Modifying Chat A's draft must not affect Chat B or 'new'
        updated_a = "Updated draft only for Conversation A!"
        client.put(f"/drafts/{cid_a}", json={"draft_text": updated_a}, headers=headers)

        assert client.get(f"/drafts/{cid_a}", headers=headers).json()["draft_text"] == updated_a
        assert client.get(f"/drafts/{cid_b}", headers=headers).json()["draft_text"] == draft_b_text
        assert client.get(f"/drafts/{cid_new}", headers=headers).json()["draft_text"] == draft_new_text

        # 5. Deleting Chat A's draft leaves Chat B and 'new' completely intact
        del_a = client.delete(f"/drafts/{cid_a}", headers=headers)
        assert del_a.status_code == 200

        assert client.get(f"/drafts/{cid_a}", headers=headers).status_code == 404
        assert client.get(f"/drafts/{cid_b}", headers=headers).json()["draft_text"] == draft_b_text
        assert client.get(f"/drafts/{cid_new}", headers=headers).json()["draft_text"] == draft_new_text

        # 6. Clearing Chat B's draft with empty string removes Chat B, leaves 'new' intact
        client.put(f"/drafts/{cid_b}", json={"draft_text": "   "}, headers=headers)
        assert client.get(f"/drafts/{cid_b}", headers=headers).status_code == 404
        assert client.get(f"/drafts/{cid_new}", headers=headers).json()["draft_text"] == draft_new_text

    def test_four_chats_draft_isolation(self):
        """
        Verify exact user scenario: 4 distinct chats with independent drafts
        Chat 1 -> 'hello 1'
        Chat 2 -> 'hello 2'
        Chat 3 -> 'hello 3'
        Chat 4 -> 'hello 4'
        """
        user_id, token = create_verified_user("draft_4chats")
        headers = auth_headers(token)

        cids = [f"chat_{i}_{uuid.uuid4().hex[:6]}" for i in range(1, 5)]
        expected_drafts = {
            cids[0]: "hello 1",
            cids[1]: "hello 2",
            cids[2]: "hello 3",
            cids[3]: "hello 4",
        }

        # 1. Save drafts sequentially for all 4 chats
        for cid, draft in expected_drafts.items():
            put_res = client.put(f"/drafts/{cid}", json={"draft_text": draft}, headers=headers)
            assert put_res.status_code == 200

        # 2. Verify all 4 chats return their respective drafts independently
        for cid, draft in expected_drafts.items():
            get_res = client.get(f"/drafts/{cid}", headers=headers)
            assert get_res.status_code == 200
            assert get_res.json()["draft_text"] == draft

        # 3. Modify Chat 2 draft — must not affect Chat 1, 3, or 4
        client.put(f"/drafts/{cids[1]}", json={"draft_text": "hello 2 updated"}, headers=headers)
        assert client.get(f"/drafts/{cids[0]}", headers=headers).json()["draft_text"] == "hello 1"
        assert client.get(f"/drafts/{cids[1]}", headers=headers).json()["draft_text"] == "hello 2 updated"
        assert client.get(f"/drafts/{cids[2]}", headers=headers).json()["draft_text"] == "hello 3"
        assert client.get(f"/drafts/{cids[3]}", headers=headers).json()["draft_text"] == "hello 4"

        # 4. Delete Chat 3 draft (simulating submission) — leaves Chat 1, 2, 4 untouched
        del_res = client.delete(f"/drafts/{cids[2]}", headers=headers)
        assert del_res.status_code == 200
        assert client.get(f"/drafts/{cids[2]}", headers=headers).status_code == 404

        assert client.get(f"/drafts/{cids[0]}", headers=headers).json()["draft_text"] == "hello 1"
        assert client.get(f"/drafts/{cids[1]}", headers=headers).json()["draft_text"] == "hello 2 updated"
        assert client.get(f"/drafts/{cids[3]}", headers=headers).json()["draft_text"] == "hello 4"



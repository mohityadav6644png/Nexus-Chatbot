"""
test_account_api.py — NEXUS AI Account API Test Suite

Tests:
  - Unauthenticated access returns 401/403
  - GET /api/account/me
  - GET/PATCH /api/account/preferences (valid + invalid inputs)
  - GET/PATCH /api/account/profile (allowed + blocked fields)
  - GET/PATCH /api/account/settings (partial update preservation)
  - POST /api/account/logout (actual token revocation)
  - GET /api/help (public, no auth)
  - Cross-user isolation

Uses FastAPI TestClient + mongomock-motor (in-memory MongoDB).
"""

import asyncio
import os
import sys
import uuid

# ── Ensure backend root is importable ────────────────────────────────────────
BACKEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
sys.path.insert(0, BACKEND_DIR)

# ── Set up an asyncio event loop for Python 3.10+ in MainThread ─────────────
try:
    loop = asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

# ── Ensure motor gets an active client/loop per call if needed ───────────────
try:
    import mongomock_motor
    from unittest.mock import patch
    with patch("motor.motor_asyncio.AsyncIOMotorClient", mongomock_motor.AsyncMongoMockClient):
        import database
        database.client = mongomock_motor.AsyncMongoMockClient()
        database.db = database.client[database.DATABASE_NAME]
except ImportError:
    import database
    from motor.motor_asyncio import AsyncIOMotorClient

    # In Motor, client binds to the loop running at instantiation. In Starlette TestClient (AnyIO portal),
    # an event loop runs in a background worker thread. We ensure database.db and collections
    # always use a client bound to the currently running event loop.
    _orig_get_user = database.get_user_collection
    def get_fresh_user_collection():
        try:
            curr_loop = asyncio.get_running_loop()
            if getattr(database.client, "_io_loop", None) != curr_loop:
                database.client = AsyncIOMotorClient(database.MONGODB_URL)
                database.db = database.client[database.DATABASE_NAME]
        except RuntimeError:
            pass
        return database.db["users"]
    database.get_user_collection = get_fresh_user_collection

from fastapi.testclient import TestClient
from main import app  # noqa: must come after mock patch

client = TestClient(app)


# ---------------------------------------------------------------------------
# Helper — portable asyncio runner
# ---------------------------------------------------------------------------
def run_async(coro):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            raise RuntimeError
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


def unique_email(prefix: str) -> str:
    """Generate a unique email address to avoid duplicate-registration errors."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"


def register_and_login(email: str, name: str = "Test User", password: str = "TestPass123!"):
    """Register, force-verify email in mock DB, then login — returns bearer token."""
    reg = client.post("/user/register", json={"name": name, "email": email, "password": password})
    assert reg.status_code == 201, f"Registration failed: {reg.text}"

    from database import get_user_collection

    async def _verify():
        users = get_user_collection()
        await users.update_one({"email": email.lower()}, {"$set": {"is_email_verified": True}})

    run_async(_verify())

    login = client.post("/user/login", json={"email": email, "password": password})
    assert login.status_code == 200, f"Login failed: {login.text}"
    return login.json()["access_token"]


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ===========================================================================
# 1. Unauthenticated access
# ===========================================================================
class TestUnauthenticated:
    def test_me_requires_auth(self):
        assert client.get("/api/account/me").status_code in (401, 403)

    def test_preferences_get_requires_auth(self):
        assert client.get("/api/account/preferences").status_code in (401, 403)

    def test_preferences_patch_requires_auth(self):
        r = client.patch("/api/account/preferences", json={"theme": "dark"})
        assert r.status_code in (401, 403)

    def test_profile_get_requires_auth(self):
        assert client.get("/api/account/profile").status_code in (401, 403)

    def test_profile_patch_requires_auth(self):
        r = client.patch("/api/account/profile", json={"name": "X"})
        assert r.status_code in (401, 403)

    def test_settings_get_requires_auth(self):
        assert client.get("/api/account/settings").status_code in (401, 403)

    def test_settings_patch_requires_auth(self):
        r = client.patch("/api/account/settings", json={"theme": "dark"})
        assert r.status_code in (401, 403)

    def test_logout_requires_auth(self):
        assert client.post("/api/account/logout").status_code in (401, 403)

    def test_help_is_public(self):
        r = client.get("/api/help")
        assert r.status_code == 200
        data = r.json()
        assert "faqs" in data and "support" in data
        assert len(data["faqs"]) > 0


# ===========================================================================
# 2. GET /api/account/me
# ===========================================================================
class TestAccountMe:
    def test_returns_safe_fields(self):
        email = unique_email("me_safe")
        token = register_and_login(email)
        r = client.get("/api/account/me", headers=auth_headers(token))
        assert r.status_code == 200
        d = r.json()
        assert d["email"] == email
        assert "id" in d and "name" in d and "is_email_verified" in d

    def test_does_not_expose_password(self):
        token = register_and_login(unique_email("me_pwd"))
        d = client.get("/api/account/me", headers=auth_headers(token)).json()
        for field in ("password", "token", "verification_otp", "reset_otp"):
            assert field not in d, f"Sensitive field exposed: {field}"

    def test_plan_absent_when_not_set(self):
        token = register_and_login(unique_email("me_plan"))
        d = client.get("/api/account/me", headers=auth_headers(token)).json()
        assert d.get("plan") is None


# ===========================================================================
# 3. Preferences
# ===========================================================================
class TestPreferences:
    # Use setup_class so one user is shared across all preference tests
    @classmethod
    def setup_class(cls):
        cls.token = register_and_login(unique_email("prefs"))
        cls.h = auth_headers(cls.token)

    def test_get_defaults(self):
        r = client.get("/api/account/preferences", headers=self.h)
        assert r.status_code == 200
        d = r.json()
        assert d["theme"] in ("light", "dark", "system")
        assert "language" in d and "default_model" in d

    def test_patch_theme_dark(self):
        r = client.patch("/api/account/preferences", json={"theme": "dark"}, headers=self.h)
        assert r.status_code == 200
        assert r.json()["theme"] == "dark"

    def test_patch_language(self):
        r = client.patch("/api/account/preferences", json={"language": "hi"}, headers=self.h)
        assert r.status_code == 200
        assert r.json()["language"] == "hi"

    def test_patch_default_model(self):
        r = client.patch(
            "/api/account/preferences",
            json={"default_model": "openai/gpt-4o"},
            headers=self.h,
        )
        assert r.status_code == 200
        assert r.json()["default_model"] == "openai/gpt-4o"

    def test_patch_preserves_unspecified_fields(self):
        # Reset language, then patch only theme — language must survive
        client.patch("/api/account/preferences", json={"language": "fr"}, headers=self.h)
        r = client.patch("/api/account/preferences", json={"theme": "system"}, headers=self.h)
        assert r.status_code == 200
        assert r.json()["language"] == "fr"
        assert r.json()["theme"] == "system"

    def test_invalid_theme_rejected(self):
        r = client.patch("/api/account/preferences", json={"theme": "rainbow"}, headers=self.h)
        assert r.status_code == 422

    def test_invalid_language_rejected(self):
        r = client.patch("/api/account/preferences", json={"language": "klingon"}, headers=self.h)
        assert r.status_code == 422

    def test_empty_body_rejected(self):
        assert client.patch("/api/account/preferences", json={}, headers=self.h).status_code == 422


# ===========================================================================
# 4. Profile
# ===========================================================================
class TestProfile:
    @classmethod
    def setup_class(cls):
        cls.token = register_and_login(unique_email("profile"), name="Profile User")
        cls.h = auth_headers(cls.token)

    def test_get_profile(self):
        r = client.get("/api/account/profile", headers=self.h)
        assert r.status_code == 200
        d = r.json()
        assert d["name"] == "Profile User"
        assert "id" in d and "email" in d

    def test_get_profile_excludes_sensitive(self):
        d = client.get("/api/account/profile", headers=self.h).json()
        for field in ("password", "token", "verification_otp", "reset_otp", "avatar_base64"):
            assert field not in d, f"Sensitive field exposed: {field}"

    def test_patch_allowed_fields(self):
        r = client.patch(
            "/api/account/profile",
            json={"name": "Updated Name", "surname": "Doe", "gender": "Female"},
            headers=self.h,
        )
        assert r.status_code == 200
        d = r.json()
        assert d["name"] == "Updated Name"
        assert d["surname"] == "Doe"
        assert d["gender"] == "Female"

    def test_patch_email_blocked(self):
        # 'email' is not in UpdateProfileRequest schema → no fields after parsing → 422
        r = client.patch("/api/account/profile", json={"email": "hack@evil.com"}, headers=self.h)
        assert r.status_code == 422

    def test_patch_password_blocked(self):
        r = client.patch("/api/account/profile", json={"password": "hacked"}, headers=self.h)
        assert r.status_code == 422

    def test_patch_role_blocked(self):
        r = client.patch("/api/account/profile", json={"role": "admin"}, headers=self.h)
        assert r.status_code == 422

    def test_patch_empty_body_rejected(self):
        assert client.patch("/api/account/profile", json={}, headers=self.h).status_code == 422

    def test_patch_blank_name_rejected(self):
        r = client.patch("/api/account/profile", json={"name": "   "}, headers=self.h)
        assert r.status_code == 422


# ===========================================================================
# 5. Settings
# ===========================================================================
class TestSettings:
    @classmethod
    def setup_class(cls):
        cls.token = register_and_login(unique_email("settings"))
        cls.h = auth_headers(cls.token)

    def test_get_defaults(self):
        r = client.get("/api/account/settings", headers=self.h)
        assert r.status_code == 200
        d = r.json()
        assert "email_notifications" in d
        assert "selected_model" in d
        assert "voice_speed" in d

    def test_patch_email_notifications(self):
        r = client.patch(
            "/api/account/settings", json={"email_notifications": False}, headers=self.h
        )
        assert r.status_code == 200
        assert r.json()["email_notifications"] is False

    def test_patch_preserves_other_settings(self):
        client.patch("/api/account/settings", json={"voice_speed": 1.5}, headers=self.h)
        r = client.patch("/api/account/settings", json={"email_notifications": True}, headers=self.h)
        assert r.status_code == 200
        assert r.json()["voice_speed"] == 1.5

    def test_patch_invalid_voice_speed_rejected(self):
        r = client.patch("/api/account/settings", json={"voice_speed": 10.0}, headers=self.h)
        assert r.status_code == 422

    def test_patch_empty_body_rejected(self):
        assert client.patch("/api/account/settings", json={}, headers=self.h).status_code == 422

    def test_patch_invalid_theme_rejected(self):
        r = client.patch("/api/account/settings", json={"theme": "neon"}, headers=self.h)
        assert r.status_code == 422


# ===========================================================================
# 6. Logout
# ===========================================================================
class TestLogout:
    def test_logout_succeeds(self):
        token = register_and_login(unique_email("logout1"))
        r = client.post("/api/account/logout", headers=auth_headers(token))
        assert r.status_code == 200
        assert "message" in r.json()

    def test_token_rejected_after_logout(self):
        token = register_and_login(unique_email("logout2"))
        client.post("/api/account/logout", headers=auth_headers(token))
        r = client.get("/api/account/me", headers=auth_headers(token))
        assert r.status_code == 401

    def test_legacy_logout_still_works(self):
        token = register_and_login(unique_email("logout3"))
        r = client.post("/user/logout", headers=auth_headers(token))
        assert r.status_code == 200


# ===========================================================================
# 7. Cross-user isolation
# ===========================================================================
class TestCrossUserIsolation:
    def test_users_get_own_profiles(self):
        token_a = register_and_login(unique_email("iso_a"), name="User A")
        token_b = register_and_login(unique_email("iso_b"), name="User B")
        pa = client.get("/api/account/profile", headers=auth_headers(token_a)).json()
        pb = client.get("/api/account/profile", headers=auth_headers(token_b)).json()
        assert pa["name"] == "User A"
        assert pb["name"] == "User B"
        assert pa["id"] != pb["id"]

    def test_body_injection_cannot_update_other_user(self):
        email_a = unique_email("inj_a")
        token_a = register_and_login(email_a, name="User A")
        token_b = register_and_login(unique_email("inj_b"), name="User B")
        pb = client.get("/api/account/profile", headers=auth_headers(token_b)).json()
        # Try injecting User B's id — update must apply only to logged-in user A
        r = client.patch(
            "/api/account/profile",
            json={"name": "Injected", "_id": pb["id"]},
            headers=auth_headers(token_a),
        )
        assert r.status_code == 200
        assert r.json()["email"] == email_a
        # User B unchanged
        pb_after = client.get("/api/account/profile", headers=auth_headers(token_b)).json()
        assert pb_after["name"] == "User B"


# ===========================================================================
# 8. Help
# ===========================================================================
class TestHelp:
    def test_returns_faqs(self):
        r = client.get("/api/help")
        assert r.status_code == 200
        faqs = r.json()["faqs"]
        assert isinstance(faqs, list) and len(faqs) >= 1
        for faq in faqs:
            assert "question" in faq and "answer" in faq

    def test_returns_support_info(self):
        data = client.get("/api/help").json()
        assert "support" in data and "documentation_url" in data["support"]

    def test_no_invented_contact_emails(self):
        import re
        text = str(client.get("/api/help").json())
        emails = re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
        assert emails == [], f"Invented contact emails found: {emails}"

"""
Account Router — NEXUS AI
Implements:
  GET  /api/account/me
  GET  /api/account/preferences
  PATCH /api/account/preferences
  GET  /api/account/profile
  PATCH /api/account/profile
  GET  /api/account/settings
  PATCH /api/account/settings
  POST /api/account/logout
  GET  /api/help

All private endpoints are protected by the existing get_current_user dependency.
User identity is always derived from the verified JWT — never from request body.
Sensitive fields (password, hashes, OTPs, tokens) are never returned.
"""

from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, field_validator

from auth import get_current_user
from database import get_user_collection

# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
router = APIRouter(prefix="/api", tags=["Account"])

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
ALLOWED_THEMES = {"light", "dark", "system"}
ALLOWED_LANGUAGES = {
    "en", "hi", "fr", "de", "es", "pt", "ja", "zh", "ar", "ru"
}
ALLOWED_PROFILE_WRITE_FIELDS = frozenset({"name", "surname", "gender"})

# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------

class AccountMeResponse(BaseModel):
    id: str
    name: str
    email: str
    is_email_verified: bool
    plan: Optional[str] = None


class PreferencesResponse(BaseModel):
    theme: str = "light"
    language: str = "en"
    default_model: str = "openai/gpt-4o-mini"


class UpdatePreferencesRequest(BaseModel):
    theme: Optional[str] = None
    language: Optional[str] = None
    default_model: Optional[str] = None

    @field_validator("theme")
    @classmethod
    def validate_theme(cls, v):
        if v is not None and v not in ALLOWED_THEMES:
            raise ValueError(f"theme must be one of: {', '.join(sorted(ALLOWED_THEMES))}")
        return v

    @field_validator("language")
    @classmethod
    def validate_language(cls, v):
        if v is not None and v not in ALLOWED_LANGUAGES:
            raise ValueError(f"language must be one of: {', '.join(sorted(ALLOWED_LANGUAGES))}")
        return v

    @field_validator("default_model")
    @classmethod
    def validate_default_model(cls, v):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("default_model cannot be empty")
        return v


class ProfileResponse(BaseModel):
    id: str
    name: str
    email: str
    surname: Optional[str] = ""
    gender: Optional[str] = "Male"
    avatar_url: Optional[str] = None
    is_email_verified: bool = False
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    surname: Optional[str] = Field(None, max_length=100)
    gender: Optional[str] = Field(None, max_length=50)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v):
        if v is not None and not v.strip():
            raise ValueError("name cannot be blank")
        return v.strip() if v else v

    @field_validator("surname", "gender")
    @classmethod
    def strip_fields(cls, v):
        return v.strip() if v is not None else v


class AccountSettingsResponse(BaseModel):
    email_notifications: bool = True
    selected_model: str = "openai/gpt-4o-mini"
    theme: str = "light"
    voice_speed: float = 1.0
    system_prompt: Optional[str] = None


class UpdateAccountSettingsRequest(BaseModel):
    email_notifications: Optional[bool] = None
    selected_model: Optional[str] = None
    theme: Optional[str] = None
    voice_speed: Optional[float] = Field(None, ge=0.5, le=4.0)
    system_prompt: Optional[str] = Field(None, max_length=4000)

    @field_validator("selected_model")
    @classmethod
    def validate_model(cls, v):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("selected_model cannot be empty")
        return v

    @field_validator("theme")
    @classmethod
    def validate_theme(cls, v):
        if v is not None and v not in ALLOWED_THEMES:
            raise ValueError(f"theme must be one of: {', '.join(sorted(ALLOWED_THEMES))}")
        return v


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _dt_str(value) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return value.isoformat()


def _build_profile_response(user: dict) -> ProfileResponse:
    user_id_str = str(user["_id"])
    avatar_url = user.get("avatar_url") or (
        f"/user/profile/photo/{user_id_str}" if user.get("avatar_base64") else None
    )
    return ProfileResponse(
        id=user_id_str,
        name=user["name"],
        email=user["email"],
        surname=user.get("surname", ""),
        gender=user.get("gender", "Male"),
        avatar_url=avatar_url,
        is_email_verified=user.get("is_email_verified", False),
        created_at=_dt_str(user.get("created_at")),
        updated_at=_dt_str(user.get("updated_at")),
    )


# ---------------------------------------------------------------------------
# Help content (static — no invented contact details)
# ---------------------------------------------------------------------------
HELP_CONTENT = {
    "faqs": [
        {
            "question": "How do I reset my password?",
            "answer": (
                "Click 'Forgot Password' on the login page. You will receive a "
                "one-time password (OTP) at your registered email address. "
                "Enter the OTP and choose a new password."
            ),
        },
        {
            "question": "How do I verify my email address?",
            "answer": (
                "After registration an OTP is sent to your email. "
                "Enter the OTP on the verification screen. "
                "You can request a new OTP if it expires."
            ),
        },
        {
            "question": "Which AI models are supported?",
            "answer": (
                "NEXUS AI uses OpenRouter to access models including "
                "GPT-4o-mini, GPT-4o, Claude, Gemini, and others. "
                "Choose your default model in Settings > Preferences."
            ),
        },
        {
            "question": "How do I change my profile picture?",
            "answer": (
                "Go to Profile settings and use the photo upload option. "
                "Supported formats: PNG, JPEG, WEBP (max 5 MB)."
            ),
        },
        {
            "question": "How do I share a chat conversation?",
            "answer": (
                "Open the chat, click the share icon, and copy the generated link. "
                "Anyone with the link can view the conversation read-only."
            ),
        },
        {
            "question": "Is my data secure?",
            "answer": (
                "Passwords are hashed with bcrypt before storage. "
                "Authentication uses short-lived JWT tokens stored server-side. "
                "Logout immediately invalidates the token."
            ),
        },
        {
            "question": "How do I delete a conversation?",
            "answer": (
                "Hover over the chat in the sidebar and click the delete icon. "
                "Deletion is permanent."
            ),
        },
    ],
    "support": {
        "documentation_url": "/docs",
        "api_reference_url": "/redoc",
        "note": (
            "For technical support, raise an issue in your project issue tracker "
            "or contact your system administrator."
        ),
    },
}


# ===========================================================================
# Endpoints
# ===========================================================================

@router.get(
    "/account/me",
    response_model=AccountMeResponse,
    summary="Get authenticated user's safe account details",
)
async def get_account_me(current_user: dict = Depends(get_current_user)):
    """Return name, email, verification status, and plan (if stored)."""
    return AccountMeResponse(
        id=str(current_user["_id"]),
        name=current_user["name"],
        email=current_user["email"],
        is_email_verified=current_user.get("is_email_verified", False),
        plan=current_user.get("plan"),
    )


@router.get(
    "/account/preferences",
    response_model=PreferencesResponse,
    summary="Get user personalisation preferences",
)
async def get_preferences(current_user: dict = Depends(get_current_user)):
    """Return stored theme, language, and default-model preferences."""
    prefs = current_user.get("preferences") or {}
    return PreferencesResponse(
        theme=prefs.get("theme", "light"),
        language=prefs.get("language", "en"),
        default_model=prefs.get("default_model", "openai/gpt-4o-mini"),
    )


@router.patch(
    "/account/preferences",
    response_model=PreferencesResponse,
    summary="Partially update user personalisation preferences",
)
async def update_preferences(
    payload: UpdatePreferencesRequest,
    current_user: dict = Depends(get_current_user),
):
    """Partial-update preferences. Unspecified fields are preserved."""
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one preference field must be provided.",
        )
    users = get_user_collection()
    existing = current_user.get("preferences") or {}
    merged = {**existing, **updates}
    await users.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"preferences": merged, "updated_at": datetime.now(timezone.utc)}},
    )
    return PreferencesResponse(
        theme=merged.get("theme", "light"),
        language=merged.get("language", "en"),
        default_model=merged.get("default_model", "openai/gpt-4o-mini"),
    )


@router.get(
    "/account/profile",
    response_model=ProfileResponse,
    summary="Get authenticated user's profile",
)
async def get_account_profile(current_user: dict = Depends(get_current_user)):
    """Return approved profile fields only. Sensitive data is never returned."""
    return _build_profile_response(current_user)


@router.patch(
    "/account/profile",
    response_model=ProfileResponse,
    summary="Partially update authenticated user's profile",
)
async def update_account_profile(
    payload: UpdateProfileRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Allow updates to name, surname, gender only.
    Protects roles, password hashes, verification status, tokens.
    """
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one profile field must be provided.",
        )
    # Defence-in-depth: reject any unexpected field
    rejected = set(updates.keys()) - ALLOWED_PROFILE_WRITE_FIELDS
    if rejected:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Fields not allowed: {', '.join(sorted(rejected))}",
        )
    users = get_user_collection()
    updates["updated_at"] = datetime.now(timezone.utc)
    await users.update_one({"_id": current_user["_id"]}, {"$set": updates})
    updated_user = await users.find_one({"_id": current_user["_id"]})
    return _build_profile_response(updated_user)


@router.get(
    "/account/settings",
    response_model=AccountSettingsResponse,
    summary="Get user account settings",
)
async def get_account_settings(current_user: dict = Depends(get_current_user)):
    """Return account settings with safe defaults for unset fields."""
    s = current_user.get("settings") or {}
    return AccountSettingsResponse(
        email_notifications=s.get("email_notifications", True),
        selected_model=s.get("selected_model", "openai/gpt-4o-mini"),
        theme=s.get("theme", "light"),
        voice_speed=s.get("voice_speed", 1.0),
        system_prompt=s.get("system_prompt"),
    )


@router.patch(
    "/account/settings",
    response_model=AccountSettingsResponse,
    summary="Partially update user account settings",
)
async def update_account_settings(
    payload: UpdateAccountSettingsRequest,
    current_user: dict = Depends(get_current_user),
):
    """Partial update — only supplied fields are changed; all others preserved."""
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one settings field must be provided.",
        )
    users = get_user_collection()
    existing = current_user.get("settings") or {}
    merged = {**existing, **updates}
    await users.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"settings": merged, "updated_at": datetime.now(timezone.utc)}},
    )
    return AccountSettingsResponse(
        email_notifications=merged.get("email_notifications", True),
        selected_model=merged.get("selected_model", "openai/gpt-4o-mini"),
        theme=merged.get("theme", "light"),
        voice_speed=merged.get("voice_speed", 1.0),
        system_prompt=merged.get("system_prompt"),
    )


@router.post(
    "/account/logout",
    summary="Logout and revoke the current bearer token",
    description=(
        "Clears the stored token for the authenticated user. "
        "Subsequent requests with the same token are rejected. "
        "Token revocation is server-side (stored-token equality check in get_current_user)."
    ),
)
async def account_logout(current_user: dict = Depends(get_current_user)):
    """Invalidate the current session by nullifying the stored token."""
    users = get_user_collection()
    await users.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"token": None}},
    )
    return {"message": "Logged out successfully."}


@router.get(
    "/help",
    summary="Return help content, FAQs and support information",
    description="Returns configured FAQs and support info. No authentication required. No contact details invented.",
)
async def get_help():
    """Return static help content. Public endpoint — no auth required."""
    return HELP_CONTENT

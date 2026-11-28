import sys

# Fix for Windows asyncio Proactor ConnectionResetError [WinError 10054]
if sys.platform == "win32":
    import asyncio
    import socket

    # 1. Safely wrap socket.shutdown so closing an already reset/closed remote connection is a no-op
    try:
        _orig_socket_shutdown = socket.socket.shutdown

        def _safe_socket_shutdown(self, how):
            try:
                return _orig_socket_shutdown(self, how)
            except (ConnectionResetError, ConnectionAbortedError, OSError) as e:
                if getattr(e, "winerror", None) in (10054, 10053, 10038, 10057) or isinstance(
                    e, (ConnectionResetError, ConnectionAbortedError)
                ):
                    return
                raise

        socket.socket.shutdown = _safe_socket_shutdown
    except Exception:
        pass

    # 2. Patch _ProactorBasePipeTransport._call_connection_lost in asyncio
    try:
        from asyncio.proactor_events import _ProactorBasePipeTransport

        def _patched_call_connection_lost(self, exc):
            if getattr(self, "_called_connection_lost", False):
                return
            try:
                if hasattr(self, "_protocol") and self._protocol is not None:
                    self._protocol.connection_lost(exc)
            finally:
                if hasattr(self, "_sock") and self._sock is not None:
                    if hasattr(self._sock, "shutdown") and self._sock.fileno() != -1:
                        try:
                            self._sock.shutdown(socket.SHUT_RDWR)
                        except (ConnectionResetError, OSError):
                            pass
                    try:
                        self._sock.close()
                    except Exception:
                        pass
                    self._sock = None
                server = getattr(self, "_server", None)
                if server is not None:
                    try:
                        server._detach(self)
                    except Exception:
                        pass
                    self._server = None
                self._called_connection_lost = True

        _ProactorBasePipeTransport._call_connection_lost = _patched_call_connection_lost
    except Exception:
        pass

import os
from typing import Optional
from datetime import datetime, timedelta, timezone
import base64
import requests
import uvicorn
from fastapi import FastAPI, HTTPException, status, Depends, UploadFile, File, Response
from fastapi.middleware.cors import CORSMiddleware
from bson import ObjectId

from database import get_user_collection
from models import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
    UserProfileResponse,
    UpdateProfileRequest,
    UserSettingsResponse,
    UpdateSettingsRequest,
    UploadPhotoResponse,
    RequestEmailVerification,
    VerifyEmailRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    MessageResponse,
    GoogleAuthRequest,
    GoogleOAuthCodeRequest
)
from router.chat_router import router as chat_router
from router.account_router import router as account_router
from router.draft_router import router as draft_router
from auth import (
    hash_password,
    verify_password,
    create_token,
    generate_otp,
    get_current_user
)
from services.email_service import send_otp_email

# 1. Initialize FastAPI Application
app = FastAPI(
    title="ChatBOT User Authentication & Chat API",
    description="User Registration, Email Verification, Login with JWT, Profile Management, Password Reset, and ChatGPT Chat Backend.",
    version="1.2.0"
)

# 2. Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
import time
from fastapi.staticfiles import StaticFiles

# 3. Mount Modular Chat Backend Router
app.include_router(chat_router)

# 3c. Mount Account / API Router  (/api/account/* and /api/help)
app.include_router(account_router)

# 3d. Mount Persistent Draft Router (/drafts/*)
app.include_router(draft_router)

# 3a. Mount Static Files Directory
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# -------------------------------------------------------------
# 3b. Rotating Banner Image API (Changes every 2 seconds)
# -------------------------------------------------------------
BANNER_SLIDES = [
    {
        "id": 1,
        "title": "Next-Gen Cyberpunk AI",
        "subtitle": "Explore cutting-edge neural architectures and intelligent UI",
        "image_url": "/static/slide1.png",
        "action_text": "Try Cyberpunk AI",
        "prompt": "Explain cutting-edge neural architectures and intelligent UI."
    },
    {
        "id": 2,
        "title": "Conversational AI vs Generative AI",
        "subtitle": "Understand conversational reasoning and multi-modal generation",
        "image_url": "/static/slide2.png",
        "action_text": "Compare AI Models",
        "prompt": "Explain the difference between Conversational AI and Generative AI with clear examples."
    },
    {
        "id": 3,
        "title": "OpenAI Multi-Modal Intelligence",
        "subtitle": "Powered by advanced GPT models for reasoning and code",
        "image_url": "/static/slide3.png",
        "action_text": "Explore OpenAI",
        "prompt": "How does OpenAI multi-modal intelligence work for real-world applications?"
    }
]

@app.get("/banner", tags=["Banner"])
@app.get("/banner/current", tags=["Banner"])
def get_current_banner():
    """Returns the active showcase banner card. Automatically rotates every 1 second."""
    idx = int(time.time() // 1) % len(BANNER_SLIDES)
    item = BANNER_SLIDES[idx].copy()
    item["rotation_interval_seconds"] = 1
    item["server_timestamp"] = time.time()
    return item

@app.get("/banner/slides", tags=["Banner"])
def get_all_banner_slides():
    """Returns all showcase banner slides."""
    return {"slides": BANNER_SLIDES, "rotation_interval_seconds": 1}


# -------------------------------------------------------------
# 3. Health & Information Route
# -------------------------------------------------------------
@app.get("/", tags=["General"])
def home():
    """Return health check and API documentation link."""
    return {
        "status": "healthy",
        "message": "ChatBOT User Authentication API is running smoothly",
        "docs_url": "/docs"
    }


@app.get("/health", tags=["General"])
def health_check():
    """Return service health check status."""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "NEXUS AI Chat Backend"
    }



# -------------------------------------------------------------
# 4. User Registration
# -------------------------------------------------------------
@app.post(
    "/user/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"]
)
async def user_register(user_data: UserRegister):
    """Register a new user, hash password, and initiate email verification."""
    users = get_user_collection()
    email = user_data.email.strip().lower()

    # Check if user already exists
    existing_user = await users.find_one({"email": email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists"
        )

    # Generate initial email verification OTP
    verification_otp = generate_otp()
    otp_expiry = datetime.now(timezone.utc) + timedelta(minutes=10)

    now = datetime.now(timezone.utc)
    new_user = {
        "name": user_data.name.strip(),
        "email": email,
        "password": hash_password(user_data.password),
        "is_email_verified": False,
        "verification_otp": verification_otp,
        "verification_otp_expiry": otp_expiry,
        "token": None,
        "created_at": now,
        "updated_at": now
    }

    result = await users.insert_one(new_user)

    # Dispatch OTP strictly via real SMTP email service to user's registered email
    email_sent, email_msg = send_otp_email(email, verification_otp, purpose="Account Registration Verification")
    if not email_sent:
        print(f"[REGISTRATION NOTICE] Email delivery encountered issue: {email_msg}. Account preserved for verification.")

    return UserResponse(
        id=str(result.inserted_id),
        name=new_user["name"],
        email=new_user["email"],
        is_email_verified=False
    )


# -------------------------------------------------------------
# 5. Email Verification - Request OTP
# -------------------------------------------------------------
@app.post(
    "/user/verify-email/request",
    response_model=MessageResponse,
    tags=["Email Verification"]
)
async def request_email_verification_otp(payload: RequestEmailVerification):
    """Send or regenerate an email verification OTP for the given email."""
    users = get_user_collection()
    email = payload.email.strip().lower()

    user = await users.find_one({"email": email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No account registered with this email address"
        )

    if user.get("is_email_verified", False):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This email address is already verified"
        )

    otp = generate_otp()
    otp_expiry = datetime.now(timezone.utc) + timedelta(minutes=10)

    await users.update_one(
        {"_id": user["_id"]},
        {
            "$set": {
                "verification_otp": otp,
                "verification_otp_expiry": otp_expiry
            }
        }
    )

    # Dispatch OTP strictly via real SMTP email service to user's email
    email_sent, email_msg = send_otp_email(email, otp, purpose="Email Verification")

    if not email_sent:
        print(f"[VERIFICATION OTP NOTICE] Email delivery issue: {email_msg}. Console OTP is {otp}.")
        return MessageResponse(
            message=f"Verification OTP has been generated. Please check your inbox or terminal if email is delayed."
        )

    return MessageResponse(
        message=f"Verification OTP has been sent successfully to {email}. Please check your inbox and spam folder."
    )


# -------------------------------------------------------------
# 6. Email Verification - Confirm OTP
# -------------------------------------------------------------
@app.post(
    "/user/verify-email",
    response_model=MessageResponse,
    tags=["Email Verification"]
)
async def verify_email(payload: VerifyEmailRequest):
    """Verify email address using the received OTP."""
    users = get_user_collection()
    email = payload.email.strip().lower()

    user = await users.find_one({"email": email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No account registered with this email address"
        )

    if user.get("is_email_verified", False):
        return MessageResponse(message="Email is already verified.")

    saved_otp = user.get("verification_otp")
    otp_expiry = user.get("verification_otp_expiry")

    if not saved_otp or not otp_expiry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active verification OTP found. Please request a new OTP."
        )

    # Ensure timezone-aware datetime comparison
    now = datetime.now(timezone.utc)
    if otp_expiry.tzinfo is None:
        otp_expiry = otp_expiry.replace(tzinfo=timezone.utc)

    if now > otp_expiry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification OTP has expired. Please request a new OTP."
        )

    if saved_otp != payload.otp.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification OTP."
        )

    # Mark email as verified and clear OTP fields
    await users.update_one(
        {"_id": user["_id"]},
        {
            "$set": {"is_email_verified": True, "updated_at": now},
            "$unset": {"verification_otp": "", "verification_otp_expiry": ""}
        }
    )

    return MessageResponse(message="Email address verified successfully.")


# -------------------------------------------------------------
# 7. User Login
# -------------------------------------------------------------
@app.post(
    "/user/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"]
)
async def user_login(user_data: UserLogin):
    """Authenticate user with email and password, returning JWT bearer token."""
    users = get_user_collection()
    email = user_data.email.strip().lower()

    # Find user record
    user = await users.find_one({"email": email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Validate password
    if not verify_password(user_data.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Create JWT Token
    token = create_token(str(user["_id"]), user["email"])

    # Persist session token in MongoDB
    await users.update_one(
        {"_id": user["_id"]},
        {"$set": {"token": token}}
    )

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse(
            id=str(user["_id"]),
            name=user["name"],
            email=user["email"],
            is_email_verified=user.get("is_email_verified", False)
        )
    )


# Google OAuth Configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8501")


# -------------------------------------------------------------
# 7b. Google Authentication (Sign in with Google OAuth & Real Account Chooser)
# -------------------------------------------------------------
@app.get(
    "/user/google/oauth-url",
    tags=["Authentication"],
    summary="Get Google OAuth Authorization URL"
)
async def get_google_oauth_url(redirect_uri: Optional[str] = None):
    """Generate the official Google OAuth 2.0 authorization URL with account chooser."""
    r_uri = redirect_uri or GOOGLE_REDIRECT_URI
    auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={GOOGLE_CLIENT_ID}&"
        f"redirect_uri={r_uri}&"
        f"response_type=code&"
        f"scope=openid%20email%20profile&"
        f"access_type=offline&"
        f"prompt=select_account"
    )
    return {
        "oauth_url": auth_url,
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": r_uri
    }


@app.post(
    "/user/google/callback",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
    summary="Exchange Google OAuth code for access token & user profile"
)
async def google_oauth_callback(payload: GoogleOAuthCodeRequest):
    """Exchange authorization code with Google for tokens, fetch profile, and authenticate."""
    code = payload.code.strip()
    redirect_uri = payload.redirect_uri or GOOGLE_REDIRECT_URI

    # 1. Exchange auth code for tokens with Google
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri
    }
    try:
        token_resp = requests.post(token_url, data=token_data, timeout=12)
        token_json = token_resp.json()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to communicate with Google: {str(e)}"
        )

    if token_resp.status_code != 200:
        error_msg = token_json.get("error_description") or token_json.get("error") or "Failed to exchange authorization code"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Google OAuth error: {error_msg}"
        )

    google_access_token = token_json.get("access_token")
    if not google_access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google did not return an access token."
        )

    # 2. Fetch User Profile from Google
    userinfo_url = "https://www.googleapis.com/oauth2/v2/userinfo"
    try:
        userinfo_resp = requests.get(
            userinfo_url,
            headers={"Authorization": f"Bearer {google_access_token}"},
            timeout=12
        )
        user_info = userinfo_resp.json()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve Google profile: {str(e)}"
        )

    email = user_info.get("email", "").strip().lower()
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No email found in Google profile."
        )

    name = user_info.get("name") or email.split("@")[0]
    google_id = user_info.get("id")
    avatar_url = user_info.get("picture")

    # 3. Create or update user in database
    users = get_user_collection()
    now = datetime.now(timezone.utc)
    user = await users.find_one({"email": email})

    if not user:
        new_user = {
            "name": name,
            "email": email,
            "password": hash_password(f"google_oauth_{google_id or email}"),
            "is_email_verified": True,
            "google_id": google_id,
            "avatar_url": avatar_url,
            "token": None,
            "created_at": now,
            "updated_at": now
        }
        res = await users.insert_one(new_user)
        user_id = str(res.inserted_id)
        user_name = new_user["name"]
    else:
        user_id = str(user["_id"])
        user_name = user.get("name") or name
        updates = {"updated_at": now, "is_email_verified": True}
        if google_id:
            updates["google_id"] = google_id
        if avatar_url and not user.get("avatar_url"):
            updates["avatar_url"] = avatar_url
        await users.update_one({"_id": user["_id"]}, {"$set": updates})

    token = create_token(user_id, email)
    await users.update_one({"email": email}, {"$set": {"token": token}})

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse(
            id=user_id,
            name=user_name,
            email=email,
            is_email_verified=True
        )
    )


@app.post(
    "/user/google-auth",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
    summary="Login or register user with Google"
)
async def user_google_auth(payload: GoogleAuthRequest):
    """Authenticate or create user using Google Account."""
    users = get_user_collection()
    email = payload.email.strip().lower()
    now = datetime.now(timezone.utc)

    user = await users.find_one({"email": email})
    if not user:
        new_user = {
            "name": payload.name or "Google User",
            "email": email,
            "password": hash_password(f"google_oauth_{payload.google_id or email}"),
            "is_email_verified": True,
            "google_id": payload.google_id,
            "avatar_url": payload.avatar_url,
            "token": None,
            "created_at": now,
            "updated_at": now
        }
        res = await users.insert_one(new_user)
        user_id = str(res.inserted_id)
        user_name = new_user["name"]
    else:
        user_id = str(user["_id"])
        user_name = user["name"]
        updates = {"updated_at": now, "is_email_verified": True}
        if payload.google_id:
            updates["google_id"] = payload.google_id
        if payload.avatar_url and not user.get("avatar_url"):
            updates["avatar_url"] = payload.avatar_url
        await users.update_one({"_id": user["_id"]}, {"$set": updates})

    token = create_token(user_id, email)
    await users.update_one({"email": email}, {"$set": {"token": token}})

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse(
            id=user_id,
            name=user_name,
            email=email,
            is_email_verified=True
        )
    )


# -------------------------------------------------------------
# 8. User Profile - View
# -------------------------------------------------------------
@app.get(
    "/user/profile",
    response_model=UserProfileResponse,
    tags=["Profile"]
)
async def get_user_profile(current_user: dict = Depends(get_current_user)):
    """Retrieve profile information for the authenticated user."""
    created_at_val = current_user.get("created_at")
    created_at_str = created_at_val.isoformat() if created_at_val else None

    updated_at_val = current_user.get("updated_at")
    updated_at_str = updated_at_val.isoformat() if updated_at_val else None

    user_id_str = str(current_user["_id"])
    avatar_url = current_user.get("avatar_url") or (f"/user/profile/photo/{user_id_str}" if current_user.get("avatar_base64") else None)

    return UserProfileResponse(
        id=user_id_str,
        name=current_user["name"],
        email=current_user["email"],
        surname=current_user.get("surname", ""),
        gender=current_user.get("gender", "Male"),
        avatar_url=avatar_url,
        is_email_verified=current_user.get("is_email_verified", False),
        created_at=created_at_str,
        updated_at=updated_at_str
    )


# -------------------------------------------------------------
# 9. User Profile - Update (Name, Surname, Gender)
# -------------------------------------------------------------
@app.put(
    "/user/profile",
    response_model=UserProfileResponse,
    tags=["Profile"]
)
async def update_user_profile(
    payload: UpdateProfileRequest,
    current_user: dict = Depends(get_current_user)
):
    """Update profile information (e.g. name, surname, gender) for the authenticated user."""
    users = get_user_collection()
    updates = {}

    if payload.name is not None:
        clean_name = payload.name.strip()
        if not clean_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Name cannot be empty"
            )
        updates["name"] = clean_name

    if payload.surname is not None:
        updates["surname"] = payload.surname.strip()

    if payload.gender is not None:
        updates["gender"] = payload.gender.strip()

    if payload.avatar_base64 is not None:
        updates["avatar_base64"] = payload.avatar_base64
        updates["avatar_url"] = f"/user/profile/photo/{str(current_user['_id'])}"

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update"
        )

    now = datetime.now(timezone.utc)
    updates["updated_at"] = now

    await users.update_one(
        {"_id": current_user["_id"]},
        {"$set": updates}
    )

    # Fetch updated user document
    updated_user = await users.find_one({"_id": current_user["_id"]})

    created_at_val = updated_user.get("created_at")
    created_at_str = created_at_val.isoformat() if created_at_val else None

    updated_at_val = updated_user.get("updated_at")
    updated_at_str = updated_at_val.isoformat() if updated_at_val else None

    user_id_str = str(updated_user["_id"])
    avatar_url = updated_user.get("avatar_url") or (f"/user/profile/photo/{user_id_str}" if updated_user.get("avatar_base64") else None)

    return UserProfileResponse(
        id=user_id_str,
        name=updated_user["name"],
        email=updated_user["email"],
        surname=updated_user.get("surname", ""),
        gender=updated_user.get("gender", "Male"),
        avatar_url=avatar_url,
        is_email_verified=updated_user.get("is_email_verified", False),
        created_at=created_at_str,
        updated_at=updated_at_str
    )


# -------------------------------------------------------------
# 9b. User Profile - Photo Upload API
# -------------------------------------------------------------
@app.post(
    "/user/profile/photo",
    response_model=UploadPhotoResponse,
    tags=["Profile"]
)
async def upload_user_photo(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Upload and persist user profile avatar photo into MongoDB cloud.
    """
    allowed_types = ["image/png", "image/jpeg", "image/jpg", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format. Allowed: PNG, JPEG, WEBP."
        )

    photo_bytes = await file.read()
    if len(photo_bytes) > 5 * 1024 * 1024:  # 5MB limit
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Profile photo exceeds 5MB size limit."
        )

    base64_str = base64.b64encode(photo_bytes).decode("utf-8")
    user_id_str = str(current_user["_id"])
    avatar_url = f"/user/profile/photo/{user_id_str}"

    users = get_user_collection()
    await users.update_one(
        {"_id": current_user["_id"]},
        {
            "$set": {
                "avatar_base64": base64_str,
                "avatar_content_type": file.content_type,
                "avatar_url": avatar_url,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return UploadPhotoResponse(
        message="Profile photo updated successfully in MongoDB Atlas",
        avatar_url=avatar_url
    )


# -------------------------------------------------------------
# 9c. User Profile - Photo Fetch API (Public Binary Image)
# -------------------------------------------------------------
@app.get(
    "/user/profile/photo/{user_id}",
    tags=["Profile"],
    summary="Get user profile picture binary stream"
)
async def get_user_photo(user_id: str):
    """
    Returns the binary image data of a user's uploaded avatar.
    """
    users = get_user_collection()
    clean_id = user_id.strip()
    u_filter = {"_id": ObjectId(clean_id)} if ObjectId.is_valid(clean_id) else {"_id": clean_id}

    user = await users.find_one(u_filter)
    if not user or not user.get("avatar_base64"):
        raise HTTPException(status_code=404, detail="Profile picture not found.")

    raw_bytes = base64.b64decode(user["avatar_base64"])
    c_type = user.get("avatar_content_type", "image/png")
    return Response(content=raw_bytes, media_type=c_type)


# -------------------------------------------------------------
# 9d. User Settings API (Preferences for Three-Dot Menu)
# -------------------------------------------------------------
@app.get(
    "/user/settings",
    response_model=UserSettingsResponse,
    tags=["Settings"],
    summary="Retrieve user configuration settings"
)
async def get_user_settings(current_user: dict = Depends(get_current_user)):
    """Fetch user preferences (theme, model, speech speed)."""
    settings = current_user.get("settings", {})
    return UserSettingsResponse(
        selected_model=settings.get("selected_model", "openai/gpt-4o-mini"),
        theme=settings.get("theme", "light"),
        voice_speed=settings.get("voice_speed", 1.0),
        system_prompt=settings.get("system_prompt", None)
    )


@app.put(
    "/user/settings",
    response_model=UserSettingsResponse,
    tags=["Settings"],
    summary="Update user configuration settings"
)
async def update_user_settings(
    payload: UpdateSettingsRequest,
    current_user: dict = Depends(get_current_user)
):
    """Save user preferences in MongoDB Atlas."""
    users = get_user_collection()
    existing_settings = current_user.get("settings", {})

    if payload.selected_model is not None:
        existing_settings["selected_model"] = payload.selected_model
    if payload.theme is not None:
        existing_settings["theme"] = payload.theme
    if payload.voice_speed is not None:
        existing_settings["voice_speed"] = payload.voice_speed
    if payload.system_prompt is not None:
        existing_settings["system_prompt"] = payload.system_prompt

    await users.update_one(
        {"_id": current_user["_id"]},
        {
            "$set": {
                "settings": existing_settings,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return UserSettingsResponse(
        selected_model=existing_settings.get("selected_model", "openai/gpt-4o-mini"),
        theme=existing_settings.get("theme", "light"),
        voice_speed=existing_settings.get("voice_speed", 1.0),
        system_prompt=existing_settings.get("system_prompt", None)
    )


# -------------------------------------------------------------
# 9e. User Logout (Legacy & Account Router Support)
# -------------------------------------------------------------
@app.post(
    "/user/logout",
    response_model=MessageResponse,
    tags=["Authentication"],
    summary="Log out user and invalidate current token"
)
async def logout_user(current_user: dict = Depends(get_current_user)):
    """Revoke user session and invalidate token in database."""
    users = get_user_collection()
    await users.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"token": None, "updated_at": datetime.now(timezone.utc)}}
    )
    return MessageResponse(message="Logged out successfully")


# -------------------------------------------------------------
# 10. Forgot Password - Request OTP
# -------------------------------------------------------------
@app.post(
    "/user/forgot-password",
    response_model=MessageResponse,
    tags=["Password Reset"]
)
async def forgot_password(payload: ForgotPasswordRequest):
    """Generate a password reset OTP valid for 10 minutes."""
    users = get_user_collection()
    email = payload.email.strip().lower()

    user = await users.find_one({"email": email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No account registered with this email address"
        )

    otp = generate_otp()
    otp_expiry = datetime.now(timezone.utc) + timedelta(minutes=10)

    await users.update_one(
        {"_id": user["_id"]},
        {"$set": {"reset_otp": otp, "otp_expiry": otp_expiry}}
    )

    # Dispatch OTP strictly via real SMTP email service to user's email
    email_sent, email_msg = send_otp_email(email, otp, purpose="Password Reset")

    if not email_sent:
        print(f"[PASSWORD RESET NOTICE] Email delivery issue: {email_msg}. Console OTP is {otp}.")
        return MessageResponse(
            message=f"Password reset OTP has been generated. Please check your inbox or terminal if email is delayed."
        )

    return MessageResponse(
        message=f"Password reset OTP has been sent successfully to {email}. Please check your inbox and spam folder."
    )


# -------------------------------------------------------------
# 11. Reset Password - Verify OTP & Set New Password
# -------------------------------------------------------------
@app.post(
    "/user/reset-password",
    response_model=MessageResponse,
    tags=["Password Reset"]
)
async def reset_password(payload: ResetPasswordRequest):
    """Verify OTP and update user password."""
    users = get_user_collection()
    email = payload.email.strip().lower()

    user = await users.find_one({"email": email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    saved_otp = user.get("reset_otp")
    otp_expiry = user.get("otp_expiry")

    if not saved_otp or not otp_expiry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active password reset request found. Please request an OTP first."
        )

    now = datetime.now(timezone.utc)
    if otp_expiry.tzinfo is None:
        otp_expiry = otp_expiry.replace(tzinfo=timezone.utc)

    if now > otp_expiry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset OTP has expired. Please request a new OTP."
        )

    if saved_otp != payload.otp.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP."
        )

    hashed_new_password = hash_password(payload.new_password)

    await users.update_one(
        {"_id": user["_id"]},
        {
            "$set": {
                "password": hashed_new_password,
                "token": None,
                "updated_at": now
            },
            "$unset": {"reset_otp": "", "otp_expiry": ""}
        }
    )

    return MessageResponse(
        message="Password has been reset successfully. Please log in with your new password."
    )


# -------------------------------------------------------------
# 11b. Extended Assistant Features API (Explore, Library, Plugins, Schedules)
# -------------------------------------------------------------
@app.get("/features/explore", tags=["Features"])
def get_explore_features():
    """Returns curated explore GPTs and specialty assistants."""
    return {
        "success": True,
        "gpts": [
            {"id": "code_mentor", "name": "Code Mentor Pro", "icon": "💻", "desc": "Write, debug, and optimize code in Python, JS, C++, Go.", "category": "Programming"},
            {"id": "image_gen", "name": "Image Stylist DALL-E", "icon": "🎨", "desc": "Photorealistic artwork, UI designs, and digital illustrations.", "category": "Creative"},
            {"id": "data_analyst", "name": "Data Analysis Expert", "icon": "📊", "desc": "Deep reasoning, data statistics, CSV visualization.", "category": "Analysis"},
            {"id": "writing_coach", "name": "Writing & Copy Coach", "icon": "✍️", "desc": "Polished essays, emails, blogs, and compelling storytelling.", "category": "Writing"},
            {"id": "math_solver", "name": "Math & Logic Solver", "icon": "📐", "desc": "Step-by-step mathematical proofs and calculus.", "category": "Science"},
            {"id": "researcher", "name": "Web Research Agent", "icon": "🌐", "desc": "Synthesize latest web facts, articles, and whitepapers.", "category": "Research"}
        ]
    }

@app.get("/features/library", tags=["Features"])
def get_library_items():
    """Returns saved templates, prompts and resources in user library."""
    return {
        "success": True,
        "items": [
            {"id": "lib_1", "title": "Full-Stack FastAPI & React Template", "type": "Code Template", "icon": "⚡"},
            {"id": "lib_2", "title": "SEO Blog Post Blueprint", "type": "Writing Prompt", "icon": "📝"},
            {"id": "lib_3", "title": "Product Requirement Document (PRD)", "type": "Product Template", "icon": "📋"},
            {"id": "lib_4", "title": "System Architecture Diagram Guide", "type": "Architecture", "icon": "🏛️"}
        ]
    }

@app.get("/features/plugins", tags=["Features"])
def get_plugins_list():
    """Returns available and active AI plugins."""
    return {
        "success": True,
        "plugins": [
            {"id": "web_search", "name": "Real-Time Web Search", "icon": "🌐", "status": "active", "desc": "Browse latest internet data"},
            {"id": "code_interpreter", "name": "Code Interpreter", "icon": "💻", "status": "active", "desc": "Execute Python and render charts"},
            {"id": "dalle_image", "name": "DALL-E 3 Image Engine", "icon": "🎨", "status": "active", "desc": "Generate high-definition AI art"},
            {"id": "pdf_reader", "name": "Document & PDF Intelligence", "icon": "📄", "status": "active", "desc": "Extract and query large documents"},
            {"id": "wolfram", "name": "Wolfram Scientific Computing", "icon": "🔬", "status": "available", "desc": "Complex math and scientific algorithms"}
        ]
    }

@app.get("/features/schedules", tags=["Features"])
def get_scheduled_tasks():
    """Returns scheduled automation and reminder tasks."""
    return {
        "success": True,
        "schedules": [
            {"id": "sch_1", "name": "Daily Morning AI News Briefing", "time": "08:00 AM Daily", "status": "active"},
            {"id": "sch_2", "name": "Weekly Code Refactoring Review", "time": "Every Monday 10:00 AM", "status": "active"},
            {"id": "sch_3", "name": "End-of-Month Analytics Summary", "time": "Last day of month", "status": "paused"}
        ]
    }


# -------------------------------------------------------------
# 12. Local Application Runner
# -------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

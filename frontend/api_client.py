"""Frontend HTTP client for the existing FastAPI backend.

Preserves current request payloads and response handling.
Does not invent endpoints.
"""
from __future__ import annotations

import time
from datetime import datetime
from typing import Dict, List, Optional

import requests
import streamlit as st

from config import API_BASE_URL


def get_auth_headers() -> dict:
    token = st.session_state.get("auth_token")
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}


def _error_detail(resp: requests.Response, fallback: str) -> str:
    try:
        payload = resp.json()
        if isinstance(payload, dict) and payload.get("detail"):
            return str(payload["detail"])
    except Exception:
        pass
    return (resp.text or fallback)[:400]


def check_backend_health() -> bool:
    now = time.time()
    last_check = st.session_state.get("_backend_last_checked", 0)
    last_status = st.session_state.get("_backend_status", False)

    if (now - last_check < 6.0) and ("_backend_status" in st.session_state):
        return last_status

    is_healthy = False
    try:
        resp = requests.get(f"{API_BASE_URL}/", timeout=3.0)
        is_healthy = resp.status_code == 200
    except requests.RequestException:
        is_healthy = False

    st.session_state["_backend_last_checked"] = now
    st.session_state["_backend_status"] = is_healthy
    return is_healthy


def api_user_login(email: str, password: str) -> dict:
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/login",
            json={"email": email.strip(), "password": password},
            timeout=8.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Login failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend. Check that the API server is running."}


def api_user_logout(auth_token: str) -> dict:
    if not auth_token:
        return {"success": False, "error": "Not authenticated"}
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/logout",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=8.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Logout failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_get_user_profile(auth_token: str) -> dict:
    if not auth_token:
        return {"success": False, "error": "Not authenticated"}
    try:
        resp = requests.get(
            f"{API_BASE_URL}/user/profile",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=8.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Could not load your profile")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_user_register(name: str, email: str, password: str) -> dict:
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/register",
            json={"name": name.strip(), "email": email.strip(), "password": password},
            timeout=8.0,
        )
        if resp.status_code == 201:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Registration failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend. Check that the API server is running."}


def api_verify_email(email: str, otp: str) -> dict:
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/verify-email",
            json={"email": email.strip(), "otp": otp.strip()},
            timeout=8.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Verification failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend. Check that the API server is running."}


def api_request_verification_otp(email: str) -> dict:
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/verify-email/request",
            json={"email": email.strip()},
            timeout=8.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Request failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend. Check that the API server is running."}


def api_forgot_password(email: str) -> dict:
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/forgot-password",
            json={"email": email.strip()},
            timeout=8.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Failed to generate reset OTP")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend. Check that the API server is running."}


def api_reset_password(email: str, otp: str, new_password: str) -> dict:
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/reset-password",
            json={"email": email.strip(), "otp": otp.strip(), "new_password": new_password},
            timeout=8.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Password reset failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend. Check that the API server is running."}


def api_google_auth(email: str, name: str = "Google User", google_id: str = None) -> dict:
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/google-auth",
            json={"email": email.strip(), "name": name, "google_id": google_id},
            timeout=8.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Google authentication failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend. Check that the API server is running."}


def api_share_chat(chat_id: str) -> dict:
    try:
        resp = requests.post(f"{API_BASE_URL}/chats/{chat_id.strip()}/share", timeout=6.0)
        if resp.status_code in (200, 201):
            data = resp.json()
            return {
                "success": True,
                "data": data,
                "share_id": data.get("share_id"),
                "share_url": data.get("share_url")
            }
        return {"success": False, "error": _error_detail(resp, "Share failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_get_shared_chat(share_id: str) -> dict:
    try:
        resp = requests.get(f"{API_BASE_URL}/chats/shared/{share_id.strip()}", timeout=6.0)
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Shared chat not found")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_transcribe_voice(audio_bytes: bytes, filename: str = "voice.wav") -> dict:
    try:
        files = {"file": (filename, audio_bytes, "audio/wav")}
        resp = requests.post(f"{API_BASE_URL}/chats/voice/transcribe", files=files, timeout=12.0)
        if resp.status_code == 200:
            return resp.json()
        return {"success": False, "transcribed_text": "", "message": _error_detail(resp, "Transcription failed")}
    except requests.RequestException as e:
        return {"success": False, "transcribed_text": "", "message": str(e)}


def api_upload_profile_photo(photo_bytes: bytes, filename: str, auth_token: str) -> dict:
    if not auth_token:
        return {"success": False, "error": "Not authenticated"}
    try:
        files = {"file": (filename, photo_bytes, "image/png")}
        headers = {"Authorization": f"Bearer {auth_token}"}
        resp = requests.post(f"{API_BASE_URL}/user/profile/photo", files=files, headers=headers, timeout=10.0)
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Photo upload failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_update_user_profile_full(name: str, surname: str, gender: str, auth_token: str) -> dict:
    if not auth_token:
        return {"success": False, "error": "Not authenticated"}
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        payload = {"name": name.strip(), "surname": surname.strip(), "gender": gender}
        resp = requests.put(f"{API_BASE_URL}/user/profile", json=payload, headers=headers, timeout=6.0)
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Profile update failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_update_user_settings(selected_model: str, theme: str, auth_token: str) -> dict:
    if not auth_token:
        return {"success": False, "error": "Not authenticated"}
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        payload = {"selected_model": selected_model, "theme": theme}
        resp = requests.put(f"{API_BASE_URL}/user/settings", json=payload, headers=headers, timeout=6.0)
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Settings update failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_upload_chat_attachment(file_bytes: bytes, filename: str, chat_id: str, user_id: str) -> dict:
    try:
        files = {"file": (filename, file_bytes)}
        data = {"chat_id": chat_id, "user_id": user_id}
        resp = requests.post(
            f"{API_BASE_URL}/chats/upload",
            files=files,
            data=data,
            headers=get_auth_headers(),
            timeout=30.0,
        )
        if resp.status_code in (200, 201):
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Upload failed")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_get_current_banner() -> dict:
    try:
        resp = requests.get(f"{API_BASE_URL}/banner/current", timeout=2.0)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return {
        "title": "NEXUS AI",
        "subtitle": "A professional assistant for writing, coding, analysis, and planning.",
        "image_url": "/static/purple_chart.png",
        "action_text": "Try a sample prompt",
        "prompt": "Help me plan a productive week and outline the first project to start.",
    }


def fetch_user_chats(user_id: str, force_reload: bool = False, limit: Optional[int] = None, skip: int = 0) -> List[Dict]:
    if not user_id:
        return []
    if not force_reload and limit is None and skip == 0 and st.session_state.chats is not None:
        return st.session_state.chats

    try:
        params = {}
        if limit is not None:
            params["limit"] = int(limit)
        if skip > 0:
            params["skip"] = int(skip)
        resp = requests.get(
            f"{API_BASE_URL}/chats/{user_id.strip()}",
            params=params if params else None,
            headers=get_auth_headers(),
            timeout=4.0,
        )
        if resp.status_code == 200:
            chats = resp.json()
            if not isinstance(chats, list) or any(not isinstance(chat, dict) for chat in chats):
                st.session_state["_chat_list_error"] = "The backend returned an invalid conversation list."
                return st.session_state.chats or []
            if limit is None and skip == 0:
                st.session_state.chats = chats
            st.session_state["_chat_list_error"] = None
            return chats
        st.session_state["_chat_list_error"] = _error_detail(resp, "Could not load conversations.")
        return st.session_state.chats or []
    except requests.RequestException:
        st.session_state["_chat_list_error"] = "Cannot reach the backend to load conversations."
        return st.session_state.chats or []


def create_new_chat(user_id: str) -> Optional[Dict]:
    if not user_id:
        st.session_state["_chat_create_error"] = "A user ID is required to create a conversation."
        return None
    try:
        resp = requests.post(
            f"{API_BASE_URL}/chats/new",
            json={"user_id": user_id.strip()},
            headers=get_auth_headers(),
            timeout=5.0,
        )
        if resp.status_code == 201:
            chat_data = resp.json()
            st.session_state.chats = None
            st.session_state["_chat_create_error"] = None
            return chat_data
        st.session_state["_chat_create_error"] = _error_detail(resp, "Could not create a conversation.")
        return None
    except requests.RequestException as exc:
        st.session_state["_chat_create_error"] = f"Cannot reach the backend to create a conversation: {exc}"
        return None


def fetch_chat_messages(chat_id: str) -> List[Dict]:
    try:
        resp = requests.get(
            f"{API_BASE_URL}/chats/{chat_id.strip()}/messages",
            headers=get_auth_headers(),
            timeout=5.0,
        )
        if resp.status_code == 200:
            messages = resp.json()
            if not isinstance(messages, list) or any(not isinstance(message, dict) for message in messages):
                st.session_state["_chat_messages_error"] = "The backend returned an invalid message history."
                return []
            st.session_state["_chat_messages_error"] = None
            return messages
        st.session_state["_chat_messages_error"] = _error_detail(resp, "Could not load this conversation.")
        return []
    except requests.RequestException:
        st.session_state["_chat_messages_error"] = "Cannot reach the backend to load this conversation."
        return []


def send_chat_message(
    chat_id: str,
    user_id: str,
    message: str,
    model_name: str,
    file_id: Optional[str] = None,
    thinking_mode: bool = False,
) -> Optional[str]:
    try:
        payload = {
            "chat_id": chat_id,
            "user_id": user_id,
            "message": message,
            "model_name": model_name,
            "file_id": file_id,
            "thinking_mode": thinking_mode,
        }
        resp = requests.post(
            f"{API_BASE_URL}/chats/send",
            json=payload,
            headers=get_auth_headers(),
            timeout=75.0,
        )
        if resp.status_code == 200:
            return resp.json()
        err_msg = _error_detail(resp, "AI service error")
        st.session_state["_last_send_error"] = err_msg
        st.error(f"AI Service Error: {err_msg}")
        return None
    except requests.RequestException as e:
        st.session_state["_last_send_error"] = str(e)
        st.error(f"Failed to communicate with backend: {str(e)}")
        return None


def delete_chat(chat_id: str) -> bool:
    try:
        resp = requests.delete(
            f"{API_BASE_URL}/chats/{chat_id.strip()}",
            headers=get_auth_headers(),
            timeout=4.0,
        )
        if resp.status_code == 200:
            st.session_state.chats = None
            st.session_state["_chat_delete_error"] = None
            return True
        st.session_state["_chat_delete_error"] = _error_detail(resp, "Could not delete this conversation.")
        return False
    except requests.RequestException:
        st.session_state["_chat_delete_error"] = "Cannot reach the backend to delete this conversation."
        return False


def format_chat_timestamp(iso_str: Optional[str]) -> str:
    if not iso_str:
        return "Recent"
    try:
        clean_str = iso_str.replace("Z", "+00:00")
        dt = datetime.fromisoformat(clean_str)
        return dt.strftime("%d %b • %I:%M %p")
    except Exception:
        return iso_str[:10]


def api_rename_chat(chat_id: str, new_title: str) -> dict:
    """PATCH /chats/{chat_id} — Rename a chat session."""
    try:
        resp = requests.patch(
            f"{API_BASE_URL}/chats/{chat_id.strip()}",
            json={"title": new_title.strip()},
            headers=get_auth_headers(),
            timeout=6.0,
        )
        if resp.status_code == 200:
            st.session_state.chats = None  # invalidate cache
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Could not rename chat")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_edit_message(chat_id: Optional[str], message_id: str, new_content: str) -> dict:
    """PATCH /chats/{chat_id}/messages/{message_id} — Edit a message in DB."""
    try:
        c_id = (chat_id or "").strip()
        m_id = (message_id or "").strip()
        if not m_id:
            return {"success": False, "error": "Message ID is missing"}

        if c_id:
            url = f"{API_BASE_URL}/chats/{c_id}/messages/{m_id}"
        else:
            url = f"{API_BASE_URL}/chats/messages/{m_id}"

        resp = requests.patch(
            url,
            json={"content": new_content.strip()},
            headers=get_auth_headers(),
            timeout=6.0,
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Could not edit message")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_regenerate_message(chat_id: str, message_id: str) -> dict:
    """POST /chats/{chat_id}/messages/{message_id}/regenerate — Regenerate AI reply."""
    try:
        resp = requests.post(
            f"{API_BASE_URL}/chats/{chat_id.strip()}/messages/{message_id.strip()}/regenerate",
            headers=get_auth_headers(),
            timeout=75.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            reply_text = data.get("reply", "") if isinstance(data, dict) else str(data)
            return {"success": True, "data": data, "reply": reply_text}
        return {"success": False, "error": _error_detail(resp, "Could not regenerate reply")}
    except requests.RequestException:
        return {"success": False, "error": "Cannot reach the NEXUS AI backend."}


def api_submit_message_feedback(chat_id: str, message_id: str, rating: Optional[str]) -> bool:
    """Submit like/dislike feedback via POST /chats/{chat_id}/messages/{message_id}/feedback."""
    if not chat_id or not message_id:
        return False
    try:
        resp = requests.post(
            f"{API_BASE_URL}/chats/{chat_id.strip()}/messages/{message_id.strip()}/feedback",
            json={"rating": rating},
            headers=get_auth_headers(),
            timeout=4.0
        )
        return resp.status_code == 200
    except requests.RequestException:
        return False


def api_get_current_banner() -> dict:
    """Fetch rotating showcase banner from backend /banner/current (changes every 2s)."""
    try:
        resp = requests.get(f"{API_BASE_URL}/banner/current", timeout=2.0)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return {
        "title": "Next-Gen Cyberpunk AI",
        "subtitle": "Explore cutting-edge neural architectures and intelligent UI",
        "image_url": "/static/slide1.png",
        "action_text": "Try Cyberpunk AI",
        "prompt": "Explain cutting-edge neural architectures and intelligent UI."
    }


def api_delete_message(chat_id_or_msg_id: str, message_id: Optional[str] = None) -> bool:
    """DELETE /chats/{chat_id}/messages/{message_id} — Delete an individual message."""
    try:
        if message_id is None:
            # Called with single arg: message_id
            m_id = chat_id_or_msg_id
            c_id = st.session_state.get("current_chat_id", "")
        else:
            c_id = chat_id_or_msg_id
            m_id = message_id

        if not m_id:
            return False

        if c_id:
            url = f"{API_BASE_URL}/chats/{c_id.strip()}/messages/{m_id.strip()}"
        else:
            url = f"{API_BASE_URL}/chats/messages/{m_id.strip()}"

        resp = requests.delete(
            url,
            headers=get_auth_headers(),
            timeout=6.0,
        )
        return resp.status_code == 200
    except requests.RequestException:
        return False


def api_get_google_oauth_url(redirect_uri: str = "http://localhost:8501") -> dict:
    """Fetch official Google OAuth 2.0 authorization URL from backend."""
    try:
        resp = requests.get(
            f"{API_BASE_URL}/user/google/oauth-url",
            params={"redirect_uri": redirect_uri},
            timeout=5.0
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
    except Exception:
        pass

    client_id = "709750316725-1m6lg33530dvgg9ca7bo5g8ujugt09li.apps.googleusercontent.com"
    fallback_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={client_id}&"
        f"redirect_uri={redirect_uri}&"
        f"response_type=code&"
        f"scope=openid%20email%20profile&"
        f"access_type=offline&"
        f"prompt=select_account"
    )
    return {"success": True, "data": {"oauth_url": fallback_url, "client_id": client_id}}


def api_google_oauth_callback(code: str, redirect_uri: str = "http://localhost:8501") -> dict:
    """Exchange OAuth authorization code for JWT token and user profile."""
    try:
        resp = requests.post(
            f"{API_BASE_URL}/user/google/callback",
            json={"code": code.strip(), "redirect_uri": redirect_uri},
            timeout=15.0
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        try:
            detail = resp.json().get("detail", "Google OAuth exchange failed")
        except Exception:
            detail = resp.text
        return {"success": False, "error": detail}
    except requests.RequestException as e:
        return {"success": False, "error": f"Backend connection error: {str(e)}"}


def api_get_account_me(auth_token: str = None) -> dict:
    tok = auth_token or st.session_state.get("auth_token")
    if not tok:
        return {"success": False, "error": "Not authenticated"}
    try:
        resp = requests.get(f"{API_BASE_URL}/api/account/me", headers={"Authorization": f"Bearer {tok}"}, timeout=6.0)
        return {"success": resp.status_code == 200, "data": resp.json() if resp.status_code == 200 else {}}
    except Exception as e:
        return {"success": False, "error": str(e)}


def api_get_account_profile(auth_token: str = None) -> dict:
    tok = auth_token or st.session_state.get("auth_token")
    if not tok:
        return {"success": False, "error": "Not authenticated"}
    try:
        resp = requests.get(f"{API_BASE_URL}/api/account/profile", headers={"Authorization": f"Bearer {tok}"}, timeout=6.0)
        return {"success": resp.status_code == 200, "data": resp.json() if resp.status_code == 200 else {}}
    except Exception as e:
        return {"success": False, "error": str(e)}


def api_patch_account_profile(name: str, surname: str, gender: str, auth_token: str = None) -> dict:
    tok = auth_token or st.session_state.get("auth_token")
    if not tok:
        return {"success": False, "error": "Not authenticated"}
    try:
        resp = requests.patch(
            f"{API_BASE_URL}/api/account/profile",
            json={"name": name.strip(), "surname": surname.strip(), "gender": gender.strip()},
            headers={"Authorization": f"Bearer {tok}"},
            timeout=6.0
        )
        return {"success": resp.status_code == 200, "data": resp.json() if resp.status_code == 200 else {}}
    except Exception as e:
        return {"success": False, "error": str(e)}


def api_patch_account_preferences(theme: Optional[str] = None, language: Optional[str] = None, default_model: Optional[str] = None, auth_token: str = None) -> dict:
    tok = auth_token or st.session_state.get("auth_token")
    if not tok:
        return {"success": False, "error": "Not authenticated"}
    payload = {}
    if theme: payload["theme"] = theme
    if language: payload["language"] = language
    if default_model: payload["default_model"] = default_model
    try:
        resp = requests.patch(f"{API_BASE_URL}/api/account/preferences", json=payload, headers={"Authorization": f"Bearer {tok}"}, timeout=6.0)
        return {"success": resp.status_code == 200, "data": resp.json() if resp.status_code == 200 else {}}
    except Exception as e:
        return {"success": False, "error": str(e)}


def api_account_logout(auth_token: str = None) -> dict:
    tok = auth_token or st.session_state.get("auth_token")
    if not tok:
        return {"success": True}
    try:
        requests.post(f"{API_BASE_URL}/api/account/logout", headers={"Authorization": f"Bearer {tok}"}, timeout=4.0)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


def api_get_help() -> dict:
    try:
        resp = requests.get(f"{API_BASE_URL}/api/help", timeout=5.0)
        return {"success": resp.status_code == 200, "data": resp.json() if resp.status_code == 200 else {}}
    except Exception as e:
        return {"success": False, "error": str(e)}


# -------------------------------------------------------------
# Library, Plugins & Explore Client Helpers
# -------------------------------------------------------------
def api_get_user_files(user_id: Optional[str] = None) -> dict:
    """Fetch user's uploaded library files from backend."""
    try:
        params = {}
        if user_id:
            params["user_id"] = str(user_id).strip()
        resp = requests.get(f"{API_BASE_URL}/chats/files", params=params, headers=get_auth_headers(), timeout=8.0)
        if resp.status_code == 200:
            return resp.json()
        return {"success": False, "error": _error_detail(resp, "Failed to load files"), "files": []}
    except requests.RequestException as exc:
        return {"success": False, "error": str(exc), "files": []}


def api_delete_file(file_id: str, user_id: Optional[str] = None) -> dict:
    """Delete an uploaded file from MongoDB and disk."""
    try:
        params = {}
        if user_id:
            params["user_id"] = str(user_id).strip()
        resp = requests.delete(f"{API_BASE_URL}/chats/files/{file_id.strip()}", params=params, headers=get_auth_headers(), timeout=8.0)
        if resp.status_code == 200:
            return resp.json()
        return {"success": False, "error": _error_detail(resp, "Delete failed")}
    except requests.RequestException as exc:
        return {"success": False, "error": str(exc)}


def api_get_library_templates() -> dict:
    """Fetch curated prompt templates from backend."""
    try:
        resp = requests.get(f"{API_BASE_URL}/features/library", timeout=6.0)
        if resp.status_code == 200:
            return resp.json()
        return {"success": False, "items": []}
    except requests.RequestException:
        return {"success": False, "items": []}


def api_get_plugins_list() -> dict:
    """Fetch available AI plugins and integrations."""
    try:
        resp = requests.get(f"{API_BASE_URL}/features/plugins", timeout=6.0)
        if resp.status_code == 200:
            return resp.json()
        return {"success": False, "plugins": []}
    except requests.RequestException:
        return {"success": False, "plugins": []}


def api_execute_plugin(plugin_id: str, query: str = "", code: str = "", api_url: str = "", token: str = "") -> dict:
    """Execute a real action through a connected plugin (real web search, code runner, or API ping)."""
    try:
        payload = {
            "plugin_id": plugin_id.strip(),
            "query": query,
            "code": code,
            "api_url": api_url,
            "token": token
        }
        resp = requests.post(f"{API_BASE_URL}/features/plugins/execute", json=payload, timeout=12.0)
        if resp.status_code == 200:
            return resp.json()
        return {"success": False, "error": _error_detail(resp, "Execution failed")}
    except requests.RequestException as exc:
        return {"success": False, "error": str(exc)}


def api_get_explore_features() -> dict:
    """Fetch curated GPT assistants and tools."""
    try:
        resp = requests.get(f"{API_BASE_URL}/features/explore", timeout=6.0)
        if resp.status_code == 200:
            return resp.json()
        return {"success": False, "gpts": []}
    except requests.RequestException:
        return {"success": False, "gpts": []}

# -------------------------------------------------------------
# Persistent Chat Draft APIs (/drafts/*)
# -------------------------------------------------------------
def api_save_draft(chat_id: str, draft_text: str) -> dict:
    """PUT /drafts/{chat_id} — Save or update chat draft in MongoDB."""
    try:
        clean_cid = (chat_id or "new").strip()
        resp = requests.put(
            f"{API_BASE_URL}/drafts/{clean_cid}",
            json={"draft_text": draft_text},
            headers=get_auth_headers(),
            timeout=5.0
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Failed to save draft")}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}


def api_get_draft(chat_id: str) -> dict:
    """GET /drafts/{chat_id} — Retrieve chat draft for authenticated user from MongoDB."""
    try:
        clean_cid = (chat_id or "new").strip()
        resp = requests.get(
            f"{API_BASE_URL}/drafts/{clean_cid}",
            headers=get_auth_headers(),
            timeout=5.0
        )
        if resp.status_code == 200:
            data = resp.json()
            return {"success": True, "draft_text": data.get("draft_text", ""), "exists": True, "data": data}
        elif resp.status_code == 404:
            return {"success": True, "draft_text": "", "exists": False}
        return {"success": False, "draft_text": "", "error": _error_detail(resp, "Failed to load draft")}
    except requests.RequestException as e:
        return {"success": False, "draft_text": "", "error": str(e)}


def api_delete_draft(chat_id: str) -> dict:
    """DELETE /drafts/{chat_id} — Delete chat draft from MongoDB."""
    try:
        clean_cid = (chat_id or "new").strip()
        resp = requests.delete(
            f"{API_BASE_URL}/drafts/{clean_cid}",
            headers=get_auth_headers(),
            timeout=5.0
        )
        if resp.status_code == 200:
            return {"success": True, "data": resp.json()}
        return {"success": False, "error": _error_detail(resp, "Failed to delete draft")}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}


def api_get_all_drafts() -> dict:
    """GET /drafts — Retrieve all drafts for authenticated user."""
    try:
        resp = requests.get(
            f"{API_BASE_URL}/drafts",
            headers=get_auth_headers(),
            timeout=5.0
        )
        if resp.status_code == 200:
            return {"success": True, "drafts": resp.json()}
        return {"success": False, "drafts": [], "error": _error_detail(resp, "Failed to load drafts")}
    except requests.RequestException as e:
        return {"success": False, "drafts": [], "error": str(e)}

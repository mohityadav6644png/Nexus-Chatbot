import sys
import os
import json
import time
import hashlib
from typing import Optional

# -------------------------------------------------------------
# 0. Windows asyncio Proactor ConnectionResetError [WinError 10054] Fix
# -------------------------------------------------------------
if sys.platform == "win32":
    import asyncio
    import socket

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

import streamlit as st

# -------------------------------------------------------------
# 1. Page Configuration
# -------------------------------------------------------------
st.set_page_config(
    page_title="NEXUS AI // Cyber ChatBot",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------------------------------------
# 2. Dynamic API Base URL & Modular Imports
# -------------------------------------------------------------
try:
    from config import API_BASE_URL
except ImportError:
    API_BASE_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")

import importlib
import theme
importlib.reload(theme)
from theme import apply_main_theme

import api_client
importlib.reload(api_client)
from api_client import (
    check_backend_health,
    api_user_login,
    api_user_register,
    api_verify_email,
    api_request_verification_otp,
    api_forgot_password,
    api_reset_password,
    api_google_auth,
    api_get_google_oauth_url,
    api_google_oauth_callback,
    api_get_shared_chat
)

from components import (
    copy_handler,
    action_bar,
    auth_gateway,
    profile_dialogs,
    sidebar,
    chat_view,
    share_dialog,
    library_view,
    plugins_view,
    explore_view
)
importlib.reload(copy_handler)
importlib.reload(action_bar)
importlib.reload(auth_gateway)
importlib.reload(profile_dialogs)
importlib.reload(sidebar)
importlib.reload(chat_view)
importlib.reload(share_dialog)
importlib.reload(library_view)
importlib.reload(plugins_view)
importlib.reload(explore_view)


from components.auth_gateway import render_auth_gateway
from components.profile_dialogs import (
    show_personalization_dialog,
    show_profile_dialog,
    show_settings_dialog,
    show_help_dialog,
    AVAILABLE_MODELS
)
from components.sidebar import render_sidebar
from components.chat_view import render_chat_view
from components.library_view import render_library_view
from components.plugins_view import render_plugins_view
from components.explore_view import render_explore_view

# -------------------------------------------------------------
# 3. File Paths & Storage
# -------------------------------------------------------------
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

PROFILE_DATA_FILE = os.path.join(os.path.dirname(__file__), "user_profile.json")
USER_AVATAR_FILE = os.path.join(ASSETS_DIR, "user_avatar.png")
TAB_SESSIONS_FILE = os.path.join(os.path.dirname(__file__), "tab_sessions.json")


def load_stored_profile() -> dict:
    """Load user profile details from local file or provide defaults."""
    if os.path.exists(PROFILE_DATA_FILE):
        try:
            with open(PROFILE_DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "first_name": "Shivkant",
        "surname": "Shrivas",
        "gender": "Male"
    }


def save_stored_profile(profile_data: dict):
    """Save user profile details to local file."""
    try:
        with open(PROFILE_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=2)
    except Exception as e:
        print(f"Error saving profile: {e}")


def load_all_tab_sessions() -> dict:
    if os.path.exists(TAB_SESSIONS_FILE):
        try:
            with open(TAB_SESSIONS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_tab_session(sid: str, session_data: dict):
    if not sid:
        return
    try:
        data = load_all_tab_sessions()
        session_data["_timestamp"] = time.time()
        data[sid] = session_data
        cutoff = time.time() - (7 * 86400)
        data = {k: v for k, v in data.items() if v.get("_timestamp", 0) > cutoff}
        with open(TAB_SESSIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error saving tab session: {e}")


def get_tab_session(sid: str) -> Optional[dict]:
    if not sid:
        return None
    data = load_all_tab_sessions()
    return data.get(sid)


def remove_tab_session(sid: str):
    if not sid:
        return
    try:
        data = load_all_tab_sessions()
        if sid in data:
            del data[sid]
            with open(TAB_SESSIONS_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
    except Exception:
        pass


def make_session_id(user_id: str, auth_token: str) -> str:
    raw = f"{user_id}:{auth_token}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


# -------------------------------------------------------------
# 4. Session State Initialization
# -------------------------------------------------------------
default_profile = load_stored_profile()
tab_sid = st.query_params.get("sid", "")

if "is_authenticated" not in st.session_state:
    if tab_sid:
        saved_sess = get_tab_session(tab_sid)
        if saved_sess and saved_sess.get("auth_token") and saved_sess.get("user_id") and saved_sess.get("user_id") != "guest_user":
            st.session_state.is_authenticated = True
            st.session_state.auth_token = saved_sess["auth_token"]
            st.session_state.user_id = saved_sess["user_id"]
            st.session_state.user_email = saved_sess.get("user_email", "")
            st.session_state.user_full_name = saved_sess.get("user_full_name", "User")
            st.session_state.user_first_name = saved_sess.get("user_first_name", "User")
            st.session_state.user_surname = saved_sess.get("user_surname", "")
            st.session_state.is_email_verified = saved_sess.get("is_email_verified", True)
        else:
            try:
                st.query_params.clear()
            except Exception:
                pass
            st.session_state.is_authenticated = False
    else:
        st.session_state.is_authenticated = False

if st.session_state.get("is_authenticated") and st.session_state.get("auth_token") and st.session_state.get("user_id") != "guest_user":
    if not st.query_params.get("sid"):
        cur_sid = make_session_id(st.session_state.user_id, st.session_state.auth_token)
        st.query_params["sid"] = cur_sid

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"

if "auth_token" not in st.session_state:
    st.session_state.auth_token = None

if "user_id" not in st.session_state:
    st.session_state.user_id = ""

if "user_email" not in st.session_state:
    st.session_state.user_email = ""

if "user_full_name" not in st.session_state:
    st.session_state.user_full_name = ""

if "is_email_verified" not in st.session_state:
    st.session_state.is_email_verified = False

if "user_first_name" not in st.session_state:
    st.session_state.user_first_name = default_profile.get("first_name", "User")

if "user_surname" not in st.session_state:
    st.session_state.user_surname = default_profile.get("surname", "")

if "user_gender" not in st.session_state:
    st.session_state.user_gender = default_profile.get("gender", "Male")

if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

if "current_chat_title" not in st.session_state:
    st.session_state.current_chat_title = "New Conversation"

if "chats" not in st.session_state:
    st.session_state.chats = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_model" not in st.session_state:
    st.session_state.selected_model = "openai/gpt-4o-mini"

if "thinking_mode" not in st.session_state:
    st.session_state.thinking_mode = False

if "app_theme" not in st.session_state:
    st.session_state.app_theme = "dark"

if "app_language" not in st.session_state:
    st.session_state.app_language = "English"

# -------------------------------------------------------------
# 5. Public Shared Chat View (When ?share=ID is opened)
# -------------------------------------------------------------
share_id = st.query_params.get("share")
if share_id:
    apply_main_theme()
    st.markdown('<h2 style="color: #ffffff; margin-bottom: 4px;">Shared Conversation</h2>', unsafe_allow_html=True)
    shared_res = api_get_shared_chat(share_id)
    if shared_res.get("success"):
        s_data = shared_res["data"]
        st.markdown(f'<div style="color: #9ca3af; font-size: 0.9rem; margin-bottom: 16px;"><strong>{s_data.get("title", "Conversation")}</strong> • Created: {s_data.get("created_at", "Recently")}</div>', unsafe_allow_html=True)
        st.markdown('<div style="height: 1px; background: rgba(255,255,255,0.1); margin-bottom: 20px;"></div>', unsafe_allow_html=True)
        for msg in s_data.get("messages", []):
            role = msg.get("role", "assistant")
            content = msg.get("content", "")
            with st.chat_message(role):
                st.markdown(content)
    else:
        st.error(f"Could not load shared conversation: {shared_res.get('error')}")

    if st.button("← Back to ChatGPT", key="btn_back_from_shared"):
        st.query_params.clear()
        st.rerun()
    st.stop()

# -------------------------------------------------------------
# 6. Backend Connectivity Check
# -------------------------------------------------------------
backend_online = check_backend_health()

# -------------------------------------------------------------
# 7. Unauthenticated User Flow (Auth Gateway)
# -------------------------------------------------------------
if not st.session_state.is_authenticated:
    render_auth_gateway(
        backend_online=backend_online,
        api_user_login=api_user_login,
        api_user_register=api_user_register,
        api_verify_email=api_verify_email,
        api_resend_otp=api_request_verification_otp,
        api_forgot_password=api_forgot_password,
        api_reset_password=api_reset_password,
        api_google_auth=api_google_auth,
        api_get_google_oauth_url=api_get_google_oauth_url,
        api_google_oauth_callback=api_google_oauth_callback,
        save_tab_session=save_tab_session,
        remove_tab_session=remove_tab_session,
        make_session_id=make_session_id,
        assets_dir=ASSETS_DIR
    )

# -------------------------------------------------------------
# 8. Authenticated Application Flow
# -------------------------------------------------------------
# Inject main theme
apply_main_theme()

# Profile Dialogs (Settings, Profile, Personalization, Help)
if st.session_state.get("personalization_dialog_open"):
    show_personalization_dialog()
if st.session_state.get("profile_dialog_open"):
    show_profile_dialog()
if st.session_state.get("settings_dialog_open"):
    show_settings_dialog()
if st.session_state.get("help_dialog_open"):
    show_help_dialog()

# Render Sidebar (Navigation, Chat history, User profile popover)
render_sidebar(
    save_stored_profile=save_stored_profile,
    remove_tab_session=remove_tab_session,
    user_avatar_file=USER_AVATAR_FILE,
    backend_online=backend_online
)

# Render Main Content View based on Navigation (Chat, Library, Plugins, Explore)
active_nav = st.session_state.get("active_nav", "chat")

if active_nav == "library":
    render_library_view()
elif active_nav == "plugins":
    render_plugins_view()
elif active_nav == "explore":
    render_explore_view()
else:
    render_chat_view(
        backend_online=backend_online,
        assets_dir=ASSETS_DIR,
        user_avatar_file=USER_AVATAR_FILE
    )
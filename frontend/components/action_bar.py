"""ChatGPT Authentic Message Action Bar Component.

Contains native Streamlit interactive actions for AI replies:
- Copy: Copies AI reply to clipboard with visual confirmation
- Like / Thumbs Up: Submits positive feedback to server/database (turns BLUE when active)
- Dislike / Thumbs Down: Submits negative feedback to server/database (turns BLUE when active)
- Speak Aloud (TTS): Reads reply out loud via high-quality natural voice synthesis (gTTS)
- Regenerate: Re-runs AI response generation for fresh answer via server API
- Share: Generates public share link via backend API and database
- Delete: Removes message from session and server
"""
import os
import io
import json
from typing import Optional, Dict
import streamlit as st
import streamlit.components.v1 as components

try:
    from config import API_BASE_URL
except ImportError:
    API_BASE_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")

from api_client import (
    api_submit_message_feedback,
    api_regenerate_message,
    api_share_chat,
    api_delete_message
)
from components.copy_handler import copy_to_clipboard
from components.share_dialog import open_share_dialog



def render_action_bar_styles():
    """Inject action bar CSS styles (Vibrant Blue for active feedback, minimalist ChatGPT layout, polished vertical three-dot popover menu)."""
    st.markdown('''
<style>

/* User Prompt Action Toolbar (Compact 4px gap, ultra-tight vertical spacing right under chat text bubble) */
div[data-testid="stChatMessage"]:has(.chat-role-user-tag) [data-testid="stChatMessageContent"],
div[data-testid="stChatMessage"]:has(.chat-role-user-tag) [data-testid="stChatMessageContent"] div[data-testid="stVerticalBlock"],
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) [data-testid="stChatMessageContent"],
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) [data-testid="stChatMessageContent"] div[data-testid="stVerticalBlock"] {
    gap: 2px !important;
    row-gap: 2px !important;
    margin: 0 !important;
    padding: 0 !important;
}

div[data-testid="stChatMessage"]:has(.chat-role-user-tag) [data-testid="stChatMessageContent"] > div,
div[data-testid="stChatMessage"]:has(.chat-role-user-tag) [data-testid="stChatMessageContent"] div[data-testid="stVerticalBlock"] > div,
div[data-testid="stChatMessage"]:has(.chat-role-user-tag) .element-container {
    margin-top: 0 !important;
    margin-bottom: 0 !important;
    padding-top: 0 !important;
    padding-bottom: 0 !important;
}

div[data-testid="stChatMessage"]:has(.chat-role-user-tag) div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]),
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]) {
    display: inline-flex !important;
    flex-direction: row !important;
    justify-content: flex-end !important;
    align-items: center !important;
    gap: 4px !important;
    margin-top: 2px !important;
    margin-bottom: 0 !important;
    padding: 0 !important;
    width: auto !important;
    margin-left: auto !important;
}

div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]) div[data-testid="column"] {
    width: 30px !important;
    min-width: 30px !important;
    max-width: 30px !important;
    flex: 0 0 30px !important;
    padding: 0 !important;
    margin: 0 !important;
}

div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]) div[data-testid="column"] > div[data-testid="stButton"] > button,
div[class*="st-key-act_user_"] button {
    width: 30px !important;
    height: 30px !important;
    min-height: 30px !important;
    max-height: 30px !important;
    padding: 0 !important;
    border-radius: 6px !important;
    background: transparent !important;
    background-color: transparent !important;
    border: 1px solid transparent !important;
    color: #9ca3af !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: all 0.15s ease !important;
    box-shadow: none !important;
    outline: none !important;
    cursor: pointer !important;
}

div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]) div[data-testid="column"] > div[data-testid="stButton"] > button:hover,
div[class*="st-key-act_user_"] button:hover {
    background: rgba(255, 255, 255, 0.08) !important;
    background-color: rgba(255, 255, 255, 0.08) !important;
    border-color: rgba(255, 255, 255, 0.12) !important;
    color: #ececec !important;
}

div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]) div[data-testid="column"] > div[data-testid="stButton"] > button [data-testid="stIconMaterial"],
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]) div[data-testid="column"] > div[data-testid="stButton"] > button svg,
div[class*="st-key-act_user_"] button [data-testid="stIconMaterial"],
div[class*="st-key-act_user_"] button svg {
    font-size: 18px !important;
    width: 18px !important;
    height: 18px !important;
    line-height: 1 !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    color: #9ca3af !important;
}

div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]) div[data-testid="column"] > div[data-testid="stButton"] > button:hover [data-testid="stIconMaterial"],
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_user_"]) div[data-testid="column"] > div[data-testid="stButton"] > button:hover svg,
div[class*="st-key-act_user_"] button:hover [data-testid="stIconMaterial"],
div[class*="st-key-act_user_"] button:hover svg {
    color: #ececec !important;
}

/* ChatGPT Action Bar Row */
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]),
div[data-testid="stHorizontalBlock"].cg-action-bar-row {
    display: flex !important;
    align-items: center !important;
    gap: 2px !important;
    margin-top: 6px !important;
    margin-bottom: 4px !important;
    padding: 0 !important;
}

div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[data-testid="column"]:not(:has([data-testid="stSpinner"])):not(:has([data-testid="stAlert"])),
div[data-testid="stHorizontalBlock"].cg-action-bar-row div[data-testid="column"]:not(:has([data-testid="stSpinner"])):not(:has([data-testid="stAlert"])) {
    width: auto !important;
    min-width: 32px !important;
    max-width: 36px !important;
    flex: 0 0 auto !important;
    padding: 0 !important;
}

/* Allow column with spinner or alert to expand with full width */
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[data-testid="column"]:has([data-testid="stSpinner"]),
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[data-testid="column"]:has([data-testid="stAlert"]) {
    width: auto !important;
    min-width: 240px !important;
    max-width: 100% !important;
    flex: 1 1 auto !important;
}

/* Spinner & Loading Status Indicator Alignment & Responsiveness */
div[data-testid="stSpinner"],
div[data-testid="stAlert"]:has([data-testid="stSpinner"]) {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: flex-start !important;
    gap: 8px !important;
    width: fit-content !important;
    max-width: 100% !important;
    min-width: 200px !important;
    margin: 4px 0 !important;
    padding: 6px 12px !important;
    background: rgba(255, 255, 255, 0.05) !important;
    border-radius: 8px !important;
    box-sizing: border-box !important;
    overflow: visible !important;
}

div[data-testid="stSpinner"] > div,
div[data-testid="stSpinner"] span,
div[data-testid="stSpinner"] p,
div[data-testid="stSpinner"] div[data-testid="stMarkdownContainer"],
div[data-testid="stSpinner"] div[data-testid="stMarkdownContainer"] p {
    white-space: normal !important;
    word-break: normal !important;
    overflow-wrap: normal !important;
    margin: 0 !important;
    padding: 0 !important;
    display: inline-block !important;
    color: #ececec !important;
    font-size: 0.88rem !important;
    line-height: 1.4 !important;
}

div[data-testid="stSpinner"] svg,
div[data-testid="stSpinner"] [data-testid="stIconMaterial"] {
    flex-shrink: 0 !important;
    width: 16px !important;
    height: 16px !important;
}

/* Primary Action Bar Toolbar Buttons (30x30 icon buttons) */
div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) > div[data-testid="column"] > div[data-testid="stButton"] > button,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[class*="st-key-act_cp_"] button,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[class*="st-key-act_like_"] button,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[class*="st-key-act_dislike_"] button,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[class*="st-key-act_speak_"] button,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[class*="st-key-act_regen_"] button,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[class*="st-key-act_share_"] button,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[class*="st-key-act_del_"] button {
    width: 30px !important;
    height: 30px !important;
    min-height: 30px !important;
    max-height: 30px !important;
    padding: 0 !important;
    border-radius: 6px !important;
    background: transparent !important;
    background-color: transparent !important;
    border: 1px solid transparent !important;
    color: #9ca3af !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: all 0.15s ease !important;
    box-shadow: none !important;
    outline: none !important;
    cursor: pointer !important;
}

div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button [data-testid="stIconMaterial"],
div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button svg,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[data-testid="stButton"] > button [data-testid="stIconMaterial"],
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[data-testid="stButton"] > button svg {
    font-size: 18px !important;
    width: 18px !important;
    height: 18px !important;
    line-height: 1 !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
}

div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button:hover,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) > div[data-testid="column"] > div[data-testid="stButton"] > button:hover {
    color: #ffffff !important;
    background: rgba(255, 255, 255, 0.12) !important;
    background-color: rgba(255, 255, 255, 0.12) !important;
    border: 1px solid transparent !important;
}

div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) div[class*="st-key-act_del_"] button:hover {
    color: #ef4444 !important;
    background: rgba(239, 68, 68, 0.14) !important;
    background-color: rgba(239, 68, 68, 0.14) !important;
    border: 1px solid transparent !important;
}

div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button:active,
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-act_"]) > div[data-testid="column"] > div[data-testid="stButton"] > button:active {
    transform: scale(0.92) !important;
}

/* User requirement: When Like or Dislike is active, turn icon BLUE (#3b82f6) */
div[class*="st-key-act_like_active_"] button,
div[class*="st-key-act_like_active_"] button *,
div[class*="st-key-act_like_active_"] [data-testid="stIconMaterial"],
div[class*="st-key-act_like_active_"] svg {
    color: #3b82f6 !important;
    -webkit-text-fill-color: #3b82f6 !important;
    stroke: #3b82f6 !important;
    fill: #3b82f6 !important;
}

div[class*="st-key-act_like_active_"] button {
    background: rgba(59, 130, 246, 0.20) !important;
    background-color: rgba(59, 130, 246, 0.20) !important;
    border: 1px solid rgba(59, 130, 246, 0.50) !important;
}

div[class*="st-key-act_like_active_"] button:hover,
div[class*="st-key-act_like_active_"] button:hover * {
    color: #3b82f6 !important;
    -webkit-text-fill-color: #3b82f6 !important;
    background: rgba(59, 130, 246, 0.32) !important;
    background-color: rgba(59, 130, 246, 0.32) !important;
}

div[class*="st-key-act_dislike_active_"] button,
div[class*="st-key-act_dislike_active_"] button *,
div[class*="st-key-act_dislike_active_"] [data-testid="stIconMaterial"],
div[class*="st-key-act_dislike_active_"] svg {
    color: #3b82f6 !important;
    -webkit-text-fill-color: #3b82f6 !important;
    stroke: #3b82f6 !important;
    fill: #3b82f6 !important;
}

div[class*="st-key-act_dislike_active_"] button {
    background: rgba(59, 130, 246, 0.20) !important;
    background-color: rgba(59, 130, 246, 0.20) !important;
    border: 1px solid rgba(59, 130, 246, 0.50) !important;
}

div[class*="st-key-act_dislike_active_"] button:hover,
div[class*="st-key-act_dislike_active_"] button:hover * {
    color: #3b82f6 !important;
    -webkit-text-fill-color: #3b82f6 !important;
    background: rgba(59, 130, 246, 0.32) !important;
    background-color: rgba(59, 130, 246, 0.32) !important;
}

div[class*="st-key-act_speak_active_"] button,
div[class*="st-key-act_speak_active_"] button *,
div[class*="st-key-act_speak_active_"] [data-testid="stIconMaterial"] {
    color: #3b82f6 !important;
    -webkit-text-fill-color: #3b82f6 !important;
    stroke: #3b82f6 !important;
}

div[class*="st-key-act_speak_active_"] button {
    background: rgba(59, 130, 246, 0.20) !important;
    background-color: rgba(59, 130, 246, 0.20) !important;
    border: 1px solid rgba(59, 130, 246, 0.50) !important;
}
</style>
''', unsafe_allow_html=True)


def generate_speech_audio(text: str) -> Optional[bytes]:
    """Convert text to speech audio bytes using gTTS (Hindi/English detection)."""
    clean_text = text.replace("```", "").replace("*", "").replace("#", "").strip()
    if not clean_text:
        return None
    truncated = clean_text[:600]
    has_hindi = any('\u0900' <= char <= '\u097F' for char in truncated)
    lang = 'hi' if has_hindi else 'en'
    try:
        from gtts import gTTS
        fp = io.BytesIO()
        tts = gTTS(text=truncated, lang=lang)
        tts.write_to_fp(fp)
        return fp.getvalue()
    except Exception as e:
        print("TTS error:", e)
        return None


def render_chatgpt_action_bar(
    chat_id: Optional[str],
    msg: Dict,
    content: str,
    index: int
):
    """Render authentic ChatGPT native action bar with live working buttons."""
    msg_id = str(msg.get("id") or f"idx_{index}")
    fb_state_key = f"fb_{msg_id}"
    if fb_state_key not in st.session_state:
        st.session_state[fb_state_key] = msg.get("feedback")
    elif msg.get("feedback") is not None and st.session_state[fb_state_key] is None:
        st.session_state[fb_state_key] = msg.get("feedback")
        
    current_feedback = st.session_state[fb_state_key]

    like_active = (current_feedback == "like")
    dislike_active = (current_feedback == "dislike")
    audio_key = f"audio_bytes_{msg_id}"
    is_speaking = (audio_key in st.session_state)

    like_key = f"act_like_active_{msg_id}" if like_active else f"act_like_{msg_id}"
    dislike_key = f"act_dislike_active_{msg_id}" if dislike_active else f"act_dislike_{msg_id}"
    speak_key = f"act_speak_active_{msg_id}" if is_speaking else f"act_speak_{msg_id}"

    # Render scoped active style for this message to guarantee blue active color
    if like_active:
        st.markdown(f'''
        <style>
        div[class*="st-key-act_like_active_{msg_id}"] button,
        div[class*="st-key-act_like_active_{msg_id}"] button *,
        div[class*="st-key-act_like_active_{msg_id}"] [data-testid="stIconMaterial"] {{
            color: #3b82f6 !important;
            -webkit-text-fill-color: #3b82f6 !important;
            fill: #3b82f6 !important;
            stroke: #3b82f6 !important;
        }}
        div[class*="st-key-act_like_active_{msg_id}"] button {{
            background: rgba(59, 130, 246, 0.20) !important;
            background-color: rgba(59, 130, 246, 0.20) !important;
            border: 1px solid rgba(59, 130, 246, 0.50) !important;
        }}
        </style>
        ''', unsafe_allow_html=True)
    elif dislike_active:
        st.markdown(f'''
        <style>
        div[class*="st-key-act_dislike_active_{msg_id}"] button,
        div[class*="st-key-act_dislike_active_{msg_id}"] button *,
        div[class*="st-key-act_dislike_active_{msg_id}"] [data-testid="stIconMaterial"] {{
            color: #3b82f6 !important;
            -webkit-text-fill-color: #3b82f6 !important;
            fill: #3b82f6 !important;
            stroke: #3b82f6 !important;
        }}
        div[class*="st-key-act_dislike_active_{msg_id}"] button {{
            background: rgba(59, 130, 246, 0.20) !important;
            background-color: rgba(59, 130, 246, 0.20) !important;
            border: 1px solid rgba(59, 130, 246, 0.50) !important;
        }}
        </style>
        ''', unsafe_allow_html=True)

    do_speak = False
    do_regen = False
    do_share = False
    do_del = False

    # Render CSS class wrapper for compact action bar layout
    st.markdown('<div class="cg-action-bar-row">', unsafe_allow_html=True)
    c_copy, c_like, c_dislike, c_speak, c_regen, c_share, c_del, _ = st.columns(
        [1, 1, 1, 1, 1, 1, 1, 18]
    )

    with c_copy:
        if st.button("", icon=":material/content_copy:", key=f"act_cp_{msg_id}", help="Copy response", type="tertiary"):
            copy_to_clipboard(content, message="Copied!")

    with c_like:
        if st.button("", icon=":material/thumb_up:", key=like_key, help="Good response", type="tertiary"):
            new_rating = None if like_active else "like"
            st.session_state[fb_state_key] = new_rating
            msg["feedback"] = new_rating
            if chat_id and msg_id and not str(msg_id).startswith("idx_"):
                api_submit_message_feedback(chat_id, str(msg_id), new_rating)
            if new_rating == "like":
                st.toast("Marked as Good response 👍 (Saved to DB)", icon="👍")
            else:
                st.toast("Feedback removed", icon="ℹ️")
            st.rerun()

    with c_dislike:
        if st.button("", icon=":material/thumb_down:", key=dislike_key, help="Bad response", type="tertiary"):
            new_rating = None if dislike_active else "dislike"
            st.session_state[fb_state_key] = new_rating
            msg["feedback"] = new_rating
            if chat_id and msg_id and not str(msg_id).startswith("idx_"):
                api_submit_message_feedback(chat_id, str(msg_id), new_rating)
            if new_rating == "dislike":
                st.toast("Marked as Bad response 👎 (Saved to DB)", icon="👎")
            else:
                st.toast("Feedback removed", icon="ℹ️")
            st.rerun()

    with c_speak:
        if st.button("", icon=":material/volume_up:", key=speak_key, help="Read aloud", type="tertiary"):
            do_speak = True

    with c_regen:
        if st.button("", icon=":material/refresh:", key=f"act_regen_{msg_id}", help="Regenerate reply", type="tertiary"):
            do_regen = True

    with c_share:
        if st.button("", icon=":material/share:", key=f"act_share_{msg_id}", help="Share conversation", type="tertiary"):
            do_share = True

    with c_del:
        if st.button("", icon=":material/delete:", key=f"act_del_{msg_id}", help="Delete message", type="tertiary"):
            do_del = True

    st.markdown('</div>', unsafe_allow_html=True)

    # Full-width loading indicator / status area outside the 36px column constraint
    status_box = st.empty()

    if do_share:
        open_share_dialog(chat_id or "", str(msg_id or ""), content)

    if do_del:
        to_del_ids = []
        if msg_id and not str(msg_id).startswith("idx_"):
            to_del_ids.append(str(msg_id))

        # Find the index of this assistant reply in messages
        current_idx = None
        for i, m in enumerate(st.session_state.get("messages", [])):
            if (m.get("id") and str(m.get("id")) == str(msg_id)) or i == index:
                current_idx = i
                break

        # Also find and delete the preceding user prompt for this AI reply
        indices_to_remove = {current_idx} if current_idx is not None else set()
        if current_idx is not None and current_idx - 1 >= 0:
            prev_m = st.session_state.messages[current_idx - 1]
            if prev_m.get("role") == "user":
                indices_to_remove.add(current_idx - 1)
                u_id = prev_m.get("id")
                if u_id and not str(u_id).startswith("u_idx_"):
                    to_del_ids.append(str(u_id))

        # Delete from backend MongoDB database
        for did in to_del_ids:
            api_delete_message(did)

        # Update session state messages
        st.session_state.messages = [
            m for i, m in enumerate(st.session_state.get("messages", []))
            if i not in indices_to_remove and str(m.get("id")) != str(msg_id)
        ]
        st.toast("🗑️ Message and prompt deleted.")
        st.rerun()

    if do_speak:
        if is_speaking:
            st.session_state.pop(audio_key, None)
            st.toast("Speech stopped", icon="⏹️")
            st.rerun()
        else:
            with status_box:
                with st.spinner("Generating voice..."):
                    audio_bytes = generate_speech_audio(content)
                    if audio_bytes:
                        st.session_state[audio_key] = audio_bytes
                        st.toast("Reading response out loud... 🔊", icon="🔊")
                    else:
                        st.toast("Could not generate audio", icon="⚠️")
            st.rerun()

    if do_regen:
        if chat_id and msg_id:
            with status_box:
                with st.spinner("🔄 Regenerating AI response..."):
                    regen_res = api_regenerate_message(chat_id, msg_id)
                    new_reply = regen_res.get("reply") or (regen_res.get("data", {}).get("reply") if isinstance(regen_res.get("data"), dict) else None)
                    if new_reply:
                        msg["content"] = new_reply
                        for m in st.session_state.get("messages", []):
                            if str(m.get("id")) == str(msg_id):
                                m["content"] = new_reply
                                break
                        st.session_state.pop(audio_key, None)
                        st.toast("✨ Reply regenerated successfully!", icon="✨")
                        st.rerun()
                    else:
                        err_msg = regen_res.get("error") or "Could not regenerate reply."
                        st.toast(f"⚠️ {err_msg}", icon="⚠️")

    # Secondary interactive tray (Speech Audio Player)
    if audio_key in st.session_state:
        st.audio(st.session_state[audio_key], format="audio/mp3", autoplay=True)



def render_user_action_bar(
    chat_id: Optional[str],
    msg: Dict,
    content: str,
    index: int
):
    """Render authentic ChatGPT action bar under user prompts matching AI action bar style exactly."""
    msg_id = str(msg.get("id") or f"u_idx_{index}")

    c_edit, c_del, c_retry = st.columns(3)

    with c_edit:
        if st.button("", icon=":material/edit:", key=f"act_user_edit_{index}_{msg_id}", help="Edit prompt", type="tertiary"):
            st.session_state.editing_msg_idx = index
            st.session_state[f"edit_text_val_{index}"] = content
            st.rerun()

    with c_del:
        if st.button("", icon=":material/delete:", key=f"act_user_del_{index}_{msg_id}", help="Delete prompt", type="tertiary"):
            to_del_ids = []
            if msg.get("id"):
                to_del_ids.append(str(msg["id"]))
            if index + 1 < len(st.session_state.messages) and st.session_state.messages[index + 1].get("role") == "assistant":
                ai_m = st.session_state.messages[index + 1]
                if ai_m.get("id"):
                    to_del_ids.append(str(ai_m["id"]))
                st.session_state.messages.pop(index + 1)

            st.session_state.messages = [m for i, m in enumerate(st.session_state.messages) if i != index]
            for did in to_del_ids:
                if not did.startswith("u_idx_"):
                    api_delete_message(did)
            st.toast("🗑️ Prompt deleted.")
            st.rerun()

    with c_retry:
        if st.button("", icon=":material/refresh:", key=f"act_user_retry_{index}_{msg_id}", help="Resend prompt", type="tertiary"):
            if index + 1 < len(st.session_state.messages) and st.session_state.messages[index + 1].get("role") == "assistant":
                ai_m = st.session_state.messages[index + 1]
                if ai_m.get("id"):
                    api_delete_message(ai_m["id"])
                st.session_state.messages.pop(index + 1)
            st.session_state.messages = st.session_state.messages[:index]
            st.session_state._injected_prompt = content
            st.toast("🔄 Resending prompt...", icon="🔄")
            st.rerun()


# Legacy aliases so any existing calls continue working seamlessly
render_action_bar_engine = render_action_bar_styles

def get_chatgpt_action_bar_html(*args, **kwargs) -> str:
    return ""

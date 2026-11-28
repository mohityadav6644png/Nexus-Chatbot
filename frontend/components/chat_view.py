"""Main Chat Interface Component - Top header, messages stream, agenda slideshow, action bar, and chat input."""
import os
import time
import html
import base64
from typing import Optional, List, Dict
import requests
import json
import streamlit as st

try:
    from config import API_BASE_URL
except ImportError:
    API_BASE_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")

from components.profile_dialogs import _tr, AVAILABLE_MODELS, patch_profile_menu_data
import streamlit.components.v1 as components
from api_client import (
    send_chat_message,
    create_new_chat,
    fetch_chat_messages,
    fetch_user_chats,
    api_get_current_banner,
    api_delete_message,
    api_edit_message,
    api_regenerate_message,
    api_save_draft,
    api_get_draft,
    api_delete_draft,
    api_submit_message_feedback,
    api_share_chat,
    get_auth_headers
)


def get_agenda_slides_b64(assets_dir: str) -> list:
    """Load the 3 user slideshow images as base64 data URIs so they render visually without raw code."""
    files = ["slide1.png", "slide2.png", "slide3.png"]
    slides = []
    for idx, fn in enumerate(files, start=1):
        fp = os.path.join(assets_dir, fn)
        if os.path.exists(fp):
            try:
                with open(fp, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("utf-8")
                    slides.append(f"data:image/png;base64,{b64}")
                    continue
            except Exception:
                pass
        slides.append(f"{API_BASE_URL}/static/slide{idx}.png")
    return slides


from components.action_bar import render_action_bar_styles, render_chatgpt_action_bar, render_user_action_bar


def render_chat_view(
    backend_online: bool = True,
    assets_dir: Optional[str] = None,
    user_avatar_file: Optional[str] = None
):
    """Render the main ChatGPT chat view and input area."""
    if not assets_dir:
        assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
    if not user_avatar_file:
        user_avatar_file = os.path.join(assets_dir, "user_avatar.png")

    has_custom_avatar = os.path.exists(user_avatar_file)
    user_avatar_target = user_avatar_file if has_custom_avatar else "👨‍💻"
    chatgpt_logo_file = os.path.join(assets_dir, "chatgpt_logo.png")
    ai_avatar_target = chatgpt_logo_file if os.path.exists(chatgpt_logo_file) else "⚡"

    # Inject Action Bar Styles
    render_action_bar_styles()

    # 1. Top Navigation Bar (Centered ChatGPT Plus Branding, Clean & Prominent)
    st.markdown("""
        <div style="display: flex; align-items: center; justify-content: center; gap: 10px; height: 50px; margin: 0 auto 12px auto;">
            <div style="display: inline-flex; align-items: center; justify-content: center; width: 34px; height: 34px; border-radius: 50%; background: rgba(16, 163, 127, 0.12); border: 1px solid rgba(16, 163, 127, 0.35);">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="#10a37f" xmlns="http://www.w3.org/2000/svg">
                    <path d="M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1683a.071.071 0 0 1 .038.052v5.5826a4.5045 4.5045 0 0 1-4.4945 4.4947zm-9.66-4.1354a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1401-1.6564zm-1.003-9.5218a4.466 4.466 0 0 1 2.3418-1.9729v.1656l-.0048 5.5163a.776.776 0 0 0 .3927.6766l5.8428 3.3732-2.02 1.1683a.0804.0804 0 0 1-.071 0l-4.8303-2.7913a4.4944 4.4944 0 0 1-1.6512-6.1358zm16.597 3.8558-5.8428-3.3732 2.02-1.1683a.0804.0804 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6773a.79.79 0 0 0-.402-.6767zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.776.776 0 0 0-.7854 0L9.409 10.1297V7.7973a.0804.0804 0 0 1 .0332-.0615l4.8303-2.7914a4.4992 4.4992 0 0 1 6.6802 4.6545v.0001zm-12.641 4.1353-2.02-1.1635a.0804.0804 0 0 1-.038-.052v-5.5826a4.4992 4.4992 0 0 1 7.3709-3.4539l-.142.0805-4.7783 2.7582a.7948.7948 0 0 0-.3926.6813v6.732z"/>
                </svg>
            </div>
            <span style="font-weight: 700; font-size: 1.35rem; color: #ffffff; letter-spacing: -0.4px;">ChatGPT</span>
            <span style="font-size: 0.80rem; background: #23252d; color: #a1a1aa; padding: 3px 10px; border-radius: 9px; font-weight: 600; border: 1px solid #3f3f46;">Plus</span>
        </div>
    """, unsafe_allow_html=True)

    if st.session_state.get("_injected_system_prompt") and st.session_state.get("current_chat_title"):
        st.markdown(f"""
            <div style="display: flex; align-items: center; justify-content: center; gap: 8px; margin-top: -6px; margin-bottom: 10px;">
                <span style="font-size: 0.78rem; background: rgba(56, 189, 248, 0.12); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.28); padding: 3px 12px; border-radius: 999px; font-weight: 600;">
                    🤖 Active Persona: {st.session_state.get('current_chat_title')}
                </span>
            </div>
        """, unsafe_allow_html=True)

    # 2. Profile Menu Views if active
    profile_menu_view = st.session_state.get("current_view")
    profile_menu_data = st.session_state.get("active_data")

    if profile_menu_view and profile_menu_data is not None:
        st.divider()
        st.subheader(_tr(profile_menu_view))

        if profile_menu_view == "Profile":
            with st.form("account_profile_form"):
                profile_name = st.text_input(_tr("Name"), value=profile_menu_data.get("name", ""))
                profile_email = st.text_input(_tr("Email"), value=profile_menu_data.get("email", ""), disabled=True)
                profile_surname = st.text_input(_tr("Surname"), value=profile_menu_data.get("surname") or "")
                profile_gender = st.text_input(_tr("Gender"), value=profile_menu_data.get("gender") or "")
                save_profile = st.form_submit_button(_tr("Save Changes"))

            if save_profile:
                with st.spinner("Saving profile..."):
                    updated_profile, update_error = patch_profile_menu_data(
                        "Profile",
                        {"name": profile_name, "surname": profile_surname, "gender": profile_gender}
                    )
                if update_error:
                    st.error("Failed to save profile. Please try again.")
                else:
                    st.session_state.active_data = updated_profile
                    st.toast("Profile Updated!")

        elif profile_menu_view == "Settings":
            settings_themes = ["dark"]
            settings_models = list(AVAILABLE_MODELS)
            settings_model = profile_menu_data.get("selected_model", "openai/gpt-4o-mini")
            if settings_model not in settings_models:
                settings_models.insert(0, settings_model)

            with st.form("account_settings_form"):
                email_notifications = st.toggle(_tr("Email notifications"), value=profile_menu_data.get("email_notifications", True))
                selected_model = st.selectbox(_tr("Selected model"), settings_models, index=settings_models.index(settings_model))
                selected_theme = st.selectbox(_tr("Theme"), settings_themes, index=0)
                voice_speed = st.number_input(_tr("Voice speed"), min_value=0.5, max_value=4.0, value=float(profile_menu_data.get("voice_speed", 1.0)), step=0.1)
                system_prompt = st.text_area(_tr("System prompt"), value=profile_menu_data.get("system_prompt") or "", max_chars=4000)
                save_settings = st.form_submit_button(_tr("Save Changes"))

            if save_settings:
                with st.spinner("Saving settings..."):
                    updated_settings, update_error = patch_profile_menu_data(
                        "Settings",
                        {
                            "email_notifications": email_notifications,
                            "selected_model": selected_model,
                            "theme": "dark",
                            "voice_speed": voice_speed,
                            "system_prompt": system_prompt,
                        }
                    )
                if update_error:
                    st.error("Failed to save settings. Please try again.")
                else:
                    st.session_state.active_data = updated_settings
                    st.session_state.app_theme = "dark"
                    if updated_settings.get("selected_model") in AVAILABLE_MODELS:
                        st.session_state.selected_model = updated_settings["selected_model"]
                    st.toast("Settings Updated!")
                    st.rerun()

        elif profile_menu_view == "Personalization":
            pref_languages = ["en", "hi", "fr", "de", "es", "pt", "ja", "zh", "ar", "ru"]
            pref_lang = profile_menu_data.get("language", "en")
            if pref_lang not in pref_languages:
                pref_languages.insert(0, pref_lang)

            pref_models = list(AVAILABLE_MODELS)
            pref_model = profile_menu_data.get("default_model", "openai/gpt-4o-mini")
            if pref_model not in pref_models:
                pref_models.insert(0, pref_model)

            with st.form("account_preferences_form"):
                selected_theme = st.selectbox(_tr("Theme"), ["dark"], index=0)
                selected_language = st.selectbox(_tr("Language"), pref_languages, index=pref_languages.index(pref_lang))
                default_model = st.selectbox(_tr("Default model"), pref_models, index=pref_models.index(pref_model))
                save_pref = st.form_submit_button(_tr("Save Changes"))

            if save_pref:
                with st.spinner("Saving preferences..."):
                    updated_pref, update_error = patch_profile_menu_data(
                        "Personalization",
                        {"theme": "dark", "language": selected_language, "default_model": default_model}
                    )
                if update_error:
                    st.error("Failed to save preferences. Please try again.")
                else:
                    st.session_state.active_data = updated_pref
                    st.session_state.app_theme = "dark"
                    st.session_state.app_language = updated_pref.get("language") or "en"
                    if updated_pref.get("default_model") in AVAILABLE_MODELS:
                        st.session_state.selected_model = updated_pref["default_model"]
                    st.toast("Preferences Updated!")
                    st.rerun()

        elif profile_menu_view == "Help":
            help_faqs = profile_menu_data.get("faqs", [])
            if isinstance(help_faqs, list) and help_faqs:
                for faq_index, faq in enumerate(help_faqs):
                    if isinstance(faq, dict):
                        with st.expander(faq.get("question", f"FAQ {faq_index + 1}")):
                            st.write(faq.get("answer", ""))
            else:
                st.json(profile_menu_data)

    # 3. If conversation is fresh (no messages yet) - Display "What’s on the agenda today?" & Dynamic Rotating Slideshow:
    if not st.session_state.messages:
        st.markdown(f"""
            <div style="text-align: center; margin: 30px auto 25px auto; max-width: 680px;">
                <h1 style="color: #f3f4f6; font-size: 2.25rem; font-weight: 500; margin: 0 0 10px 0; letter-spacing: -0.6px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
                    {_tr("What’s on the agenda today?")}
                </h1>
            </div>
        """, unsafe_allow_html=True)

        # Fetch current banner from rotating backend API (changes every 2s)
        banner_info = api_get_current_banner()

        # Automatic 1-Second Changing Slideshow (Cyberpunk AI, Conversational AI vs Generative AI, OpenAI Logo):
        col_img_l, col_img_c, col_img_r = st.columns([0.8, 1.8, 0.8])
        with col_img_c:
            slides = get_agenda_slides_b64(assets_dir)
            s1 = slides[0] if len(slides) > 0 else f"{API_BASE_URL}/static/slide1.png"
            s2 = slides[1] if len(slides) > 1 else f"{API_BASE_URL}/static/slide2.png"
            s3 = slides[2] if len(slides) > 2 else f"{API_BASE_URL}/static/slide3.png"

            # 1-Second Automatic CSS Transition Slideshow (No HTML code shown, pure visuals)
            slideshow_html = f'<div class="agenda-slideshow-wrap"><div class="agenda-slideshow-box"><img class="agenda-slide-img" src="{s1}" alt="Cyberpunk AI"><img class="agenda-slide-img" src="{s2}" alt="Conversational AI vs Generative AI"><img class="agenda-slide-img" src="{s3}" alt="OpenAI Intelligence"></div></div>'
            st.markdown(slideshow_html, unsafe_allow_html=True)

            b_title = banner_info.get("title", "Next-Gen Intelligent AI")
            b_sub = banner_info.get("subtitle", "Explore cutting-edge neural architectures, conversational reasoning, and OpenAI intelligence")
            banner_desc_html = f'<div style="text-align: center; margin-top: 14px; margin-bottom: 12px;"><h3 style="font-size: 1.35rem; font-weight: 700; color: #f3f4f6; margin: 0 0 6px 0; letter-spacing: -0.4px;">{b_title}</h3><p style="font-size: 0.95rem; color: #9ca3af; margin: 0 auto; line-height: 1.45; max-width: 440px;">{b_sub}</p></div>'
            st.markdown(banner_desc_html, unsafe_allow_html=True)

            action_label = banner_info.get("action_text", "Try Intelligent AI")
            if st.button(action_label, key="btn_try_gpt6", use_container_width=True):
                st.session_state._injected_prompt = banner_info.get("prompt", "Explain cutting-edge neural architectures and intelligent UI.")
                st.toast(f"🚀 {action_label} activated!", icon="✨")
                st.rerun()

        st.markdown("<div style='height: 80px;'></div>", unsafe_allow_html=True)

    else:
        # Handle incoming regenerate or delete actions triggered from the ChatGPT action toolbar
        regen_msg_param = st.query_params.pop("regen_msg", None)
        if regen_msg_param and st.session_state.current_chat_id:
            with st.spinner("🔄 Regenerating AI response..."):
                regen_res = api_regenerate_message(st.session_state.current_chat_id, regen_msg_param)
                new_reply_text = regen_res.get("reply") or (regen_res.get("data", {}).get("reply") if isinstance(regen_res.get("data"), dict) else None)
                if new_reply_text:
                    for m in st.session_state.messages:
                        if str(m.get("id")) == str(regen_msg_param):
                            m["content"] = new_reply_text
                            break
                    st.toast("✨ Reply regenerated successfully!")
                    st.rerun()


        del_msg_param = st.query_params.pop("del_msg", None)
        if del_msg_param:
            api_delete_message(del_msg_param)
            st.session_state.messages = [m for m in st.session_state.messages if str(m.get("id")) != str(del_msg_param)]
            st.toast("🗑️ Message deleted.")
            st.rerun()

        # ACTIVE CHAT SESSION VIEW
        for idx, msg in enumerate(st.session_state.messages):
            role = msg.get("role", "user")
            content = msg.get("content", "")
            msg_id = msg.get("id")
            avatar_icon = user_avatar_target if role == "user" else ai_avatar_target

            with st.chat_message(role, avatar=avatar_icon):
                if msg.get("file_info"):
                    f_info = msg["file_info"]
                    ftype = f_info.get("file_type", "")
                    fname = f_info.get("filename", "File")
                    furl = f"{API_BASE_URL}{f_info.get('file_url', '')}"

                    if ftype == "image":
                        st.image(furl, caption=f"📷 {fname}", width=320)
                    elif ftype == "video":
                        st.video(furl)
                    elif ftype == "audio":
                        st.audio(furl)
                    else:
                        st.markdown(f"📎 **Attached File:** [{fname}]({furl})")

                if role == "user":
                    if st.session_state.get("editing_msg_idx") == idx:
                        new_text = st.text_area(
                            "Edit prompt",
                            value=st.session_state.get(f"edit_text_val_{idx}", content),
                            key=f"edit_text_area_{idx}",
                            label_visibility="collapsed",
                            height=75
                        )
                        c_cancel, c_submit = st.columns([1, 1])
                        with c_cancel:
                            if st.button("Cancel", key=f"edit_cancel_{idx}", use_container_width=True):
                                st.session_state.pop("editing_msg_idx", None)
                                st.session_state.pop(f"edit_text_val_{idx}", None)
                                st.rerun()
                        with c_submit:
                            if st.button("Save & Submit", key=f"edit_submit_{idx}", type="primary", help="Update prompt in database and generate fresh AI response", use_container_width=True):
                                cleaned_new_text = new_text.strip()
                                if cleaned_new_text:
                                    msg_id = msg.get("id")
                                    # 1. Update this message in DB via PATCH /chats/{chat_id}/messages/{message_id}
                                    if msg_id and not str(msg_id).startswith("u_idx_"):
                                        api_edit_message(st.session_state.current_chat_id, str(msg_id), cleaned_new_text)

                                    # 2. Delete any old subsequent messages from DB
                                    for rm in st.session_state.messages[idx + 1:]:
                                        rm_id = rm.get("id")
                                        if rm_id and not str(rm_id).startswith("u_idx_"):
                                            api_delete_message(str(rm_id))

                                    if msg.get("file_info"):
                                        st.session_state._attached_file = msg.get("file_info")

                                    # 3. Update prompt content and slice messages
                                    st.session_state.messages[idx]["content"] = cleaned_new_text
                                    st.session_state.messages = st.session_state.messages[:idx + 1]
                                    st.session_state.pop("editing_msg_idx", None)
                                    st.session_state.pop(f"edit_text_val_{idx}", None)

                                    # 4. Generate fresh AI response for this updated prompt
                                    if msg_id and not str(msg_id).startswith("u_idx_") and st.session_state.current_chat_id:
                                        with st.spinner("AI is thinking..."):
                                            regen_res = api_regenerate_message(st.session_state.current_chat_id, str(msg_id))
                                            new_reply = regen_res.get("reply") or (regen_res.get("data", {}).get("reply") if isinstance(regen_res.get("data"), dict) else None)
                                            new_ai_id = regen_res.get("data", {}).get("ai_message_id") if isinstance(regen_res.get("data"), dict) else None
                                            if new_reply:
                                                st.session_state.messages.append({
                                                    "id": new_ai_id,
                                                    "role": "assistant",
                                                    "content": new_reply
                                                })
                                                st.rerun()
                                            else:
                                                st.session_state._injected_prompt = cleaned_new_text
                                                st.rerun()
                                    else:
                                        st.session_state._injected_prompt = cleaned_new_text
                                        st.rerun()
                                else:
                                    st.toast("Prompt cannot be empty", icon="⚠️")
                    else:
                        st.markdown(f'<span class="chat-role-user-tag" style="display:none;"></span><div class="chatgpt-user-bubble">{content}</div>', unsafe_allow_html=True)
                        render_user_action_bar(st.session_state.current_chat_id, msg, content, idx)
                else:
                    st.markdown(f'<span class="chat-role-assistant-tag" style="display:none;"></span>{content}', unsafe_allow_html=True)
                    render_chatgpt_action_bar(st.session_state.current_chat_id, msg, content, idx)

    # 4. Persistent Chat Draft State Management
    if "_chat_drafts" not in st.session_state:
        st.session_state._chat_drafts = {}

    active_draft_cid = str(st.session_state.get("current_chat_id") or "new")
    chat_input_key = f"chat_input_widget_{active_draft_cid}"

    # Whenever active chat changes or on initial load, fetch fresh draft from MongoDB
    if st.session_state.get("_active_draft_current_chat") != active_draft_cid:
        st.session_state._active_draft_current_chat = active_draft_cid

        server_draft = ""
        if st.session_state.get("is_authenticated"):
            d_res = api_get_draft(active_draft_cid)
            if d_res.get("success"):
                server_draft = d_res.get("draft_text", "") or ""

        # Priority: MongoDB server draft -> local session state
        restored_draft = server_draft or st.session_state._chat_drafts.get(active_draft_cid, "")
        st.session_state._chat_drafts[active_draft_cid] = restored_draft

    current_draft = st.session_state._chat_drafts.get(active_draft_cid, "")

    # 4b. Clean Minimalist ChatGPT Input Bar with Persistent Draft Widget Key
    injected_prompt = st.session_state.pop("_injected_prompt", None)
    user_input = st.chat_input(_tr("Ask ChatGPT..."), key=chat_input_key, disabled=not backend_online)
    with st.bottom:
        st.markdown(
            f'<div class="chatgpt-disclaimer">{_tr("ChatGPT can make mistakes. Check important info.")}</div>',
            unsafe_allow_html=True,
        )

    # Client-side real-time autosave watcher (HTML / JS with same-origin access)
    curr_token = st.session_state.get("auth_token", "")
    curr_uid = st.session_state.get("user_id", "")
    if curr_token and curr_uid:
        draft_json = json.dumps(current_draft or "")
        cid_json = json.dumps(active_draft_cid)
        uid_json = json.dumps(str(curr_uid))
        token_json = json.dumps(str(curr_token))
        api_url_json = json.dumps(str(API_BASE_URL))

        draft_watcher_html = f"""
        <script>
        (function() {{
            const parentDoc = (window.parent && window.parent.document) ? window.parent.document : document;
            const parentWin = window.parent || window;

            if (!parentWin._nexusDraftManager) {{
                parentWin._nexusDraftManager = {{
                    activeChatId: null,
                    userId: null,
                    authToken: null,
                    apiUrl: null,
                    saveTimeout: null,
                    sidebarListenerBound: false,
                    syncInterval: null,
                    draftAppliedFor: null,
                    isApplyingDraft: false,

                    getTextarea: function() {{
                        return parentDoc.querySelector('textarea[data-testid="stChatInputTextArea"]')
                            || parentDoc.querySelector('textarea[placeholder*="Ask ChatGPT"]');
                    }},

                    getStorageKey: function(cid) {{
                        return "nexus_draft_" + (this.userId || "guest") + "_" + cid;
                    }},

                    saveDraft: function(cid, text, isImmediate) {{
                        if (!cid || !this.userId) return;
                        const storageKey = this.getStorageKey(cid);
                        const cleanText = (text !== undefined && text !== null) ? text : "";

                        // Synchronous localStorage persistence per chat ID
                        try {{
                            if (cleanText.trim()) {{
                                parentWin.localStorage.setItem(storageKey, cleanText);
                            }} else {{
                                parentWin.localStorage.removeItem(storageKey);
                            }}
                        }} catch (e) {{}}

                        // Asynchronous MongoDB backend persistence
                        if (!this.authToken || !this.apiUrl) return;
                        try {{
                            fetch(this.apiUrl + "/drafts/" + encodeURIComponent(cid), {{
                                method: "PUT",
                                headers: {{
                                    "Content-Type": "application/json",
                                    "Authorization": "Bearer " + this.authToken
                                }},
                                body: JSON.stringify({{ draft_text: cleanText }}),
                                keepalive: true
                            }}).catch(function() {{}});
                        }} catch (e) {{}}
                    }},

                    flushSave: function(forceCid) {{
                        if (this.saveTimeout) {{
                            clearTimeout(this.saveTimeout);
                            this.saveTimeout = null;
                        }}
                        const cid = forceCid || this.activeChatId;
                        if (!cid) return;
                        const ta = this.getTextarea();
                        if (ta && !this.isApplyingDraft) {{
                            const currentVal = ta.value || "";
                            this.saveDraft(cid, currentVal, true);
                        }}
                    }},

                    onInput: function(val) {{
                        if (this.isApplyingDraft) return;
                        const cid = this.activeChatId;
                        if (!cid) return;
                        const storageKey = this.getStorageKey(cid);

                        // Immediate localStorage sync on every keystroke
                        try {{
                            if (val && val.trim()) {{
                                parentWin.localStorage.setItem(storageKey, val);
                            }} else {{
                                parentWin.localStorage.removeItem(storageKey);
                            }}
                        }} catch (e) {{}}

                        // Debounced backend save (350ms)
                        if (this.saveTimeout) {{
                            clearTimeout(this.saveTimeout);
                        }}
                        this.saveTimeout = setTimeout(() => {{
                            if (!this.isApplyingDraft && this.activeChatId === cid) {{
                                this.saveDraft(cid, val, false);
                            }}
                        }}, 350);
                    }},

                    onBlur: function(val) {{
                        if (this.isApplyingDraft) return;
                        const cid = this.activeChatId;
                        if (!cid) return;
                        if (this.saveTimeout) {{
                            clearTimeout(this.saveTimeout);
                            this.saveTimeout = null;
                        }}
                        this.saveDraft(cid, val, false);
                    }},

                    onEnterSubmit: function() {{
                        const cid = this.activeChatId;
                        if (!cid) return;
                        if (this.saveTimeout) {{
                            clearTimeout(this.saveTimeout);
                            this.saveTimeout = null;
                        }}
                        try {{
                            parentWin.localStorage.removeItem(this.getStorageKey(cid));
                            if (cid === "new") {{
                                parentWin.localStorage.removeItem(this.getStorageKey("new"));
                            }}
                        }} catch (e) {{}}
                    }},

                    setNativeValue: function(element, value) {{
                        const prototype = Object.getPrototypeOf(element);
                        const prototypeValueSetter = Object.getOwnPropertyDescriptor(prototype, "value")?.set;
                        const valueSetter = Object.getOwnPropertyDescriptor(element, "value")?.set;

                        if (prototypeValueSetter && valueSetter !== prototypeValueSetter) {{
                            prototypeValueSetter.call(element, value);
                        }} else if (valueSetter) {{
                            valueSetter.call(element, value);
                        }} else {{
                            element.value = value;
                        }}

                        if (element._valueTracker) {{
                            element._valueTracker.setValue(value === "" ? " " : "");
                        }}

                        element.dispatchEvent(new Event("input", {{ bubbles: true }}));
                        element.dispatchEvent(new Event("change", {{ bubbles: true }}));
                    }},

                    applyDraftToTextarea: function(cid, targetDraft) {{
                        if (this.activeChatId !== cid) return false;
                        const ta = this.getTextarea();
                        if (!ta) return false;

                        const desiredText = (targetDraft !== undefined && targetDraft !== null) ? targetDraft : "";

                        if (ta.dataset.nexusDraftActive !== cid || this.draftAppliedFor !== cid || ta.value !== desiredText) {{
                            ta.dataset.nexusDraftActive = cid;
                            this.draftAppliedFor = cid;

                            if (ta.value !== desiredText) {{
                                this.isApplyingDraft = true;
                                try {{
                                    this.setNativeValue(ta, desiredText);
                                    ta.style.height = "auto";
                                    if (ta.scrollHeight > 0) {{
                                        ta.style.height = Math.min(ta.scrollHeight, 200) + "px";
                                    }}
                                }} finally {{
                                    setTimeout(() => {{
                                        this.isApplyingDraft = false;
                                    }}, 50);
                                }}
                            }}
                        }}

                        if (!ta._nexusDraftBound) {{
                            ta._nexusDraftBound = true;

                            ta.addEventListener("input", function() {{
                                parentWin._nexusDraftManager.onInput(ta.value);
                            }});

                            ta.addEventListener("blur", function() {{
                                parentWin._nexusDraftManager.onBlur(ta.value);
                            }});

                            ta.addEventListener("keydown", function(e) {{
                                if (e.key === "Enter" && !e.shiftKey) {{
                                    parentWin._nexusDraftManager.onEnterSubmit();
                                }}
                            }});
                        }}
                        return true;
                    }},

                    switchChat: function(chatId, expectedDraft, userId, authToken, apiUrl) {{
                        this.userId = userId;
                        this.authToken = authToken;
                        this.apiUrl = apiUrl;

                        if (this.saveTimeout) {{
                            clearTimeout(this.saveTimeout);
                            this.saveTimeout = null;
                        }}

                        // Update current active chat ID
                        this.activeChatId = chatId;
                        this.draftAppliedFor = null;

                        // Priority: localStorage (freshest local changes) -> expectedDraft from server
                        const storageKey = this.getStorageKey(chatId);
                        let localDraft = null;
                        try {{
                            localDraft = parentWin.localStorage.getItem(storageKey);
                        }} catch (e) {{}}

                        let targetDraft = "";
                        if (localDraft !== null && localDraft !== undefined) {{
                            targetDraft = localDraft;
                        }} else if (expectedDraft && expectedDraft.length > 0) {{
                            targetDraft = expectedDraft;
                        }} else {{
                            targetDraft = "";
                        }}

                        if (this.syncInterval) {{
                            clearInterval(this.syncInterval);
                            this.syncInterval = null;
                        }}

                        // Apply to textarea once DOM is ready
                        const applied = this.applyDraftToTextarea(chatId, targetDraft);
                        if (!applied) {{
                            let attempts = 0;
                            this.syncInterval = setInterval(() => {{
                                attempts++;
                                const ok = this.applyDraftToTextarea(chatId, targetDraft);
                                if (ok || attempts > 20) {{
                                    clearInterval(this.syncInterval);
                                    this.syncInterval = null;
                                }}
                            }}, 30);
                        }}

                        if (!this.sidebarListenerBound) {{
                            this.sidebarListenerBound = true;
                            parentDoc.addEventListener("click", function(e) {{
                                const target = e.target;
                                if (target && target.closest && target.closest('section[data-testid="stSidebar"]')) {{
                                    parentWin._nexusDraftManager.flushSave();
                                }} else if (target && target.closest && target.closest('button[data-testid="stChatInputSubmitButton"]')) {{
                                    parentWin._nexusDraftManager.onEnterSubmit();
                                }}
                            }}, {{ capture: true, passive: true }});

                            parentWin.addEventListener("beforeunload", function() {{
                                parentWin._nexusDraftManager.flushSave();
                            }});
                        }}
                    }}
                }};
            }}

            parentWin._nexusDraftManager.switchChat(
                {cid_json},
                {draft_json},
                {uid_json},
                {token_json},
                {api_url_json}
            );
        }})();
        </script>
        """
        if hasattr(st, "html"):
            try:
                st.html(draft_watcher_html, unsafe_allow_javascript=True)
            except TypeError:
                st.iframe(draft_watcher_html, height=1)
        elif hasattr(st, "iframe"):
            st.iframe(draft_watcher_html, height=1)
        else:
            components.html(draft_watcher_html, height=0)

    prompt_to_send = injected_prompt or user_input
    if prompt_to_send:
        clean_input = prompt_to_send.strip()
        if clean_input:
            # If no active chat session, create one automatically
            if not st.session_state.current_chat_id:
                new_chat_res = create_new_chat(st.session_state.user_id)
                if new_chat_res:
                    st.session_state.current_chat_id = new_chat_res["chat_id"]
                    st.session_state.current_chat_title = new_chat_res.get("title", "New Conversation")

            # Capture attached file and thinking mode
            att_file = st.session_state.get("_attached_file")
            file_id_to_send = att_file.get("file_id") if att_file else None
            thinking_mode_to_send = st.session_state.get("thinking_mode", False)

            user_msg = {
                "role": "user",
                "content": clean_input
            }
            if att_file:
                user_msg["file_info"] = att_file

            st.session_state.messages.append(user_msg)
            st.session_state._attached_file = None

            with st.chat_message("user", avatar=user_avatar_target):
                if user_msg.get("file_info"):
                    f_info = user_msg["file_info"]
                    ftype = f_info.get("file_type", "")
                    fname = f_info.get("filename", "File")
                    furl = f"{API_BASE_URL}{f_info.get('file_url', '')}"
                    if ftype == "image":
                        st.image(furl, caption=f"📷 {fname}", width=320)
                    elif ftype == "video":
                        st.video(furl)
                    elif ftype == "audio":
                        st.audio(furl)
                    else:
                        st.markdown(f"📎 **Attached File:** [{fname}]({furl})")
                st.markdown(f'<span class="chat-role-user-tag" style="display:none;"></span>{clean_input}', unsafe_allow_html=True)

            with st.chat_message("assistant", avatar=ai_avatar_target):
                spinner_msg = "🧠 Thinking deeply..." if thinking_mode_to_send else "Thinking..."
                with st.spinner(spinner_msg):
                    sys_prompt = st.session_state.pop("_injected_system_prompt", None)
                    msg_text = f"[Persona Directive: {sys_prompt}]\n\n{clean_input}" if sys_prompt else clean_input
                    ai_resp = send_chat_message(
                        chat_id=st.session_state.current_chat_id,
                        user_id=st.session_state.user_id,
                        message=msg_text,
                        model_name=st.session_state.selected_model,
                        file_id=file_id_to_send,
                        thinking_mode=thinking_mode_to_send
                    )

                if ai_resp:
                    ai_reply = ai_resp.get("reply", "") if isinstance(ai_resp, dict) else ai_resp
                    user_msg_id = ai_resp.get("user_message_id") if isinstance(ai_resp, dict) else None
                    ai_msg_id = ai_resp.get("ai_message_id") if isinstance(ai_resp, dict) else None

                    if user_msg_id and len(st.session_state.messages) > 0:
                        st.session_state.messages[-1]["id"] = user_msg_id

                    st.markdown(f'<span class="chat-role-assistant-tag" style="display:none;"></span>{ai_reply}', unsafe_allow_html=True)
                    st.session_state.messages.append({
                        "id": ai_msg_id,
                        "role": "assistant",
                        "content": ai_reply
                    })

                    # Clear persistent draft from MongoDB and local state upon successful submission
                    api_delete_draft(active_draft_cid)
                    if active_draft_cid == "new" and st.session_state.current_chat_id:
                        api_delete_draft(st.session_state.current_chat_id)
                    if "_chat_drafts" in st.session_state:
                        st.session_state._chat_drafts[active_draft_cid] = ""
                        if active_draft_cid == "new" and st.session_state.current_chat_id:
                            st.session_state._chat_drafts[str(st.session_state.current_chat_id)] = ""
                    # Ensure active draft state is marked empty so next run doesn't re-seed
                    st.session_state._active_draft_current_chat = str(st.session_state.current_chat_id or "new")

                    st.session_state.chats = None
                    refreshed = fetch_user_chats(st.session_state.user_id, force_reload=True)
                    for c in refreshed:
                        if c["chat_id"] == st.session_state.current_chat_id:
                            st.session_state.current_chat_title = c.get("title", st.session_state.current_chat_title)
                            break
                    st.rerun()

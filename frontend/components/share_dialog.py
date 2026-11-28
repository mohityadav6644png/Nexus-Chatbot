"""Modern ChatGPT-style Share Dialog Component for Streamlit AI Chat.

Features:
1. WhatsApp: Share AI response or shareable conversation link directly to WhatsApp.
2. Instagram: Honest sharing flow (copies response/link and opens Instagram).
3. Copy Link: Copies the generated public conversation link to clipboard.
4. Copy Message: Copies the raw AI response text to clipboard.
5. More Sharing Options: Triggers native Web Share API (navigator.share) with resilient fallback.
"""

import json
import urllib.parse
import streamlit as st
import streamlit.components.v1 as components
from api_client import api_share_chat
from components.copy_handler import copy_to_clipboard


def _trigger_native_share(title: str, text: str, url: str) -> None:
    """Execute Web Share API via client-side JavaScript with automatic fallback."""
    payload_json = json.dumps({
        "title": title,
        "text": text,
        "url": url
    })
    
    share_script = f"""
    <script>
    (function() {{
        const shareData = {payload_json};
        
        // Check native Web Share support in parent or current window
        const nav = (window.parent && window.parent.navigator && window.parent.navigator.share) 
            ? window.parent.navigator 
            : (navigator && navigator.share ? navigator : null);

        if (nav && nav.share) {{
            nav.share(shareData)
                .catch(function(err) {{
                    if (err.name !== 'AbortError') {{
                        fallbackCopy();
                    }}
                }});
        }} else {{
            fallbackCopy();
        }}

        function fallbackCopy() {{
            const copyText = shareData.url || shareData.text;
            try {{
                const targetDoc = (window.parent && window.parent.document) ? window.parent.document : document;
                const ta = targetDoc.createElement('textarea');
                ta.value = copyText;
                ta.setAttribute('readonly', '');
                ta.style.position = 'fixed';
                ta.style.top = '-9999px';
                targetDoc.body.appendChild(ta);
                ta.focus();
                ta.select();
                targetDoc.execCommand('copy');
                targetDoc.body.removeChild(ta);
            }} catch(e) {{}}
        }}
    }})();
    </script>
    """
    if hasattr(st, "iframe"):
        st.iframe(share_script, height=1)
    elif hasattr(st, "html"):
        try:
            st.html(share_script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(share_script, height=0, width=0)
    else:
        components.html(share_script, height=0, width=0)


@st.dialog("Share link to Chat", width="small")
def open_share_dialog(chat_id: str, msg_id: str, content: str) -> None:
    """Render a modern, compact ChatGPT-style Share modal dialog."""
    # Ensure styles for the share dialog are injected
    st.markdown(
        """
        <style>
        /* Modern ChatGPT modal styling */
        div[data-testid="stDialog"] div[data-testid="stVerticalBlock"] {
            gap: 0.65rem !important;
        }
        
        .share-header-subtitle {
            font-size: 0.85rem;
            color: #9ca3af;
            line-height: 1.45;
            margin-top: -8px;
            margin-bottom: 8px;
        }

        .share-link-box {
            display: flex;
            align-items: center;
            background: #1f2024;
            border: 1px solid #32353e;
            border-radius: 10px;
            padding: 8px 12px;
            margin-bottom: 6px;
            font-family: monospace;
            font-size: 0.82rem;
            color: #38bdf8;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .share-section-divider {
            display: flex;
            align-items: center;
            text-align: center;
            margin: 12px 0 8px 0;
            color: #6b7280;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .share-section-divider::before, .share-section-divider::after {
            content: '';
            flex: 1;
            border-bottom: 1px solid #2d3039;
        }
        .share-section-divider:not(:empty)::before {
            margin-right: .5em;
        }
        .share-section-divider:not(:empty)::after {
            margin-left: .5em;
        }

        .share-opt-desc {
            font-size: 0.78rem;
            color: #9ca3af;
            margin-top: -6px;
            margin-bottom: 4px;
            padding-left: 2px;
        }

        .insta-note-box {
            background: rgba(228, 64, 95, 0.08);
            border: 1px solid rgba(228, 64, 95, 0.25);
            border-radius: 8px;
            padding: 8px 10px;
            font-size: 0.78rem;
            color: #fca5a5;
            line-height: 1.4;
            margin: 6px 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    clean_content = (content or "").strip()
    preview_snippet = clean_content[:260] + ("..." if len(clean_content) > 260 else "")

    # 1. Fetch or cache shareable link via existing backend API
    cache_key = f"share_url_cid_{chat_id}" if chat_id else f"share_url_mid_{msg_id}"
    share_url = st.session_state.get(cache_key)

    if not share_url and chat_id:
        share_res = api_share_chat(chat_id)
        if share_res.get("success"):
            data = share_res.get("data", {})
            share_url = share_res.get("share_url") or data.get("share_url")
            if not share_url and (share_res.get("share_id") or data.get("share_id")):
                s_id = share_res.get("share_id") or data.get("share_id")
                share_url = f"http://127.0.0.1:8501/?share={s_id}"
            if share_url:
                st.session_state[cache_key] = share_url

    # Subtitle explaining the link accessibility
    st.markdown(
        '<div class="share-header-subtitle">'
        'Messages sent after sharing won\'t be included. Anyone with the link can view.'
        '</div>',
        unsafe_allow_html=True,
    )

    # 2. Public Link Preview Card & Quick Copy Link
    display_link = share_url or "https://nexus-ai.local/share/... (Chat must be saved to generate link)"
    st.markdown(f'<div class="share-link-box">🔗 {display_link}</div>', unsafe_allow_html=True)

    c_link_btn, c_msg_btn = st.columns([1, 1])

    # Option 3: Copy Link
    with c_link_btn:
        if st.button("🔗 Copy Link", key=f"share_btn_copy_link_{msg_id}", use_container_width=True, type="secondary"):
            if share_url:
                copy_to_clipboard(share_url, message="Link copied!")
            else:
                st.toast("Chat must be saved to generate a link", icon="⚠️")

    # Option 4: Copy Message
    with c_msg_btn:
        if st.button("📋 Copy Message", key=f"share_btn_copy_msg_{msg_id}", use_container_width=True, type="secondary"):
            if clean_content:
                copy_to_clipboard(clean_content, message="Message copied!")
            else:
                st.toast("No content to copy", icon="⚠️")

    st.markdown('<div class="share-section-divider">Share To Social Channels</div>', unsafe_allow_html=True)

    # Prepare formatted share texts
    if share_url:
        wa_text = f"🤖 *AI Response:*\n\n{preview_snippet}\n\n🔗 *Full Conversation:* {share_url}"
    else:
        wa_text = f"🤖 *AI Response:*\n\n{preview_snippet}"
    
    encoded_wa_text = urllib.parse.quote(wa_text)
    whatsapp_url = f"https://api.whatsapp.com/send?text={encoded_wa_text}"

    # Option 1: WhatsApp
    st.markdown('<div class="share-opt-desc">💬 <b>WhatsApp</b>: Send this response directly to a chat or status</div>', unsafe_allow_html=True)
    c_wa_open, c_wa_copy = st.columns([2, 1])
    with c_wa_open:
        st.link_button("Share on WhatsApp", whatsapp_url, icon=":material/send:", use_container_width=True)
    with c_wa_copy:
        if st.button("Preview", key=f"wa_prev_{msg_id}", use_container_width=True, help="Copy formatted WhatsApp text"):
            copy_to_clipboard(wa_text, message="WhatsApp message text copied!")

    # Option 2: Instagram (Honest handling of Instagram's API limitations)
    st.markdown('<div class="share-opt-desc" style="margin-top: 6px;">📷 <b>Instagram</b>: Copy content and open Instagram</div>', unsafe_allow_html=True)
    
    insta_text = f"{clean_content}\n\n(Shared from NEXUS AI: {share_url})" if share_url else clean_content

    c_insta_copy, c_insta_open = st.columns([1.3, 1])
    with c_insta_copy:
        if st.button("📋 Copy & Open Instagram", key=f"insta_copy_btn_{msg_id}", use_container_width=True, type="secondary"):
            copy_to_clipboard(insta_text, message="Content copied! Opening Instagram... 📷")
            st.session_state[f"show_insta_note_{msg_id}"] = True
            # Open instagram in new tab via client helper
            if hasattr(st, "iframe"):
                st.iframe("<script>window.open('https://www.instagram.com', '_blank');</script>", height=1)
            elif hasattr(st, "html"):
                try:
                    st.html("<script>window.open('https://www.instagram.com', '_blank');</script>", unsafe_allow_javascript=True)
                except TypeError:
                    components.html("<script>window.open('https://www.instagram.com', '_blank');</script>", height=0, width=0)
            else:
                components.html("<script>window.open('https://www.instagram.com', '_blank');</script>", height=0, width=0)

    with c_insta_open:
        st.link_button("Instagram Web", "https://www.instagram.com", icon=":material/open_in_new:", use_container_width=True)

    if st.session_state.get(f"show_insta_note_{msg_id}"):
        st.markdown(
            '<div class="insta-note-box">'
            'ℹ️ <b>Instagram Sharing Note:</b> Instagram does not support direct text pre-filling from web browsers. '
            'The response has been copied to your clipboard so you can paste it directly into an Instagram DM, Story, or Post.'
            '</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="share-section-divider">Device Share</div>', unsafe_allow_html=True)

    # Option 5: More Sharing Options (Native Web Share API)
    c_native, c_done = st.columns([1.5, 1])
    with c_native:
        if st.button("📱 More Sharing Options", key=f"native_share_btn_{msg_id}", use_container_width=True, type="primary"):
            st.toast("Opening system share menu...", icon="📱")
            _trigger_native_share(
                title="AI Conversation",
                text=preview_snippet,
                url=share_url or ""
            )

    with c_done:
        if st.button("Done", key=f"share_done_btn_{msg_id}", use_container_width=True):
            st.session_state.pop(f"show_insta_note_{msg_id}", None)
            st.rerun()

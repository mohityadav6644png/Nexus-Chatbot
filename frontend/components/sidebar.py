"""Sidebar Component - Conversation history, navigation, search, and user profile popover."""
import os
import time
import base64
import streamlit as st
from components.profile_dialogs import _tr, AVAILABLE_MODELS
try:
    from config import API_BASE_URL
except ImportError:
    API_BASE_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")
from api_client import (
    fetch_user_chats,
    delete_chat,
    fetch_chat_messages,
    api_upload_profile_photo,
    api_update_user_profile_full,
    api_update_user_settings,
    api_rename_chat,
    api_account_logout,
    api_delete_draft
)


def inject_sidebar_toggle_styles():
    """Ensure sidebar toggle button behaves correctly when expanded and collapsed."""
    st.markdown("""
        <style>
        /* When sidebar is COLLAPSED: Move toggle button to fixed top-left corner of the main application */
        [data-testid="stExpandSidebarButton"],
        button[data-testid="stExpandSidebarButton"],
        button[aria-label="Expand sidebar"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"],
        button[data-testid="stSidebarCollapsedControl"],
        div[data-testid="stSidebarCollapsedControl"],
        button[aria-label="Open sidebar"],
        div[data-testid="collapsedControl"] {
            position: fixed !important;
            top: 12px !important;
            left: 12px !important;
            z-index: 9999999 !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            background-color: #171717 !important;
            background: #171717 !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            border-radius: 8px !important;
            width: 36px !important;
            height: 36px !important;
            min-width: 36px !important;
            min-height: 36px !important;
            max-width: 36px !important;
            max-height: 36px !important;
            color: #cfcfd9 !important;
            cursor: pointer !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5) !important;
            transition: all 0.18s cubic-bezier(0.4, 0, 0.2, 1) !important;
            padding: 0 !important;
            margin: 0 !important;
            opacity: 1 !important;
            visibility: visible !important;
            pointer-events: auto !important;
        }

        [data-testid="stExpandSidebarButton"]:hover,
        button[data-testid="stExpandSidebarButton"]:hover,
        button[aria-label="Expand sidebar"]:hover,
        [data-testid="collapsedControl"]:hover,
        button[aria-label="Open sidebar"]:hover {
            background-color: #262626 !important;
            background: #262626 !important;
            border-color: rgba(255, 255, 255, 0.3) !important;
            color: #ffffff !important;
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.65) !important;
            transform: translateY(-1px) scale(1.02) !important;
        }

        [data-testid="stExpandSidebarButton"] *,
        button[aria-label="Expand sidebar"] *,
        [data-testid="collapsedControl"] *,
        button[aria-label="Open sidebar"] * {
            color: #cfcfd9 !important;
            fill: #cfcfd9 !important;
        }

        [data-testid="stExpandSidebarButton"]:hover *,
        button[aria-label="Expand sidebar"]:hover * {
            color: #ffffff !important;
            fill: #ffffff !important;
        }

        /* When sidebar is EXPANDED: Keep collapse button in appropriate sidebar header position */
        [data-testid="stSidebarHeader"] {
            display: flex !important;
            flex-direction: row !important;
            justify-content: flex-end !important;
            align-items: center !important;
            padding: 6px 8px 2px 8px !important;
            background: transparent !important;
            min-height: 38px !important;
            border: none !important;
        }

        [data-testid="stSidebarCollapseButton"],
        button[data-testid="stSidebarCollapseButton"],
        [data-testid="stSidebarCollapseButton"] button,
        button[aria-label="Collapse sidebar"],
        button[aria-label="Close sidebar"] {
            position: relative !important;
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            width: 32px !important;
            height: 32px !important;
            min-width: 32px !important;
            min-height: 32px !important;
            max-width: 32px !important;
            max-height: 32px !important;
            padding: 0 !important;
            margin: 0 !important;
            background: transparent !important;
            background-color: transparent !important;
            border: none !important;
            border-width: 0 !important;
            outline: none !important;
            box-shadow: none !important;
            border-radius: 6px !important;
            color: #9ca3af !important;
            cursor: pointer !important;
            opacity: 1 !important;
            visibility: visible !important;
            pointer-events: auto !important;
            transition: all 0.15s ease !important;
        }

        [data-testid="stSidebarCollapseButton"]:hover,
        button[data-testid="stSidebarCollapseButton"]:hover,
        [data-testid="stSidebarCollapseButton"] button:hover,
        button[aria-label="Collapse sidebar"]:hover,
        button[aria-label="Close sidebar"]:hover {
            background: rgba(255, 255, 255, 0.08) !important;
            background-color: rgba(255, 255, 255, 0.08) !important;
            color: #ffffff !important;
        }

        [data-testid="stSidebarCollapseButton"] *,
        button[aria-label="Collapse sidebar"] *,
        button[aria-label="Close sidebar"] * {
            color: #9ca3af !important;
            fill: #9ca3af !important;
        }

        [data-testid="stSidebarCollapseButton"]:hover *,
        button[aria-label="Collapse sidebar"]:hover *,
        button[aria-label="Close sidebar"]:hover * {
            color: #ffffff !important;
            fill: #ffffff !important;
        }
        </style>
    """, unsafe_allow_html=True)


def render_sidebar(save_stored_profile, remove_tab_session, user_avatar_file, backend_online: bool = True):
    """Render the ChatGPT sleek dark sidebar."""
    inject_sidebar_toggle_styles()

    has_custom_avatar = os.path.exists(user_avatar_file) if user_avatar_file else False
    avatar_base64_src = ""
    if has_custom_avatar:
        try:
            with open(user_avatar_file, "rb") as f:
                encoded_bytes = base64.b64encode(f.read()).decode("utf-8")
                avatar_base64_src = f"data:image/png;base64,{encoded_bytes}"
        except Exception:
            avatar_base64_src = ""

    with st.sidebar:
        # 1. ChatGPT Brand Header with Official Circular Green Logo (At top left, Zero Box)
        st.markdown('''<div style="display: flex; align-items: center; gap: 10px; padding: 4px 2px 10px 2px; margin-bottom: 4px; border-bottom: 1px solid rgba(255, 255, 255, 0.08);"><div style="display: flex; align-items: center; justify-content: center; width: 32px; height: 32px; border-radius: 50%; background: #10a37f; color: #ffffff; flex-shrink: 0; box-shadow: 0 2px 10px rgba(16, 163, 127, 0.4);"><svg width="20" height="20" viewBox="0 0 24 24" fill="#ffffff" xmlns="http://www.w3.org/2000/svg"><path d="M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1683a.071.071 0 0 1 .038.052v5.5826a4.5045 4.5045 0 0 1-4.4945 4.4947zm-9.66-4.1354a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1401-1.6564zm-1.003-9.5218a4.466 4.466 0 0 1 2.3418-1.9729v.1656l-.0048 5.5163a.776.776 0 0 0 .3927.6766l5.8428 3.3732-2.02 1.1683a.0804.0804 0 0 1-.071 0l-4.8303-2.7913a4.4944 4.4944 0 0 1-1.6512-6.1358zm16.597 3.8558-5.8428-3.3732 2.02-1.1683a.0804.0804 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6773a.79.79 0 0 0-.402-.6767zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.776.776 0 0 0-.7854 0L9.409 10.1297V7.7973a.0804.0804 0 0 1 .0332-.0615l4.8303-2.7914a4.4992 4.4992 0 0 1 6.6802 4.6545v.0001zm-12.641 4.1353-2.02-1.1635a.0804.0804 0 0 1-.038-.052v-5.5826a4.4992 4.4992 0 0 1 7.3709-3.4539l-.142.0805-4.7783 2.7582a.7948.7948 0 0 0-.3926.6813v6.732z"/></svg></div><span style="font-size: 1.25rem; font-weight: 700; color: #ffffff; letter-spacing: -0.3px;">ChatGPT</span></div>''', unsafe_allow_html=True)
    
        def _close_all_dialogs():
            st.session_state.personalization_dialog_open = False
            st.session_state.profile_dialog_open = False
            st.session_state.settings_dialog_open = False
            st.session_state.help_dialog_open = False

        # 2. Real ChatGPT 7 Navigation Buttons (Line-by-line, Flush Left, Zero Box, Zero Border)
        if st.button("✏️  New chat", key="nav_btn_new_chat", help="Start a new chat conversation", use_container_width=True):
            _close_all_dialogs()
            st.session_state.current_chat_id = None
            st.session_state.current_chat_title = "New Conversation"
            st.session_state.messages = []
            st.session_state.confirm_del_cid = None
            st.session_state.active_nav = "chat"
            st.session_state.sidebar_chat_limit = 5
            st.rerun()
    
        if st.button("🖼️  Images", key="nav_btn_images", help="AI Image Generation & Creative Showcase", use_container_width=True):
            _close_all_dialogs()
            st.session_state._injected_prompt = "Generate a photorealistic 8k image of futuristic artificial intelligence"
            st.session_state.active_nav = "chat"
            st.toast("🖼️ Switched to Images mode! Prompt ready.", icon="🖼️")
            st.rerun()
    
        if st.button("🕒  Scheduled", key="nav_btn_scheduled", help="Scheduled Tasks & Recurring AI Prompts", use_container_width=True):
            _close_all_dialogs()
            st.toast("🕒 Scheduled: Automated prompts and scheduled reminders.", icon="🕒")
    
        if st.button("📚  Library", key="nav_btn_library", help="Library of Prompts, Documents & Knowledge", use_container_width=True):
            _close_all_dialogs()
            st.session_state.active_nav = "library"
            st.rerun()
    
        if st.button("🧩  Plugins", key="nav_btn_plugins", help="Plugins & Extensions (Web Search, Code, DALL-E)", use_container_width=True):
            _close_all_dialogs()
            st.session_state.active_nav = "plugins"
            st.rerun()
    
        if st.button("💻  Codex", key="nav_btn_codex", help="Codex: Developer Mode & Code Assistant", use_container_width=True):
            _close_all_dialogs()
            st.session_state._injected_prompt = "Write clean Python code to demonstrate real-time async stream processing"
            st.session_state.active_nav = "chat"
            st.toast("💻 Codex Developer Mode active!", icon="💻")
            st.rerun()
    
        if st.button("⋯  Explore", key="nav_btn_explore", help="Explore custom GPTs and AI models", use_container_width=True):
            _close_all_dialogs()
            st.session_state.active_nav = "explore"
            st.rerun()
    
        st.markdown("<div style='height: 1px; background: rgba(255, 255, 255, 0.08); margin: 6px 0 6px 0;'></div>", unsafe_allow_html=True)
    
        # 3. Search Chats Box (Line-by-line, Flush Left)
        def _clear_chat_search():
            st.session_state.sidebar_chat_search = ""

        chat_search_query = st.text_input(
            "Search chats",
            placeholder="🔍 Search chats...",
            key="sidebar_chat_search",
            label_visibility="collapsed"
        )
        if chat_search_query and chat_search_query.strip():
            st.button("✕  Clear search", key="btn_clear_chat_search", on_click=_clear_chat_search, use_container_width=True)
    
        st.markdown("<div style='height: 2px;'></div>", unsafe_allow_html=True)
    
        # 4. Chat filters / Model Selector (Line-by-line)
        with st.container(key="sidebar_model_select"):
            selected_model = st.selectbox(
                "Chat filters",
                options=AVAILABLE_MODELS,
                index=AVAILABLE_MODELS.index(st.session_state.selected_model) if st.session_state.selected_model in AVAILABLE_MODELS else 1,
                label_visibility="collapsed"
            )
            st.session_state.selected_model = selected_model
    
        st.markdown("<div style='height: 2px;'></div>", unsafe_allow_html=True)
    
        # 5. "CHAT HISTORY" Section Header + Refresh (Line-by-line, Zero Box)
        col_hist_title, col_refresh = st.columns([0.80, 0.20])
        with col_hist_title:
            st.markdown('''
                <div style="display: flex; align-items: center; gap: 6px; color: #9ca3af; font-size: 0.78rem; font-weight: 600; letter-spacing: 0.5px; padding-left: 4px; padding-top: 5px;">
                    <span>💬</span>
                    <span>HISTORY</span>
                </div>
            ''', unsafe_allow_html=True)
        with col_refresh:
            if st.button("🔄", key="refresh_chats_btn", help="Refresh Chat History", use_container_width=True):
                st.session_state.chats = None
                st.session_state.sidebar_chat_limit = 5
                st.rerun()
    
        st.markdown("<div style='height: 2px;'></div>", unsafe_allow_html=True)
    
        # 8. Chat History Items: Left-Aligned Speech Bubble + Title + Three Dots (Icon + Name)
        if backend_online and st.session_state.user_id:
            chat_sessions = fetch_user_chats(st.session_state.user_id)
            
            if chat_search_query and chat_search_query.strip():
                sq = chat_search_query.strip().lower()
                filtered_sessions = [c for c in chat_sessions if sq in c.get("title", "").lower()]
                st.markdown(f"<div style='font-size: 0.74rem; color: #10a37f; margin-bottom: 4px; padding-left: 2px;'>Found {len(filtered_sessions)} matching '{chat_search_query.strip()}'</div>", unsafe_allow_html=True)
            else:
                filtered_sessions = chat_sessions
    
            if not filtered_sessions:
                empty_msg = f"No chats match '{chat_search_query.strip()}'." if (chat_search_query and chat_search_query.strip()) else "No chat history yet."
                st.markdown(f'''
                    <div style="padding: 10px 8px; text-align: center; color: #64748b; font-size: 0.80rem;">
                        <em>{empty_msg}</em>
                    </div>
                ''', unsafe_allow_html=True)
            else:
                # User change detection: Reset pagination when user switches
                current_uid = st.session_state.user_id
                if st.session_state.get("_last_sidebar_user_id") != current_uid:
                    st.session_state._last_sidebar_user_id = current_uid
                    st.session_state.sidebar_chat_limit = 5
                    st.session_state.chats = None

                # ChatGPT-Style Sectioning: Pinned Chats at top, followed by Recent Chats
                pinned_ids = set(st.session_state.get("pinned_chats", []))
                pinned_sessions = [c for c in filtered_sessions if c.get("chat_id") in pinned_ids]

                # Deduplication: Ensure unique chat entries in unpinned sessions
                seen_cids = set()
                unpinned_sessions = []
                for c in filtered_sessions:
                    cid = c.get("chat_id")
                    if cid and cid not in pinned_ids and cid not in seen_cids:
                        seen_cids.add(cid)
                        unpinned_sessions.append(c)

                # Virtual window limit: exactly 5 chats initially, then loaded via virtual scrolling
                PAGE_SIZE = 5
                if "sidebar_chat_limit" not in st.session_state or st.session_state.get("_last_sidebar_page_size") != PAGE_SIZE:
                    st.session_state.sidebar_chat_limit = PAGE_SIZE
                    st.session_state._last_sidebar_page_size = PAGE_SIZE

                # Ensure active chat is never cut off by virtual scrolling window
                if st.session_state.current_chat_id:
                    active_indices = [
                        idx for idx, c in enumerate(unpinned_sessions)
                        if c.get("chat_id") == st.session_state.current_chat_id
                    ]
                    if active_indices and active_indices[0] >= st.session_state.sidebar_chat_limit:
                        st.session_state.sidebar_chat_limit = ((active_indices[0] // PAGE_SIZE) + 1) * PAGE_SIZE

                visible_unpinned = unpinned_sessions[:st.session_state.sidebar_chat_limit]

                # Helper function to render a chat row consistently
                def _render_chat_row(chat, is_pinned_item=False):
                    cid = chat["chat_id"]
                    ctitle = chat.get("title", "New Conversation")
                    is_active = (cid == st.session_state.current_chat_id)

                    words = ctitle.split()
                    first_words = " ".join(words[:8]) + ("..." if len(words) > 8 else "")

                    c_chat, c_dots = st.columns([0.84, 0.16])
                    with c_chat:
                        icon = "📌" if is_pinned_item else "💬"
                        btn_label = f"{icon}  **{first_words}**" if is_active else f"{icon}  {first_words}"
                        if st.button(btn_label, key=f"open_chat_{cid}", use_container_width=True, disabled=False):
                            _close_all_dialogs()
                            if not is_active:
                                st.session_state.current_chat_id = cid
                                st.session_state.current_chat_title = ctitle
                                st.session_state.messages = fetch_chat_messages(cid)
                                st.session_state.confirm_del_cid = None
                                st.rerun()

                    pop_ver = st.session_state.get(f"pop_ver_{cid}", 0)
                    with c_dots:
                        with st.popover("⋯", key=f"chat_menu_pop_{cid}_{pop_ver}"):
                            st.markdown(f"<div style='font-size:0.84rem;font-weight:600;color:#ececec;margin-bottom:6px;'>{first_words}</div>", unsafe_allow_html=True)
                            
                            # 1. Rename chat
                            with st.expander("✏️ Rename", expanded=False):
                                new_name_val = st.text_input("New title", value=ctitle, key=f"ren_input_{cid}", label_visibility="collapsed")
                                if st.button("Save", key=f"btn_ren_save_{cid}", use_container_width=True):
                                    if new_name_val.strip() and new_name_val.strip() != ctitle:
                                        api_rename_chat(cid, new_name_val.strip())
                                        if st.session_state.current_chat_id == cid:
                                            st.session_state.current_chat_title = new_name_val.strip()
                                        st.session_state.chats = None
                                        st.session_state[f"pop_ver_{cid}"] = pop_ver + 1
                                        st.toast("Chat renamed!", icon="✏️")
                                        st.rerun()

                            # 2. Pin / Unpin
                            _is_already_pinned = cid in st.session_state.get("pinned_chats", [])
                            _pin_txt = "📌 Unpin chat" if _is_already_pinned else "📌 Pin chat"
                            if st.button(_pin_txt, key=f"btn_pop_pin_{cid}", use_container_width=True):
                                if _is_already_pinned:
                                    st.session_state.pinned_chats = [x for x in st.session_state.pinned_chats if x != cid]
                                    st.toast(f"Unpinned: {first_words}", icon="📌")
                                else:
                                    st.session_state.pinned_chats = st.session_state.get("pinned_chats", []) + [cid]
                                    st.toast(f"Pinned: {first_words}", icon="📌")
                                st.session_state[f"pop_ver_{cid}"] = pop_ver + 1
                                st.rerun()

                            st.markdown("<div style='height:1px;background:rgba(255,255,255,0.08);margin:6px 0;'></div>", unsafe_allow_html=True)

                            # 3. Delete Chat
                            if st.button("🗑️ Delete chat", key=f"btn_pop_del_{cid}", use_container_width=True):
                                if delete_chat(cid):
                                    api_delete_draft(cid)
                                    if "_chat_drafts" in st.session_state:
                                        st.session_state._chat_drafts.pop(cid, None)
                                    if st.session_state.current_chat_id == cid:
                                        st.session_state.current_chat_id = None
                                        st.session_state.messages = []
                                        st.session_state._active_draft_current_chat = "new"
                                    st.session_state.chats = None
                                    st.session_state.confirm_del_cid = None
                                    st.session_state.sidebar_search_query = ""
                                    st.toast("Chat deleted", icon="🗑️")
                                    st.rerun()

                    st.markdown("<div style='height: 1px;'></div>", unsafe_allow_html=True)

                # Render Pinned Chats if any exist
                if pinned_sessions:
                    st.markdown('''
                        <div style="font-size: 0.70rem; font-weight: 700; color: #64748b; letter-spacing: 0.6px; margin: 6px 0 4px 4px;">
                            PINNED
                        </div>
                    ''', unsafe_allow_html=True)
                    for pchat in pinned_sessions:
                        _render_chat_row(pchat, is_pinned_item=True)

                    if visible_unpinned:
                        st.markdown('''
                            <div style="font-size: 0.70rem; font-weight: 700; color: #64748b; letter-spacing: 0.6px; margin: 10px 0 4px 4px;">
                                RECENT
                            </div>
                        ''', unsafe_allow_html=True)

                # Render Visible Unpinned Chats
                for uchat in visible_unpinned:
                    _render_chat_row(uchat, is_pinned_item=False)

                # Automatic Infinite Scrolling Sentinel & Headless Trigger
                total_unpinned = len(unpinned_sessions)
                has_more = total_unpinned > len(visible_unpinned)

                if has_more:
                    # Interactive & auto-trigger sentinel button (ChatGPT animated loading dots)
                    if st.button("● ● ●", key="btn_sidebar_auto_load_more", use_container_width=True):
                        st.session_state.sidebar_chat_limit += PAGE_SIZE
                        st.rerun()

                # Client-Side Smooth Scrolling, Position Memory & Automatic Infinite Scroll
                sidebar_scroll_js = '''
                    <script>
                    (function() {
                        const parentDoc = (window.parent && window.parent.document) ? window.parent.document : document;
                        const parentWin = window.parent || window;
                        const sidebarUserContent = parentDoc.querySelector('section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]');
                        if (!sidebarUserContent) return;

                        // 1. Instant & seamless scroll position restoration across Streamlit reruns
                        const savedScroll = parentWin.sessionStorage.getItem("nexus_sidebar_scroll_pos");
                        if (savedScroll !== null) {
                            const targetTop = parseInt(savedScroll, 10);
                            if (!isNaN(targetTop) && targetTop > 0) {
                                sidebarUserContent.scrollTop = targetTop;
                                requestAnimationFrame(function() {
                                    sidebarUserContent.scrollTop = targetTop;
                                });
                            }
                        }

                        // Helper function to safely trigger next batch loading
                        function triggerAutoLoadMore() {
                            if (parentWin.__nexusLoadingChats) return;
                            const loadBtn = parentDoc.querySelector('div.st-key-btn_sidebar_auto_load_more button');
                            if (!loadBtn) return;

                            parentWin.__nexusLoadingChats = true;
                            parentWin.sessionStorage.setItem("nexus_sidebar_scroll_pos", sidebarUserContent.scrollTop.toString());

                            try {
                                const evt = new MouseEvent('click', { bubbles: true, cancelable: true, view: parentWin });
                                loadBtn.dispatchEvent(evt);
                            } catch(e) {}
                            try {
                                loadBtn.click();
                            } catch(e) {}

                            setTimeout(function() {
                                parentWin.__nexusLoadingChats = false;
                            }, 1200);
                        }

                        // 2. Scroll listener: checks distance to bottom with 140px threshold
                        function onSidebarScroll() {
                            parentWin.sessionStorage.setItem("nexus_sidebar_scroll_pos", sidebarUserContent.scrollTop.toString());
                            const scrollBottom = sidebarUserContent.scrollHeight - sidebarUserContent.scrollTop - sidebarUserContent.clientHeight;

                            if (scrollBottom <= 140 && !parentWin.__nexusLoadingChats) {
                                triggerAutoLoadMore();
                            }
                        }

                        // 3. Wheel listener: triggers auto-load when user scrolls down with mousewheel/touchpad
                        function onSidebarWheel(e) {
                            if (e.deltaY > 0 && !parentWin.__nexusLoadingChats) {
                                const scrollBottom = sidebarUserContent.scrollHeight - sidebarUserContent.scrollTop - sidebarUserContent.clientHeight;
                                if (scrollBottom <= 140 || sidebarUserContent.scrollHeight <= sidebarUserContent.clientHeight + 25) {
                                    triggerAutoLoadMore();
                                }
                            }
                        }

                        if (!sidebarUserContent.dataset.nexusScrollBound) {
                            sidebarUserContent.dataset.nexusScrollBound = "true";
                            sidebarUserContent.addEventListener("scroll", onSidebarScroll, { passive: true });
                            sidebarUserContent.addEventListener("wheel", onSidebarWheel, { passive: true });
                        }

                        // 4. IntersectionObserver on the trigger button
                        const loadBtn = parentDoc.querySelector('div.st-key-btn_sidebar_auto_load_more button');
                        if (loadBtn && !loadBtn.dataset.nexusObserved) {
                            loadBtn.dataset.nexusObserved = "true";
                            const observer = new IntersectionObserver(function(entries) {
                                for (let entry of entries) {
                                    if (entry.isIntersecting && !parentWin.__nexusLoadingChats) {
                                        const isNearBottom = (sidebarUserContent.scrollHeight - sidebarUserContent.scrollTop - sidebarUserContent.clientHeight) <= 140;
                                        if (sidebarUserContent.scrollTop > 5 || isNearBottom) {
                                            triggerAutoLoadMore();
                                            break;
                                        }
                                    }
                                }
                            }, {
                                root: sidebarUserContent,
                                rootMargin: "80px"
                            });
                            observer.observe(loadBtn);
                        }
                    })();
                    </script>
                '''
                if hasattr(st, "html"):
                    try:
                        st.html(sidebar_scroll_js, unsafe_allow_javascript=True)
                    except TypeError:
                        st.components.v1.html(sidebar_scroll_js, height=0, width=0)
                else:
                    st.components.v1.html(sidebar_scroll_js, height=0, width=0)

        # 9. User Profile Popover (Clean Bottom Placement in Sidebar matching target reference design)
        account_me_data = st.session_state.get("account_me_data", {})
        sidebar_profile_name = (
            account_me_data.get("name")
            or st.session_state.get("user_full_name")
            or "User"
        )
        sidebar_profile_email = (
            account_me_data.get("email")
            or st.session_state.get("user_email")
            or ""
        )

        # Clean title-cased display name (e.g. MOHIT YADAV -> Mohit Yadav)
        raw_name = sidebar_profile_name.strip()
        formatted_name = raw_name.title() if raw_name.isupper() else raw_name

        # Calculate user initials for the circular avatar badge (e.g. Mohit Yadav -> MY)
        name_parts = [p for p in formatted_name.split() if p]
        if len(name_parts) >= 2:
            initials = (name_parts[0][0] + name_parts[1][0]).upper()
        elif len(name_parts) == 1 and len(name_parts[0]) >= 2:
            initials = name_parts[0][:2].upper()
        elif len(name_parts) == 1:
            initials = name_parts[0][0].upper()
        else:
            initials = "U"

        # Account plan (defaulting to Free if not specified)
        sidebar_plan = account_me_data.get("plan") or "Free"

        # Circular purple avatar (32px diameter) with white user initials matching target design
        purple_avatar_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">'
            f'<circle cx="16" cy="16" r="16" fill="#9b59b6"/>'
            f'<text x="50%" y="54%" text-anchor="middle" dominant-baseline="middle" fill="#ffffff" '
            f'font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif" '
            f'font-size="13" font-weight="700">{initials}</text>'
            f'</svg>'
        )
        purple_avatar_b64 = f"data:image/svg+xml;base64,{base64.b64encode(purple_avatar_svg.encode('utf-8')).decode('utf-8')}"

        st.markdown(
            f'''
        <style>
        /* Fixed Bottom Profile Component matching target design */
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"],
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile,
        div.st-key-sidebar_bottom_profile,
        div[class*="sidebar_bottom_profile"] {{
            position: fixed !important;
            left: 12px !important;
            bottom: 12px !important;
            width: 236px !important;
            z-index: 9999 !important;
            background: transparent !important;
            padding: 0 !important;
            margin: 0 !important;
            box-sizing: border-box !important;
        }}

        /* Ensure chat history scrolls smoothly above fixed profile */
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
            padding-bottom: 90px !important;
            scroll-behavior: smooth !important;
            overflow-y: auto !important;
            overflow-x: hidden !important;
        }}

        /* ChatGPT-style Infinite Scroll Loading Sentinel & Trigger Button */
        div.st-key-btn_sidebar_auto_load_more,
        div[class*="st-key-btn_sidebar_auto_load_more"] {{
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            padding: 4px 0 8px 0 !important;
            width: 100% !important;
            box-sizing: border-box !important;
        }}

        div.st-key-btn_sidebar_auto_load_more button,
        div[class*="st-key-btn_sidebar_auto_load_more"] button {{
            opacity: 1 !important;
            position: relative !important;
            left: 0 !important;
            top: 0 !important;
            width: 100% !important;
            height: 32px !important;
            min-height: 32px !important;
            margin: 0 !important;
            padding: 0 !important;
            border: none !important;
            border-radius: 8px !important;
            background: transparent !important;
            background-color: transparent !important;
            color: rgba(255, 255, 255, 0.45) !important;
            cursor: pointer !important;
            pointer-events: auto !important;
            overflow: hidden !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            font-size: 0.95rem !important;
            letter-spacing: 5px !important;
            transition: all 0.15s ease !important;
            box-shadow: none !important;
            outline: none !important;
        }}

        div.st-key-btn_sidebar_auto_load_more button:hover,
        div[class*="st-key-btn_sidebar_auto_load_more"] button:hover {{
            background: rgba(255, 255, 255, 0.08) !important;
            background-color: rgba(255, 255, 255, 0.08) !important;
            color: #ffffff !important;
        }}

        div.st-key-btn_sidebar_auto_load_more button div[data-testid="stMarkdownContainer"],
        div.st-key-btn_sidebar_auto_load_more button p,
        div[class*="st-key-btn_sidebar_auto_load_more"] button div[data-testid="stMarkdownContainer"],
        div[class*="st-key-btn_sidebar_auto_load_more"] button p {{
            color: inherit !important;
            font-size: inherit !important;
            letter-spacing: inherit !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            animation: nexusDotPulse 1.2s infinite ease-in-out both !important;
            margin: 0 !important;
            padding: 0 !important;
            width: 100% !important;
        }}

        @keyframes nexusDotPulse {{
            0%, 80%, 100% {{
                transform: scale(0.75);
                opacity: 0.3;
            }}
            40% {{
                transform: scale(1.15);
                opacity: 0.9;
            }}
        }}

        /* Hide profile completely when sidebar is collapsed */
        section[data-testid="stSidebar"][aria-expanded="false"] div.st-key-sidebar_bottom_profile,
        section[data-testid="stSidebar"][aria-expanded="false"] div[class*="sidebar_bottom_profile"],
        section[data-testid="stSidebar"][aria-expanded="false"] ~ * div.st-key-sidebar_bottom_profile {{
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }}

        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile [data-testid="stPopover"],
        div.st-key-sidebar_bottom_profile [data-testid="stPopover"],
        div[class*="sidebar_bottom_profile"] [data-testid="stPopover"] {{
            width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
        }}

        /* Profile trigger button: Light background, 48px height, rounded corners, subtle border */
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile_popover button,
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] [data-testid="stPopoverButton"],
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile [data-testid="stPopoverButton"],
        div.st-key-sidebar_bottom_profile button,
        div[class*="sidebar_bottom_profile"] button {{
            position: relative !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: 48px !important;
            min-height: 48px !important;
            max-height: 48px !important;
            display: flex !important;
            flex-direction: row !important;
            align-items: center !important;
            justify-content: flex-start !important;
            padding: 4px 10px 4px 48px !important;
            border: 1px solid rgba(0, 0, 0, 0.08) !important;
            border-radius: 10px !important;
            background: #ffffff !important;
            background-color: #ffffff !important;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05) !important;
            transition: all 0.18s ease-in-out !important;
            cursor: pointer !important;
            overflow: hidden !important;
        }}

        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button:hover,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button:hover,
        div.st-key-sidebar_bottom_profile button:hover,
        div[class*="sidebar_bottom_profile"] button:hover {{
            background: #f8fafc !important;
            background-color: #f8fafc !important;
            border-color: rgba(0, 0, 0, 0.14) !important;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.08) !important;
        }}

        /* Circular purple avatar with initials on the left (32px diameter, exact RGB(155, 89, 182)) */
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button::before,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button::before,
        div.st-key-sidebar_bottom_profile button::before,
        div[class*="sidebar_bottom_profile"] button::before {{
            content: '' !important;
            position: absolute !important;
            left: 8px !important;
            top: 50% !important;
            transform: translateY(-50%) !important;
            width: 32px !important;
            height: 32px !important;
            min-width: 32px !important;
            min-height: 32px !important;
            border-radius: 50% !important;
            background-image: url('{purple_avatar_b64}') !important;
            background-size: 32px 32px !important;
            background-position: center !important;
            background-repeat: no-repeat !important;
            box-shadow: 0 1px 3px rgba(155, 89, 182, 0.25) !important;
            z-index: 2 !important;
            pointer-events: none !important;
            flex-shrink: 0 !important;
        }}

        /* Vertical column alignment for username and plan text */
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button > div,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button > div,
        div.st-key-sidebar_bottom_profile button > div,
        div[class*="sidebar_bottom_profile"] button > div {{
            display: flex !important;
            align-items: center !important;
            justify-content: flex-start !important;
            width: 100% !important;
            overflow: hidden !important;
        }}

        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button div[data-testid="stMarkdownContainer"],
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button div[data-testid="stMarkdownContainer"],
        div.st-key-sidebar_bottom_profile button div[data-testid="stMarkdownContainer"],
        div[class*="sidebar_bottom_profile"] button div[data-testid="stMarkdownContainer"] {{
            display: flex !important;
            flex-direction: column !important;
            align-items: flex-start !important;
            justify-content: center !important;
            line-height: 1.2 !important;
            margin: 0 !important;
            padding: 0 !important;
            width: auto !important;
            max-width: 170px !important;
            overflow: hidden !important;
            text-align: left !important;
        }}

        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button p,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button p,
        div.st-key-sidebar_bottom_profile button p,
        div[class*="sidebar_bottom_profile"] button p {{
            display: flex !important;
            flex-direction: column !important;
            align-items: flex-start !important;
            justify-content: center !important;
            gap: 1px !important;
            margin: 0 !important;
            padding: 0 !important;
            line-height: 1.2 !important;
            text-align: left !important;
            white-space: nowrap !important;
            overflow: hidden !important;
        }}

        /* Dark username text */
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button p strong,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button p strong,
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button strong,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button strong,
        div.st-key-sidebar_bottom_profile button strong,
        div[class*="sidebar_bottom_profile"] button strong {{
            color: #0d0d0d !important;
            font-size: 13.5px !important;
            font-weight: 600 !important;
            line-height: 1.2 !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
            max-width: 170px !important;
            display: block !important;
            text-align: left !important;
        }}

        /* Muted gray plan text directly below username */
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button p span,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button p span,
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button span,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button span,
        div.st-key-sidebar_bottom_profile button span,
        div[class*="sidebar_bottom_profile"] button span {{
            color: #5d5d5d !important;
            font-size: 11.5px !important;
            font-weight: 400 !important;
            line-height: 1.2 !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
            max-width: 170px !important;
            display: block !important;
            text-align: left !important;
        }}

        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button p br,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button p br,
        div.st-key-sidebar_bottom_profile button p br,
        div[class*="sidebar_bottom_profile"] button p br {{
            display: none !important;
        }}

        /* Hide chevron icon to match clean reference screenshot */
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button svg,
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button svg,
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button [data-testid="stIconMaterial"],
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button [data-testid="stIconMaterial"],
        section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button div[aria-hidden="true"],
        section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button div[aria-hidden="true"],
        div.st-key-sidebar_bottom_profile button svg,
        div[class*="sidebar_bottom_profile"] button svg,
        div.st-key-sidebar_bottom_profile button [data-testid="stIconMaterial"],
        div[class*="sidebar_bottom_profile"] button [data-testid="stIconMaterial"] {{
            display: none !important;
            visibility: hidden !important;
            width: 0 !important;
            height: 0 !important;
        }}

        div[data-testid="stPopoverBody"] {{
            width: 300px;
            padding: 12px;
            border-radius: 16px;
            background: #212124 !important;
            border: 1px solid #37383d !important;
            color: #ececec !important;
        }}
        div[data-testid="stPopoverBody"] *,
        div[data-testid="stPopoverBody"] [data-testid="stMarkdownContainer"] {{
            color: #ececec !important;
        }}
        div[data-testid="stPopoverBody"] input,
        div[data-testid="stPopoverBody"] textarea,
        div[data-testid="stPopoverBody"] div[data-baseweb="select"] > div {{
            background: #292a30 !important;
            color: #f3f4f6 !important;
            border-color: #41424a !important;
        }}
        div[data-testid="stPopoverBody"] .stButton > button {{
            box-sizing: border-box;
            width: 100%;
            min-height: 44px;
            justify-content: flex-start;
            border: 0;
            border-radius: 8px;
            background: transparent !important;
            color: #ececec !important;
            font-size: 15px;
            text-align: left;
        }}
        div[data-testid="stPopoverBody"] .stButton > button:hover {{
            background: #343438 !important;
            border-color: #4a4b52 !important;
        }}
        div[data-testid="stPopoverBody"] hr {{
            margin: 6px 0;
            border-color: rgba(255, 255, 255, 0.12) !important;
        }}
        </style>
        '''
        ,
            unsafe_allow_html=True,
        )

        with st.container(key="sidebar_bottom_profile"):
            with st.popover(
                f"**{formatted_name}**  \n:gray[{sidebar_plan}]",
                use_container_width=True,
                key="sidebar_bottom_profile_popover",
            ):
                st.markdown(f'''
                    <div style="display: flex; align-items: center; gap: 12px; padding: 4px 0 10px 0;">
                        <img src="{purple_avatar_b64}" style="width: 44px; height: 44px; border-radius: 50%; object-fit: cover; box-shadow: 0 2px 8px rgba(155, 89, 182, 0.4); flex-shrink: 0;" />
                        <div style="overflow: hidden;">
                            <div style="font-weight: 600; color: #ececec; font-size: 1.05rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{formatted_name}</div>
                            <div style="font-size: 0.85rem; color: #9ca3af; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{sidebar_profile_email}</div>
                        </div>
                    </div>
                ''', unsafe_allow_html=True)
                st.divider()


                st.button(
                    f"✨ {_tr('Try Plus free')}",
                    key="sidebar_try_plus",
                    use_container_width=True,
                )
                if st.button(
                    f"⏱️ {_tr('Personalization')}",
                    key="sidebar_personalization",
                    use_container_width=True,
                ):
                    st.session_state.current_view = None
                    st.session_state.active_data = None
                    st.session_state.profile_dialog_open = False
                    st.session_state.settings_dialog_open = False
                    st.session_state.help_dialog_open = False
                    st.session_state.personalization_dialog_open = True
                    st.session_state._personalization_loaded = False
                    st.session_state.edit_mode_pref = False
                    st.session_state.pop("personalization_preferences", None)

                if st.button(
                    f"👤 {_tr('Profile')}",
                    key="sidebar_profile",
                    use_container_width=True,
                ):
                    st.session_state.current_view = None
                    st.session_state.active_data = None
                    st.session_state.personalization_dialog_open = False
                    st.session_state.settings_dialog_open = False
                    st.session_state.help_dialog_open = False
                    st.session_state.profile_dialog_open = True
                    st.session_state._profile_dialog_loaded = False
                    st.session_state.edit_mode_profile = False
                    st.session_state.pop("profile_dialog_data", None)

                if st.button(
                    f"⚙️ {_tr('Settings')}",
                    key="sidebar_settings",
                    use_container_width=True,
                ):
                    st.session_state.current_view = None
                    st.session_state.active_data = None
                    st.session_state.personalization_dialog_open = False
                    st.session_state.profile_dialog_open = False
                    st.session_state.help_dialog_open = False
                    st.session_state.settings_dialog_open = True
                    st.session_state._settings_dialog_loaded = False
                    st.session_state.edit_mode_settings = False
                    st.session_state.pop("settings_dialog_data", None)

                st.divider()

                if st.button(
                    f"? {_tr('Help')}",
                    key="sidebar_help",
                    use_container_width=True,
                ):
                    st.session_state.current_view = None
                    st.session_state.active_data = None
                    st.session_state.personalization_dialog_open = False
                    st.session_state.profile_dialog_open = False
                    st.session_state.settings_dialog_open = False
                    st.session_state.help_dialog_open = True
                    st.session_state._help_dialog_loaded = False
                    st.session_state.pop("help_dialog_data", None)
                    st.rerun()

                if st.button(
                    f"🚪 {_tr('Log out')}",
                    key="sidebar_log_out",
                    use_container_width=True,
                ):
                    with st.spinner("Logging out..."):
                        logout_result = api_account_logout(
                            st.session_state.get("auth_token")
                        )
                    if not logout_result.get("success"):
                        st.toast(
                            f"Server logout failed: {logout_result.get('error', 'Unknown error')}",
                            icon="⚠️",
                        )
                    else:
                        st.toast("Logged out successfully!")

                    current_sid = st.query_params.get("sid", "")
                    if current_sid:
                        remove_tab_session(current_sid)
                    st.query_params.clear()

                    for state_key in list(st.session_state.keys()):
                        del st.session_state[state_key]
                    st.rerun()

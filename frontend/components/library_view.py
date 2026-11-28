"""Library Component - ChatGPT-style document storage, file manager, and knowledge hub."""
import os
import streamlit as st
from config import API_BASE_URL
from api_client import (
    api_get_user_files,
    api_delete_file,
    api_get_library_templates,
    get_auth_headers
)
import requests


def format_bytes(size_bytes: int) -> str:
    """Format bytes into readable KB or MB."""
    if not size_bytes:
        return "0 B"
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


def get_file_icon(ftype: str) -> str:
    """Return appropriate icon for file category."""
    icons = {
        "pdf": "📄",
        "image": "🖼️",
        "code_document": "💻",
        "video": "🎥",
        "audio": "🎵",
        "document": "📋"
    }
    return icons.get(ftype, "📁")


def render_library_view():
    """Render the ChatGPT-style Library interface."""
    user_id = st.session_state.get("user_id", "")

    # Top Header & Back to Chat
    c_back, c_title = st.columns([0.2, 0.8])
    with c_back:
        if st.button("← Back to Chat", key="btn_library_back_chat", use_container_width=True):
            st.session_state.active_nav = "chat"
            st.rerun()

    st.markdown("""
        <div style="margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 6px;">
                <span style="font-size: 1.8rem;">📚</span>
                <span style="font-size: 1.6rem; font-weight: 700; color: #ffffff; letter-spacing: -0.5px;">Library & Documents</span>
            </div>
            <div style="color: #9ca3af; font-size: 0.92rem;">
                Upload, manage, and attach your documents, datasets, and knowledge files to AI conversations.
            </div>
        </div>
    """, unsafe_allow_html=True)

    tab_files, tab_templates = st.tabs(["📁 My Uploaded Files", "⚡ Prompt Blueprints"])

    with tab_files:
        # File Upload Box
        with st.expander("⬆️ Upload New File or Document to Library", expanded=False):
            uploaded_file = st.file_uploader(
                "Choose a document, code file, or picture",
                type=["pdf", "txt", "py", "json", "csv", "md", "png", "jpg", "jpeg", "mp4", "mp3"],
                key="library_file_uploader"
            )
            if uploaded_file is not None:
                if st.button("Save to Library", key="btn_confirm_library_upload", type="primary"):
                    with st.spinner("Uploading and indexing file in Library..."):
                        try:
                            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type or "application/octet-stream")}
                            data = {"user_id": str(user_id), "chat_id": str(st.session_state.get("current_chat_id") or "")}
                            r = requests.post(
                                f"{API_BASE_URL}/chats/upload",
                                files=files,
                                data=data,
                                headers=get_auth_headers(),
                                timeout=15.0
                            )
                            if r.status_code in (200, 201):
                                st.toast("✅ File saved to your Library!", icon="📁")
                                st.rerun()
                            else:
                                st.error(f"Upload failed: {r.text}")
                        except Exception as e:
                            st.error(f"Upload error: {str(e)}")

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        # Search Bar
        c_search, c_count = st.columns([0.75, 0.25])
        with c_search:
            search_query = st.text_input("Filter library files", placeholder="🔍 Search by file name or type...", label_visibility="collapsed", key="library_search_input")

        # Fetch user files
        files_res = api_get_user_files(user_id=user_id)
        user_files = files_res.get("files", []) if files_res.get("success") else []

        if search_query and search_query.strip():
            sq = search_query.strip().lower()
            user_files = [f for f in user_files if sq in f.get("filename", "").lower() or sq in f.get("file_type", "").lower()]

        with c_count:
            st.markdown(f"<div style='padding-top: 8px; color: #9ca3af; font-size: 0.88rem; text-align: right;'><b>{len(user_files)}</b> files stored</div>", unsafe_allow_html=True)

        if not user_files:
            st.info("No files found in your Library. Use the 'Upload New File' box above to save documents.")
        else:
            for f in user_files:
                fid = f.get("file_id")
                fname = f.get("filename", "Untitled")
                ftype = f.get("file_type", "document")
                fsize = format_bytes(f.get("size_bytes", 0))
                c_date = f.get("created_at", "")[:10]
                icon = get_file_icon(ftype)
                furl = f"{API_BASE_URL}{f.get('file_url', f'/chats/files/{fid}')}"

                with st.container(border=True):
                    c_info, c_attach, c_dl, c_del = st.columns([0.52, 0.20, 0.14, 0.14])

                    with c_info:
                        st.markdown(f"""
                            <div style="display: flex; align-items: center; gap: 10px;">
                                <span style="font-size: 1.4rem;">{icon}</span>
                                <div>
                                    <div style="font-weight: 600; color: #ececec; font-size: 0.95rem;">{fname}</div>
                                    <div style="font-size: 0.78rem; color: #9ca3af;">{ftype.upper()} • {fsize} • Uploaded {c_date}</div>
                                </div>
                            </div>
                        """, unsafe_allow_html=True)

                    with c_attach:
                        if st.button("💬 Attach to Chat", key=f"lib_attach_{fid}", use_container_width=True, help="Connect file directly into AI conversation"):
                            st.session_state._attached_file = {
                                "file_id": fid,
                                "filename": fname,
                                "file_type": ftype,
                                "file_url": f.get("file_url", f"/chats/files/{fid}")
                            }
                            st.session_state.active_nav = "chat"
                            st.toast(f"📎 Attached '{fname}' to active chat!", icon="✨")
                            st.rerun()

                    with c_dl:
                        st.markdown(f'<a href="{furl}" target="_blank" style="text-decoration: none;"><button style="width: 100%; padding: 6px 10px; background: #262629; border: 1px solid #3f3f46; border-radius: 8px; color: #e5e7eb; cursor: pointer; font-size: 0.85rem;">⬇️ Open</button></a>', unsafe_allow_html=True)

                    with c_del:
                        if st.button("🗑️", key=f"lib_del_{fid}", use_container_width=True, help="Delete file"):
                            res = api_delete_file(fid, user_id=user_id)
                            if res.get("success"):
                                st.toast(f"Deleted '{fname}'", icon="🗑️")
                                st.rerun()
                            else:
                                st.toast(f"Delete failed: {res.get('error')}", icon="⚠️")

                    # Preview text expander if available
                    if f.get("preview_text"):
                        with st.expander("📄 View Text Preview", expanded=False):
                            st.code(f["preview_text"][:800], language=ftype if ftype in ["python", "json", "markdown"] else None)

    with tab_templates:
        st.markdown("<div style='color: #9ca3af; font-size: 0.9rem; margin-bottom: 12px;'>Reusable prompt blueprints to quickly start complex technical and creative AI workflows.</div>", unsafe_allow_html=True)
        t_res = api_get_library_templates()
        items = t_res.get("items", []) if t_res.get("success") else []

        for item in items:
            with st.container(border=True):
                c_icon, c_desc, c_use = st.columns([0.1, 0.7, 0.2])
                with c_icon:
                    st.markdown(f"<div style='font-size: 2rem; text-align: center;'>{item.get('icon', '📝')}</div>", unsafe_allow_html=True)
                with c_desc:
                    st.markdown(f"**{item.get('title')}** <span style='font-size: 0.75rem; color: #38bdf8; background: rgba(56, 189, 248, 0.1); padding: 2px 8px; border-radius: 4px;'>{item.get('type')}</span>", unsafe_allow_html=True)
                    st.markdown(f"<span style='color: #9ca3af; font-size: 0.85rem;'>{item.get('description', '')}</span>", unsafe_allow_html=True)
                with c_use:
                    if st.button("Use in Chat", key=f"use_template_{item.get('id')}", use_container_width=True, type="primary"):
                        st.session_state._injected_prompt = item.get("prompt", "")
                        st.session_state.active_nav = "chat"
                        st.toast(f"🚀 Loaded template: {item.get('title')}!", icon="✨")
                        st.rerun()

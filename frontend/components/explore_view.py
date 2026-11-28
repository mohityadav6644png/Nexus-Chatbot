"""Explore Component - ChatGPT-style Custom GPTs and AI Tools Directory."""
import streamlit as st
from api_client import api_get_explore_features


def render_explore_view():
    """Render the ChatGPT-style Explore interface."""
    # Top Header & Back to Chat
    c_back, c_title = st.columns([0.2, 0.8])
    with c_back:
        if st.button("← Back to Chat", key="btn_explore_back_chat", use_container_width=True):
            st.session_state.active_nav = "chat"
            st.rerun()

    st.markdown("""
        <div style="margin-bottom: 18px;">
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 6px;">
                <span style="font-size: 1.8rem;">⋯</span>
                <span style="font-size: 1.6rem; font-weight: 700; color: #ffffff; letter-spacing: -0.5px;">Explore Custom GPTs</span>
            </div>
            <div style="color: #9ca3af; font-size: 0.92rem;">
                Discover and interact with specialized AI assistants crafted for programming, copywriting, data science, and research.
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Search and Category filter
    c_search, c_cat = st.columns([0.65, 0.35])
    with c_search:
        search_query = st.text_input(
            "Search GPTs",
            placeholder="🔍 Search assistants by name, skill, or keyword...",
            label_visibility="collapsed",
            key="explore_search_input"
        )
    with c_cat:
        category_filter = st.selectbox(
            "Category",
            options=["All Categories", "Programming", "Writing", "Analysis", "Creative", "Science", "Research"],
            label_visibility="collapsed",
            key="explore_cat_select"
        )

    # Fetch explore GPTs
    exp_res = api_get_explore_features()
    gpts = exp_res.get("gpts", [])

    # Filter by search
    if search_query and search_query.strip():
        sq = search_query.strip().lower()
        gpts = [g for g in gpts if sq in g.get("name", "").lower() or sq in g.get("desc", "").lower() or sq in g.get("category", "").lower()]

    # Filter by category
    if category_filter and category_filter != "All Categories":
        gpts = [g for g in gpts if g.get("category", "").lower() == category_filter.lower()]

    st.markdown(f"<div style='color: #9ca3af; font-size: 0.82rem; margin-bottom: 12px;'>Showing <b>{len(gpts)}</b> specialized assistants</div>", unsafe_allow_html=True)

    if not gpts:
        st.info("No AI assistants found matching your search. Try adjusting the category or search keywords.")
        return

    # Render GPTs in responsive grid
    cols_per_row = 2
    for i in range(0, len(gpts), cols_per_row):
        row_gpts = gpts[i:i + cols_per_row]
        cols = st.columns(cols_per_row)

        for col_idx, gpt in enumerate(row_gpts):
            with cols[col_idx]:
                gid = gpt.get("id")
                gname = gpt.get("name")
                gicon = gpt.get("icon", "🤖")
                gcat = gpt.get("category", "General")
                gbadge = gpt.get("badge", "Assistant")
                gdesc = gpt.get("desc", "")
                starters = gpt.get("starter_prompts", [])
                sys_prompt = gpt.get("system_prompt", "")

                with st.container(border=True):
                    # Header card
                    st.markdown(f"""
                        <div style="display: flex; align-items: flex-start; gap: 12px; margin-bottom: 8px;">
                            <div style="width: 44px; height: 44px; border-radius: 12px; background: #23252d; border: 1px solid #383b47; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; flex-shrink: 0;">
                                {gicon}
                            </div>
                            <div style="flex-grow: 1;">
                                <div style="display: flex; align-items: center; justify-content: space-between;">
                                    <span style="font-weight: 700; color: #ffffff; font-size: 1.05rem;">{gname}</span>
                                    <span style="font-size: 0.72rem; color: #38bdf8; background: rgba(56, 189, 248, 0.12); border: 1px solid rgba(56, 189, 248, 0.3); padding: 2px 7px; border-radius: 6px; font-weight: 600;">{gbadge}</span>
                                </div>
                                <div style="font-size: 0.76rem; color: #a1a1aa; margin-top: 2px;">Category: <b>{gcat}</b></div>
                            </div>
                        </div>
                        <div style="font-size: 0.86rem; color: #d4d4d8; line-height: 1.45; min-height: 48px; margin-bottom: 12px;">
                            {gdesc}
                        </div>
                    """, unsafe_allow_html=True)

                    # Quick Starter Prompts
                    if starters:
                        st.markdown("<div style='font-size: 0.76rem; color: #9ca3af; font-weight: 600; margin-bottom: 4px;'>QUICK PROMPTS:</div>", unsafe_allow_html=True)
                        for s_idx, starter in enumerate(starters[:2]):
                            if st.button(f"💬 \"{starter}\"", key=f"starter_{gid}_{s_idx}", use_container_width=True, help=f"Ask {gname}"):
                                st.session_state.current_chat_id = None
                                st.session_state.current_chat_title = f"{gname} Session"
                                st.session_state.messages = []
                                st.session_state._injected_prompt = starter
                                st.session_state._injected_system_prompt = sys_prompt
                                st.session_state.active_nav = "chat"
                                st.toast(f"🚀 Launched {gname}!", icon="✨")
                                st.rerun()

                    st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)

                    # Launch Full Assistant Button
                    if st.button(f"Start Chat with {gname}", key=f"launch_gpt_{gid}", use_container_width=True, type="primary"):
                        st.session_state.current_chat_id = None
                        st.session_state.current_chat_title = f"{gname} Session"
                        st.session_state.messages = []
                        st.session_state._injected_system_prompt = sys_prompt
                        st.session_state.active_nav = "chat"
                        st.toast(f"✨ Assistant {gname} active!", icon="🤖")
                        st.rerun()

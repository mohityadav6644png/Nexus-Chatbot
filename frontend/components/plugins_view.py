"""Plugins Component - ChatGPT-style live tool integrations and sandbox execution."""
import streamlit as st
from api_client import (
    api_get_plugins_list,
    api_execute_plugin
)


def get_plugin_connection_state(plugin_id: str, default_status: str) -> bool:
    """Retrieve connection state from session state."""
    key = f"plugin_connected_{plugin_id}"
    if key not in st.session_state:
        st.session_state[key] = (default_status == "connected")
    return st.session_state[key]


def set_plugin_connection_state(plugin_id: str, connected: bool) -> None:
    """Set plugin connection state in session state."""
    st.session_state[f"plugin_connected_{plugin_id}"] = connected


def render_plugins_view():
    """Render the ChatGPT-style Plugins & Integrations interface."""
    # Top Header & Back to Chat
    c_back, c_title = st.columns([0.2, 0.8])
    with c_back:
        if st.button("← Back to Chat", key="btn_plugins_back_chat", use_container_width=True):
            st.session_state.active_nav = "chat"
            st.rerun()

    st.markdown("""
        <div style="margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 6px;">
                <span style="font-size: 1.8rem;">🧩</span>
                <span style="font-size: 1.6rem; font-weight: 700; color: #ffffff; letter-spacing: -0.5px;">Plugins & Neural Integrations</span>
            </div>
            <div style="color: #9ca3af; font-size: 0.92rem;">
                Connect verified web tools, execution sandboxes, and custom APIs to empower AI reasoning.
            </div>
        </div>
    """, unsafe_allow_html=True)

    plugins_data = api_get_plugins_list()
    plugins = plugins_data.get("plugins", [])

    for p in plugins:
        pid = p.get("id")
        pname = p.get("name")
        picon = p.get("icon", "🔌")
        pdesc = p.get("desc", "")
        caps = p.get("capabilities", [])
        is_conn = get_plugin_connection_state(pid, p.get("status", "available"))

        status_badge = (
            '<span style="background: rgba(34, 197, 94, 0.15); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.35); padding: 3px 10px; border-radius: 999px; font-size: 0.76rem; font-weight: 600;">🟢 Connected</span>'
            if is_conn else
            '<span style="background: rgba(156, 163, 175, 0.12); color: #9ca3af; border: 1px solid rgba(156, 163, 175, 0.25); padding: 3px 10px; border-radius: 999px; font-size: 0.76rem; font-weight: 600;">⚪ Disconnected</span>'
        )

        with st.container(border=True):
            c_header_left, c_toggle = st.columns([0.78, 0.22])

            with c_header_left:
                st.markdown(f"""
                    <div style="display: flex; align-items: flex-start; gap: 12px;">
                        <span style="font-size: 2rem;">{picon}</span>
                        <div>
                            <div style="display: flex; align-items: center; gap: 10px;">
                                <span style="font-size: 1.1rem; font-weight: 700; color: #ffffff;">{pname}</span>
                                {status_badge}
                            </div>
                            <div style="color: #9ca3af; font-size: 0.88rem; margin-top: 4px;">{pdesc}</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            with c_toggle:
                btn_label = "Disconnect" if is_conn else "Connect"
                btn_type = "secondary" if is_conn else "primary"
                if st.button(btn_label, key=f"toggle_plugin_{pid}", use_container_width=True, type=btn_type):
                    new_state = not is_conn
                    set_plugin_connection_state(pid, new_state)
                    status_text = "connected" if new_state else "disconnected"
                    st.toast(f"{picon} {pname} {status_text}!", icon="🔌")
                    st.rerun()

            # Capability Badges
            if caps:
                badges_html = " ".join([f"<span style='background: #202127; color: #cbd5e1; border: 1px solid #333642; font-size: 0.75rem; padding: 2px 8px; border-radius: 6px; margin-right: 6px;'>{c}</span>" for c in caps])
                st.markdown(f"<div style='margin-top: 8px;'>{badges_html}</div>", unsafe_allow_html=True)

            # Interactive Test Console (Real actions per plugin)
            with st.expander(f"⚙️ Test & Configure {pname}", expanded=False):
                if not is_conn:
                    st.warning(f"Plugin is disconnected. Click 'Connect' above to enable real actions.")

                if pid == "web_search":
                    st.markdown("##### 🌐 Live Web Search Test Console")
                    st.caption("Directly queries open web knowledge and returns live fact-checked results.")
                    search_q = st.text_input("Enter search topic", value="Artificial Intelligence breakthroughs", key="plugin_ws_input")
                    if st.button("Run Live Search", key="btn_run_ws", disabled=not is_conn):
                        with st.spinner("Fetching live web facts..."):
                            exec_res = api_execute_plugin(plugin_id="web_search", query=search_q)
                            if exec_res.get("success"):
                                results = exec_res.get("results", [])
                                st.success(f"Found {len(results)} authoritative results:")
                                for r in results:
                                    st.markdown(f"- **[{r['title']}]({r['url']})**: {r['snippet']}")
                            else:
                                st.error(exec_res.get("error", "Web search failed."))

                elif pid == "code_interpreter":
                    st.markdown("##### 💻 Python Code Execution Sandbox")
                    st.caption("Safely evaluates mathematical formulas, algorithms, and transformations in isolated runtime.")
                    code_val = st.text_area(
                        "Python Code",
                        value="import math\n\ndef fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n\nprint([fibonacci(i) for i in range(1, 10)])",
                        height=120,
                        key="plugin_code_input"
                    )
                    if st.button("Execute Code", key="btn_run_code", disabled=not is_conn):
                        with st.spinner("Executing Python code in sandbox..."):
                            exec_res = api_execute_plugin(plugin_id="code_interpreter", code=code_val)
                            if exec_res.get("success"):
                                st.success("Execution Output:")
                                st.code(exec_res.get("output", ""))
                            else:
                                st.error(exec_res.get("error", "Execution failed."))

                elif pid == "pdf_reader":
                    st.markdown("##### 📄 Document & PDF Intelligence")
                    st.info("Document intelligence is linked to your Library. Upload PDF or code files to automatically extract text previews and query them in chat.")
                    if st.button("Open Library Files", key="btn_pdf_goto_lib"):
                        st.session_state.active_nav = "library"
                        st.rerun()

                elif pid == "custom_api":
                    st.markdown("##### 🔌 Custom REST Webhook Configuration")
                    st.caption("Provide an HTTP/HTTPS endpoint URL and optional Bearer token to connect your external API.")
                    custom_url = st.text_input("Endpoint URL", placeholder="https://api.example.com/v1/ping", key="plugin_cust_url")
                    custom_tok = st.text_input("Bearer Auth Token (Optional)", type="password", key="plugin_cust_tok")
                    if st.button("Test Ping & Verify Endpoint", key="btn_cust_ping"):
                        with st.spinner("Pinging endpoint..."):
                            exec_res = api_execute_plugin(plugin_id="custom_api", api_url=custom_url, token=custom_tok)
                            if exec_res.get("success"):
                                st.success(f"Connection verified! HTTP Status: {exec_res.get('status_code')}")
                                set_plugin_connection_state(pid, True)
                                st.rerun()
                            else:
                                st.error(f"Verification failed: {exec_res.get('error')}")
                                set_plugin_connection_state(pid, False)

                elif pid == "dalle_image":
                    st.markdown("##### 🎨 DALL-E Image Prompt Synthesis")
                    st.info("DALL-E image generation engine is connected. Prompt generation produces rich high-definition imagery.")
                    if st.button("Test Prompt Generator", key="btn_dalle_test", disabled=not is_conn):
                        st.session_state._injected_prompt = "Generate a photorealistic 8k image of futuristic artificial intelligence"
                        st.session_state.active_nav = "chat"
                        st.rerun()

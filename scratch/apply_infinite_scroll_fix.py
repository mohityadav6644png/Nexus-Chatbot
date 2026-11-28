"""Script to update sidebar and theme infinite scroll loading sentinel."""
import os

theme_path = os.path.abspath('frontend/theme.py')
sidebar_path = os.path.abspath('frontend/components/sidebar.py')

# 1. Update theme.py
with open(theme_path, 'r', encoding='utf-8') as f:
    theme_text = f.read()

target_theme = """    /* Headless Auto Load More Trigger Button */
    div.st-key-btn_sidebar_auto_load_more,
    div[class*="st-key-btn_sidebar_auto_load_more"],
    div.st-key-btn_sidebar_auto_load_more button,
    div[class*="st-key-btn_sidebar_auto_load_more"] button {
        opacity: 0 !important;
        position: absolute !important;
        left: -9999px !important;
        top: -9999px !important;
        width: 1px !important;
        height: 1px !important;
        min-height: 1px !important;
        margin: 0 !important;
        padding: 0 !important;
        border: none !important;
        pointer-events: none !important;
        overflow: hidden !important;
    }

    /* ChatGPT-style Infinite Scroll Loading Sentinel */
    .nexus-scroll-sentinel {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 10px 0 12px 0 !important;
        min-height: 24px !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }
    .nexus-infinite-loader {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 6px !important;
    }
    .nexus-infinite-loader .nexus-dot {
        width: 5px !important;
        height: 5px !important;
        border-radius: 50% !important;
        background-color: rgba(255, 255, 255, 0.45) !important;
        display: inline-block !important;
        animation: nexusDotPulse 1.2s infinite ease-in-out both !important;
    }
    .nexus-infinite-loader .nexus-dot:nth-child(1) { animation-delay: -0.32s !important; }
    .nexus-infinite-loader .nexus-dot:nth-child(2) { animation-delay: -0.16s !important; }
    .nexus-infinite-loader .nexus-dot:nth-child(3) { animation-delay: 0s !important; }

    @keyframes nexusDotPulse {
        0%, 80%, 100% {
            transform: scale(0.7);
            opacity: 0.25;
        }
        40% {
            transform: scale(1.15);
            opacity: 0.85;
        }
    }"""

replacement_theme = """    /* ChatGPT-style Infinite Scroll Loading Sentinel & Trigger Button */
    div.st-key-btn_sidebar_auto_load_more,
    div[class*="st-key-btn_sidebar_auto_load_more"] {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 4px 0 8px 0 !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }

    div.st-key-btn_sidebar_auto_load_more button,
    div[class*="st-key-btn_sidebar_auto_load_more"] button {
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
    }

    div.st-key-btn_sidebar_auto_load_more button:hover,
    div[class*="st-key-btn_sidebar_auto_load_more"] button:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
    }

    div.st-key-btn_sidebar_auto_load_more button div[data-testid="stMarkdownContainer"],
    div.st-key-btn_sidebar_auto_load_more button p,
    div[class*="st-key-btn_sidebar_auto_load_more"] button div[data-testid="stMarkdownContainer"],
    div[class*="st-key-btn_sidebar_auto_load_more"] button p {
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
    }

    @keyframes nexusDotPulse {
        0%, 80%, 100% {
            transform: scale(0.75);
            opacity: 0.3;
        }
        40% {
            transform: scale(1.15);
            opacity: 0.9;
        }
    }"""

c_norm = theme_text.replace('\r\n', '\n')
t_norm = target_theme.replace('\r\n', '\n')
r_norm = replacement_theme.replace('\r\n', '\n')
assert t_norm in c_norm, "Target not found in theme.py"
new_theme = c_norm.replace(t_norm, r_norm, 1)
if '\r\n' in theme_text:
    new_theme = new_theme.replace('\n', '\r\n')
with open(theme_path, 'w', encoding='utf-8') as f:
    f.write(new_theme)
print("Updated theme.py successfully!")

# 2. Update sidebar.py
with open(sidebar_path, 'r', encoding='utf-8') as f:
    sidebar_text = f.read()

target_sidebar_btn = """                if has_more:
                    # Headless auto-load trigger (completely invisible, clicked programmatically by scroll observer)
                    if st.button("auto_load_more_trigger", key="btn_sidebar_auto_load_more", use_container_width=True):
                        st.session_state.sidebar_chat_limit += PAGE_SIZE
                        st.rerun()

                    # Subtle ChatGPT-style Loading Dots Sentinel at bottom of visible list
                    st.markdown('''
                        <div id="nexus_infinite_scroll_sentinel" class="nexus-scroll-sentinel" data-has-more="true">
                            <div class="nexus-infinite-loader">
                                <span class="nexus-dot"></span>
                                <span class="nexus-dot"></span>
                                <span class="nexus-dot"></span>
                            </div>
                        </div>
                    ''', unsafe_allow_html=True)"""

replacement_sidebar_btn = """                if has_more:
                    # Interactive & auto-trigger sentinel button (ChatGPT animated loading dots)
                    if st.button("● ● ●", key="btn_sidebar_auto_load_more", use_container_width=True):
                        st.session_state.sidebar_chat_limit += PAGE_SIZE
                        st.rerun()"""

target_sidebar_js = """                # Client-Side Smooth Scrolling, Position Memory & Automatic Infinite Scroll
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
                            const sentinel = parentDoc.getElementById("nexus_infinite_scroll_sentinel");
                            const loadBtn = parentDoc.querySelector('div.st-key-btn_sidebar_auto_load_more button');
                            if (!sentinel || !loadBtn) return;

                            parentWin.__nexusLoadingChats = true;
                            parentWin.sessionStorage.setItem("nexus_sidebar_scroll_pos", sidebarUserContent.scrollTop.toString());

                            sentinel.style.opacity = "1";
                            loadBtn.click();

                            setTimeout(function() {
                                parentWin.__nexusLoadingChats = false;
                            }, 1000);
                        }

                        // 2. Scroll listener: checks distance to bottom with 120px threshold
                        function onSidebarScroll() {
                            if (sidebarUserContent.scrollTop > 5) {
                                parentWin.sessionStorage.setItem("nexus_user_has_scrolled", "true");
                            } else if (sidebarUserContent.scrollTop === 0) {
                                parentWin.sessionStorage.removeItem("nexus_user_has_scrolled");
                            }
                            parentWin.sessionStorage.setItem("nexus_sidebar_scroll_pos", sidebarUserContent.scrollTop.toString());

                            const hasScrolled = (sidebarUserContent.scrollTop > 5) || (parentWin.sessionStorage.getItem("nexus_user_has_scrolled") === "true");
                            const scrollBottom = sidebarUserContent.scrollHeight - sidebarUserContent.scrollTop - sidebarUserContent.clientHeight;

                            if (hasScrolled && scrollBottom <= 120 && !parentWin.__nexusLoadingChats) {
                                triggerAutoLoadMore();
                            }
                        }

                        if (!sidebarUserContent.dataset.nexusScrollBound) {
                            sidebarUserContent.dataset.nexusScrollBound = "true";
                            sidebarUserContent.addEventListener("scroll", onSidebarScroll, { passive: true });
                        }

                        // 3. IntersectionObserver on the sentinel element
                        const sentinel = parentDoc.getElementById("nexus_infinite_scroll_sentinel");
                        if (sentinel && !sentinel.dataset.nexusObserved) {
                            sentinel.dataset.nexusObserved = "true";
                            const observer = new IntersectionObserver(function(entries) {
                                for (let entry of entries) {
                                    const hasScrolled = (sidebarUserContent.scrollTop > 5) || (parentWin.sessionStorage.getItem("nexus_user_has_scrolled") === "true");
                                    if (entry.isIntersecting && hasScrolled && !parentWin.__nexusLoadingChats) {
                                        triggerAutoLoadMore();
                                        break;
                                    }
                                }
                            }, {
                                root: sidebarUserContent,
                                rootMargin: "120px"
                            });
                            observer.observe(sentinel);
                        }
                    })();
                    </script>
                '''"""

replacement_sidebar_js = """                # Client-Side Smooth Scrolling, Position Memory & Automatic Infinite Scroll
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
                '''"""

target_sidebar_css = """        /* Headless Auto Load More Trigger Button */
        div.st-key-btn_sidebar_auto_load_more,
        div[class*="st-key-btn_sidebar_auto_load_more"],
        div.st-key-btn_sidebar_auto_load_more button,
        div[class*="st-key-btn_sidebar_auto_load_more"] button {{
            opacity: 0 !important;
            position: absolute !important;
            left: -9999px !important;
            top: -9999px !important;
            width: 1px !important;
            height: 1px !important;
            min-height: 1px !important;
            margin: 0 !important;
            padding: 0 !important;
            border: none !important;
            pointer-events: none !important;
            overflow: hidden !important;
        }}

        /* ChatGPT-style Infinite Scroll Loading Sentinel */
        .nexus-scroll-sentinel {{
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            padding: 10px 0 12px 0 !important;
            min-height: 24px !important;
            width: 100% !important;
            box-sizing: border-box !important;
        }}
        .nexus-infinite-loader {{
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 6px !important;
        }}
        .nexus-infinite-loader .nexus-dot {{
            width: 5px !important;
            height: 5px !important;
            border-radius: 50% !important;
            background-color: rgba(255, 255, 255, 0.45) !important;
            display: inline-block !important;
            animation: nexusDotPulse 1.2s infinite ease-in-out both !important;
        }}
        .nexus-infinite-loader .nexus-dot:nth-child(1) {{ animation-delay: -0.32s !important; }}
        .nexus-infinite-loader .nexus-dot:nth-child(2) {{ animation-delay: -0.16s !important; }}
        .nexus-infinite-loader .nexus-dot:nth-child(3) {{ animation-delay: 0s !important; }}

        @keyframes nexusDotPulse {{
            0%, 80%, 100% {{
                transform: scale(0.7);
                opacity: 0.25;
            }}
            40% {{
                transform: scale(1.15);
                opacity: 0.85;
            }}
        }}"""

replacement_sidebar_css = """        /* ChatGPT-style Infinite Scroll Loading Sentinel & Trigger Button */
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
        }}"""

s_norm = sidebar_text.replace('\r\n', '\n')
sb_norm = target_sidebar_btn.replace('\r\n', '\n')
rb_norm = replacement_sidebar_btn.replace('\r\n', '\n')
assert sb_norm in s_norm, "target_sidebar_btn not found in sidebar.py"
s_norm = s_norm.replace(sb_norm, rb_norm, 1)

sj_norm = target_sidebar_js.replace('\r\n', '\n')
rj_norm = replacement_sidebar_js.replace('\r\n', '\n')
assert sj_norm in s_norm, "target_sidebar_js not found in sidebar.py"
s_norm = s_norm.replace(sj_norm, rj_norm, 1)

sc_norm = target_sidebar_css.replace('\r\n', '\n')
rc_norm = replacement_sidebar_css.replace('\r\n', '\n')
assert sc_norm in s_norm, "target_sidebar_css not found in sidebar.py"
s_norm = s_norm.replace(sc_norm, rc_norm, 1)

if '\r\n' in sidebar_text:
    s_norm = s_norm.replace('\n', '\r\n')

with open(sidebar_path, 'w', encoding='utf-8') as f:
    f.write(s_norm)
print("Updated sidebar.py successfully!")


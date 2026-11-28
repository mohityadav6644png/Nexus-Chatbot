"""Theme CSS - Minimal ChatGPT-style dark interface and Glassmorphism Auth styles."""
import streamlit as st


def apply_main_theme():
    """Inject high-tech Cyberpunk Dark CSS for NEXUS AI / ChatGPT interface."""
    st.markdown("""<style>
    /* 1. Modern Dark Theme (#141416 Chat Background) */
    html, body, [data-testid="stAppViewContainer"], .stApp {
        background-color: #141416 !important;
        background: #141416 !important;
        color: #ececec !important;
        opacity: 1 !important;
        transition: none !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif !important;
    }
    
    div[data-testid="stAppViewContainer"] > section {
        opacity: 1 !important;
        filter: none !important;
        transition: none !important;
        background-color: #141416 !important;
    }

    div[data-st-app-view="true"], div[data-testid="stMain"], div[data-testid="stAppViewBlockContainer"] {
        opacity: 1 !important;
        filter: none !important;
        transition: none !important;
        animation: none !important;
        background-color: #141416 !important;
        color: #ececec !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Hide the top-right blinking reload spinner indicator */
    div[data-testid="stStatusWidget"] {
        display: none !important;
        visibility: hidden !important;
    }

    /* 2. Sidebar Sleek Minimal Dark Theme (#171717) */
    section[data-testid="stSidebar"] {
        background-color: #171717 !important;
        background: #171717 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
        color: #ececec !important;
    }
    
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        background-color: #171717 !important;
        padding-top: 0.12rem !important;
        padding-bottom: 1rem !important;
        padding-left: 2px !important;
        padding-right: 4px !important;
    }

    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {
        color: #ececec !important;
    }

    /* Subtle custom scrollbar in sidebar */
    section[data-testid="stSidebar"] ::-webkit-scrollbar {
        width: 5px !important;
    }
    section[data-testid="stSidebar"] ::-webkit-scrollbar-track {
        background: transparent !important;
    }
    section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.12) !important;
        border-radius: 4px !important;
    }
    section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.22) !important;
    }

    /* Clean subtle dividers */
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.08) !important;
        margin: 10px 0 !important;
    }

    /* ========================================================= */
    /* CHATGPT MINIMAL BORDERLESS DARK SIDEBAR                    */
    /* ========================================================= */

    /* 1. Dark sleek sidebar container (#171717) */
    section[data-testid="stSidebar"] {
        background-color: #171717 !important;
        background: #171717 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
        color: #ececec !important;
        min-width: 260px !important;
    }
    
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
    section[data-testid="stSidebar"] > div {
        background-color: #171717 !important;
        padding-top: 0.2rem !important;
        padding-bottom: 100px !important;
        padding-left: 2px !important;
        padding-right: 4px !important;
    }

    /* 2. Tight vertical spacing — buttons placed close together */
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
        gap: 2px !important;
        padding-left: 0px !important;
        padding-right: 0px !important;
        margin-left: 0px !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] > div {
        margin-bottom: 2px !important;
        margin-left: 0px !important;
        padding-left: 0px !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] {
        gap: 4px !important;
        margin-left: 0px !important;
        padding-left: 0px !important;
        align-items: center !important;
    }

    /* 3. ALL sidebar buttons: WITHOUT borders, WITHOUT outlines, WITHOUT box backgrounds */
    section[data-testid="stSidebar"] .stButton > button:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)) {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        border-radius: 8px !important;
        color: #d1d5db !important;
        font-size: 0.88rem !important;
        font-weight: 400 !important;
        min-height: 36px !important;
        height: 36px !important;
        padding: 6px 4px !important;
        margin: 1px 0 !important;
        text-align: left !important;
        justify-content: flex-start !important;
        align-items: center !important;
        display: flex !important;
        width: 100% !important;
        transition: background-color 0.15s ease, color 0.15s ease !important;
        cursor: pointer !important;
    }

    /* Flush-left alignment for icons and labels inside buttons */
    section[data-testid="stSidebar"] .stButton > button:not(:is([class*="sidebar_bottom_profile"] *)) div[data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] .stButton > button:not(:is([class*="sidebar_bottom_profile"] *)) p,
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)) div[data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)) p {
        text-align: left !important;
        justify-content: flex-start !important;
        align-items: center !important;
        display: flex !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        gap: 8px !important;
        color: #d1d5db !important;
        font-size: 0.88rem !important;
    }

    /* 4. Subtle hover effect on all sidebar buttons */
    section[data-testid="stSidebar"] .stButton > button:not(:is([class*="sidebar_bottom_profile"] *)):hover,
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)):hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        background: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover p,
    section[data-testid="stSidebar"] div[data-testid="stPopover"] > button:hover p {
        color: #ffffff !important;
    }

    /* Focus & Active state */
    section[data-testid="stSidebar"] .stButton > button:not(:is([class*="sidebar_bottom_profile"] *)):focus,
    section[data-testid="stSidebar"] .stButton > button:not(:is([class*="sidebar_bottom_profile"] *)):active,
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)):focus,
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)):active {
        background-color: rgba(255, 255, 255, 0.1) !important;
        color: #ffffff !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    /* 5. Real ChatGPT Left Navigation Bar (Image Exact Match) */
    .chatgpt-nav-brand {
        font-size: 1.30rem !important;
        font-weight: 700 !important;
        color: #ffffff !important;
        letter-spacing: -0.3px !important;
        padding: 6px 8px 10px 8px !important;
        margin: 0 !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
    }

    /* All 7 Navigation Buttons: Borderless, Outline-less, Flat & Transparent */
    div[class*="st-key-nav_btn_"] > button {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        border-radius: 8px !important;
        color: #cfcfd9 !important;
        font-size: 0.90rem !important;
        font-weight: 400 !important;
        min-height: 35px !important;
        height: 35px !important;
        padding: 6px 10px !important;
        margin: 1px 0 !important;
        text-align: left !important;
        justify-content: flex-start !important;
        align-items: center !important;
        display: flex !important;
        width: 100% !important;
        transition: background-color 0.15s ease, color 0.15s ease !important;
        cursor: pointer !important;
    }

    div[class*="st-key-nav_btn_"] > button:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    div[class*="st-key-nav_btn_"] > button div[data-testid="stMarkdownContainer"],
    div[class*="st-key-nav_btn_"] > button p {
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        color: inherit !important;
        font-size: 0.90rem !important;
        font-weight: 400 !important;
        gap: 10px !important;
    }

    /* Vector Icon Pseudo Element for Real ChatGPT Look */
    div[class*="st-key-nav_btn_"] > button p::before {
        content: '';
        display: inline-block;
        width: 18px;
        height: 18px;
        background-color: currentColor;
        -webkit-mask-size: contain;
        mask-size: contain;
        -webkit-mask-repeat: no-repeat;
        mask-repeat: no-repeat;
        -webkit-mask-position: center;
        mask-position: center;
        flex-shrink: 0;
    }

    /* 1. New chat icon */
    div.st-key-nav_btn_new_chat > button p::before {
        -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7'/%3E%3Cpath d='M18.375 2.625a2.121 2.121 0 1 1 3 3L12 15l-4 1 1-4Z'/%3E%3C/svg%3E");
        mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7'/%3E%3Cpath d='M18.375 2.625a2.121 2.121 0 1 1 3 3L12 15l-4 1 1-4Z'/%3E%3C/svg%3E");
    }

    /* 2. Images icon */
    div.st-key-nav_btn_images > button p::before {
        -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M18 22H4a2 2 0 0 1-2-2V6'/%3E%3Crect x='6' y='2' width='16' height='16' rx='3'/%3E%3Ccircle cx='11' cy='7' r='1.5'/%3E%3Cpath d='m22 14-4.5-4.5a2.12 2.12 0 0 0-3 0L6 18'/%3E%3C/svg%3E");
        mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M18 22H4a2 2 0 0 1-2-2V6'/%3E%3Crect x='6' y='2' width='16' height='16' rx='3'/%3E%3Ccircle cx='11' cy='7' r='1.5'/%3E%3Cpath d='m22 14-4.5-4.5a2.12 2.12 0 0 0-3 0L6 18'/%3E%3C/svg%3E");
    }

    /* 3. Scheduled icon */
    div.st-key-nav_btn_scheduled > button p::before {
        -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpolyline points='12 6 12 12 16 14'/%3E%3C/svg%3E");
        mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpolyline points='12 6 12 12 16 14'/%3E%3C/svg%3E");
    }

    /* 4. Library icon */
    div.st-key-nav_btn_library > button p::before {
        -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='4' y='3' width='4' height='18' rx='2'/%3E%3Crect x='10' y='3' width='4' height='18' rx='2'/%3E%3Crect x='16' y='3' width='4' height='18' rx='2'/%3E%3C/svg%3E");
        mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='4' y='3' width='4' height='18' rx='2'/%3E%3Crect x='10' y='3' width='4' height='18' rx='2'/%3E%3Crect x='16' y='3' width='4' height='18' rx='2'/%3E%3C/svg%3E");
    }

    /* 5. Plugins icon */
    div.st-key-nav_btn_plugins > button p::before {
        -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M12 2a10 10 0 0 1 0 20'/%3E%3Cpath d='M12 6a6 6 0 0 1 0 12'/%3E%3C/svg%3E");
        mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M12 2a10 10 0 0 1 0 20'/%3E%3Cpath d='M12 6a6 6 0 0 1 0 12'/%3E%3C/svg%3E");
    }

    /* 6. Codex icon */
    div.st-key-nav_btn_codex > button p::before {
        -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z'/%3E%3Cpath d='m8.5 13 2 2-2 2'/%3E%3Cline x1='12' y1='17' x2='15' y2='17'/%3E%3C/svg%3E");
        mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z'/%3E%3Cpath d='m8.5 13 2 2-2 2'/%3E%3Cline x1='12' y1='17' x2='15' y2='17'/%3E%3C/svg%3E");
    }

    /* 7. Explore icon */
    div.st-key-nav_btn_explore > button p::before {
        -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='black'%3E%3Ccircle cx='5' cy='12' r='2'/%3E%3Ccircle cx='12' cy='12' r='2'/%3E%3Ccircle cx='19' cy='12' r='2'/%3E%3C/svg%3E");
        mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='black'%3E%3Ccircle cx='5' cy='12' r='2'/%3E%3Ccircle cx='12' cy='12' r='2'/%3E%3Ccircle cx='19' cy='12' r='2'/%3E%3C/svg%3E");
    }

    /* 6. Settings & Profile Popover Trigger — Minimal, borderless */
    div.st-key-top_settings_popover div[data-testid="stPopover"] > button {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        color: #d1d5db !important;
        font-weight: 400 !important;
        font-size: 0.88rem !important;
        height: 36px !important;
        min-height: 36px !important;
        padding: 6px 10px !important;
        margin: 1px 0 !important;
        justify-content: flex-start !important;
    }
    div.st-key-top_settings_popover div[data-testid="stPopover"] > button:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
        border: none !important;
    }

    /* 7. Chat History Items - Left-aligned, borderless, full-width ChatGPT hover */
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button,
    div[class*="st-key-open_chat_"] button {
        background: transparent !important;
        background-color: transparent !important;
        color: #d1d5db !important;
        border: none !important;
        border-width: 0 !important;
        border-radius: 8px !important;
        padding: 7px 10px !important;
        min-height: 36px !important;
        height: 36px !important;
        font-size: 0.88rem !important;
        font-weight: 400 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 8px !important;
        margin: 1px 0 !important;
        transition: background-color 0.15s ease, color 0.15s ease !important;
        width: 100% !important;
        box-sizing: border-box !important;
        cursor: pointer !important;
        text-align: left !important;
    }
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button:hover,
    div[class*="st-key-open_chat_"] button:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        background: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
        border-radius: 8px !important;
        border: none !important;
    }
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button:has(strong),
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button:disabled,
    div[class*="st-key-open_chat_"] button:has(strong),
    div[class*="st-key-open_chat_"] button:disabled {
        background-color: rgba(255, 255, 255, 0.12) !important;
        background: rgba(255, 255, 255, 0.12) !important;
        color: #ffffff !important;
        font-weight: 500 !important;
        border: none !important;
        border-radius: 8px !important;
        cursor: pointer !important;
    }
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button:has(strong):hover,
    div[class*="st-key-open_chat_"] button:has(strong):hover {
        background-color: rgba(255, 255, 255, 0.16) !important;
        background: rgba(255, 255, 255, 0.16) !important;
    }
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button div[data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button p,
    div[class*="st-key-open_chat_"] button div[data-testid="stMarkdownContainer"],
    div[class*="st-key-open_chat_"] button p {
        color: inherit !important;
        font-weight: inherit !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 8px !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        font-size: 0.88rem !important;
    }
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button:hover p,
    div[class*="st-key-open_chat_"] button:hover p {
        color: #ffffff !important;
    }

    /* Three Dots Option Popover Button next to chat title */
    section[data-testid="stSidebar"] div[class*="st-key-chat_menu_pop_"] [data-testid="stPopover"] > button,
    section[data-testid="stSidebar"] div[class*="st-key-chat_menu_pop_"] button,
    section[data-testid="stSidebar"] div[class*="st-key-dots_chat_"] button,
    div[class*="st-key-dots_chat_"] button {
        background: transparent !important;
        background-color: transparent !important;
        color: #9ca3af !important;
        border: none !important;
        border-width: 0 !important;
        border-radius: 6px !important;
        min-height: 36px !important;
        height: 36px !important;
        width: 100% !important;
        padding: 0 4px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 1.05rem !important;
        transition: all 0.15s ease !important;
    }
    section[data-testid="stSidebar"] div[class*="st-key-chat_menu_pop_"] [data-testid="stPopover"] > button:hover,
    section[data-testid="stSidebar"] div[class*="st-key-chat_menu_pop_"] button:hover,
    section[data-testid="stSidebar"] div[class*="st-key-dots_chat_"] button:hover,
    div[class*="st-key-dots_chat_"] button:hover {
        background-color: rgba(255, 255, 255, 0.12) !important;
        background: rgba(255, 255, 255, 0.12) !important;
        color: #ffffff !important;
        border-radius: 6px !important;
    }

    /* ChatGPT-style Infinite Scroll Loading Sentinel & Trigger Button */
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
    }

    /* Refresh button */
    div.st-key-refresh_chats_btn > button {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        border-radius: 6px !important;
        color: #9ca3af !important;
        min-height: 30px !important;
        height: 30px !important;
        padding: 2px 8px !important;
        font-size: 0.80rem !important;
        justify-content: flex-end !important;
    }
    div.st-key-refresh_chats_btn > button:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
    }

    /* 8. Minimal Search Box — Clean, subtle border, no heavy card */
    section[data-testid="stSidebar"] div.st-key-sidebar_chat_search div[data-baseweb="base-input"] {
        background-color: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
        min-height: 34px !important;
        height: 34px !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] div.st-key-sidebar_chat_search div[data-baseweb="base-input"]:focus-within {
        border-color: rgba(255, 255, 255, 0.20) !important;
        background-color: rgba(255, 255, 255, 0.06) !important;
    }
    section[data-testid="stSidebar"] div.st-key-sidebar_chat_search input {
        color: #f3f4f6 !important;
        padding: 4px 8px !important;
        font-size: 0.84rem !important;
        height: 34px !important;
    }
    section[data-testid="stSidebar"] div.st-key-sidebar_chat_search input::placeholder {
        color: #6b7280 !important;
    }

    /* Clear Search Button */
    div.st-key-btn_clear_chat_search > button {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        border-radius: 6px !important;
        color: #9ca3af !important;
        min-height: 34px !important;
        height: 34px !important;
        padding: 2px 6px !important;
        font-size: 0.80rem !important;
        justify-content: center !important;
    }
    div.st-key-btn_clear_chat_search > button:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
    }

    /* 9. Minimal Model Selector dropdown */
    section[data-testid="stSidebar"] div.st-key-sidebar_model_select div[data-baseweb="select"] > div {
        background-color: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
        min-height: 34px !important;
        height: 34px !important;
        color: #f3f4f6 !important;
        padding: 0 8px !important;
    }
    section[data-testid="stSidebar"] div.st-key-sidebar_model_select div[data-baseweb="select"] * {
        color: #d1d5db !important;
        font-size: 0.84rem !important;
    }

    /* 9. Preserve Usability of Dialogs/Modals inside Popover Body */
    div[data-testid="stPopoverBody"] {
        background-color: #1e1f26 !important;
        border: 1px solid #333644 !important;
        border-radius: 12px !important;
        box-shadow: 0 16px 40px rgba(0, 0, 0, 0.5) !important;
        color: #ececec !important;
        padding: 18px !important;
    }
    div[data-testid="stPopoverBody"] .stButton > button {
        background-color: #2a2c36 !important;
        border: 1px solid #3d4050 !important;
        border-radius: 8px !important;
        color: #ececec !important;
        font-weight: 500 !important;
        padding: 8px 14px !important;
        justify-content: center !important;
    }
    div[data-testid="stPopoverBody"] .stButton > button:hover {
        background-color: #353846 !important;
        border-color: #52566c !important;
        color: #ffffff !important;
    }
    div[data-testid="stPopoverBody"] .stButton > button[kind="primary"] {
        background: #10a37f !important;
        border: none !important;
        color: #ffffff !important;
    }
    div[data-testid="stPopoverBody"] .stButton > button[kind="primary"]:hover {
        background: #14b88d !important;
    }
    div.st-key-top_popover_switch_acc_btn > button {
        background-color: rgba(56, 189, 248, 0.12) !important;
        border: 1px solid rgba(56, 189, 248, 0.28) !important;
        color: #38bdf8 !important;
        border-radius: 8px !important;
        justify-content: center !important;
        font-weight: 500 !important;
        font-size: 0.85rem !important;
    }
    div.st-key-top_popover_switch_acc_btn > button:hover {
        background-color: rgba(56, 189, 248, 0.22) !important;
        border-color: rgba(56, 189, 248, 0.50) !important;
        color: #ffffff !important;
    }
    div.st-key-popover_logout_btn > button,
    div.st-key-top_popover_logout_btn > button {
        background-color: rgba(239, 68, 68, 0.12) !important;
        border: 1px solid rgba(239, 68, 68, 0.25) !important;
        color: #f87171 !important;
        border-radius: 8px !important;
        justify-content: center !important;
    }
    div.st-key-popover_logout_btn > button:hover,
    div.st-key-top_popover_logout_btn > button:hover {
        background-color: rgba(239, 68, 68, 0.22) !important;
        border-color: rgba(239, 68, 68, 0.4) !important;
        color: #ffffff !important;
    }

    /* 3. Universal Reset for Chat Message Rows (No full-width borders or background lines) */
    div[data-testid="stChatMessage"] {
        background-color: transparent !important;
        background: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        width: 100% !important;
        max-width: 100% !important;
        padding: 6px 12px !important;
        margin: 6px 0 !important;
    }

    /* USER MESSAGE: Row aligned to Right */
    div[data-testid="stChatMessage"]:has(.chat-role-user-tag),
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        display: flex !important;
        flex-direction: row-reverse !important;
        align-items: flex-start !important;
        justify-content: flex-start !important;
        gap: 12px !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 4px 8px !important;
        margin-left: auto !important;
        margin-right: 0 !important;
        width: 100% !important;
    }

    /* User Avatar: Extreme Right Side */
    div[data-testid="stChatMessage"]:has(.chat-role-user-tag) > div:first-child,
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) > div:first-child,
    div[data-testid="stChatMessage"]:has(.chat-role-user-tag) [data-testid="chatAvatarIcon-user"],
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) [data-testid="chatAvatarIcon-user"] {
        flex-shrink: 0 !important;
        margin: 0 !important;
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
        max-width: 32px !important;
        border-radius: 50% !important;
        overflow: hidden !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    div[data-testid="stChatMessage"]:has(.chat-role-user-tag) > div:first-child img,
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) > div:first-child img {
        width: 32px !important;
        height: 32px !important;
        border-radius: 50% !important;
        object-fit: cover !important;
    }

    /* Collapse truly empty markdown / element containers so no top offset is created */
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"]:empty,
    div[data-testid="stChatMessage"] .element-container:empty {
        display: none !important;
        height: 0 !important;
        min-height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 0 !important;
    }

    /* Tag markers: strictly 0-size so they never hide message content */
    .chat-role-user-tag,
    .chat-role-assistant-tag {
        display: none !important;
        width: 0 !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        visibility: hidden !important;
    }

    /* User Message Bubble & Content Container */
    div[data-testid="stChatMessage"]:has(.chat-role-user-tag) > div:nth-child(2),
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) > div:nth-child(2),
    div[data-testid="stChatMessage"]:has(.chat-role-user-tag) [data-testid="stChatMessageContent"],
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) [data-testid="stChatMessageContent"] {
        flex: 0 1 auto !important;
        flex-grow: 0 !important;
        flex-shrink: 1 !important;
        width: fit-content !important;
        min-width: 0 !important;
        max-width: min(72%, 560px) !important;
        background-color: transparent !important;
        background: transparent !important;
        color: #f3f4f6 !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        border-radius: 0 !important;
        padding: 0 !important;
        display: inline-flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: flex-end !important;
        margin: 0 !important;
        word-break: break-word !important;
        overflow-wrap: break-word !important;
        text-align: left !important;
    }

    .chatgpt-user-bubble {
        background-color: #2f2f2f !important;
        background: #2f2f2f !important;
        color: #f3f4f6 !important;
        border: none !important;
        outline: none !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.25) !important;
        border-radius: 20px !important;
        padding: 9px 18px !important;
        display: inline-block !important;
        width: fit-content !important;
        max-width: 100% !important;
        word-break: break-word !important;
        overflow-wrap: break-word !important;
        margin-left: auto !important;
    }

    /* User Action Bar Row (Ultra-tight vertical spacing right under chat text bubble, compact 4px gap) */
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

    div[data-testid="stChatMessage"]:has(.chat-role-user-tag) [data-testid="stMarkdownContainer"],
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) [data-testid="stMarkdownContainer"] {
        width: fit-content !important;
        max-width: 100% !important;
        display: flex !important;
        align-items: center !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    div[data-testid="stChatMessage"]:has(.chat-role-user-tag) [data-testid="stChatMessageContent"] *,
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) [data-testid="stChatMessageContent"] * {
        color: #f3f4f6 !important;
        font-size: 0.98rem !important;
        line-height: 1.4 !important;
        background: transparent !important;
    }

    div[data-testid="stChatMessage"]:has(.chat-role-user-tag) p,
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) p {
        color: #f3f4f6 !important;
        font-size: 0.98rem !important;
        line-height: 1.4 !important;
        margin: 0 !important;
        padding: 0 !important;
    }


    /* AI ASSISTANT MESSAGE: Avatar on Left Side, Clean Minimal Text */
    div[data-testid="stChatMessage"]:has(.chat-role-assistant-tag),
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        display: flex !important;
        flex-direction: row !important;
        align-items: flex-start !important;
        justify-content: flex-start !important;
        gap: 12px !important;
        background-color: transparent !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 6px 8px !important;
        margin-right: auto !important;
        margin-left: 0 !important;
        width: 100% !important;
    }

    /* Assistant Avatar: Official ChatGPT Logo Badge */
    div[data-testid="stChatMessage"]:has(.chat-role-assistant-tag) > div:first-child,
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) > div:first-child,
    div[data-testid="stChatMessage"]:has(.chat-role-assistant-tag) [data-testid="chatAvatarIcon-assistant"],
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) [data-testid="chatAvatarIcon-assistant"] {
        flex-shrink: 0 !important;
        margin: 0 !important;
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
        max-width: 32px !important;
        border-radius: 50% !important;
        overflow: hidden !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    div[data-testid="stChatMessage"]:has(.chat-role-assistant-tag) > div:first-child img,
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) > div:first-child img {
        width: 32px !important;
        height: 32px !important;
        border-radius: 50% !important;
        object-fit: cover !important;
    }

    /* Assistant Text: Clean, Left-Aligned without any box */
    div[data-testid="stChatMessage"]:has(.chat-role-assistant-tag) > div:nth-child(2),
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) > div:nth-child(2),
    div[data-testid="stChatMessage"]:has(.chat-role-assistant-tag) [data-testid="stChatMessageContent"],
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) [data-testid="stChatMessageContent"] {
        background: transparent !important;
        color: #ececec !important;
        border: none !important;
        box-shadow: none !important;
        padding: 2px 0 6px 0 !important;
        max-width: 85% !important;
        width: fit-content !important;
        margin: 0 !important;
        line-height: 1.6 !important;
        word-break: break-word !important;
        overflow-wrap: break-word !important;
    }

    div[data-testid="stChatMessage"]:has(.chat-role-assistant-tag) [data-testid="stChatMessageContent"] *:not([class*="st-key-act_"]):not([class*="st-key-act_"] *):not(button):not(button *),
    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) [data-testid="stChatMessageContent"] *:not([class*="st-key-act_"]):not([class*="st-key-act_"] *):not(button):not(button *) {
        color: #ececec !important;
        background: transparent !important;
        font-size: 0.98rem !important;
        line-height: 1.6 !important;
    }

    /* Active Like & Dislike Action Bar Buttons (Turn Blue #3b82f6) */
    div[class*="st-key-act_like_active_"] button,
    div[class*="st-key-act_like_active_"] button *,
    div[class*="st-key-act_like_active_"] [data-testid="stIconMaterial"],
    div[class*="st-key-act_dislike_active_"] button,
    div[class*="st-key-act_dislike_active_"] button *,
    div[class*="st-key-act_dislike_active_"] [data-testid="stIconMaterial"],
    div[class*="st-key-act_speak_active_"] button,
    div[class*="st-key-act_speak_active_"] button *,
    div[class*="st-key-act_speak_active_"] [data-testid="stIconMaterial"] {
        color: #3b82f6 !important;
        -webkit-text-fill-color: #3b82f6 !important;
        stroke: #3b82f6 !important;
        fill: #3b82f6 !important;
    }

    div[class*="st-key-act_like_active_"] button,
    div[class*="st-key-act_dislike_active_"] button,
    div[class*="st-key-act_speak_active_"] button {
        background-color: rgba(59, 130, 246, 0.20) !important;
        border: 1px solid rgba(59, 130, 246, 0.50) !important;
    }

    div[class*="st-key-act_like_active_"] button:hover,
    div[class*="st-key-act_dislike_active_"] button:hover,
    div[class*="st-key-act_speak_active_"] button:hover {
        background-color: rgba(59, 130, 246, 0.32) !important;
        color: #3b82f6 !important;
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
        margin: 6px 0 !important;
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

    /* Action Toolbar Below Assistant Reply (Copy, Like, Dislike, Read Aloud, Regenerate, Share, More) */
    .chatgpt-action-bar {
        display: flex !important;
        align-items: center !important;
        gap: 6px !important;
        margin-top: 8px !important;
        padding-top: 4px !important;
        position: relative !important;
        overflow: visible !important;
    }

    .cg-act-btn {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 28px !important;
        height: 28px !important;
        border-radius: 6px !important;
        cursor: pointer !important;
        font-size: 0.85rem !important;
        color: #8e8e8e !important;
        background: transparent !important;
        transition: background 0.15s ease, color 0.15s ease, transform 0.1s ease !important;
        user-select: none !important;
        border: none !important;
        outline: none !important;
        padding: 0 !important;
    }

    .cg-act-btn:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
    }

    .cg-act-btn:active {
        transform: scale(0.92) !important;
    }

    .cg-act-btn.active-like {
        color: #10a37f !important;
        background: rgba(16, 163, 127, 0.15) !important;
    }

    .cg-act-btn.active-dislike {
        color: #ef4444 !important;
        background: rgba(239, 68, 68, 0.15) !important;
    }

    .cg-act-btn.speaking {
        color: #10a37f !important;
        animation: cgPulseSpeaker 1.2s infinite ease-in-out !important;
    }

    @keyframes cgPulseSpeaker {
        0% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.15); opacity: 0.8; }
        100% { transform: scale(1); opacity: 1; }
    }

    .cg-act-btn.spinning svg {
        animation: cgSpin 1s linear infinite !important;
    }

    @keyframes cgSpin {
        100% { transform: rotate(360deg); }
    }

    /* Floating More Options Menu */
    .cg-more-dropdown {
        position: absolute !important;
        bottom: 34px !important;
        left: 165px !important;
        background: #212121 !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 10px !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5) !important;
        padding: 6px !important;
        z-index: 9999 !important;
        min-width: 145px !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 2px !important;
    }

    .cg-more-item {
        display: flex !important;
        align-items: center !important;
        gap: 8px !important;
        padding: 7px 10px !important;
        border-radius: 6px !important;
        color: #ececec !important;
        font-size: 0.82rem !important;
        cursor: pointer !important;
        transition: background 0.15s ease !important;
    }

    .cg-more-item:hover {
        background: rgba(255, 255, 255, 0.1) !important;
        color: #ffffff !important;
    }

    .cg-more-item.delete:hover {
        background: rgba(239, 68, 68, 0.2) !important;
        color: #fca5a5 !important;
    }

    /* Action bar toast notification */
    .cg-toast {
        position: fixed !important;
        bottom: 85px !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        background: #2f2f2f !important;
        color: #ffffff !important;
        padding: 8px 18px !important;
        border-radius: 20px !important;
        font-size: 0.84rem !important;
        box-shadow: 0 6px 20px rgba(0,0,0,0.4) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        z-index: 99999 !important;
        opacity: 0;
        transition: opacity 0.2s ease, transform 0.2s ease !important;
        pointer-events: none !important;
    }
    .cg-toast.show {
        opacity: 1 !important;
        transform: translateX(-50%) translateY(-6px) !important;
    }

    /* 4. Chat History Item in Sidebar */
    .history-card {
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 10px;
        padding: 8px 10px;
        margin-bottom: 4px;
        transition: all 0.15s ease-in-out;
    }
    
    .history-card:hover {
        background-color: #272a33;
        border-color: #383c48;
    }

    .history-card-active {
        background-color: #1a3328 !important;
        border: 1px solid #10a37f !important;
    }

    .history-title {
        color: #ececec;
        font-size: 0.88rem;
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        display: block;
    }

    .history-meta {
        font-size: 0.72rem;
        color: #9ca3af;
        margin-top: 2px;
        display: flex;
        justify-content: space-between;
    }

    /* 5. Clean, Minimalist & Borderless General Buttons for Main Content Area (No Lines/Borders) */
    div[data-testid="stMain"] .stButton > button,
    div[data-testid="stMainBlockContainer"] .stButton > button {
        background-color: #23252c !important;
        color: #ececec !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        border-radius: 10px !important;
        font-weight: 500 !important;
        transition: all 0.18s ease !important;
    }

    div[data-testid="stMain"] .stButton > button:hover,
    div[data-testid="stMainBlockContainer"] .stButton > button:hover {
        background-color: #2c2f38 !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        color: #ffffff !important;
        transform: none !important;
    }

    div[data-testid="stMain"] .stButton > button:focus,
    div[data-testid="stMain"] .stButton > button:active {
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    /* Accent Button (Green #10a37f) - Borderless */
    div[data-testid="stMain"] .stButton > button[kind="primary"] {
        background: #10a37f !important;
        color: #ffffff !important;
        border: none !important;
        outline: none !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 10px rgba(16, 163, 127, 0.3) !important;
    }

    div[data-testid="stMain"] .stButton > button[kind="primary"]:hover {
        background: #14b88d !important;
        border: none !important;
        outline: none !important;
        box-shadow: 0 4px 16px rgba(16, 163, 127, 0.45) !important;
    }

    /* Generic Popover Trigger Buttons in Main Area (outside action bar) */
    div[data-testid="stMain"] div[data-testid="stPopover"]:not(.cg-action-bar-row *) > button {
        background-color: #23252c !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        border-radius: 10px !important;
        color: #ececec !important;
        padding: 6px 12px !important;
        transition: all 0.15s ease !important;
    }

    div[data-testid="stMain"] div[data-testid="stPopover"]:not(.cg-action-bar-row *) > button:hover {
        background-color: #2c2f38 !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    div[data-testid="stPopover"] > button:focus,
    div[data-testid="stPopover"] > button:active {
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    div[data-testid="stPopoverBody"] {
        background-color: #212328 !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 12px !important;
        box-shadow: 0 14px 34px -4px rgba(0, 0, 0, 0.65), 0 4px 14px rgba(0, 0, 0, 0.4) !important;
        color: #e5e7eb !important;
        padding: 6px !important;
        min-width: 220px !important;
        max-width: 280px !important;
        z-index: 999999 !important;
    }

    /* 6. Authentic Modern ChatGPT Floating Input Bar & Centered Bottom Container */
    div[data-testid="stMainBlockContainer"],
    .main .block-container {
        max-width: 768px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 7.5rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        margin: 0 auto !important;
    }

    div[data-testid="stBottom"] {
        background-color: #141416 !important;
        background: #141416 !important;
        border: none !important;
        border-top: none !important;
        box-shadow: none !important;
        padding-top: 4px !important;
        padding-bottom: 8px !important;
        z-index: 99 !important;
    }

    div[data-testid="stBottom"] > div {
        max-width: 768px !important;
        width: 100% !important;
        margin: 0 auto !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
        background: transparent !important;
    }

    /* Outer Streamlit Chat Input Wrapper - Clean & Borderless */
    div[data-testid="stChatInput"],
    .stChatInput {
        background-color: transparent !important;
        background: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        max-width: 768px !important;
        width: 100% !important;
        margin: 0 auto !important;
        padding: 0 !important;
        display: block !important;
    }

    /* Single Seamless Outer Capsule (Exact ChatGPT Rounded Pill) */
    div[data-testid="stChatInput"] > div {
        background-color: #212121 !important;
        background: #212121 !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 26px !important;
        padding: 8px 14px 8px 18px !important;
        min-height: 52px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.28) !important;
        width: 100% !important;
        max-width: 768px !important;
        margin: 0 auto !important;
        box-sizing: border-box !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }

    /* Sleek Focus state: NO green border, subtle elegant glow */
    div[data-testid="stChatInput"] > div:focus-within {
        border-color: rgba(255, 255, 255, 0.32) !important;
        box-shadow: 0 6px 24px rgba(0, 0, 0, 0.45) !important;
    }

    /* Remove all inner borders, backgrounds, and green focus rings from nested elements */
    div[data-testid="stChatInput"] > div div {
        background: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    /* Textarea: Clean, full width, seamless */
    div[data-testid="stChatInput"] textarea,
    textarea[data-testid="stChatInputTextArea"] {
        color: #ececec !important;
        background: transparent !important;
        font-size: 0.96rem !important;
        font-family: inherit !important;
        line-height: 1.5 !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        padding: 4px 0 !important;
        resize: none !important;
        max-height: 160px !important;
    }

    div[data-testid="stChatInput"] textarea::placeholder,
    textarea[data-testid="stChatInputTextArea"]::placeholder {
        color: #8e8e8e !important;
        font-size: 0.96rem !important;
    }

    /* Native ChatGPT Send Button (Circular Up Arrow) */
    div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"],
    div[data-testid="stChatInput"] button {
        border-radius: 50% !important;
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
        max-width: 32px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        cursor: pointer !important;
        padding: 0 !important;
        margin: 0 !important;
        transition: all 0.15s ease !important;
    }

    /* Enabled State (White circle with dark icon like real ChatGPT) */
    div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"]:not(:disabled) {
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #000000 !important;
        opacity: 1 !important;
    }

    div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"]:not(:disabled):hover {
        background-color: #f0f0f0 !important;
        transform: scale(1.05) !important;
        opacity: 0.95 !important;
    }

    /* Disabled State (Dark circle with muted icon) */
    div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"]:disabled,
    div[data-testid="stChatInput"] button:disabled {
        background-color: #333333 !important;
        background: #333333 !important;
        color: #676767 !important;
        opacity: 0.7 !important;
        cursor: not-allowed !important;
        transform: none !important;
    }

    div[data-testid="stChatInput"] button svg {
        width: 17px !important;
        height: 17px !important;
    }

    /* Real ChatGPT Bottom Disclaimer */
    .chatgpt-disclaimer {
        text-align: center !important;
        font-size: 0.75rem !important;
        color: #737373 !important;
        padding: 6px 0 2px 0 !important;
        user-select: none !important;
        font-weight: 400 !important;
        letter-spacing: 0.01em !important;
    }

    /* Top Greeting Bar Button - Borderless */
    div.st-key-center_new_chat_btn > button {
        background-color: rgba(255, 255, 255, 0.05) !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        border-radius: 10px !important;
        color: #e5e7eb !important;
    }
    div.st-key-center_new_chat_btn > button:hover {
        background-color: rgba(255, 255, 255, 0.09) !important;
        border: none !important;
        outline: none !important;
    }

    /* Try GPT-6 Pill Button - Borderless */
    div.st-key-btn_try_gpt6 > button {
        background-color: #23252c !important;
        color: #f3f4f6 !important;
        border: none !important;
        outline: none !important;
        border-radius: 9999px !important;
        padding: 8px 24px !important;
        font-weight: 500 !important;
        font-size: 0.95rem !important;
        box-shadow: none !important;
        transition: all 0.2s ease !important;
    }
    /* 2-Second Smooth Horizontal Scrolling Slideshow Animation */
    @keyframes agendaSlideScroll2s {
        0% {
            opacity: 0;
            visibility: hidden;
            transform: translateX(100%);
        }
        3% {
            opacity: 1;
            visibility: visible;
            transform: translateX(0%);
        }
        30% {
            opacity: 1;
            visibility: visible;
            transform: translateX(0%);
        }
        33.3% {
            opacity: 0;
            visibility: hidden;
            transform: translateX(-100%);
        }
        100% {
            opacity: 0;
            visibility: hidden;
            transform: translateX(100%);
        }
    }

    .agenda-slideshow-wrap {
        display: flex;
        justify-content: center;
        align-items: center;
        width: 100%;
        margin: 10px 0 16px 0;
    }

    .agenda-slideshow-box {
        position: relative;
        width: 480px;
        max-width: 100%;
        height: 260px;
        border-radius: 20px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.12);
        box-shadow: 0 16px 45px rgba(0, 0, 0, 0.55);
        background: #000000;
    }

    .agenda-slide-img {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
        border-radius: 20px;
        opacity: 0;
        visibility: hidden;
        animation: agendaSlideScroll2s 6s infinite ease-in-out;
    }

    .agenda-slide-img:nth-child(1) {
        animation-delay: 0s;
    }

    .agenda-slide-img:nth-child(2) {
        animation-delay: 2s;
    }

    .agenda-slide-img:nth-child(3) {
        animation-delay: 4s;
    }

    /* ChatGPT Auth Screen Styling in Dark Mode */
    .chatgpt-auth-card {
        background: #1c1d24;
        border: 1px solid #2e303c;
        border-radius: 18px;
        padding: 32px 30px;
        box-shadow: 0 16px 40px rgba(0, 0, 0, 0.4);
        margin: 15px auto 25px auto;
    }
    .chatgpt-badge-icon {
        width: 58px;
        height: 58px;
        border-radius: 50%;
        background: #23252e;
        border: 1.5px solid #363946;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 16px auto;
    }
    .chatgpt-auth-title {
        color: #ffffff;
        font-size: 1.9rem;
        font-weight: 700;
        text-align: center;
        margin: 0 0 6px 0;
        letter-spacing: -0.5px;
    }
    .chatgpt-auth-desc {
        color: #9ca3af;
        font-size: 0.92rem;
        text-align: center;
        margin-bottom: 22px;
    }


    /* Split Authentication Screen - Reference Design */
    .auth-input-label {
        font-size: 0.86rem;
        font-weight: 600;
        color: #cbd5e1;
        margin-bottom: 4px;
        margin-top: 8px;
    }

    /* Quick Prompt Cards */
    .prompt-chip {
        background: #1e1f26;
        border: 1px solid #333644;
        border-radius: 14px;
        padding: 12px 14px;
        margin-bottom: 8px;
        transition: all 0.15s ease-in-out;
        color: #ececec;
    }
    .prompt-chip:hover {
        background: #272a33;
        border-color: #4a4e5e;
        color: #ffffff;
    }

    /* Mic Voice Button */
    .mic-btn-wrap button {
        border-radius: 50% !important;
        width: 42px !important;
        height: 42px !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 1.15rem !important;
        background: #f4f4f4 !important;
        border: 1px solid #d9d9e3 !important;
    }
    /* ========================================================================= */
    /* MASTER ZERO-BORDER, ZERO-BOX, FLUSH-LEFT SIDEBAR OVERRIDE                 */
    /* ========================================================================= */
    /* 1. Flush Left Sidebar Container */
    section[data-testid="stSidebar"] {
        background-color: #171717 !important;
        background: #171717 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
    section[data-testid="stSidebar"] .block-container,
    section[data-testid="stSidebar"] > div:first-child {
        padding-left: 2px !important;
        padding-right: 4px !important;
        padding-top: 0.2rem !important;
    }

    /* 2. Tight vertical spacing between elements in sidebar */
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
        gap: 2px !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] > div {
        margin-bottom: 1px !important;
        margin-top: 0 !important;
        margin-left: 0 !important;
        padding-left: 0 !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] {
        gap: 4px !important;
        margin-left: 0 !important;
        padding-left: 0 !important;
        align-items: center !important;
    }

    /* 3. Button outer wrapper (.stButton) flush to left */
    section[data-testid="stSidebar"] .stButton {
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        display: block !important;
        text-align: left !important;
    }

    /* 4. EVERY SINGLE BUTTON IN SIDEBAR: 100% BORDERLESS, NO OUTLINE, NO BOX BACKGROUND, FLUSH LEFT */
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) > button:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) .stButton > button:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div[data-testid="stPopoverButton"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button[data-testid="stBaseButton-secondary"]:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button[data-testid="stBaseButton-primary"]:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button[data-testid="baseButton-secondary"]:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button[data-testid="baseButton-primary"]:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button[kind="secondary"]:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button[kind="primary"]:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button[aria-haspopup="dialog"]:not(:is([class*="sidebar_bottom_profile"] *)),
    section[data-testid="stSidebar"] div.st-key-top_settings_popover button,
    section[data-testid="stSidebar"] div.st-key-btn_clear_chat_search button,
    section[data-testid="stSidebar"] div.st-key-refresh_chats_btn button,
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button,
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button,
    section[data-testid="stSidebar"] div[class*="st-key-dots_chat_"] button {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        border-width: 0 !important;
        border-style: none !important;
        border-color: transparent !important;
        outline: none !important;
        outline-width: 0 !important;
        box-shadow: none !important;
        -webkit-box-shadow: none !important;
        text-align: left !important;
        justify-content: flex-start !important;
        align-items: center !important;
        color: #cfcfd9 !important;
        padding: 7px 4px !important;
        padding-left: 4px !important;
        margin: 1px 0 !important;
        margin-left: 0 !important;
        border-radius: 8px !important;
        display: flex !important;
        flex-direction: row !important;
        width: 100% !important;
    }

    /* Explicit exclusion for sidebar collapse toggle button from 100% width flush-left styling */
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"],
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button,
    section[data-testid="stSidebar"] button[aria-label="Collapse sidebar"],
    section[data-testid="stSidebar"] button[aria-label="Close sidebar"] {
        width: 32px !important;
        min-width: 32px !important;
        max-width: 32px !important;
        height: 32px !important;
        min-height: 32px !important;
        max-height: 32px !important;
        padding: 0 !important;
        margin: 0 !important;
        text-align: center !important;
        justify-content: center !important;
        border-radius: 6px !important;
    }

    /* All button labels and icons flush to the left */
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)) div[data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] div:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)) p,
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)) div[data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] div[data-testid="stPopover"]:not([class*="sidebar_bottom_profile"]):not(:is([class*="sidebar_bottom_profile"] *)) button:not(:is([class*="sidebar_bottom_profile"] *)) p {
        justify-content: flex-start !important;
        text-align: left !important;
        align-items: center !important;
        display: flex !important;
        width: 100% !important;
        margin: 0 !important;
        margin-left: 0 !important;
        padding: 0 !important;
        padding-left: 0 !important;
        color: inherit !important;
        gap: 8px !important;
        font-size: 0.90rem !important;
        font-weight: 500 !important;
    }

    /* Subtle hover effect on all sidebar buttons (Like real ChatGPT - subtle highlight, NO border lines) */
    section[data-testid="stSidebar"] button:hover,
    section[data-testid="stSidebar"] .stButton > button:hover,
    section[data-testid="stSidebar"] div[data-testid="stPopover"] > button:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        background: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
        border: none !important;
        border-width: 0 !important;
        border-style: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    /* Active / Focus state */
    section[data-testid="stSidebar"] button:active,
    section[data-testid="stSidebar"] button:focus,
    section[data-testid="stSidebar"] div[data-testid="stPopover"] > button:active,
    section[data-testid="stSidebar"] div[data-testid="stPopover"] > button:focus {
        background-color: rgba(255, 255, 255, 0.12) !important;
        border: none !important;
        border-width: 0 !important;
        border-style: none !important;
        outline: none !important;
        box-shadow: none !important;
        color: #ffffff !important;
    }

    /* Active Chat Session Item in Sidebar */
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button:disabled,
    section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] button:has(strong),
    div[class*="st-key-open_chat_"] button:disabled,
    div[class*="st-key-open_chat_"] button:has(strong) {
        background-color: rgba(255, 255, 255, 0.12) !important;
        background: rgba(255, 255, 255, 0.12) !important;
        color: #ffffff !important;
        border: none !important;
        border-width: 0 !important;
        border-radius: 8px !important;
    }

    /* Clean borderless Search input in Sidebar (No heavy border box) */
    section[data-testid="stSidebar"] div.st-key-sidebar_chat_search div[data-baseweb="base-input"] {
        background-color: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
        min-height: 34px !important;
        height: 34px !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] div.st-key-sidebar_chat_search input {
        color: #f3f4f6 !important;
        padding: 4px 8px !important;
        font-size: 0.84rem !important;
        height: 34px !important;
    }
    section[data-testid="stSidebar"] div.st-key-sidebar_chat_search input::placeholder {
        color: #6b7280 !important;
    }

    /* Clean borderless Model Select in Sidebar (No heavy border box) */
    section[data-testid="stSidebar"] div.st-key-sidebar_model_select div[data-baseweb="select"] > div {
        background-color: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
        min-height: 34px !important;
        height: 34px !important;
        color: #f3f4f6 !important;
        padding: 0 8px !important;
    }
    section[data-testid="stSidebar"] div.st-key-sidebar_model_select div[data-baseweb="select"] * {
        color: #d1d5db !important;
        font-size: 0.84rem !important;
    }

    /* ========================================================================= */
    /* 5. SIDEBAR COLLAPSED TOGGLE ICON (Fixed top-left corner of the main app)  */
    /* ========================================================================= */
    header[data-testid="stHeader"] {
        background: transparent !important;
        pointer-events: none !important;
        z-index: 99999 !important;
    }
    header[data-testid="stHeader"] button,
    header[data-testid="stHeader"] [data-testid="stToolbar"],
    header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"] {
        pointer-events: auto !important;
    }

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
    [data-testid="stSidebarCollapsedControl"]:hover,
    button[data-testid="stSidebarCollapsedControl"]:hover,
    button[aria-label="Open sidebar"]:hover {
        background-color: #262626 !important;
        background: #262626 !important;
        border-color: rgba(255, 255, 255, 0.3) !important;
        color: #ffffff !important;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.65) !important;
        transform: translateY(-1px) scale(1.02) !important;
    }

    [data-testid="stExpandSidebarButton"] *,
    button[data-testid="stExpandSidebarButton"] *,
    button[aria-label="Expand sidebar"] *,
    [data-testid="collapsedControl"] *,
    button[aria-label="Open sidebar"] * {
        color: #cfcfd9 !important;
        fill: #cfcfd9 !important;
    }

    [data-testid="stExpandSidebarButton"]:hover *,
    button[data-testid="stExpandSidebarButton"]:hover *,
    button[aria-label="Expand sidebar"]:hover *,
    [data-testid="collapsedControl"]:hover *,
    button[aria-label="Open sidebar"]:hover * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    /* ========================================================================= */
    /* 6. SIDEBAR EXPANDED TOGGLE ICON (Appropriate Position in Sidebar Header)  */
    /* ========================================================================= */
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

/* Invisible helper iframes for background scripts */
iframe[height="1"] {
    position: absolute !important;
    opacity: 0 !important;
    pointer-events: none !important;
    height: 1px !important;
    width: 1px !important;
    border: none !important;
}

    /* =========================================================================
       User Profile Component matching reference screenshot
       ========================================================================= */
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"],
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile,
    div.st-key-sidebar_bottom_profile {
        position: fixed !important;
        left: 12px !important;
        bottom: 12px !important;
        width: 236px !important;
        z-index: 9999 !important;
        background: transparent !important;
        padding: 0 !important;
        margin: 0 !important;
        box-sizing: border-box !important;
    }

    /* Profile Trigger Button: Clean light background (#ffffff), 48px height, rounded corners, subtle border */
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile_popover button,
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] [data-testid="stPopoverButton"],
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile [data-testid="stPopoverButton"],
    div.st-key-sidebar_bottom_profile button {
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
    }

    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button:hover,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button:hover,
    div.st-key-sidebar_bottom_profile button:hover {
        background: #f8fafc !important;
        background-color: #f8fafc !important;
        border-color: rgba(0, 0, 0, 0.14) !important;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.08) !important;
    }

    /* Vertical stack alignment for text container */
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button > div,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button > div,
    div.st-key-sidebar_bottom_profile button > div {
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        width: 100% !important;
        overflow: hidden !important;
    }

    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button div[data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button div[data-testid="stMarkdownContainer"],
    div.st-key-sidebar_bottom_profile button div[data-testid="stMarkdownContainer"] {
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
    }

    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button p,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button p,
    div.st-key-sidebar_bottom_profile button p {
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
    }

    /* Dark username text (#0d0d0d) */
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button p strong,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button p strong,
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button strong,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button strong,
    div.st-key-sidebar_bottom_profile button strong {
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
    }

    /* Muted gray plan text (#5d5d5d) */
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button p span,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button p span,
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button span,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button span,
    div.st-key-sidebar_bottom_profile button span {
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
    }

    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button p br,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button p br,
    div.st-key-sidebar_bottom_profile button p br {
        display: none !important;
    }

    /* Hide chevron to match clean reference screenshot */
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button svg,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button svg,
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile_popover button svg,
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button [data-testid="stIconMaterial"],
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button [data-testid="stIconMaterial"],
    section[data-testid="stSidebar"] div[class*="sidebar_bottom_profile"] button div[aria-hidden="true"],
    section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile button div[aria-hidden="true"],
    div.st-key-sidebar_bottom_profile button svg,
    div.st-key-sidebar_bottom_profile button [data-testid="stIconMaterial"] {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        height: 0 !important;
    }
</style>""", unsafe_allow_html=True)

    if st.session_state.get("app_theme") == "light":
        st.markdown("""<style>
        html, body, [data-testid="stAppViewContainer"], .stApp,
        div[data-st-app-view="true"], div[data-testid="stMain"],
        div[data-testid="stAppViewBlockContainer"], .main {
            background: #f7f7f8 !important;
            background-color: #f7f7f8 !important;
            color: #202123 !important;
        }
        div[data-testid="stAppViewContainer"] > section,
        div[data-testid="stMainBlockContainer"], .block-container {
            background: #f7f7f8 !important;
            background-color: #f7f7f8 !important;
        }
        div[data-testid="stBottom"] {
            background: #f7f7f8 !important;
            background-color: #f7f7f8 !important;
        }
        div[data-testid="stChatInput"] {
            background: #ffffff !important;
            border-color: #d1d5db !important;
            color: #202123 !important;
        }
        div[data-testid="stChatInput"] textarea {
            color: #202123 !important;
        }
        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
        section[data-testid="stSidebar"] > div {
            background: #ffffff !important;
            background-color: #ffffff !important;
            color: #202123 !important;
            border-right: 1px solid #e5e7eb !important;
        }
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"],
        main h1, main h2, main h3, main p, main label,
        main [data-testid="stMarkdownContainer"] {
            color: #202123 !important;
        }
        section[data-testid="stSidebar"] hr, main hr {
            border-color: #e5e7eb !important;
        }
        section[data-testid="stSidebar"] .stButton > button {
            color: #374151 !important;
            background: transparent !important;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background: #f3f4f6 !important;
            color: #111827 !important;
        }
        div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button {
            color: #4b5563 !important;
        }
        div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button:hover {
            background: rgba(0, 0, 0, 0.08) !important;
            color: #111827 !important;
        }
        </style>""", unsafe_allow_html=True)


def get_auth_card_css(mountain_b64: str = "") -> str:
    """Return Glassmorphism UI Auth Gateway CSS for Login and Register screens."""
    return f"""<style>
            /* 1. Fullscreen Mountain Background */
            html, body, [data-testid="stAppViewContainer"], .stApp {{
                background-image: url('{mountain_b64}') !important;
                background-size: cover !important;
                background-position: center center !important;
                background-repeat: no-repeat !important;
                background-attachment: fixed !important;
                background-color: #17101f !important;
            }}

            div[data-testid="stAppViewContainer"] > section,
            div[data-st-app-view="true"],
            div[data-testid="stMain"],
            div[data-testid="stAppViewBlockContainer"],
            section[data-testid="stMain"],
            .main,
            .stMainBlockContainer {{
                background: transparent !important;
                background-color: transparent !important;
            }}

            /* Hide Sidebar & Header on Auth Screen */
            section[data-testid="stSidebar"] {{
                display: none !important;
            }}
            header[data-testid="stHeader"] {{
                background: transparent !important;
            }}

            /* 2. Compact Centered Glassmorphism Card (Exact 380px constraint) */
            div[data-testid="stMainBlockContainer"],
            .block-container,
            div.block-container {{
                max-width: 380px !important;
                width: 90% !important;
                margin: 6vh auto 25px auto !important;
                padding: 32px 26px 24px 26px !important;
                background: rgba(255, 255, 255, 0.08) !important;
                background: linear-gradient(135deg, rgba(255, 255, 255, 0.13) 0%, rgba(255, 255, 255, 0.04) 100%) !important;
                backdrop-filter: blur(28px) saturate(180%) !important;
                -webkit-backdrop-filter: blur(28px) saturate(180%) !important;
                border: 1.2px solid rgba(255, 255, 255, 0.22) !important;
                border-radius: 28px !important;
                box-shadow: 0 20px 50px rgba(0, 0, 0, 0.50), inset 0 1px 1px rgba(255, 255, 255, 0.25) !important;
            }}

            /* 3. Glass Card Title */
            .glass-title {{
                color: #ffffff !important;
                font-size: 1.75rem !important;
                font-weight: 700 !important;
                text-align: center !important;
                margin: 0 0 20px 0 !important;
                letter-spacing: 0.5px !important;
                text-transform: uppercase !important;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
            }}
            .glass-subtitle {{
                color: rgba(255, 255, 255, 0.75) !important;
                font-size: 0.84rem !important;
                text-align: center !important;
                margin: -12px 0 16px 0 !important;
            }}

            /* 4. Translucent Pill Input Fields */
            div[data-testid="stTextInput"] {{
                margin-bottom: 12px !important;
                width: 100% !important;
            }}
            div[data-testid="stTextInput"] div[data-baseweb="base-input"],
            div[data-testid="stTextInput"] div[data-baseweb="input"] {{
                background: rgba(65, 58, 75, 0.60) !important;
                background-color: rgba(65, 58, 75, 0.60) !important;
                border: 1.2px solid rgba(255, 255, 255, 0.20) !important;
                border-radius: 50px !important;
                padding: 0 16px !important;
                height: 44px !important;
                box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.25) !important;
                transition: all 0.2s ease !important;
            }}
            div[data-testid="stTextInput"] div[data-baseweb="base-input"]:focus-within,
            div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {{
                background: rgba(78, 70, 92, 0.85) !important;
                background-color: rgba(78, 70, 92, 0.85) !important;
                border: 1.2px solid rgba(255, 255, 255, 0.55) !important;
                box-shadow: 0 0 12px rgba(255, 255, 255, 0.25) !important;
            }}
            div[data-testid="stTextInput"] input {{
                color: #ffffff !important;
                font-size: 0.93rem !important;
                font-weight: 400 !important;
                background: transparent !important;
                background-color: transparent !important;
                -webkit-text-fill-color: #ffffff !important;
                border: none !important;
                border-radius: 50px !important;
                padding: 0 4px !important;
            }}
            div[data-testid="stTextInput"] input::placeholder {{
                color: rgba(255, 255, 255, 0.65) !important;
                -webkit-text-fill-color: rgba(255, 255, 255, 0.65) !important;
                font-weight: 400 !important;
            }}
            div[data-testid="stTextInput"] button {{
                color: rgba(255, 255, 255, 0.70) !important;
                background: transparent !important;
                border: none !important;
            }}
            div[data-testid="stTextInput"] button:hover {{
                color: #ffffff !important;
            }}

            /* 5. Remember Me Checkbox */
            div[data-testid="stCheckbox"] {{
                margin: 0 !important;
                padding: 0 !important;
            }}
            div[data-testid="stCheckbox"] label {{
                display: flex !important;
                align-items: center !important;
                gap: 6px !important;
                cursor: pointer !important;
            }}
            div[data-testid="stCheckbox"] label span {{
                color: rgba(255, 255, 255, 0.82) !important;
                font-size: 0.82rem !important;
            }}

            /* 6. Primary Action Buttons (Vibrant Radiant Berry Gradient - No Black Background) */
            div.st-key-btn_glass_login button,
            div.st-key-btn_glass_login [data-testid="stBaseButton-secondary"],
            div.st-key-btn_glass_signup button,
            div.st-key-btn_glass_signup [data-testid="stBaseButton-secondary"],
            div.st-key-btn_glass_verify button,
            div.st-key-btn_glass_verify [data-testid="stBaseButton-secondary"],
            div.st-key-btn_glass_reset button,
            div.st-key-btn_glass_reset [data-testid="stBaseButton-secondary"],
            div.st-key-btn_glass_send_otp button,
            div.st-key-btn_glass_send_otp [data-testid="stBaseButton-secondary"],
            div.st-key-btn_glass_confirm_custom_google button,
            div.st-key-btn_glass_confirm_custom_google [data-testid="stBaseButton-secondary"] {{
                background: linear-gradient(135deg, #e11d48 0%, #be123c 60%, #9f1239 100%) !important;
                background-color: #be123c !important;
                color: #ffffff !important;
                border: 1px solid rgba(255, 255, 255, 0.25) !important;
                border-radius: 50px !important;
                font-weight: 600 !important;
                font-size: 0.94rem !important;
                letter-spacing: 1.5px !important;
                text-transform: uppercase !important;
                height: 44px !important;
                width: 100% !important;
                box-shadow: 0 4px 18px rgba(225, 29, 72, 0.45) !important;
                transition: all 0.25s ease !important;
                cursor: pointer !important;
                margin-top: 6px !important;
                margin-bottom: 8px !important;
            }}
            div.st-key-btn_glass_login button:hover,
            div.st-key-btn_glass_signup button:hover,
            div.st-key-btn_glass_verify button:hover,
            div.st-key-btn_glass_reset button:hover,
            div.st-key-btn_glass_send_otp button:hover,
            div.st-key-btn_glass_confirm_custom_google button:hover {{
                background: linear-gradient(135deg, #f43f5e 0%, #e11d48 60%, #be123c 100%) !important;
                background-color: #e11d48 !important;
                box-shadow: 0 8px 25px rgba(244, 63, 94, 0.55) !important;
                transform: translateY(-1px) !important;
            }}
            div.st-key-btn_glass_login button p,
            div.st-key-btn_glass_login button span,
            div.st-key-btn_glass_signup button p,
            div.st-key-btn_glass_signup button span,
            div.st-key-btn_glass_verify button p,
            div.st-key-btn_glass_verify button span,
            div.st-key-btn_glass_reset button p,
            div.st-key-btn_glass_reset button span,
            div.st-key-btn_glass_send_otp button p,
            div.st-key-btn_glass_send_otp button span {{
                color: #ffffff !important;
                font-weight: 600 !important;
                font-size: 0.94rem !important;
                letter-spacing: 1.5px !important;
                margin: 0 !important;
            }}

            /* 7. Text Link Buttons */
            div.st-key-btn_goto_forgot button,
            div.st-key-btn_goto_register button,
            div.st-key-btn_reg_goto_login button,
            div.st-key-btn_vf_back button,
            div.st-key-btn_forgot_back button,
            div.st-key-btn_google_back button {{
                background: transparent !important;
                background-color: transparent !important;
                border: none !important;
                color: rgba(255, 255, 255, 0.88) !important;
                font-weight: 400 !important;
                font-size: 0.84rem !important;
                padding: 0 !important;
                min-height: auto !important;
                box-shadow: none !important;
                cursor: pointer !important;
                transition: color 0.2s ease !important;
            }}
            div.st-key-btn_goto_forgot button p,
            div.st-key-btn_goto_register button p,
            div.st-key-btn_reg_goto_login button p,
            div.st-key-btn_vf_back button p,
            div.st-key-btn_forgot_back button p,
            div.st-key-btn_google_back button p {{
                color: rgba(255, 255, 255, 0.88) !important;
                font-size: 0.84rem !important;
                margin: 0 !important;
            }}
            div.st-key-btn_goto_forgot button:hover p,
            div.st-key-btn_goto_register button:hover p,
            div.st-key-btn_reg_goto_login button:hover p,
            div.st-key-btn_vf_back button:hover p,
            div.st-key-btn_forgot_back button:hover p,
            div.st-key-btn_google_back button:hover p {{
                color: #ffffff !important;
                text-decoration: underline !important;
            }}
            div.st-key-btn_goto_forgot button,
            div.st-key-btn_goto_register button,
            div.st-key-btn_reg_goto_login button {{
                float: right !important;
                text-align: right !important;
            }}

            /* 8. Full Authentic Google Button with 4-Color 'G' Icon */
            div.st-key-btn_glass_google button,
            div.st-key-btn_glass_google [data-testid="stBaseButton-secondary"] {{
                background: #ffffff !important;
                background-color: #ffffff !important;
                color: #1f2937 !important;
                border: 1px solid rgba(255, 255, 255, 0.6) !important;
                border-radius: 50px !important;
                font-weight: 600 !important;
                font-size: 0.92rem !important;
                height: 44px !important;
                width: 100% !important;
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
                box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25) !important;
                transition: all 0.2s ease !important;
                cursor: pointer !important;
                margin: 4px 0 !important;
            }}
            div.st-key-btn_glass_google button:hover {{
                background: #f8fafc !important;
                background-color: #f8fafc !important;
                box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35) !important;
                transform: translateY(-1px) !important;
            }}
            div.st-key-btn_glass_google button p,
            div.st-key-btn_glass_google button span {{
                color: #1f2937 !important;
                font-weight: 600 !important;
                font-size: 0.92rem !important;
                margin: 0 !important;
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
            }}
            div.st-key-btn_glass_google button::before {{
                content: "" !important;
                display: inline-block !important;
                width: 20px !important;
                height: 20px !important;
                margin-right: 10px !important;
                background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="%234285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/><path fill="%2334A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/><path fill="%23FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/><path fill="%23EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/></svg>') !important;
                background-size: contain !important;
                background-repeat: no-repeat !important;
                background-position: center !important;
                flex-shrink: 0 !important;
            }}

            /* 8b. Real ChatGPT Full Width Google Button Link */
            .chatgpt-google-btn-link {{
                text-decoration: none !important;
                display: block !important;
                width: 100% !important;
                margin: 6px 0 !important;
            }}
            .chatgpt-google-btn {{
                background: #ffffff !important;
                background-color: #ffffff !important;
                color: #1f2937 !important;
                border: 1px solid rgba(255, 255, 255, 0.7) !important;
                border-radius: 50px !important;
                font-weight: 600 !important;
                font-size: 0.92rem !important;
                height: 44px !important;
                width: 100% !important;
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
                gap: 12px !important;
                box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28) !important;
                transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
                cursor: pointer !important;
                user-select: none !important;
                text-decoration: none !important;
                box-sizing: border-box !important;
            }}
            .chatgpt-google-btn:hover {{
                background: #f8fafc !important;
                box-shadow: 0 6px 20px rgba(0, 0, 0, 0.38) !important;
                transform: translateY(-1px) !important;
            }}
            .chatgpt-google-btn:active {{
                transform: translateY(0px) !important;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25) !important;
            }}
            .chatgpt-google-btn span {{
                color: #1f2937 !important;
                font-weight: 600 !important;
                font-size: 0.92rem !important;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif !important;
                margin: 0 !important;
            }}
            div.st-key-btn_choose_google_acc button,
            div.st-key-btn_choose_google_acc_reg button {{
                background: transparent !important;
                background-color: transparent !important;
                border: 1.5px solid rgba(255, 255, 255, 0.40) !important;
                border-radius: 50px !important;
                color: #ffffff !important;
                font-size: 0.84rem !important;
                font-weight: 500 !important;
                height: 38px !important;
                width: 100% !important;
                margin-top: 4px !important;
                box-shadow: none !important;
                cursor: pointer !important;
                transition: all 0.2s ease !important;
            }}
            div.st-key-btn_choose_google_acc button:hover,
            div.st-key-btn_choose_google_acc_reg button:hover {{
                background: rgba(255, 255, 255, 0.18) !important;
                border-color: rgba(255, 255, 255, 0.70) !important;
                color: #ffffff !important;
            }}
            div[class*="st-key-btn_pick_"] button {{
                background: transparent !important;
                background-color: transparent !important;
                border: 1px solid rgba(255, 255, 255, 0.35) !important;
                border-radius: 8px !important;
                color: #ffffff !important;
                font-size: 0.80rem !important;
                font-weight: 600 !important;
                height: 36px !important;
                width: 100% !important;
                cursor: pointer !important;
                box-shadow: none !important;
                transition: all 0.2s ease !important;
            }}
            div[class*="st-key-btn_pick_"] button:hover {{
                background: rgba(255, 255, 255, 0.20) !important;
                border-color: #ffffff !important;
                color: #ffffff !important;
            }}
            /* Universal override: NO button in login card should ever have default Streamlit dark/black background */
            div[data-testid="stMainBlockContainer"] button,
            div[data-testid="stMainBlockContainer"] [data-testid="baseButton-secondary"],
            div[data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"] {{
                background-color: transparent !important;
                background: transparent !important;
            }}

            /* 9. Resend OTP Button */
            div.st-key-btn_glass_resend_otp button {{
                background: rgba(255, 255, 255, 0.12) !important;
                background-color: rgba(255, 255, 255, 0.12) !important;
                border: 1px solid rgba(255, 255, 255, 0.25) !important;
                border-radius: 50px !important;
                color: #ffffff !important;
                font-size: 0.88rem !important;
                font-weight: 500 !important;
                height: 44px !important;
                width: 100% !important;
                transition: all 0.2s ease !important;
                cursor: pointer !important;
            }}
            div.st-key-btn_glass_resend_otp button p {{
                color: #ffffff !important;
            }}
            div.st-key-btn_glass_resend_otp button:hover {{
                background: rgba(255, 255, 255, 0.22) !important;
                border-color: rgba(255, 255, 255, 0.4) !important;
            }}

            /* 10. Guest Button */
            div.st-key-btn_glass_guest button {{
                background: transparent !important;
                background-color: transparent !important;
                border: none !important;
                color: rgba(255, 255, 255, 0.70) !important;
                font-size: 0.82rem !important;
                font-weight: 400 !important;
                box-shadow: none !important;
                cursor: pointer !important;
                margin: 10px auto 0 auto !important;
                display: block !important;
                transition: color 0.2s ease !important;
            }}
            div.st-key-btn_glass_guest button p {{
                color: rgba(255, 255, 255, 0.70) !important;
                font-size: 0.82rem !important;
                margin: 0 !important;
            }}
            div.st-key-btn_glass_guest button:hover p {{
                color: #ffffff !important;
                text-decoration: underline !important;
            }}

            /* 11. Sleek Alerts */
            div[data-testid="stAlert"] {{
                background: rgba(30, 24, 40, 0.85) !important;
                border: 1px solid rgba(255, 255, 255, 0.20) !important;
                border-radius: 16px !important;
                color: #ffffff !important;
                backdrop-filter: blur(12px) !important;
                margin-bottom: 12px !important;
            }}
            div[data-testid="stAlert"] * {{
                color: #ffffff !important;
            }}
        </style>"""


def apply_auth_card_theme(mountain_b64: str = ""):
    """Inject Glassmorphism Auth Gateway styles."""
    st.markdown(get_auth_card_css(mountain_b64), unsafe_allow_html=True)

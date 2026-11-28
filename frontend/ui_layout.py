"""
ui_layout.py - sirf FRONTEND ka size/button/layout (Streamlit).
API calls, session_state aur aapke texts ko yeh file touch nahi karti.

Use:
    from ui_layout import apply_layout, hero
    st.set_page_config(...)      # pehle apna page config
    apply_layout()               # phir ye ek line
    hero(title=..., subtitle=..., image=..., button_label=...)   # optional
"""
import base64
import mimetypes
import streamlit as st

# ---- Saare sizes yahin se adjust karo (px) --------------------------------
LAYOUT = {
    "sidebar_width": 320,
    "sidebar_bg": "#161922",
    "page_bg": "#0e1117",
    "button_height": 46,
    "button_radius": 10,
    "button_bg": "#1e2230",
    "button_hover_bg": "#2b2f40",
    "button_font_size": 16,
    "hero_width": 474,
    "hero_height": 321,
    "hero_radius": 28,
    "title_size": 26,
    "subtitle_size": 17,
    "input_width": 960,
    "input_height": 65,
    "input_radius": 33,
    "content_max_width": 1100,
    "text_muted": "#b8bdc9",
}


def apply_layout(overrides: dict | None = None) -> None:
    """Page par CSS inject karta hai. Kisi widget ya logic ko nahi badalta."""
    L = {**LAYOUT, **(overrides or {})}
    css = f"""
    <style>
    :root {{
        --sb-w: {L['sidebar_width']}px;
        --btn-h: {L['button_height']}px;
        --in-w: {L['input_width']}px;
        --in-h: {L['input_height']}px;
        --in-r: {L['input_radius']}px;
        --btn-r: {L['button_radius']}px;
        --btn-font-size: {L['button_font_size']}px;
    }}
    .stApp {{ background: {L['page_bg']}; }}

    /* Sidebar size */
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div {{
        width: var(--sb-w) !important;
        min-width: var(--sb-w) !important;
        max-width: var(--sb-w) !important;
        background: {L['sidebar_bg']};
    }}

    /* Buttons (sidebar + main) */
    .stButton > button, .stDownloadButton > button {{
        width: 100%;
        height: var(--btn-h);
        min-height: var(--btn-h);
        border-radius: {L['button_radius']}px;
        background: {L['button_bg']};
        border: 0;
        font-size: {L['button_font_size']}px;
        font-weight: 600;
        transition: background .15s;
    }}
    .stButton > button:hover {{ background: {L['button_hover_bg']}; }}

    /* Main content width */
    .block-container {{
        max-width: {L['content_max_width']}px;
        padding-top: 0 !important;
    }}

    /* Chat input bar (pill) */
    [data-testid="stBottom"] > div {{ background: transparent; }}
    [data-testid="stChatInput"] {{
        max-width: var(--in-w);
        margin: 0 auto;
        min-height: {L['input_height']}px;
        border-radius: {L['input_radius']}px;
    }}
    [data-testid="stChatInput"] textarea {{ font-size: 19px; }}

    /* Hero card */
    .hero-wrap {{ width: {L['hero_width']}px; max-width: 100%; margin: 0 auto; text-align: center; }}
    .hero-img {{
        width: 100%; height: {L['hero_height']}px; object-fit: cover;
        border-radius: 0 0 {L['hero_radius']}px {L['hero_radius']}px;
        background: linear-gradient(135deg, #2a1f3a, #3a2a5a);
        border: 1px solid #3a3446;
    }}
    .hero-title {{ font-size: {L['title_size']}px; font-weight: 800; margin: 46px 0 22px; }}
    .hero-sub {{ font-size: {L['subtitle_size']}px; color: {L['text_muted']}; margin-bottom: 24px; }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def _img_src(image: str | None) -> str | None:
    """URL ho to wahi, local file ho to base64 data URI."""
    if not image:
        return None
    if image.startswith(("http://", "https://", "data:")):
        return image
    mime = mimetypes.guess_type(image)[0] or "image/png"
    with open(image, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def hero(title: str, subtitle: str = "", image: str | None = None,
         button_label: str | None = None, button_key: str | None = None) -> bool:
    """Top hero block. Text aap apna do. Button dabane par True return hota hai."""
    src = _img_src(image)
    img_html = f'<img class="hero-img" src="{src}"/>' if src else '<div class="hero-img"></div>'
    st.markdown(
        f'<div class="hero-wrap">{img_html}'
        f'<div class="hero-title">{title}</div>'
        f'<div class="hero-sub">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )
    if button_label:
        _, mid, _ = st.columns([1, 2, 1])
        with mid:
            return st.button(button_label, key=button_key or "hero_btn")
    return False

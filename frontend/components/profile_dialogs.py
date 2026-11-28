"""User Profile, Settings, and Personalization Dialogs Component."""
import os
import streamlit as st
import requests
import json
from typing import Optional
try:
    from config import API_BASE_URL
except ImportError:
    API_BASE_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")
from api_client import get_auth_headers, api_get_account_me

AVAILABLE_MODELS = [
    "openai/gpt-3.5-turbo",
    "openai/gpt-4o-mini",
    "anthropic/claude-3-haiku",
    "deepseek/deepseek-chat",
    "meta-llama/llama-3.1-8b-instruct",
    "google/gemini-flash-1.5"
]

# Profile-menu API helpers for the account endpoints.
PROFILE_MENU_ENDPOINTS = {
    "Personalization": "/api/account/preferences",
    "Profile": "/api/account/profile",
    "Settings": "/api/account/settings",
    "Help": "/api/help",
}


def fetch_profile_menu_data(view_name: str):
    endpoint = PROFILE_MENU_ENDPOINTS.get(view_name)
    if not endpoint:
        return None, "This menu page is not available."

    try:
        headers = {} if view_name == "Help" else get_auth_headers()
        response = requests.get(
            f"{API_BASE_URL}{endpoint}",
            headers=headers,
            timeout=8.0,
        )
        if response.status_code != 200:
            return None, f"Request failed ({response.status_code}): {response.text}"
        return response.json(), None
    except (requests.RequestException, ValueError) as exc:
        return None, str(exc)


def patch_profile_menu_data(view_name: str, payload: dict):
    endpoint = PROFILE_MENU_ENDPOINTS.get(view_name)
    if not endpoint or view_name == "Help":
        return None, "This menu page cannot be updated."

    try:
        response = requests.patch(
            f"{API_BASE_URL}{endpoint}",
            json=payload,
            headers=get_auth_headers(),
            timeout=8.0,
        )
        if response.status_code != 200:
            return None, f"Request failed ({response.status_code}): {response.text}"
        return response.json(), None
    except (requests.RequestException, ValueError) as exc:
        return None, str(exc)


APP_TRANSLATIONS = {
    "hi": {
        "Hello,": "नमस्ते,",
        "Welcome back!": "वापसी पर स्वागत है!",
        "New Chat": "नई चैट",
        "Search chats": "चैट खोजें",
        "Search chats...": "चैट खोजें...",
        "CHAT HISTORY": "चैट इतिहास",
        "No chat history yet.": "अभी तक कोई चैट इतिहास नहीं है।",
        "Try Plus free": "Plus मुफ्त में आज़माएँ",
        "Personalization": "निजीकरण",
        "Profile": "प्रोफ़ाइल",
        "Settings": "सेटिंग्स",
        "Settings & Profile": "सेटिंग्स और प्रोफ़ाइल",
        "Settings & Account": "सेटिंग्स और खाता",
        "User Profile": "उपयोगकर्ता प्रोफ़ाइल",
        "Preferences": "प्राथमिकताएँ",
        "Save Profile": "प्रोफ़ाइल सहेजें",
        "Select Model:": "मॉडल चुनें:",
        "Help": "सहायता",
        "Log out": "लॉग आउट",
        "Claim offer": "ऑफ़र प्राप्त करें",
        "Theme": "थीम",
        "Language": "भाषा",
        "Default model": "डिफ़ॉल्ट मॉडल",
        "Edit": "बदलें",
        "Save Changes": "बदलाव सहेजें",
        "Name": "नाम",
        "Email": "ईमेल",
        "Surname": "उपनाम",
        "Gender": "लिंग",
        "Email notifications": "ईमेल सूचनाएँ",
        "Selected model": "चुना हुआ मॉडल",
        "Voice speed": "आवाज़ की गति",
        "System prompt": "सिस्टम प्रॉम्प्ट",
        "What’s on the agenda today?": "आज आप क्या करना चाहते हैं?",
        "Ask ChatGPT...": "ChatGPT से पूछें...",
        "ChatGPT can make mistakes. Check important info.": "ChatGPT से गलतियाँ हो सकती हैं। ज़रूरी जानकारी जाँचें।",
    },
    "fr": {
        "Hello,": "Bonjour,",
        "Welcome back!": "Bon retour !",
        "New Chat": "Nouvelle discussion",
        "Search chats": "Rechercher des discussions",
        "Search chats...": "Rechercher des discussions...",
        "CHAT HISTORY": "HISTORIQUE DES DISCUSSIONS",
        "No chat history yet.": "Aucun historique de discussion.",
        "Try Plus free": "Essayer Plus gratuitement",
        "Personalization": "Personnalisation",
        "Profile": "Profil",
        "Settings": "Paramètres",
        "Settings & Profile": "Paramètres et profil",
        "Settings & Account": "Paramètres et compte",
        "User Profile": "Profil utilisateur",
        "Preferences": "Préférences",
        "Save Profile": "Enregistrer le profil",
        "Select Model:": "Choisir un modèle :",
        "Help": "Aide",
        "Log out": "Se déconnecter",
        "Claim offer": "Profiter de l’offre",
        "Theme": "Thème",
        "Language": "Langue",
        "Default model": "Modèle par défaut",
        "Edit": "Modifier",
        "Save Changes": "Enregistrer les modifications",
        "Name": "Nom",
        "Email": "E-mail",
        "Surname": "Nom de famille",
        "Gender": "Genre",
        "Email notifications": "Notifications par e-mail",
        "Selected model": "Modèle sélectionné",
        "Voice speed": "Vitesse de la voix",
        "System prompt": "Prompt système",
        "What’s on the agenda today?": "Que souhaitez-vous faire aujourd’hui ?",
        "Ask ChatGPT...": "Demandez à ChatGPT...",
        "ChatGPT can make mistakes. Check important info.": "ChatGPT peut se tromper. Vérifiez les informations importantes.",
    },
    "de": {
        "Hello,": "Hallo,",
        "Welcome back!": "Willkommen zurück!",
        "New Chat": "Neuer Chat",
        "Search chats": "Chats suchen",
        "Search chats...": "Chats suchen...",
        "CHAT HISTORY": "CHATVERLAUF",
        "No chat history yet.": "Noch kein Chatverlauf vorhanden.",
        "Try Plus free": "Plus kostenlos testen",
        "Personalization": "Personalisierung",
        "Profile": "Profil",
        "Settings": "Einstellungen",
        "Settings & Profile": "Einstellungen & Profil",
        "Settings & Account": "Einstellungen & Konto",
        "User Profile": "Benutzerprofil",
        "Preferences": "Einstellungen",
        "Save Profile": "Profil speichern",
        "Select Model:": "Modell auswählen:",
        "Help": "Hilfe",
        "Log out": "Abmelden",
        "Claim offer": "Angebot sichern",
        "Theme": "Design",
        "Language": "Sprache",
        "Default model": "Standardmodell",
        "Edit": "Bearbeiten",
        "Save Changes": "Änderungen speichern",
        "Name": "Name",
        "Email": "E-Mail",
        "Surname": "Nachname",
        "Gender": "Geschlecht",
        "Email notifications": "E-Mail-Benachrichtigungen",
        "Selected model": "Ausgewähltes Modell",
        "Voice speed": "Sprachgeschwindigkeit",
        "System prompt": "System-Prompt",
        "What’s on the agenda today?": "Was möchtest du heute erledigen?",
        "Ask ChatGPT...": "ChatGPT fragen...",
        "ChatGPT can make mistakes. Check important info.": "ChatGPT kann Fehler machen. Prüfe wichtige Informationen.",
    },
    "es": {
        "Hello,": "Hola,",
        "Welcome back!": "¡Te damos la bienvenida!",
        "New Chat": "Nuevo chat",
        "Search chats": "Buscar chats",
        "Search chats...": "Buscar chats...",
        "CHAT HISTORY": "HISTORIAL DE CHATS",
        "No chat history yet.": "Aún no hay historial de chats.",
        "Try Plus free": "Prueba Plus gratis",
        "Personalization": "Personalización",
        "Profile": "Perfil",
        "Settings": "Configuración",
        "Settings & Profile": "Configuración y perfil",
        "Settings & Account": "Configuración y cuenta",
        "User Profile": "Perfil de usuario",
        "Preferences": "Preferencias",
        "Save Profile": "Guardar perfil",
        "Select Model:": "Seleccionar modelo:",
        "Help": "Ayuda",
        "Log out": "Cerrar sesión",
        "Claim offer": "Reclamar oferta",
        "Theme": "Tema",
        "Language": "Idioma",
        "Default model": "Modelo predeterminado",
        "Edit": "Editar",
        "Save Changes": "Guardar cambios",
        "Name": "Nombre",
        "Email": "Correo electrónico",
        "Surname": "Apellido",
        "Gender": "Género",
        "Email notifications": "Notificaciones por correo",
        "Selected model": "Modelo seleccionado",
        "Voice speed": "Velocidad de voz",
        "System prompt": "Instrucción del sistema",
        "What’s on the agenda today?": "¿Qué tienes en mente hoy?",
        "Ask ChatGPT...": "Pregunta a ChatGPT...",
        "ChatGPT can make mistakes. Check important info.": "ChatGPT puede cometer errores. Comprueba la información importante.",
    },
    "pt": {
        "Hello,": "Olá,",
        "Welcome back!": "Boas-vindas de volta!",
        "New Chat": "Nova conversa",
        "Search chats": "Pesquisar conversas",
        "Search chats...": "Pesquisar conversas...",
        "CHAT HISTORY": "HISTÓRICO DE CONVERSAS",
        "No chat history yet.": "Ainda não há histórico de conversas.",
        "Try Plus free": "Experimente o Plus grátis",
        "Personalization": "Personalização",
        "Profile": "Perfil",
        "Settings": "Configurações",
        "Settings & Profile": "Configurações e perfil",
        "Settings & Account": "Configurações e conta",
        "User Profile": "Perfil do usuário",
        "Preferences": "Preferências",
        "Save Profile": "Salvar perfil",
        "Select Model:": "Selecionar modelo:",
        "Help": "Ajuda",
        "Log out": "Sair",
        "Claim offer": "Resgatar oferta",
        "Theme": "Tema",
        "Language": "Idioma",
        "Default model": "Modelo padrão",
        "Edit": "Editar",
        "Save Changes": "Salvar alterações",
        "Name": "Nome",
        "Email": "E-mail",
        "Surname": "Sobrenome",
        "Gender": "Gênero",
        "Email notifications": "Notificações por e-mail",
        "Selected model": "Modelo selecionado",
        "Voice speed": "Velocidade da voz",
        "System prompt": "Prompt do sistema",
        "What’s on the agenda today?": "O que você quer fazer hoje?",
        "Ask ChatGPT...": "Pergunte ao ChatGPT...",
        "ChatGPT can make mistakes. Check important info.": "O ChatGPT pode cometer erros. Confira informações importantes.",
    },
    "ja": {
        "Hello,": "こんにちは、",
        "Welcome back!": "おかえりなさい！",
        "New Chat": "新しいチャット",
        "Search chats": "チャットを検索",
        "Search chats...": "チャットを検索...",
        "CHAT HISTORY": "チャット履歴",
        "No chat history yet.": "チャット履歴はまだありません。",
        "Try Plus free": "Plusを無料で試す",
        "Personalization": "パーソナライズ",
        "Profile": "プロフィール",
        "Settings": "設定",
        "Settings & Profile": "設定とプロフィール",
        "Settings & Account": "設定とアカウント",
        "User Profile": "ユーザープロフィール",
        "Preferences": "設定",
        "Save Profile": "プロフィールを保存",
        "Select Model:": "モデルを選択：",
        "Help": "ヘルプ",
        "Log out": "ログアウト",
        "Claim offer": "特典を受け取る",
        "Theme": "テーマ",
        "Language": "言語",
        "Default model": "デフォルトモデル",
        "Edit": "編集",
        "Save Changes": "変更を保存",
        "Name": "名前",
        "Email": "メールアドレス",
        "Surname": "姓",
        "Gender": "性別",
        "Email notifications": "メール通知",
        "Selected model": "選択したモデル",
        "Voice speed": "音声速度",
        "System prompt": "システムプロンプト",
        "What’s on the agenda today?": "今日は何をしましょうか？",
        "Ask ChatGPT...": "ChatGPTに質問する...",
        "ChatGPT can make mistakes. Check important info.": "ChatGPTは間違えることがあります。重要な情報は確認してください。",
    },
    "zh": {
        "Hello,": "你好，",
        "Welcome back!": "欢迎回来！",
        "New Chat": "新建聊天",
        "Search chats": "搜索聊天",
        "Search chats...": "搜索聊天...",
        "CHAT HISTORY": "聊天记录",
        "No chat history yet.": "暂无聊天记录。",
        "Try Plus free": "免费试用 Plus",
        "Personalization": "个性化",
        "Profile": "个人资料",
        "Settings": "设置",
        "Settings & Profile": "设置和个人资料",
        "Settings & Account": "设置和账户",
        "User Profile": "用户资料",
        "Preferences": "偏好设置",
        "Save Profile": "保存个人资料",
        "Select Model:": "选择模型：",
        "Help": "帮助",
        "Log out": "退出登录",
        "Claim offer": "领取优惠",
        "Theme": "主题",
        "Language": "语言",
        "Default model": "默认模型",
        "Edit": "编辑",
        "Save Changes": "保存更改",
        "Name": "姓名",
        "Email": "电子邮箱",
        "Surname": "姓氏",
        "Gender": "性别",
        "Email notifications": "电子邮件通知",
        "Selected model": "已选模型",
        "Voice speed": "语音速度",
        "System prompt": "系统提示",
        "What’s on the agenda today?": "今天想做什么？",
        "Ask ChatGPT...": "向 ChatGPT 提问...",
        "ChatGPT can make mistakes. Check important info.": "ChatGPT 可能会出错。请核实重要信息。",
    },
    "ar": {
        "Hello,": "مرحبًا،",
        "Welcome back!": "مرحبًا بعودتك!",
        "New Chat": "محادثة جديدة",
        "Search chats": "البحث في المحادثات",
        "Search chats...": "البحث في المحادثات...",
        "CHAT HISTORY": "سجل المحادثات",
        "No chat history yet.": "لا يوجد سجل محادثات بعد.",
        "Try Plus free": "جرّب Plus مجانًا",
        "Personalization": "التخصيص",
        "Profile": "الملف الشخصي",
        "Settings": "الإعدادات",
        "Settings & Profile": "الإعدادات والملف الشخصي",
        "Settings & Account": "الإعدادات والحساب",
        "User Profile": "ملف المستخدم",
        "Preferences": "التفضيلات",
        "Save Profile": "حفظ الملف الشخصي",
        "Select Model:": "اختر النموذج:",
        "Help": "المساعدة",
        "Log out": "تسجيل الخروج",
        "Claim offer": "احصل على العرض",
        "Theme": "المظهر",
        "Language": "اللغة",
        "Default model": "النموذج الافتراضي",
        "Edit": "تعديل",
        "Save Changes": "حفظ التغييرات",
        "Name": "الاسم",
        "Email": "البريد الإلكتروني",
        "Surname": "اسم العائلة",
        "Gender": "الجنس",
        "Email notifications": "إشعارات البريد الإلكتروني",
        "Selected model": "النموذج المحدد",
        "Voice speed": "سرعة الصوت",
        "System prompt": "موجّه النظام",
        "What’s on the agenda today?": "ما الذي تود إنجازه اليوم؟",
        "Ask ChatGPT...": "اسأل ChatGPT...",
        "ChatGPT can make mistakes. Check important info.": "قد يخطئ ChatGPT. تحقق من المعلومات المهمة.",
    },
    "ru": {
        "Hello,": "Здравствуйте,",
        "Welcome back!": "С возвращением!",
        "New Chat": "Новый чат",
        "Search chats": "Поиск чатов",
        "Search chats...": "Поиск чатов...",
        "CHAT HISTORY": "ИСТОРИЯ ЧАТОВ",
        "No chat history yet.": "Истории чатов пока нет.",
        "Try Plus free": "Попробовать Plus бесплатно",
        "Personalization": "Персонализация",
        "Profile": "Профиль",
        "Settings": "Настройки",
        "Settings & Profile": "Настройки и профиль",
        "Settings & Account": "Настройки и аккаунт",
        "User Profile": "Профиль пользователя",
        "Preferences": "Параметры",
        "Save Profile": "Сохранить профиль",
        "Select Model:": "Выбрать модель:",
        "Help": "Помощь",
        "Log out": "Выйти",
        "Claim offer": "Получить предложение",
        "Theme": "Тема",
        "Language": "Язык",
        "Default model": "Модель по умолчанию",
        "Edit": "Изменить",
        "Save Changes": "Сохранить изменения",
        "Name": "Имя",
        "Email": "Электронная почта",
        "Surname": "Фамилия",
        "Gender": "Пол",
        "Email notifications": "Уведомления по электронной почте",
        "Selected model": "Выбранная модель",
        "Voice speed": "Скорость речи",
        "System prompt": "Системный промпт",
        "What’s on the agenda today?": "Чем займёмся сегодня?",
        "Ask ChatGPT...": "Спросить ChatGPT...",
        "ChatGPT can make mistakes. Check important info.": "ChatGPT может ошибаться. Проверяйте важную информацию.",
    },
}


def _tr(text: str) -> str:
    language = st.session_state.get("app_language", "en")
    return APP_TRANSLATIONS.get(language, {}).get(text, text)


if "app_theme" not in st.session_state:
    st.session_state.app_theme = "dark"
if "app_language" not in st.session_state:
    st.session_state.app_language = "en"

app_theme_token = st.session_state.get("auth_token")
if (
    app_theme_token
    and st.session_state.get("_account_me_loaded_token") != app_theme_token
):
    with st.spinner("Loading account details..."):
        account_me_result = api_get_account_me(app_theme_token)
    st.session_state._account_me_loaded_token = app_theme_token
    if account_me_result.get("success"):
        st.session_state.account_me_data = account_me_result.get("data", {})
    else:
        st.session_state.account_me_data = {}
        st.toast(
            f"Could not load account details: {account_me_result.get('error', 'Unknown error')}",
            icon="⚠️",
        )

if (
    app_theme_token
    and st.session_state.get("_app_theme_loaded_token") != app_theme_token
):
    with st.spinner("Loading saved preferences..."):
        saved_preferences, theme_error = fetch_profile_menu_data("Personalization")
    st.session_state._app_theme_loaded_token = app_theme_token
    if theme_error:
        st.toast("Could not load saved preferences.", icon="⚠️")
    else:
        st.session_state.app_language = saved_preferences.get("language") or "en"
        saved_default_model = saved_preferences.get("default_model")
        if saved_default_model in AVAILABLE_MODELS:
            st.session_state.selected_model = saved_default_model

if "app_theme" not in st.session_state:
    st.session_state.app_theme = "dark"

app_theme_light_css = """
html, body, [data-testid="stAppViewContainer"], .stApp,
div[data-st-app-view="true"], div[data-testid="stMain"],
div[data-testid="stAppViewBlockContainer"], .main {
    background: #f5f5f5 !important;
    background-color: #f5f5f5 !important;
    color: #202123 !important;
}
div[data-testid="stAppViewContainer"] > section,
div[data-testid="stMainBlockContainer"], .block-container {
    background: #f5f5f5 !important;
    background-color: #f5f5f5 !important;
}
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
section[data-testid="stSidebar"] > div {
    background: #ffffff !important;
    background-color: #ffffff !important;
    color: #202123 !important;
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
section[data-testid="stSidebar"] hr,
main hr {
    border-color: #d1d5db !important;
}
section[data-testid="stSidebar"] div.st-key-top_settings_popover [data-testid="stPopover"] > button,
section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile [data-testid="stPopover"] > button,
section[data-testid="stSidebar"] div.st-key-sidebar_bottom_profile .stButton > button,
section[data-testid="stSidebar"] div.st-key-sidebar_new_chat_top > button,
section[data-testid="stSidebar"] div[class*="st-key-open_chat_"] > button,
section[data-testid="stSidebar"] div[data-testid="stPopoverBody"] {
    background: #f3f4f6 !important;
    background-color: #f3f4f6 !important;
    border-color: #d1d5db !important;
    color: #202123 !important;
}
div[data-testid="stPopoverBody"],
div[data-testid="stDialog"],
div[role="dialog"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    box-shadow: 0 10px 25px -3px rgba(0, 0, 0, 0.12), 0 4px 10px -2px rgba(0, 0, 0, 0.06) !important;
    color: #1f2937 !important;
    padding: 6px !important;
}
div[data-testid="stPopoverBody"] *,
div[data-testid="stDialog"] *,
div[role="dialog"] * {
    color: #1f2937 !important;
}
div[data-testid="stPopoverBody"] .stButton > button {
    background: transparent !important;
    background-color: transparent !important;
    border: 1px solid transparent !important;
    color: #374151 !important;
    width: 100% !important;
    text-align: left !important;
    justify-content: flex-start !important;
    border-radius: 8px !important;
    padding: 8px 12px !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
}
div[data-testid="stPopoverBody"] .stButton > button:hover {
    background: #f3f4f6 !important;
    background-color: #f3f4f6 !important;
    border-color: #e5e7eb !important;
    color: #111827 !important;
}
div[data-testid="stPopoverBody"] div[class*="act_pop_del"] > button:hover {
    background: #fef2f2 !important;
    background-color: #fef2f2 !important;
    border-color: #fecaca !important;
    color: #ef4444 !important;
}
div[data-testid="stDialog"] .stButton > button,
div[role="dialog"] .stButton > button {
    background: #f3f4f6 !important;
    border-color: #d1d5db !important;
    color: #202123 !important;
}
div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button,
div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stPopover"] > button {
    color: #4b5563 !important;
}
div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stButton"] > button:hover,
div.cg-action-bar-row > div[data-testid="column"] > div[data-testid="stPopover"] > button:hover {
    background: rgba(0, 0, 0, 0.08) !important;
    color: #111827 !important;
}
main input, main textarea,
main div[data-baseweb="select"] > div,
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] textarea,
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background: #ffffff !important;
    color: #202123 !important;
}
div[data-testid="stChatMessage"],
div[data-testid="stChatInput"] {
    background-color: #ffffff !important;
    color: #202123 !important;
    border-color: #d1d5db !important;
}
"""

if st.session_state.get("app_theme") == "light":
    st.markdown(f"<style>{app_theme_light_css}</style>", unsafe_allow_html=True)
elif st.session_state.get("app_theme") == "system":
    st.markdown(
        f"<style>@media (prefers-color-scheme: light) {{{app_theme_light_css}}}</style>",
        unsafe_allow_html=True,
    )


def _on_personalization_dismiss():
    st.session_state.personalization_dialog_open = False
    st.session_state.edit_mode_pref = False


@st.dialog(_tr("Personalization"), on_dismiss=_on_personalization_dismiss)
def show_personalization_dialog():
    if not st.session_state.get("_personalization_loaded", False):
        with st.spinner("Fetching preferences..."):
            preferences, preference_error = fetch_profile_menu_data("Personalization")
        if preference_error:
            st.error(f"Failed to load personalization preferences: {preference_error}")
            if st.button("Close", key="personalization_dialog_close_error"):
                st.session_state.personalization_dialog_open = False
                st.rerun()
            return
        st.session_state.personalization_preferences = preferences
        st.session_state._personalization_loaded = True

    preferences = st.session_state.get("personalization_preferences", {})
    theme_options = ["dark", "light"]
    language_options = ["en", "hi", "fr", "de", "es", "pt", "ja", "zh", "ar", "ru"]
    model_options = list(AVAILABLE_MODELS)

    current_theme = st.session_state.get("app_theme", preferences.get("theme", "dark"))
    current_language = preferences.get("language", "en")
    current_model = preferences.get("default_model", "openai/gpt-4o-mini")

    for options, value in (
        (theme_options, current_theme),
        (language_options, current_language),
        (model_options, current_model),
    ):
        if value not in options:
            options.insert(0, value)

    if "edit_mode_pref" not in st.session_state:
        st.session_state.edit_mode_pref = False

    if not st.session_state.edit_mode_pref:
        st.selectbox(
            _tr("Theme"),
            theme_options,
            index=theme_options.index(current_theme),
            disabled=True,
            key="personalization_view_theme",
        )
        st.selectbox(
            _tr("Language"),
            language_options,
            index=language_options.index(current_language),
            disabled=True,
            key="personalization_view_language",
        )
        st.selectbox(
            _tr("Default model"),
            model_options,
            index=model_options.index(current_model),
            disabled=True,
            key="personalization_view_model",
        )

        c_edit, c_close = st.columns([1, 1])
        with c_edit:
            if st.button(_tr("Edit"), key="personalization_edit", use_container_width=True, type="primary"):
                st.session_state.personalization_edit_theme = current_theme
                st.session_state.personalization_edit_language = current_language
                st.session_state.personalization_edit_model = current_model
                st.session_state.edit_mode_pref = True
                st.rerun()
        with c_close:
            if st.button("Close", key="personalization_dialog_close", use_container_width=True):
                st.session_state.personalization_dialog_open = False
                st.session_state.edit_mode_pref = False
                st.rerun()
    else:
        with st.form("personalization_edit_form"):
            st.selectbox(
                _tr("Theme"),
                theme_options,
                key="personalization_edit_theme",
            )
            st.selectbox(
                _tr("Language"),
                language_options,
                key="personalization_edit_language",
            )
            st.selectbox(
                _tr("Default model"),
                model_options,
                key="personalization_edit_model",
            )
            save_preferences = st.form_submit_button(_tr("Save Changes"))
            cancel_edit = st.form_submit_button("Cancel")

        if cancel_edit:
            st.session_state.edit_mode_pref = False
            st.session_state.personalization_dialog_open = False
            st.rerun()

        if save_preferences:
            chosen_pref_theme = st.session_state.personalization_edit_theme
            updated_preferences = {
                "theme": chosen_pref_theme,
                "language": st.session_state.personalization_edit_language,
                "default_model": st.session_state.personalization_edit_model,
            }
            with st.spinner("Saving preferences..."):
                saved_preferences, save_error = patch_profile_menu_data(
                    "Personalization",
                    updated_preferences,
                )
            if save_error:
                st.error(f"Failed to update personalization preferences: {save_error}")
            else:
                st.session_state.personalization_preferences = saved_preferences
                st.session_state.active_data = saved_preferences
                st.session_state.app_theme = chosen_pref_theme
                st.session_state.app_language = saved_preferences.get("language") or "en"
                saved_default_model = saved_preferences.get("default_model")
                if saved_default_model in AVAILABLE_MODELS:
                    st.session_state.selected_model = saved_default_model
                st.session_state.edit_mode_pref = False
                st.session_state.personalization_dialog_open = False
                st.toast("Personalization updated successfully!")
                st.rerun()


st.markdown(
    """
    <style>
    div[data-testid="stDialog"],
    div[role="dialog"] {
        background: #171717 !important;
        color: #ececec !important;
        border-radius: 16px !important;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.4) !important;
    }
    div[data-testid="stDialog"] *,
    div[role="dialog"] * {
        color: #ececec;
    }
    div[data-testid="stDialog"] label,
    div[role="dialog"] label {
        font-weight: 600 !important;
    }
    div[data-testid="stDialog"] input,
    div[data-testid="stDialog"] textarea,
    div[data-testid="stDialog"] div[data-baseweb="select"] > div,
    div[role="dialog"] input,
    div[role="dialog"] textarea,
    div[role="dialog"] div[data-baseweb="select"] > div {
        background: #262629 !important;
        color: #ececec !important;
        border: 1px solid #3f3f46 !important;
        border-radius: 8px !important;
    }
    div[data-testid="stDialog"] button[kind="primary"],
    div[role="dialog"] button[kind="primary"] {
        background: #000000 !important;
        color: #ffffff !important;
        border-color: #000000 !important;
    }
    div[data-testid="stDialog"] button[kind="primary"]:hover,
    div[role="dialog"] button[kind="primary"]:hover {
        background: #2d2d2d !important;
        border-color: #2d2d2d !important;
    }
    div[data-testid="stDialog"] button[kind="secondary"],
    div[role="dialog"] button[kind="secondary"] {
        background: #262629 !important;
        color: #ececec !important;
        border: 1px solid #3f3f46 !important;
    }
    div[data-testid="stDialog"] div.st-key-profile_dialog_edit > button,
    div[data-testid="stDialog"] div.st-key-settings_dialog_edit > button,
    div[role="dialog"] div.st-key-profile_dialog_edit > button,
    div[role="dialog"] div.st-key-settings_dialog_edit > button {
        width: auto !important;
        min-width: 60px !important;
        height: 50px !important;
        padding: 0 16px !important;
        border: 1px solid #000000 !important;
        border-radius: 14px !important;
        background: #000000 !important;
        color: #ffffff !important;
        box-shadow: none !important;
    }
    div[data-testid="stDialog"] div.st-key-profile_dialog_edit > button:hover,
    div[data-testid="stDialog"] div.st-key-settings_dialog_edit > button:hover,
    div[role="dialog"] div.st-key-profile_dialog_edit > button:hover,
    div[role="dialog"] div.st-key-settings_dialog_edit > button:hover {
        background: #2d2d2d !important;
        border-color: #2d2d2d !important;
        color: #ffffff !important;
    }
    div[data-testid="stDialog"] div.st-key-profile_dialog_edit > button *,
    div[data-testid="stDialog"] div.st-key-settings_dialog_edit > button *,
    div[role="dialog"] div.st-key-profile_dialog_edit > button *,
    div[role="dialog"] div.st-key-settings_dialog_edit > button * {
        color: #ffffff !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _on_profile_dismiss():
    st.session_state.profile_dialog_open = False
    st.session_state.edit_mode_profile = False


@st.dialog("Profile", on_dismiss=_on_profile_dismiss)
def show_profile_dialog():
    if not st.session_state.get("_profile_dialog_loaded", False):
        try:
            with st.spinner("Fetching profile..."):
                profile, profile_error = fetch_profile_menu_data("Profile")
        except Exception as exc:
            st.toast(f"Could not load profile: {exc}", icon="⚠️")
            st.error("Failed to load profile data.")
            return
        if profile_error:
            st.toast(f"Could not load profile: {profile_error}", icon="⚠️")
            st.error("Failed to load profile data.")
            return
        st.session_state.profile_dialog_data = profile
        st.session_state._profile_dialog_loaded = True

    profile = st.session_state.get("profile_dialog_data", {})
    if not st.session_state.get("edit_mode_profile", False):
        st.text_input("Name", value=profile.get("name", ""), disabled=True, key="profile_view_name")
        st.text_input("Email", value=profile.get("email", ""), disabled=True, key="profile_view_email")
        st.text_input("Surname", value=profile.get("surname") or "", disabled=True, key="profile_view_surname")
        st.text_input("Gender", value=profile.get("gender") or "", disabled=True, key="profile_view_gender")

        c_edit, c_close = st.columns([1, 1])
        with c_edit:
            if st.button("Edit", key="profile_dialog_edit", type="primary", use_container_width=True):
                st.session_state.profile_edit_name = profile.get("name", "")
                st.session_state.profile_edit_surname = profile.get("surname") or ""
                st.session_state.profile_edit_gender = profile.get("gender") or ""
                st.session_state.edit_mode_profile = True
                st.rerun()
        with c_close:
            if st.button("Close", key="profile_dialog_close", use_container_width=True):
                st.session_state.profile_dialog_open = False
                st.session_state.edit_mode_profile = False
                st.rerun()
        return

    with st.form("profile_dialog_edit_form"):
        st.text_input("Name", key="profile_edit_name")
        st.text_input("Email", value=profile.get("email", ""), disabled=True, key="profile_edit_email")
        st.text_input("Surname", key="profile_edit_surname")
        st.text_input("Gender", key="profile_edit_gender")
        save_profile = st.form_submit_button("Save Changes", type="primary")
        cancel_profile = st.form_submit_button("Cancel", type="secondary")

    if cancel_profile:
        st.session_state.edit_mode_profile = False
        st.session_state.profile_dialog_open = False
        st.rerun()

    if save_profile:
        profile_payload = {
            "name": st.session_state.profile_edit_name,
            "surname": st.session_state.profile_edit_surname,
            "gender": st.session_state.profile_edit_gender,
        }
        try:
            with st.spinner("Saving profile..."):
                saved_profile, save_error = patch_profile_menu_data("Profile", profile_payload)
        except Exception as exc:
            st.toast(f"Could not save profile: {exc}", icon="⚠️")
            st.error("Failed to save profile. Please try again.")
            return
        if save_error:
            st.toast(f"Could not save profile: {save_error}", icon="⚠️")
            st.error("Failed to save profile. Please try again.")
            return

        st.session_state.profile_dialog_data = saved_profile
        st.session_state._profile_dialog_loaded = True
        account_me_data = st.session_state.get("account_me_data", {})
        account_me_data["name"] = saved_profile.get("name", "")
        account_me_data["email"] = saved_profile.get(
            "email",
            account_me_data.get("email", ""),
        )
        st.session_state.account_me_data = account_me_data
        st.session_state.edit_mode_profile = False
        st.session_state.user_full_name = " ".join(
            part for part in (
                saved_profile.get("name", ""),
                saved_profile.get("surname") or "",
            ) if part
        )
        st.session_state.user_first_name = saved_profile.get("name", "")
        st.session_state.user_surname = saved_profile.get("surname") or ""
        st.session_state.profile_dialog_open = False
        st.toast("Profile updated successfully!")
        st.rerun()


def _on_settings_dismiss():
    st.session_state.settings_dialog_open = False
    st.session_state.edit_mode_settings = False


@st.dialog("Settings", on_dismiss=_on_settings_dismiss)
def show_settings_dialog():
    if not st.session_state.get("_settings_dialog_loaded", False):
        try:
            with st.spinner("Fetching settings..."):
                settings, settings_error = fetch_profile_menu_data("Settings")
        except Exception as exc:
            st.toast(f"Could not load settings: {exc}", icon="⚠️")
            st.error("Failed to load settings data.")
            return
        if settings_error:
            st.toast(f"Could not load settings: {settings_error}", icon="⚠️")
            st.error("Failed to load settings data.")
            return
        st.session_state.settings_dialog_data = settings
        st.session_state._settings_dialog_loaded = True

    settings = st.session_state.get("settings_dialog_data", {})
    theme_options = ["dark", "light"]
    selected_theme = st.session_state.get("app_theme", settings.get("theme", "dark"))
    if selected_theme not in theme_options:
        selected_theme = "dark"

    model_options = list(AVAILABLE_MODELS)
    selected_model = settings.get("selected_model", "openai/gpt-4o-mini")
    if selected_model not in model_options:
        model_options.insert(0, selected_model)

    if not st.session_state.get("edit_mode_settings", False):
        st.toggle(
            "Email notifications",
            value=settings.get("email_notifications", True),
            disabled=True,
            key="settings_view_email_notifications",
        )
        st.selectbox(
            "Selected model",
            model_options,
            index=model_options.index(selected_model),
            disabled=True,
            key="settings_view_model",
        )
        st.selectbox(
            "Theme",
            theme_options,
            index=theme_options.index(selected_theme),
            disabled=True,
            key="settings_view_theme",
        )
        st.number_input(
            "Voice speed",
            min_value=0.5,
            max_value=4.0,
            value=float(settings.get("voice_speed", 1.0)),
            step=0.1,
            disabled=True,
            key="settings_view_voice_speed",
        )
        st.text_area(
            "System prompt",
            value=settings.get("system_prompt") or "",
            disabled=True,
            key="settings_view_system_prompt",
        )

        c_edit, c_close = st.columns([1, 1])
        with c_edit:
            if st.button("Edit", key="settings_dialog_edit", type="primary", use_container_width=True):
                st.session_state.settings_edit_email_notifications = settings.get("email_notifications", True)
                st.session_state.settings_edit_model = selected_model
                st.session_state.settings_edit_theme = selected_theme
                st.session_state.settings_edit_voice_speed = float(settings.get("voice_speed", 1.0))
                st.session_state.settings_edit_system_prompt = settings.get("system_prompt") or ""
                st.session_state.edit_mode_settings = True
                st.rerun()
        with c_close:
            if st.button("Close", key="settings_dialog_close", use_container_width=True):
                st.session_state.settings_dialog_open = False
                st.session_state.edit_mode_settings = False
                st.rerun()
        return

    with st.form("settings_dialog_edit_form"):
        st.toggle("Email notifications", key="settings_edit_email_notifications")
        st.selectbox("Selected model", model_options, key="settings_edit_model")
        st.selectbox("Theme", theme_options, key="settings_edit_theme")
        st.number_input(
            "Voice speed",
            min_value=0.5,
            max_value=4.0,
            step=0.1,
            key="settings_edit_voice_speed",
        )
        st.text_area(
            "System prompt",
            max_chars=4000,
            key="settings_edit_system_prompt",
        )
        save_settings = st.form_submit_button("Save Changes", type="primary")
        cancel_settings = st.form_submit_button("Cancel", type="secondary")

    if cancel_settings:
        st.session_state.edit_mode_settings = False
        st.session_state.settings_dialog_open = False
        st.rerun()

    if save_settings:
        chosen_theme = st.session_state.get("settings_edit_theme", "dark")
        settings_payload = {
            "email_notifications": st.session_state.settings_edit_email_notifications,
            "selected_model": st.session_state.settings_edit_model,
            "theme": chosen_theme,
            "voice_speed": st.session_state.settings_edit_voice_speed,
            "system_prompt": st.session_state.settings_edit_system_prompt,
        }
        try:
            with st.spinner("Saving settings..."):
                saved_settings, save_error = patch_profile_menu_data("Settings", settings_payload)
        except Exception as exc:
            st.toast(f"Could not save settings: {exc}", icon="⚠️")
            st.error("Failed to save settings. Please try again.")
            return
        if save_error:
            st.toast(f"Could not save settings: {save_error}", icon="⚠️")
            st.error("Failed to save settings. Please try again.")
            return

        st.session_state.settings_dialog_data = saved_settings
        st.session_state._settings_dialog_loaded = True
        st.session_state.edit_mode_settings = False
        st.session_state.app_theme = chosen_theme
        saved_model = saved_settings.get("selected_model")
        if saved_model in AVAILABLE_MODELS:
            st.session_state.selected_model = saved_model
        st.session_state.settings_dialog_open = False
        st.toast("Settings saved successfully!")
        st.rerun()



def _on_help_dismiss():
    st.session_state.help_dialog_open = False


@st.dialog("Help & FAQs", on_dismiss=_on_help_dismiss)
def show_help_dialog():
    if not st.session_state.get("_help_dialog_loaded", False):
        try:
            with st.spinner("Fetching help & documentation..."):
                help_data, help_error = fetch_profile_menu_data("Help")
        except Exception as exc:
            st.toast(f"Could not load help: {exc}", icon="??")
            st.error("Failed to load help data. Please ensure the backend is running.")
            if st.button("Close", key="help_dialog_err_close"):
                st.session_state.help_dialog_open = False
                st.rerun()
            return
        if help_error:
            st.toast(f"Could not load help: {help_error}", icon="??")
            st.error("Failed to load help data.")
            if st.button("Close", key="help_dialog_err_close2"):
                st.session_state.help_dialog_open = False
                st.rerun()
            return
        st.session_state.help_dialog_data = help_data
        st.session_state._help_dialog_loaded = True

    help_data = st.session_state.get("help_dialog_data", {})
    faqs = help_data.get("faqs", [])
    support = help_data.get("support", {})

    st.markdown(
        """
        <div style="margin-bottom: 12px;">
            <p style="color: #9ca3af; font-size: 0.88rem; margin: 0;">
                Find quick answers to common questions about NEXUS AI, security, models, and chat tools.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    search_faq = st.text_input(
        "Search FAQs",
        placeholder="?? Search help topics or questions...",
        key="help_dialog_search_input",
        label_visibility="collapsed"
    )

    filtered_faqs = faqs
    if search_faq and search_faq.strip():
        q_term = search_faq.strip().lower()
        filtered_faqs = [
            f for f in faqs
            if q_term in f.get("question", "").lower() or q_term in f.get("answer", "").lower()
        ]

    st.markdown("##### Frequently Asked Questions")

    if filtered_faqs:
        for idx, faq in enumerate(filtered_faqs):
            q_text = faq.get("question", f"Question {idx + 1}")
            a_text = faq.get("answer", "")
            with st.expander(f"❓ {q_text}", expanded=False):
                st.markdown(
                    f"<div style='color: #e5e7eb; font-size: 0.90rem; line-height: 1.6; padding: 4px 0;'>{a_text}</div>",
                    unsafe_allow_html=True
                )
    else:
        st.info("No help articles matched your search. Try different keywords.")


    st.divider()
    if st.button("Close", key="help_dialog_close", use_container_width=True):
        st.session_state.help_dialog_open = False
        st.rerun()

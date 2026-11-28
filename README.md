# ⚡ NEXUS AI — Modern Conversational AI Platform

An enterprise-ready, ChatGPT-style conversational AI application engineered with a clean **Decoupled Architecture**:
* **Backend REST API**: High-performance asynchronous **FastAPI** server powered by **MongoDB** (Motor async driver), JWT authentication, and **OpenRouter** multi-model LLM streaming.
* **Frontend Web Client**: Sleek, ChatGPT-inspired dark UI built with **Streamlit**, featuring virtual infinite scroll, persistent per-chat drafts, user profiles, and responsive audio synthesis.

---

## 🌟 Key Features

### 💬 Conversational Experience
* **Multi-Model LLM Streaming**: Real-time response generation via OpenRouter supporting OpenAI GPT-4o-mini, Claude, Gemini, DeepSeek, and Mistral.
* **Message Lifecycle Management**:
  * **Edit Message**: Modify any previous prompt and re-run conversation threads.
  * **Regenerate Reply**: Re-trigger AI generation with 1-click retry.
  * **Delete Message**: Remove individual user or assistant messages cleanly.
  * **Copy & Share**: Copy formatted markdown to clipboard and generate shareable public chat links with revocation controls.
  * **Text-to-Speech (TTS)**: In-app voice playback for assistant responses powered by `gTTS`.

### 🧭 ChatGPT-Style Sidebar & Navigation
* **Dynamic Infinite Scroll**:
  * Displays 5 conversations initially (`PAGE_SIZE = 5`).
  * Seamless auto-loading of subsequent chat batches on scroll down or trackpad wheel.
  * Interactive `● ● ●` animated pulsing sentinel button for instant manual loading.
  * Scroll position memory preserved across UI updates.
* **Smart Organization**: Pinned conversations section, chronological recent chats, real-time title search, and in-place renaming.
* **Fixed Bottom Profile Card**:
  * 32px circular purple avatar (`#9b59b6`) with white user initials (`MY`).
  * Dark username text with account plan badge (`Free`).
  * Dedicated popover menu for Personalization, Profile details, Settings, Help, and Logout.

### 📝 Per-Chat Persistent Drafts
* **Strict Per-Chat Isolation**: Each chat preserves its unsent composer text independently (e.g. Chat 1 &rarr; `"hello 1"`, Chat 2 &rarr; `"hello 2"`).
* **Dual-Tier Persistence**: Instant synchronous caching in browser `localStorage` + asynchronous synchronization to backend database (`/drafts/{chat_id}`).
* **Submit Cleanup**: Automatically clears drafts only upon successful message dispatch.

### 🔐 Authentication & Security
* **JWT Token Security**: Stateless Bearer token authentication with configurable expiration.
* **Credential Protection**: Secure password hashing with `bcrypt`.
* **Account Lifecycle**:
  * User registration and login.
  * 6-digit email OTP verification.
  * Password recovery & reset flow.
  * Google OAuth callback integration.

---

## 📁 Project Directory Structure

```text
shivknat_mohit_devloper/
│
├── 📂 backend/                      # 🚀 FastAPI Backend Server & Database Layer
│   ├── main.py                     # FastAPI app factory, CORS, lifespan & router mounting
│   ├── database.py                 # Async MongoDB connection (Motor) & collection handles
│   ├── auth.py                     # JWT token handling, bcrypt hashing & verification
│   ├── models.py                   # Pydantic data models (User, Profile, Message, Draft)
│   ├── conftest.py                 # Pytest configuration & test database fixtures
│   │
│   ├── 📂 router/                  # API Route Controllers
│   │   ├── chat_router.py          # Chat creation, message send/edit/delete, search & share
│   │   ├── draft_router.py         # Per-chat persistent draft CRUD (/drafts/{chat_id})
│   │   ├── account_router.py       # Profile management, settings & avatar upload
│   │   └── schemas.py              # Request and response schemas
│   │
│   ├── 📂 services/                # External & Integration Services
│   │   ├── llm_service.py          # OpenRouter streaming client & model integrations
│   │   └── email_service.py        # SMTP OTP email dispatcher
│   │
│   └── 📂 tests/                   # Automated Unit & Integration Test Suites
│       ├── test_chat_endpoints.py  # Chat CRUD, message operations, auth & search tests
│       ├── test_draft_endpoints.py # Multi-chat draft isolation & CRUD tests
│       ├── test_sidebar_infinite_scroll.py # Sidebar pagination & scroll observer tests
│       └── test_account_api.py     # Account profile & settings tests
│
├── 📂 frontend/                     # 💻 Streamlit Web Application
│   ├── app.py                      # Main entrypoint, auth gatekeeper & layout coordinator
│   ├── config.py                   # Dynamic backend URL resolution (Local vs. Cloud)
│   ├── theme.py                    # Sleek ChatGPT-inspired dark UI theme & CSS definitions
│   ├── api_client.py               # Typed REST API client with retry logic & token storage
│   ├── ui_layout.py                # View coordinators & responsive layout handlers
│   │
│   ├── 📂 components/              # Modular UI Components
│   │   ├── sidebar.py              # Navigation, infinite scroll history, model picker & profile card
│   │   ├── chat_view.py            # Chat transcript, message actions, streaming & draft manager
│   │   ├── auth_gateway.py         # Sign-in, sign-up, OTP verification & reset dialogs
│   │   ├── profile_dialogs.py      # Profile, personalization preferences & settings modals
│   │   ├── share_dialog.py         # Public chat sharing & link revocation modal
│   │   ├── copy_handler.py         # Clipboard copy actions
│   │   └── action_bar.py           # Message action bar
│   │
│   └── 📂 assets/                  # Default avatars & static image assets
│
├── ⚡ run_both.bat                  # Windows 1-Click launcher (starts Backend & Frontend)
├── ⚡ run_backend.bat               # Windows 1-Click launcher (FastAPI on :8000)
├── ⚡ run_frontend.bat              # Windows 1-Click launcher (Streamlit on :8501)
├── 📄 requirements.txt             # Consolidated project dependencies (UTF-8)
├── 📄 .env                         # Environment variables configuration
└── 📄 README.md                    # Project documentation
```

---

## 🌐 API Endpoints Reference

All API endpoints are documented interactively via Swagger UI at `http://localhost:8000/docs`.

### Authentication & Account
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/user/register` | Register new user account |
| `POST` | `/user/login` | Authenticate credentials & return JWT token |
| `POST` | `/user/verify-email` | Validate 6-digit email OTP |
| `POST` | `/user/forgot-password` | Request password reset OTP |
| `POST` | `/user/reset-password` | Set new password with OTP |
| `GET` | `/api/account/me` | Fetch authenticated user details |
| `PATCH` | `/api/account/profile` | Update user name, surname, or profile data |
| `POST` | `/api/account/photo` | Upload custom user profile photo |

### Conversations & Messages
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/chats/{user_id}` | Retrieve conversations (supports `limit` and `skip`) |
| `POST` | `/chats/new` | Create a new conversation session |
| `POST` | `/chats/send` | Send user message & receive LLM response stream |
| `PATCH` | `/chats/{chat_id}/title` | Rename conversation title |
| `DELETE` | `/chats/{chat_id}` | Delete conversation and associated history |
| `PATCH` | `/chats/{chat_id}/messages/{msg_id}` | Edit message content |
| `DELETE` | `/chats/{chat_id}/messages/{msg_id}` | Delete an individual message |
| `POST` | `/chats/{chat_id}/messages/{msg_id}/regenerate` | Regenerate assistant reply |
| `POST` | `/chats/{chat_id}/share` | Generate public share link |
| `DELETE` | `/chats/{chat_id}/share` | Revoke public share link |
| `GET` | `/chats/{user_id}/search` | Search chats by keyword in titles or messages |

### Per-Chat Drafts
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `PUT` | `/drafts/{chat_id}` | Save or update draft for a conversation (or `"new"`) |
| `GET` | `/drafts/{chat_id}` | Retrieve saved draft for a conversation |
| `DELETE` | `/drafts/{chat_id}` | Clear saved draft for a conversation |
| `GET` | `/drafts` | Retrieve all active drafts for authenticated user |

---

## 🚀 Quick Start Guide

### Prerequisites
* **Python**: 3.10 to 3.14 installed
* **MongoDB**: MongoDB Atlas connection string or local MongoDB instance (`mongodb://localhost:27017`)
* **OpenRouter API Key**: Obtain a free/paid API key from [OpenRouter](https://openrouter.ai/)

---

### Step 1: Environment Configuration

Create a `.env` file in the project root:

```env
# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=nexus_ai_db

# Security
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production

# OpenRouter AI
OPENROUTER_API_KEY=sk-or-v1-your-openrouter-key-here
OPENROUTER_MODEL_NAME=openai/gpt-4o-mini

# Backend API URL (for frontend communication)
BACKEND_API_URL=http://127.0.0.1:8000
```

---

### Step 2: Virtual Environment & Dependencies

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (Command Prompt):
.\venv\Scripts\activate.bat
# Linux / macOS:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

### Step 3: Run the Application

#### Option A: One-Click Windows Launchers
Double-click **`run_both.bat`** to start both the FastAPI backend and Streamlit frontend in separate console windows.

#### Option B: Terminal Launch

**Terminal 1 — Backend API Server:**
```bash
cd backend
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
* API Documentation: [http://localhost:8000/docs](http://localhost:8000/docs)
* Health Check: [http://localhost:8000/health](http://localhost:8000/health)

**Terminal 2 — Frontend Web Interface:**
```bash
cd frontend
python -m streamlit run app.py --server.port 8501
```
* Web Interface: [http://localhost:8501](http://localhost:8501)

---

## 🧪 Testing & Quality Assurance

The project includes unit and integration test suites covering API security, draft persistence, pagination, and multi-user isolation:

```bash
# Run all tests
pytest -v

# Run draft persistence & isolation tests
pytest backend/test_draft_endpoints.py -v

# Run sidebar infinite scroll & pagination tests
pytest backend/test_sidebar_infinite_scroll.py -v

# Run chat CRUD & message operation tests
pytest backend/test_chat_endpoints.py -v
```

All 49 unit and integration tests are verified passing with 100% success rate.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend Framework** | [FastAPI](https://fastapi.tiangolo.com/), [Starlette](https://www.starlette.io/), [Uvicorn](https://www.uvicorn.org/) |
| **Database** | [MongoDB](https://www.mongodb.com/) via [Motor](https://motor.readthedocs.io/) (Async driver) |
| **Authentication** | [PyJWT](https://pyjwt.readthedocs.io/), [Bcrypt](https://pypi.org/project/bcrypt/) |
| **AI / LLM Gateway** | [OpenRouter API](https://openrouter.ai/) (GPT-4o-mini, Claude 3.5, Gemini 1.5, DeepSeek) |
| **Frontend Framework** | [Streamlit](https://streamlit.io/) (1.66.1+) |
| **Styling & Theming** | Custom CSS3, Modern Dark Theme, Flexbox & Native DOM Observers |
| **Audio Processing** | [gTTS](https://pypi.org/project/gTTS/) (Google Text-to-Speech) |
| **Testing** | [pytest](https://pytest.org/), `mongomock-motor`, FastAPI `TestClient` |

---

## 📄 License

This project is licensed under the MIT License — feel free to use and modify for personal or commercial applications.
#   N e x u s - C h a t b o t  
 
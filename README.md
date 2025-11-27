SynAI — Multi‑Provider AI Panel
================================

SynAI is a small local app that queries multiple AI providers (OpenAI, Gemini, Perplexity) and shows their responses side-by-side. It also includes per-provider chat panels so you can continue a conversation with each provider.

This README explains how to set up and run SynAI on Windows (tested), macOS and Linux.

Status
------
- Frontend: a single-page React UI served from `frontend/index.html` (served by FastAPI in development).
- Backend: FastAPI app in `backend/main.py` that proxies provider requests implemented in `backend/providers.py`.

Quick overview
--------------
- Run a single command to start both the API and serve the frontend: `uvicorn backend.main:app --reload --port 8000`.
- Open http://127.0.0.1:8000/ in your browser.

Requirements
------------
- Python 3.10+ (3.11/3.12/3.13 should work) installed on your PATH.
- Git (optional, to clone the repo).

Recommended Python packages
---------------------------
- fastapi
- uvicorn[standard]
- httpx
- python-dotenv

You can install them with pip as shown below.

1) Create & activate a virtual environment
-----------------------------------------

Windows (PowerShell) — recommended (one-time setup)

1. Open PowerShell and create the venv (from project root):

# powershell
python -m venv .venv

2. (Optional) Allow local script execution for your user so activation works without the extra policy command (run once):

# powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force

3. Activate the venv in the current shell (dot-source so the current shell is modified):

# powershell
. .\.venv\Scripts\Activate.ps1
# or, if you installed the helper, simply:
venv

# Windows (cmd.exe)
python -m venv .venv
.venv\Scripts\activate.bat

# macOS / Linux (bash / zsh)
python3 -m venv .venv
source .venv/bin/activate

2) Install Python dependencies

With the venv active run:
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn[standard] httpx python-dotenv

3) Create .env with API keys

The backend providers read keys from a .env file placed next to backend/providers.py.
1. Create the .env file by copying backend/.sampleenv to backend/.env:

# Windows PowerShell
Copy-Item backend/.sampleenv backend/.env

# macOS / Linux / Windows (bash)
cp backend/.sampleenv backend/.env

2. Edit backend/.env and replace "your_api_key" placeholders with your actual keys (e.g., GEMINI_API_KEY=YOUR_GEMINI_KEY):
# Example contents of backend/.env
OPENAI_API_KEY=YOUR_OPENAI_API_KEY.
GEMINI_API_KEY=YOUR_GEMINI_KEY
PERPLEXITY_API_KEY=YOUR_PERPLEXITY_KEY

If you do not have keys, the backend will still run but provider calls will fail; for UI development you can use the mock provider or modify providers.py to return canned responses.


4) Run the app (single-step)
From the project root (same directory as backend/ and frontend/):

# Windows PowerShell / macOS / Linux
uvicorn backend.main:app --reload --port 8000

Open your browser to:
[http://127.0.0.1:8000/](http://127.0.0.1:8000/)


# Notes about serving the frontend
The backend mounts frontend static files and serves index.html at /, so you no longer need to run python -m http.server in the frontend folder.

If you prefer a separate dev server for the frontend (Vite, etc.) you can still run it — CORS is enabled for localhost:5173 in backend/main.py.


# How chat context works
The frontend keeps a local chat history per provider and sends the conversation (simple text concatenation) to the backend when you use the chat panel.

The model will only 'remember' previous messages you include in a request. Long histories count against token/context limits and cost more on provider APIs.

# Troubleshooting
If venv is not found in a new shell, reload your profile:

# PowerShell

. $PROFILE

If you get an execution policy error when reloading your profile, run the one-time policy command from above.

If the backend returns 405 for /ask, ensure the backend is mounted correctly and you are calling /ask as a POST. The app serves the SPA at / and static files under /static.

# Development tips
To avoid hitting API costs while developing the UI, implement a mock provider in backend/providers.py that returns canned responses, or temporarily return test responses from ask_* functions.

For production use consider configuring a proper hosting stack and a secrets store for API keys.
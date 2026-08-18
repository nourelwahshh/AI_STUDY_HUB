# AI Study Hub

Full Django (MVT) + PostgreSQL web app: authentication, dashboard, study planner, notes,
resources, and an AI assistant. No DRF, no other backend frameworks.

## Apps

| App           | Responsibility |
|---------------|----------------|
| `core`        | Shared `ActivityLog` model used by the dashboard's "Recent Activity" |
| `accounts`    | Register, Login, Logout, Profile, Change Password, Password Reset, Email Verification |
| `dashboard`   | Stats cards, upcoming tasks, recent activity, Chart.js charts |
| `planner`     | Study Planner — Task CRUD, priority, due date, complete/incomplete, filtering, pagination |
| `notes`       | Notes CRUD, Categories (FK), Tags (M2M), server search + JS live search, pagination |
| `resources`   | Resource CRUD (title, description, link, type), search + filter, pagination |
| `ai_assistant`| AI feature (mandatory) — Note summarization + AI chat assistant, powered by Google Gemini |

Shared UI lives in `templates/base.html`, `templates/partials/` (navbar, sidebar, pagination, messages),
and `static/` (Bootstrap-based responsive layout + dark mode toggle).

## Setup

1. Create a PostgreSQL database, e.g.:
   ```sql
   CREATE DATABASE ai_study_hub;
   ```
2. Copy the env file and fill in your own values:
   ```bash
   cp .env.example .env
   ```
   For the AI Assistant feature, get a **free** Gemini API key at
   [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) and set it as `AI_API_KEY`.
3. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
5. Create an admin user:
   ```bash
   python manage.py createsuperuser
   ```
6. Run the server:
   ```bash
   python manage.py runserver
   ```
7. Visit `http://127.0.0.1:8000/accounts/register/` to create an account.

## AI Feature

Provider: **Google Gemini** (`gemini-2.5-flash` by default, configurable via `AI_MODEL_NAME`),
called directly over its REST API with `requests` — no extra SDK.

- **Summarize Notes** (`/ai/summarize/`) — turns any note's content into a short bullet-point
  summary. Stored in `ai_assistant.NoteSummary` (1:1 with `notes.Note`); regenerating overwrites
  the previous summary.
- **Chat Assistant** (`/ai/chat/`) — a general study chat assistant. Each conversation
  (`ai_assistant.ChatConversation`) holds an ordered list of `ai_assistant.ChatMessage`
  (user/assistant), sent back to Gemini as conversation history on each new message.

Every AI action is logged to the shared `ActivityLog` (`action="ai_used"`) so it shows up in
the dashboard's "Recent Activity" feed.

## Database Design

- `User` (Django built-in) — 1:1 → `Profile`
- `User` — 1:N → `Task`
- `User` — 1:N → `Category` — 1:N → `Note`
- `Note` — M:N → `Tag`
- `Note` — 1:1 → `NoteSummary` (AI-generated)
- `User` — 1:N → `Resource`
- `User` — 1:N → `ChatConversation` — 1:N → `ChatMessage`
- `User` — 1:N → `ActivityLog`

10 tables in total (incl. built-in `User`), satisfying the 8–10 table requirement with proper
1:N, 1:1, and M:N relationships. Generate the ERD image with `django-extensions` + `graphviz`
(`python manage.py graph_models -a -o docs/ERD.png`) or draw.io before submission — this repo
doesn't include a rendered ERD file yet.

## Tech

Django 5, PostgreSQL, Bootstrap 5, Chart.js, vanilla JS (dark mode + live search),
django-widget-tweaks, Google Gemini API (AI Assistant).

# Placement Portal (Flask + Vue) - Setup and Run Guide

## Overview

This project is a full-stack placement portal with a Flask backend (REST API + static frontend serving), Celery async tasks, and a Vue.js frontend (no build tool required; plain script includes). It includes roles: admin, company, student.

## Repository structure

- `backend/`
  - `app.py`: Flask app factory, routes, scheduler, and DB init
  - `run.py`: run helper with dependency check
  - `celery_app.py`: Celery configuration
  - `config.py`: environment config, DB/Redis settings
  - `routes/`, `models/`, `tasks.py`, `jobs.py`, etc.
- `frontend/`
  - `index.html`: entry point
  - `components/`: Vue components
  - `src/app.js`: Vue app bootstrap
- `requirements.txt`: Python requirements
- `run_celery.sh`/`run_celery.bat`: Celery worker start scripts

## Prerequisites

1. **Python** 3.9+ installed. Verify:
   - `python --version`
   - `pip --version`
2. **Redis** server running locally (default at `redis://localhost:6379/0`).
   - Install from https://redis.io/download or your package manager.
   - Start: `redis-server` (or use service manager).
3. (Optional) **Virtual environment** recommended:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate # Windows
   source .venv/bin/activate # macOS/Linux
   ```

## Install dependencies

From the project root:

```bash
pip install -r requirements.txt
```

If you prefer, use the built-in check script:

```bash
python backend/run.py
```

It detects missing pip packages and installs from `requirements.txt`.

## Configuration

Environment variables are loaded from `python-dotenv` (`.env` file) and have sane defaults in `backend/config.py`.

Recommended `.env` keys:

- `SECRET_KEY`
- `JWT_SECRET_KEY`
- `DATABASE_URL` (default: `sqlite:///placement_portal.db`)
- `REDIS_URL` (default: `redis://localhost:6379/0`)
- `CELERY_BROKER_URL` (same as Redis)
- `CELERY_RESULT_BACKEND` (same as Redis)
- `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`
- `GOOGLE_CHAT_WEBHOOK_URL` (optional)

## Database

Default uses SQLite file `placement_portal.db` in backend working directory. The app auto-creates tables and default admin user at startup:

- Email: `admin@placementportal.com`
- Password: `Admin@123`

## Running the backend server

From project root, run:

```bash
cd backend
python run.py
```

Or directly:

```bash
python backend/run.py
```

Then open:

- `http://localhost:5000/`

The app serves `frontend/index.html` via `/` and Vue JS files through `/js/*` routes (from `backend/app.py`).

## Running Celery worker

Start a dedicated Celery worker in a separate terminal.

Windows:

```bash
run_celery.bat
```

macOS/Linux:

```bash
bash run_celery.sh
```

Or manual:

```bash
cd backend
celery -A app.celery worker --loglevel=info
```

## Default accounts

- Admin: `admin@placementportal.com` / `Admin@123`

Create company/student accounts via the UI (`Register` page).

## Key URLs

- App front page: `http://localhost:5000/`
- API base: `http://localhost:5000/api`
- Manual reminder triggers (for testing):
  - `POST http://localhost:5000/trigger-daily-reminders`
  - `POST http://localhost:5000/trigger-monthly-report`

## Notes

- Ensure Redis is running before starting Celery and backend.
- If using a different host/port for backend, update `frontend/src/app.js` `API_BASE_URL` accordingly.
- Production:
  - Replace secret keys in env vars.
  - Use PostgreSQL/MySQL and proper migrations.
  - Use a WSGI server (Gunicorn/Uvicorn) and reverse proxy (Nginx).

## Debugging

- Check console output for startup/injection errors.
- For database path issues, set `DATABASE_URL` explicitly: `sqlite:///C:/path/to/placement_portal.db`.
- If Celery can't connect, verify `REDIS_URL`/`CELERY_BROKER_URL`.

## Quickstart summary

1. `python -m venv .venv` + activate
2. `pip install -r requirements.txt`
3. Start Redis
4. `python backend/run.py`
5. `run_celery.bat` / `run_celery.sh`
6. Open `http://localhost:5000/`

---

Happy placement testing! 🎉
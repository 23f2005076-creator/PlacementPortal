@echo off
REM Change to project root directory (where this script is located)
cd /d "%~dp0backend"

echo Starting Celery Worker...
celery -A app.celery worker --loglevel=info --pool=solo

#!/bin/bash
# Change to project root (directory of this script), then into backend
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/backend"

echo "Starting Celery Worker..."
celery -A app.celery worker --loglevel=info

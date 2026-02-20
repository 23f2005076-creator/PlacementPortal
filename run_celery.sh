#!/bin/bash
echo "Starting Celery Worker..."
celery -A app.celery worker --loglevel=info

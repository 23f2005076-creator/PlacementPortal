"""
Celery Configuration for Async Tasks
"""
from celery import Celery
from config import Config

def make_celery(app):
    """Create Celery instance"""
    celery = Celery(
        app.import_name,
        backend=Config.CELERY_RESULT_BACKEND,
        broker=Config.CELERY_BROKER_URL
    )
    
    celery.conf.update(
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        timezone='UTC',
        enable_utc=True,
    )
    
    class ContextTask(celery.Task):
        """Make celery tasks work with Flask app context"""
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    
    celery.Task = ContextTask
    return celery

# Create celery instance (will be initialized in app.py)
celery = None

def init_celery(app):
    """Initialize celery with app"""
    global celery
    celery = make_celery(app)
    return celery

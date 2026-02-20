"""
Celery Tasks
"""
from models.models import User, Application
from cache import set_cache
from datetime import datetime
import csv
import io

def create_export_task(celery_app):
    """Create export task and register with Celery"""
    @celery_app.task(name='export_applications_csv')
    def export_applications_csv(student_id):
        """Export student applications as CSV"""
        from app import create_app
        app = create_app()

        with app.app_context():
            student = User.query.get(student_id)
            if not student or student.role != 'student':
                return None

            applications = Application.query.filter_by(student_id=student_id).all()

            output = io.StringIO()
            writer = csv.writer(output)

            writer.writerow(['Student ID', 'Company Name', 'Drive Title', 'Application Status', 'Applied Date', 'Updated Date'])

            for app in applications:
                writer.writerow([
                    student.student_id or '',
                    app.placement_drive.company_user.company_name if app.placement_drive and app.placement_drive.company_user else '',
                    app.placement_drive.title if app.placement_drive else '',
                    app.status,
                    app.applied_at.strftime('%Y-%m-%d %H:%M:%S') if app.applied_at else '',
                    app.updated_at.strftime('%Y-%m-%d %H:%M:%S') if app.updated_at else ''
                ])

            csv_content = output.getvalue()
            output.close()

            cache_key = f"csv_export_{student_id}_{datetime.utcnow().timestamp()}"
            set_cache(cache_key, csv_content, timeout=3600)

            return cache_key

    return export_applications_csv

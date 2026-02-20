"""
Scheduled Jobs and Async Tasks
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timedelta
from models.models import User, PlacementDrive, Application
from cache import clear_pattern
import csv
import io
import requests
from config import Config
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def init_scheduler(app):
    """Initialize APScheduler for scheduled jobs"""
    scheduler = BackgroundScheduler(timezone='Asia/Kolkata')  # Use your timezone, e.g. 'Asia/Kolkata' for IST
    
    # Daily reminder job - runs at 12:25 AM every day
    scheduler.add_job(
        func=lambda: send_daily_reminders(app),
        trigger=CronTrigger(hour=0, minute=25),
        id='daily_reminders',
        name='Send daily reminders to students',
        replace_existing=True
    )
    
    # Monthly report job - runs on 1st of every month at 8 AM
    scheduler.add_job(
        func=lambda: send_monthly_report(app),
        trigger=CronTrigger(day=1, hour=8, minute=0),
        id='monthly_report',
        name='Send monthly activity report to admin',
        replace_existing=True
    )
    
    scheduler.start()
    return scheduler

def send_daily_reminders(app):
    """Send daily reminders to students about upcoming deadlines"""
    print("[DEBUG] send_daily_reminders called")
    with app.app_context():
        tomorrow = datetime.utcnow() + timedelta(days=1)
        upcoming_deadlines = PlacementDrive.query.filter(
            PlacementDrive.application_deadline <= tomorrow,
            PlacementDrive.application_deadline >= datetime.utcnow(),
            PlacementDrive.is_approved == True,
            PlacementDrive.is_active == True
        ).all()
        print(f"[DEBUG] Found {len(upcoming_deadlines)} upcoming deadlines")
        
        students = User.query.filter_by(role='student', is_active=True, is_blacklisted=False).all()
        print(f"[DEBUG] Found {len(students)} active students")
        
        for student in students:
            # Get drives student hasn't applied to
            applied_drive_ids = [app.placement_drive_id for app in student.applications]
            eligible_drives = [drive for drive in upcoming_deadlines 
                             if drive.id not in applied_drive_ids and check_eligibility(student, drive)]
            print(f"[DEBUG] Student {student.email} eligible drives: {len(eligible_drives)}")
            if eligible_drives:
                message = f"Reminder: You have {len(eligible_drives)} placement drive(s) with upcoming deadlines:\n\n"
                for drive in eligible_drives:
                    deadline = drive.application_deadline.strftime('%Y-%m-%d %H:%M')
                    message += f"- {drive.title} ({drive.company_user.company_name if drive.company_user else 'Unknown'}) - Deadline: {deadline}\n"
                
                # Send via Google Chat webhook if configured
                if Config.GOOGLE_CHAT_WEBHOOK_URL:
                    try:
                        requests.post(Config.GOOGLE_CHAT_WEBHOOK_URL, json={'text': message})
                    except Exception as e:
                        print(f"Failed to send Google Chat reminder: {e}")
                
                # Send via email if configured
                if Config.MAIL_USERNAME and Config.MAIL_PASSWORD:
                    try:
                        send_email(student.email, "Placement Drive Reminder", message)
                        print(f"[DEBUG] Sent reminder email to {student.email}")
                    except Exception as e:
                        print(f"Failed to send email reminder: {e}")

def send_monthly_report(app):
    """Generate and send monthly activity report to admin"""
    with app.app_context():
        # Get last month's data
        now = datetime.utcnow()
        first_day_last_month = datetime(now.year, now.month - 1, 1) if now.month > 1 else datetime(now.year - 1, 12, 1)
        first_day_this_month = datetime(now.year, now.month, 1)
        
        drives_conducted = PlacementDrive.query.filter(
            PlacementDrive.drive_date >= first_day_last_month,
            PlacementDrive.drive_date < first_day_this_month,
            PlacementDrive.is_approved == True
        ).count()
        
        applications = Application.query.filter(
            Application.applied_at >= first_day_last_month,
            Application.applied_at < first_day_this_month
        ).all()
        
        students_applied = len(set(app.student_id for app in applications))
        students_selected = len([app for app in applications if app.status == 'selected'])
        
        # Generate HTML report
        html_report = generate_html_report(drives_conducted, students_applied, students_selected, first_day_last_month)
        
        # Send to admin
        admin = User.query.filter_by(role='admin', is_active=True).first()
        if admin and Config.MAIL_USERNAME and Config.MAIL_PASSWORD:
            try:
                send_email(admin.email, "Monthly Placement Activity Report", html_report, html=True)
            except Exception as e:
                print(f"Failed to send monthly report: {e}")

def generate_html_report(drives, students_applied, students_selected, month):
    """Generate HTML report"""
    month_name = month.strftime('%B %Y')
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ color: #333; }}
            .stat {{ background: #f4f4f4; padding: 15px; margin: 10px 0; border-radius: 5px; }}
            .stat-label {{ font-weight: bold; color: #666; }}
            .stat-value {{ font-size: 24px; color: #2196F3; margin-top: 5px; }}
        </style>
    </head>
    <body>
        <h1>Monthly Placement Activity Report - {month_name}</h1>
        <div class="stat">
            <div class="stat-label">Placement Drives Conducted</div>
            <div class="stat-value">{drives}</div>
        </div>
        <div class="stat">
            <div class="stat-label">Students Applied</div>
            <div class="stat-value">{students_applied}</div>
        </div>
        <div class="stat">
            <div class="stat-label">Students Selected</div>
            <div class="stat-value">{students_selected}</div>
        </div>
    </body>
    </html>
    """
    return html

def send_email(to_email, subject, body, html=False):
    """Send email"""
    if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
        return
    
    msg = MIMEMultipart('alternative' if html else 'related')
    msg['From'] = Config.MAIL_USERNAME
    msg['To'] = to_email
    msg['Subject'] = subject
    
    if html:
        msg.attach(MIMEText(body, 'html'))
    else:
        msg.attach(MIMEText(body, 'plain'))
    
    server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT)
    server.starttls()
    server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
    server.send_message(msg)
    server.quit()

def export_applications_csv_task(student_id):
    """Export student applications as CSV (Celery task wrapper)"""
    from app import create_app
    app = create_app()
    
    with app.app_context():
        student = User.query.get(student_id)
        if not student or student.role != 'student':
            return None
        
        applications = Application.query.filter_by(student_id=student_id).all()
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Student ID', 'Company Name', 'Drive Title', 'Application Status', 'Applied Date', 'Updated Date'])
        
        # Write data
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
        
        # Store in cache temporarily (or save to file)
        cache_key = f"csv_export_{student_id}_{datetime.utcnow().timestamp()}"
        from backend.cache import set_cache
        set_cache(cache_key, csv_content, timeout=3600)  # 1 hour
        
        return cache_key

# Create Celery task
def get_celery_app():
    """Get celery app instance"""
    from app import create_app
    app = create_app()
    return app.celery

# Define task after celery is initialized
def create_export_task(celery_app):
    """Create the export task"""
    @celery_app.task(name='export_applications_csv')
    def export_applications_csv(student_id):
        return export_applications_csv_task(student_id)
    return export_applications_csv

def _run_export_sync(student_id):
    """Run CSV export synchronously (fallback when Celery unavailable)"""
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
    return output.getvalue()

def check_eligibility(student, drive):
    """Check if student meets drive eligibility criteria"""
    criteria = drive.get_eligibility()
    if not criteria:
        return True
    
    if 'min_cgpa' in criteria and student.cgpa:
        if student.cgpa < criteria['min_cgpa']:
            return False
    
    if 'course' in criteria and student.course:
        if criteria['course'].lower() not in student.course.lower():
            return False
    
    if 'year' in criteria and student.year:
        if student.year != criteria['year']:
            return False
    
    return True

"""
Placement Portal - Main Application Entry Point
"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models.models import db
from routes.routes import register_routes
from jobs import init_scheduler
from celery_app import make_celery
import os

# Path to frontend folder
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), 'frontend')

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    jwt = JWTManager(app)
    
    # Initialize Celery
    celery = make_celery(app)
    app.celery = celery
    
    # Register Celery tasks
    from tasks import create_export_task
    create_export_task(celery)
    
    # Register routes
    register_routes(app)
    
    # Serve frontend
    @app.route('/')
    def serve_frontend():
        return send_from_directory(os.path.join(os.path.dirname(__file__), '..', 'frontend'), 'index.html')
    
    @app.route('/js/<path:path>')
    def serve_js(path):
        # Try src first, then components
        src_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'src')
        components_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'components')
        if os.path.exists(os.path.join(src_dir, path)):
            return send_from_directory(src_dir, path)
        elif os.path.exists(os.path.join(components_dir, path)):
            return send_from_directory(components_dir, path)
        else:
            return jsonify({'error': 'File not found'}), 404

    # TEMPORARY: Route to trigger daily reminders manually
    from jobs import send_daily_reminders
    @app.route('/trigger-daily-reminders', methods=['POST', 'GET'])
    def trigger_daily_reminders():
        try:
            send_daily_reminders(app)
            return jsonify({'message': 'Daily reminders triggered successfully.'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # TEMPORARY: Route to trigger monthly report manually
    from jobs import send_monthly_report
    @app.route('/trigger-monthly-report', methods=['POST', 'GET'])
    def trigger_monthly_report():
        try:
            send_monthly_report(app)
            return jsonify({'message': 'Monthly report triggered successfully.'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    # Initialize scheduler for scheduled jobs
    init_scheduler(app)
    
    # Create database tables and run migrations
    with app.app_context():
        db.create_all()
        # Add new company profile columns if they don't exist (migration)
        try:
            from sqlalchemy import text
            for col, ctype in [
                ('hr_contact_name', 'VARCHAR(100)'),
                ('hr_contact_phone', 'VARCHAR(20)'),
                ('hr_contact_email', 'VARCHAR(120)'),
                ('industry', 'VARCHAR(100)'),
                ('company_size', 'VARCHAR(50)')
            ]:
                try:
                    with db.engine.connect() as conn:
                        conn.execute(text(f"ALTER TABLE users ADD COLUMN {col} {ctype}"))
                        conn.commit()
                except Exception:
                    pass  # Column may already exist
        except Exception:
            pass
        # Create default admin user
        from models.models import User
        admin = User.query.filter_by(email='admin@placementportal.com', role='admin').first()
        if not admin:
            admin = User(
                email='admin@placementportal.com',
                password_hash=User.hash_password('Admin@123'),
                role='admin',
                is_active=True,
                name='System Admin'
            )
            db.session.add(admin)
            db.session.commit()
            print("Default admin created: admin@placementportal.com / Admin@123")
    
    return app

# Create app at module level so celery -A app.celery worker can find it
app = create_app()
celery = app.celery

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

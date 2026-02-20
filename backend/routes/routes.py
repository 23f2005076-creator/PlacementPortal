"""
API Routes
"""
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models.models import db, User, PlacementDrive, Application
from routes.auth import admin_required, company_required, student_required, get_current_user
from cache import get_cache, set_cache, delete_cache, clear_pattern, cached
from jobs import check_eligibility, send_email
from datetime import datetime
import os
from werkzeug.utils import secure_filename
import io
from offer_letter import generate_offer_letter

api_bp = Blueprint('api', __name__, url_prefix='/api')

# File upload configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, 'resumes'), exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ==================== Authentication Routes ====================

@api_bp.route('/register', methods=['POST'])
def register():
    """Register new user (Student or Company)"""
    data = request.get_json()
    
    # Validation
    required_fields = ['email', 'password', 'name', 'role']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if data['role'] not in ['student', 'company']:
        return jsonify({'error': 'Invalid role'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 400
    
    # Create user
    user = User(
        email=data['email'],
        password_hash=User.hash_password(data['password']),
        name=data['name'],
        role=data['role'],
        is_active=True
    )
    
    # Role-specific fields (Company Profile)
    if data['role'] == 'company':
        user.company_name = data.get('company_name', '')
        user.company_address = data.get('company_address', '')
        user.company_website = data.get('company_website', '')
        user.company_description = data.get('company_description', '')
        user.hr_contact_name = data.get('hr_contact_name', data.get('name', ''))
        user.hr_contact_phone = data.get('hr_contact_phone', '')
        user.hr_contact_email = data.get('hr_contact_email', data.get('email', ''))
        user.industry = data.get('industry', '')
        user.company_size = data.get('company_size', '')
        user.is_approved = False  # Requires admin approval
    
    elif data['role'] == 'student':
        user.student_id = data.get('student_id', '')
        user.phone = data.get('phone', '')
        user.course = data.get('course', '')
        user.year = data.get('year', '')
        user.cgpa = data.get('cgpa')
    
    try:
        db.session.add(user)
        db.session.commit()
        
        # Clear cache
        clear_pattern('dashboard:*')
        
        return jsonify({
            'message': 'Registration successful. Please wait for approval.' if data['role'] == 'company' else 'Registration successful.',
            'user': user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    if not user.is_active:
        return jsonify({'error': 'Account is inactive'}), 403
    
    if user.is_blacklisted:
        return jsonify({'error': 'Account is blacklisted'}), 403
    
    if user.role == 'company' and not user.is_approved:
        return jsonify({'error': 'Company registration pending approval'}), 403
    
    # Create access token
    access_token = create_access_token(identity=user.id, additional_claims={'role': user.role})
    
    return jsonify({
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

@api_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user.to_dict()), 200

@api_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    # Update allowed fields
    if 'name' in data:
        user.name = data['name']
    if 'phone' in data and user.role == 'student':
        user.phone = data['phone']
    if 'course' in data and user.role == 'student':
        user.course = data['course']
    if 'year' in data and user.role == 'student':
        user.year = data['year']
    if 'cgpa' in data and user.role == 'student':
        user.cgpa = data['cgpa']
    if 'company_name' in data and user.role == 'company':
        user.company_name = data['company_name']
    if 'company_address' in data and user.role == 'company':
        user.company_address = data['company_address']
    if 'company_website' in data and user.role == 'company':
        user.company_website = data['company_website']
    if 'company_description' in data and user.role == 'company':
        user.company_description = data['company_description']
    if 'hr_contact_name' in data and user.role == 'company':
        user.hr_contact_name = data['hr_contact_name']
    if 'hr_contact_phone' in data and user.role == 'company':
        user.hr_contact_phone = data['hr_contact_phone']
    if 'hr_contact_email' in data and user.role == 'company':
        user.hr_contact_email = data['hr_contact_email']
    if 'industry' in data and user.role == 'company':
        user.industry = data['industry']
    if 'company_size' in data and user.role == 'company':
        user.company_size = data['company_size']
    
    try:
        db.session.commit()
        clear_pattern(f'user:{user_id}*')
        return jsonify({'message': 'Profile updated', 'user': user.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ==================== Admin Routes ====================

@api_bp.route('/admin/dashboard', methods=['GET'])
@admin_required
def admin_dashboard(current_user):
    """Admin dashboard statistics"""
    cache_key = 'dashboard:admin'
    cached_data = get_cache(cache_key)
    if cached_data:
        return jsonify(cached_data), 200
    
    stats = {
        'total_students': User.query.filter_by(role='student').count(),
        'total_companies': User.query.filter_by(role='company').count(),
        'total_drives': PlacementDrive.query.count(),
        'pending_company_approvals': User.query.filter_by(role='company', is_approved=False).count(),
        'pending_drive_approvals': PlacementDrive.query.filter_by(is_approved=False).count(),
        'total_applications': Application.query.count()
    }
    
    set_cache(cache_key, stats, timeout=300)
    return jsonify(stats), 200

@api_bp.route('/admin/companies', methods=['GET'])
@admin_required
def get_companies(current_user):
    """Get all companies with optional search"""
    search = request.args.get('search', '')
    query = User.query.filter_by(role='company')
    
    if search:
        query = query.filter(
            db.or_(
                User.company_name.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                User.name.ilike(f'%{search}%')
            )
        )
    
    companies = query.all()
    return jsonify([c.to_dict() for c in companies]), 200

@api_bp.route('/admin/companies/<int:company_id>/approve', methods=['POST'])
@admin_required
def approve_company(current_user, company_id):
    """Approve company registration"""
    company = User.query.get(company_id)
    if not company or company.role != 'company':
        return jsonify({'error': 'Company not found'}), 404
    
    company.is_approved = True
    try:
        db.session.commit()
        clear_pattern('dashboard:*')
        clear_pattern(f'user:{company_id}*')
        return jsonify({'message': 'Company approved', 'company': company.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/admin/companies/<int:company_id>/reject', methods=['POST'])
@admin_required
def reject_company(current_user, company_id):
    """Reject company registration"""
    company = User.query.get(company_id)
    if not company or company.role != 'company':
        return jsonify({'error': 'Company not found'}), 404
    
    company.is_approved = False
    try:
        db.session.commit()
        clear_pattern('dashboard:*')
        return jsonify({'message': 'Company rejected'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/admin/drives', methods=['GET'])
@admin_required
def get_all_drives(current_user):
    """Get all placement drives"""
    drives = PlacementDrive.query.all()
    return jsonify([d.to_dict() for d in drives]), 200

@api_bp.route('/admin/drives/<int:drive_id>/approve', methods=['POST'])
@admin_required
def approve_drive(current_user, drive_id):
    """Approve placement drive"""
    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({'error': 'Drive not found'}), 404
    
    drive.is_approved = True
    try:
        db.session.commit()
        clear_pattern('dashboard:*')
        clear_pattern('drives:*')
        return jsonify({'message': 'Drive approved', 'drive': drive.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/admin/drives/<int:drive_id>/reject', methods=['POST'])
@admin_required
def reject_drive(current_user, drive_id):
    """Reject placement drive"""
    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({'error': 'Drive not found'}), 404
    
    drive.is_approved = False
    try:
        db.session.commit()
        clear_pattern('dashboard:*')
        clear_pattern('drives:*')
        return jsonify({'message': 'Drive rejected'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/admin/applications', methods=['GET'])
@admin_required
def get_all_applications(current_user):
    """Get all student applications"""
    applications = Application.query.all()
    return jsonify([a.to_dict() for a in applications]), 200

@api_bp.route('/admin/students', methods=['GET'])
@admin_required
def get_students(current_user):
    """Get all students with optional search"""
    search = request.args.get('search', '')
    query = User.query.filter_by(role='student')
    
    if search:
        query = query.filter(
            db.or_(
                User.name.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                db.and_(User.student_id.isnot(None), User.student_id.ilike(f'%{search}%'))
            )
        )
    
    students = query.all()
    return jsonify([s.to_dict() for s in students]), 200

@api_bp.route('/admin/users/<int:user_id>/blacklist', methods=['POST'])
@admin_required
def blacklist_user(current_user, user_id):
    """Blacklist or deactivate user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    if data.get('blacklist'):
        user.is_blacklisted = True
        user.is_active = False
    else:
        user.is_active = False
    
    try:
        db.session.commit()
        clear_pattern('dashboard:*')
        clear_pattern(f'user:{user_id}*')
        return jsonify({'message': 'User blacklisted/deactivated', 'user': user.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ==================== Company Routes ====================

@api_bp.route('/company/dashboard', methods=['GET'])
@company_required
def company_dashboard(current_user):
    """Company dashboard"""
    cache_key = f'dashboard:company:{current_user.id}'
    cached_data = get_cache(cache_key)
    if cached_data:
        return jsonify(cached_data), 200
    
    drives = PlacementDrive.query.filter_by(company_id=current_user.id).all()
    
    stats = {
        'company': current_user.to_dict(),
        'total_drives': len(drives),
        'approved_drives': len([d for d in drives if d.is_approved]),
        'total_applications': Application.query.join(PlacementDrive).filter(
            PlacementDrive.company_id == current_user.id
        ).count(),
        'drives': [d.to_dict() for d in drives]
    }
    
    set_cache(cache_key, stats, timeout=300)
    return jsonify(stats), 200

@api_bp.route('/company/drives', methods=['POST'])
@company_required
def create_drive(current_user):
    """Create new placement drive"""
    data = request.get_json()
    
    required_fields = ['title', 'application_deadline', 'drive_date']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        drive = PlacementDrive(
            company_id=current_user.id,
            title=data['title'],
            description=data.get('description', ''),
            location=data.get('location', ''),
            package_offered=data.get('package_offered', ''),
            application_deadline=datetime.fromisoformat(data['application_deadline'].replace('Z', '+00:00')),
            drive_date=datetime.fromisoformat(data['drive_date'].replace('Z', '+00:00')),
            is_approved=False  # Requires admin approval
        )
        
        if 'eligibility_criteria' in data:
            drive.set_eligibility(data['eligibility_criteria'])
        
        db.session.add(drive)
        db.session.commit()
        
        clear_pattern('dashboard:*')
        clear_pattern('drives:*')
        
        return jsonify({'message': 'Drive created. Pending approval.', 'drive': drive.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/company/drives/<int:drive_id>/applications', methods=['GET'])
@company_required
def get_drive_applications(current_user, drive_id):
    """Get applications for a specific drive"""
    drive = PlacementDrive.query.get(drive_id)
    if not drive or drive.company_id != current_user.id:
        return jsonify({'error': 'Drive not found'}), 404
    
    applications = Application.query.filter_by(placement_drive_id=drive_id).all()
    return jsonify([a.to_dict() for a in applications]), 200

@api_bp.route('/company/applications/<int:app_id>/update', methods=['PUT'])
@company_required
def update_application_status(current_user, app_id):
    """Update application status (shortlist, reject, select)"""
    application = Application.query.get(app_id)
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    drive = PlacementDrive.query.get(application.placement_drive_id)
    if not drive or drive.company_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    if 'status' in data:
        if data['status'] not in ['pending', 'shortlisted', 'rejected', 'selected']:
            return jsonify({'error': 'Invalid status'}), 400
        application.status = data['status']
    
    if 'notes' in data:
        application.notes = data['notes']
    
    try:
        db.session.commit()
        clear_pattern('applications:*')
        return jsonify({'message': 'Application updated', 'application': application.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ==================== Student Routes ====================

@api_bp.route('/student/dashboard', methods=['GET'])
@student_required
def student_dashboard(current_user):
    """Student dashboard"""
    cache_key = f'dashboard:student:{current_user.id}'
    cached_data = get_cache(cache_key)
    if cached_data:
        return jsonify(cached_data), 200
    
    # Get approved drives
    approved_drives = PlacementDrive.query.filter_by(is_approved=True, is_active=True).all()
    
    # Filter eligible drives
    eligible_drives = [d for d in approved_drives if check_eligibility(current_user, d)]
    
    # Get student's applications
    applications = Application.query.filter_by(student_id=current_user.id).all()
    applied_drive_ids = [app.placement_drive_id for app in applications]
    
    stats = {
        'student': current_user.to_dict(),
        'total_available_drives': len(eligible_drives),
        'total_applications': len(applications),
        'pending_applications': len([a for a in applications if a.status == 'pending']),
        'shortlisted_applications': len([a for a in applications if a.status == 'shortlisted']),
        'selected_applications': len([a for a in applications if a.status == 'selected']),
        'drives': [d.to_dict() for d in eligible_drives if d.id not in applied_drive_ids],
        'applications': [a.to_dict() for a in applications]
    }
    
    set_cache(cache_key, stats, timeout=300)
    return jsonify(stats), 200

@api_bp.route('/student/drives', methods=['GET'])
@student_required
def get_available_drives(current_user):
    """Get available placement drives with search and filtering"""
    search = request.args.get('search', '')
    query = PlacementDrive.query.filter_by(is_approved=True, is_active=True)
    
    if search:
        query = query.filter(
            db.or_(
                PlacementDrive.title.ilike(f'%{search}%'),
                PlacementDrive.description.ilike(f'%{search}%')
            )
        )
    
    drives = query.all()
    
    # Filter eligible drives
    eligible_drives = [d for d in drives if check_eligibility(current_user, d)]
    
    # Exclude already applied drives
    applied_drive_ids = [app.placement_drive_id for app in current_user.applications]
    available_drives = [d for d in eligible_drives if d.id not in applied_drive_ids]
    
    return jsonify([d.to_dict() for d in available_drives]), 200

@api_bp.route('/student/drives/<int:drive_id>/apply', methods=['POST'])
@student_required
def apply_to_drive(current_user, drive_id):
    """Apply to a placement drive"""
    drive = PlacementDrive.query.get(drive_id)
    if not drive or not drive.is_approved or not drive.is_active:
        return jsonify({'error': 'Drive not available'}), 404
    
    # Check if already applied
    existing = Application.query.filter_by(student_id=current_user.id, placement_drive_id=drive_id).first()
    if existing:
        return jsonify({'error': 'Already applied to this drive'}), 400
    
    # Check eligibility
    if not check_eligibility(current_user, drive):
        return jsonify({'error': 'You do not meet the eligibility criteria'}), 403
    
    # Check deadline
    if datetime.utcnow() > drive.application_deadline:
        return jsonify({'error': 'Application deadline has passed'}), 400
    
    try:
        application = Application(
            student_id=current_user.id,
            placement_drive_id=drive_id,
            status='pending'
        )
        db.session.add(application)
        db.session.commit()
        
        clear_pattern('dashboard:*')
        clear_pattern('drives:*')
        
        return jsonify({'message': 'Application submitted', 'application': application.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/student/applications', methods=['GET'])
@student_required
def get_student_applications(current_user):
    """Get student's applications"""
    applications = Application.query.filter_by(student_id=current_user.id).all()
    return jsonify([a.to_dict() for a in applications]), 200

@api_bp.route('/student/applications/export', methods=['POST'])
@student_required
def export_applications(current_user):
    """Trigger CSV export of applications (async via Celery, sync fallback when Redis unavailable)"""
    from flask import current_app
    try:
        celery_app = current_app.celery
        task = celery_app.send_task('export_applications_csv', args=[current_user.id])
        return jsonify({'task_id': task.id, 'message': 'Export started. You will be notified when complete.'}), 202
    except Exception:
        # Sync fallback when Celery/Redis unavailable
        from jobs import _run_export_sync
        csv_content = _run_export_sync(current_user.id)
        if csv_content:
            return jsonify({'status': 'completed', 'csv': csv_content}), 200
        return jsonify({'error': 'Export failed'}), 500

@api_bp.route('/student/applications/export/<task_id>', methods=['GET'])
@student_required
def get_export_status(current_user, task_id):
    """Get CSV export status"""
    try:
        from flask import current_app
        celery_app = current_app.celery
        task = celery_app.AsyncResult(task_id)

        if task.ready():
            cache_key = task.result
            if cache_key:
                csv_content = get_cache(cache_key)
                if csv_content:
                    return jsonify({
                        'status': 'completed',
                        'csv': csv_content
                    }), 200
    except Exception:
        pass
    return jsonify({'status': 'pending'}), 200

@api_bp.route('/student/resume/upload', methods=['POST'])
@student_required
def upload_resume(current_user):
    """Upload resume"""
    if 'resume' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{current_user.id}_{file.filename}")
        filepath = os.path.join(UPLOAD_FOLDER, 'resumes', filename)
        file.save(filepath)
        
        current_user.resume_path = filepath
        try:
            db.session.commit()
            return jsonify({'message': 'Resume uploaded', 'path': filepath}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400

# ==================== Offer Letter Generator ====================

@api_bp.route('/company/offer-letter/generate', methods=['POST'])
@company_required
def generate_offer_letter_route(current_user):
    """Generate offer letter PDF"""
    data = request.get_json()
    
    required_fields = ['student_id', 'position', 'package', 'joining_date']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Get student
    student = User.query.filter_by(id=data['student_id'], role='student').first()
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    
    # Generate PDF
    pdf_buffer = generate_offer_letter(
        student_name=student.name,
        student_id=student.student_id or '',
        company_name=current_user.company_name or current_user.name,
        position=data['position'],
        package=data['package'],
        joining_date=data['joining_date'],
        location=data.get('location', '')
    )
    
    from flask import Response
    return Response(
        pdf_buffer.getvalue(),
        mimetype='application/pdf',
        headers={'Content-Disposition': f'attachment; filename=offer_letter_{student.student_id}.pdf'}
    )

# ==================== Test Endpoint (for email testing) ====================

@api_bp.route('/test/send-reminder-email', methods=['POST', 'GET'])
def test_send_reminder_email():
    """Send a test reminder email to a registered student (for testing email config)"""
    # Get email from query param or JSON body
    email = request.args.get('email') or (request.get_json() or {}).get('email')
    
    if not email:
        # Send to first registered student if no email provided
        student = User.query.filter_by(role='student', is_active=True).first()
        if not student:
            return jsonify({'error': 'No registered students found. Register a student first.'}), 404
        email = student.email

    # Verify it's a registered student
    student = User.query.filter_by(email=email, role='student').first()
    if not student:
        return jsonify({'error': f'No student found with email: {email}'}), 404

    message = "This is a TEST reminder from Placement Portal.\n\nYou have placement drive(s) with upcoming deadlines. Please check the portal for details.\n\n(This is a test email - ignore if you received it accidentally.)"
    
    try:
        send_email(email, "Placement Portal - Test Reminder", message)
        return jsonify({'message': f'Test email sent to {email}'}), 200
    except Exception as e:
        return jsonify({'error': f'Failed to send email: {str(e)}'}), 500

def register_routes(app):
    """Register all routes with the app"""
    app.register_blueprint(api_bp)

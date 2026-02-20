"""
Database Models
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import bcrypt
import json

db = SQLAlchemy()

class User(db.Model):
    """Unified user model for Admin, Company, and Student"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, index=True)  # 'admin', 'company', 'student'
    name = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    is_blacklisted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Company-specific fields (Company Profile)
    company_name = db.Column(db.String(200))
    company_address = db.Column(db.Text)
    company_website = db.Column(db.String(200))
    company_description = db.Column(db.Text)
    hr_contact_name = db.Column(db.String(100))   # HR Contact person name
    hr_contact_phone = db.Column(db.String(20))   # HR Contact phone
    hr_contact_email = db.Column(db.String(120))  # HR Contact email (can differ from login)
    industry = db.Column(db.String(100))          # Company industry/sector
    company_size = db.Column(db.String(50))       # e.g. "1-50", "51-200"
    is_approved = db.Column(db.Boolean, default=False)  # Approval Status
    
    # Student-specific fields
    student_id = db.Column(db.String(50), unique=True)
    phone = db.Column(db.String(20))
    course = db.Column(db.String(100))
    year = db.Column(db.String(20))
    cgpa = db.Column(db.Float)
    resume_path = db.Column(db.String(500))
    
    # Relationships
    placement_drives = db.relationship('PlacementDrive', backref='company_user', lazy=True, foreign_keys='PlacementDrive.company_id')
    applications = db.relationship('Application', backref='student_user', lazy=True, foreign_keys='Application.student_id')
    
    @staticmethod
    def hash_password(password):
        """Hash a password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'role': self.role,
            'name': self.name,
            'is_active': self.is_active,
            'is_blacklisted': self.is_blacklisted,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            # Company Profile fields
            'company_id': self.id if self.role == 'company' else None,
            'company_name': self.company_name,
            'company_address': self.company_address,
            'company_website': self.company_website,
            'company_description': self.company_description,
            'hr_contact_name': self.hr_contact_name or self.name,
            'hr_contact_phone': self.hr_contact_phone,
            'hr_contact_email': self.hr_contact_email or self.email,
            'industry': self.industry,
            'company_size': self.company_size,
            'is_approved': self.is_approved,
            'approval_status': 'Approved' if self.is_approved else 'Pending' if self.role == 'company' else None,
            # Student fields
            'student_id': self.student_id,
            'phone': self.phone,
            'course': self.course,
            'year': self.year,
            'cgpa': self.cgpa,
            'resume_path': self.resume_path
        }

class PlacementDrive(db.Model):
    """Placement drive model"""
    __tablename__ = 'placement_drives'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    package_offered = db.Column(db.String(100))
    application_deadline = db.Column(db.DateTime, nullable=False)
    drive_date = db.Column(db.DateTime, nullable=False)
    
    # Eligibility criteria (stored as JSON)
    eligibility_criteria = db.Column(db.Text)  # JSON string
    
    # Status
    is_approved = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('Application', backref='placement_drive', lazy=True, cascade='all, delete-orphan')
    
    def set_eligibility(self, criteria_dict):
        """Set eligibility criteria as JSON"""
        self.eligibility_criteria = json.dumps(criteria_dict)
    
    def get_eligibility(self):
        """Get eligibility criteria as dictionary"""
        if self.eligibility_criteria:
            return json.loads(self.eligibility_criteria)
        return {}
    
    def to_dict(self):
        """Convert drive to dictionary"""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'company_name': self.company_user.company_name if self.company_user else None,
            'title': self.title,
            'description': self.description,
            'location': self.location,
            'package_offered': self.package_offered,
            'application_deadline': self.application_deadline.isoformat() if self.application_deadline else None,
            'drive_date': self.drive_date.isoformat() if self.drive_date else None,
            'eligibility_criteria': self.get_eligibility(),
            'is_approved': self.is_approved,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'applicant_count': len(self.applications) if self.applications else 0
        }

class Application(db.Model):
    """Student application model"""
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    placement_drive_id = db.Column(db.Integer, db.ForeignKey('placement_drives.id'), nullable=False)
    
    # Application status: 'pending', 'shortlisted', 'rejected', 'selected'
    status = db.Column(db.String(20), default='pending', index=True)
    
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional notes from company
    notes = db.Column(db.Text)
    
    # Unique constraint: one application per student per drive
    __table_args__ = (db.UniqueConstraint('student_id', 'placement_drive_id', name='unique_student_drive'),)
    
    def to_dict(self):
        """Convert application to dictionary"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': self.student_user.name if self.student_user else None,
            'student_email': self.student_user.email if self.student_user else None,
            'student_id_number': self.student_user.student_id if self.student_user else None,
            'placement_drive_id': self.placement_drive_id,
            'drive_title': self.placement_drive.title if self.placement_drive else None,
            'company_name': self.placement_drive.company_user.company_name if self.placement_drive and self.placement_drive.company_user else None,
            'status': self.status,
            'applied_at': self.applied_at.isoformat() if self.applied_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'notes': self.notes
        }

# Placement Portal - Project Summary

## Overview
A comprehensive placement management system built with Flask (backend) and Vue.js (frontend) that facilitates the interaction between students, companies, and administrators for placement drives.

## Technology Stack

### Backend
- **Flask 3.0.0** - Web framework
- **SQLAlchemy** - ORM for database operations
- **Flask-JWT-Extended** - JWT-based authentication
- **Celery 5.3.4** - Asynchronous task processing
- **Redis** - Caching and message broker
- **APScheduler** - Scheduled job management
- **ReportLab** - PDF generation for offer letters
- **SQLite** - Database (as per requirements)

### Frontend
- **Vue.js 3.3.4** (via CDN) - Frontend framework
- **Bootstrap 5.3.0** - UI styling and responsive design
- **Axios** - HTTP client for API calls
- **Chart.js** - Data visualization (available but not extensively used)

## Architecture

### Database Models
1. **User** - Unified model for Admin, Company, and Student
   - Role-based differentiation
   - Company-specific fields (name, address, website, approval status)
   - Student-specific fields (student_id, course, year, CGPA, resume)

2. **PlacementDrive** - Placement drive information
   - Company association
   - Eligibility criteria (stored as JSON)
   - Approval workflow

3. **Application** - Student applications to drives
   - Status tracking (pending, shortlisted, selected, rejected)
   - Unique constraint (one application per student per drive)

### Authentication & Authorization
- JWT-based token authentication
- Role-based access control (RBAC)
- Protected routes with decorators
- Token expiration and refresh handling

### API Structure
- RESTful API design
- Consistent error handling
- JSON responses
- CORS enabled for frontend integration

## Key Features Implemented

### 1. Authentication System ✅
- User registration (Student & Company)
- Login with JWT tokens
- Role-based route protection
- Session management

### 2. Admin Features ✅
- Dashboard with statistics
- Company approval/rejection
- Drive approval/rejection
- View all applications
- Search functionality (companies & students)
- User blacklisting/deactivation

### 3. Company Features ✅
- Registration (requires admin approval)
- Dashboard with statistics
- Create placement drives (requires admin approval)
- View applications per drive
- Manage application status (shortlist/select/reject)
- Generate offer letters (PDF)

### 4. Student Features ✅
- Self-registration
- Dashboard with statistics
- Browse available drives
- Search and filter drives
- Apply to drives (with eligibility validation)
- View application status
- View placement history
- Export applications as CSV (async)
- Upload resume

### 5. Scheduled Jobs ✅
- **Daily Reminders**: Sends reminders to students about upcoming deadlines
  - Runs at 9 AM daily
  - Supports email and Google Chat webhook
- **Monthly Reports**: Generates HTML report for admin
  - Runs on 1st of every month at 8 AM
  - Includes drive statistics, applications, selections

### 6. Async Jobs ✅
- CSV export of student applications
- Celery-based task processing
- Status polling mechanism

### 7. Caching ✅
- Redis-based caching
- Dashboard data caching (5-minute TTL)
- Cache invalidation on updates

### 8. Additional Features ✅
- Offer letter generator (PDF)
- Form validation (frontend HTML5 + backend)
- Responsive Bootstrap UI
- Eligibility validation
- Duplicate application prevention

## Security Features

1. **Password Hashing**: Bcrypt for secure password storage
2. **JWT Tokens**: Secure token-based authentication
3. **Role-Based Access**: Route protection based on user roles
4. **Input Validation**: Both frontend and backend validation
5. **SQL Injection Protection**: SQLAlchemy ORM prevents SQL injection
6. **CORS Configuration**: Controlled cross-origin requests

## Performance Optimizations

1. **Redis Caching**: Frequently accessed data cached
2. **Database Indexing**: Indexes on frequently queried fields
3. **Async Processing**: Heavy operations moved to Celery
4. **Efficient Queries**: Optimized database queries

## File Structure

```
PlacementPortal/
├── app.py                 # Main Flask application entry point
├── config.py              # Configuration management
├── models.py              # Database models (User, PlacementDrive, Application)
├── routes.py              # API route handlers
├── auth.py                # Authentication & authorization utilities
├── cache.py               # Redis caching utilities
├── celery_app.py          # Celery configuration
├── tasks.py               # Celery task definitions
├── jobs.py                # Scheduled job definitions
├── offer_letter.py        # PDF offer letter generator
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── README.md              # Main documentation
├── SETUP.md               # Quick setup guide
├── PROJECT_SUMMARY.md     # This file
├── run_celery.bat         # Windows Celery startup script
├── run_celery.sh          # Linux/Mac Celery startup script
├── frontend/
│   ├── index.html         # Main HTML file
│   └── js/
│       └── app.js         # Vue.js application code
└── uploads/               # Upload directory (created at runtime)
    └── resumes/           # Student resume storage
```

## API Endpoints Summary

### Public Endpoints
- `POST /api/register` - User registration
- `POST /api/login` - User login

### Protected Endpoints (Require Authentication)

#### Admin Only
- Dashboard, company management, drive approvals, application viewing, student management, user blacklisting

#### Company Only
- Company dashboard, drive creation, application management, offer letter generation

#### Student Only
- Student dashboard, drive browsing, application submission, application history, CSV export, resume upload

## Database Schema

### Users Table
- id, email, password_hash, role, name, is_active, is_blacklisted
- Company fields: company_name, company_address, company_website, company_description, is_approved
- Student fields: student_id, phone, course, year, cgpa, resume_path

### PlacementDrives Table
- id, company_id, title, description, location, package_offered
- application_deadline, drive_date, eligibility_criteria (JSON)
- is_approved, is_active

### Applications Table
- id, student_id, placement_drive_id, status, applied_at, updated_at, notes
- Unique constraint on (student_id, placement_drive_id)

## Testing Recommendations

1. **Manual Testing**:
   - Test all user flows (registration, login, dashboard access)
   - Test admin approval workflows
   - Test application submission and status updates
   - Test CSV export functionality
   - Test scheduled jobs (modify cron times for testing)

2. **Integration Testing**:
   - Test API endpoints with tools like Postman
   - Verify JWT token handling
   - Test Redis caching behavior
   - Test Celery task execution

3. **Security Testing**:
   - Test unauthorized access attempts
   - Test role-based access control
   - Test input validation and sanitization

## Deployment Considerations

1. **Environment Variables**: Set proper SECRET_KEY and JWT_SECRET_KEY
2. **Database**: Consider migrating to PostgreSQL for production
3. **Redis**: Ensure Redis is properly configured and secured
4. **Celery**: Set up proper monitoring for Celery workers
5. **Email**: Configure SMTP settings for scheduled jobs
6. **Frontend**: Consider building Vue.js app for production
7. **HTTPS**: Use HTTPS in production
8. **Backup**: Implement database backup strategy

## Future Enhancements

1. Email notifications for application status changes
2. Advanced search and filtering options
3. Analytics dashboard with charts
4. Resume parsing and ATS integration
5. Interview scheduling system
6. Multi-language support
7. Mobile app (React Native/Flutter)
8. Real-time notifications (WebSockets)
9. Document management system
10. Advanced reporting features

## Compliance with Requirements

✅ Flask for API
✅ VueJS for UI (via CDN)
✅ Bootstrap for styling
✅ SQLite for database
✅ Redis for caching
✅ Redis and Celery for batch jobs
✅ Database created programmatically
✅ All mandatory features implemented
✅ Form validation (frontend + backend)
✅ Responsive UI
✅ Additional feature (Offer letter generator)

## Notes

- Admin user is created automatically on first run
- Database is created programmatically (no manual DB creation needed)
- All demos can be run on local machine
- Scheduled jobs run in background using APScheduler
- CSV exports are processed asynchronously via Celery
- Frontend uses Vue.js via CDN (no build step required)

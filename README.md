# Placement Portal

A comprehensive placement management system built with Flask and Vue.js.

## Features

- **Role-based Authentication**: Admin, Company, and Student roles
- **Admin Dashboard**: Manage companies, drives, and students
- **Company Portal**: Create and manage placement drives
- **Student Portal**: Apply for drives and track applications
- **Scheduled Jobs**: Daily reminders and monthly reports
- **Async Jobs**: CSV export functionality
- **Caching**: Redis-based caching for performance
- **Responsive UI**: Bootstrap-based responsive design

## Tech Stack

- **Backend**: Flask, SQLAlchemy, JWT
- **Frontend**: Vue.js, Bootstrap
- **Database**: SQLite
- **Cache**: Redis
- **Task Queue**: Celery

## Setup Instructions

### Prerequisites

- Python 3.8+
- Redis server (for caching and Celery)
- Modern web browser (for Vue.js frontend)

### Backend Setup

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
   - Copy `.env.example` to `.env`
   - Update the values in `.env` file (optional for basic functionality)
   - For production, change SECRET_KEY and JWT_SECRET_KEY

3. **Start Redis server:**
   - Windows: Download Redis from https://github.com/microsoftarchive/redis/releases or use WSL
   - Linux/Mac: `redis-server` or `sudo systemctl start redis`
   - Or use Docker: `docker run -d -p 6379:6379 redis:alpine`

4. **Initialize database and run Flask server:**
```bash
python app.py
```
   This will:
   - Create the database tables
   - Create default admin user
   - Start the Flask server on http://localhost:5000

5. **Run Celery worker (in a separate terminal):**
   - Windows: `run_celery.bat` or `celery -A app.celery worker --loglevel=info --pool=solo`
   - Linux/Mac: `./run_celery.sh` or `celery -A app.celery worker --loglevel=info`

### Frontend Setup

The frontend uses Vue.js via CDN, so no build step is required!

1. **Open the frontend:**
   - Simply open `frontend/index.html` in your web browser
   - Or serve it using a simple HTTP server:
     ```bash
     cd frontend
     python -m http.server 8000
     ```
   - Then open http://localhost:8000 in your browser

2. **Configure API URL (if needed):**
   - Edit `frontend/js/app.js`
   - Change `API_BASE_URL` if your backend runs on a different port

## Default Admin Credentials

After initial setup, admin user is created automatically:
- **Email:** admin@placementportal.com
- **Password:** Admin@123

**⚠️ Important:** Change the admin password after first login in production!

## Features Implemented

### Authentication & Authorization
- ✅ JWT-based authentication
- ✅ Role-based access control (Admin, Company, Student)
- ✅ Unified user model
- ✅ Session management

### Admin Features
- ✅ Dashboard with statistics
- ✅ Approve/reject company registrations
- ✅ Approve/reject placement drives
- ✅ View all applications
- ✅ Search companies and students
- ✅ Blacklist/deactivate users

### Company Features
- ✅ Company registration (requires admin approval)
- ✅ Dashboard with statistics
- ✅ Create placement drives (requires admin approval)
- ✅ View and manage applications
- ✅ Shortlist/select/reject students
- ✅ Generate offer letters (PDF)

### Student Features
- ✅ Student self-registration
- ✅ Dashboard with statistics
- ✅ View available placement drives
- ✅ Search and filter drives
- ✅ Apply for drives (eligibility validation)
- ✅ View application status
- ✅ View placement history
- ✅ Export applications as CSV (async job)
- ✅ Upload resume

### Scheduled Jobs
- ✅ Daily reminders (via email/Google Chat webhook)
- ✅ Monthly activity reports (HTML email to admin)

### Performance & Caching
- ✅ Redis caching for dashboard data
- ✅ Cache expiry management
- ✅ Optimized API responses

### Additional Features
- ✅ Form validation (frontend HTML5 + backend)
- ✅ Responsive Bootstrap UI
- ✅ Offer letter generator (PDF)
- ✅ CSV export with async processing
- ✅ Eligibility validation
- ✅ Prevent duplicate applications

## API Endpoints

### Authentication
- `POST /api/register` - Register new user
- `POST /api/login` - Login user
- `GET /api/profile` - Get current user profile
- `PUT /api/profile` - Update profile

### Admin
- `GET /api/admin/dashboard` - Admin dashboard stats
- `GET /api/admin/companies` - List all companies
- `POST /api/admin/companies/<id>/approve` - Approve company
- `POST /api/admin/companies/<id>/reject` - Reject company
- `GET /api/admin/drives` - List all drives
- `POST /api/admin/drives/<id>/approve` - Approve drive
- `POST /api/admin/drives/<id>/reject` - Reject drive
- `GET /api/admin/applications` - List all applications
- `GET /api/admin/students` - List all students
- `POST /api/admin/users/<id>/blacklist` - Blacklist user

### Company
- `GET /api/company/dashboard` - Company dashboard
- `POST /api/company/drives` - Create placement drive
- `GET /api/company/drives/<id>/applications` - Get drive applications
- `PUT /api/company/applications/<id>/update` - Update application status
- `POST /api/company/offer-letter/generate` - Generate offer letter

### Student
- `GET /api/student/dashboard` - Student dashboard
- `GET /api/student/drives` - Get available drives
- `POST /api/student/drives/<id>/apply` - Apply to drive
- `GET /api/student/applications` - Get student applications
- `POST /api/student/applications/export` - Export applications CSV
- `GET /api/student/applications/export/<task_id>` - Get export status
- `POST /api/student/resume/upload` - Upload resume

## Project Structure

```
PlacementPortal/
├── app.py                 # Main Flask application
├── config.py              # Configuration
├── models.py              # Database models
├── routes.py              # API routes
├── auth.py                # Authentication utilities
├── cache.py               # Redis caching utilities
├── celery_app.py          # Celery configuration
├── tasks.py               # Celery tasks
├── jobs.py                # Scheduled jobs
├── offer_letter.py        # Offer letter generator
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── frontend/
│   ├── index.html         # Main HTML file
│   └── js/
│       └── app.js         # Vue.js application
└── uploads/               # Uploaded files (created automatically)
    └── resumes/           # Student resumes
```

## Troubleshooting

### Redis Connection Error
- Make sure Redis server is running: `redis-cli ping` should return `PONG`
- Check REDIS_URL in `.env` file

### Celery Worker Not Starting
- Ensure Redis is running
- On Windows, use `--pool=solo` flag: `celery -A app.celery worker --loglevel=info --pool=solo`

### Database Issues
- Delete `placement_portal.db` and restart the app to recreate database
- Check file permissions in the project directory

### CORS Errors
- Ensure Flask server is running on port 5000
- Check API_BASE_URL in frontend/js/app.js matches your backend URL

## Development Notes

- Database is created programmatically on first run
- Admin user is created automatically
- Scheduled jobs run in background (daily reminders at 9 AM, monthly reports on 1st at 8 AM)
- CSV exports are processed asynchronously via Celery
- All sensitive operations require authentication and proper role

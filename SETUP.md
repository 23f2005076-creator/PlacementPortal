# Quick Setup Guide

## Step-by-Step Setup

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install and Start Redis

**Windows:**
- Download Redis from: https://github.com/microsoftarchive/redis/releases
- Or use WSL: `wsl redis-server`
- Or use Docker: `docker run -d -p 6379:6379 redis:alpine`

**Linux:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis
```

**Mac:**
```bash
brew install redis
brew services start redis
```

### 3. Create Environment File (Optional)
```bash
cp .env.example .env
# Edit .env if needed (not required for basic functionality)
```

### 4. Start Backend
```bash
python app.py
```
This will:
- Create the database
- Create admin user (admin@placementportal.com / Admin@123)
- Start Flask server on http://localhost:5000

### 5. Start Celery Worker (New Terminal)
**Windows:**
```bash
run_celery.bat
```

**Linux/Mac:**
```bash
./run_celery.sh
```

Or manually:
```bash
celery -A app.celery worker --loglevel=info --pool=solo
```

### 6. Open Frontend
Simply open `frontend/index.html` in your browser, or:
```bash
cd frontend
python -m http.server 8000
```
Then visit: http://localhost:8000

## Testing the Application

1. **Login as Admin:**
   - Email: admin@placementportal.com
   - Password: Admin@123

2. **Register a Company:**
   - Click "Register"
   - Select "Company" role
   - Fill in company details
   - Login as admin and approve the company

3. **Register a Student:**
   - Click "Register"
   - Select "Student" role
   - Fill in student details
   - Login immediately

4. **Create a Placement Drive:**
   - Login as approved company
   - Go to "Create Drive" tab
   - Fill in drive details
   - Login as admin and approve the drive

5. **Apply for Drive:**
   - Login as student
   - Browse available drives
   - Click "Apply Now"

## Verification Checklist

- [ ] Redis is running (`redis-cli ping` returns `PONG`)
- [ ] Flask server starts without errors
- [ ] Celery worker starts without errors
- [ ] Frontend opens in browser
- [ ] Can login as admin
- [ ] Can register new users
- [ ] Database file (`placement_portal.db`) is created

## Common Issues

**Issue:** `ModuleNotFoundError: No module named 'flask'`
- **Solution:** Run `pip install -r requirements.txt`

**Issue:** `Error connecting to Redis`
- **Solution:** Start Redis server first

**Issue:** `Celery worker fails to start on Windows`
- **Solution:** Use `--pool=solo` flag: `celery -A app.celery worker --loglevel=info --pool=solo`

**Issue:** `CORS error in browser`
- **Solution:** Check that Flask is running on port 5000 and API_BASE_URL in app.js is correct

#!/usr/bin/env python
"""
Run script for Placement Portal - handles startup and common errors
"""
import sys
import subprocess

REQUIRED_PACKAGES = [
    'flask', 'flask_sqlalchemy', 'flask_jwt_extended', 'flask_cors',
    'celery', 'redis', 'python_dotenv', 'requests', 'reportlab',
    'apscheduler', 'bcrypt'
]

def check_dependencies():
    """Check and install missing dependencies"""
    import os
    # Ensure we're in the backend directory
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(backend_dir)
    missing = []
    for pkg in REQUIRED_PACKAGES:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg.replace('_', '-'))
    if missing:
        print("Missing packages:", ", ".join(missing))
        # requirements.txt is located at the project root (one level up)
        project_root = os.path.dirname(backend_dir)
        requirements_path = os.path.join(project_root, 'requirements.txt')
        print(f"Installing from {requirements_path}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', requirements_path])
        except subprocess.CalledProcessError:
            print("Install failed. Run manually: pip install -r requirements.txt from the project root directory")
            sys.exit(1)

def main():
    check_dependencies()
    try:
        from app import create_app
        app = create_app()
        print("=" * 50)
        print("Placement Portal running at http://localhost:5000")
        print("Admin: admin@placementportal.com / Admin@123")
        print("=" * 50)
        app.run(debug=True, host='0.0.0.0', port=5000)
    except ImportError as e:
        print("Missing dependency:", e)
        print("Run: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print("Error starting app:", e)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()

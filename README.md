# Campus Complaint and Maintenance Management System
CSE-494 Software Project Management, COMSATS Sahiwal, BSE 7th FA23.
3 modules, 2 roles (Student, Administrator), 4 PostgreSQL tables.
Available as an offline desktop app and a professional website (Flask).
No AI/ML, external APIs, payment gateway or cloud services.

## Setup (PostgreSQL)
Option A, Docker:  docker compose up -d
Option B, local PostgreSQL: create a database named campus_complaints.

Then:
1. pip install -r requirements.txt
2. Copy .env.example to .env and set DB_PASSWORD (docker default: campus123).
3. python seed.py
4. Desktop app: python app.py   (Windows: double-click run.bat)

## Website (Flask)
After the setup above:
1. python web_app.py
2. Open http://127.0.0.1:5000 in your browser.

The website has a landing page, student and administrator sign-in,
student dashboard (submit and track complaints), administrator dashboard
(search, filter, update status and remarks) and summary reports with
charts and text/HTML export. It uses the same PostgreSQL database and
tables as the desktop app, with no external APIs or CDN assets.

Demo logins: student@campus.edu / student123 ; admin@campus.edu / admin123

## Tests
python -m unittest test_cases -v
(Validation tests always run; PostgreSQL integration tests run when the database is reachable.)

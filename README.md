# TaskFlow – Task Management Application

A responsive task manager built with Python Flask, SQLite, HTML, CSS and JavaScript.

## Features
- User registration and login
- Secure password hashing
- Per-user task access
- Create, read, update and delete tasks
- Task status and priority
- Search and filter tasks
- Responsive dashboard for desktop and mobile
- JSON endpoint at `/api/tasks`

## Run locally (Windows / VS Code)

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal → New Terminal.
4. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

5. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

6. Start the app:

   ```powershell
   python app.py
   ```

7. Open `http://127.0.0.1:5000` in your browser and create an account.

The SQLite database (`tasks.db`) is created automatically on first run.

## Before deployment
Set a strong random `SECRET_KEY` environment variable. Do not use Flask debug mode in production. Use persistent storage for SQLite if deploying to a platform with an ephemeral filesystem; otherwise data may be lost on redeploy/restart.

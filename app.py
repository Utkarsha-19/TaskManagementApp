import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "tasks.db")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-before-deployment")

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Medium',
                status TEXT NOT NULL DEFAULT 'pending',
                due_date TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Please complete all fields. Password must be at least 8 characters.", "error")
            return render_template("register.html")
        try:
            with get_db() as db:
                db.execute(
                    "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password))
                )
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("An account with this email already exists.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    with get_db() as db:
        tasks = db.execute(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY created_at DESC, id DESC",
            (session["user_id"],)
        ).fetchall()
    return render_template("dashboard.html", tasks=tasks, user_name=session.get("user_name", "User"))

@app.route("/tasks", methods=["POST"])
@login_required
def create_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium")
    status = request.form.get("status", "pending")
    due_date = request.form.get("due_date", "")
    if not title:
        flash("Task title is required.", "error")
        return redirect(url_for("dashboard"))
    if priority not in ("High", "Medium", "Low"):
        priority = "Medium"
    if status not in ("pending", "in-progress", "completed"):
        status = "pending"
    with get_db() as db:
        db.execute("""
            INSERT INTO tasks (user_id, title, description, priority, status, due_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (session["user_id"], title, description, priority, status, due_date))
    flash("Task created successfully.", "success")
    return redirect(url_for("dashboard"))

@app.route("/tasks/<int:task_id>/update", methods=["POST"])
@login_required
def update_task(task_id):
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium")
    status = request.form.get("status", "pending")
    due_date = request.form.get("due_date", "")
    if not title:
        flash("Task title is required.", "error")
        return redirect(url_for("dashboard"))
    if priority not in ("High", "Medium", "Low"):
        priority = "Medium"
    if status not in ("pending", "in-progress", "completed"):
        status = "pending"
    with get_db() as db:
        result = db.execute("""
            UPDATE tasks SET title=?, description=?, priority=?, status=?, due_date=?
            WHERE id=? AND user_id=?
        """, (title, description, priority, status, due_date, task_id, session["user_id"]))
    if result.rowcount:
        flash("Task updated successfully.", "success")
    else:
        flash("Task not found.", "error")
    return redirect(url_for("dashboard"))

@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    with get_db() as db:
        result = db.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, session["user_id"])
        )
    flash("Task deleted." if result.rowcount else "Task not found.", "success" if result.rowcount else "error")
    return redirect(url_for("dashboard"))

@app.route("/api/tasks")
@login_required
def api_tasks():
    with get_db() as db:
        rows = db.execute(
            "SELECT id, title, description, priority, status, due_date FROM tasks WHERE user_id=? ORDER BY id DESC",
            (session["user_id"],)
        ).fetchall()
    return jsonify([dict(row) for row in rows])

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

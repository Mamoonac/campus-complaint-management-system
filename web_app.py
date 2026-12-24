"""Professional website: Campus Complaint and Maintenance Management System.
Flask + PostgreSQL (same schema/tables as the desktop app, via core.py).
Run:  python web_app.py   ->   http://127.0.0.1:5000
Database settings come from .env (DB_HOST, DB_PORT, DB_NAME, DB_USER,
DB_PASSWORD). No password is hardcoded. No external APIs or CDN assets.
"""
import os, secrets
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, Response, abort)
import core

app = Flask(__name__)
core.load_env()
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

def db():
    con = core.connect()
    return con

def current_user():
    return session.get("user")

def login_required(role=None):
    def deco(fn):
        @wraps(fn)
        def wrap(*a, **kw):
            u = current_user()
            if not u:
                flash("Please sign in to continue.", "info")
                return redirect(url_for("login"))
            if role and u["role"] != role:
                abort(403)
            return fn(*a, **kw)
        return wrap
    return deco

@app.context_processor
def inject():
    return {"user": current_user(), "categories": core.CATEGORIES,
            "priorities": core.PRIORITIES, "statuses": core.STATUSES}

@app.errorhandler(Exception)
def handle_error(e):
    code = getattr(e, "code", 500)
    if code in (403, 404):
        return render_template("error.html", code=code,
            message="You do not have access to this page." if code == 403
                    else "This page does not exist."), code
    app.logger.exception(e)
    return render_template("error.html", code=500,
        message="Something went wrong. If the database is not running, "
                "start PostgreSQL, check your .env file, then run: python seed.py"), 500

@app.route("/")
def landing():
    stats = None
    try:
        con = db(); stats = core.summary(con); con.close()
    except Exception:
        stats = None
    return render_template("landing.html", stats=stats)

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        u = current_user()
        return redirect(url_for("admin" if u["role"] == "Administrator" else "student"))
    if request.method == "POST":
        email = request.form.get("email", ""); password = request.form.get("password", "")
        try:
            con = db(); user = core.login(con, email, password); con.close()
        except Exception:
            flash("Cannot connect to PostgreSQL. Start the database and check .env, then run python seed.py.", "error")
            return render_template("login.html"), 503
        if not user:
            flash("Invalid email or password. Please try again.", "error")
            return render_template("login.html"), 401
        session["user"] = {k: user[k] for k in ("id", "name", "email", "role")}
        flash(f"Welcome back, {user['name']}.", "success")
        return redirect(url_for("admin" if user["role"] == "Administrator" else "student"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("landing"))

def filters():
    return (request.args.get("search", "").strip(),
            request.args.get("status", "All"),
            request.args.get("category", "All"))

@app.route("/student")
@login_required("Student")
def student():
    search, status, category = filters()
    con = db()
    mine = core.list_complaints(con, student_id=current_user()["id"],
                                status=status, category=category, search=search)
    all_mine = core.list_complaints(con, student_id=current_user()["id"])
    con.close()
    counts = {s: sum(1 for c in all_mine if c["status"] == s) for s in core.STATUSES}
    return render_template("student.html", complaints=mine, counts=counts,
                           total=len(all_mine), search=search, status=status, category=category)

@app.route("/student/submit", methods=["POST"])
@login_required("Student")
def submit():
    f = request.form
    try:
        con = db()
        cid = core.submit_complaint(con, current_user()["id"], f.get("category", ""),
            f.get("title", ""), f.get("location", ""), f.get("description", ""),
            f.get("priority", "Medium"))
        con.close()
        flash(f"Complaint #{cid} submitted successfully. It is now Pending.", "success")
    except ValueError as e:
        flash(str(e), "error")
    except Exception:
        flash("Could not submit. Please check the database connection.", "error")
    return redirect(url_for("student"))

@app.route("/admin")
@login_required("Administrator")
def admin():
    search, status, category = filters()
    con = db()
    complaints = core.list_complaints(con, status=status, category=category, search=search)
    stats = core.summary(con); con.close()
    return render_template("admin.html", complaints=complaints, stats=stats,
                           search=search, status=status, category=category)

@app.route("/admin/update/<int:complaint_id>", methods=["POST"])
@login_required("Administrator")
def admin_update(complaint_id):
    try:
        con = db()
        core.update_status(con, complaint_id, current_user()["id"],
                           request.form.get("status", ""), request.form.get("remarks", ""))
        con.close()
        flash(f"Complaint #{complaint_id} updated to {request.form.get('status')}.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(request.referrer or url_for("admin"))

@app.route("/summary")
@login_required()
def summary():
    con = db(); stats = core.summary(con)
    recent = core.list_complaints(con)[:8]; con.close()
    return render_template("summary.html", stats=stats, recent=recent)

@app.route("/summary/export/<fmt>")
@login_required()
def export(fmt):
    con = db()
    if fmt == "html":
        body, mime, name = core.report_html(con), "text/html", "complaint-summary.html"
    elif fmt == "txt":
        body, mime, name = core.report_text(con), "text/plain", "complaint-summary.txt"
    else:
        con.close(); abort(404)
    con.close()
    return Response(body, mimetype=mime,
                    headers={"Content-Disposition": f"attachment; filename={name}"})

if __name__ == "__main__":
    try:
        core.init_db().close()
        print("PostgreSQL connected. Website: http://127.0.0.1:5000")
    except Exception as e:
        print("WARNING: PostgreSQL not reachable yet:", e)
        print("Start PostgreSQL (docker compose up -d), set .env, run python seed.py")
        print("Website will still start at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)

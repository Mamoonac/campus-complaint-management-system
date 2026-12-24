"""Core logic: Campus Complaint and Maintenance Management System.
One database type: PostgreSQL (psycopg2). Four tables: users, categories,
complaints, status_updates. Two roles: Student, Administrator.
No AI/ML, external APIs, payment gateway or cloud services.
Connection settings come from environment variables or a local .env file.
No password is hardcoded in source code.
"""
import os, html
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
CATEGORIES = ["Classroom", "Laboratory", "Furniture", "Electricity", "Internet", "Other"]
PRIORITIES = ["Low", "Medium", "High", "Urgent"]
STATUSES = ["Pending", "In Progress", "Resolved", "Rejected"]

def load_env():
    path = os.path.join(BASE, ".env")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

def db_config():
    load_env()
    return {
        "host": os.environ.get("DB_HOST", "localhost"),
        "port": int(os.environ.get("DB_PORT", "5432")),
        "dbname": os.environ.get("DB_NAME", "campus_complaints"),
        "user": os.environ.get("DB_USER", "postgres"),
        "password": os.environ.get("DB_PASSWORD", ""),
    }

def connect():
    import psycopg2
    from psycopg2.extras import RealDictCursor
    return psycopg2.connect(cursor_factory=RealDictCursor, **db_config())

def validate_complaint(category, title, location, description, priority):
    """Pure validation, testable without a live database."""
    if not title.strip(): raise ValueError("Title is required.")
    if not location.strip(): raise ValueError("Location is required.")
    if len(description.strip()) < 10: raise ValueError("Description must be at least 10 characters.")
    if category not in CATEGORIES: raise ValueError("Invalid category.")
    if priority not in PRIORITIES: raise ValueError("Invalid priority.")

def init_db(con=None, seed=True):
    con = con or connect()
    cur = con.cursor()
    cur.execute(open(os.path.join(BASE, "schema.sql"), encoding="utf-8").read())
    if seed:
        cur.execute("SELECT COUNT(*) AS n FROM users")
        if cur.fetchone()["n"] == 0:
            cur.executemany("INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,%s)", [
                ("Mamoona Azam", "student@campus.edu", "student123", "Student"),
                ("Campus Administrator", "admin@campus.edu", "admin123", "Administrator"),
                ("Ali Raza", "ali@campus.edu", "student123", "Student")])
            cur.executemany("INSERT INTO categories(name) VALUES(%s)", [(c,) for c in CATEGORIES])
            samples = [
                (1, "Classroom", "Projector not working", "Block A, Room 204", "Projector powers on but shows no display during lectures.", "High", "Pending", ""),
                (1, "Internet", "Wi-Fi disconnects repeatedly", "Library, Ground Floor", "Campus Wi-Fi disconnects every few minutes.", "Medium", "In Progress", "Network team informed."),
                (3, "Furniture", "Broken chairs in lab", "Computer Lab 2", "Three chairs have broken back supports.", "Low", "Resolved", "Chairs replaced."),
                (3, "Electricity", "Fan making loud noise", "Block B, Room 110", "Ceiling fan vibrates and makes a loud noise.", "Medium", "Pending", ""),
                (1, "Laboratory", "PC not booting", "Computer Lab 1, PC 14", "Computer stops at the startup screen.", "Urgent", "In Progress", "Technician assigned."),
                (3, "Other", "Water cooler empty", "Block A, Corridor", "Drinking water cooler has been empty since morning.", "Low", "Rejected", "Duplicate of an earlier complaint."),
            ]
            for sid, cat, title, loc, desc, pri, status, rem in samples:
                cur.execute("SELECT id FROM categories WHERE name=%s", (cat,))
                cat_id = cur.fetchone()["id"]
                cur.execute("""INSERT INTO complaints(student_id,category_id,title,location,description,priority,status,admin_remarks)
                               VALUES(%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
                            (sid, cat_id, title, loc, desc, pri, status, rem))
                cid = cur.fetchone()["id"]
                cur.execute("INSERT INTO status_updates(complaint_id,updated_by,old_status,new_status,remarks) VALUES(%s,2,NULL,%s,%s)",
                            (cid, status, rem))
    con.commit()
    return con

def login(con, email, password):
    cur = con.cursor()
    cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email.strip().lower(), password))
    row = cur.fetchone()
    return dict(row) if row else None

def submit_complaint(con, student_id, category, title, location, description, priority):
    validate_complaint(category, title, location, description, priority)
    cur = con.cursor()
    cur.execute("SELECT id FROM categories WHERE name=%s", (category,))
    cat_id = cur.fetchone()["id"]
    cur.execute("""INSERT INTO complaints(student_id,category_id,title,location,description,priority,status)
                   VALUES(%s,%s,%s,%s,%s,%s,'Pending') RETURNING id""",
                (student_id, cat_id, title.strip(), location.strip(), description.strip(), priority))
    cid = cur.fetchone()["id"]
    cur.execute("INSERT INTO status_updates(complaint_id,updated_by,old_status,new_status) VALUES(%s,%s,NULL,'Pending')",
                (cid, student_id))
    con.commit(); return cid

def list_complaints(con, student_id=None, status=None, category=None, search=""):
    q = """SELECT c.*, u.name AS student_name, cat.name AS category FROM complaints c
           JOIN users u ON u.id=c.student_id JOIN categories cat ON cat.id=c.category_id WHERE 1=1"""
    args = []
    if student_id: q += " AND c.student_id=%s"; args.append(student_id)
    if status and status != "All": q += " AND c.status=%s"; args.append(status)
    if category and category != "All": q += " AND cat.name=%s"; args.append(category)
    if search.strip():
        q += " AND (c.title ILIKE %s OR c.location ILIKE %s OR c.description ILIKE %s)"
        args += [f"%{search.strip()}%"] * 3
    q += " ORDER BY c.id DESC"
    cur = con.cursor(); cur.execute(q, args)
    return [dict(r) for r in cur.fetchall()]

def update_status(con, complaint_id, admin_id, new_status, remarks=""):
    if new_status not in STATUSES: raise ValueError("Invalid status.")
    cur = con.cursor()
    cur.execute("SELECT status FROM complaints WHERE id=%s", (complaint_id,))
    row = cur.fetchone()
    if not row: raise ValueError("Complaint not found.")
    cur.execute("UPDATE complaints SET status=%s, admin_remarks=%s, updated_at=NOW() WHERE id=%s",
                (new_status, remarks.strip(), complaint_id))
    cur.execute("INSERT INTO status_updates(complaint_id,updated_by,old_status,new_status,remarks) VALUES(%s,%s,%s,%s,%s)",
                (complaint_id, admin_id, row["status"], new_status, remarks.strip()))
    con.commit()

def summary(con):
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) AS n FROM complaints"); total = cur.fetchone()["n"]
    by_status = {}
    for s in STATUSES:
        cur.execute("SELECT COUNT(*) AS n FROM complaints WHERE status=%s", (s,)); by_status[s] = cur.fetchone()["n"]
    cur.execute("""SELECT cat.name, COUNT(c.id) AS n FROM categories cat
                   LEFT JOIN complaints c ON c.category_id=cat.id GROUP BY cat.name, cat.id ORDER BY cat.id""")
    by_category = {r["name"]: r["n"] for r in cur.fetchall()}
    by_priority = {}
    for p in PRIORITIES:
        cur.execute("SELECT COUNT(*) AS n FROM complaints WHERE priority=%s", (p,)); by_priority[p] = cur.fetchone()["n"]
    return {"total": total, "by_status": by_status, "by_category": by_category,
            "by_priority": by_priority,
            "resolved_rate": round(by_status["Resolved"] * 100 / total, 1) if total else 0.0}

def report_text(con):
    s = summary(con)
    lines = ["Campus Complaint and Maintenance Management System", "Complaint Summary Report",
             f"Generated: {datetime.now():%Y-%m-%d %H:%M}", f"Total complaints: {s['total']}",
             f"Resolved rate: {s['resolved_rate']}%", "", "By Status:"]
    lines += [f"  {k}: {v}" for k, v in s["by_status"].items()]
    lines += ["", "By Category:"] + [f"  {k}: {v}" for k, v in s["by_category"].items()]
    lines += ["", "By Priority:"] + [f"  {k}: {v}" for k, v in s["by_priority"].items()]
    lines += ["", "Recent Complaints:"]
    lines += [f"  #{c['id']} [{c['status']}] {c['title']} - {c['location']} ({c['category']}, {c['priority']})"
              for c in list_complaints(con)[:10]]
    return "\n".join(lines)

def report_html(con):
    s = summary(con)
    def rows(d): return "".join(f"<tr><td>{html.escape(str(k))}</td><td>{v}</td></tr>" for k, v in d.items())
    recent = "".join(f"<tr><td>{c['id']}</td><td>{html.escape(c['title'])}</td><td>{html.escape(c['category'])}</td>"
                     f"<td>{html.escape(c['status'])}</td><td>{html.escape(c['location'])}</td></tr>" for c in list_complaints(con)[:10])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Complaint Summary</title>
<style>body{{font-family:Arial,sans-serif;margin:40px;color:#16324f}}h1{{color:#0f2a44}}table{{border-collapse:collapse;margin:12px 0 24px}}th,td{{border:1px solid #b9c6d3;padding:8px 14px;text-align:left}}th{{background:#0f2a44;color:#fff}}</style></head>
<body><h1>Campus Complaint Summary</h1><p>Generated: {datetime.now():%Y-%m-%d %H:%M}</p>
<p><b>Total complaints:</b> {s['total']} &nbsp; <b>Resolved rate:</b> {s['resolved_rate']}%</p>
<h2>By Status</h2><table><tr><th>Status</th><th>Count</th></tr>{rows(s['by_status'])}</table>
<h2>By Category</h2><table><tr><th>Category</th><th>Count</th></tr>{rows(s['by_category'])}</table>
<h2>Recent Complaints</h2><table><tr><th>ID</th><th>Title</th><th>Category</th><th>Status</th><th>Location</th></tr>{recent}</table>
</body></html>"""

if __name__ == "__main__":
    init_db().close(); print("PostgreSQL database ready.")

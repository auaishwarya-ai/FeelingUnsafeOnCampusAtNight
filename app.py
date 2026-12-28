"""
Feeling Unsafe on Campus at Night
A Software-Based Campus Safety and Emergency Alert System.

This is the main backend file. It uses Flask (a simple Python web framework)
and SQLite (a simple file-based database). Everything is kept beginner-friendly
and commented so a first-year student can read and explain it.
"""

import os
import sqlite3
from datetime import datetime

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify,
)

# ----------------------------------------------------------------------
# Basic app setup
# ----------------------------------------------------------------------
app = Flask(__name__)
# A secret key is needed by Flask to keep login sessions safe.
app.secret_key = "campus-safety-secret-key-123"

# The database file lives next to this app.py file.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")


# ----------------------------------------------------------------------
# Database helpers
# ----------------------------------------------------------------------
def get_db():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    # This lets us read columns by name, e.g. row["name"].
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Create the tables if they do not exist yet, and add some demo accounts.
    This runs automatically when the app starts, so the database is set up
    for you without any manual steps.
    """
    conn = get_db()
    cur = conn.cursor()

    # Table for all users (students and security staff).
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name     TEXT NOT NULL,
            role     TEXT NOT NULL,          -- 'student' or 'security'
            phone    TEXT
        )
        """
    )

    # Table for all SOS emergency alerts.
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            student_user  TEXT NOT NULL,
            student_name  TEXT NOT NULL,
            location      TEXT NOT NULL,
            latitude      TEXT,
            longitude     TEXT,
            created_at    TEXT NOT NULL,
            status        TEXT NOT NULL       -- active / acknowledged / resolved / cancelled
        )
        """
    )

    # Add demo accounts only if the users table is empty.
    cur.execute("SELECT COUNT(*) AS c FROM users")
    if cur.fetchone()["c"] == 0:
        demo_users = [
            # username, password, name, role, phone
            ("student", "student123", "Asha Rao", "student", "9876500001"),
            ("rahul", "rahul123", "Rahul Nair", "student", "9876500002"),
            ("security", "security123", "Campus Security Desk", "security", "9876500100"),
        ]
        cur.executemany(
            "INSERT INTO users (username, password, name, role, phone) "
            "VALUES (?, ?, ?, ?, ?)",
            demo_users,
        )

    conn.commit()
    conn.close()


# A small list of simulated campus locations with fake coordinates.
# These are NOT real GPS readings -- they only represent fixed campus points.
CAMPUS_LOCATIONS = [
    {"name": "Main Gate", "lat": "12.9716", "lng": "77.5946"},
    {"name": "Library Block", "lat": "12.9720", "lng": "77.5950"},
    {"name": "Hostel Road", "lat": "12.9710", "lng": "77.5940"},
    {"name": "Canteen Area", "lat": "12.9725", "lng": "77.5955"},
    {"name": "Parking Lot B", "lat": "12.9705", "lng": "77.5935"},
    {"name": "Sports Ground", "lat": "12.9730", "lng": "77.5960"},
    {"name": "Engineering Block", "lat": "12.9718", "lng": "77.5948"},
]


# ----------------------------------------------------------------------
# Page routes (these return HTML pages)
# ----------------------------------------------------------------------
@app.route("/")
def home():
    """Home page -> send the user to the login page."""
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    """Show the login form and check the username / password."""
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = (request.form.get("password") or "").strip()

        # Basic input validation.
        if not username or not password:
            return render_template("index.html", error="Please enter both fields.")

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        conn.close()

        if user is None:
            return render_template("index.html", error="Invalid username or password.")

        # Save the login details in the session.
        session["username"] = user["username"]
        session["name"] = user["name"]
        session["role"] = user["role"]

        # Send each role to its own dashboard.
        if user["role"] == "security":
            return redirect(url_for("security_dashboard"))
        return redirect(url_for("student_dashboard"))

    return render_template("index.html", error=None)


@app.route("/logout")
def logout():
    """Clear the session and go back to login."""
    session.clear()
    return redirect(url_for("login"))


@app.route("/student")
def student_dashboard():
    """Student dashboard. Only a logged-in student can open it."""
    if session.get("role") != "student":
        return redirect(url_for("login"))

    conn = get_db()
    me = conn.execute(
        "SELECT * FROM users WHERE username = ?", (session["username"],)
    ).fetchone()
    # Emergency contacts = every security person in the system.
    contacts = conn.execute(
        "SELECT name, phone FROM users WHERE role = 'security'"
    ).fetchall()
    conn.close()

    return render_template(
        "student_dashboard.html",
        name=session["name"],
        phone=me["phone"],
        locations=CAMPUS_LOCATIONS,
        contacts=contacts,
    )


@app.route("/security")
def security_dashboard():
    """Security dashboard. Only a logged-in security user can open it."""
    if session.get("role") != "security":
        return redirect(url_for("login"))
    return render_template("security_dashboard.html", name=session["name"])


# ----------------------------------------------------------------------
# API routes (these return JSON data, used by JavaScript)
# ----------------------------------------------------------------------
@app.route("/api/sos", methods=["POST"])
def api_sos():
    """A student pressed the SOS button. Save a new alert."""
    if session.get("role") != "student":
        return jsonify({"ok": False, "message": "Not allowed."}), 403

    data = request.get_json(silent=True) or {}
    location = (data.get("location") or "").strip()

    if not location:
        return jsonify({"ok": False, "message": "Please select a location first."}), 400

    # Find the coordinates for the chosen campus location.
    lat, lng = "", ""
    for loc in CAMPUS_LOCATIONS:
        if loc["name"] == location:
            lat, lng = loc["lat"], loc["lng"]
            break

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_db()
    cur = conn.execute(
        "INSERT INTO alerts "
        "(student_user, student_name, location, latitude, longitude, created_at, status) "
        "VALUES (?, ?, ?, ?, ?, ?, 'active')",
        (session["username"], session["name"], location, lat, lng, created_at),
    )
    alert_id = cur.lastrowid
    conn.commit()
    conn.close()

    return jsonify(
        {
            "ok": True,
            "message": "SOS alert sent to campus security.",
            "alert_id": alert_id,
            "created_at": created_at,
            "location": location,
        }
    )


@app.route("/api/cancel/<int:alert_id>", methods=["POST"])
def api_cancel(alert_id):
    """A student cancels an alert they raised by mistake (only if still active)."""
    if session.get("role") != "student":
        return jsonify({"ok": False, "message": "Not allowed."}), 403

    conn = get_db()
    alert = conn.execute(
        "SELECT * FROM alerts WHERE id = ? AND student_user = ?",
        (alert_id, session["username"]),
    ).fetchone()

    if alert is None:
        conn.close()
        return jsonify({"ok": False, "message": "Alert not found."}), 404

    if alert["status"] != "active":
        conn.close()
        return jsonify(
            {"ok": False, "message": "Only active alerts can be cancelled."}
        ), 400

    conn.execute("UPDATE alerts SET status = 'cancelled' WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "message": "Alert cancelled."})


@app.route("/api/my_alerts")
def api_my_alerts():
    """Return the logged-in student's own alert history (newest first)."""
    if session.get("role") != "student":
        return jsonify([]), 403

    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM alerts WHERE student_user = ? ORDER BY id DESC",
        (session["username"],),
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/alerts")
def api_alerts():
    """Return all alerts for the security dashboard (newest first)."""
    if session.get("role") != "security":
        return jsonify([]), 403

    conn = get_db()
    rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/acknowledge/<int:alert_id>", methods=["POST"])
def api_acknowledge(alert_id):
    """Security marks an alert as acknowledged (they have seen it)."""
    if session.get("role") != "security":
        return jsonify({"ok": False, "message": "Not allowed."}), 403

    conn = get_db()
    conn.execute(
        "UPDATE alerts SET status = 'acknowledged' WHERE id = ? AND status = 'active'",
        (alert_id,),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "message": "Alert acknowledged."})


@app.route("/api/resolve/<int:alert_id>", methods=["POST"])
def api_resolve(alert_id):
    """Security marks an alert as resolved (handled and closed)."""
    if session.get("role") != "security":
        return jsonify({"ok": False, "message": "Not allowed."}), 403

    conn = get_db()
    conn.execute(
        "UPDATE alerts SET status = 'resolved' WHERE id = ?", (alert_id,)
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "message": "Alert resolved."})


# ----------------------------------------------------------------------
# Start the app
# ----------------------------------------------------------------------
if __name__ == "__main__":
    init_db()  # make sure the database and demo accounts exist
    print("Campus Safety app running at: http://127.0.0.1:5000")
    app.run(debug=True)

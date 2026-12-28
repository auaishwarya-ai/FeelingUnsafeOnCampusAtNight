# Feeling Unsafe on Campus at Night
### A Software-Based Campus Safety and Emergency Alert System

A simple web application that lets students request emergency help when they
feel unsafe walking alone on campus at night. A student can trigger an **SOS
alert**, share their **simulated campus location**, and automatically notify the
**campus security desk**, which sees the alert on its own live dashboard.

> This is a **software-only** project. It uses **no Arduino, no ESP32, no
> sensors, and no hardware** of any kind. Everything runs on your laptop.

---

## 1. Project Introduction
Walking alone on campus at night can feel unsafe. This project is a small
website where a student can press one big **SOS** button to instantly alert
campus security, who then see the alert, where the student is, and when it
happened — all on a separate security screen.

## 2. Problem Statement
Students often have no fast, simple way to call for help when they feel
threatened on campus at night. Phone calls take time and can be hard to make in
a panic. A single-tap digital alert system solves this.

## 3. Objectives
- Let a student raise an emergency alert with one tap.
- Show the student's (simulated) campus location to security.
- Record the date and time of every alert.
- Give security a dashboard to view, acknowledge, and resolve alerts.
- Keep a history of all past alerts.

## 4. Technologies Used
| Layer      | Technology            |
|------------|-----------------------|
| Frontend   | HTML, CSS, JavaScript |
| Backend    | Python (Flask)        |
| Database   | SQLite                |

No complex frameworks are used, so it stays easy to understand and explain.

## 5. Features
**Student side**
- Student login
- Simple dashboard
- Large, clearly visible red **SOS** button
- Simulated campus location selection
- Emergency contact details
- Safety instructions
- Personal emergency alert history
- Cancel an accidental alert

**Security side**
- Live dashboard of incoming SOS alerts (auto-refreshes every 5 seconds)
- Student name, username, and simulated location for each alert
- Date and time of each emergency
- Acknowledge an alert
- Mark an alert as resolved
- View all previous (resolved/cancelled) records
- Counters for active / acknowledged / resolved / total

## 6. Folder Structure
```
Feeling-Unsafe-Campus/
│
├── app.py                 # Flask backend (routes + database + APIs)
├── database.db            # SQLite database (created automatically on first run)
├── requirements.txt       # Python packages needed (just Flask)
├── README.md              # This file
├── PROJECT_REPORT.md      # Detailed project report
│
├── templates/             # HTML pages (served by Flask)
│   ├── index.html             # Login page
│   ├── student_dashboard.html # Student screen
│   └── security_dashboard.html# Security screen
│
└── static/                # CSS and JavaScript
    ├── style.css
    └── script.js
```

## 7. Installation Steps (Windows)
You need **Python 3.8 or newer** installed. Check with `python --version`.

Open **Command Prompt** and run:

```bat
cd path\to\Feeling-Unsafe-Campus

:: (Optional but recommended) create a virtual environment
python -m venv venv
venv\Scripts\activate

:: Install the one required package
pip install -r requirements.txt
```

If you did not create a virtual environment, just run the `pip install` line
directly.

## 8. How to Run the Project (Windows)
From inside the `Feeling-Unsafe-Campus` folder:

```bat
python app.py
```

You will see:
```
Campus Safety app running at: http://127.0.0.1:5000
```

Open that link in your browser:

**http://127.0.0.1:5000**

The database (`database.db`) and the demo accounts are created automatically the
first time you run it — you do not have to set up anything by hand.

## 9. How to Access the Student Dashboard
1. Go to **http://127.0.0.1:5000**
2. Log in with a **student** demo account:
   - Username: `student`  Password: `student123`
   - (or Username: `rahul`  Password: `rahul123`)
3. You land on the **Student Dashboard**.

## 10. How to Access the Security Dashboard
1. Log out (top-right), or open the site in a **second browser window**.
2. Log in with the **security** demo account:
   - Username: `security`  Password: `security123`
3. You land on the **Security Control Dashboard**.

> Tip for your demo: open **two windows side by side** — one logged in as the
> student, one as security — so you can show an alert appearing live.

## 11. How to Test the SOS Functionality
1. In the **student** window, click a location point (e.g. *Hostel Road*)
   under "Select Your Campus Location". It turns blue and shows at the top.
2. Press the big red **SOS** button and confirm.
3. A green message appears, and the alert shows in **My Emergency Alert
   History** with status **ACTIVE**.
4. Switch to the **security** window. Within ~5 seconds the alert appears with
   the student's name, location, and time.
5. Click **Acknowledge**, then **Resolve**. Watch the status and counters
   change.
6. Back in the student window, raise another alert and click **Cancel** to test
   cancelling an accidental alert.
7. Refresh any page (F5) — the alerts are still there, proving the data is
   saved in the database.

## Demo Login Credentials
| Role     | Username   | Password     |
|----------|------------|--------------|
| Student  | `student`  | `student123` |
| Student  | `rahul`    | `rahul123`   |
| Security | `security` | `security123`|

---

### Important note about location
The locations in this app are **simulated campus points** with fixed example
coordinates. They are **not real GPS tracking** and do not read your device's
actual position.

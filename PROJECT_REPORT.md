# PROJECT REPORT

## Feeling Unsafe on Campus at Night
### A Software-Based Campus Safety and Emergency Alert System

---

## Abstract
This project is a web-based campus safety application that helps students
request emergency assistance when they feel unsafe while walking alone on campus
at night. Using a single SOS button, a student can raise an alert, share a
simulated campus location, and instantly notify the campus security desk. The
security team views, acknowledges, and resolves alerts on a dedicated dashboard.
The system is built entirely in software using HTML, CSS, JavaScript, Python
(Flask), and an SQLite database, with no hardware, sensors, or IoT devices.

## Introduction
Safety on campus after dark is a common concern for students. In an emergency,
making a phone call can be slow and difficult. This application provides a fast,
one-tap digital way to call for help. It has two sides: a **student interface**
for raising alerts and a **security interface** for monitoring and responding to
them. All data is stored so that a complete history of emergencies is always
available.

## Existing System
In many colleges the current options are:
- Calling security or police manually by phone.
- Physically reaching a help desk or guard.
- Informal methods such as messaging a friend.

**Drawbacks:** these are slow in a panic situation, give security no location or
record of the event, and keep no searchable history of incidents.

## Proposed System
The proposed system is a simple web application where:
- A student logs in and presses a prominent SOS button.
- The alert, with the student's name, simulated location, and timestamp, is
  stored and sent to security.
- The security dashboard shows all alerts live and lets staff acknowledge and
  resolve them.
- Every alert is recorded, giving a full emergency history.

**Advantages over the existing system:** it is fast (one tap), it carries
location and time automatically, it keeps permanent records, and it needs only a
browser.

## System Requirements
**Software**
- Operating System: Windows (also works on Linux/macOS)
- Python 3.8 or newer
- Flask (installed via `pip install -r requirements.txt`)
- A modern web browser (Chrome, Edge, Firefox)

**Hardware (for running only — not part of the project logic)**
- Any normal laptop or desktop computer

## Modules
1. **Login / Authentication Module** — checks username and password and sends
   students and security staff to their correct dashboards.
2. **Student Dashboard Module** — SOS button, location selection, emergency
   contacts, safety instructions, and personal alert history.
3. **SOS Alert Module** — creates an alert, records date/time and location,
   and allows cancelling accidental alerts.
4. **Security Dashboard Module** — live list of alerts, counters, and actions to
   acknowledge and resolve emergencies.
5. **Location Module** — a set of simulated campus locations with fixed example
   coordinates (clearly not real GPS).
6. **Database Module** — an SQLite database that stores users and all alerts so
   data persists after refreshing or restarting.

## Implementation
The backend is written in Python using the Flask framework. When the app starts,
it automatically creates the SQLite database and inserts demo accounts if none
exist. Flask serves HTML pages from the `templates` folder and static CSS/JS
from the `static` folder.

The frontend uses plain HTML, CSS, and JavaScript. When a student presses SOS,
JavaScript sends the chosen location to the server using a `fetch` request to the
`/api/sos` endpoint, which stores a new alert. The security dashboard calls
`/api/alerts` every five seconds to show new alerts automatically, and uses
`/api/acknowledge/<id>` and `/api/resolve/<id>` to update their status. Login
state is kept using Flask sessions, and each dashboard checks the user's role
before loading.

**Database tables**
- `users(id, username, password, name, role, phone)`
- `alerts(id, student_user, student_name, location, latitude, longitude,
  created_at, status)` where status is one of *active, acknowledged, resolved,
  cancelled*.

## Advantages
- Very fast — help is one tap away.
- Simple and clear interface for students in a stressful moment.
- Gives security the student's name, location, and exact time.
- Keeps a permanent, searchable history of all emergencies.
- Separate, role-based screens for students and security.
- Pure software — runs on any laptop with no special hardware.
- Easy for a first-year student to understand and explain.

## Limitations
- Locations are **simulated**, not real GPS positions.
- Passwords are stored as plain text for simplicity (fine for a demo, not for
  real deployment).
- It runs on a local server (`localhost`), so it is a single-machine demo.
- No real SMS, email, or push notifications are sent.
- No live map with moving markers.

## Future Enhancements
- Use real GPS location from the browser's Geolocation API.
- Send real SMS/email/WhatsApp notifications to security and contacts.
- Secure passwords using hashing (e.g. werkzeug) and add password reset.
- Add a live map showing the alert's exact point.
- Add an admin panel to manage student and security accounts.
- Add a "safe walk" timer that auto-alerts if a student does not check in.
- Deploy online so it works beyond a single laptop.

## Conclusion
This project delivers a working, software-only campus safety and emergency alert
system. It meets its goal of letting students quickly request help at night and
giving campus security the tools to respond and keep records. It demonstrates
core web development concepts — frontend, backend, database, sessions, and REST
style APIs — in a way that is simple enough for a first-year engineering student
to build, run, and explain, while leaving clear room for future improvement.

# MedBed Manager

A Flask web app for booking COVID-care hospital beds in Bangalore. Patients look up live bed availability across partner hospitals and book a Normal, HICU, ICU, or Ventilator bed; hospitals keep their own bed counts up to date; an admin onboards new hospital accounts.

## Features

- **Patient accounts** — sign up and log in with an SRF ID and date of birth
- **Hospital accounts** — log in to add and update bed availability by type
- **Admin accounts** — onboard new hospital logins
- **Live bed availability** — booking page shows every hospital's current bed counts, color-coded by availability
- **Booking flow** — book a bed slot against a chosen hospital and bed type; the hospital's count decrements automatically
- **Patient lookup** — check your own booking by SRF ID
- **Operations log** — history of bed-count changes across hospitals

## Tech stack

- **Backend:** Flask, Flask-Login, Flask-SQLAlchemy
- **Database:** MySQL
- **Frontend:** Jinja2 templates, Bootstrap 5, Bootstrap Icons, a custom "clean clinical" CSS theme (`static/assets/css/theme.css`)

## Project structure

```
MedBed Manager/
├── covid.sql                  # database schema
├── admin credentials          # notes on the admin login
└── project/
    ├── main.py                # Flask app: models + routes
    ├── requirements.txt
    ├── covid.sql
    ├── templates/
    │   ├── layout.html        # shared header/nav/footer
    │   ├── index.html         # landing page
    │   ├── userlogin.html / hospitallogin.html / admin.html / usersignup.html
    │   ├── booking.html       # bed booking + availability
    │   ├── hospitaldata.html  # hospital's own bed-count dashboard
    │   ├── hedit.html         # edit a hospital's bed counts
    │   ├── detials.html       # patient booking lookup
    │   ├── trigers.html       # operations log
    │   ├── addHosUser.html    # admin: add a hospital account
    │   └── message.html       # flash message partial
    └── static/
        └── assets/
            ├── css/theme.css  # design system for the app
            └── vendor/        # Bootstrap, Bootstrap Icons
```

## Setup

1. **Install dependencies**
   ```bash
   cd project
   python -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Create the database**

   Create a MySQL database named `covid` and import the schema:
   ```bash
   mysql -u root -p -e "CREATE DATABASE covid"
   mysql -u root -p covid < covid.sql
   ```
   The app connects via `mysql://root:@localhost/covid` — update `SQLALCHEMY_DATABASE_URI` in `main.py` if your setup differs (e.g. a password on the root user).

3. **Run the app**
   ```bash
   python main.py
   ```
   Visit `http://localhost:5000`.

## Accounts

- **Admin:** username `admin`, password `admin` (hardcoded in `main.py` — change this before deploying anywhere real)
- **Hospital / patient accounts:** created via signup, or by an admin for hospitals

## Known limitations

These predate the UI work and are worth knowing about if this ever goes beyond a local/portfolio project:

- Hospital and admin passwords are compared as plain text (`user.password == password`) even though `werkzeug.security`'s hashing helpers are imported — they're never actually called
- Admin credentials are hardcoded in `main.py`
- `templates/config.json` contains placeholder Gmail credentials that aren't wired into the app — safe to delete
- No CSRF protection on forms
- No `db.create_all()` — the schema has to be imported manually from `covid.sql`

## UI

The interface was redesigned around a single consolidated layout (`layout.html`) and a shared theme (`theme.css`) — a clean, clinical look with blue/teal accents, card-based pages, and status badges (available/low/full) for bed counts, replacing the original stock Bootstrap template and its three duplicated header layouts.

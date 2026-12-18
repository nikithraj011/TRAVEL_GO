# TravelGo –Travel & Booking Website

TravelGo is a complete travel-planning and booking website built with **Python Flask**, **MySQL**, **HTML5, CSS3 and JavaScript**.
Visitors browse destinations and packages, register, send reservation requests and track them in a dashboard.
Administrators manage everything from a separate admin panel.

> **Important:** bookings are **reservation requests**. No payment is collected and nothing is fake-confirmed.
> A booking stays *Pending* until an administrator confirms it.

---

## 1. Features

**Public site:** home page (hero, search, featured destinations, popular packages, why-choose-us, testimonials, call-to-action), destinations with search and country filter, destination details, packages with filters (destination, budget, duration, category), package details with day-wise itinerary, About and Contact pages.

**Users:** register / login / logout (hashed passwords, Flask sessions), booking form with live price estimate, unique booking references, dashboard (total / upcoming / previous bookings, status), booking details, cancel eligible bookings, profile update and password change. Travellers with a **confirmed booking** can rate and review that package (1–5 stars); average ratings show on package cards.

**Admin:** separate login (credentials from `.env`), statistics cards, user management (view, activate/deactivate, delete), destination CRUD with image upload, package CRUD, booking management (search, filter, confirm, reject, change status, approve/decline cancellation requests), contact message management, and review moderation. All long lists are paginated.

**Security:** Werkzeug password hashing, CSRF tokens on every POST form, parameterised SQL everywhere, server-side validation, role checks on every admin route, secrets only in `.env`, safe redirects, validated image uploads, security headers.

---

## 2. Requirements

| Tool | Version |
|------|---------|
| Python | 3.9 or newer |
| MySQL Server | 8.0.16 or newer (CHECK constraints) |
| Visual Studio Code | any recent version (with the *Python* extension) |
| Browser | Chrome, Edge, Firefox or Safari |

---

## 3. Installation (step by step)

### Step 1 – Open the project in VS Code
1. Unzip the project.
2. VS Code → **File → Open Folder…** → choose the `TravelGo` folder.
3. Open the terminal: **Terminal → New Terminal**.

### Step 2 – Create and activate a virtual environment
**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```
If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt: `venv\Scripts\activate.bat`.

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```
In VS Code press `Ctrl+Shift+P` → **Python: Select Interpreter** → choose the interpreter inside `venv`.

### Step 3 – Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 – Install and configure MySQL
1. Install **MySQL Server 8** (https://dev.mysql.com/downloads/mysql/) and remember the `root` password you set.
2. Make sure the MySQL service is running.
3. Create the database, tables and sample data by importing the SQL file:

   **Command line**
   ```bash
   mysql -u root -p < database/travelgo_db.sql
   ```
   **MySQL Workbench:** *File → Open SQL Script…* → choose `database/travelgo_db.sql` → select all (Ctrl+A) → click the ⚡ **Execute** button.

   **No `mysql` command on Windows?** Fill in `.env` first (Step 5), then run: `python import_db.py`

   This creates database `travelgo_db`, all tables, 10 destinations, 16 packages, a demo user, 3 demo bookings, 4 sample reviews and 2 messages.
   > ⚠️ The script drops and recreates the TravelGo tables. Do not re-run it on a database holding data you want to keep.
4. *(Recommended)* Create a dedicated MySQL user instead of using `root`:
   ```sql
   CREATE USER 'travelgo'@'localhost' IDENTIFIED BY 'choose_a_strong_password';
   GRANT ALL PRIVILEGES ON travelgo_db.* TO 'travelgo'@'localhost';
   FLUSH PRIVILEGES;
   ```

### Step 5 – Configure environment variables
Copy `.env.example` to `.env`:
```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```
Edit `.env` and set:

| Variable | Meaning |
|----------|---------|
| `SECRET_KEY` | Long random string. Generate: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | Your MySQL connection (`DB_NAME=travelgo_db`) |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Credentials for `/admin/login` (choose your own!) |
| `ADMIN_PASSWORD_HASH` | *Optional.* A Werkzeug hash used instead of `ADMIN_PASSWORD`. Generate: `python -c "from werkzeug.security import generate_password_hash as g; print(g('your-password'))"` |

The app refuses to start if `SECRET_KEY` is missing. Never commit `.env` (it is in `.gitignore`).

### Step 6 – Run the project
```bash
python app.py
```
Open **http://127.0.0.1:5000** in your browser.
In VS Code you can also press **F5** → *Python File* (with `app.py` open), or use *Run → Start Debugging*.

---

## 4. Accounts for testing

| Role | Login | Password |
|------|-------|----------|
| Admin | `/admin/login` – email from `.env` (`ADMIN_EMAIL`) | `ADMIN_PASSWORD` from `.env` |
| Demo user | `demo@travelgo.com` | `Demo@1234` |

Delete the demo user (Admin → Users) before any real use.

---

## 5. Suggested demo walk-through (for your viva / presentation)
1. Home page → search "Goa" → open **Goa Beach Escape** → read the itinerary.
2. Click **Book Now** → you are asked to log in → register a new account.
3. Fill in the booking form (watch the live price estimate) → submit → note the **booking reference**.
4. Open **Dashboard** → the booking shows as *Pending*.
5. In another browser/private window go to `/admin/login` → **Bookings** → **Confirm**.
6. Refresh the user dashboard → status is now *Confirmed*.
7. As the user, click **Cancel** on a confirmed booking → *Cancellation Requested* → admin approves it.
8. Admin → Destinations → **Add destination** with an image upload.

---

## 6. Project structure
```
TravelGo/
├── app.py              # Application factory, security headers, error pages
├── config.py           # Reads settings from .env
├── import_db.py        # Imports the SQL file without the mysql command
├── database.py         # MySQL connection + parameterised query helpers
├── utils.py            # Validation, CSRF, decorators, upload + template helpers
├── models/             # SQL queries: user, destination, package, booking, contact
├── routes/             # Flask blueprints: main, auth, destinations, packages, bookings, contact, admin
├── templates/          # Jinja2 pages (public, user/, admin/)
├── static/css|js|images
└── database/travelgo_db.sql   # Schema + sample data
```
Database tables: `users`, `destinations`, `packages`, `bookings`, `contact_messages`, `reviews`
(with primary keys, unique constraints, foreign keys, CHECK constraints and indexes).

**Small additions to the specified schema** (so every requested feature works):
`users.is_active` (account management), `destinations.country / short_description / travel_info`, `packages.category / accommodation / transportation` (filters and details pages), `bookings.package_name / destination_name` (history survives deleted packages), and booking status values `Rejected`, `Cancelled`, `Cancellation Requested`.

---

## 7. Images
The project ships with **locally generated illustration images** (`static/images/destinations/*.svg`) so it runs offline with no external dependencies.
To use real photographs: log in as admin → **Destinations → Edit** → upload a PNG/JPG/WEBP image (max 4 MB). You can also upload a package image under **Packages → Edit**. Use photos you own or that are licensed for reuse.

---

## 8. Booking statuses
`Pending` → `Confirmed` / `Rejected` (admin) · users can cancel *Pending* bookings directly (`Cancelled`) and request cancellation of *Confirmed* ones (`Cancellation Requested`, then the admin approves → `Cancelled` or declines → `Confirmed`). Only bookings with a future travel date can be cancelled.

---

## 9. Troubleshooting
| Problem | Fix |
|---------|-----|
| `RuntimeError: SECRET_KEY is missing` | Create `.env` from `.env.example` and set `SECRET_KEY`. |
| `Access denied for user…` | Check `DB_USER` / `DB_PASSWORD` in `.env`. |
| `Unknown database 'travelgo_db'` | Import `database/travelgo_db.sql` (Step 4). |
| `Can't connect to MySQL server` | Start the MySQL service; check `DB_HOST` / `DB_PORT`. |
| `Check constraint…` / syntax errors on import | Upgrade to MySQL 8.0.16 or newer. |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt`. |
| "Your session expired or the form was invalid" | Reload the page and submit again (CSRF token refreshed). |
| Port 5000 already in use | Change the port at the bottom of `app.py`. |

---

## 10. Notes and limitations
* No online payment and no e-mail sending are included (both would need third-party accounts). The booking page states clearly that it is a reservation request.
* Lists load at most the latest 500 records and are split into pages (9 per page publicly, 15 in admin).
* Reviews: one per user per package, only for travellers with a confirmed booking; admins can delete inappropriate reviews.
* For real deployment: set `FLASK_DEBUG=0`, serve with a production server (e.g. Waitress or Gunicorn) behind HTTPS, and set `SESSION_COOKIE_SECURE=1`.
* Testimonials and the contact address on the site are sample content for the academic demo.

**Upgrading from the earlier version?** Re-import the SQL file once so the new `reviews` table is created (this resets sample data).

*Tested with Python 3.12, Flask 3.1, Werkzeug 3.1 and mysql-connector-python on a MySQL-compatible server using an automated end-to-end test run covering registration, login, booking, cancellation, and all admin operations.*

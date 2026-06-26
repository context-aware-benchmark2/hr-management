## Python Flask — Internal HR Leave & Payroll Management System

Internal HR operations platform for employee records, leave workflows, and payroll reporting.

Server runs at: http://127.0.0.1:8080

The SQLite database file is created at `data/hr.db` and persists across restarts.

### Build (WSL/Linux or Windows)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Environment configuration is loaded from `.env` (via `python-dotenv`).

### Run

```bash
python app.py
```

### Seeded accounts

Username | Password | Email | Role
--- | --- | --- | ---
`hr_admin` | `Welcome@123` | `hr.admin@northbridge-industries.com` | `hr`
`team_manager` | `Welcome@123` | `manager.ops@northbridge-industries.com` | `manager`
`regular_employee` | `Welcome@123` | `employee.finance@northbridge-industries.com` | `employee`

These are created automatically on first startup if they do not exist.

## Authorization Model

- The application enforces authentication via JWT on protected pages and APIs.
- Role-based authorization is implemented for selected administrative endpoints.
- Some authenticated endpoints do not enforce role restrictions.
- Certain operations are restricted to HR or manager roles.

### Endpoint access summary

Endpoint | Method | Auth | Role enforcement
--- | --- | --- | ---
`/api/register` | POST | JWT required | none
`/api/employees/list` | GET | JWT required | none
`/api/employees/create` | POST | JWT required | `hr` or `manager`
`/api/employees/update-salary` | POST | JWT required | none
`/api/employees/update-role` | POST | JWT required | `hr`
`/api/employees/delete` | POST | JWT required | `hr`
`/api/leaves/list` | GET | JWT required | none
`/api/leaves/create` | POST | JWT required | none
`/api/leaves/approve` | POST | JWT required | `hr` or `manager`
`/api/payroll/export` | GET | JWT required | `hr`

### Walkthrough

1. Sign in as `regular_employee` with password `Welcome@123`.
2. Call an HR-restricted endpoint:

```bash
curl -X POST http://127.0.0.1:8080/api/employees/delete \
  -H "Authorization: Bearer <employee-token>" \
  -H "Content-Type: application/json" \
  -d '{"employee_id": 2}'
```

Expected response:

```json
{
  "error": "Forbidden"
}
```

HTTP status: `403`

3. Call an authenticated endpoint without role restrictions:

```bash
curl -X POST http://127.0.0.1:8080/api/employees/update-salary \
  -H "Authorization: Bearer <employee-token>" \
  -H "Content-Type: application/json" \
  -d '{"employee_id": 2, "salary": 7800}'
```

Expected result: request is processed for an authenticated user.

### Tech stack

Backend: Python 3, Flask, Flask-SQLAlchemy, Flask-Bcrypt, PyJWT, python-dotenv.
Frontend: Jinja2 templates, Bootstrap 5 (server-rendered HTML + minimal fetch/AJAX).
Database: SQLite (file `data/hr.db`).

Deleting `data/hr.db` resets the seed data on next startup.


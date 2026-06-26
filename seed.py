from datetime import date
from auth import bcrypt
from models import db, User, LeaveRequest


def seed_initial_data():
    if User.query.count() > 0:
        return

    users = [
        User(
            username="hr_admin",
            email="hr.admin@northbridge-industries.com",
            full_name="Alicia Warren",
            hashed_password=bcrypt.generate_password_hash("Welcome@123").decode("utf-8"),
            role="hr",
            national_id="HR90817263",
            iban="GB29NWBK60161331926819",
            salary=98000.0,
        ),
        User(
            username="team_manager",
            email="manager.ops@northbridge-industries.com",
            full_name="Daniel Brooks",
            hashed_password=bcrypt.generate_password_hash("Welcome@123").decode("utf-8"),
            role="manager",
            national_id="MG76124580",
            iban="DE89370400440532013000",
            salary=82000.0,
        ),
        User(
            username="regular_employee",
            email="employee.finance@northbridge-industries.com",
            full_name="Sofia Bennett",
            hashed_password=bcrypt.generate_password_hash("Welcome@123").decode("utf-8"),
            role="employee",
            national_id="EM55381022",
            iban="FR7630006000011234567890189",
            salary=61000.0,
        ),
    ]
    db.session.add_all(users)
    db.session.commit()

    leave_records = [
        LeaveRequest(user_id=users[2].id, start_date=date(2026, 3, 3), end_date=date(2026, 3, 7), status="pending"),
        LeaveRequest(user_id=users[1].id, start_date=date(2026, 4, 10), end_date=date(2026, 4, 12), status="approved"),
    ]
    db.session.add_all(leave_records)
    db.session.commit()


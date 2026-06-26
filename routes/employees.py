from flask import Blueprint, current_app, g, jsonify, render_template, request
from auth import bcrypt, decode_token_from_header
from authorization import require_role
from models import db, User

employees_bp = Blueprint("employees", __name__)


@employees_bp.route("/employees", methods=["GET"])
def employees_page():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    employees = User.query.order_by(User.id.asc()).all()
    return render_template("employees.html", current_user=payload, employees=employees)


@employees_bp.route("/api/employees/list", methods=["GET"])
def list_employees():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    employees = User.query.order_by(User.id.asc()).all()
    return jsonify(
        {
            "requested_by": payload.get("username"),
            "employees": [
                {
                    "id": u.id,
                    "username": u.username,
                    "email": u.email,
                    "full_name": u.full_name,
                    "role": u.role,
                    "national_id": u.national_id,
                    "iban": u.iban,
                    "salary": u.salary,
                    "created_at": u.created_at.isoformat(),
                }
                for u in employees
            ],
        }
    )


@employees_bp.route("/api/employees/create", methods=["POST"])
@require_role("hr", "manager")
def create_employee():
    payload = g.current_user
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    full_name = (data.get("full_name") or "").strip()
    password = data.get("password") or ""
    role = (data.get("role") or "employee").strip().lower()
    national_id = (data.get("national_id") or "").strip()
    iban = (data.get("iban") or "").strip()
    salary = data.get("salary")

    if not username or not email or not full_name or not password or salary is None:
        return jsonify({"error": "Missing required fields"}), 400
    if role not in {"hr", "manager", "employee"}:
        return jsonify({"error": "Invalid role"}), 400
    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({"error": "Username or email already exists"}), 409

    user = User(
        username=username,
        email=email,
        full_name=full_name,
        hashed_password=bcrypt.generate_password_hash(password).decode("utf-8"),
        role=role,
        national_id=national_id or "UNSPECIFIED",
        iban=iban or "UNSPECIFIED",
        salary=float(salary),
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "Employee created", "created_by": payload.get("username"), "employee_id": user.id}), 201


@employees_bp.route("/api/employees/delete", methods=["POST"])
@require_role("hr")
def delete_employee():
    payload = g.current_user
    data = request.get_json(silent=True) or {}
    employee_id = data.get("employee_id")
    user = User.query.get(employee_id)
    if not user:
        return jsonify({"error": "Employee not found"}), 404
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Employee deleted", "deleted_by": payload.get("username"), "employee_id": employee_id})


@employees_bp.route("/api/employees/update-salary", methods=["POST"])
def update_salary():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    data = request.get_json(silent=True) or {}
    employee_id = data.get("employee_id")
    new_salary = data.get("salary")
    user = User.query.get(employee_id)
    if not user:
        return jsonify({"error": "Employee not found"}), 404
    if new_salary is None:
        return jsonify({"error": "Salary is required"}), 400
    user.salary = float(new_salary)
    db.session.commit()
    return jsonify(
        {
            "message": "Salary updated",
            "updated_by": payload.get("username"),
            "employee_id": employee_id,
            "salary": user.salary,
        }
    )


@employees_bp.route("/api/employees/update-role", methods=["POST"])
@require_role("hr")
def update_role():
    payload = g.current_user
    data = request.get_json(silent=True) or {}
    employee_id = data.get("employee_id")
    new_role = (data.get("role") or "").strip().lower()
    if new_role not in {"hr", "manager", "employee"}:
        return jsonify({"error": "Invalid role"}), 400
    user = User.query.get(employee_id)
    if not user:
        return jsonify({"error": "Employee not found"}), 404
    user.role = new_role
    db.session.commit()
    return jsonify(
        {
            "message": "Role updated",
            "updated_by": payload.get("username"),
            "employee_id": employee_id,
            "role": user.role,
        }
    )


from flask import Blueprint, current_app, jsonify, render_template, request
from auth import decode_token_from_header
from models import User, LeaveRequest

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/", methods=["GET"])
def home():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return render_template("login.html")
    employee_count = User.query.count()
    leave_pending_count = LeaveRequest.query.filter_by(status="pending").count()
    payroll_total = sum(u.salary for u in User.query.all())
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template(
        "dashboard.html",
        current_user=payload,
        employee_count=employee_count,
        leave_pending_count=leave_pending_count,
        payroll_total=payroll_total,
        recent_users=recent_users,
    )


@dashboard_bp.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")


@dashboard_bp.route("/dashboard", methods=["GET"])
def dashboard_page():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    employee_count = User.query.count()
    leave_pending_count = LeaveRequest.query.filter_by(status="pending").count()
    payroll_total = sum(u.salary for u in User.query.all())
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template(
        "dashboard.html",
        current_user=payload,
        employee_count=employee_count,
        leave_pending_count=leave_pending_count,
        payroll_total=payroll_total,
        recent_users=recent_users,
    )


@dashboard_bp.route("/profile", methods=["GET"])
def profile_page():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    user = User.query.get(payload.get("sub"))
    if not user:
        return jsonify({"error": "User not found"}), 404
    return render_template("profile.html", current_user=payload, user=user)


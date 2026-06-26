from flask import Blueprint, current_app, g, jsonify, render_template, request
from auth import decode_token_from_header
from authorization import require_role
from models import User

payroll_bp = Blueprint("payroll", __name__)


@payroll_bp.route("/payroll", methods=["GET"])
def payroll_page():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    payroll_users = User.query.order_by(User.full_name.asc()).all()
    total_payroll = sum(u.salary for u in payroll_users)
    return render_template("payroll.html", current_user=payload, payroll_users=payroll_users, total_payroll=total_payroll)


@payroll_bp.route("/api/payroll/export", methods=["GET"])
@require_role("hr")
def export_payroll():
    payload = g.current_user
    users = User.query.order_by(User.id.asc()).all()
    return jsonify(
        {
            "exported_by": payload.get("username"),
            "records": [
                {
                    "id": u.id,
                    "username": u.username,
                    "full_name": u.full_name,
                    "email": u.email,
                    "national_id": u.national_id,
                    "iban": u.iban,
                    "salary": u.salary,
                    "role": u.role,
                    "created_at": u.created_at.isoformat(),
                }
                for u in users
            ],
        }
    )


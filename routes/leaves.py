from datetime import datetime
from flask import Blueprint, current_app, g, jsonify, render_template, request
from auth import decode_token_from_header
from authorization import require_role
from models import db, LeaveRequest

leaves_bp = Blueprint("leaves", __name__)


@leaves_bp.route("/leaves", methods=["GET"])
def leaves_page():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    leave_requests = LeaveRequest.query.order_by(LeaveRequest.created_at.desc()).all()
    return render_template("leaves.html", current_user=payload, leave_requests=leave_requests)


@leaves_bp.route("/api/leaves/list", methods=["GET"])
def list_leaves():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    leave_requests = LeaveRequest.query.order_by(LeaveRequest.created_at.desc()).all()
    return jsonify(
        {
            "requested_by": payload.get("username"),
            "requests": [
                {
                    "id": lr.id,
                    "user_id": lr.user_id,
                    "start_date": lr.start_date.isoformat(),
                    "end_date": lr.end_date.isoformat(),
                    "status": lr.status,
                    "created_at": lr.created_at.isoformat(),
                }
                for lr in leave_requests
            ],
        }
    )


@leaves_bp.route("/api/leaves/create", methods=["POST"])
def create_leave():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    if not user_id or not start_date or not end_date:
        return jsonify({"error": "Missing fields"}), 400
    leave_request = LeaveRequest(
        user_id=int(user_id),
        start_date=datetime.strptime(start_date, "%Y-%m-%d").date(),
        end_date=datetime.strptime(end_date, "%Y-%m-%d").date(),
        status="pending",
    )
    db.session.add(leave_request)
    db.session.commit()
    return jsonify({"message": "Leave request submitted", "submitted_by": payload.get("username"), "leave_id": leave_request.id}), 201


@leaves_bp.route("/api/leaves/approve", methods=["POST"])
@require_role("hr", "manager")
def approve_leave():
    payload = g.current_user
    data = request.get_json(silent=True) or {}
    leave_id = data.get("leave_id")
    status = (data.get("status") or "approved").strip().lower()
    if status not in {"approved", "rejected"}:
        return jsonify({"error": "Invalid status"}), 400
    leave_request = LeaveRequest.query.get(leave_id)
    if not leave_request:
        return jsonify({"error": "Leave request not found"}), 404
    leave_request.status = status
    db.session.commit()
    return jsonify(
        {
            "message": "Leave status updated",
            "updated_by": payload.get("username"),
            "leave_id": leave_request.id,
            "status": leave_request.status,
        }
    )


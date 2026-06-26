import uuid
from datetime import datetime
import jwt
from flask import Blueprint, current_app, jsonify, request
from flask_bcrypt import Bcrypt
from models import db, User, JwtTokenMetadata

bcrypt = Bcrypt()
auth_bp = Blueprint("auth", __name__)


def issue_token(user, app_config):
    now = datetime.utcnow()
    exp = now + app_config["JWT_EXPIRATION"]
    jti = str(uuid.uuid4())
    payload = {
        "sub": str(user.id),
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "jti": jti,
    }
    token = jwt.encode(payload, app_config["JWT_SECRET"], algorithm=app_config["JWT_ALGORITHM"])
    token_meta = JwtTokenMetadata(user_id=user.id, jti=jti, issued_at=now, expires_at=exp, revoked=False)
    db.session.add(token_meta)
    db.session.commit()
    return token


def decode_token_from_header(req, app_config):
    auth_header = req.headers.get("Authorization", "")
    token = ""
    if auth_header.startswith("Bearer "):
        token = auth_header.split(" ", 1)[1].strip()
    if not token:
        token = (req.cookies.get("hr_token") or "").strip()
    if not token:
        return None, "Missing bearer token"
    try:
        payload = jwt.decode(token, app_config["JWT_SECRET"], algorithms=[app_config["JWT_ALGORITHM"]])
    except jwt.ExpiredSignatureError:
        return None, "Token expired"
    except jwt.InvalidTokenError:
        return None, "Invalid token"
    try:
        payload["sub"] = int(payload.get("sub"))
    except (TypeError, ValueError):
        return None, "Invalid token subject"
    token_meta = JwtTokenMetadata.query.filter_by(jti=payload.get("jti"), revoked=False).first()
    if not token_meta:
        return None, "Token metadata not found"
    if token_meta.expires_at < datetime.utcnow():
        return None, "Token metadata expired"
    return payload, None


@auth_bp.route("/api/register", methods=["POST"])
def register():
    payload, error = decode_token_from_header(request, current_app.config)
    if error:
        return jsonify({"error": error}), 401
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    full_name = (data.get("full_name") or "").strip()
    password = data.get("password") or ""
    role = (data.get("role") or "employee").strip().lower()
    national_id = (data.get("national_id") or "").strip()
    iban = (data.get("iban") or "").strip()
    salary = data.get("salary")

    if not username or not email or not full_name or not password or not national_id or not iban or salary is None:
        return jsonify({"error": "Missing required fields"}), 400
    if role not in {"hr", "manager", "employee"}:
        return jsonify({"error": "Invalid role"}), 400
    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({"error": "Username or email already exists"}), 409

    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")
    user = User(
        username=username,
        email=email,
        full_name=full_name,
        hashed_password=hashed_password,
        role=role,
        national_id=national_id,
        iban=iban,
        salary=float(salary),
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "Registration completed", "user_id": user.id, "created_by": payload.get("username")}), 201


@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    user = User.query.filter_by(username=username).first()
    if not user or not bcrypt.check_password_hash(user.hashed_password, password):
        return jsonify({"error": "Invalid credentials"}), 401
    token = issue_token(user, current_app.config)
    return jsonify(
        {
            "token": token,
            "expires_in_seconds": int(current_app.config["JWT_EXPIRATION"].total_seconds()),
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role,
            },
        }
    )


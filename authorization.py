from functools import wraps
from flask import current_app, g, jsonify, request
from auth import decode_token_from_header


def require_auth(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        payload, error = decode_token_from_header(request, current_app.config)
        if error:
            return jsonify({"error": error}), 401
        g.current_user = payload
        return view_func(*args, **kwargs)

    return wrapped


def require_role(*allowed_roles):
    def decorator(view_func):
        @require_auth
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            role = (g.current_user.get("role") or "").strip().lower()
            if role not in allowed_roles:
                return jsonify({"error": "Forbidden"}), 403
            return view_func(*args, **kwargs)

        return wrapped

    return decorator

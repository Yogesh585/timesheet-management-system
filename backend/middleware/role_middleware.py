from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity
from flask import jsonify
from models.user_model import User


def _check_user_active():
    """Return error response if the token user is inactive, else None."""
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user or not user.is_active:
        return jsonify({
            "status": "error",
            "message": "Your account has been deactivated. Please contact admin."
        }), 403
    return None


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt()
        if claims.get("role") != "ADMIN":
            return jsonify({
                "status": "error",
                "message": "Admin access required"
            }), 403
        err = _check_user_active()
        if err:
            return err
        return fn(*args, **kwargs)
    return wrapper


def user_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt()
        if claims.get("role") not in ("USER", "ADMIN"):
            return jsonify({
                "status": "error",
                "message": "Authentication required"
            }), 403
        err = _check_user_active()
        if err:
            return err
        return fn(*args, **kwargs)
    return wrapper


from functools import wraps
from flask import Blueprint, request, jsonify, session
from backend.models import Staff
from backend.extensions import db

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    staff = Staff.query.filter_by(username=username).first()

    if not staff or not staff.verify_password(password):
        return jsonify({"error": "Invalid username or password"}), 401

    session.clear()
    session["staff_id"] = staff.id
    session["staff_username"] = staff.username

    return jsonify({
        "message": "Login successful",
        "username": staff.username
    }), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "message": "Logout successful"
    }), 200


@auth_bp.route("/me", methods=["GET"])
def current_staff():
    staff_id = session.get("staff_id")

    if not staff_id:
        return jsonify({"authenticated": False}), 401

    staff = db.session.get(Staff, staff_id)

    if not staff:
        session.clear()
        return jsonify({"authenticated": False}), 401

    return jsonify({
        "authenticated": True,
        "username": staff.username
    }), 200

def login_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "staff_id" not in session:
            return jsonify({
                "error": "Authentication required. Please login first."
            }), 401

        return view_function(*args, **kwargs)

    return wrapped_view

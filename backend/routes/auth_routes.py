from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt

from models.user_model import User
from models.employee_model import Employee
from models.activity_log_model import ActivityLog
from database.db import db, bcrypt
from utils.response import success_response, error_response
from utils.validators import validate_required, validate_email, validate_password

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    valid, msg = validate_required(data, ["email", "password"])
    if not valid:
        return error_response(msg)

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()

    if not user:
        return error_response("Invalid email or password", 401)

    if not user.is_active:
        return error_response("Account is deactivated. Contact admin.", 401)

    if not bcrypt.check_password_hash(user.password, password):
        return error_response("Invalid email or password", 401)

    # Build additional claims
    additional_claims = {
        "role": user.role,
        "email": user.email,
        "name": user.name
    }

    # Find employee record if exists
    employee = Employee.query.filter_by(user_id=user.id).first()
    if employee:
        additional_claims["employee_id"] = employee.id

    token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims
    )

    # Log activity
    log = ActivityLog(
        user_id=user.id,
        activity="User Login",
        details=f"{user.name} logged in",
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()

    response_data = {
        "token": token,
        "user": user.to_dict(),
        "must_change_password": user.must_change_password
    }

    if employee:
        response_data["employee"] = employee.to_dict()

    return success_response(response_data, "Login successful")


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))

    if not user:
        return error_response("User not found", 404)

    response_data = {"user": user.to_dict()}

    employee = Employee.query.filter_by(user_id=user.id).first()
    if employee:
        response_data["employee"] = employee.to_dict()

    return success_response(response_data)


@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    user_id = get_jwt_identity()
    data = request.get_json()

    valid, msg = validate_required(data, ["current_password", "new_password"])
    if not valid:
        return error_response(msg)

    user = User.query.get(int(user_id))
    if not user:
        return error_response("User not found", 404)

    if not bcrypt.check_password_hash(user.password, data["current_password"]):
        return error_response("Current password is incorrect", 400)

    valid, msg = validate_password(data["new_password"])
    if not valid:
        return error_response(msg)

    if data["current_password"] == data["new_password"]:
        return error_response("New password must be different from the current password", 400)

    user.password = bcrypt.generate_password_hash(data["new_password"]).decode("utf-8")
    user.must_change_password = False

    log = ActivityLog(
        user_id=user.id,
        activity="Password Changed",
        details=f"{user.name} changed their password",
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()

    return success_response({}, "Password changed successfully")


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.get_json()

    valid, msg = validate_required(data, ["email", "employee_id", "new_password"])
    if not valid:
        return error_response(msg)

    user = User.query.filter_by(
        email=data["email"],
        employee_id=data["employee_id"]
    ).first()

    if not user:
        return error_response("No account found with the provided email and employee ID", 404)

    valid, msg = validate_password(data["new_password"])
    if not valid:
        return error_response(msg)

    user.password = bcrypt.generate_password_hash(data["new_password"]).decode("utf-8")
    db.session.commit()

    return success_response(message="Password reset successfully")


@auth_bp.route("/register/admin", methods=["POST"])
def register_admin():
    data = request.get_json()

    valid, msg = validate_required(data, ["name", "email", "password"])
    if not valid:
        return error_response(msg)

    email = data["email"].strip().lower()

    valid, msg = validate_email(email)
    if not valid:
        return error_response(msg)

    valid, msg = validate_password(data["password"])
    if not valid:
        return error_response(msg)

    if User.query.filter_by(email=email).first():
        return error_response("Email already registered", 409)

    employee_id = data.get("admin_id")
    if not employee_id:
        import random
        employee_id = f"ADMIN{random.randint(100, 999)}"

    if User.query.filter_by(employee_id=employee_id).first():
        return error_response("Admin ID already exists", 409)

    user = User(
        employee_id=employee_id,
        name=data["name"],
        email=email,
        password=bcrypt.generate_password_hash(data["password"]).decode("utf-8"),
        role="ADMIN"
    )

    db.session.add(user)
    db.session.commit()

    return success_response({"user": user.to_dict()}, "Admin registered successfully", 201)


@auth_bp.route("/register/user", methods=["POST"])
def register_user():
    data = request.get_json()

    valid, msg = validate_required(data, ["employee_id", "full_name", "email", "password"])
    if not valid:
        return error_response(msg)

    email = data["email"].strip().lower()

    valid, msg = validate_email(email)
    if not valid:
        return error_response(msg)

    valid, msg = validate_password(data["password"])
    if not valid:
        return error_response(msg)

    if User.query.filter_by(email=email).first():
        return error_response("Email already registered", 409)

    if User.query.filter_by(employee_id=data["employee_id"]).first() or Employee.query.filter_by(employee_id=data["employee_id"]).first():
        return error_response("Employee ID already exists", 409)

    user = User(
        employee_id=data["employee_id"],
        name=data["full_name"],
        email=email,
        password=bcrypt.generate_password_hash(data["password"]).decode("utf-8"),
        role="USER"
    )

    db.session.add(user)
    db.session.flush()

    employee = Employee(
        user_id=user.id,
        employee_id=data["employee_id"],
        full_name=data["full_name"],
        email=email,
        mobile=data.get("mobile"),
        department_id=data.get("department_id"),
        designation_id=data.get("designation_id")
    )

    db.session.add(employee)
    db.session.commit()

    return success_response({
        "user": user.to_dict(),
        "employee": employee.to_dict()
    }, "User registered successfully", 201)
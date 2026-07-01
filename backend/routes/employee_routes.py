import os
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename

from models.employee_model import Employee
from models.user_model import User
from models.department_model import Department
from models.designation_model import Designation
from database.db import db, bcrypt
from utils.response import success_response, error_response, paginated_response
from utils.validators import validate_required, validate_email, validate_password
from middleware.role_middleware import admin_required

employee_bp = Blueprint("employee", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# Get All Employees (with search, filter, pagination)
@employee_bp.route("/", methods=["GET"])
@jwt_required()
def get_employees():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    search = request.args.get("search", "")
    department_id = request.args.get("department_id", type=int)
    status = request.args.get("status")

    query = Employee.query

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            db.or_(
                Employee.full_name.ilike(search_filter),
                Employee.email.ilike(search_filter),
                Employee.employee_id.ilike(search_filter),
                Employee.mobile.ilike(search_filter)
            )
        )

    if department_id:
        query = query.filter_by(department_id=department_id)

    if status is not None:
        status_bool = status.lower() in ("true", "1", "active")
        query = query.filter_by(status=status_bool)

    query = query.order_by(Employee.created_at.desc())

    result = paginated_response(query, page, per_page)
    return success_response(result)


# Get Single Employee
@employee_bp.route("/<int:id>", methods=["GET"])
@jwt_required()
def get_employee(id):
    employee = Employee.query.get(id)
    if not employee:
        return error_response("Employee not found", 404)
    return success_response(employee.to_dict())


# Add Employee (Admin Only)
@employee_bp.route("/", methods=["POST"])
@admin_required
def add_employee():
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

    # Check if employee_id or email already exists
    existing = Employee.query.filter(
        db.or_(
            Employee.employee_id == data["employee_id"],
            Employee.email == email
        )
    ).first()

    if existing:
        return error_response("Employee ID or Email already exists", 409)

    # Create Employee
    employee = Employee(
        employee_id=data["employee_id"],
        full_name=data["full_name"],
        email=email,
        mobile=data.get("mobile"),
        department_id=data.get("department_id") or None,
        designation_id=data.get("designation_id") or None,
        joining_date=data.get("joining_date"),
        address=data.get("address")
    )

    db.session.add(employee)
    db.session.flush()  # Get the employee.id

    # Create user account with admin-set temporary password
    user = User(
        employee_id=data["employee_id"],
        name=data["full_name"],
        email=email,
        password=bcrypt.generate_password_hash(data["password"]).decode("utf-8"),
        role="USER",
        must_change_password=True   # Force reset on first login
    )
    db.session.add(user)
    db.session.flush()

    employee.user_id = user.id
    db.session.commit()

    return success_response(employee.to_dict(), "Employee added successfully", 201)


# Update Employee (Admin Only)
@employee_bp.route("/<int:id>", methods=["PUT"])
@admin_required
def update_employee(id):
    employee = Employee.query.get(id)
    if not employee:
        return error_response("Employee not found", 404)

    data = request.get_json()

    if "full_name" in data:
        employee.full_name = data["full_name"]
    if "mobile" in data:
        employee.mobile = data["mobile"]
    if "department_id" in data:
        employee.department_id = data["department_id"]
    if "designation_id" in data:
        employee.designation_id = data["designation_id"]
    if "joining_date" in data:
        employee.joining_date = data["joining_date"]
    if "address" in data:
        employee.address = data["address"]

    # Also update the linked user record
    if employee.user_id:
        user = User.query.get(employee.user_id)
        if user:
            if "full_name" in data:
                user.name = data["full_name"]

    db.session.commit()

    return success_response(employee.to_dict(), "Employee updated successfully")


# Delete Employee (Admin Only - Soft Delete)
@employee_bp.route("/<int:id>", methods=["DELETE"])
@admin_required
def delete_employee(id):
    employee = Employee.query.get(id)
    if not employee:
        return error_response("Employee not found", 404)

    employee.status = False

    # Deactivate user account
    if employee.user_id:
        user = User.query.get(employee.user_id)
        if user:
            user.is_active = False

    db.session.commit()

    return success_response(message="Employee deactivated successfully")


# Toggle Employee Status (Admin Only)
@employee_bp.route("/<int:id>/status", methods=["PATCH"])
@admin_required
def toggle_status(id):
    employee = Employee.query.get(id)
    if not employee:
        return error_response("Employee not found", 404)

    employee.status = not employee.status

    # Toggle user account
    if employee.user_id:
        user = User.query.get(employee.user_id)
        if user:
            user.is_active = employee.status

    db.session.commit()

    status_text = "activated" if employee.status else "deactivated"
    return success_response(employee.to_dict(), f"Employee {status_text} successfully")


# Upload Profile Photo
@employee_bp.route("/<int:id>/photo", methods=["POST"])
@jwt_required()
def upload_photo(id):
    employee = Employee.query.get(id)
    if not employee:
        return error_response("Employee not found", 404)

    if "photo" not in request.files:
        return error_response("No photo file provided")

    file = request.files["photo"]
    if file.filename == "":
        return error_response("No file selected")

    if not allowed_file(file.filename):
        return error_response("File type not allowed. Use: png, jpg, jpeg, gif, webp")

    filename = secure_filename(f"emp_{id}_{file.filename}")
    upload_folder = current_app.config.get("UPLOAD_FOLDER", "uploads")
    os.makedirs(upload_folder, exist_ok=True)
    file.save(os.path.join(upload_folder, filename))

    employee.profile_photo = filename
    db.session.commit()

    return success_response({"photo": filename}, "Photo uploaded successfully")


# Get Departments List
@employee_bp.route("/departments", methods=["GET"])
@jwt_required()
def get_departments():
    departments = Department.query.filter_by(status=True).all()
    return success_response([d.to_dict() for d in departments])


# Get Designations List
@employee_bp.route("/designations", methods=["GET"])
@jwt_required()
def get_designations():
    designations = Designation.query.filter_by(status=True).all()
    return success_response([d.to_dict() for d in designations])
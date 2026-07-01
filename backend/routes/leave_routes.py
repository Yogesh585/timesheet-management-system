from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime
import json

from database.db import db
from models.leave_model import Leave
from models.employee_model import Employee
from utils.response import success_response, error_response, paginated_response
from utils.validators import validate_required, validate_date_range
from middleware.role_middleware import admin_required

leave_bp = Blueprint("leave", __name__)

LEAVE_TYPE_MAP = {
    "Casual Leave": "casual",
    "Sick Leave": "sick",
    "Earned Leave": "earned"
}


# Get Leaves (Admin: all with filters, User: own only)
@leave_bp.route("/", methods=["GET"])
@jwt_required()
def get_leaves():
    claims = get_jwt()
    user_id = get_jwt_identity()
    role = claims.get("role")

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    status = request.args.get("status")
    leave_type = request.args.get("leave_type")
    employee_id = request.args.get("employee_id", type=int)
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    query = Leave.query

    # Users can only see their own leaves
    if role != "ADMIN":
        emp = Employee.query.filter_by(user_id=int(user_id)).first()
        if emp:
            query = query.filter_by(employee_id=emp.id)
        else:
            return success_response({"items": [], "pagination": {"page": 1, "per_page": per_page, "total": 0, "pages": 0}})

    if role == "ADMIN" and employee_id:
        query = query.filter_by(employee_id=employee_id)

    if status:
        query = query.filter_by(status=status)

    if leave_type:
        query = query.filter_by(leave_type=leave_type)

    if date_from:
        query = query.filter(Leave.start_date >= date_from)
    if date_to:
        query = query.filter(Leave.end_date <= date_to)

    query = query.order_by(Leave.created_at.desc())

    result = paginated_response(query, page, per_page)
    return success_response(result)


# Get Single Leave
@leave_bp.route("/<int:id>", methods=["GET"])
@jwt_required()
def get_leave(id):
    leave = Leave.query.get(id)
    if not leave:
        return error_response("Leave request not found", 404)
    return success_response(leave.to_dict())


# Apply Leave (User)
@leave_bp.route("/", methods=["POST"])
@jwt_required()
def apply_leave():
    user_id = get_jwt_identity()
    data = request.get_json()

    valid, msg = validate_required(data, ["leave_type", "start_date", "end_date", "total_days", "description"])
    if not valid:
        return error_response(msg)

    valid, msg = validate_date_range(data["start_date"], data["end_date"])
    if not valid:
        return error_response(msg)

    emp = Employee.query.filter_by(user_id=int(user_id)).first()
    if not emp:
        return error_response("Employee record not found", 404)

    # Check leave balance
    balance = emp.get_leave_balance()
    leave_key = LEAVE_TYPE_MAP.get(data["leave_type"])
    if leave_key and balance.get(leave_key, 0) < int(data["total_days"]):
        return error_response(f"Insufficient {data['leave_type']} balance. Available: {balance.get(leave_key, 0)} days")

    leave = Leave(
        employee_id=emp.id,
        leave_type=data["leave_type"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        total_days=int(data["total_days"]),
        description=data["description"],
        status="Pending"
    )

    db.session.add(leave)
    db.session.commit()

    return success_response(leave.to_dict(), "Leave applied successfully", 201)


# Cancel Leave (User, Pending only)
@leave_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
def cancel_leave(id):
    user_id = get_jwt_identity()
    leave = Leave.query.get(id)

    if not leave:
        return error_response("Leave request not found", 404)

    if leave.status != "Pending":
        return error_response("Only pending leaves can be cancelled", 400)

    emp = Employee.query.filter_by(user_id=int(user_id)).first()
    if not emp or leave.employee_id != emp.id:
        return error_response("Unauthorized", 403)

    db.session.delete(leave)
    db.session.commit()

    return success_response(message="Leave request cancelled")


# Approve Leave (Admin Only)
@leave_bp.route("/<int:id>/approve", methods=["PATCH"])
@admin_required
def approve_leave(id):
    user_id = get_jwt_identity()
    leave = Leave.query.get(id)

    if not leave:
        return error_response("Leave request not found", 404)

    if leave.status != "Pending":
        return error_response("Only pending leaves can be approved", 400)

    data = request.get_json() or {}

    # Deduct leave balance
    emp = Employee.query.get(leave.employee_id)
    if emp:
        balance = emp.get_leave_balance()
        leave_key = LEAVE_TYPE_MAP.get(leave.leave_type)
        if leave_key and leave_key in balance:
            balance[leave_key] = max(0, balance[leave_key] - leave.total_days)
            emp.set_leave_balance(balance)

    leave.status = "Approved"
    leave.admin_description = data.get("admin_description", "")
    leave.reviewed_by = int(user_id)
    leave.reviewed_at = datetime.utcnow()

    db.session.commit()

    return success_response(leave.to_dict(), "Leave approved successfully")


# Reject Leave (Admin Only)
@leave_bp.route("/<int:id>/reject", methods=["PATCH"])
@admin_required
def reject_leave(id):
    user_id = get_jwt_identity()
    leave = Leave.query.get(id)

    if not leave:
        return error_response("Leave request not found", 404)

    if leave.status != "Pending":
        return error_response("Only pending leaves can be rejected", 400)

    data = request.get_json() or {}

    if not data.get("admin_description"):
        return error_response("Admin description is required when rejecting", 400)

    leave.status = "Rejected"
    leave.admin_description = data["admin_description"]
    leave.reviewed_by = int(user_id)
    leave.reviewed_at = datetime.utcnow()

    db.session.commit()

    return success_response(leave.to_dict(), "Leave rejected")


# Get Leave Balance (User)
@leave_bp.route("/balance", methods=["GET"])
@jwt_required()
def get_leave_balance():
    user_id = get_jwt_identity()
    emp = Employee.query.filter_by(user_id=int(user_id)).first()

    if not emp:
        return error_response("Employee record not found", 404)

    return success_response(emp.get_leave_balance())
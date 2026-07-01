from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime

from database.db import db
from models.timesheet_model import Timesheet
from models.employee_model import Employee
from utils.response import success_response, error_response, paginated_response
from utils.validators import validate_required, validate_hours
from middleware.role_middleware import admin_required

timesheet_bp = Blueprint("timesheet", __name__)


# Get Timesheets (Admin: all with filters, User: own only)
@timesheet_bp.route("/", methods=["GET"])
@jwt_required()
def get_timesheets():
    claims = get_jwt()
    user_id = get_jwt_identity()
    role = claims.get("role")

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    search = request.args.get("search", "")
    status = request.args.get("status")
    employee_id = request.args.get("employee_id", type=int)
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    query = Timesheet.query

    # Users can only see their own timesheets
    if role != "ADMIN":
        emp = Employee.query.filter_by(user_id=int(user_id)).first()
        if emp:
            query = query.filter_by(employee_id=emp.id)
        else:
            return success_response({"items": [], "pagination": {"page": 1, "per_page": per_page, "total": 0, "pages": 0}})

    # Admin filters
    if role == "ADMIN" and employee_id:
        query = query.filter_by(employee_id=employee_id)

    if status:
        query = query.filter_by(status=status)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            db.or_(
                Timesheet.project_name.ilike(search_filter),
                Timesheet.task_name.ilike(search_filter),
                Timesheet.description.ilike(search_filter)
            )
        )

    if date_from:
        query = query.filter(Timesheet.work_date >= date_from)
    if date_to:
        query = query.filter(Timesheet.work_date <= date_to)

    query = query.order_by(Timesheet.created_at.desc())

    result = paginated_response(query, page, per_page)
    return success_response(result)


# Get Single Timesheet
@timesheet_bp.route("/<int:id>", methods=["GET"])
@jwt_required()
def get_timesheet(id):
    timesheet = Timesheet.query.get(id)
    if not timesheet:
        return error_response("Timesheet not found", 404)
    return success_response(timesheet.to_dict())


# Create Timesheet (User)
@timesheet_bp.route("/", methods=["POST"])
@jwt_required()
def create_timesheet():
    user_id = get_jwt_identity()
    data = request.get_json()

    valid, msg = validate_required(data, ["project_name", "task_name", "work_date", "hours_worked"])
    if not valid:
        return error_response(msg)

    valid, msg = validate_hours(data["hours_worked"])
    if not valid:
        return error_response(msg)

    # Find employee record for current user
    emp = Employee.query.filter_by(user_id=int(user_id)).first()
    if not emp:
        return error_response("Employee record not found", 404)

    timesheet = Timesheet(
        employee_id=emp.id,
        project_name=data["project_name"],
        task_name=data["task_name"],
        work_date=data["work_date"],
        hours_worked=float(data["hours_worked"]),
        description=data.get("description", ""),
        status="Draft"
    )

    db.session.add(timesheet)
    db.session.commit()

    return success_response(timesheet.to_dict(), "Timesheet created successfully", 201)


# Update Timesheet (User, Draft only)
@timesheet_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
def update_timesheet(id):
    user_id = get_jwt_identity()
    timesheet = Timesheet.query.get(id)

    if not timesheet:
        return error_response("Timesheet not found", 404)

    if timesheet.status != "Draft":
        return error_response("Only draft timesheets can be edited", 400)

    # Verify ownership
    emp = Employee.query.filter_by(user_id=int(user_id)).first()
    if not emp or timesheet.employee_id != emp.id:
        return error_response("Unauthorized", 403)

    data = request.get_json()

    if "project_name" in data:
        timesheet.project_name = data["project_name"]
    if "task_name" in data:
        timesheet.task_name = data["task_name"]
    if "work_date" in data:
        timesheet.work_date = data["work_date"]
    if "hours_worked" in data:
        valid, msg = validate_hours(data["hours_worked"])
        if not valid:
            return error_response(msg)
        timesheet.hours_worked = float(data["hours_worked"])
    if "description" in data:
        timesheet.description = data["description"]

    db.session.commit()

    return success_response(timesheet.to_dict(), "Timesheet updated successfully")


# Delete Timesheet (User, Draft only)
@timesheet_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_timesheet(id):
    user_id = get_jwt_identity()
    timesheet = Timesheet.query.get(id)

    if not timesheet:
        return error_response("Timesheet not found", 404)

    if timesheet.status != "Draft":
        return error_response("Only draft timesheets can be deleted", 400)

    emp = Employee.query.filter_by(user_id=int(user_id)).first()
    if not emp or timesheet.employee_id != emp.id:
        return error_response("Unauthorized", 403)

    db.session.delete(timesheet)
    db.session.commit()

    return success_response(message="Timesheet deleted successfully")


# Submit Timesheet (User, Draft -> Submitted)
@timesheet_bp.route("/<int:id>/submit", methods=["PATCH"])
@jwt_required()
def submit_timesheet(id):
    user_id = get_jwt_identity()
    timesheet = Timesheet.query.get(id)

    if not timesheet:
        return error_response("Timesheet not found", 404)

    if timesheet.status != "Draft":
        return error_response("Only draft timesheets can be submitted", 400)

    emp = Employee.query.filter_by(user_id=int(user_id)).first()
    if not emp or timesheet.employee_id != emp.id:
        return error_response("Unauthorized", 403)

    timesheet.status = "Submitted"
    db.session.commit()

    return success_response(timesheet.to_dict(), "Timesheet submitted successfully")


# Approve Timesheet (Admin Only)
@timesheet_bp.route("/<int:id>/approve", methods=["PATCH"])
@jwt_required()
@admin_required
def approve_timesheet(id):
    user_id = get_jwt_identity()
    timesheet = Timesheet.query.get(id)

    if not timesheet:
        return error_response("Timesheet not found", 404)

    if timesheet.status != "Submitted":
        return error_response("Only submitted timesheets can be approved", 400)

    data = request.get_json() or {}

    timesheet.status = "Approved"
    timesheet.review_comment = data.get("review_comment", "")
    timesheet.reviewed_by = int(user_id)
    timesheet.reviewed_at = datetime.utcnow()

    db.session.commit()

    return success_response(timesheet.to_dict(), "Timesheet approved successfully")


# Reject Timesheet (Admin Only)
@timesheet_bp.route("/<int:id>/reject", methods=["PATCH"])
@jwt_required()
@admin_required
def reject_timesheet(id):
    user_id = get_jwt_identity()
    timesheet = Timesheet.query.get(id)

    if not timesheet:
        return error_response("Timesheet not found", 404)

    if timesheet.status != "Submitted":
        return error_response("Only submitted timesheets can be rejected", 400)

    data = request.get_json() or {}

    if not data.get("review_comment"):
        return error_response("Review comment is required when rejecting", 400)

    timesheet.status = "Rejected"
    timesheet.review_comment = data["review_comment"]
    timesheet.reviewed_by = int(user_id)
    timesheet.reviewed_at = datetime.utcnow()

    db.session.commit()

    return success_response(timesheet.to_dict(), "Timesheet rejected")
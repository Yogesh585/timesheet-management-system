from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func, extract
from datetime import datetime, timedelta

from database.db import db
from models.employee_model import Employee
from models.timesheet_model import Timesheet
from models.leave_model import Leave
from models.activity_log_model import ActivityLog
from utils.response import success_response, error_response

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/admin", methods=["GET"])
@jwt_required()
def admin_dashboard():
    claims = get_jwt()
    if claims.get("role") != "ADMIN":
        return error_response("Admin access required", 403)

    total_employees = Employee.query.count()
    active_employees = Employee.query.filter_by(status=True).count()
    total_timesheets = Timesheet.query.count()
    pending_timesheets = Timesheet.query.filter_by(status="Submitted").count()
    approved_timesheets = Timesheet.query.filter_by(status="Approved").count()
    rejected_timesheets = Timesheet.query.filter_by(status="Rejected").count()
    draft_timesheets = Timesheet.query.filter_by(status="Draft").count()
    leave_requests = Leave.query.filter_by(status="Pending").count()
    approved_leaves = Leave.query.filter_by(status="Approved").count()
    total_leaves = Leave.query.count()

    # Weekly working hours (last 7 days)
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=6)
    weekly_hours = []
    weekly_labels = []
    for i in range(7):
        day = week_ago + timedelta(days=i)
        hours = db.session.query(
            func.coalesce(func.sum(Timesheet.hours_worked), 0)
        ).filter(Timesheet.work_date == day).scalar()
        weekly_hours.append(float(hours))
        weekly_labels.append(day.strftime("%a"))

    # Leave statistics
    leave_stats = {
        "Pending": Leave.query.filter_by(status="Pending").count(),
        "Approved": Leave.query.filter_by(status="Approved").count(),
        "Rejected": Leave.query.filter_by(status="Rejected").count()
    }

    # Employee productivity (top 5 by hours this month)
    month_start = today.replace(day=1)
    productivity = db.session.query(
        Employee.full_name,
        func.coalesce(func.sum(Timesheet.hours_worked), 0).label("total_hours")
    ).join(Timesheet, Employee.id == Timesheet.employee_id).filter(
        Timesheet.work_date >= month_start,
        Timesheet.status.in_(["Approved", "Submitted"])
    ).group_by(Employee.id).order_by(
        func.sum(Timesheet.hours_worked).desc()
    ).limit(5).all()

    productivity_data = {
        "labels": [p[0] for p in productivity],
        "data": [float(p[1]) for p in productivity]
    }

    # Recent activities
    recent_activities = ActivityLog.query.order_by(
        ActivityLog.created_at.desc()
    ).limit(10).all()

    return success_response({
        "stats": {
            "totalEmployees": total_employees,
            "activeEmployees": active_employees,
            "totalTimesheets": total_timesheets,
            "pendingTimesheets": pending_timesheets,
            "approvedTimesheets": approved_timesheets,
            "rejectedTimesheets": rejected_timesheets,
            "draftTimesheets": draft_timesheets,
            "leaveRequests": leave_requests,
            "approvedLeaves": approved_leaves,
            "totalLeaves": total_leaves
        },
        "charts": {
            "weeklyHours": {
                "labels": weekly_labels,
                "data": weekly_hours
            },
            "leaveStats": leave_stats,
            "timesheetStatus": {
                "Approved": approved_timesheets,
                "Submitted": pending_timesheets,
                "Rejected": rejected_timesheets,
                "Draft": draft_timesheets
            },
            "productivity": productivity_data
        },
        "recentActivities": [a.to_dict() for a in recent_activities]
    })


@dashboard_bp.route("/user", methods=["GET"])
@jwt_required()
def user_dashboard():
    user_id = get_jwt_identity()

    emp = Employee.query.filter_by(user_id=int(user_id)).first()
    if not emp:
        return error_response("Employee record not found", 404)

    # Timesheet stats
    total_hours = db.session.query(
        func.coalesce(func.sum(Timesheet.hours_worked), 0)
    ).filter_by(employee_id=emp.id).scalar()

    submitted = Timesheet.query.filter_by(employee_id=emp.id, status="Submitted").count()
    approved = Timesheet.query.filter_by(employee_id=emp.id, status="Approved").count()
    pending = Timesheet.query.filter_by(employee_id=emp.id, status="Draft").count()
    rejected = Timesheet.query.filter_by(employee_id=emp.id, status="Rejected").count()

    # Leave stats
    leave_balance = emp.get_leave_balance()
    total_leave_balance = sum(leave_balance.values())
    leave_requests = Leave.query.filter_by(employee_id=emp.id, status="Pending").count()

    # Monthly work hours (last 6 months)
    today = datetime.utcnow().date()
    monthly_hours = []
    monthly_labels = []
    for i in range(5, -1, -1):
        month = today.month - i
        year = today.year
        if month <= 0:
            month += 12
            year -= 1
        hours = db.session.query(
            func.coalesce(func.sum(Timesheet.hours_worked), 0)
        ).filter(
            Timesheet.employee_id == emp.id,
            extract("month", Timesheet.work_date) == month,
            extract("year", Timesheet.work_date) == year
        ).scalar()
        monthly_hours.append(float(hours))
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        monthly_labels.append(month_names[month - 1])

    # Leave summary
    leave_summary = {
        "Casual Leave": Leave.query.filter_by(employee_id=emp.id, leave_type="Casual Leave", status="Approved").count(),
        "Sick Leave": Leave.query.filter_by(employee_id=emp.id, leave_type="Sick Leave", status="Approved").count(),
        "Earned Leave": Leave.query.filter_by(employee_id=emp.id, leave_type="Earned Leave", status="Approved").count(),
        "Work From Home": Leave.query.filter_by(employee_id=emp.id, leave_type="Work From Home", status="Approved").count()
    }

    return success_response({
        "stats": {
            "totalHours": float(total_hours),
            "submitted": submitted,
            "approved": approved,
            "pending": pending,
            "rejected": rejected,
            "leaveBalance": total_leave_balance,
            "leaveRequests": leave_requests
        },
        "charts": {
            "monthlyHours": {
                "labels": monthly_labels,
                "data": monthly_hours
            },
            "leaveSummary": leave_summary,
            "leaveBalance": leave_balance
        },
        "employee": emp.to_dict()
    })
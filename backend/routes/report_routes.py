import io
from flask import Blueprint, request, send_file
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from datetime import datetime

from database.db import db
from models.employee_model import Employee
from models.timesheet_model import Timesheet
from models.leave_model import Leave
from models.department_model import Department
from utils.response import success_response, error_response
from middleware.role_middleware import admin_required

report_bp = Blueprint("report", __name__)


# Employee Report
@report_bp.route("/employees", methods=["GET"])
@admin_required
def employee_report():
    department_id = request.args.get("department_id", type=int)

    query = Employee.query
    if department_id:
        query = query.filter_by(department_id=department_id)

    employees = query.all()

    data = []
    for emp in employees:
        total_hours = db.session.query(
            func.coalesce(func.sum(Timesheet.hours_worked), 0)
        ).filter_by(employee_id=emp.id, status="Approved").scalar()

        total_leaves = db.session.query(
            func.coalesce(func.sum(Leave.total_days), 0)
        ).filter_by(employee_id=emp.id, status="Approved").scalar()

        item = emp.to_dict()
        item["total_hours"] = float(total_hours)
        item["total_leaves"] = int(total_leaves)
        data.append(item)

    return success_response(data)


# Timesheet Report
@report_bp.route("/timesheets", methods=["GET"])
@admin_required
def timesheet_report():
    employee_id = request.args.get("employee_id", type=int)
    department_id = request.args.get("department_id", type=int)
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    status = request.args.get("status")

    query = Timesheet.query

    if employee_id:
        query = query.filter_by(employee_id=employee_id)

    if department_id:
        query = query.join(Employee).filter(Employee.department_id == department_id)

    if date_from:
        query = query.filter(Timesheet.work_date >= date_from)
    if date_to:
        query = query.filter(Timesheet.work_date <= date_to)
    if status:
        query = query.filter_by(status=status)

    timesheets = query.order_by(Timesheet.work_date.desc()).all()

    return success_response([t.to_dict() for t in timesheets])


# Leave Report
@report_bp.route("/leaves", methods=["GET"])
@admin_required
def leave_report():
    employee_id = request.args.get("employee_id", type=int)
    department_id = request.args.get("department_id", type=int)
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    status = request.args.get("status")

    query = Leave.query

    if employee_id:
        query = query.filter_by(employee_id=employee_id)

    if department_id:
        query = query.join(Employee).filter(Employee.department_id == department_id)

    if date_from:
        query = query.filter(Leave.start_date >= date_from)
    if date_to:
        query = query.filter(Leave.end_date <= date_to)
    if status:
        query = query.filter_by(status=status)

    leaves = query.order_by(Leave.created_at.desc()).all()

    return success_response([l.to_dict() for l in leaves])


# Productivity Report
@report_bp.route("/productivity", methods=["GET"])
@admin_required
def productivity_report():
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    department_id = request.args.get("department_id", type=int)

    query = db.session.query(
        Employee.id,
        Employee.full_name,
        Employee.employee_id,
        func.coalesce(func.sum(Timesheet.hours_worked), 0).label("total_hours"),
        func.count(Timesheet.id).label("total_entries")
    ).outerjoin(Timesheet, Employee.id == Timesheet.employee_id)

    if date_from:
        query = query.filter(Timesheet.work_date >= date_from)
    if date_to:
        query = query.filter(Timesheet.work_date <= date_to)
    if department_id:
        query = query.filter(Employee.department_id == department_id)

    results = query.group_by(Employee.id).order_by(
        func.sum(Timesheet.hours_worked).desc()
    ).all()

    data = []
    for r in results:
        data.append({
            "employee_id": r.employee_id,
            "full_name": r.full_name,
            "total_hours": float(r.total_hours),
            "total_entries": r.total_entries,
            "avg_hours": round(float(r.total_hours) / max(r.total_entries, 1), 1)
        })

    return success_response(data)


# Export Excel
@report_bp.route("/export/excel/<report_type>", methods=["GET"])
@admin_required
def export_excel(report_type):
    try:
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active

        if report_type == "employees":
            ws.title = "Employee Report"
            ws.append(["Employee ID", "Name", "Email", "Mobile", "Department", "Designation", "Status"])
            employees = Employee.query.all()
            for emp in employees:
                ws.append([
                    emp.employee_id, emp.full_name, emp.email, emp.mobile,
                    emp.department.department_name if emp.department else "",
                    emp.designation.designation_name if emp.designation else "",
                    "Active" if emp.status else "Inactive"
                ])

        elif report_type == "timesheets":
            ws.title = "Timesheet Report"
            ws.append(["ID", "Employee", "Project", "Task", "Date", "Hours", "Status"])
            date_from = request.args.get("date_from")
            date_to = request.args.get("date_to")
            query = Timesheet.query
            if date_from:
                query = query.filter(Timesheet.work_date >= date_from)
            if date_to:
                query = query.filter(Timesheet.work_date <= date_to)
            timesheets = query.order_by(Timesheet.work_date.desc()).all()
            for t in timesheets:
                ws.append([
                    t.id, t.employee.full_name if t.employee else "",
                    t.project_name, t.task_name,
                    t.work_date.strftime("%Y-%m-%d") if t.work_date else "",
                    t.hours_worked, t.status
                ])

        elif report_type == "leaves":
            ws.title = "Leave Report"
            ws.append(["ID", "Employee", "Type", "From", "To", "Days", "Status"])
            leaves = Leave.query.order_by(Leave.created_at.desc()).all()
            for l in leaves:
                ws.append([
                    l.id, l.employee.full_name if l.employee else "",
                    l.leave_type,
                    l.start_date.strftime("%Y-%m-%d") if l.start_date else "",
                    l.end_date.strftime("%Y-%m-%d") if l.end_date else "",
                    l.total_days, l.status
                ])

        else:
            return error_response("Invalid report type", 400)

        # Style header row
        from openpyxl.styles import Font, PatternFill
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill

        # Auto-adjust column widths
        for col in ws.columns:
            max_length = 0
            column_letter = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            ws.column_dimensions[column_letter].width = min(max_length + 4, 50)

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        return send_file(
            output,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f"{report_type}_report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        )

    except Exception as e:
        return error_response(f"Export failed: {str(e)}", 500)


# Export PDF
@report_bp.route("/export/pdf/<report_type>", methods=["GET"])
@admin_required
def export_pdf(report_type):
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, landscape
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch

        output = io.BytesIO()
        doc = SimpleDocTemplate(output, pagesize=landscape(letter))
        styles = getSampleStyleSheet()
        elements = []

        # Title
        title = Paragraph(f"<b>{report_type.title()} Report</b>", styles["Title"])
        elements.append(title)
        elements.append(Spacer(1, 0.3 * inch))

        subtitle = Paragraph(
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            styles["Normal"]
        )
        elements.append(subtitle)
        elements.append(Spacer(1, 0.3 * inch))

        if report_type == "employees":
            data = [["Employee ID", "Name", "Email", "Department", "Status"]]
            employees = Employee.query.all()
            for emp in employees:
                data.append([
                    emp.employee_id, emp.full_name, emp.email,
                    emp.department.department_name if emp.department else "-",
                    "Active" if emp.status else "Inactive"
                ])

        elif report_type == "timesheets":
            data = [["ID", "Employee", "Project", "Task", "Date", "Hours", "Status"]]
            date_from = request.args.get("date_from")
            date_to = request.args.get("date_to")
            query = Timesheet.query
            if date_from:
                query = query.filter(Timesheet.work_date >= date_from)
            if date_to:
                query = query.filter(Timesheet.work_date <= date_to)
            timesheets = query.order_by(Timesheet.work_date.desc()).all()
            for t in timesheets:
                data.append([
                    str(t.id),
                    t.employee.full_name if t.employee else "-",
                    t.project_name[:20], t.task_name[:20],
                    t.work_date.strftime("%Y-%m-%d") if t.work_date else "-",
                    str(t.hours_worked), t.status
                ])

        elif report_type == "leaves":
            data = [["ID", "Employee", "Type", "From", "To", "Days", "Status"]]
            leaves = Leave.query.order_by(Leave.created_at.desc()).all()
            for l in leaves:
                data.append([
                    str(l.id),
                    l.employee.full_name if l.employee else "-",
                    l.leave_type,
                    l.start_date.strftime("%Y-%m-%d") if l.start_date else "-",
                    l.end_date.strftime("%Y-%m-%d") if l.end_date else "-",
                    str(l.total_days), l.status
                ])

        else:
            return error_response("Invalid report type", 400)

        if len(data) > 1:
            table = Table(data, repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
                ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#E2E8F0")),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")])
            ]))
            elements.append(table)
        else:
            elements.append(Paragraph("No data found for the selected filters.", styles["Normal"]))

        doc.build(elements)
        output.seek(0)

        return send_file(
            output,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"{report_type}_report_{datetime.now().strftime('%Y%m%d')}.pdf"
        )

    except Exception as e:
        return error_response(f"Export failed: {str(e)}", 500)

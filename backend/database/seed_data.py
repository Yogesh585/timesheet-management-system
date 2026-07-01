import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from database.db import db, bcrypt
from models.user_model import User
from models.department_model import Department
from models.designation_model import Designation
from models.employee_model import Employee
from models.timesheet_model import Timesheet
from models.leave_model import Leave
from datetime import datetime, timedelta
import json


def seed():
    with app.app_context():

        # ---- Departments ----
        departments = ["Engineering", "Marketing", "Human Resources", "Finance", "Operations"]
        dept_objects = {}
        for dept_name in departments:
            existing = Department.query.filter_by(department_name=dept_name).first()
            if not existing:
                d = Department(department_name=dept_name)
                db.session.add(d)
                db.session.flush()
                dept_objects[dept_name] = d
                print(f"✓ Department: {dept_name}")
            else:
                dept_objects[dept_name] = existing

        # ---- Designations ----
        designations = ["Software Engineer", "Senior Engineer", "Manager", "Team Lead", "Analyst"]
        desig_objects = {}
        for desig_name in designations:
            existing = Designation.query.filter_by(designation_name=desig_name).first()
            if not existing:
                d = Designation(designation_name=desig_name)
                db.session.add(d)
                db.session.flush()
                desig_objects[desig_name] = d
                print(f"✓ Designation: {desig_name}")
            else:
                desig_objects[desig_name] = existing

        db.session.commit()

        # ---- Admin User ----
        admin_existing = User.query.filter_by(email="admin@gmail.com").first()
        if not admin_existing:
            admin = User(
                employee_id="ADMIN001",
                name="Administrator",
                email="admin@gmail.com",
                password=bcrypt.generate_password_hash("Admin@123").decode("utf-8"),
                role="ADMIN"
            )
            db.session.add(admin)
            db.session.commit()
            print("✓ Admin user created (admin@gmail.com / Admin@123)")
        else:
            print("→ Admin already exists")

        # ---- Sample Employees ----
        sample_employees = [
            {
                "employee_id": "EMP001",
                "full_name": "John Smith",
                "email": "john@gmail.com",
                "mobile": "9876543210",
                "department": "Engineering",
                "designation": "Software Engineer",
                "joining_date": "2024-01-15"
            },
            {
                "employee_id": "EMP002",
                "full_name": "Jane Cooper",
                "email": "jane@gmail.com",
                "mobile": "9876543211",
                "department": "Engineering",
                "designation": "Senior Engineer",
                "joining_date": "2023-06-20"
            },
            {
                "employee_id": "EMP003",
                "full_name": "Robert Johnson",
                "email": "robert@gmail.com",
                "mobile": "9876543212",
                "department": "Marketing",
                "designation": "Manager",
                "joining_date": "2023-03-10"
            },
            {
                "employee_id": "EMP004",
                "full_name": "Emily Davis",
                "email": "emily@gmail.com",
                "mobile": "9876543213",
                "department": "Human Resources",
                "designation": "Team Lead",
                "joining_date": "2024-02-01"
            },
            {
                "employee_id": "EMP005",
                "full_name": "Michael Wilson",
                "email": "michael@gmail.com",
                "mobile": "9876543214",
                "department": "Finance",
                "designation": "Analyst",
                "joining_date": "2024-04-15"
            }
        ]

        for emp_data in sample_employees:
            existing_emp = Employee.query.filter_by(email=emp_data["email"]).first()
            if existing_emp:
                print(f"→ Employee {emp_data['full_name']} already exists")
                continue

            # Create user account first
            user = User(
                employee_id=emp_data["employee_id"],
                name=emp_data["full_name"],
                email=emp_data["email"],
                password=bcrypt.generate_password_hash("User@123").decode("utf-8"),
                role="USER"
            )
            db.session.add(user)
            db.session.flush()

            dept = dept_objects.get(emp_data["department"])
            desig = desig_objects.get(emp_data["designation"])

            employee = Employee(
                user_id=user.id,
                employee_id=emp_data["employee_id"],
                full_name=emp_data["full_name"],
                email=emp_data["email"],
                mobile=emp_data["mobile"],
                department_id=dept.id if dept else None,
                designation_id=desig.id if desig else None,
                joining_date=datetime.strptime(emp_data["joining_date"], "%Y-%m-%d").date(),
                leave_balance=json.dumps({"casual": 12, "sick": 6, "earned": 15})
            )
            db.session.add(employee)
            db.session.flush()
            print(f"✓ Employee: {emp_data['full_name']} ({emp_data['email']} / User@123)")

        db.session.commit()

        # ---- Sample Timesheets ----
        employees = Employee.query.all()
        if Timesheet.query.count() == 0 and employees:
            projects = ["Project Alpha", "Project Beta", "Project Gamma", "Internal Tools", "Client Portal"]
            tasks = ["Backend Development", "Frontend Development", "API Integration", "Bug Fixing", "Code Review",
                     "Database Design", "Testing", "Documentation", "Deployment", "UI Design"]
            statuses = ["Draft", "Submitted", "Approved", "Rejected"]

            today = datetime.utcnow().date()

            for emp in employees:
                for i in range(8):
                    work_date = today - timedelta(days=i)
                    if work_date.weekday() >= 5:  # Skip weekends
                        continue
                    status = statuses[i % 4]
                    ts = Timesheet(
                        employee_id=emp.id,
                        project_name=projects[i % len(projects)],
                        task_name=tasks[i % len(tasks)],
                        work_date=work_date,
                        hours_worked=round(6 + (i % 4) * 0.5, 1),
                        description=f"Worked on {tasks[i % len(tasks)].lower()} for {projects[i % len(projects)]}",
                        status=status,
                        review_comment="Good work!" if status == "Approved" else ("Needs revision" if status == "Rejected" else None)
                    )
                    db.session.add(ts)

            db.session.commit()
            print(f"✓ Sample timesheets created")

        # ---- Sample Leaves ----
        if Leave.query.count() == 0 and employees:
            leave_samples = [
                {"type": "Casual Leave", "days": 2, "status": "Approved", "description": "Personal work"},
                {"type": "Sick Leave", "days": 1, "status": "Pending", "description": "Feeling unwell"},
                {"type": "Earned Leave", "days": 5, "status": "Pending", "description": "Family vacation"},
            ]

            for i, emp in enumerate(employees[:3]):
                sample = leave_samples[i % len(leave_samples)]
                start = today + timedelta(days=i * 3 + 1)
                leave = Leave(
                    employee_id=emp.id,
                    leave_type=sample["type"],
                    start_date=start,
                    end_date=start + timedelta(days=sample["days"] - 1),
                    total_days=sample["days"],
                    description=sample["description"],
                    status=sample["status"],
                    admin_description="Approved by admin" if sample["status"] == "Approved" else None
                )
                db.session.add(leave)

            db.session.commit()
            print(f"✓ Sample leaves created")

        print("\n✅ Seed data complete!")
        print("\n📋 Login Credentials:")
        print("  Admin: admin@gmail.com / Admin@123")
        print("  User:  john@gmail.com  / User@123")
        print("  User:  jane@gmail.com  / User@123")


if __name__ == "__main__":
    seed()
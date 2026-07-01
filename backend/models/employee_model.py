from database.db import db
from datetime import datetime
import json


class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mobile = db.Column(db.String(15))

    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))
    designation_id = db.Column(db.Integer, db.ForeignKey("designations.id"))

    joining_date = db.Column(db.Date)
    address = db.Column(db.Text)
    profile_photo = db.Column(db.String(255))
    status = db.Column(db.Boolean, default=True)

    # Leave balance stored as JSON: {"casual": 12, "sick": 6, "earned": 15, "wfh": 12}
    leave_balance = db.Column(db.Text, default='{"casual": 12, "sick": 6, "earned": 15}')

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = db.relationship("User", backref="employee", foreign_keys=[user_id])
    timesheets = db.relationship("Timesheet", backref="employee", lazy=True)
    leaves = db.relationship("Leave", backref="employee", lazy=True)

    def get_leave_balance(self):
        try:
            return json.loads(self.leave_balance) if self.leave_balance else {"casual": 12, "sick": 6, "earned": 15}
        except (json.JSONDecodeError, TypeError):
            return {"casual": 12, "sick": 6, "earned": 15}

    def set_leave_balance(self, balance_dict):
        self.leave_balance = json.dumps(balance_dict)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "employee_id": self.employee_id,
            "full_name": self.full_name,
            "email": self.email,
            "mobile": self.mobile,
            "department_id": self.department_id,
            "department_name": self.department.department_name if self.department else None,
            "designation_id": self.designation_id,
            "designation_name": self.designation.designation_name if self.designation else None,
            "joining_date": self.joining_date.strftime("%Y-%m-%d") if self.joining_date else None,
            "address": self.address,
            "profile_photo": self.profile_photo,
            "status": self.status,
            "leave_balance": self.get_leave_balance(),
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None
        }
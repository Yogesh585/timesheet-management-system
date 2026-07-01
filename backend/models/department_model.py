from database.db import db
from datetime import datetime


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    department_name = db.Column(db.String(100), unique=True, nullable=False)
    status = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    employees = db.relationship("Employee", backref="department", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "department_name": self.department_name,
            "status": self.status,
            "employee_count": len(self.employees) if self.employees else 0,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None
        }
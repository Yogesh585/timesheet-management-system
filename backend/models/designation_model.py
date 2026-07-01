from database.db import db
from datetime import datetime


class Designation(db.Model):
    __tablename__ = "designations"

    id = db.Column(db.Integer, primary_key=True)
    designation_name = db.Column(db.String(100), unique=True, nullable=False)
    status = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    employees = db.relationship("Employee", backref="designation", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "designation_name": self.designation_name,
            "status": self.status,
            "employee_count": len(self.employees) if self.employees else 0,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None
        }
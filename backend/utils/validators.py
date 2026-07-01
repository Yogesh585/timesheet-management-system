import re
from datetime import datetime


def validate_required(data, fields):
    missing = []
    for field in fields:
        if field not in data or data[field] is None or str(data[field]).strip() == "":
            missing.append(field)
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"
    return True, None


def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Invalid email format"
    return True, None


def validate_hours(hours):
    try:
        hours = float(hours)
        if hours <= 0:
            return False, "Hours must be greater than 0"
        if hours > 24:
            return False, "Hours cannot exceed 24"
        return True, None
    except (ValueError, TypeError):
        return False, "Invalid hours value"


def validate_date_range(start_date, end_date):
    try:
        if isinstance(start_date, str):
            start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        if isinstance(end_date, str):
            end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

        if start_date > end_date:
            return False, "Start date cannot be after end date"
        return True, None
    except (ValueError, TypeError):
        return False, "Invalid date format. Use YYYY-MM-DD"


def validate_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    if not re.search(r'[!@#$%^&*(),.?\":{}|<>]', password):
        return False, "Password must contain at least one special character"
    return True, None

import os
from flask import Blueprint, request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename

from database.db import db
from models.employee_model import Employee
from models.user_model import User
from utils.response import success_response, error_response

profile_bp = Blueprint("profile", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# Get Own Profile
@profile_bp.route("/", methods=["GET"])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))

    if not user:
        return error_response("User not found", 404)

    response = {"user": user.to_dict()}

    emp = Employee.query.filter_by(user_id=user.id).first()
    if emp:
        response["employee"] = emp.to_dict()

    return success_response(response)


# Update Own Profile
@profile_bp.route("/", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))

    if not user:
        return error_response("User not found", 404)

    data = request.get_json()

    emp = Employee.query.filter_by(user_id=user.id).first()

    if emp:
        if "full_name" in data:
            emp.full_name = data["full_name"]
            user.name = data["full_name"]
        if "mobile" in data:
            emp.mobile = data["mobile"]
        if "address" in data:
            emp.address = data["address"]

    db.session.commit()

    response = {"user": user.to_dict()}
    if emp:
        response["employee"] = emp.to_dict()

    return success_response(response, "Profile updated successfully")


# Upload Profile Photo
@profile_bp.route("/photo", methods=["POST"])
@jwt_required()
def upload_photo():
    user_id = get_jwt_identity()
    emp = Employee.query.filter_by(user_id=int(user_id)).first()

    if not emp:
        return error_response("Employee record not found", 404)

    if "photo" not in request.files:
        return error_response("No photo file provided")

    file = request.files["photo"]
    if file.filename == "":
        return error_response("No file selected")

    if not allowed_file(file.filename):
        return error_response("File type not allowed. Use: png, jpg, jpeg, gif, webp")

    filename = secure_filename(f"profile_{emp.id}_{file.filename}")
    upload_folder = current_app.config.get("UPLOAD_FOLDER", "uploads")
    os.makedirs(upload_folder, exist_ok=True)
    file.save(os.path.join(upload_folder, filename))

    emp.profile_photo = filename
    db.session.commit()

    return success_response({"photo": filename}, "Photo uploaded successfully")

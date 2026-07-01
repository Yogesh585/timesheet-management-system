import os
from flask import Flask, send_from_directory, send_file, redirect
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt

from config import Config
from database.db import db, bcrypt

# Models
from models.user_model import User
from models.department_model import Department
from models.designation_model import Designation
from models.employee_model import Employee
from models.timesheet_model import Timesheet
from models.leave_model import Leave
from models.activity_log_model import ActivityLog

# Routes
from routes.auth_routes import auth_bp
from routes.employee_routes import employee_bp
from routes.timesheet_routes import timesheet_bp
from routes.leave_routes import leave_bp
from routes.dashboard_routes import dashboard_bp
from routes.profile_routes import profile_bp
from routes.report_routes import report_bp

# Flask App
app = Flask(__name__)

# Frontend directory (sibling to backend/)
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")

# Enable CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Load Config
app.config.from_object(Config)

# Initialize Extensions
db.init_app(app)
bcrypt.init_app(app)

jwt = JWTManager()
jwt.init_app(app)

# Ensure upload folder exists
os.makedirs(app.config.get("UPLOAD_FOLDER", "uploads"), exist_ok=True)

# JWT Error Handlers
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return {"status": "error", "message": "Token has expired"}, 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return {"status": "error", "message": "Invalid token"}, 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return {"status": "error", "message": "Authorization token is missing"}, 401

# Block deactivated users on ALL jwt_required routes
@jwt.token_in_blocklist_loader
def check_if_user_active(jwt_header, jwt_payload):
    from models.user_model import User
    user_id = jwt_payload.get("sub")
    if user_id:
        user = User.query.get(int(user_id))
        if user and not user.is_active:
            return True   # treat as blocklisted → 401
    return False

# Create Tables
with app.app_context():
    try:
        db.create_all()
        print("✅ Database tables created/verified successfully")
    except Exception as e:
        print(f"⚠️  Database connection warning: {e}")
        print("   Server will start anyway. Ensure PostgreSQL is running.")

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(employee_bp, url_prefix="/api/employees")
app.register_blueprint(timesheet_bp, url_prefix="/api/timesheets")
app.register_blueprint(leave_bp, url_prefix="/api/leaves")
app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
app.register_blueprint(profile_bp, url_prefix="/api/profile")
app.register_blueprint(report_bp, url_prefix="/api/reports")

# ── Swagger / Flasgger ───────────────────────────────────────────────────────
try:
    from flasgger import Swagger
    from swagger_config import SWAGGER_CONFIG, SWAGGER_TEMPLATE

    swagger = Swagger(app, config=SWAGGER_CONFIG, template=SWAGGER_TEMPLATE)
    print("✅ Swagger UI available at http://localhost:5000/swagger/")
except ImportError:
    print("⚠️  flasgger not installed. Run: pip install flasgger")
# ─────────────────────────────────────────────────────────────────────────────

# Serve uploaded files
@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    upload_folder = app.config.get("UPLOAD_FOLDER", "uploads")
    return send_from_directory(upload_folder, filename)

# ── Frontend Static File Serving ─────────────────────────────────────────────
# Serves all frontend HTML, CSS, JS, images from the frontend/ directory.
# Access the app at http://127.0.0.1:5000/

@app.route("/")
def home():
    """Serve the frontend landing page."""
    return send_file(os.path.join(FRONTEND_DIR, "index.html"))

@app.route("/<path:filename>")
def serve_frontend(filename):
    """Serve any static frontend file (HTML, CSS, JS, images, etc.)."""
    file_path = os.path.join(FRONTEND_DIR, filename)
    if os.path.isfile(file_path):
        return send_from_directory(FRONTEND_DIR, filename)
    # If file not found, serve index.html for SPA-style routing
    return send_file(os.path.join(FRONTEND_DIR, "index.html")), 404
# ─────────────────────────────────────────────────────────────────────────────

# Run Application
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
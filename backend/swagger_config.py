"""
Swagger / Flasgger configuration for Timesheet Management System API.
Registers all API endpoints with full documentation.
"""

SWAGGER_CONFIG = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/swagger/",
    "title": "Timesheet Management System API",
    "uiversion": 3,
}

SWAGGER_TEMPLATE = {
    "swagger": "2.0",
    "info": {
        "title": "Timesheet Management System API",
        "description": (
            "## Timesheet Management System REST API\n\n"
            "A complete backend API for managing employees, timesheets, leaves, and reports.\n\n"
            "### Authentication\n"
            "Most endpoints require a **JWT Bearer token**. Obtain a token by calling `POST /api/auth/login`.\n"
            "Then click **Authorize** and enter: `Bearer <your_token>`\n\n"
            "### Roles\n"
            "- **ADMIN**: Full access to all resources\n"
            "- **USER**: Can manage their own timesheets, leaves, and profile"
        ),
        "version": "1.0.0",
        "contact": {
            "name": "RajYug",
            "email": "admin@rajyug.com",
        },
    },
    "basePath": "/",
    "schemes": ["http", "https"],
    "securityDefinitions": {
        "BearerAuth": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Enter: **Bearer &lt;JWT token&gt;**",
        }
    },
    "security": [{"BearerAuth": []}],
    "consumes": ["application/json"],
    "produces": ["application/json"],
    "tags": [
        {"name": "Auth", "description": "Authentication & user account management"},
        {"name": "Employees", "description": "Employee CRUD, search, photo upload"},
        {"name": "Timesheets", "description": "Timesheet submission, approval, rejection"},
        {"name": "Leaves", "description": "Leave application, approval, balance"},
        {"name": "Dashboard", "description": "Admin and user dashboard statistics"},
        {"name": "Profile", "description": "Own profile view, update, photo upload"},
        {"name": "Reports", "description": "Employee, timesheet, leave reports + Excel/PDF export"},
    ],
    "definitions": {
        # ---------- Shared ----------
        "SuccessResponse": {
            "type": "object",
            "properties": {
                "status": {"type": "string", "example": "success"},
                "message": {"type": "string", "example": "Operation completed"},
                "data": {"type": "object"},
            },
        },
        "ErrorResponse": {
            "type": "object",
            "properties": {
                "status": {"type": "string", "example": "error"},
                "message": {"type": "string", "example": "Something went wrong"},
            },
        },
        "Pagination": {
            "type": "object",
            "properties": {
                "page": {"type": "integer", "example": 1},
                "per_page": {"type": "integer", "example": 10},
                "total": {"type": "integer", "example": 50},
                "pages": {"type": "integer", "example": 5},
            },
        },
        # ---------- Auth ----------
        "LoginRequest": {
            "type": "object",
            "required": ["email", "password"],
            "properties": {
                "email": {"type": "string", "format": "email", "example": "admin@company.com"},
                "password": {"type": "string", "example": "Admin@123"},
            },
        },
        "LoginResponse": {
            "type": "object",
            "properties": {
                "token": {"type": "string"},
                "user": {"$ref": "#/definitions/User"},
                "employee": {"$ref": "#/definitions/Employee"},
            },
        },
        "RegisterAdminRequest": {
            "type": "object",
            "required": ["name", "email", "password"],
            "properties": {
                "name": {"type": "string", "example": "Admin User"},
                "email": {"type": "string", "format": "email", "example": "admin@company.com"},
                "password": {"type": "string", "example": "Admin@123"},
                "admin_id": {"type": "string", "example": "ADMIN001"},
            },
        },
        "RegisterUserRequest": {
            "type": "object",
            "required": ["employee_id", "full_name", "email", "password"],
            "properties": {
                "employee_id": {"type": "string", "example": "EMP001"},
                "full_name": {"type": "string", "example": "John Doe"},
                "email": {"type": "string", "format": "email", "example": "john@company.com"},
                "password": {"type": "string", "example": "User@123"},
                "mobile": {"type": "string", "example": "9876543210"},
                "department_id": {"type": "integer", "example": 1},
                "designation_id": {"type": "integer", "example": 1},
            },
        },
        "ChangePasswordRequest": {
            "type": "object",
            "required": ["current_password", "new_password"],
            "properties": {
                "current_password": {"type": "string", "example": "OldPass@123"},
                "new_password": {"type": "string", "example": "NewPass@456"},
            },
        },
        "ForgotPasswordRequest": {
            "type": "object",
            "required": ["email", "employee_id", "new_password"],
            "properties": {
                "email": {"type": "string", "format": "email", "example": "john@company.com"},
                "employee_id": {"type": "string", "example": "EMP001"},
                "new_password": {"type": "string", "example": "NewPass@456"},
            },
        },
        # ---------- Models ----------
        "User": {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "employee_id": {"type": "string"},
                "name": {"type": "string"},
                "email": {"type": "string"},
                "role": {"type": "string", "enum": ["ADMIN", "USER"]},
                "is_active": {"type": "boolean"},
                "created_at": {"type": "string", "format": "date-time"},
            },
        },
        "Employee": {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "employee_id": {"type": "string"},
                "full_name": {"type": "string"},
                "email": {"type": "string"},
                "mobile": {"type": "string"},
                "department_id": {"type": "integer"},
                "designation_id": {"type": "integer"},
                "joining_date": {"type": "string", "format": "date"},
                "address": {"type": "string"},
                "profile_photo": {"type": "string"},
                "status": {"type": "boolean"},
                "created_at": {"type": "string", "format": "date-time"},
            },
        },
        "Timesheet": {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "employee_id": {"type": "integer"},
                "project_name": {"type": "string"},
                "task_name": {"type": "string"},
                "work_date": {"type": "string", "format": "date"},
                "hours_worked": {"type": "number", "format": "float"},
                "description": {"type": "string"},
                "status": {"type": "string", "enum": ["Draft", "Submitted", "Approved", "Rejected"]},
                "review_comment": {"type": "string"},
                "reviewed_by": {"type": "integer"},
                "reviewed_at": {"type": "string", "format": "date-time"},
                "created_at": {"type": "string", "format": "date-time"},
            },
        },
        "Leave": {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "employee_id": {"type": "integer"},
                "leave_type": {
                    "type": "string",
                    "enum": ["Casual Leave", "Sick Leave", "Earned Leave", "Work From Home"],
                },
                "start_date": {"type": "string", "format": "date"},
                "end_date": {"type": "string", "format": "date"},
                "total_days": {"type": "integer"},
                "reason": {"type": "string"},
                "status": {"type": "string", "enum": ["Pending", "Approved", "Rejected"]},
                "admin_remark": {"type": "string"},
                "reviewed_by": {"type": "integer"},
                "reviewed_at": {"type": "string", "format": "date-time"},
                "created_at": {"type": "string", "format": "date-time"},
            },
        },
        # ---------- Request bodies ----------
        "AddEmployeeRequest": {
            "type": "object",
            "required": ["employee_id", "full_name", "email"],
            "properties": {
                "employee_id": {"type": "string", "example": "EMP002"},
                "full_name": {"type": "string", "example": "Jane Smith"},
                "email": {"type": "string", "format": "email", "example": "jane@company.com"},
                "mobile": {"type": "string", "example": "9876543211"},
                "department_id": {"type": "integer", "example": 1},
                "designation_id": {"type": "integer", "example": 2},
                "joining_date": {"type": "string", "format": "date", "example": "2024-01-15"},
                "address": {"type": "string", "example": "123 Main Street, City"},
                "password": {"type": "string", "example": "User@123"},
            },
        },
        "UpdateEmployeeRequest": {
            "type": "object",
            "properties": {
                "full_name": {"type": "string", "example": "Jane Doe"},
                "mobile": {"type": "string", "example": "9876543211"},
                "department_id": {"type": "integer", "example": 2},
                "designation_id": {"type": "integer", "example": 3},
                "joining_date": {"type": "string", "format": "date", "example": "2024-02-01"},
                "address": {"type": "string", "example": "456 Elm Street"},
            },
        },
        "CreateTimesheetRequest": {
            "type": "object",
            "required": ["project_name", "task_name", "work_date", "hours_worked"],
            "properties": {
                "project_name": {"type": "string", "example": "Timesheet System"},
                "task_name": {"type": "string", "example": "Backend Development"},
                "work_date": {"type": "string", "format": "date", "example": "2024-06-15"},
                "hours_worked": {"type": "number", "example": 8.0},
                "description": {"type": "string", "example": "Implemented REST API endpoints"},
            },
        },
        "ReviewTimesheetRequest": {
            "type": "object",
            "properties": {
                "review_comment": {"type": "string", "example": "Looks good, approved!"},
            },
        },
        "RejectTimesheetRequest": {
            "type": "object",
            "required": ["review_comment"],
            "properties": {
                "review_comment": {"type": "string", "example": "Hours don't match project logs"},
            },
        },
        "ApplyLeaveRequest": {
            "type": "object",
            "required": ["leave_type", "start_date", "end_date", "total_days", "reason"],
            "properties": {
                "leave_type": {
                    "type": "string",
                    "enum": ["Casual Leave", "Sick Leave", "Earned Leave", "Work From Home"],
                    "example": "Sick Leave",
                },
                "start_date": {"type": "string", "format": "date", "example": "2024-06-20"},
                "end_date": {"type": "string", "format": "date", "example": "2024-06-21"},
                "total_days": {"type": "integer", "example": 2},
                "reason": {"type": "string", "example": "Medical appointment"},
            },
        },
        "ApproveLeaveRequest": {
            "type": "object",
            "properties": {
                "admin_remark": {"type": "string", "example": "Approved. Get well soon!"},
            },
        },
        "RejectLeaveRequest": {
            "type": "object",
            "required": ["admin_remark"],
            "properties": {
                "admin_remark": {"type": "string", "example": "Critical project deadline, cannot approve"},
            },
        },
        "UpdateProfileRequest": {
            "type": "object",
            "properties": {
                "full_name": {"type": "string", "example": "John Updated"},
                "mobile": {"type": "string", "example": "9999999999"},
                "address": {"type": "string", "example": "789 Oak Avenue"},
            },
        },
    },
    "paths": {
        # ===================== AUTH =====================
        "/api/auth/login": {
            "post": {
                "tags": ["Auth"],
                "summary": "Login - Get JWT token",
                "description": "Authenticate with email and password. Returns a JWT token for subsequent requests.",
                "security": [],
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/LoginRequest"},
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Login successful",
                        "schema": {
                            "allOf": [
                                {"$ref": "#/definitions/SuccessResponse"},
                                {
                                    "properties": {
                                        "data": {"$ref": "#/definitions/LoginResponse"}
                                    }
                                },
                            ]
                        },
                    },
                    "401": {"description": "Invalid credentials"},
                },
            }
        },
        "/api/auth/me": {
            "get": {
                "tags": ["Auth"],
                "summary": "Get current logged-in user",
                "description": "Returns the profile of the currently authenticated user.",
                "responses": {
                    "200": {"description": "Current user data"},
                    "401": {"description": "Unauthorized"},
                },
            }
        },
        "/api/auth/change-password": {
            "post": {
                "tags": ["Auth"],
                "summary": "Change password",
                "description": "Change the authenticated user's password.",
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/ChangePasswordRequest"},
                    }
                ],
                "responses": {
                    "200": {"description": "Password changed successfully"},
                    "400": {"description": "Current password incorrect or validation failed"},
                    "401": {"description": "Unauthorized"},
                },
            }
        },
        "/api/auth/forgot-password": {
            "post": {
                "tags": ["Auth"],
                "summary": "Reset forgotten password",
                "description": "Reset password using email and employee ID (no token required).",
                "security": [],
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/ForgotPasswordRequest"},
                    }
                ],
                "responses": {
                    "200": {"description": "Password reset successfully"},
                    "404": {"description": "Account not found"},
                },
            }
        },
        "/api/auth/register/admin": {
            "post": {
                "tags": ["Auth"],
                "summary": "Register an admin user",
                "security": [],
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/RegisterAdminRequest"},
                    }
                ],
                "responses": {
                    "201": {"description": "Admin registered successfully"},
                    "409": {"description": "Email or admin ID already exists"},
                },
            }
        },
        "/api/auth/register/user": {
            "post": {
                "tags": ["Auth"],
                "summary": "Register a regular user (employee)",
                "security": [],
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/RegisterUserRequest"},
                    }
                ],
                "responses": {
                    "201": {"description": "User registered successfully"},
                    "409": {"description": "Email or employee ID already exists"},
                },
            }
        },
        # ===================== EMPLOYEES =====================
        "/api/employees/": {
            "get": {
                "tags": ["Employees"],
                "summary": "List all employees (paginated)",
                "description": "Get a paginated list of employees with optional search and filters. **Requires JWT.**",
                "parameters": [
                    {"in": "query", "name": "page", "type": "integer", "default": 1},
                    {"in": "query", "name": "per_page", "type": "integer", "default": 10},
                    {"in": "query", "name": "search", "type": "string", "description": "Search by name, email, ID, mobile"},
                    {"in": "query", "name": "department_id", "type": "integer"},
                    {"in": "query", "name": "status", "type": "string", "enum": ["true", "false", "active"]},
                ],
                "responses": {
                    "200": {"description": "Paginated employee list"},
                    "401": {"description": "Unauthorized"},
                },
            },
            "post": {
                "tags": ["Employees"],
                "summary": "Add a new employee (Admin only)",
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/AddEmployeeRequest"},
                    }
                ],
                "responses": {
                    "201": {"description": "Employee added successfully"},
                    "400": {"description": "Validation error"},
                    "403": {"description": "Admin access required"},
                    "409": {"description": "Employee ID or email already exists"},
                },
            },
        },
        "/api/employees/{id}": {
            "get": {
                "tags": ["Employees"],
                "summary": "Get a single employee by ID",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Employee data"},
                    "404": {"description": "Employee not found"},
                },
            },
            "put": {
                "tags": ["Employees"],
                "summary": "Update an employee (Admin only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"},
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/UpdateEmployeeRequest"},
                    },
                ],
                "responses": {
                    "200": {"description": "Employee updated successfully"},
                    "403": {"description": "Admin access required"},
                    "404": {"description": "Employee not found"},
                },
            },
            "delete": {
                "tags": ["Employees"],
                "summary": "Deactivate an employee (Admin only, soft delete)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Employee deactivated"},
                    "403": {"description": "Admin access required"},
                    "404": {"description": "Employee not found"},
                },
            },
        },
        "/api/employees/{id}/status": {
            "patch": {
                "tags": ["Employees"],
                "summary": "Toggle employee active/inactive status (Admin only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Status toggled"},
                    "403": {"description": "Admin access required"},
                    "404": {"description": "Employee not found"},
                },
            }
        },
        "/api/employees/{id}/photo": {
            "post": {
                "tags": ["Employees"],
                "summary": "Upload profile photo for an employee",
                "consumes": ["multipart/form-data"],
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"},
                    {
                        "in": "formData",
                        "name": "photo",
                        "type": "file",
                        "required": True,
                        "description": "Photo file (png, jpg, jpeg, gif, webp)",
                    },
                ],
                "responses": {
                    "200": {"description": "Photo uploaded successfully"},
                    "400": {"description": "Invalid file type or no file provided"},
                    "404": {"description": "Employee not found"},
                },
            }
        },
        "/api/employees/departments": {
            "get": {
                "tags": ["Employees"],
                "summary": "Get list of active departments",
                "responses": {
                    "200": {"description": "Department list"},
                    "401": {"description": "Unauthorized"},
                },
            }
        },
        "/api/employees/designations": {
            "get": {
                "tags": ["Employees"],
                "summary": "Get list of active designations",
                "responses": {
                    "200": {"description": "Designation list"},
                    "401": {"description": "Unauthorized"},
                },
            }
        },
        # ===================== TIMESHEETS =====================
        "/api/timesheets/": {
            "get": {
                "tags": ["Timesheets"],
                "summary": "List timesheets (Admin: all; User: own only)",
                "parameters": [
                    {"in": "query", "name": "page", "type": "integer", "default": 1},
                    {"in": "query", "name": "per_page", "type": "integer", "default": 10},
                    {"in": "query", "name": "search", "type": "string"},
                    {
                        "in": "query",
                        "name": "status",
                        "type": "string",
                        "enum": ["Draft", "Submitted", "Approved", "Rejected"],
                    },
                    {"in": "query", "name": "employee_id", "type": "integer", "description": "Admin only"},
                    {"in": "query", "name": "date_from", "type": "string", "format": "date"},
                    {"in": "query", "name": "date_to", "type": "string", "format": "date"},
                ],
                "responses": {
                    "200": {"description": "Paginated timesheet list"},
                    "401": {"description": "Unauthorized"},
                },
            },
            "post": {
                "tags": ["Timesheets"],
                "summary": "Create a new timesheet entry",
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/CreateTimesheetRequest"},
                    }
                ],
                "responses": {
                    "201": {"description": "Timesheet created"},
                    "400": {"description": "Validation error"},
                    "401": {"description": "Unauthorized"},
                    "404": {"description": "Employee record not found"},
                },
            },
        },
        "/api/timesheets/{id}": {
            "get": {
                "tags": ["Timesheets"],
                "summary": "Get a single timesheet",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Timesheet data"},
                    "404": {"description": "Timesheet not found"},
                },
            },
            "put": {
                "tags": ["Timesheets"],
                "summary": "Update a draft timesheet (owner only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"},
                    {
                        "in": "body",
                        "name": "body",
                        "schema": {"$ref": "#/definitions/CreateTimesheetRequest"},
                    },
                ],
                "responses": {
                    "200": {"description": "Timesheet updated"},
                    "400": {"description": "Only draft timesheets can be edited"},
                    "403": {"description": "Unauthorized"},
                    "404": {"description": "Timesheet not found"},
                },
            },
            "delete": {
                "tags": ["Timesheets"],
                "summary": "Delete a draft timesheet (owner only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Timesheet deleted"},
                    "400": {"description": "Only draft timesheets can be deleted"},
                    "403": {"description": "Unauthorized"},
                    "404": {"description": "Timesheet not found"},
                },
            },
        },
        "/api/timesheets/{id}/submit": {
            "patch": {
                "tags": ["Timesheets"],
                "summary": "Submit a draft timesheet for review",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Timesheet submitted"},
                    "400": {"description": "Only draft timesheets can be submitted"},
                    "403": {"description": "Unauthorized"},
                },
            }
        },
        "/api/timesheets/{id}/approve": {
            "patch": {
                "tags": ["Timesheets"],
                "summary": "Approve a submitted timesheet (Admin only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"},
                    {
                        "in": "body",
                        "name": "body",
                        "schema": {"$ref": "#/definitions/ReviewTimesheetRequest"},
                    },
                ],
                "responses": {
                    "200": {"description": "Timesheet approved"},
                    "400": {"description": "Only submitted timesheets can be approved"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/timesheets/{id}/reject": {
            "patch": {
                "tags": ["Timesheets"],
                "summary": "Reject a submitted timesheet (Admin only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"},
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/RejectTimesheetRequest"},
                    },
                ],
                "responses": {
                    "200": {"description": "Timesheet rejected"},
                    "400": {"description": "Review comment required / not submitted"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        # ===================== LEAVES =====================
        "/api/leaves/": {
            "get": {
                "tags": ["Leaves"],
                "summary": "List leave requests (Admin: all; User: own only)",
                "parameters": [
                    {"in": "query", "name": "page", "type": "integer", "default": 1},
                    {"in": "query", "name": "per_page", "type": "integer", "default": 10},
                    {
                        "in": "query",
                        "name": "status",
                        "type": "string",
                        "enum": ["Pending", "Approved", "Rejected"],
                    },
                    {
                        "in": "query",
                        "name": "leave_type",
                        "type": "string",
                        "enum": ["Casual Leave", "Sick Leave", "Earned Leave", "Work From Home"],
                    },
                    {"in": "query", "name": "employee_id", "type": "integer", "description": "Admin only"},
                    {"in": "query", "name": "date_from", "type": "string", "format": "date"},
                    {"in": "query", "name": "date_to", "type": "string", "format": "date"},
                ],
                "responses": {
                    "200": {"description": "Paginated leave list"},
                    "401": {"description": "Unauthorized"},
                },
            },
            "post": {
                "tags": ["Leaves"],
                "summary": "Apply for leave",
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/ApplyLeaveRequest"},
                    }
                ],
                "responses": {
                    "201": {"description": "Leave applied successfully"},
                    "400": {"description": "Validation error or insufficient balance"},
                    "404": {"description": "Employee record not found"},
                },
            },
        },
        "/api/leaves/{id}": {
            "get": {
                "tags": ["Leaves"],
                "summary": "Get a single leave request",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Leave data"},
                    "404": {"description": "Leave not found"},
                },
            },
            "delete": {
                "tags": ["Leaves"],
                "summary": "Cancel a pending leave request (owner only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Leave cancelled"},
                    "400": {"description": "Only pending leaves can be cancelled"},
                    "403": {"description": "Unauthorized"},
                },
            },
        },
        "/api/leaves/{id}/approve": {
            "patch": {
                "tags": ["Leaves"],
                "summary": "Approve a leave request (Admin only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"},
                    {
                        "in": "body",
                        "name": "body",
                        "schema": {"$ref": "#/definitions/ApproveLeaveRequest"},
                    },
                ],
                "responses": {
                    "200": {"description": "Leave approved, balance deducted"},
                    "400": {"description": "Only pending leaves can be approved"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/leaves/{id}/reject": {
            "patch": {
                "tags": ["Leaves"],
                "summary": "Reject a leave request (Admin only)",
                "parameters": [
                    {"in": "path", "name": "id", "required": True, "type": "integer"},
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/RejectLeaveRequest"},
                    },
                ],
                "responses": {
                    "200": {"description": "Leave rejected"},
                    "400": {"description": "Admin remark required / not pending"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/leaves/balance": {
            "get": {
                "tags": ["Leaves"],
                "summary": "Get leave balance for the current user",
                "responses": {
                    "200": {"description": "Leave balance by type"},
                    "404": {"description": "Employee record not found"},
                },
            }
        },
        # ===================== DASHBOARD =====================
        "/api/dashboard/admin": {
            "get": {
                "tags": ["Dashboard"],
                "summary": "Admin dashboard statistics",
                "description": "Returns overall stats, charts, and recent activity. **Admin only.**",
                "responses": {
                    "200": {"description": "Admin dashboard data"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/dashboard/user": {
            "get": {
                "tags": ["Dashboard"],
                "summary": "User dashboard statistics",
                "description": "Returns the authenticated user's timesheet and leave stats.",
                "responses": {
                    "200": {"description": "User dashboard data"},
                    "404": {"description": "Employee record not found"},
                },
            }
        },
        # ===================== PROFILE =====================
        "/api/profile/": {
            "get": {
                "tags": ["Profile"],
                "summary": "Get own profile",
                "responses": {
                    "200": {"description": "Profile data"},
                    "404": {"description": "User not found"},
                },
            },
            "put": {
                "tags": ["Profile"],
                "summary": "Update own profile",
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/UpdateProfileRequest"},
                    }
                ],
                "responses": {
                    "200": {"description": "Profile updated"},
                    "404": {"description": "User not found"},
                },
            },
        },
        "/api/profile/photo": {
            "post": {
                "tags": ["Profile"],
                "summary": "Upload own profile photo",
                "consumes": ["multipart/form-data"],
                "parameters": [
                    {
                        "in": "formData",
                        "name": "photo",
                        "type": "file",
                        "required": True,
                        "description": "Photo file (png, jpg, jpeg, gif, webp)",
                    }
                ],
                "responses": {
                    "200": {"description": "Photo uploaded"},
                    "400": {"description": "Invalid file / no file"},
                    "404": {"description": "Employee record not found"},
                },
            }
        },
        # ===================== REPORTS =====================
        "/api/reports/employees": {
            "get": {
                "tags": ["Reports"],
                "summary": "Employee report with total hours & leaves (Admin only)",
                "parameters": [
                    {"in": "query", "name": "department_id", "type": "integer"}
                ],
                "responses": {
                    "200": {"description": "Employee report data"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/reports/timesheets": {
            "get": {
                "tags": ["Reports"],
                "summary": "Timesheet report with filters (Admin only)",
                "parameters": [
                    {"in": "query", "name": "employee_id", "type": "integer"},
                    {"in": "query", "name": "department_id", "type": "integer"},
                    {"in": "query", "name": "date_from", "type": "string", "format": "date"},
                    {"in": "query", "name": "date_to", "type": "string", "format": "date"},
                    {
                        "in": "query",
                        "name": "status",
                        "type": "string",
                        "enum": ["Draft", "Submitted", "Approved", "Rejected"],
                    },
                ],
                "responses": {
                    "200": {"description": "Timesheet report data"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/reports/leaves": {
            "get": {
                "tags": ["Reports"],
                "summary": "Leave report with filters (Admin only)",
                "parameters": [
                    {"in": "query", "name": "employee_id", "type": "integer"},
                    {"in": "query", "name": "department_id", "type": "integer"},
                    {"in": "query", "name": "date_from", "type": "string", "format": "date"},
                    {"in": "query", "name": "date_to", "type": "string", "format": "date"},
                    {
                        "in": "query",
                        "name": "status",
                        "type": "string",
                        "enum": ["Pending", "Approved", "Rejected"],
                    },
                ],
                "responses": {
                    "200": {"description": "Leave report data"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/reports/productivity": {
            "get": {
                "tags": ["Reports"],
                "summary": "Productivity report by employee (Admin only)",
                "parameters": [
                    {"in": "query", "name": "date_from", "type": "string", "format": "date"},
                    {"in": "query", "name": "date_to", "type": "string", "format": "date"},
                    {"in": "query", "name": "department_id", "type": "integer"},
                ],
                "responses": {
                    "200": {"description": "Productivity data"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/reports/export/excel/{report_type}": {
            "get": {
                "tags": ["Reports"],
                "summary": "Export report as Excel file (Admin only)",
                "parameters": [
                    {
                        "in": "path",
                        "name": "report_type",
                        "required": True,
                        "type": "string",
                        "enum": ["employees", "timesheets", "leaves"],
                    },
                    {"in": "query", "name": "date_from", "type": "string", "format": "date"},
                    {"in": "query", "name": "date_to", "type": "string", "format": "date"},
                ],
                "produces": [
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                ],
                "responses": {
                    "200": {"description": "Excel file download"},
                    "400": {"description": "Invalid report type"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
        "/api/reports/export/pdf/{report_type}": {
            "get": {
                "tags": ["Reports"],
                "summary": "Export report as PDF file (Admin only)",
                "parameters": [
                    {
                        "in": "path",
                        "name": "report_type",
                        "required": True,
                        "type": "string",
                        "enum": ["employees", "timesheets", "leaves"],
                    },
                    {"in": "query", "name": "date_from", "type": "string", "format": "date"},
                    {"in": "query", "name": "date_to", "type": "string", "format": "date"},
                ],
                "produces": ["application/pdf"],
                "responses": {
                    "200": {"description": "PDF file download"},
                    "400": {"description": "Invalid report type"},
                    "403": {"description": "Admin access required"},
                },
            }
        },
    },
}

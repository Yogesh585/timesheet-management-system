/* ================================================
   AUTH.JS — Login Handler
   ================================================ */

document.addEventListener("DOMContentLoaded", () => {

    const alertBox = document.getElementById("authAlert");

    function showAlert(message, type) {
        if (alertBox) {
            alertBox.textContent = message;
            alertBox.className = `auth-alert ${type}`;
        }
    }

    // ── Password toggle (shared across all auth pages) ────────────────────────
    const toggleBtn = document.querySelector(".toggle-password");
    if (toggleBtn) {
        toggleBtn.addEventListener("click", () => {
            const input = document.getElementById("password");
            const icon = toggleBtn.querySelector("i");
            if (input.type === "password") {
                input.type = "text";
                icon.className = "bi bi-eye-slash-fill";
            } else {
                input.type = "password";
                icon.className = "bi bi-eye-fill";
            }
        });
    }

    // ── Login Form ────────────────────────────────────────────────────────────
    const loginForm = document.getElementById("loginForm");
    if (loginForm) {
        const isAdmin = window.location.pathname.includes("admin-login");

        // Prefill remembered email
        const remembered = localStorage.getItem("remembered_email");
        if (remembered) {
            const emailInput = document.getElementById("email");
            const rememberCheck = document.getElementById("rememberMe");
            if (emailInput) emailInput.value = remembered;
            if (rememberCheck) rememberCheck.checked = true;
        }

        loginForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;
            const btn = loginForm.querySelector(".btn-login");

            if (!email || !password) {
                showAlert("Please fill in all fields", "error");
                return;
            }

            btn.classList.add("loading");

            try {
                const response = await fetch("http://127.0.0.1:5000/api/auth/login", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ email, password })
                });

                const data = await response.json();

                if (data.status === "success" && data.data && data.data.token) {
                    const userData = data.data.user;
                    const role = userData.role;

                    if (isAdmin && role !== "ADMIN") {
                        showAlert("Access denied. Admin credentials required.", "error");
                        btn.classList.remove("loading");
                        return;
                    }

                    if (!isAdmin && role === "ADMIN") {
                        showAlert("Please use the admin login page.", "error");
                        btn.classList.remove("loading");
                        return;
                    }

                    const rememberCheck = document.getElementById("rememberMe");
                    if (rememberCheck && rememberCheck.checked) {
                        localStorage.setItem("remembered_email", email);
                    } else {
                        localStorage.removeItem("remembered_email");
                    }

                    localStorage.setItem("token", data.data.token);
                    localStorage.setItem("role", role);
                    localStorage.setItem("user", JSON.stringify(userData));

                    if (data.data.employee) {
                        localStorage.setItem("employee", JSON.stringify(data.data.employee));
                    }

                    showAlert("Login successful! Redirecting...", "success");

                    setTimeout(() => {
                        // Force password reset on first login
                        if (data.data.must_change_password) {
                            window.location.href = "change-password.html";
                            return;
                        }
                        if (role === "ADMIN") {
                            window.location.href = "../admin/dashboard.html";
                        } else {
                            window.location.href = "../user/dashboard.html";
                        }
                    }, 800);

                } else {
                    showAlert(data.message || "Invalid credentials", "error");
                    btn.classList.remove("loading");
                }

            } catch (error) {
                console.error("Login error:", error);
                showAlert("Network error. Please try again.", "error");
                btn.classList.remove("loading");
            }
        });
    }

    // ── Admin Register Form ───────────────────────────────────────────────────
    const adminRegisterForm = document.getElementById("adminRegisterForm");
    if (adminRegisterForm) {
        adminRegisterForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            const name = document.getElementById("name").value.trim();
            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;
            const admin_id = document.getElementById("admin_id").value.trim();
            const btn = adminRegisterForm.querySelector(".btn-login");

            if (!name || !email || !password) {
                showAlert("Please fill in all required fields", "error");
                return;
            }

            btn.classList.add("loading");
            try {
                const response = await fetch("http://127.0.0.1:5000/api/auth/register/admin", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ name, email, password, admin_id })
                });
                const data = await response.json();

                if (data.status === "success") {
                    showAlert("Admin registered successfully! Redirecting to login...", "success");
                    setTimeout(() => { window.location.href = "admin-login.html"; }, 1500);
                } else {
                    showAlert(data.message || "Registration failed", "error");
                    btn.classList.remove("loading");
                }
            } catch (error) {
                console.error("Admin register error:", error);
                showAlert("Network error. Please try again.", "error");
                btn.classList.remove("loading");
            }
        });
    }

    // ── User Register Form ────────────────────────────────────────────────────
    const userRegisterForm = document.getElementById("userRegisterForm");
    if (userRegisterForm) {
        userRegisterForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            const employee_id = document.getElementById("employee_id").value.trim();
            const full_name = document.getElementById("full_name").value.trim();
            const email = document.getElementById("email").value.trim();
            const mobile = document.getElementById("mobile").value.trim();
            const password = document.getElementById("password").value;
            const btn = userRegisterForm.querySelector(".btn-login");

            if (!employee_id || !full_name || !email || !password) {
                showAlert("Please fill in all required fields", "error");
                return;
            }

            btn.classList.add("loading");
            try {
                const response = await fetch("http://127.0.0.1:5000/api/auth/register/user", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ employee_id, full_name, email, password, mobile })
                });
                const data = await response.json();

                if (data.status === "success") {
                    showAlert("User registered successfully! Redirecting to login...", "success");
                    setTimeout(() => { window.location.href = "user-login.html"; }, 1500);
                } else {
                    showAlert(data.message || "Registration failed", "error");
                    btn.classList.remove("loading");
                }
            } catch (error) {
                console.error("User register error:", error);
                showAlert("Network error. Please try again.", "error");
                btn.classList.remove("loading");
            }
        });
    }

});
/* ================================================
   APP.JS — Core Application Module
   ================================================ */

const API_BASE = "http://127.0.0.1:5000/api";

// ---- API Request Helper ----
async function apiRequest(url, method = "GET", body = null) {
    const token = localStorage.getItem("token");

    const headers = {
        "Content-Type": "application/json"
    };

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    const options = { method, headers };

    if (body && method !== "GET") {
        options.body = JSON.stringify(body);
    }

    try {
        const response = await fetch(`${API_BASE}${url}`, options);

        if (response.status === 401) {
            localStorage.clear();
            showToast("Session expired. Please login again.", "error");
            setTimeout(() => {
                const role = localStorage.getItem("role");
                window.location.href = role === "ADMIN"
                    ? "../login/admin-login.html"
                    : "../login/user-login.html";
            }, 1500);
            return null;
        }

        // Handle file downloads
        const contentType = response.headers.get("content-type");
        if (contentType && (contentType.includes("spreadsheet") || contentType.includes("pdf"))) {
            return response;
        }

        const data = await response.json();
        return data;
    } catch (error) {
        console.error("API Error:", error);
        showToast("Network error. Please try again.", "error");
        return null;
    }
}

// ---- File Upload Helper ----
async function apiUpload(url, formData) {
    const token = localStorage.getItem("token");

    try {
        const response = await fetch(`${API_BASE}${url}`, {
            method: "POST",
            headers: {
                "Authorization": `Bearer ${token}`
            },
            body: formData
        });

        return await response.json();
    } catch (error) {
        console.error("Upload Error:", error);
        showToast("Upload failed. Please try again.", "error");
        return null;
    }
}

// ---- Toast Notifications ----
function showToast(message, type = "info") {
    let container = document.querySelector(".toast-container");
    if (!container) {
        container = document.createElement("div");
        container.className = "toast-container";
        document.body.appendChild(container);
    }

    const icons = {
        success: "bi-check-circle-fill",
        error: "bi-x-circle-fill",
        warning: "bi-exclamation-triangle-fill",
        info: "bi-info-circle-fill"
    };

    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <i class="bi ${icons[type] || icons.info} toast-icon"></i>
        <span>${message}</span>
        <button class="toast-close" onclick="this.parentElement.remove()">
            <i class="bi bi-x"></i>
        </button>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.classList.add("removing");
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// ---- Loading Overlay ----
function showLoader() {
    let loader = document.querySelector(".page-loader");
    if (!loader) {
        loader = document.createElement("div");
        loader.className = "page-loader";
        loader.innerHTML = '<div class="spinner"></div>';
        document.body.appendChild(loader);
    }
    loader.classList.add("show");
}

function hideLoader() {
    const loader = document.querySelector(".page-loader");
    if (loader) loader.classList.remove("show");
}

// ---- Auth Check ----
function checkAuth() {
    const token = localStorage.getItem("token");
    if (!token) {
        window.location.href = "../login/user-login.html";
        return false;
    }
    return true;
}

function checkAdminAuth() {
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");
    if (!token || role !== "ADMIN") {
        window.location.href = "../login/admin-login.html";
        return false;
    }
    return true;
}

// ---- Current User ----
function getCurrentUser() {
    try {
        const user = localStorage.getItem("user");
        return user ? JSON.parse(user) : null;
    } catch { return null; }
}

function getCurrentEmployee() {
    try {
        const emp = localStorage.getItem("employee");
        return emp ? JSON.parse(emp) : null;
    } catch { return null; }
}

// ---- Logout ----
function logout() {
    const role = localStorage.getItem("role");
    localStorage.clear();
    showToast("Logged out successfully", "success");
    setTimeout(() => {
        window.location.href = role === "ADMIN"
            ? "../login/admin-login.html"
            : "../login/user-login.html";
    }, 500);
}

// ---- Date Formatting ----
function formatDate(dateStr) {
    if (!dateStr) return "-";
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-IN", {
        year: "numeric", month: "short", day: "numeric"
    });
}

function formatDateTime(dateStr) {
    if (!dateStr) return "-";
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-IN", {
        year: "numeric", month: "short", day: "numeric",
        hour: "2-digit", minute: "2-digit"
    });
}

// ---- Status Badge ----
function getStatusBadge(status) {
    const map = {
        "Draft": "badge-draft",
        "Submitted": "badge-submitted",
        "Pending": "badge-pending",
        "Approved": "badge-approved",
        "Rejected": "badge-rejected"
    };
    const cls = map[status] || "badge-draft";
    return `<span class="badge-status ${cls}">${status}</span>`;
}

function getEmployeeBadge(active) {
    return active
        ? '<span class="badge-status badge-active">Active</span>'
        : '<span class="badge-status badge-inactive">Inactive</span>';
}

// ---- Pagination ----
function renderPagination(pagination, callback) {
    if (!pagination || pagination.pages <= 1) return "";

    let html = '<div class="pagination-container">';
    html += `<div class="pagination-info">Showing page ${pagination.page} of ${pagination.pages} (${pagination.total} records)</div>`;
    html += '<div class="pagination-controls">';

    html += `<button class="page-btn" ${pagination.page <= 1 ? "disabled" : ""} onclick="${callback}(${pagination.page - 1})"><i class="bi bi-chevron-left"></i></button>`;

    const maxVisible = 5;
    let start = Math.max(1, pagination.page - Math.floor(maxVisible / 2));
    let end = Math.min(pagination.pages, start + maxVisible - 1);
    if (end - start < maxVisible - 1) start = Math.max(1, end - maxVisible + 1);

    for (let i = start; i <= end; i++) {
        html += `<button class="page-btn ${i === pagination.page ? "active" : ""}" onclick="${callback}(${i})">${i}</button>`;
    }

    html += `<button class="page-btn" ${pagination.page >= pagination.pages ? "disabled" : ""} onclick="${callback}(${pagination.page + 1})"><i class="bi bi-chevron-right"></i></button>`;
    html += '</div></div>';

    return html;
}

// ---- Debounce ----
function debounce(fn, delay = 400) {
    let timer;
    return function (...args) {
        clearTimeout(timer);
        timer = setTimeout(() => fn.apply(this, args), delay);
    };
}

// ---- Animated Counter ----
function animateCounter(element, target) {
    const duration = 1000;
    const start = 0;
    const startTime = performance.now();

    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = Math.round(start + (target - start) * eased);

        element.textContent = current.toLocaleString();

        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }

    requestAnimationFrame(update);
}

// ---- Sidebar Init ----
function initSidebar() {
    // Set active menu item
    const currentPage = window.location.pathname.split("/").pop();
    document.querySelectorAll(".menu-item").forEach(item => {
        const href = item.getAttribute("href");
        if (href && href.includes(currentPage)) {
            item.classList.add("active");
        }
    });

    // Mobile toggle
    const toggle = document.querySelector(".sidebar-toggle");
    const sidebar = document.querySelector(".sidebar");
    const overlay = document.querySelector(".sidebar-overlay");

    if (toggle && sidebar) {
        toggle.addEventListener("click", () => {
            sidebar.classList.toggle("open");
            if (overlay) overlay.classList.toggle("show");
        });

        if (overlay) {
            overlay.addEventListener("click", () => {
                sidebar.classList.remove("open");
                overlay.classList.remove("show");
            });
        }
    }
}

// ---- Theme Toggle ----
function initThemeToggle() {
    const saved = localStorage.getItem("theme") || "dark";
    document.documentElement.setAttribute("data-theme", saved);
    updateThemeIcon(saved);

    const btn = document.querySelector(".theme-toggle");
    if (btn) {
        btn.addEventListener("click", () => {
            const current = document.documentElement.getAttribute("data-theme") || "dark";
            const next = current === "dark" ? "light" : "dark";
            document.documentElement.setAttribute("data-theme", next);
            localStorage.setItem("theme", next);
            updateThemeIcon(next);
        });
    }
}

function updateThemeIcon(theme) {
    const btn = document.querySelector(".theme-toggle");
    if (btn) {
        btn.innerHTML = theme === "dark"
            ? '<i class="bi bi-sun-fill"></i>'
            : '<i class="bi bi-moon-fill"></i>';
    }
}

// ---- Profile Dropdown ----
function initProfileDropdown() {
    const btn = document.querySelector(".profile-btn");
    const menu = document.querySelector(".dropdown-menu-custom");

    if (btn && menu) {
        btn.addEventListener("click", (e) => {
            e.stopPropagation();
            menu.classList.toggle("show");
        });

        document.addEventListener("click", () => {
            menu.classList.remove("show");
        });
    }

    // Set profile info
    const user = getCurrentUser();
    if (user) {
        const nameEl = document.querySelector(".profile-name");
        const roleEl = document.querySelector(".profile-role");
        const avatarEl = document.querySelector(".profile-avatar");

        if (nameEl) nameEl.textContent = user.name || "User";
        if (roleEl) roleEl.textContent = user.role || "";
        if (avatarEl && !avatarEl.querySelector("img")) {
            avatarEl.textContent = (user.name || "U").charAt(0).toUpperCase();
        }
    }
}

// ---- Init Common ----
document.addEventListener("DOMContentLoaded", () => {
    initThemeToggle();
    initSidebar();
    initProfileDropdown();
});

// ---- Confirm Dialog ----
function confirmAction(message) {
    return confirm(message);
}

// ---- Get Initials ----
function getInitials(name) {
    if (!name) return "?";
    return name.split(" ").map(w => w[0]).join("").toUpperCase().slice(0, 2);
}

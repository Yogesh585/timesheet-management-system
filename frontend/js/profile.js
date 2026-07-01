/* ================================================
   PROFILE.JS — Profile Management
   ================================================ */

document.addEventListener("DOMContentLoaded", () => {
    if (!checkAuth()) return;
    loadProfile();
});

async function loadProfile() {
    const res = await apiRequest("/profile/");
    if (!res || res.status !== "success") return;

    const { user, employee } = res.data;

    // Profile card
    const nameEl = document.getElementById("profileName");
    const emailEl = document.getElementById("profileEmail");
    const avatarEl = document.getElementById("profileAvatar");
    const deptEl = document.getElementById("profileDept");
    const desigEl = document.getElementById("profileDesig");

    if (nameEl) nameEl.textContent = employee?.full_name || user.name;
    if (emailEl) emailEl.textContent = user.email;
    if (deptEl) deptEl.textContent = employee?.department_name || "-";
    if (desigEl) desigEl.textContent = employee?.designation_name || "-";
    if (avatarEl) {
        if (employee?.profile_photo) {
            avatarEl.innerHTML = `<img src="http://127.0.0.1:5000/uploads/${employee.profile_photo}" alt="Photo">`;
        } else {
            avatarEl.textContent = getInitials(employee?.full_name || user.name);
        }
    }

    // Detail fields
    const details = {
        "detailEmpId": employee?.employee_id || "-",
        "detailName": employee?.full_name || user.name,
        "detailEmail": user.email,
        "detailMobile": employee?.mobile || "-",
        "detailDepartment": employee?.department_name || "-",
        "detailDesignation": employee?.designation_name || "-",
        "detailJoining": employee?.joining_date ? formatDate(employee.joining_date) : "-",
        "detailAddress": employee?.address || "-"
    };

    Object.entries(details).forEach(([id, val]) => {
        const el = document.getElementById(id);
        if (el) el.textContent = val;
    });

    // Edit form
    if (employee) {
        const formName = document.getElementById("editName");
        const formMobile = document.getElementById("editMobile");
        const formAddress = document.getElementById("editAddress");
        if (formName) formName.value = employee.full_name || "";
        if (formMobile) formMobile.value = employee.mobile || "";
        if (formAddress) formAddress.value = employee.address || "";
    }
}

function openEditProfile() {
    document.getElementById("editProfileModal").classList.add("show");
}

function closeEditProfile() {
    document.getElementById("editProfileModal").classList.remove("show");
}

async function saveProfile() {
    const data = {
        full_name: document.getElementById("editName").value.trim(),
        mobile: document.getElementById("editMobile").value.trim(),
        address: document.getElementById("editAddress").value.trim()
    };

    if (!data.full_name) {
        showToast("Name is required", "warning");
        return;
    }

    const res = await apiRequest("/profile/", "PUT", data);
    if (res && res.status === "success") {
        showToast(res.message, "success");
        closeEditProfile();

        // Update stored data
        const user = getCurrentUser();
        if (user) {
            user.name = data.full_name;
            localStorage.setItem("user", JSON.stringify(user));
        }

        loadProfile();
    } else if (res) {
        showToast(res.message || "Update failed", "error");
    }
}

async function uploadProfilePhoto() {
    const input = document.getElementById("photoInput");
    if (!input.files.length) {
        showToast("Please select a photo", "warning");
        return;
    }

    const formData = new FormData();
    formData.append("photo", input.files[0]);

    const res = await apiUpload("/profile/photo", formData);
    if (res && res.status === "success") {
        showToast(res.message, "success");
        loadProfile();
    } else if (res) {
        showToast(res.message || "Upload failed", "error");
    }
}

// ---- Change Password ----
function openChangePassword() {
    document.getElementById("changePasswordModal").classList.add("show");
    document.getElementById("passwordForm").reset();
}

function closeChangePassword() {
    document.getElementById("changePasswordModal").classList.remove("show");
}

async function changePassword() {
    const currentPassword = document.getElementById("currentPassword").value;
    const newPassword = document.getElementById("newPassword").value;
    const confirmPassword = document.getElementById("confirmPassword").value;

    if (!currentPassword || !newPassword || !confirmPassword) {
        showToast("Please fill all fields", "warning");
        return;
    }

    if (newPassword !== confirmPassword) {
        showToast("New passwords do not match", "warning");
        return;
    }

    if (newPassword.length < 8) {
        showToast("Password must be at least 8 characters", "warning");
        return;
    }

    const res = await apiRequest("/auth/change-password", "POST", {
        current_password: currentPassword,
        new_password: newPassword
    });

    if (res && res.status === "success") {
        showToast(res.message, "success");
        closeChangePassword();
    } else if (res) {
        showToast(res.message || "Password change failed", "error");
    }
}

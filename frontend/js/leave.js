/* ================================================
   LEAVE.JS — Leave Management
   ================================================ */

let lvPage = 1;
const lvRole = localStorage.getItem("role");

document.addEventListener("DOMContentLoaded", () => {
    if (!checkAuth()) return;
    loadLeaves();
    if (lvRole !== "ADMIN") loadLeaveBalance();

    const statusFilter = document.getElementById("lvStatusFilter");
    if (statusFilter) statusFilter.addEventListener("change", () => { lvPage = 1; loadLeaves(); });

    const typeFilter = document.getElementById("lvTypeFilter");
    if (typeFilter) typeFilter.addEventListener("change", () => { lvPage = 1; loadLeaves(); });

    // Auto-calculate total days
    const startDate = document.getElementById("formStartDate");
    const endDate = document.getElementById("formEndDate");
    if (startDate && endDate) {
        const calcDays = () => {
            if (startDate.value && endDate.value) {
                const start = new Date(startDate.value);
                const end = new Date(endDate.value);
                const diff = Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1;
                const daysInput = document.getElementById("formTotalDays");
                if (daysInput) daysInput.value = diff > 0 ? diff : 0;

                // Fix #4: validate date range immediately on change
                if (end < start) {
                    showToast("⚠️ End date cannot be before start date", "warning");
                    endDate.value = "";
                    if (daysInput) daysInput.value = 0;
                }
            }
        };
        startDate.addEventListener("change", calcDays);
        endDate.addEventListener("change", calcDays);
    }
});

async function loadLeaves(page = 1) {
    lvPage = page;
    const status = document.getElementById("lvStatusFilter")?.value || "";
    const leaveType = document.getElementById("lvTypeFilter")?.value || "";

    let url = `/leaves/?page=${page}&per_page=10`;
    if (status) url += `&status=${status}`;
    if (leaveType) url += `&leave_type=${encodeURIComponent(leaveType)}`;

    const res = await apiRequest(url);
    if (!res || res.status !== "success") return;

    const { items, pagination } = res.data;
    const tbody = document.getElementById("leaveTable");
    const isAdmin = lvRole === "ADMIN";

    if (!items.length) {
        tbody.innerHTML = `<tr><td colspan="${isAdmin ? 8 : 7}" class="text-center text-muted" style="padding:40px">No leave requests found</td></tr>`;
    } else {
        tbody.innerHTML = items.map(lv => `
            <tr>
                ${isAdmin ? `<td><div class="emp-info"><div class="emp-avatar">${getInitials(lv.employee_name)}</div><div class="emp-name">${lv.employee_name || '-'}</div></div></td>` : ''}
                <td>${lv.leave_type}</td>
                <td>${formatDate(lv.start_date)}</td>
                <td>${formatDate(lv.end_date)}</td>
                <td>${lv.total_days} day${lv.total_days > 1 ? 's' : ''}</td>
                <td>${getStatusBadge(lv.status)}</td>
                <td>${lv.admin_description || lv.description || '-'}</td>
                <td>
                    <div class="action-buttons">
                        ${isAdmin && lv.status === 'Pending' ? `
                            <button class="btn-icon approve" title="Approve" onclick="approveLeave(${lv.id})"><i class="bi bi-check-circle-fill"></i></button>
                            <button class="btn-icon delete" title="Reject" onclick="openRejectLeaveModal(${lv.id})"><i class="bi bi-x-circle-fill"></i></button>
                        ` : ''}
                        ${!isAdmin && lv.status === 'Pending' ? `
                            <button class="btn-icon delete" title="Cancel" onclick="cancelLeave(${lv.id})"><i class="bi bi-x-circle-fill"></i></button>
                        ` : ''}
                    </div>
                </td>
            </tr>
        `).join("");
    }

    const pagDiv = document.getElementById("leavePagination");
    if (pagDiv) pagDiv.innerHTML = renderPagination(pagination, "loadLeaves");
}

async function loadLeaveBalance() {
    const res = await apiRequest("/leaves/balance");
    if (!res || res.status !== "success") return;

    const balance = res.data;
    const balDiv = document.getElementById("leaveBalanceDisplay");
    if (balDiv) {
        // Fix #3: Removed WFH from balance display
        const names = { casual: "Casual Leave", sick: "Sick Leave", earned: "Earned Leave" };
        balDiv.innerHTML = Object.entries(balance)
            .filter(([key]) => key !== "wfh")
            .map(([key, val]) => `
            <div class="leave-balance-card">
                <div class="leave-type-label">${names[key] || key}</div>
                <div class="leave-type-value">${val}</div>
                <div class="leave-type-sub">days left</div>
            </div>
        `).join("");
    }
}

function openLeaveModal() {
    document.getElementById("leaveForm").reset();
    document.getElementById("leaveModal").classList.add("show");
}

function closeLeaveModal() {
    document.getElementById("leaveModal").classList.remove("show");
}

async function saveLeave() {
    const leaveType = document.getElementById("formLeaveType").value;
    const startDate = document.getElementById("formStartDate").value;
    const endDate = document.getElementById("formEndDate").value;
    const totalDays = parseInt(document.getElementById("formTotalDays").value);
    const description = document.getElementById("formReason").value.trim();

    // Fix #4: Clear, specific toast validation messages
    if (!leaveType) {
        showToast("⚠️ Please select a leave type", "warning");
        return;
    }
    if (!startDate) {
        showToast("⚠️ Please select a start date", "warning");
        return;
    }
    if (!endDate) {
        showToast("⚠️ Please select an end date", "warning");
        return;
    }
    if (new Date(endDate) < new Date(startDate)) {
        showToast("⚠️ End date cannot be before start date", "warning");
        return;
    }
    if (!totalDays || totalDays <= 0) {
        showToast("⚠️ Invalid date range — total days must be at least 1", "warning");
        return;
    }
    if (!description) {
        showToast("⚠️ Please enter a description for your leave", "warning");
        return;
    }

    const data = {
        leave_type: leaveType,
        start_date: startDate,
        end_date: endDate,
        total_days: totalDays,
        description: description   // Fix #5: renamed from reason
    };

    const res = await apiRequest("/leaves/", "POST", data);
    if (res && res.status === "success") {
        showToast(res.message, "success");
        closeLeaveModal();
        loadLeaves(1);
        loadLeaveBalance();
    } else if (res) {
        showToast(res.message || "Failed to apply leave", "error");
    }
}

async function cancelLeave(id) {
    if (!confirmAction("Cancel this leave request?")) return;

    const res = await apiRequest(`/leaves/${id}`, "DELETE");
    if (res && res.status === "success") {
        showToast(res.message, "success");
        loadLeaves(lvPage);
    } else if (res) {
        showToast(res.message || "Failed to cancel", "error");
    }
}

async function approveLeave(id) {
    if (!confirmAction("Approve this leave request?")) return;

    const res = await apiRequest(`/leaves/${id}/approve`, "PATCH", { admin_description: "Approved" });
    if (res && res.status === "success") {
        showToast(res.message, "success");
        loadLeaves(lvPage);
    } else if (res) {
        showToast(res.message || "Failed to approve", "error");
    }
}

function openRejectLeaveModal(id) {
    document.getElementById("rejectLeaveId").value = id;
    document.getElementById("rejectLeaveRemark").value = "";
    document.getElementById("rejectLeaveModal").classList.add("show");
}

function closeRejectLeaveModal() {
    document.getElementById("rejectLeaveModal").classList.remove("show");
}

async function rejectLeave() {
    const id = document.getElementById("rejectLeaveId").value;
    const description = document.getElementById("rejectLeaveRemark").value.trim();

    if (!description) {
        showToast("⚠️ Admin description is required before rejecting", "warning");
        return;
    }

    const res = await apiRequest(`/leaves/${id}/reject`, "PATCH", { admin_description: description });
    if (res && res.status === "success") {
        showToast(res.message, "success");
        closeRejectLeaveModal();
        loadLeaves(lvPage);
    } else if (res) {
        showToast(res.message || "Failed to reject", "error");
    }
}
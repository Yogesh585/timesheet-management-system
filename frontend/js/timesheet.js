/* ================================================
   TIMESHEET.JS — Timesheet Management
   ================================================ */

let tsPage = 1;
let tsEditingId = null;
const role = localStorage.getItem("role");

document.addEventListener("DOMContentLoaded", () => {
    if (!checkAuth()) return;
    loadTimesheets();

    const searchInput = document.getElementById("tsSearch");
    if (searchInput) {
        searchInput.addEventListener("input", debounce(() => { tsPage = 1; loadTimesheets(); }));
    }

    const statusFilter = document.getElementById("tsStatusFilter");
    if (statusFilter) statusFilter.addEventListener("change", () => { tsPage = 1; loadTimesheets(); });

    const dateFrom = document.getElementById("tsDateFrom");
    const dateTo = document.getElementById("tsDateTo");
    if (dateFrom) dateFrom.addEventListener("change", () => { tsPage = 1; loadTimesheets(); });
    if (dateTo) dateTo.addEventListener("change", () => { tsPage = 1; loadTimesheets(); });
});

async function loadTimesheets(page = 1) {
    tsPage = page;
    const search = document.getElementById("tsSearch")?.value || "";
    const status = document.getElementById("tsStatusFilter")?.value || "";
    const dateFrom = document.getElementById("tsDateFrom")?.value || "";
    const dateTo = document.getElementById("tsDateTo")?.value || "";

    let url = `/timesheets/?page=${page}&per_page=10`;
    if (search) url += `&search=${encodeURIComponent(search)}`;
    if (status) url += `&status=${status}`;
    if (dateFrom) url += `&date_from=${dateFrom}`;
    if (dateTo) url += `&date_to=${dateTo}`;

    const res = await apiRequest(url);
    if (!res || res.status !== "success") return;

    const { items, pagination } = res.data;
    const tbody = document.getElementById("timesheetTable");
    const isAdmin = role === "ADMIN";

    if (!items.length) {
        tbody.innerHTML = `<tr><td colspan="${isAdmin ? 8 : 7}" class="text-center text-muted" style="padding:40px">No timesheets found</td></tr>`;
    } else {
        tbody.innerHTML = items.map(ts => `
            <tr>
                ${isAdmin ? `<td><div class="emp-info"><div class="emp-avatar">${getInitials(ts.employee_name)}</div><div class="emp-name">${ts.employee_name || '-'}</div></div></td>` : ''}
                <td>${ts.project_name}</td>
                <td>${ts.task_name}</td>
                <td>${formatDate(ts.work_date)}</td>
                <td>${ts.hours_worked}h</td>
                <td>${getStatusBadge(ts.status)}</td>
                <td>${ts.review_comment || '-'}</td>
                <td>
                    <div class="action-buttons">
                        ${isAdmin && ts.status === 'Submitted' ? `
                            <button class="btn-icon approve" title="Approve" onclick="approveTimesheet(${ts.id})"><i class="bi bi-check-circle-fill"></i></button>
                            <button class="btn-icon delete" title="Reject" onclick="openRejectModal(${ts.id})"><i class="bi bi-x-circle-fill"></i></button>
                        ` : ''}
                        ${!isAdmin && ts.status === 'Draft' ? `
                            <button class="btn-icon edit" title="Edit" onclick="editTimesheet(${ts.id})"><i class="bi bi-pencil-fill"></i></button>
                            <button class="btn-icon approve" title="Submit" onclick="submitTimesheet(${ts.id})"><i class="bi bi-send-fill"></i></button>
                            <button class="btn-icon delete" title="Delete" onclick="deleteTimesheet(${ts.id})"><i class="bi bi-trash-fill"></i></button>
                        ` : ''}
                    </div>
                </td>
            </tr>
        `).join("");
    }

    const pagDiv = document.getElementById("timesheetPagination");
    if (pagDiv) pagDiv.innerHTML = renderPagination(pagination, "loadTimesheets");
}

function openTimesheetModal() {
    tsEditingId = null;
    document.getElementById("tsModalTitle").textContent = "New Timesheet";
    document.getElementById("timesheetForm").reset();
    document.getElementById("timesheetModal").classList.add("show");
}

async function editTimesheet(id) {
    const res = await apiRequest(`/timesheets/${id}`);
    if (!res || res.status !== "success") return;

    const ts = res.data;
    tsEditingId = id;

    document.getElementById("tsModalTitle").textContent = "Edit Timesheet";
    document.getElementById("formProject").value = ts.project_name || "";
    document.getElementById("formTask").value = ts.task_name || "";
    document.getElementById("formWorkDate").value = ts.work_date || "";
    document.getElementById("formHours").value = ts.hours_worked || "";
    document.getElementById("formDescription").value = ts.description || "";

    document.getElementById("timesheetModal").classList.add("show");
}

function closeTimesheetModal() {
    document.getElementById("timesheetModal").classList.remove("show");
    tsEditingId = null;
}

async function saveTimesheet() {
    const data = {
        project_name: document.getElementById("formProject").value.trim(),
        task_name: document.getElementById("formTask").value.trim(),
        work_date: document.getElementById("formWorkDate").value,
        hours_worked: parseFloat(document.getElementById("formHours").value),
        description: document.getElementById("formDescription").value.trim()
    };

    if (!data.project_name || !data.task_name || !data.work_date || !data.hours_worked) {
        showToast("Please fill all required fields", "warning");
        return;
    }

    if (data.hours_worked <= 0 || data.hours_worked > 24) {
        showToast("Hours must be between 0 and 24", "warning");
        return;
    }

    let res;
    if (tsEditingId) {
        res = await apiRequest(`/timesheets/${tsEditingId}`, "PUT", data);
    } else {
        res = await apiRequest("/timesheets/", "POST", data);
    }

    if (res && res.status === "success") {
        showToast(res.message, "success");
        closeTimesheetModal();
        loadTimesheets(tsPage);
    } else if (res) {
        showToast(res.message || "Operation failed", "error");
    }
}

async function submitTimesheet(id) {
    if (!confirmAction("Submit this timesheet for review?")) return;

    const res = await apiRequest(`/timesheets/${id}/submit`, "PATCH");
    if (res && res.status === "success") {
        showToast(res.message, "success");
        loadTimesheets(tsPage);
    } else if (res) {
        showToast(res.message || "Failed to submit", "error");
    }
}

async function deleteTimesheet(id) {
    if (!confirmAction("Delete this timesheet?")) return;

    const res = await apiRequest(`/timesheets/${id}`, "DELETE");
    if (res && res.status === "success") {
        showToast(res.message, "success");
        loadTimesheets(tsPage);
    } else if (res) {
        showToast(res.message || "Failed to delete", "error");
    }
}

async function approveTimesheet(id) {
    if (!confirmAction("Approve this timesheet?")) return;

    const res = await apiRequest(`/timesheets/${id}/approve`, "PATCH", { review_comment: "Approved" });
    if (res && res.status === "success") {
        showToast(res.message, "success");
        loadTimesheets(tsPage);
    } else if (res) {
        showToast(res.message || "Failed to approve", "error");
    }
}

function openRejectModal(id) {
    document.getElementById("rejectTimesheetId").value = id;
    document.getElementById("rejectComment").value = "";
    document.getElementById("rejectModal").classList.add("show");
}

function closeRejectModal() {
    document.getElementById("rejectModal").classList.remove("show");
}

async function rejectTimesheet() {
    const id = document.getElementById("rejectTimesheetId").value;
    const comment = document.getElementById("rejectComment").value.trim();

    if (!comment) {
        showToast("Review comment is required", "warning");
        return;
    }

    const res = await apiRequest(`/timesheets/${id}/reject`, "PATCH", { review_comment: comment });
    if (res && res.status === "success") {
        showToast(res.message, "success");
        closeRejectModal();
        loadTimesheets(tsPage);
    } else if (res) {
        showToast(res.message || "Failed to reject", "error");
    }
}
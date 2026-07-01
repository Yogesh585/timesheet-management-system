/* ================================================
   REPORTS.JS — Reports Module
   ================================================ */

document.addEventListener("DOMContentLoaded", () => {
    if (!checkAdminAuth()) return;
    loadReportDepartments();
});

async function loadReportDepartments() {
    const res = await apiRequest("/employees/departments");
    if (!res || res.status !== "success") return;

    const select = document.getElementById("reportDepartment");
    if (select) {
        select.innerHTML = '<option value="">All Departments</option>' +
            res.data.map(d => `<option value="${d.id}">${d.department_name}</option>`).join("");
    }
}

async function generateReport(type) {
    const dateFrom = document.getElementById("reportDateFrom")?.value || "";
    const dateTo = document.getElementById("reportDateTo")?.value || "";
    const deptId = document.getElementById("reportDepartment")?.value || "";

    let url = `/reports/${type}?`;
    if (dateFrom) url += `&date_from=${dateFrom}`;
    if (dateTo) url += `&date_to=${dateTo}`;
    if (deptId) url += `&department_id=${deptId}`;

    showLoader();
    const res = await apiRequest(url);
    hideLoader();

    if (!res || res.status !== "success") {
        showToast("Failed to generate report", "error");
        return;
    }

    const data = res.data;
    const resultDiv = document.getElementById("reportResult");
    if (!resultDiv) return;

    let html = "";

    if (type === "employees") {
        html = `
            <table class="data-table">
                <thead><tr>
                    <th>Employee ID</th><th>Name</th><th>Email</th>
                    <th>Department</th><th>Total Hours</th><th>Total Leaves</th><th>Status</th>
                </tr></thead>
                <tbody>
                    ${data.map(e => `<tr>
                        <td>${e.employee_id}</td><td>${e.full_name}</td><td>${e.email}</td>
                        <td>${e.department_name || '-'}</td><td>${e.total_hours || 0}h</td>
                        <td>${e.total_leaves || 0} days</td><td>${getEmployeeBadge(e.status)}</td>
                    </tr>`).join("")}
                </tbody>
            </table>`;
    } else if (type === "timesheets") {
        html = `
            <table class="data-table">
                <thead><tr>
                    <th>Employee</th><th>Project</th><th>Task</th>
                    <th>Date</th><th>Hours</th><th>Status</th>
                </tr></thead>
                <tbody>
                    ${data.map(t => `<tr>
                        <td>${t.employee_name || '-'}</td><td>${t.project_name}</td><td>${t.task_name}</td>
                        <td>${formatDate(t.work_date)}</td><td>${t.hours_worked}h</td><td>${getStatusBadge(t.status)}</td>
                    </tr>`).join("")}
                </tbody>
            </table>`;
    } else if (type === "leaves") {
        html = `
            <table class="data-table">
                <thead><tr>
                    <th>Employee</th><th>Type</th><th>From</th>
                    <th>To</th><th>Days</th><th>Status</th>
                </tr></thead>
                <tbody>
                    ${data.map(l => `<tr>
                        <td>${l.employee_name || '-'}</td><td>${l.leave_type}</td>
                        <td>${formatDate(l.start_date)}</td><td>${formatDate(l.end_date)}</td>
                        <td>${l.total_days}</td><td>${getStatusBadge(l.status)}</td>
                    </tr>`).join("")}
                </tbody>
            </table>`;
    } else if (type === "productivity") {
        html = `
            <table class="data-table">
                <thead><tr>
                    <th>Employee ID</th><th>Name</th><th>Total Hours</th>
                    <th>Entries</th><th>Avg Hours/Entry</th>
                </tr></thead>
                <tbody>
                    ${data.map(p => `<tr>
                        <td>${p.employee_id}</td><td>${p.full_name}</td>
                        <td>${p.total_hours}h</td><td>${p.total_entries}</td><td>${p.avg_hours}h</td>
                    </tr>`).join("")}
                </tbody>
            </table>`;
    }

    if (!data.length) {
        html = '<div class="empty-state"><i class="bi bi-inbox"></i><p>No data found for the selected filters</p></div>';
    }

    resultDiv.innerHTML = html;
    document.getElementById("reportResultSection").style.display = "block";
}

async function exportReport(format, type) {
    const dateFrom = document.getElementById("reportDateFrom")?.value || "";
    const dateTo = document.getElementById("reportDateTo")?.value || "";
    const token = localStorage.getItem("token");

    let url = `http://127.0.0.1:5000/api/reports/export/${format}/${type}?`;
    if (dateFrom) url += `&date_from=${dateFrom}`;
    if (dateTo) url += `&date_to=${dateTo}`;

    showLoader();

    try {
        const response = await fetch(url, {
            headers: { "Authorization": `Bearer ${token}` }
        });

        if (!response.ok) {
            const err = await response.json();
            showToast(err.message || "Export failed", "error");
            hideLoader();
            return;
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = downloadUrl;
        a.download = `${type}_report.${format === "excel" ? "xlsx" : "pdf"}`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(downloadUrl);

        showToast(`${format.toUpperCase()} exported successfully`, "success");
    } catch (error) {
        showToast("Export failed. Please try again.", "error");
    }

    hideLoader();
}

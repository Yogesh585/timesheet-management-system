/* ================================================
   EMPLOYEE.JS — Employee Management
   ================================================ */

let currentPage = 1;
let editingId = null;

document.addEventListener("DOMContentLoaded", () => {
    if (!checkAdminAuth()) return;
    loadEmployees();
    loadDepartments();
    loadDesignations();

    // Search
    const searchInput = document.getElementById("empSearch");
    if (searchInput) {
        searchInput.addEventListener("input", debounce(() => {
            currentPage = 1;
            loadEmployees();
        }));
    }

    // Filters
    const deptFilter = document.getElementById("deptFilter");
    const statusFilter = document.getElementById("statusFilter");
    if (deptFilter) deptFilter.addEventListener("change", () => { currentPage = 1; loadEmployees(); });
    if (statusFilter) statusFilter.addEventListener("change", () => { currentPage = 1; loadEmployees(); });
});

async function loadEmployees(page = 1) {
    currentPage = page;
    const search = document.getElementById("empSearch")?.value || "";
    const department_id = document.getElementById("deptFilter")?.value || "";
    const status = document.getElementById("statusFilter")?.value || "";

    let url = `/employees/?page=${page}&per_page=10`;
    if (search) url += `&search=${encodeURIComponent(search)}`;
    if (department_id) url += `&department_id=${department_id}`;
    if (status) url += `&status=${status}`;

    const res = await apiRequest(url);
    if (!res || res.status !== "success") return;

    const { items, pagination } = res.data;
    const tbody = document.getElementById("employeeTable");

    if (!items.length) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted" style="padding:40px">No employees found</td></tr>';
    } else {
        tbody.innerHTML = items.map(emp => `
            <tr>
                <td>
                    <div class="emp-info">
                        <div class="emp-avatar">${getInitials(emp.full_name)}</div>
                        <div>
                            <div class="emp-name">${emp.full_name}</div>
                            <div class="emp-email">${emp.email}</div>
                        </div>
                    </div>
                </td>
                <td>${emp.employee_id}</td>
                <td>${emp.department_name || '-'}</td>
                <td>${emp.designation_name || '-'}</td>
                <td>${emp.mobile || '-'}</td>
                <td>${getEmployeeBadge(emp.status)}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon edit" title="Edit" onclick="editEmployee(${emp.id})"><i class="bi bi-pencil-fill"></i></button>
                        <button class="btn-icon ${emp.status ? 'delete' : 'approve'}" title="${emp.status ? 'Deactivate' : 'Activate'}" onclick="toggleEmployeeStatus(${emp.id}, ${emp.status})">
                            <i class="bi ${emp.status ? 'bi-person-dash-fill' : 'bi-person-check-fill'}"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join("");
    }

    const pagDiv = document.getElementById("employeePagination");
    if (pagDiv) pagDiv.innerHTML = renderPagination(pagination, "loadEmployees");
}

async function loadDepartments() {
    const res = await apiRequest("/employees/departments");
    if (!res || res.status !== "success") return;

    const depts = res.data;

    // Populate filter
    const filter = document.getElementById("deptFilter");
    if (filter) {
        filter.innerHTML = '<option value="">All Departments</option>' +
            depts.map(d => `<option value="${d.id}">${d.department_name}</option>`).join("");
    }

    // Populate form
    const select = document.getElementById("formDepartment");
    if (select) {
        select.innerHTML = '<option value="">Select Department</option>' +
            depts.map(d => `<option value="${d.id}">${d.department_name}</option>`).join("");
    }
}

async function loadDesignations() {
    const res = await apiRequest("/employees/designations");
    if (!res || res.status !== "success") return;

    const desigs = res.data;
    const select = document.getElementById("formDesignation");
    if (select) {
        select.innerHTML = '<option value="">Select Designation</option>' +
            desigs.map(d => `<option value="${d.id}">${d.designation_name}</option>`).join("");
    }
}

function openAddModal() {
    editingId = null;
    document.getElementById("modalTitle").textContent = "Add Employee";
    document.getElementById("employeeForm").reset();
    // Show password section for new employee
    document.getElementById("passwordSection").style.display = "block";
    document.getElementById("formPassword").required = true;
    document.getElementById("employeeModal").classList.add("show");
}

async function editEmployee(id) {
    const res = await apiRequest(`/employees/${id}`);
    if (!res || res.status !== "success") return;

    const emp = res.data;
    editingId = id;

    document.getElementById("modalTitle").textContent = "Edit Employee";
    document.getElementById("formEmpId").value = emp.employee_id || "";
    document.getElementById("formName").value = emp.full_name || "";
    document.getElementById("formEmail").value = emp.email || "";
    document.getElementById("formMobile").value = emp.mobile || "";
    document.getElementById("formDepartment").value = emp.department_id || "";
    document.getElementById("formDesignation").value = emp.designation_id || "";
    document.getElementById("formJoiningDate").value = emp.joining_date || "";
    document.getElementById("formAddress").value = emp.address || "";

    // Disable employee_id and email for editing; hide password
    document.getElementById("formEmpId").disabled = true;
    document.getElementById("formEmail").disabled = true;
    document.getElementById("passwordSection").style.display = "none";
    document.getElementById("formPassword").required = false;

    document.getElementById("employeeModal").classList.add("show");
}

function closeModal() {
    document.getElementById("employeeModal").classList.remove("show");
    document.getElementById("formEmpId").disabled = false;
    document.getElementById("formEmail").disabled = false;
    document.getElementById("passwordSection").style.display = "block";
    document.getElementById("formPassword").required = true;
    editingId = null;
}

async function saveEmployee() {
    const data = {
        employee_id: document.getElementById("formEmpId").value.trim(),
        full_name: document.getElementById("formName").value.trim(),
        email: document.getElementById("formEmail").value.trim(),
        mobile: document.getElementById("formMobile").value.trim(),
        department_id: document.getElementById("formDepartment").value || null,
        designation_id: document.getElementById("formDesignation").value || null,
        joining_date: document.getElementById("formJoiningDate").value || null,
        address: document.getElementById("formAddress").value.trim()
    };

    if (!data.full_name || (!editingId && (!data.employee_id || !data.email))) {
        showToast("Please fill required fields", "warning");
        return;
    }

    // Password required only when adding
    if (!editingId) {
        const password = document.getElementById("formPassword").value;
        if (!password) {
            showToast("Please set a temporary password for this employee", "warning");
            return;
        }
        data.password = password;
    }

    let res;
    if (editingId) {
        res = await apiRequest(`/employees/${editingId}`, "PUT", data);
    } else {
        res = await apiRequest("/employees/", "POST", data);
    }

    if (res && res.status === "success") {
        showToast(res.message, "success");
        closeModal();
        loadEmployees(currentPage);
    } else if (res) {
        showToast(res.message || "Operation failed", "error");
    }
}

function toggleFormPassword() {
    const input = document.getElementById("formPassword");
    const icon = document.getElementById("formPasswordEyeIcon");
    if (input.type === "password") {
        input.type = "text";
        icon.className = "bi bi-eye-slash-fill";
    } else {
        input.type = "password";
        icon.className = "bi bi-eye-fill";
    }
}

async function toggleEmployeeStatus(id, currentStatus) {
    const action = currentStatus ? "deactivate" : "activate";
    if (!confirmAction(`Are you sure you want to ${action} this employee?`)) return;

    const res = await apiRequest(`/employees/${id}/status`, "PATCH");
    if (res && res.status === "success") {
        showToast(res.message, "success");
        loadEmployees(currentPage);
    } else if (res) {
        showToast(res.message || "Operation failed", "error");
    }
}
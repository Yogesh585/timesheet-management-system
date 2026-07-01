/* ================================================
   DASHBOARD.JS — Dashboard Logic
   ================================================ */

document.addEventListener("DOMContentLoaded", async () => {
    const role = localStorage.getItem("role");

    if (role === "ADMIN") {
        await loadAdminDashboard();
    } else {
        await loadUserDashboard();
    }
});

// ---- Admin Dashboard ----
async function loadAdminDashboard() {
    if (!checkAdminAuth()) return;

    const res = await apiRequest("/dashboard/admin");
    if (!res || res.status !== "success") return;

    const { stats, charts, recentActivities } = res.data;

    // Animate stat counters
    const statMap = {
        "statTotalEmployees": stats.totalEmployees,
        "statActiveEmployees": stats.activeEmployees,
        "statTotalTimesheets": stats.totalTimesheets,
        "statPendingTimesheets": stats.pendingTimesheets,
        "statApprovedTimesheets": stats.approvedTimesheets,
        "statRejectedTimesheets": stats.rejectedTimesheets,
        "statLeaveRequests": stats.leaveRequests,
        "statApprovedLeaves": stats.approvedLeaves
    };

    Object.entries(statMap).forEach(([id, value]) => {
        const el = document.getElementById(id);
        if (el) animateCounter(el, value);
    });

    // Welcome name
    const user = getCurrentUser();
    const welcomeEl = document.getElementById("welcomeName");
    if (welcomeEl && user) {
        welcomeEl.textContent = `Welcome back, ${user.name}!`;
    }

    // Date
    const dateEl = document.getElementById("welcomeDate");
    if (dateEl) {
        dateEl.textContent = new Date().toLocaleDateString("en-IN", {
            weekday: "long", year: "numeric", month: "long", day: "numeric"
        });
    }

    // Charts
    if (charts.weeklyHours) {
        const ctx = document.getElementById("weeklyHoursChart");
        if (ctx) createBarChart(ctx, charts.weeklyHours.labels, charts.weeklyHours.data, "Hours");
    }

    if (charts.leaveStats) {
        const ctx = document.getElementById("leaveStatsChart");
        if (ctx) createDoughnutChart(
            ctx,
            Object.keys(charts.leaveStats),
            Object.values(charts.leaveStats),
            [CHART_COLORS.warning, CHART_COLORS.success, CHART_COLORS.danger]
        );
    }

    if (charts.productivity) {
        const ctx = document.getElementById("productivityChart");
        if (ctx) createBarChart(ctx, charts.productivity.labels, charts.productivity.data, "Hours");
    }

    if (charts.timesheetStatus) {
        const ctx = document.getElementById("timesheetStatusChart");
        if (ctx) createPieChart(
            ctx,
            Object.keys(charts.timesheetStatus),
            Object.values(charts.timesheetStatus),
            [CHART_COLORS.success, CHART_COLORS.warning, CHART_COLORS.danger, CHART_COLORS.gray]
        );
    }

    // Recent Activities
    const actList = document.getElementById("recentActivities");
    if (actList && recentActivities) {
        actList.innerHTML = recentActivities.length
            ? recentActivities.map(a => `
                <div class="activity-item">
                    <div class="activity-dot"></div>
                    <div>
                        <div class="activity-text">${a.activity}</div>
                        <div class="activity-time">${formatDateTime(a.created_at)}</div>
                    </div>
                </div>
            `).join("")
            : '<div class="empty-state"><p>No recent activities</p></div>';
    }
}

// ---- User Dashboard ----
async function loadUserDashboard() {
    if (!checkAuth()) return;

    const res = await apiRequest("/dashboard/user");
    if (!res || res.status !== "success") return;

    const { stats, charts, employee } = res.data;

    // Welcome
    const welcomeEl = document.getElementById("welcomeName");
    if (welcomeEl && employee) {
        welcomeEl.textContent = `Welcome back, ${employee.full_name}!`;
    }

    const dateEl = document.getElementById("welcomeDate");
    if (dateEl) {
        dateEl.textContent = new Date().toLocaleDateString("en-IN", {
            weekday: "long", year: "numeric", month: "long", day: "numeric"
        });
    }

    // Stats
    const userStatMap = {
        "statTotalHours": Math.round(stats.totalHours),
        "statSubmitted": stats.submitted,
        "statApproved": stats.approved,
        "statPending": stats.pending,
        "statLeaveBalance": stats.leaveBalance,
        "statLeaveRequests": stats.leaveRequests
    };

    Object.entries(userStatMap).forEach(([id, value]) => {
        const el = document.getElementById(id);
        if (el) animateCounter(el, value);
    });

    // Charts
    if (charts.monthlyHours) {
        const ctx = document.getElementById("monthlyHoursChart");
        if (ctx) createBarChart(ctx, charts.monthlyHours.labels, charts.monthlyHours.data, "Hours");
    }

    if (charts.leaveSummary) {
        const ctx = document.getElementById("leaveSummaryChart");
        if (ctx) createDoughnutChart(
            ctx,
            Object.keys(charts.leaveSummary),
            Object.values(charts.leaveSummary)
        );
    }

    if (charts.leaveBalance) {
        const balDiv = document.getElementById("leaveBalanceCards");
        if (balDiv) {
            const names = { casual: "Casual Leave", sick: "Sick Leave", earned: "Earned Leave", wfh: "Work From Home" };
            balDiv.innerHTML = Object.entries(charts.leaveBalance).map(([key, val]) => `
                <div class="leave-balance-card">
                    <div class="leave-type-label">${names[key] || key}</div>
                    <div class="leave-type-value">${val}</div>
                    <div class="leave-type-sub">days remaining</div>
                </div>
            `).join("");
        }
    }
}
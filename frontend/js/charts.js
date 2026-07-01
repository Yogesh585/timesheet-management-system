/* ================================================
   CHARTS.JS — Reusable Chart.js Factories
   ================================================ */

const CHART_COLORS = {
    primary: "#2563EB",
    primaryLight: "rgba(37,99,235,0.2)",
    secondary: "#06B6D4",
    secondaryLight: "rgba(6,182,212,0.2)",
    success: "#10B981",
    successLight: "rgba(16,185,129,0.2)",
    danger: "#EF4444",
    dangerLight: "rgba(239,68,68,0.2)",
    warning: "#F59E0B",
    warningLight: "rgba(245,158,11,0.2)",
    purple: "#8B5CF6",
    purpleLight: "rgba(139,92,246,0.2)",
    gray: "#64748B",
    grayLight: "rgba(100,116,139,0.2)"
};

const CHART_PALETTE = [
    CHART_COLORS.primary,
    CHART_COLORS.secondary,
    CHART_COLORS.success,
    CHART_COLORS.warning,
    CHART_COLORS.danger,
    CHART_COLORS.purple
];

// ---- Common Defaults ----
function getChartDefaults() {
    const isDark = document.documentElement.getAttribute("data-theme") !== "light";
    return {
        color: isDark ? "#94A3B8" : "#64748B",
        borderColor: isDark ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.06)"
    };
}

// ---- Bar Chart ----
function createBarChart(ctx, labels, data, label = "Hours") {
    const defaults = getChartDefaults();

    return new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: label,
                data: data,
                backgroundColor: createGradient(ctx, CHART_COLORS.primary, CHART_COLORS.primaryLight),
                borderColor: CHART_COLORS.primary,
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false,
                barThickness: 28,
                maxBarThickness: 40
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: getTooltipConfig()
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: defaults.color, font: { family: "Poppins", size: 12 } }
                },
                y: {
                    grid: { color: defaults.borderColor },
                    ticks: { color: defaults.color, font: { family: "Poppins", size: 12 } },
                    beginAtZero: true
                }
            }
        }
    });
}

// ---- Doughnut Chart ----
function createDoughnutChart(ctx, labels, data, colors = null) {
    const defaults = getChartDefaults();
    const bgColors = colors || CHART_PALETTE.slice(0, labels.length);

    return new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: bgColors,
                borderWidth: 0,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "72%",
            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        color: defaults.color,
                        font: { family: "Poppins", size: 12 },
                        padding: 16,
                        usePointStyle: true,
                        pointStyleWidth: 10
                    }
                },
                tooltip: getTooltipConfig()
            }
        }
    });
}

// ---- Line Chart ----
function createLineChart(ctx, labels, data, label = "Data") {
    const defaults = getChartDefaults();

    return new Chart(ctx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: label,
                data: data,
                borderColor: CHART_COLORS.primary,
                backgroundColor: CHART_COLORS.primaryLight,
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: CHART_COLORS.primary,
                pointBorderColor: "#fff",
                pointBorderWidth: 2,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: getTooltipConfig()
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: defaults.color, font: { family: "Poppins", size: 12 } }
                },
                y: {
                    grid: { color: defaults.borderColor },
                    ticks: { color: defaults.color, font: { family: "Poppins", size: 12 } },
                    beginAtZero: true
                }
            }
        }
    });
}

// ---- Pie Chart ----
function createPieChart(ctx, labels, data, colors = null) {
    const defaults = getChartDefaults();
    const bgColors = colors || CHART_PALETTE.slice(0, labels.length);

    return new Chart(ctx, {
        type: "pie",
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: bgColors,
                borderWidth: 2,
                borderColor: document.documentElement.getAttribute("data-theme") === "light" ? "#fff" : "#1E293B",
                hoverOffset: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        color: defaults.color,
                        font: { family: "Poppins", size: 12 },
                        padding: 16,
                        usePointStyle: true
                    }
                },
                tooltip: getTooltipConfig()
            }
        }
    });
}

// ---- Tooltip Config ----
function getTooltipConfig() {
    return {
        backgroundColor: "rgba(15,23,42,0.9)",
        titleFont: { family: "Poppins", size: 13, weight: "600" },
        bodyFont: { family: "Poppins", size: 12 },
        titleColor: "#F1F5F9",
        bodyColor: "#CBD5E1",
        borderColor: "rgba(255,255,255,0.1)",
        borderWidth: 1,
        cornerRadius: 8,
        padding: 12,
        displayColors: true
    };
}

// ---- Gradient Helper ----
function createGradient(ctx, color1, color2) {
    if (ctx instanceof HTMLCanvasElement) {
        const gradient = ctx.getContext("2d").createLinearGradient(0, 0, 0, ctx.height);
        gradient.addColorStop(0, color1);
        gradient.addColorStop(1, color2);
        return gradient;
    }
    return color1;
}

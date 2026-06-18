const colors = {
    Low: "#16a34a",
    Medium: "#f59e0b",
    High: "#f97316",
    Critical: "#dc2626",
    Compliant: "#16a34a",
    Partial: "#f59e0b",
    "Non-Compliant": "#dc2626",
    "Not Reviewed": "#64748b",
    Implemented: "#16a34a",
    Planned: "#2563eb",
    "Needs Review": "#f59e0b",
    Open: "#dc2626",
    Investigating: "#f97316",
    Resolved: "#16a34a",
    Closed: "#64748b",
    blue: "#2563eb",
    green: "#16a34a",
    amber: "#f59e0b",
    orange: "#f97316",
    red: "#dc2626",
    slate: "#334155",
    gray: "#64748b"
};

async function getJson(url) {
    const response = await fetch(url);
    return response.json();
}

function palette(labels) {
    return labels.map(label => colors[label] || colors[label?.replace(" ", "")] || colors.blue);
}

function chart(id, type, labels, values, label, extra = {}) {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    if (typeof Chart === "undefined") {
        drawFallbackChart(canvas, labels, values, type);
        return;
    }
    new Chart(canvas, {
        type,
        data: {
            labels,
            datasets: [{
                label,
                data: values,
                backgroundColor: palette(labels),
                borderColor: "#ffffff",
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { position: "bottom" } },
            scales: type === "bar" ? { y: { beginAtZero: true } } : {},
            ...extra
        }
    });
}

function drawFallbackChart(canvas, labels, values, type) {
    const ctx = canvas.getContext("2d");
    const width = canvas.width = canvas.clientWidth || 520;
    const height = canvas.height = 260;
    ctx.clearRect(0, 0, width, height);
    ctx.font = "12px Arial";
    ctx.fillStyle = "#667085";
    const total = values.reduce((sum, value) => sum + Number(value || 0), 0) || 1;
    if (type === "doughnut") {
        let start = -Math.PI / 2;
        const cx = 90;
        const cy = 105;
        const radius = 72;
        labels.forEach((label, index) => {
            const value = Number(values[index] || 0);
            const angle = (value / total) * Math.PI * 2;
            ctx.beginPath();
            ctx.moveTo(cx, cy);
            ctx.arc(cx, cy, radius, start, start + angle);
            ctx.closePath();
            ctx.fillStyle = palette(labels)[index];
            ctx.fill();
            start += angle;
            ctx.fillRect(205, 45 + index * 28, 12, 12);
            ctx.fillStyle = "#14213d";
            ctx.fillText(`${label}: ${value}`, 225, 56 + index * 28);
        });
        ctx.beginPath();
        ctx.arc(cx, cy, 38, 0, Math.PI * 2);
        ctx.fillStyle = "#ffffff";
        ctx.fill();
        return;
    }
    const max = Math.max(...values.map(v => Number(v || 0)), 1);
    const left = 145;
    const barH = Math.max(16, Math.floor((height - 40) / labels.length) - 8);
    labels.forEach((label, index) => {
        const value = Number(values[index] || 0);
        const y = 25 + index * (barH + 10);
        const barW = Math.max(4, ((width - left - 45) * value) / max);
        ctx.fillStyle = "#475569";
        ctx.fillText(String(label).slice(0, 22), 8, y + barH - 3);
        ctx.fillStyle = palette(labels)[index] || colors.blue;
        ctx.fillRect(left, y, barW, barH);
        ctx.fillStyle = "#14213d";
        ctx.fillText(value, left + barW + 8, y + barH - 3);
    });
}

function badge(value) {
    const cls = String(value).toLowerCase();
    return `<span class="badge ${cls}">${value}</span>`;
}

function table(id, headers, rows) {
    const el = document.getElementById(id);
    if (!el) return;
    el.innerHTML = `<thead><tr>${headers.map(h => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody>`;
}

async function loadKpis() {
    const el = document.getElementById("kpiGrid");
    if (!el) return;
    const kpis = await getJson("/api/kpis");
    const items = [
        ["Total Risks", kpis.totalRisks, "RK", "Register scope", "neutral"],
        ["Critical Risks", kpis.criticalRisks, "CR", "Requires action", "critical"],
        ["Open Risks", kpis.openRisks, "OP", "Active exposure", "high"],
        ["Mitigated Risks", kpis.mitigatedRisks, "MT", "Closed-loop progress", "low"],
        ["Compliance Coverage", `${kpis.complianceCoverage}%`, "CP", "Mapped controls", "medium"],
        ["Critical Assets", kpis.criticalAssets, "AS", "Tier-one systems", "critical"],
        ["Open Mitigations", kpis.openMitigations, "AC", "Tracked actions", "high"],
        ["Compliance Gaps", kpis.complianceGaps, "GP", "Needs review", "medium"],
        ["Average Risk Score", kpis.averageRiskScore, "SC", "Inherent rating", "neutral"]
    ];
    el.innerHTML = items.map(([label, value, icon, trend, status]) => `
        <article class="kpi ${status}">
            <div class="kpi-icon">${icon}</div>
            <div class="kpi-body">
                <span>${label}</span>
                <strong>${value}</strong>
                <small>${trend}</small>
            </div>
        </article>`).join("");
}

function heatColor(score) {
    if (score <= 5) return colors.green;
    if (score <= 10) return colors.amber;
    if (score <= 15) return colors.orange;
    return colors.red;
}

async function loadHeatmap() {
    const el = document.getElementById("heatmap");
    if (!el) return;
    const data = await getJson("/api/risk-heatmap");
    const countFor = (likelihood, impact) => {
        const found = data.find(item => item.likelihood === likelihood && item.impact === impact);
        return found ? found.value : 0;
    };
    let html = `<div class="heat-label corner">Likelihood / Impact</div>`;
    for (let impact = 1; impact <= 5; impact++) html += `<div class="heat-label">I${impact}</div>`;
    for (let likelihood = 5; likelihood >= 1; likelihood--) {
        html += `<div class="heat-label">L${likelihood}</div>`;
        for (let impact = 1; impact <= 5; impact++) {
            const score = likelihood * impact;
            const count = countFor(likelihood, impact);
            html += `<div class="heat-cell" style="background:${heatColor(score)}"><strong>${count}</strong><small>Score ${score}</small></div>`;
        }
    }
    el.innerHTML = html;
}

async function loadCharts() {
    const severity = await getJson("/api/risk-severity");
    chart("severityChart", "doughnut", severity.map(x => x.label), severity.map(x => x.value), "Risks");

    const depts = await getJson("/api/risks-by-department");
    chart("departmentChart", "bar", depts.map(x => x.label), depts.map(x => x.value), "Risks", { indexAxis: "y" });

    const categories = await getJson("/api/risks-by-category");
    chart("categoryChart", "bar", categories.map(x => x.label), categories.map(x => x.value), "Risks", { indexAxis: "y" });

    const status = await getJson("/api/risk-status");
    chart("statusChart", "doughnut", status.map(x => x.label), status.map(x => x.value), "Risks");

    const controls = await getJson("/api/control-effectiveness");
    chart("controlChart", "bar", controls.map(x => x.label), controls.map(x => x.value), "Controls");

    const mitigation = await getJson("/api/mitigation-progress");
    chart("mitigationChart", "bar", mitigation.map(x => x.label), mitigation.map(x => x.value), "Average Progress");

    const compliance = await getJson("/api/compliance-status");
    const frameworks = [...new Set(compliance.map(x => x.framework))];
    const statuses = [...new Set(compliance.map(x => x.status))];
    const canvas = document.getElementById("complianceChart");
    if (canvas && typeof Chart === "undefined") {
        const totals = frameworks.map(framework => compliance.filter(x => x.framework === framework).reduce((sum, row) => sum + row.value, 0));
        drawFallbackChart(canvas, frameworks, totals, "bar");
        return;
    }
    if (canvas && typeof Chart !== "undefined") {
        new Chart(canvas, {
            type: "bar",
            data: {
                labels: frameworks,
                datasets: statuses.map(status => ({
                    label: status,
                    data: frameworks.map(framework => {
                        const row = compliance.find(x => x.framework === framework && x.status === status);
                        return row ? row.value : 0;
                    }),
                    backgroundColor: colors[status] || colors.blue
                }))
            },
            options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom" } }, scales: { y: { beginAtZero: true } } }
        });
    }
}

async function loadDashboardTables() {
    const critical = await getJson("/api/critical-risks");
    table("criticalRisks", ["Risk", "Asset", "Score", "Owner", "Target"], critical.map(r => `<tr><td><strong>${r.risk_title}</strong></td><td>${r.asset_name}</td><td><span class="score-chip">${r.inherent_score}</span></td><td>${r.risk_owner}</td><td>${r.target_resolution_date}</td></tr>`));

    const mitigations = await getJson("/api/open-mitigations");
    table("openMitigations", ["Action", "Owner", "Due", "Progress"], mitigations.map(m => `<tr><td>${m.action_plan}</td><td>${m.owner}</td><td>${m.due_date}</td><td><div class="progress progress-${m.progress_percent >= 70 ? "good" : m.progress_percent >= 35 ? "watch" : "risk"}"><span style="width:${m.progress_percent}%"></span></div><small>${m.progress_percent}%</small></td></tr>`));

    const assets = await getJson("/api/top-critical-assets");
    table("topAssets", ["Asset", "Department", "Criticality", "Exposure"], assets.map(a => `<tr><td><strong>${a.asset_name}</strong></td><td>${a.department_name}</td><td>${badge(a.criticality)}</td><td>${a.exposure_score}</td></tr>`));

    const incidents = await getJson("/api/recent-incidents");
    table("recentIncidents", ["Date", "Incident", "Severity", "Status"], incidents.map(i => `<tr><td>${i.incident_date}</td><td>${i.incident_title}</td><td>${badge(i.severity)}</td><td>${badge(i.status)}</td></tr>`));

    const gaps = await getJson("/api/compliance-gaps");
    table("complianceGaps", ["Framework", "Requirement", "Control", "Status"], gaps.map(g => `<tr><td>${g.framework}</td><td>${g.requirement_code} ${g.requirement_title}</td><td>${g.control_name}</td><td>${badge(g.compliance_status)}</td></tr>`));
}

document.addEventListener("DOMContentLoaded", () => {
    loadKpis();
    loadCharts();
    loadHeatmap();
    loadDashboardTables();
});

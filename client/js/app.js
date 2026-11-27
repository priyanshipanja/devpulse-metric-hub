/**
 * DevPulse - Frontend Application Controller
 * Handles real-time polling, state management, modal interactions, and API communication.
 */

(function () {
  const API_BASE = ""; // Relative path to native backend

  // DOM Elements
  const kpiHealth = document.getElementById("kpi-health");
  const kpiHealthSub = document.getElementById("kpi-health-sub");
  const kpiLatency = document.getElementById("kpi-latency");
  const kpiUptime = document.getElementById("kpi-uptime");
  const kpiDeploys = document.getElementById("kpi-deploys");
  const liveTimestamp = document.getElementById("live-timestamp");

  const cpuBar = document.getElementById("cpu-bar");
  const cpuVal = document.getElementById("cpu-val");
  const memBar = document.getElementById("mem-bar");
  const memVal = document.getElementById("mem-val");
  const rpsVal = document.getElementById("rps-val");
  const errVal = document.getElementById("err-val");

  const servicesTbody = document.getElementById("services-tbody");
  const servicesCount = document.getElementById("services-count");
  const activityList = document.getElementById("activity-list");

  const btnRefresh = document.getElementById("btn-refresh");
  const btnOpenModal = document.getElementById("btn-open-modal");
  const btnCloseModal = document.getElementById("btn-close-modal");
  const btnCancelModal = document.getElementById("btn-cancel-modal");
  const serviceModal = document.getElementById("service-modal");
  const serviceForm = document.getElementById("service-form");
  const btnSimulate = document.getElementById("btn-simulate-event");

  // =========================================================================
  // API Fetchers
  // =========================================================================

  async function fetchOverview() {
    try {
      const res = await fetch(`${API_BASE}/api/overview`);
      const data = await res.json();

      kpiHealth.textContent = `${data.system_health_pct}%`;
      kpiHealthSub.textContent = `${data.healthy_services} of ${data.total_services} operational`;
      kpiLatency.textContent = `${data.avg_latency_ms} ms`;
      kpiUptime.textContent = `${data.avg_uptime_pct}%`;
      kpiDeploys.textContent = data.total_deploys;

      const date = new Date(data.server_time);
      liveTimestamp.textContent = `Server synchronized at ${date.toLocaleTimeString()}`;
    } catch (err) {
      console.warn("Error loading overview metrics:", err);
    }
  }

  async function fetchServices() {
    try {
      const res = await fetch(`${API_BASE}/api/services`);
      const data = await res.json();
      renderServices(data.services || []);
    } catch (err) {
      console.warn("Error loading services:", err);
    }
  }

  async function fetchActivities() {
    try {
      const res = await fetch(`${API_BASE}/api/activities?limit=15`);
      const data = await res.json();
      renderActivities(data.activities || []);
    } catch (err) {
      console.warn("Error loading activities:", err);
    }
  }

  async function fetchRealtimeTelemetry() {
    try {
      const res = await fetch(`${API_BASE}/api/metrics/realtime`);
      const data = await res.json();

      cpuBar.style.width = `${data.cpu_usage}%`;
      cpuVal.textContent = `${data.cpu_usage}%`;

      memBar.style.width = `${data.memory_usage}%`;
      memVal.textContent = `${data.memory_usage}%`;

      rpsVal.textContent = `${data.requests_per_sec.toLocaleString()} rps`;
      errVal.textContent = `${data.error_rate}%`;
    } catch (err) {
      console.warn("Error loading telemetry:", err);
    }
  }

  // =========================================================================
  // Renderers
  // =========================================================================

  function renderServices(services) {
    servicesCount.textContent = `${services.length} Services`;
    servicesTbody.innerHTML = "";

    services.forEach((s) => {
      const tr = document.createElement("tr");

      let statusBadge = `<span class="status-indicator-pill status-operational">Operational</span>`;
      if (s.status === "degraded") {
        statusBadge = `<span class="status-indicator-pill status-degraded">Degraded</span>`;
      } else if (s.status === "outage") {
        statusBadge = `<span class="status-indicator-pill status-outage">Outage</span>`;
      }

      tr.innerHTML = `
        <td class="service-title-cell">${escapeHtml(s.name)}</td>
        <td><span class="badge badge-neutral">${escapeHtml(s.category)}</span></td>
        <td>${statusBadge}</td>
        <td class="latency-cell">${s.latency_ms} ms</td>
        <td class="latency-cell text-accent">${s.uptime_pct}%</td>
      `;
      servicesTbody.appendChild(tr);
    });
  }

  function renderActivities(activities) {
    activityList.innerHTML = "";

    activities.forEach((a) => {
      const item = document.createElement("div");
      item.className = "activity-item";

      let iconType = "icon-commit";
      let iconSymbol = "📦";
      if (a.type === "deploy") {
        iconType = "icon-deploy";
        iconSymbol = "🚀";
      } else if (a.type === "alert") {
        iconType = "icon-alert";
        iconSymbol = "⚠️";
      }

      item.innerHTML = `
        <div class="activity-icon ${iconType}">
          ${iconSymbol}
        </div>
        <div class="activity-content">
          <div class="activity-msg">${escapeHtml(a.message)}</div>
          <div class="activity-meta">
            <span><strong>${escapeHtml(a.author)}</strong></span>
            <span>•</span>
            <span>${escapeHtml(a.service_name || "System")}</span>
            <span>•</span>
            <span>${a.created_at || "recently"}</span>
          </div>
        </div>
      `;
      activityList.appendChild(item);
    });
  }

  function escapeHtml(str) {
    if (!str) return "";
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  // =========================================================================
  // Modal & User Interactions
  // =========================================================================

  function openModal() {
    serviceModal.classList.remove("hidden");
  }

  function closeModal() {
    serviceModal.classList.add("hidden");
    serviceForm.reset();
  }

  btnOpenModal.addEventListener("click", openModal);
  btnCloseModal.addEventListener("click", closeModal);
  btnCancelModal.addEventListener("click", closeModal);

  serviceModal.addEventListener("click", (e) => {
    if (e.target === serviceModal) closeModal();
  });

  serviceForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const payload = {
      name: document.getElementById("srv-name").value.trim(),
      category: document.getElementById("srv-category").value,
      status: document.getElementById("srv-status").value,
      latency_ms: parseInt(document.getElementById("srv-latency").value, 10),
      uptime_pct: parseFloat(document.getElementById("srv-uptime").value),
    };

    try {
      const res = await fetch(`${API_BASE}/api/services`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const err = await res.json();
        alert(err.error || "Failed to register service");
        return;
      }

      closeModal();
      refreshAll();
    } catch (err) {
      alert("Error contacting server: " + err);
    }
  });

  btnSimulate.addEventListener("click", async () => {
    const messages = [
      "Merged PR #142: Enable HTTP/3 QUIC connection pooling",
      "Auto-scaled replica pods in cluster us-west-2 (from 4 to 8 instances)",
      "Triggered database WAL checkpoint - backup archived to S3",
      "Completed security scan: 0 critical vulnerabilities found",
    ];
    const authors = ["Priyanshi Panja", "CI/CD Pipeline", "SRE Bot"];
    const randomMsg = messages[Math.floor(Math.random() * messages.length)];
    const randomAuthor = authors[Math.floor(Math.random() * authors.length)];

    await fetch(`${API_BASE}/api/activities`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        service_id: 1,
        type: "deploy",
        author: randomAuthor,
        message: randomMsg,
        branch: "main",
        status: "success",
      }),
    });

    fetchActivities();
    fetchOverview();
  });

  btnRefresh.addEventListener("click", () => {
    refreshAll();
  });

  function refreshAll() {
    fetchOverview();
    fetchServices();
    fetchActivities();
    fetchRealtimeTelemetry();
  }

  // Initial load
  refreshAll();

  // 2.5s Real-time telemetry interval polling
  setInterval(fetchRealtimeTelemetry, 2500);
  setInterval(fetchOverview, 8000);
})();

async function fetchJson(path) {
  const response = await fetch(path, { cache: "no-store", signal: AbortSignal.timeout(5000) });
  const data = await response.json().catch(() => ({}));
  return { response, data };
}

function setStatus(el, ok, label) {
  el.className = "status " + (ok ? "online" : "offline");
  el.textContent = label;
}

async function refreshDashboard() {
  const healthEl = document.getElementById("dashHealth");
  const readyEl = document.getElementById("dashReady");
  const details = document.getElementById("statusDetails");

  const [{ response: hRes, data: health }, { response: rRes, data: ready }, { data: status }] =
    await Promise.all([
      fetchJson("/health"),
      fetchJson("/ready"),
      fetchJson("/api/status").then((x) => x),
    ]);

  setStatus(healthEl, hRes.ok, hRes.ok ? `Health: ${health.status}` : `Health: unhealthy (${hRes.status})`);
  setStatus(readyEl, rRes.ok, rRes.ok ? `Ready: ${ready.status}` : `Ready: not ready`);

  if (details && status) {
    details.innerHTML = `
      <dt>Application</dt><dd>${status.application}</dd>
      <dt>Version</dt><dd>${status.version}</dd>
      <dt>Complaints stored</dt><dd>${status.complaints_total}</dd>
      <dt>Simulated failure active</dt><dd>${status.simulated_failure}</dd>
    `;
  }
}

refreshDashboard();
setInterval(refreshDashboard, 3000);
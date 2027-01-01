async function ping(id, path, okText) {
  const el = document.getElementById(id);
  if (!el) return;
  try {
    const r = await fetch(path, { cache: "no-store" });
    const data = await r.json().catch(() => ({}));
    const ok = r.ok && (path.includes("health") ? data.status === "healthy" : true);
    el.className = "status " + (ok ? "healthy" : "unhealthy");
    el.textContent = ok ? okText : "Failed";
  } catch {
    el.className = "status unhealthy";
    el.textContent = "Unreachable";
  }
}
document.addEventListener("DOMContentLoaded", () => {
  ping("liveHealth", "/health", "Healthy");
  ping("liveReady", "/ready", "Ready");
  setInterval(() => { ping("liveHealth", "/health", "Healthy"); ping("liveReady", "/ready", "Ready"); }, 8000);
});

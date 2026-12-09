// Module 1: confirm the API is reachable from the browser.
const statusEl = document.getElementById("api-status");

async function showApiStatus() {
  try {
    const res = await fetch("/health");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    statusEl.textContent = `API ${data.status} — ${data.service} v${data.version}`;
    statusEl.className = "status up";
  } catch (err) {
    statusEl.textContent = `API unreachable: ${err.message}`;
    statusEl.className = "status down";
  }
}

showApiStatus();

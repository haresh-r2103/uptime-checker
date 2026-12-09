// Frontend for the uptime checker: submits a URL, then refreshes the history.
// Talks to POST /api/checks and GET /api/checks; all error text shown to the
// user comes from the API's own `error.message`.

const form = document.getElementById("check-form");
const input = document.getElementById("url-input");
const submitBtn = document.getElementById("submit-btn");
const messageEl = document.getElementById("message");
const resultEl = document.getElementById("result");
const historyBody = document.getElementById("history-body");
const historyCount = document.getElementById("history-count");
const historyEmpty = document.getElementById("history-empty");

const fields = {
  pill: document.getElementById("result-pill"),
  url: document.getElementById("result-url"),
  status: document.getElementById("r-status"),
  latency: document.getElementById("r-latency"),
  title: document.getElementById("r-title"),
  ctype: document.getElementById("r-ctype"),
  size: document.getElementById("r-size"),
  final: document.getElementById("r-final"),
};

/** Prepend https:// when the user types a bare host; the API stays strict. */
function normaliseUrl(raw) {
  const value = raw.trim();
  return /^https?:\/\//i.test(value) ? value : `https://${value}`;
}

function showMessage(text, kind) {
  messageEl.textContent = text;
  messageEl.className = `message ${kind}`;
  messageEl.hidden = false;
  // Drop any earlier result, so the message is never read as that card's outcome.
  resultEl.hidden = true;
}

function clearMessage() {
  messageEl.hidden = true;
}

function formatBytes(bytes) {
  if (bytes === null || bytes === undefined) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function formatTime(iso) {
  return new Date(iso).toLocaleTimeString();
}

function shorten(text, max) {
  if (!text) return "—";
  return text.length > max ? `${text.slice(0, max - 1)}…` : text;
}

/** Read the API's error envelope, falling back to the HTTP status. */
async function errorMessage(response) {
  try {
    const body = await response.json();
    if (body.error && body.error.message) return body.error.message;
  } catch {
    // response carried no JSON body
  }
  return `Request failed with HTTP ${response.status}.`;
}

function renderResult(check) {
  fields.pill.textContent = check.up ? "UP" : "DOWN";
  fields.pill.className = `pill ${check.up ? "up" : "down"}`;
  fields.url.textContent = check.url;
  fields.url.href = check.url;
  fields.status.textContent = `${check.status_code} ${check.reason}`.trim();
  fields.latency.textContent = `${check.latency_ms} ms`;
  fields.title.textContent = check.title || "—";
  fields.ctype.textContent = check.content_type || "—";
  fields.size.textContent = formatBytes(check.content_length);
  fields.final.textContent = check.redirected ? check.final_url : "no redirect";
  resultEl.hidden = false;
}

function renderHistory(history) {
  historyCount.textContent =
    history.total === 1 ? "1 check" : `${history.total} checks`;
  historyBody.replaceChildren();

  for (const check of history.checks) {
    const row = document.createElement("tr");
    const cells = [
      check.id,
      check.up ? "UP" : "DOWN",
      shorten(check.url, 42),
      shorten(check.title, 30),
      `${check.latency_ms} ms`,
      formatTime(check.checked_at),
    ];
    cells.forEach((value, index) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      if (index === 1) {
        cell.className = check.up ? "cell-up" : "cell-down";
        cell.title = `${check.status_code} ${check.reason}`.trim();
      }
      if (index === 2) cell.title = check.url;
      if (index === 3 && check.title) cell.title = check.title;
      row.appendChild(cell);
    });
    historyBody.appendChild(row);
  }

  historyEmpty.hidden = history.total > 0;
}

async function loadHistory() {
  try {
    const response = await fetch("/api/checks");
    if (!response.ok) throw new Error(await errorMessage(response));
    renderHistory(await response.json());
  } catch (err) {
    showMessage(`Could not load history: ${err.message}`, "error");
  }
}

async function submitCheck(event) {
  event.preventDefault();
  const url = normaliseUrl(input.value);
  if (!url) return;

  clearMessage();
  submitBtn.disabled = true;
  submitBtn.textContent = "Checking…";

  try {
    const response = await fetch("/api/checks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    if (!response.ok) {
      showMessage(await errorMessage(response), "error");
    } else {
      renderResult(await response.json());
      input.value = "";
    }
  } catch (err) {
    showMessage(`Could not reach the API: ${err.message}`, "error");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Check";
    await loadHistory();
  }
}

form.addEventListener("submit", submitCheck);
loadHistory();

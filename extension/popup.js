const DEFAULT_API_BASE = "https://ai-phishing-detection-alert-system.onrender.com";

const urlInput = document.getElementById("urlInput");
const scanBtn = document.getElementById("scanBtn");
const resultCard = document.getElementById("resultCard");
const apiInput = document.getElementById("apiInput");
const saveApiBtn = document.getElementById("saveApiBtn");

function renderResult(result) {
  resultCard.className = `card ${result.verdict}`;
  resultCard.textContent = "";

  const heading = document.createElement("div");
  const strong = document.createElement("strong");
  strong.textContent = `${result.verdict.toUpperCase()} — ${result.risk_score}% risk`;
  heading.appendChild(strong);
  resultCard.appendChild(heading);

  const urlLine = document.createElement("div");
  urlLine.className = "muted";
  urlLine.textContent = result.url;
  resultCard.appendChild(urlLine);

  if (result.reasons && result.reasons.length > 0) {
    const list = document.createElement("ul");
    for (const reason of result.reasons) {
      const li = document.createElement("li");
      li.textContent = reason;
      list.appendChild(li);
    }
    resultCard.appendChild(list);
  }
}

function renderError(message) {
  resultCard.className = "card";
  resultCard.textContent = message;
}

async function init() {
  const { apiBaseUrl } = await chrome.storage.local.get(["apiBaseUrl"]);
  apiInput.value = apiBaseUrl || DEFAULT_API_BASE;

  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab && tab.url && (tab.url.startsWith("http://") || tab.url.startsWith("https://"))) {
    urlInput.value = tab.url;
    const key = `scan_${tab.id}`;
    const stored = await chrome.storage.local.get([key]);
    if (stored[key]) {
      renderResult(stored[key]);
    }
  }
}

scanBtn.addEventListener("click", async () => {
  const targetUrl = urlInput.value.trim();
  if (!targetUrl) {
    renderError("Enter a URL to scan.");
    return;
  }

  resultCard.className = "card muted";
  resultCard.textContent = "Scanning...";

  try {
    const apiBase = (apiInput.value.trim() || DEFAULT_API_BASE).replace(/\/+$/, "");
    const response = await fetch(`${apiBase}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: targetUrl }),
    });
    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.detail || `HTTP ${response.status}`);
    }
    renderResult(await response.json());
  } catch (err) {
    renderError(`API error: ${err.message}`);
  }
});

saveApiBtn.addEventListener("click", async () => {
  const cleaned = (apiInput.value.trim() || DEFAULT_API_BASE).replace(/\/+$/, "");
  await chrome.storage.local.set({ apiBaseUrl: cleaned });
  apiInput.value = cleaned;
  saveApiBtn.textContent = "Saved";
  setTimeout(() => {
    saveApiBtn.textContent = "Save API URL";
  }, 1200);
});

init();
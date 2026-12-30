const DEFAULT_API_BASE = "https://ai-phishing-detection-alert-system.onrender.com";

async function getApiBaseUrl() {
  const data = await chrome.storage.local.get(["apiBaseUrl"]);
  return (data.apiBaseUrl || DEFAULT_API_BASE).replace(/\/+$/, "");
}

function shouldSkipUrl(rawUrl) {
  if (!rawUrl || (!rawUrl.startsWith("http://") && !rawUrl.startsWith("https://"))) {
    return true;
  }
  try {
    const parsed = new URL(rawUrl);
    return parsed.hostname === "127.0.0.1" || parsed.hostname === "localhost";
  } catch {
    return true;
  }
}

async function updateBadge(tabId, verdict) {
  const map = {
    phishing: { text: "!", color: "#dc2626" },
    suspicious: { text: "?", color: "#d97706" },
    safe: { text: "OK", color: "#16a34a" },
  };
  const style = map[verdict] || { text: "", color: "#64748b" };
  await chrome.action.setBadgeText({ tabId, text: style.text });
  await chrome.action.setBadgeBackgroundColor({ tabId, color: style.color });
}

chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (changeInfo.status !== "complete" || shouldSkipUrl(tab.url)) {
    return;
  }

  try {
    const apiBase = await getApiBaseUrl();
    const response = await fetch(`${apiBase}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: tab.url }),
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const result = await response.json();
    await chrome.storage.local.set({ [`scan_${tabId}`]: result });
    await updateBadge(tabId, result.verdict);

    if (result.verdict === "phishing" || result.verdict === "suspicious") {
      chrome.tabs
        .sendMessage(tabId, { type: "PHISHING_ALERT", result })
        .catch(() => {});
    }
  } catch (err) {
    console.warn("Phishing check failed:", err.message);
    await chrome.action.setBadgeText({ tabId, text: "" });
  }
});

chrome.tabs.onRemoved.addListener(async (tabId) => {
  await chrome.storage.local.remove(`scan_${tabId}`);
});
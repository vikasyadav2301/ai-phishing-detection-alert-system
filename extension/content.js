chrome.runtime.onMessage.addListener((message) => {
  if (message.type !== "PHISHING_ALERT" || !message.result) {
    return;
  }

  const existing = document.getElementById("ai-phishing-alert-banner");
  if (existing) {
    existing.remove();
  }

  const { verdict, risk_score: riskScore, reasons } = message.result;
  const isHighRisk = verdict === "phishing";

  const banner = document.createElement("div");
  banner.id = "ai-phishing-alert-banner";
  Object.assign(banner.style, {
    position: "fixed",
    top: "0",
    left: "0",
    right: "0",
    zIndex: "2147483647",
    backgroundColor: isHighRisk ? "#991b1b" : "#92400e",
    color: "#ffffff",
    padding: "12px 16px",
    fontFamily: "system-ui, -apple-system, sans-serif",
    fontSize: "14px",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: "12px",
    boxShadow: "0 2px 10px rgba(0, 0, 0, 0.25)",
  });

  const textWrap = document.createElement("div");
  const title = document.createElement("strong");
  title.textContent = `${isHighRisk ? "PHISHING ALERT" : "SUSPICIOUS SITE"} (${riskScore}% risk): `;
  textWrap.appendChild(title);

  const detail = document.createElement("span");
  detail.textContent =
    reasons && reasons.length > 0
      ? reasons.slice(0, 2).join(" • ")
      : "This URL triggered ML phishing risk indicators.";
  textWrap.appendChild(detail);

  const closeBtn = document.createElement("button");
  closeBtn.textContent = "Dismiss";
  Object.assign(closeBtn.style, {
    background: "#ffffff",
    color: "#111827",
    border: "none",
    borderRadius: "4px",
    padding: "6px 12px",
    cursor: "pointer",
    fontWeight: "600",
    flexShrink: "0",
  });
  closeBtn.addEventListener("click", () => banner.remove());

  banner.appendChild(textWrap);
  banner.appendChild(closeBtn);
  document.body.prepend(banner);
});
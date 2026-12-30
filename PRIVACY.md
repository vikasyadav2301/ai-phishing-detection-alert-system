# Privacy Policy — AI Phishing Detection & Alert System

**Last updated:** December 2026

## Single Purpose
This extension evaluates web URLs for phishing indicators using a machine learning API and alerts users about suspicious pages.

## What Data Is Processed
- When a tab finishes loading an `http://` or `https://` page, or when you manually click **Scan URL**, the extension sends the page URL to the configured backend API endpoint (`/predict`).
- Local extension settings (your configured Backend API URL and latest per-tab scan result) are stored locally in your browser using `chrome.storage.local`.

## What Data Is Not Collected
- No passwords, form inputs, cookies, browsing accounts, or full page contents are collected or transmitted.
- Per-tab scan results are cleared from local storage when a tab is closed.
- No data is sold to third parties or used for advertising.

## Contact
Project repository: https://github.com/vikasyadav2301/ai-phishing-detection-alert-system
# AI-Enabled Phishing Detection and Alert System

Real-time URL phishing analysis and browser warning system built with a **Random Forest** classifier, a **FastAPI** backend, and a **Chrome Manifest V3** extension.

## Architecture

1. **Chrome Extension (`extension/`)** checks active tab URLs on navigation via a Manifest V3 service worker and supports manual URL scanning in the popup.
2. **FastAPI Backend (`backend/main.py`)** extracts 16 lexical URL features (`backend/features.py`) and returns a verdict (`safe`, `suspicious`, or `phishing`), risk score, and triggered reasons.
3. **Alert Banner (`extension/content.js`)** injects a dismissible warning bar at the top of suspicious or phishing pages.

## Quick Start (Local)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe train.py
.\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

Load the extension in Chrome:
1. Open `chrome://extensions`
2. Turn on **Developer mode**
3. Click **Load unpacked** and select the `extension/` folder

## Training on Real Datasets

The default `python train.py` runs a 36-row synthetic smoke test (`.example` URLs) purely to verify the pipeline. Before citing accuracy metrics, pass a labeled CSV (`url,label` where `0` = legitimate and `1` = phishing):

```powershell
.\venv\Scripts\python.exe train.py --csv path\to\dataset.csv
```

## API Endpoints

- `GET /health` — API and model load status
- `POST /predict` — JSON body `{"url": "https://example.com"}`
## Live Backend API

- Base URL: https://ai-phishing-detection-alert-system.onrender.com
- Health check: https://ai-phishing-detection-alert-system.onrender.com/health
- Interactive docs: https://ai-phishing-detection-alert-system.onrender.com/docs

*Note: Hosted on Render Free tier; idle instances spin down and can delay requests by 50 seconds or more.*

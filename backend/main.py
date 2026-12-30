from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from features import FEATURE_NAMES, extract_features, features_to_vector, get_risk_reasons

MODEL_PATH = Path(__file__).resolve().parent / "model.joblib"
state = {"model": None, "dataset_mode": None}


@asynccontextmanager
async def lifespan(app: FastAPI):
    if MODEL_PATH.exists():
        bundle = joblib.load(MODEL_PATH)
        state["model"] = bundle["model"]
        state["dataset_mode"] = bundle.get("dataset_mode", "unknown")
    yield
    state["model"] = None


app = FastAPI(
    title="AI Phishing Detection & Alert System API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class PredictRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "model_loaded": state["model"] is not None,
        "dataset_mode": state["dataset_mode"],
    }


@app.post("/predict")
def predict_url(payload: PredictRequest):
    if state["model"] is None:
        raise HTTPException(
            status_code=503,
            detail="Model file not found. Run 'python train.py' inside backend/ first.",
        )

    features = extract_features(payload.url)
    vector_df = pd.DataFrame([features_to_vector(features)], columns=FEATURE_NAMES)
    phishing_prob = float(state["model"].predict_proba(vector_df)[0][1])

    if phishing_prob >= 0.70:
        verdict = "phishing"
    elif phishing_prob >= 0.40:
        verdict = "suspicious"
    else:
        verdict = "safe"

    return {
        "url": payload.url,
        "verdict": verdict,
        "risk_score": round(phishing_prob * 100),
        "phishing_probability": round(phishing_prob, 4),
        "reasons": get_risk_reasons(features),
        "dataset_mode": state["dataset_mode"],
    }
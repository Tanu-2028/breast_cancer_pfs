import json
from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
BASE = Path(__file__).resolve().parent.parent
MODEL = joblib.load(BASE / "models" / "cox_pfs.joblib")
META = json.loads((BASE / "models" / "meta.json").read_text())

FEATURES = META["features"]
MEDIAN, MEAN, STD = META["median"], META["mean"], META["std"]
Q33, Q66 = META["risk_q33"], META["risk_q66"]
TIMES = [180, 365, 730]
DISCLAIMER = "Research prototype for a student project. Not for medical use."

app = FastAPI(title="Breast Cancer PFS Predictor")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

class PatientIn(BaseModel):
    features: dict[str, float | None] = {}

def score(patient: PatientIn):
    unknown =[k for k in patient.features if k not in FEATURES]
    if unknown:
        raise HTTPException(422, f"Unknown features: {unknown}")
    z = {}
    for f in FEATURES:
        v = patient.features.get(f)
        if v is None:
            v = MEDIAN[f]
        z[f] = (v - MEAN[f]) / STD[f]
    row = pd.DataFrame([z], columns=FEATURES)
    risk = float(MODEL.predict_partial_hazard(row).iloc[0])
    sf = MODEL.predict_survival_function(row, times=TIMES).iloc[:, 0]
    group = "Low" if risk < Q33 else "Medium" if risk < Q66 else "High"
    return z, risk, sf.values, group

@app.get("/health")
def health():
    return{"status": "ok", "n_features": len(FEATURES)}

@app.get("/features")
def features():
    return[{"name": f, "default": MEDIAN[f]} for f in FEATURES]

@app.post("/predict")
def predict(patient: PatientIn):
    _, risk, sf, group = score(patient)
    return{
        "risk_score": round(risk, 3),
        "risk_group": group,
        "progression_free_probability": {
            f"{t}_days": round(float(p), 3) for t, p in zip(TIMES, sf)
        },
        "disclaimer": DISCLAIMER,
    }

@app.post("/explain")
def explain(patient: PatientIn):
    z, *_ = score(patient)
    coef = MODEL.params_
    contrib = {f: float(coef[f] * z[f]) for f in FEATURES}
    top = sorted(contrib.items(), key=lambda kv: abs(kv[1]), reverse=True)[:8]
    return{
        "top_factors": [
            {
                "feature": k,
                "effect": round(v, 3),
                "direction": "raises risk" if v > 0 else "lowers risk",
            }
            for k, v in top
        ]
    }
# Breast Cancer Progression-Free Survival Predictor

Predicts the risk of disease progression and the chance of staying progression-free at 6, 12 and 24 months for patients with advanced breast cancer, using data from the first 99 days of treatment.

> Research prototype for a student project. Not for medical use.

## Data
Novartis "Breast Cancer Progression Prediction" Kaggle competition (1,146 training patients). The data is not included in this repo. Download it from Kaggle and place it in `data/novartis-breastcancer/`.

## Method
- Merged 8 longitudinal tables (vitals, ECG, ECOG, quality of life, prior therapy) into one row per patient (first, last, mean, min, max, change up to Day 99).
- Models compared with 5-fold cross-validation using Harrell's C-index:

| Model | Mean C-index |
|---|---|
| Cox PH (clinical features) | 0.6135 |
| XGBoost survival:cox (all features) | 0.5950 |
| XGBoost tuned (all features, shallow) | 0.6121 |
| XGBoost tuned (clinical, depth 3) | 0.6113 |
| XGBoost tuned (clinical, shallow) | 0.6108 |

- The final model is Cox PH (30 clinical features): the best score and easiest to explain.

## Limitations
The training data is an observational registry only. The hidden Kaggle test set also includes a clinical trial, so performance on new data may be lower.

## Project structure
- `notebooks/`: exploration, feature building, models, evaluation
- `models/`: saved Cox model and feature metadata
- `backend/`: FastAPI (`/predict`, `/explain`)
- `frontend/`: web form
- `reports/`: charts and comparison tables

## Run it
'''bash
pip install -r requirements.txt 
python -m uvicorn backend.main:app --reload'''

Then open 'frontend/index.html' with live Server.

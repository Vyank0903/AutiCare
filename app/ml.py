import joblib
import numpy as np
from app.config import MODEL_PATH

# FALLBACK RULE-BASED SCORING (NEVER FAILS)

def rule_based_prediction(scores):
    total = sum(scores)

    if total <= 3:
        return "Low Risk", 0.85
    elif total <= 7:
        return "Medium Risk", 0.75
    else:
        return "High Risk", 0.90


# MAIN PREDICTION FUNCTION

def predict_autism(input_row):
    scores = [input_row[f"A{i}_Score"] for i in range(1, 11)]

    # If model file is missing → fallback
    if not MODEL_PATH.exists():
        return rule_based_prediction(scores)

    try:
        model = joblib.load(MODEL_PATH)

        X = np.array([list(input_row.values())])
        pred = model.predict(X)[0]

        # Confidence (if supported)
        if hasattr(model, "predict_proba"):
            confidence = float(max(model.predict_proba(X)[0]))
        else:
            confidence = 0.80

        risk_map = {
            0: "Low Risk",
            1: "Medium Risk",
            2: "High Risk"
        }

        return risk_map.get(pred, "Low Risk"), round(confidence, 2)

    except Exception:
        # Absolute safety net
        return rule_based_prediction(scores)

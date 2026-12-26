"""Predict from parsed inputs using trusted local models only."""

import os
from pathlib import Path

import joblib

from qml.preprocessing import LABELS, extract_features

MODELS = Path(__file__).parent / "saved_models"


def load_model(model_path):
    """Never pass an uploaded file to joblib."""
    return joblib.load(model_path)


def predict(input_type, data):
    result = {"status": "unavailable", "predicted_label": None,
              "features": {}, "limitations": []}
    notes = result["limitations"]
    if input_type not in LABELS:
        notes.append("No document classifier is available.")
        return result

    try:
        value = data["url"] if input_type == "url" else data["records"]
        features = extract_features(value, input_type)
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
        result["status"] = "unknown"
        notes.append("Expected a valid URL or at least two valid, timezone-aware "
                     "login events within five minutes with success/failure outcomes.")
        return result

    name = os.getenv("THREATX_MODEL", "svm")
    if name not in {"svm", "qsvm", "hybrid"}:
        result["status"] = "error"
        notes.append("THREATX_MODEL must be svm, qsvm or hybrid.")
        return result
    source = input_type
    if input_type == "auth_csv" and os.getenv("THREATX_DEMO_AUTH") == "1":
        source = "demo"
        notes.append("Synthetic training data. For demonstrations only.")
    path = MODELS / f"{source}_{name}.joblib"
    try:
        model = load_model(path)
        label = str(model.predict([list(features.values())])[0])
        if label not in LABELS[input_type]:
            raise ValueError("Unexpected model label.")
    except FileNotFoundError:
        notes.append(f"No trained {source} {name} model is available.")
        return result
    except Exception:
        # A corrupt model or incompatible library must not break the dashboard.
        result["status"] = "error"
        notes.append(f"Could not load or run the {source} {name} model. Retrain locally.")
        return result

    result.update(status="ok", predicted_label=label, features=features)
    if input_type == "url":
        notes.append("Uses URL text only. A legitimate prediction cannot establish safety.")
    else:
        notes.append("Login activity alone cannot prove credential reuse.")
    return result

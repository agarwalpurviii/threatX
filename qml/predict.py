"""Model loading and prediction interfaces."""


def load_model(model_path):
    """Load a trusted, locally produced classifier artifact."""
    raise NotImplementedError("Model loading is pending.")


def predict(input_type, data):
    """Return status, predicted_label, features and limitations."""
    return {
        "status": "unavailable",
        "predicted_label": None,
        "features": {},
        "limitations": ["No trained QML classifier is available."],
    }

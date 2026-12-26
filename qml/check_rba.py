"""Offline distribution check on RBA. No ground-truth attack types."""

from collections import Counter

import pandas as pd

from qml.predict import MODELS, load_model
from qml.preprocessing import extract_features

COLUMNS = ["Login Timestamp", "User ID", "IP Address", "Login Successful"]


def windows(data):
    # Treat naive timestamps as UTC consistently for relative time calculations.
    times = pd.to_datetime(data["Login Timestamp"], format="mixed", utc=True)
    outcomes = data["Login Successful"].map({"True": "success", "False": "failure"})
    if outcomes.isna().any() or times.isna().any():
        raise ValueError("Invalid RBA timestamp or login outcome.")
    events = pd.DataFrame({
        "timestamp": times.astype(str),
        "account": data["User ID"],
        "source_ip": data["IP Address"],
        "outcome": outcomes,
    })
    for _, group in events.groupby(["source_ip", times.dt.floor("5min")], sort=False):
        if len(group) >= 2:
            yield group.to_dict("records")


def main():
    path = MODELS.parent / "datasets" / "rba.csv"
    data = pd.read_csv(path, dtype=str, usecols=COLUMNS, nrows=40000, keep_default_na=False)
    features = [list(extract_features(batch, "auth_csv").values()) for batch in windows(data)]
    if not features:
        raise ValueError("No repeated source IPs within five-minute windows.")
    print(len(data), "events,", len(features), "eligible windows")
    print("Demo predictions only. RBA has no three-class ground truth.")
    for name in ("svm", "qsvm", "hybrid"):
        model = load_model(MODELS / f"demo_{name}.joblib")
        print(name, dict(Counter(model.predict(features).tolist())))


if __name__ == "__main__":
    main()

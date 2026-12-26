"""Offline checks with temporary models and fictional records."""


import pytest

from backend.main import analyze_input
from qml import train
from qml.predict import predict
from qml.preprocessing import LABELS, clean_dataset, extract_features


def test_url_features():
    assert extract_features("https://www.example.com/", "url") == {
        "length": 24, "host_dots": 2, "digits": 0, "https": 1
    }
    with pytest.raises(ValueError):
        analyze_input("url", "example.com")


def test_conflicting_labels():
    rows = [{"url": "https://example.com", "label": label} for label in LABELS["url"]]
    with pytest.raises(ValueError):
        clean_dataset(rows, "url")


def test_missing_and_broken_models(tmp_path, monkeypatch):
    monkeypatch.setattr("qml.predict.MODELS", tmp_path)
    monkeypatch.setenv("THREATX_MODEL", "svm")
    url = {"url": "https://example.com/"}
    assert predict("url", url)["status"] == "unavailable"
    (tmp_path / "url_svm.joblib").write_bytes(b"")
    assert predict("url", url)["status"] == "error"
    assert predict("txt", {})["status"] == "unavailable"


def test_auth_models(tmp_path, monkeypatch):
    monkeypatch.setattr(train, "MODELS", tmp_path)
    monkeypatch.setattr("qml.predict.MODELS", tmp_path)
    monkeypatch.delenv("THREATX_DEMO_AUTH", raising=False)
    monkeypatch.setenv("THREATX_MODEL", "svm")
    train.train("demo")
    data = next(train.demo_examples())
    assert predict("auth_csv", data)["status"] == "unavailable"
    monkeypatch.setenv("THREATX_DEMO_AUTH", "1")
    for name in ("svm", "qsvm", "hybrid"):
        monkeypatch.setenv("THREATX_MODEL", name)
        result = predict("auth_csv", data)
        assert result["status"] == "ok"
        assert result["predicted_label"] in LABELS["auth_csv"]
        assert "Synthetic" in result["limitations"][0]
    data["records"][0]["outcome"] = "invalid"
    assert predict("auth_csv", data)["status"] == "unknown"


def test_hybrid_url_backend(tmp_path, monkeypatch):
    import joblib
    from qml.train_hybrid import train_hybrid

    monkeypatch.setattr("qml.predict.MODELS", tmp_path)
    monkeypatch.setenv("THREATX_MODEL", "hybrid")
    urls = ["https://example.com/", "http://demo-123.example/check"]
    features = [list(extract_features(url, "url").values()) for url in urls]
    model = train_hybrid(features, ["legitimate", "phishing"])
    joblib.dump(model, tmp_path / "url_hybrid.joblib")
    result = analyze_input("url", urls[0])["qml_result"]
    assert result["status"] == "ok"
    assert result["predicted_label"] == "legitimate"


def test_labelled_csv_training(tmp_path, monkeypatch):
    import csv

    monkeypatch.setattr(train, "DATA", tmp_path)
    monkeypatch.setattr(train, "MODELS", tmp_path)
    monkeypatch.setattr("qml.predict.MODELS", tmp_path)
    monkeypatch.delenv("THREATX_DEMO_AUTH", raising=False)
    monkeypatch.setenv("THREATX_MODEL", "hybrid")
    columns = ["window_id", "timestamp", "account", "source_ip", "outcome", "label"]
    with (tmp_path / "auth.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        for i, example in enumerate(train.demo_examples()):
            for event in example["records"]:
                writer.writerow(dict(event, window_id=i, label=example["label"]))
    train.train("auth_csv")
    result = predict("auth_csv", next(train.demo_examples()))
    assert result["status"] == "ok"
    assert result["predicted_label"] in LABELS["auth_csv"]


def test_rba_windows():
    import pandas as pd
    from qml.check_rba import COLUMNS, windows

    data = pd.DataFrame([
        ["2020-02-03 12:00:00", "a", "192.0.2.1", "True"],
        ["2020-02-03 12:02:00", "b", "192.0.2.1", "False"],
        ["2020-02-03 12:03:00", "a", "192.0.2.2", "False"],
        ["2020-02-03 12:05:00", "a", "192.0.2.1", "True"],
    ], columns=COLUMNS)
    batches = list(windows(data))
    assert len(batches) == 1
    features = extract_features(batches[0], "auth_csv")
    assert features["failure_ratio"] == 0.5
    assert features["unique_accounts"] == 2

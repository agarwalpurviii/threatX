"""Train all three classifiers offline with the same held-out examples."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter
from urllib.parse import urlsplit

import joblib
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix

from backend.file_reader import validate_url
from qml.preprocessing import LABELS, clean_dataset, extract_features, prepare_train_test
from qml.train_hybrid import train_hybrid
from qml.train_qsvm import train_qsvm
from qml.train_svm import train_svm

DATA = Path(__file__).parent / "datasets"
MODELS = Path(__file__).parent / "saved_models"


def url_examples():
    """Sample distinct hosts to keep the simulated kernel small."""
    data = pd.read_csv(DATA / "uci.zip", usecols=["URL", "label"])
    labels = {0: "phishing", 1: "legitimate"}
    hosts = set()
    counts = Counter()
    for url, code in data.sample(frac=1, random_state=42).itertuples(index=False, name=None):
        if counts[code] >= 150:
            continue
        try:
            host = urlsplit(validate_url(url)).hostname.removeprefix("www.")
        except ValueError:
            continue
        if host in hosts:
            continue
        hosts.add(host)
        counts[code] += 1
        yield {"url": url, "label": labels[code]}
        if len(hosts) == 300:
            break


def auth_examples():
    """Each window_id represents a separate labelled batch."""
    data = pd.read_csv(DATA / "auth.csv", dtype=str, keep_default_na=False)
    for window, rows in data.groupby("window_id"):
        if not window.strip() or rows.label.nunique() != 1:
            raise ValueError("Each window needs one ID and one label.")
        events = rows[["timestamp", "account", "source_ip", "outcome"]]
        yield {"records": events.to_dict("records"), "label": rows.label.iloc[0]}


def demo_examples():
    """Fictional local events for exercising the code only."""
    rng = Random(42)
    for label in sorted(LABELS["auth_csv"]):
        for i in range(40):
            normal = label == "normal"
            size = rng.randint(2, 10) if normal else rng.randint(5, 16)
            accounts = rng.randint(1, 2) if label == "brute_force" else size
            gap = rng.randint(3, 25) if normal else rng.randint(1, 8)
            events = []
            for j in range(size):
                minute, second = divmod(j * gap, 60)
                events.append({
                    "timestamp": f"2026-01-01T00:{minute:02}:{second:02}Z",
                    "source_ip": f"192.0.2.{i + 1}",
                    "account": f"demo-{i}-{rng.randrange(accounts)}",
                    "outcome": "failure" if rng.random() < (0.2 if normal else 0.9) else "success",
                })
            yield {"records": events, "label": label}


def train(source):
    kind = "url" if source == "url" else "auth_csv"
    reader = {"url": url_examples, "auth_csv": auth_examples, "demo": demo_examples}
    examples = clean_dataset(reader[source](), kind)
    labels = [label for _, label in examples]
    if set(labels) != LABELS[kind] or min(Counter(labels).values()) < 5:
        raise ValueError("Provide at least five examples per class.")
    print(source, Counter(labels))
    features = [list(extract_features(value, kind).values()) for value, _ in examples]
    train_x, test_x, train_y, test_y = prepare_train_test(features, labels)
    for name, fit in [("svm", train_svm), ("qsvm", train_qsvm), ("hybrid", train_hybrid)]:
        start = perf_counter()
        model = fit(train_x, train_y)
        trained = perf_counter()
        predictions = model.predict(test_x)
        print(name, f"fit {trained-start:.3f}s, test {perf_counter()-trained:.3f}s")
        print(classification_report(test_y, predictions, zero_division=0))
        print("Rows = actual, columns = predicted", sorted(set(labels)))
        print(confusion_matrix(test_y, predictions))
        joblib.dump(model, MODELS / f"{source}_{name}.joblib")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["url", "auth_csv", "demo"])
    train(parser.parse_args().source)

"""One example is a URL or a short batch of authentication events."""

from datetime import datetime, timezone
from ipaddress import ip_address
from urllib.parse import urlsplit

from sklearn.model_selection import train_test_split

from backend.file_reader import validate_url

LABELS = {
    "url": {"legitimate", "phishing"},
    "auth_csv": {"normal", "brute_force", "suspected_credential_stuffing"},
}


def clean_dataset(dataset, input_type):
    """Accept labelled dictionaries and reject inconsistent labels."""
    examples = {}
    for row in dataset:
        label = row["label"].strip().lower()
        if label not in LABELS[input_type]:
            raise ValueError("Unexpected training label.")
        if input_type == "url":
            value = validate_url(row["url"])
            key = value
        else:
            value = row["records"]
            key = tuple(sorted(tuple(sorted(event.items())) for event in value))
        if key in examples and examples[key][1] != label:
            raise ValueError("Conflicting labels for the same example.")
        examples[key] = (value, label)
    return list(examples.values())


def extract_features(records, input_type):
    """Use the same four numerical features at training and prediction time."""
    if input_type == "url":
        url = validate_url(records)
        parts = urlsplit(url)
        return {
            "length": len(url),
            "host_dots": parts.hostname.count("."),
            "digits": sum(c.isdigit() for c in url),
            "https": int(parts.scheme == "https"),
        }

    if input_type != "auth_csv" or len(records) < 2:
        raise ValueError("Expected a batch of at least two login events.")
    times = []
    accounts = set()
    failures = 0
    for event in records:
        timestamp = datetime.fromisoformat(event["timestamp"])
        if timestamp.tzinfo is None:
            raise ValueError("Include a time zone.")
        times.append(timestamp.astimezone(timezone.utc))
        ip_address(event["source_ip"])
        accounts.add(event["account"])
        outcome = event["outcome"].lower()
        if outcome not in {"success", "failure"}:
            raise ValueError("Unsupported login outcome.")
        failures += outcome == "failure"

    seconds = (max(times) - min(times)).total_seconds()
    if seconds > 300:
        raise ValueError("Use a single five-minute window.")
    return {
        "attempts": len(records),
        "failure_ratio": failures / len(records),
        "unique_accounts": len(accounts),
        "mean_gap_seconds": seconds / (len(records) - 1),
    }


def prepare_train_test(features, labels):
    """Scaling belongs in each model pipeline, fitted only on training rows."""
    return train_test_split(features, labels, test_size=0.2,
                            random_state=42, stratify=labels)

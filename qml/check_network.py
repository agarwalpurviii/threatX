"""Offline network-flow comparison. These features cannot score login CSVs."""

from pathlib import Path

import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix

from qml.preprocessing import prepare_train_test
from qml.train_hybrid import train_hybrid
from qml.train_qsvm import train_qsvm
from qml.train_svm import train_svm


def main():
    path = Path(__file__).parent / "datasets" / "talukdar.zip"
    data = pd.read_csv(path)
    classes = ["benign", "brute-force", "credential-stuffing"]
    selected = data[data.attack_type.isin(classes)]
    print("Available flows", selected.attack_type.value_counts().to_dict())
    # Limit the majority class to keep the simulated kernel small.
    benign = selected[selected.attack_type == "benign"].sample(108, random_state=42)
    sample = pd.concat([benign, selected[selected.attack_type != "benign"]])
    columns = ["src_port", "dst_port", "bytes_sent", "bytes_received"]
    features = sample[columns].to_numpy()
    train_x, test_x, train_y, test_y = prepare_train_test(features, sample.attack_type)
    print("Rows actual, columns predicted", classes)
    for fit in (train_svm, train_qsvm, train_hybrid):
        model = fit(train_x, train_y)
        predictions = model.predict(test_x)
        print(fit.__name__)
        print(classification_report(test_y, predictions, labels=classes, zero_division=0))
        print(confusion_matrix(test_y, predictions, labels=classes))


if __name__ == "__main__":
    main()

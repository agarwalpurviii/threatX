"""Interfaces for evaluating labelled experiments."""


def evaluate(y_true, y_pred):
    """Return accuracy, precision, recall and F1 for a labelled experiment."""
    raise NotImplementedError("Evaluation metrics are pending.")


def compare_models(y_true, classical, quantum, hybrid):
    """Compare classical, quantum and hybrid predictions on the same examples."""
    raise NotImplementedError("Model comparison is pending.")

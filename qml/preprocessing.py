"""Preparation interfaces for URL and authentication classifiers."""


def clean_dataset(dataset, input_type):
    """Validate and clean a labelled URL or authentication dataset."""
    raise NotImplementedError("Dataset cleaning is pending.")


def extract_features(records, input_type):
    """Produce lexical URL features or aggregate authentication events."""
    raise NotImplementedError("Feature extraction is pending.")


def prepare_train_test(features, labels):
    """Split labelled examples and fit scaling on the training portion only."""
    raise NotImplementedError("Train/test preparation is pending.")

"""Classical baseline."""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler
from sklearn.svm import SVC


def train_svm(features, labels):
    model = make_pipeline(MinMaxScaler(clip=True), SVC(kernel="rbf"))
    return model.fit(features, labels)

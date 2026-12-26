"""Train one SVM on the average of two similarity matrices."""

from sklearn.metrics.pairwise import rbf_kernel
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler
from sklearn.svm import SVC

from qml.train_qsvm import quantum_kernel


class HybridKernel:
    def __init__(self, dimensions):
        self.quantum = quantum_kernel(dimensions)

    def __call__(self, samples, training):
        # Match SVC's gamma="scale" using only the stored training examples.
        variance = training.var()
        gamma = 1 / (training.shape[1] * variance) if variance else 1.0
        classical = rbf_kernel(samples, training, gamma=gamma)
        quantum = self.quantum.evaluate(samples, training)
        return (classical + quantum) / 2


def train_hybrid(features, labels):
    kernel = HybridKernel(len(features[0]))
    model = make_pipeline(MinMaxScaler(clip=True), SVC(kernel=kernel))
    return model.fit(features, labels)

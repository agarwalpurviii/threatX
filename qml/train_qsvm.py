"""Small, locally simulated quantum kernel classifier."""

from qiskit.circuit.library import zz_feature_map
from qiskit_machine_learning.algorithms import QSVC
from qiskit_machine_learning.kernels import FidelityStatevectorKernel
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler


def quantum_kernel(dimensions):
    circuit = zz_feature_map(feature_dimension=dimensions, reps=1)
    return FidelityStatevectorKernel(feature_map=circuit)


def train_qsvm(features, labels):
    kernel = quantum_kernel(len(features[0]))
    model = make_pipeline(MinMaxScaler(clip=True), QSVC(quantum_kernel=kernel))
    return model.fit(features, labels)

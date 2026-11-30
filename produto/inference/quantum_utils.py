"""
Componentes quânticos reutilizados dos Sprints 1/2 (ZZFeatureMap manual,
kernel quântico por fidelidade de estado e ansatz RealAmplitudes para o VQC).

Mantidos como funções puras (Qiskit + Statevector) para rodar em simulador
AerSimulator/Statevector sem depender de backend real — é o que o Sprint 3
recomenda manter para não introduzir custo/latência de hardware quântico
real ainda.
"""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


# ---------------------------------------------------------------------------
# Feature map (Cenário 1 — QSVC, e base do Cenário 2 — VQC)
# ---------------------------------------------------------------------------
def zz_feature_map(x: np.ndarray, n_qubits: int = 3, reps: int = 2) -> QuantumCircuit:
    """ZZFeatureMap manual — compatível com Qiskit 1.x, sem depender do
    circuit library (que mudou de API entre versões)."""
    qc = QuantumCircuit(n_qubits)
    for _ in range(reps):
        for i in range(n_qubits):
            qc.h(i)
            qc.p(2.0 * x[i], i)
        for i in range(n_qubits):
            for j in range(i + 1, n_qubits):
                qc.cx(i, j)
                qc.p(2.0 * (np.pi - x[i]) * (np.pi - x[j]), j)
                qc.cx(i, j)
    return qc


def get_statevector(x: np.ndarray, n_qubits: int = 3, reps: int = 2) -> np.ndarray:
    return Statevector(zz_feature_map(x, n_qubits=n_qubits, reps=reps)).data


def statevectors(X: np.ndarray, n_qubits: int = 3, reps: int = 2) -> np.ndarray:
    """Matriz (n_amostras, 2^n_qubits) com o estado quântico de cada amostra."""
    return np.array([get_statevector(x, n_qubits, reps) for x in X])


def fidelity_kernel(svs_a: np.ndarray, svs_b: np.ndarray) -> np.ndarray:
    """Kernel por fidelidade |<phi(a)|phi(b)>|^2 a partir de estados já
    calculados, em uma única multiplicação de matrizes."""
    return np.abs(svs_a.conj() @ svs_b.T) ** 2


def quantum_kernel_matrix(X_a: np.ndarray, X_b: np.ndarray, n_qubits: int = 3, reps: int = 2) -> np.ndarray:
    """Kernel quântico = fidelidade |<phi(a)|phi(b)>|^2 entre estados
    codificados pelo feature map.

    v3.1.0: o resultado é idêntico ao da v3.0.0, mas os estados são
    simulados uma vez por amostra e o produto interno é vetorizado.
    Na inferência, o pipeline guarda em memória os estados das amostras de
    referência (ver HybridInferencePipeline) e só simula a leitura nova."""
    return fidelity_kernel(statevectors(X_a, n_qubits, reps), statevectors(X_b, n_qubits, reps))


# ---------------------------------------------------------------------------
# Ansatz variacional (Cenário 2 — VQC)
# ---------------------------------------------------------------------------
def real_amplitudes(params: np.ndarray, n_qubits: int = 3, reps: int = 1) -> QuantumCircuit:
    qc = QuantumCircuit(n_qubits)
    idx = 0
    for _ in range(reps):
        for i in range(n_qubits):
            qc.ry(params[idx], i)
            idx += 1
        for i in range(n_qubits - 1):
            qc.cx(i, i + 1)
    for i in range(n_qubits):
        qc.ry(params[idx], i)
        idx += 1
    return qc


def vqc_circuit(x: np.ndarray, params: np.ndarray, n_qubits: int = 3) -> QuantumCircuit:
    qc = zz_feature_map(x, n_qubits=n_qubits, reps=1)
    qc.barrier()
    qc.compose(real_amplitudes(params, n_qubits=n_qubits, reps=1), inplace=True)
    return qc


def predict_proba_vqc(X: np.ndarray, params_list: list[np.ndarray], n_qubits: int = 3, n_classes: int = 3) -> np.ndarray:
    """Probabilidade OvR (One-vs-Rest): para cada classificador binário,
    usa P(|0...0>) como "score" da classe e normaliza pela soma.

    v3.1.0: na v3.0.0 a normalização era um softmax. Como os scores ficam
    entre 0 e 1, o softmax achatava tudo perto de 1/3 e a confiança exibida
    no dashboard ficava sempre em torno de 34%, mesmo quando um
    classificador tinha certeza. A normalização pela soma preserva a
    proporção entre os scores."""
    scores = np.zeros((len(X), n_classes))
    for c, params in enumerate(params_list):
        for i, x in enumerate(X):
            scores[i, c] = np.abs(Statevector(vqc_circuit(x, params, n_qubits)).data[0]) ** 2
    scores = np.clip(scores, 1e-9, None)
    return scores / scores.sum(axis=1, keepdims=True)

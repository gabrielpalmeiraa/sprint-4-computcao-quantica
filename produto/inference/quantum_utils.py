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


def quantum_kernel_matrix(X_a: np.ndarray, X_b: np.ndarray, n_qubits: int = 3, reps: int = 2) -> np.ndarray:
    """Kernel quântico = fidelidade |<phi(a)|phi(b)>|^2 entre estados
    codificados pelo feature map. O(n_a * n_b) — é o gargalo de latência
    documentado no roadmap (seção 5)."""
    n_a, n_b = len(X_a), len(X_b)
    K = np.zeros((n_a, n_b))
    svs_b = [get_statevector(x, n_qubits, reps) for x in X_b]
    for i, xa in enumerate(X_a):
        sv_a = get_statevector(xa, n_qubits, reps)
        for j, sv_b in enumerate(svs_b):
            K[i, j] = np.abs(np.dot(sv_a.conj(), sv_b)) ** 2
    return K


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
    usa P(|0...0>) como "score" da classe e normaliza via softmax."""
    scores = np.zeros((len(X), n_classes))
    for c, params in enumerate(params_list):
        for i, x in enumerate(X):
            scores[i, c] = np.abs(Statevector(vqc_circuit(x, params, n_qubits)).data[0]) ** 2
    exp_s = np.exp(scores - scores.max(axis=1, keepdims=True))
    return exp_s / exp_s.sum(axis=1, keepdims=True)

"""
Garante que a otimização de latência da v3.1.0 não muda nenhuma previsão.

Compara o kernel quântico calculado pelo laço original da v3.0.0 com a
versão vetorizada e com estados de referência em cache.

Rodar a partir de produto/:
    python -m tests.test_kernel_equivalencia
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from inference.quantum_utils import fidelity_kernel, get_statevector, statevectors  # noqa: E402


def kernel_laco_v300(X_a, X_b, n_qubits=3, reps=2):
    """Implementação original da v3.0.0 (laço duplo, estados recalculados)."""
    K = np.zeros((len(X_a), len(X_b)))
    svs_b = [get_statevector(x, n_qubits, reps) for x in X_b]
    for i, xa in enumerate(X_a):
        sv_a = get_statevector(xa, n_qubits, reps)
        for j, sv_b in enumerate(svs_b):
            K[i, j] = np.abs(np.dot(sv_a.conj(), sv_b)) ** 2
    return K


def main():
    ref = np.load(Path(__file__).parent.parent / "models" / "c1_qsvc_reference.npz")["X_ref_enc"]
    rng = np.random.default_rng(42)
    novas = rng.uniform(0, np.pi, size=(25, ref.shape[1]))

    k_antigo = kernel_laco_v300(novas, ref)
    k_novo = fidelity_kernel(statevectors(novas), statevectors(ref))
    diff = float(np.max(np.abs(k_antigo - k_novo)))
    assert diff < 1e-12, f"kernels divergem: {diff}"
    print(f"OK: kernel v3.1.0 idêntico ao da v3.0.0 (maior diferença = {diff:.1e})")


if __name__ == "__main__":
    main()

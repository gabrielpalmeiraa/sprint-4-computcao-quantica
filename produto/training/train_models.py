"""
Treino dos modelos validados nos Sprints 1/2 e empacotamento dos artefatos
para o serviço de inferência do Sprint 3.

Sprint 3 é sobre INTEGRAÇÃO, não sobre retreinar do zero — este script
recria o pipeline de treino já validado (mesma seed, mesma metodologia:
SVM RBF / Random Forest como baseline clássico; QSVC com ZZFeatureMap e
VQC com RealAmplitudes+COBYLA como modelos quânticos) porque os artefatos
binários dos sprints anteriores não foram versionados — o método é o mesmo,
o produto disso é o que o Sprint 3 empacota em serviço.
"""

import sys
import time
import json
from pathlib import Path

import numpy as np
import joblib
from scipy.optimize import minimize
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.decomposition import PCA
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from data.generate_dataset import gerar_dataset
from inference.quantum_utils import quantum_kernel_matrix, predict_proba_vqc

MODELS_DIR = ROOT / "models"
MODELS_DIR.mkdir(exist_ok=True)

FEATURES = ["tensao_V", "corrente_A", "temperatura_C", "rotacao_RPM", "vibracao_mms"]
N_QUBITS = 3
SEED = 42


def main():
    print("=" * 60)
    print("TREINO — Digital Twin FORZY (Cenário 1: anomalia | Cenário 2: manutenção)")
    print("=" * 60)

    df = gerar_dataset(seed=SEED)
    X = df[FEATURES].values

    np.random.seed(SEED)
    idx_sub = np.random.choice(len(X), 200, replace=False)
    X_sub = X[idx_sub]

    # ---------------------------------------------------------------- C1 ---
    y1 = df["label_anomalia"].values[idx_sub]
    scaler1 = StandardScaler().fit(X_sub)
    X1_scaled = scaler1.transform(X_sub)
    X1_train, X1_test, y1_train, y1_test = train_test_split(
        X1_scaled, y1, test_size=0.3, random_state=SEED, stratify=y1
    )

    # ---------------------------------------------------------------- C2 ---
    y2 = df["label_manutencao"].values[idx_sub]
    scaler2 = StandardScaler().fit(X_sub)
    X2_scaled = scaler2.transform(X_sub)
    X2_train, X2_test, y2_train, y2_test = train_test_split(
        X2_scaled, y2, test_size=0.3, random_state=SEED, stratify=y2
    )

    # --------------------------------------------------- PCA + angle enc ---
    pca1 = PCA(n_components=N_QUBITS, random_state=SEED).fit(X1_train)
    X1_train_pca, X1_test_pca = pca1.transform(X1_train), pca1.transform(X1_test)
    enc1 = MinMaxScaler((0, np.pi)).fit(X1_train_pca)
    X1_train_enc, X1_test_enc = enc1.transform(X1_train_pca), enc1.transform(X1_test_pca)

    pca2 = PCA(n_components=N_QUBITS, random_state=SEED).fit(X2_train)
    X2_train_pca, X2_test_pca = pca2.transform(X2_train), pca2.transform(X2_test)
    enc2 = MinMaxScaler((0, np.pi)).fit(X2_train_pca)
    X2_train_enc, X2_test_enc = enc2.transform(X2_train_pca), enc2.transform(X2_test_pca)

    metrics = {}

    # -------------------------------------------------- Baseline clássico --
    print("\n[1/4] SVM RBF (Cenário 1 — clássico)...")
    t0 = time.time()
    svm = SVC(kernel="rbf", probability=True, random_state=SEED).fit(X1_train, y1_train)
    t_svm = time.time() - t0
    p1 = svm.predict_proba(X1_test)[:, 1]
    metrics["c1_svm"] = dict(
        acc=accuracy_score(y1_test, svm.predict(X1_test)),
        f1=f1_score(y1_test, svm.predict(X1_test)),
        auc=roc_auc_score(y1_test, p1), t=t_svm,
    )
    print(f"      AUC={metrics['c1_svm']['auc']:.4f}  t={t_svm:.3f}s")

    print("[2/4] Random Forest (Cenário 2 — clássico)...")
    t0 = time.time()
    rf = RandomForestClassifier(n_estimators=100, random_state=SEED).fit(X2_train, y2_train)
    t_rf = time.time() - t0
    p2 = rf.predict_proba(X2_test)
    metrics["c2_rf"] = dict(
        acc=accuracy_score(y2_test, rf.predict(X2_test)),
        f1=f1_score(y2_test, rf.predict(X2_test), average="weighted"),
        auc=roc_auc_score(y2_test, p2, multi_class="ovr", average="weighted"), t=t_rf,
    )
    print(f"      AUC={metrics['c2_rf']['auc']:.4f}  t={t_rf:.3f}s")

    # ------------------------------------------------------------- QSVC ----
    print("[3/4] QSVC — kernel quântico (Cenário 1)...")
    t0 = time.time()
    K_train = quantum_kernel_matrix(X1_train_enc, X1_train_enc, n_qubits=N_QUBITS, reps=2)
    K_test = quantum_kernel_matrix(X1_test_enc, X1_train_enc, n_qubits=N_QUBITS, reps=2)
    qsvc = SVC(kernel="precomputed", probability=True, random_state=SEED).fit(K_train, y1_train)
    t_qsvc = time.time() - t0
    pq1 = qsvc.predict_proba(K_test)[:, 1]
    metrics["c1_qsvc"] = dict(
        acc=accuracy_score(y1_test, qsvc.predict(K_test)),
        f1=f1_score(y1_test, qsvc.predict(K_test)),
        auc=roc_auc_score(y1_test, pq1), t=t_qsvc,
    )
    print(f"      AUC={metrics['c1_qsvc']['auc']:.4f}  t={t_qsvc:.2f}s")

    # -------------------------------------------------------------- VQC ----
    print("[4/4] VQC — OvR + COBYLA (Cenário 2, pode levar ~1-2 min)...")

    def loss_ovr(params, X, y, class_label):
        """Entropia cruzada binária balanceada (v3.1.0).

        Na v3.0.0 a perda era a taxa de erro 0/1. Essa função é um degrau:
        pequenas mudanças nos parâmetros quase nunca mudam o valor, e o
        COBYLA (que só usa valores da função) ficava sem direção para seguir.
        A entropia cruzada usa a probabilidade P(|000>) de forma contínua e
        o peso por classe compensa o desbalanceamento (10 amostras de
        "alerta" contra 94 de "normal" no treino)."""
        from qiskit.quantum_info import Statevector
        from inference.quantum_utils import vqc_circuit
        p = np.array([abs(Statevector(vqc_circuit(x, params, N_QUBITS)).data[0]) ** 2 for x in X])
        p = np.clip(p, 1e-6, 1 - 1e-6)
        alvo = (np.asarray(y) == class_label).astype(float)
        peso = np.where(alvo == 1, 0.5 / alvo.mean(), 0.5 / (1 - alvo.mean()))
        return float(np.mean(-peso * (alvo * np.log(p) + (1 - alvo) * np.log(1 - p))))

    np.random.seed(SEED)
    t0 = time.time()
    params_list = []
    for c in range(3):
        res = minimize(
            loss_ovr, np.random.uniform(0, 2 * np.pi, N_QUBITS * 2),
            args=(X2_train_enc, y2_train, c),
            method="COBYLA", options={"maxiter": 80, "rhobeg": 0.5},
        )
        params_list.append(res.x)
        print(f"      classe {c}: loss={res.fun:.4f}")
    t_vqc = time.time() - t0
    proba2 = predict_proba_vqc(X2_test_enc, params_list, n_qubits=N_QUBITS, n_classes=3)
    y2q_pred = np.argmax(proba2, axis=1)
    metrics["c2_vqc"] = dict(
        acc=accuracy_score(y2_test, y2q_pred),
        f1=f1_score(y2_test, y2q_pred, average="weighted"),
        auc=roc_auc_score(y2_test, proba2, multi_class="ovr", average="weighted"), t=t_vqc,
    )
    print(f"      AUC={metrics['c2_vqc']['auc']:.4f}  t={t_vqc:.2f}s")

    # ------------------------------------------------------------- SAVE ----
    joblib.dump(svm, MODELS_DIR / "c1_svm.joblib")
    joblib.dump(rf, MODELS_DIR / "c2_rf.joblib")
    joblib.dump(scaler1, MODELS_DIR / "c1_scaler.joblib")
    joblib.dump(scaler2, MODELS_DIR / "c2_scaler.joblib")
    joblib.dump(pca1, MODELS_DIR / "c1_pca.joblib")
    joblib.dump(pca2, MODELS_DIR / "c2_pca.joblib")
    joblib.dump(enc1, MODELS_DIR / "c1_angle_encoder.joblib")
    joblib.dump(enc2, MODELS_DIR / "c2_angle_encoder.joblib")

    # QSVC precisa do conjunto de referência (kernel precomputado)
    np.savez(
        MODELS_DIR / "c1_qsvc_reference.npz",
        X_ref_enc=X1_train_enc, y_ref=y1_train,
    )
    joblib.dump(qsvc, MODELS_DIR / "c1_qsvc.joblib")

    # VQC guarda só os parâmetros treinados (leve, sem precisar de dados)
    np.savez(MODELS_DIR / "c2_vqc_params.npz", *params_list)

    with open(MODELS_DIR / "metrics.json", "w") as f:
        json.dump(metrics, f, indent=2, default=float)

    with open(MODELS_DIR / "config.json", "w") as f:
        json.dump({"features": FEATURES, "n_qubits": N_QUBITS, "seed": SEED}, f, indent=2)

    print("\n✅ Artefatos salvos em", MODELS_DIR)


if __name__ == "__main__":
    main()

"""
Pipeline de inferência híbrida — o núcleo da integração do Sprint 3.

Recebe uma leitura crua de sensores (tensão, corrente, temperatura, rotação,
vibração) e produz:
  - Cenário 1: classificação normal / anomalia (+ probabilidade)
  - Cenário 2: risco de manutenção (normal / alerta / crítico)

para o modo "classico" ou "quantico" (simulador Qiskit AerSimulator/
Statevector), permitindo alternar qual motor de inferência decide.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Literal

import joblib
import numpy as np

from inference.quantum_utils import fidelity_kernel, predict_proba_vqc, statevectors

MODELS_DIR = Path(__file__).parent.parent / "models"

ModelType = Literal["classico", "quantico"]

LABELS_ANOMALIA = {0: "normal", 1: "anomalia"}
LABELS_MANUTENCAO = {0: "normal", 1: "alerta", 2: "critico"}


class HybridInferencePipeline:
    """Carrega os artefatos treinados uma única vez e serve as duas
    predições (anomalia / manutenção) nos dois motores (clássico / quântico)."""

    def __init__(self, models_dir: Path = MODELS_DIR):
        self.models_dir = models_dir
        cfg = json.loads((models_dir / "config.json").read_text())
        self.features = cfg["features"]
        self.n_qubits = cfg["n_qubits"]

        # Cenário 1 — Detecção de anomalias
        self.c1_scaler = joblib.load(models_dir / "c1_scaler.joblib")
        self.c1_pca = joblib.load(models_dir / "c1_pca.joblib")
        self.c1_angle_enc = joblib.load(models_dir / "c1_angle_encoder.joblib")
        self.c1_svm = joblib.load(models_dir / "c1_svm.joblib")
        self.c1_qsvc = joblib.load(models_dir / "c1_qsvc.joblib")
        ref = np.load(models_dir / "c1_qsvc_reference.npz")
        self.c1_qsvc_ref_X = ref["X_ref_enc"]
        # v3.1.0: os 140 estados de referência do kernel são simulados uma
        # única vez na inicialização. Na v3.0.0 eles eram recalculados a cada
        # requisição, o que dominava a latência do modo quântico.
        self.c1_qsvc_ref_svs = statevectors(self.c1_qsvc_ref_X, n_qubits=self.n_qubits, reps=2)

        # Cenário 2 — Predição de manutenção
        self.c2_scaler = joblib.load(models_dir / "c2_scaler.joblib")
        self.c2_pca = joblib.load(models_dir / "c2_pca.joblib")
        self.c2_angle_enc = joblib.load(models_dir / "c2_angle_encoder.joblib")
        self.c2_rf = joblib.load(models_dir / "c2_rf.joblib")
        vqc_npz = np.load(models_dir / "c2_vqc_params.npz")
        self.c2_vqc_params = [vqc_npz[k] for k in vqc_npz.files]

        self.metrics = json.loads((models_dir / "metrics.json").read_text())
        anteriores = models_dir / "metrics_v3.0.0.json"
        self.metrics_anteriores = json.loads(anteriores.read_text()) if anteriores.exists() else None

    # ------------------------------------------------------------------ #
    def _raw_to_array(self, leitura: dict) -> np.ndarray:
        try:
            return np.array([[leitura[f] for f in self.features]], dtype=float)
        except KeyError as e:
            raise ValueError(f"Leitura de sensor incompleta, faltando: {e}")

    # ------------------------------------------------------------------ #
    def prever_anomalia(self, leitura: dict, modelo: ModelType = "classico") -> dict:
        X = self._raw_to_array(leitura)
        t0 = time.time()

        if modelo == "classico":
            X_scaled = self.c1_scaler.transform(X)
            proba = self.c1_svm.predict_proba(X_scaled)[0]
            pred = int(np.argmax(proba))
            confianca = float(proba[pred])
        else:
            X_scaled = self.c1_scaler.transform(X)
            X_pca = self.c1_pca.transform(X_scaled)
            X_enc = self.c1_angle_enc.transform(X_pca)
            sv_novo = statevectors(X_enc, n_qubits=self.n_qubits, reps=2)
            K = fidelity_kernel(sv_novo, self.c1_qsvc_ref_svs)
            proba = self.c1_qsvc.predict_proba(K)[0]
            pred = int(np.argmax(proba))
            confianca = float(proba[pred])

        latencia_ms = (time.time() - t0) * 1000
        return {
            "cenario": "deteccao_anomalia",
            "modelo_usado": modelo,
            "classe": LABELS_ANOMALIA[pred],
            "confianca": round(confianca, 4),
            "probabilidades": {LABELS_ANOMALIA[i]: round(float(p), 4) for i, p in enumerate(proba)},
            "latencia_ms": round(latencia_ms, 2),
        }

    # ------------------------------------------------------------------ #
    def prever_manutencao(self, leitura: dict, modelo: ModelType = "classico") -> dict:
        X = self._raw_to_array(leitura)
        t0 = time.time()

        if modelo == "classico":
            X_scaled = self.c2_scaler.transform(X)
            proba = self.c2_rf.predict_proba(X_scaled)[0]
            pred = int(np.argmax(proba))
            confianca = float(proba[pred])
        else:
            X_scaled = self.c2_scaler.transform(X)
            X_pca = self.c2_pca.transform(X_scaled)
            X_enc = self.c2_angle_enc.transform(X_pca)
            proba = predict_proba_vqc(X_enc, self.c2_vqc_params, n_qubits=self.n_qubits, n_classes=3)[0]
            pred = int(np.argmax(proba))
            confianca = float(proba[pred])

        latencia_ms = (time.time() - t0) * 1000
        return {
            "cenario": "risco_manutencao",
            "modelo_usado": modelo,
            "classe": LABELS_MANUTENCAO[pred],
            "confianca": round(confianca, 4),
            "probabilidades": {LABELS_MANUTENCAO[i]: round(float(p), 4) for i, p in enumerate(proba)},
            "latencia_ms": round(latencia_ms, 2),
        }

    # ------------------------------------------------------------------ #
    def diagnosticar(self, leitura: dict, modelo: ModelType = "classico") -> dict:
        """Diagnóstico completo do ativo: roda os dois cenários de uma vez —
        é o formato que a API e o dashboard consomem."""
        anomalia = self.prever_anomalia(leitura, modelo)
        manutencao = self.prever_manutencao(leitura, modelo)
        return {
            "leitura": leitura,
            "anomalia": anomalia,
            "manutencao": manutencao,
            "latencia_total_ms": round(anomalia["latencia_ms"] + manutencao["latencia_ms"], 2),
        }


_pipeline_singleton: HybridInferencePipeline | None = None


def get_pipeline() -> HybridInferencePipeline:
    global _pipeline_singleton
    if _pipeline_singleton is None:
        _pipeline_singleton = HybridInferencePipeline()
    return _pipeline_singleton

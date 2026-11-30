"""
Geração do dataset sintético do motor industrial FORZY.

Reaproveita EXATAMENTE a lógica de geração usada no Sprint 1 (mesma seed,
mesmos padrões operacionais e faixas de sensores), para que os modelos
treinados aqui sejam consistentes com a POC e a validação já feitas.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

OUTPUT_PATH = Path(__file__).parent / "dataset_motor_forzy.csv"


def gerar_dataset(seed: int = 42) -> pd.DataFrame:
    np.random.seed(seed)
    n_total = 1440
    n_normal, n_anomalia, n_degradacao = 900, 300, 240
    timestamps = [datetime(2024, 1, 15, 0, 0) + timedelta(minutes=i) for i in range(n_total)]

    # Padrão 1: Normal
    tensao_n = np.random.normal(220, 2, n_normal)
    corrente_n = np.random.normal(15, 0.5, n_normal)
    temperatura_n = np.random.normal(65, 3, n_normal)
    rotacao_n = np.random.normal(1750, 20, n_normal)
    vibracao_n = np.random.normal(1.5, 0.2, n_normal)
    label1_n, label2_n = np.zeros(n_normal, dtype=int), np.zeros(n_normal, dtype=int)

    # Padrão 2: Anomalia operacional (sobrecarga / superaquecimento)
    tensao_a = np.random.normal(195, 8, n_anomalia)
    corrente_a = np.random.normal(28, 3, n_anomalia)
    temperatura_a = np.random.normal(105, 10, n_anomalia)
    rotacao_a = np.random.normal(1600, 50, n_anomalia)
    vibracao_a = np.random.normal(4.5, 0.8, n_anomalia)
    label1_a = np.ones(n_anomalia, dtype=int)
    label2_a = np.full(n_anomalia, 2, dtype=int)

    # Padrão 3: Degradação gradual sinalizando falha iminente
    t = np.linspace(0, 1, n_degradacao)
    tensao_d = 220 - 15 * t + np.random.normal(0, 1.5, n_degradacao)
    corrente_d = 15 + 8 * t + np.random.normal(0, 0.8, n_degradacao)
    temperatura_d = 65 + 30 * t + np.random.normal(0, 4, n_degradacao)
    rotacao_d = 1750 - 80 * t + np.random.normal(0, 15, n_degradacao)
    vibracao_d = 1.5 + 2.5 * t + np.random.normal(0, 0.3, n_degradacao)
    label1_d = np.ones(n_degradacao, dtype=int)
    label2_d = np.where(t < 0.5, np.ones(n_degradacao, dtype=int), np.full(n_degradacao, 2, dtype=int))

    tensao = np.concatenate([tensao_n, tensao_a, tensao_d])
    corrente = np.concatenate([corrente_n, corrente_a, corrente_d])
    temperatura = np.concatenate([temperatura_n, temperatura_a, temperatura_d])
    rotacao = np.concatenate([rotacao_n, rotacao_a, rotacao_d])
    vibracao = np.concatenate([vibracao_n, vibracao_a, vibracao_d])
    label1 = np.concatenate([label1_n, label1_a, label1_d])
    label2 = np.concatenate([label2_n, label2_a, label2_d])

    idx = np.random.permutation(n_total)
    df = pd.DataFrame({
        "timestamp": [timestamps[i] for i in idx],
        "tensao_V": tensao[idx].round(2),
        "corrente_A": corrente[idx].round(2),
        "temperatura_C": temperatura[idx].round(2),
        "rotacao_RPM": rotacao[idx].round(1),
        "vibracao_mms": vibracao[idx].round(3),
        "label_anomalia": label1[idx],
        "label_manutencao": label2[idx],
    })
    return df


if __name__ == "__main__":
    df = gerar_dataset()
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"✅ Dataset gerado: {len(df)} registros -> {OUTPUT_PATH}")
    print(df["label_anomalia"].value_counts().rename({0: "Normal", 1: "Anomalia"}))
    print(df["label_manutencao"].value_counts().rename({0: "Normal", 1: "Alerta", 2: "Crítico"}))

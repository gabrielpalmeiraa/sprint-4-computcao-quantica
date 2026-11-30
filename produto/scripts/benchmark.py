"""
Benchmark de latência ponta a ponta da API (o mesmo caminho do dashboard).

Com a API no ar (python3 -m uvicorn api.main:app --port 8000), rode a
partir de produto/:
    python3 scripts/benchmark.py --n 30 --saida benchmark.json
"""
import argparse
import json
import statistics
import time

import requests

PRESETS = {
    "normal": dict(tensao_V=220.0, corrente_A=15.0, temperatura_C=65.0, rotacao_RPM=1750.0, vibracao_mms=1.5),
    "sobrecarga": dict(tensao_V=195.0, corrente_A=28.0, temperatura_C=105.0, rotacao_RPM=1600.0, vibracao_mms=4.5),
    "degradacao": dict(tensao_V=208.0, corrente_A=20.0, temperatura_C=90.0, rotacao_RPM=1700.0, vibracao_mms=3.0),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--saida", default=None)
    a = ap.parse_args()

    resultado = {}
    for modelo in ("classico", "quantico"):
        for nome, leitura in PRESETS.items():
            tempos_http, tempos_modelo, r = [], [], None
            for _ in range(a.n):
                t0 = time.perf_counter()
                r = requests.post(f"{a.url}/predict", json={"ativo_id": "BENCH", "modelo": modelo, **leitura}, timeout=60).json()
                tempos_http.append((time.perf_counter() - t0) * 1000)
                tempos_modelo.append(r["latencia_total_ms"])
            resultado[f"{modelo}/{nome}"] = {
                "inferencia_mediana_ms": round(statistics.median(tempos_modelo), 2),
                "http_mediana_ms": round(statistics.median(tempos_http), 2),
                "http_p95_ms": round(sorted(tempos_http)[int(0.95 * a.n) - 1], 2),
                "anomalia": [r["anomalia"]["classe"], r["anomalia"]["confianca"]],
                "manutencao": [r["manutencao"]["classe"], r["manutencao"]["confianca"]],
            }
            print(f"{modelo:9s} {nome:11s} {resultado[f'{modelo}/{nome}']}")
    if a.saida:
        with open(a.saida, "w") as f:
            json.dump(resultado, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()

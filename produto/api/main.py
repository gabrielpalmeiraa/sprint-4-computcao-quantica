"""
API de predição — Digital Twin FORZY (Sprint 3, revisada na Sprint 4).

Recebe leituras de sensores do motor industrial e retorna o diagnóstico
(anomalia + risco de manutenção), com o nível de confiança e qual motor de
inferência (clássico ou quântico/simulador Qiskit) produziu o resultado.

Rodar localmente (a partir da pasta produto/):
    python3 -m uvicorn api.main:app --reload --port 8000

Docs interativas: http://localhost:8000/docs
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.schemas import DiagnosticoResponse, LeituraSensor, ModelosInfo
from inference.pipeline import get_pipeline

API_VERSION = "3.1.0"

app = FastAPI(
    title="FORZY Digital Twin — API de Predição QML",
    description=(
        "Serviço de inferência híbrida (clássico + QML) integrado ao Digital Twin "
        "de motores industriais da FORZY. Reutiliza os modelos validados nos "
        "Sprints 1 e 2 (SVM RBF / Random Forest como baseline; QSVC / VQC "
        "como modelos quânticos, simulados via Qiskit)."
    ),
    version=API_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["infra"])
def health():
    """Healthcheck simples — confirma que os modelos foram carregados."""
    try:
        get_pipeline()
        return {"status": "ok", "versao": API_VERSION}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Modelos não carregados: {e}")


@app.get("/models", response_model=ModelosInfo, tags=["infra"])
def models_info():
    """Metadados dos modelos em produção: métricas de validação (Sprint 1/2),
    número de qubits e features de entrada esperadas."""
    p = get_pipeline()
    return ModelosInfo(
        versao=API_VERSION,
        metrics=p.metrics,
        n_qubits=p.n_qubits,
        features=p.features,
        metrics_versao_anterior=p.metrics_anteriores,
    )


@app.post("/predict", response_model=DiagnosticoResponse, tags=["predicao"])
def predict(leitura: LeituraSensor):
    """
    Recebe uma leitura de sensores e retorna o diagnóstico completo do ativo:
    classificação de anomalia (normal/anomalia) e risco de manutenção
    (normal/alerta/crítico), com confiança e latência de cada motor de inferência.

    Exemplo de requisição:
    ```json
    {
      "ativo_id": "MOTOR-FORZY-014",
      "tensao_V": 219.4,
      "corrente_A": 15.1,
      "temperatura_C": 66.2,
      "rotacao_RPM": 1748.0,
      "vibracao_mms": 1.6,
      "modelo": "classico"
    }
    ```
    """
    p = get_pipeline()
    dados = leitura.model_dump()
    ativo_id = dados.pop("ativo_id")
    modelo = dados.pop("modelo")

    try:
        resultado = p.diagnosticar(dados, modelo=modelo)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    return DiagnosticoResponse(
        ativo_id=ativo_id,
        leitura=resultado["leitura"],
        anomalia=resultado["anomalia"],
        manutencao=resultado["manutencao"],
        latencia_total_ms=resultado["latencia_total_ms"],
    )

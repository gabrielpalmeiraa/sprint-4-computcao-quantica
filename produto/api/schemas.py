from typing import Literal, Optional

from pydantic import BaseModel, Field


class LeituraSensor(BaseModel):
    """Leitura instantânea dos sensores do motor industrial 220V."""

    ativo_id: str = Field(..., examples=["MOTOR-FORZY-014"])
    tensao_V: float = Field(..., examples=[219.4])
    corrente_A: float = Field(..., examples=[15.1])
    temperatura_C: float = Field(..., examples=[66.2])
    rotacao_RPM: float = Field(..., examples=[1748.0])
    vibracao_mms: float = Field(..., examples=[1.6])
    modelo: Literal["classico", "quantico"] = Field(
        "classico", description="Motor de inferência a usar: baseline clássico ou simulador quântico (Qiskit)."
    )


class PrevisaoCenario(BaseModel):
    cenario: str
    modelo_usado: str
    classe: str
    confianca: float
    probabilidades: dict
    latencia_ms: float


class DiagnosticoResponse(BaseModel):
    ativo_id: str
    leitura: dict
    anomalia: PrevisaoCenario
    manutencao: PrevisaoCenario
    latencia_total_ms: float


class ModelosInfo(BaseModel):
    versao: str
    metrics: dict
    n_qubits: int
    features: list[str]
    metrics_versao_anterior: Optional[dict] = Field(
        None, description="Métricas da v3.0.0 (entrega da Sprint 3), para comparação antes/depois."
    )

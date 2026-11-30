# Produto: inferência híbrida QML integrada ao Digital Twin FORZY (v3.1.0)

Pipeline de inferência híbrida (clássico + quântico), API de predição e
dashboard de monitoramento. Construído na Sprint 3 e revisado na Sprint 4
(comparação com a v3.0.0 em `../docs/evidencias/`).

## Arquitetura

```
Sensores do motor        API FastAPI           Pipeline de inferência híbrida            Dashboard
(V, A, °C, RPM, mm/s) -> POST /predict  ->  Scaler -> PCA(3) -> angle encoding  ->  Streamlit
                                              modelo="classico": SVM RBF | Random Forest     (status, alertas,
                                              modelo="quantico": QSVC   | VQC (Qiskit)        probabilidades,
                                                                                              histórico)
```

O motor quântico convive com o clássico: cada requisição escolhe qual dos dois
decide (`"modelo": "classico" | "quantico"`), o que permite comparar os dois
sobre a mesma leitura.

## Estrutura

```
data/generate_dataset.py      dataset sintético (seed 42, 1.440 registros, 3 padrões)
training/train_models.py      treina e serializa SVM, RF, QSVC e VQC em models/
inference/quantum_utils.py    ZZFeatureMap, kernel por fidelidade, ansatz RealAmplitudes
inference/pipeline.py         HybridInferencePipeline (núcleo da integração)
api/main.py, api/schemas.py   endpoints e contratos (Pydantic)
dashboard/app.py              interface Streamlit, consome só a API
scripts/benchmark.py          latência ponta a ponta via HTTP
tests/                        teste de equivalência do kernel quântico
```

## Como rodar

```bash
python3 -m pip install -r requirements.txt
python3 -m uvicorn api.main:app --port 8000          # terminal 1
python3 -m streamlit run dashboard/app.py            # terminal 2
```

Retreinar (opcional): `python3 training/train_models.py`.

## Contrato da API

`POST /predict`

```json
{
  "ativo_id": "MOTOR-FORZY-014",
  "tensao_V": 195.0, "corrente_A": 28.0, "temperatura_C": 105.0,
  "rotacao_RPM": 1600.0, "vibracao_mms": 4.5,
  "modelo": "quantico"
}
```

Resposta (resumida, medida na v3.1.0):

```json
{
  "anomalia":   {"modelo_usado": "quantico", "classe": "anomalia", "confianca": 0.871, "latencia_ms": 2.98},
  "manutencao": {"modelo_usado": "quantico", "classe": "normal",   "confianca": 0.5786, "latencia_ms": 3.99},
  "latencia_total_ms": 6.97
}
```

Cada previsão traz a distribuição completa de probabilidades, a confiança, o
modelo que decidiu e a latência. `GET /models` devolve a versão, as métricas
atuais dos 4 modelos e as da v3.0.0. `GET /health` confirma que os modelos
foram carregados.

## Governança

- Dataset sintético com seed fixa; em produção, cada leitura precisa de origem e
  timestamp auditáveis.
- Nenhuma resposta expõe só o rótulo: modelo, confiança e probabilidades vão juntos.
- `ativo_id` pode ser ligado a um operador (LGPD): esse vínculo fica fora da API de diagnóstico.
- A API apoia a decisão e não substitui inspeção humana. Alertas de risco crítico
  exigem confirmação de um responsável técnico, ainda mais no modo quântico do Cenário 2.

# Digital Twin FORZY — Sprint 3 (Integração QML)

Integração dos modelos QML validados nos Sprints 1 e 2 ao Digital Twin
industrial da FORZY: pipeline de inferência híbrida (clássico + quântico),
API de predição e dashboard de monitoramento.

## 1. Arquitetura end-to-end

```
┌──────────────┐    ┌───────────────────┐    ┌────────────────────────┐    ┌─────────────┐    ┌───────────────┐
│ Sensores do  │    │  Ingestão (OPC-UA │    │  Serviço de Inferência │    │ Persistência │    │  Dashboard /   │
│ motor 220V   │───▶│  / IoT gateway,    │───▶│  Híbrida               │───▶│ dos          │───▶│  Digital Twin  │
│ (V, A, °C,   │    │  simulado neste    │    │  (inference/pipeline)  │    │ resultados   │    │  visual        │
│ RPM, mm/s)   │    │  projeto pela API) │    │                        │    │ (histórico   │    │  (Streamlit)   │
└──────────────┘    └───────────────────┘    │  ┌──────────────────┐  │    │  no dashboard│    └───────────────┘
                                              │  │ Pré-proc:        │  │    │  desta POC;  │
                                              │  │ Scaler → PCA →   │  │    │  em produção │
                                              │  │ angle encoding   │  │    │  seria um    │
                                              │  └────────┬─────────┘  │    │  banco de    │
                                              │           │            │    │  série       │
                                              │  ┌────────▼─────────┐  │    │  temporal)   │
                                              │  │ modelo="classico" │  │    └─────────────┘
                                              │  │  SVM RBF / RF     │  │
                                              │  │                   │  │
                                              │  │ modelo="quantico" │  │
                                              │  │  QSVC / VQC       │  │
                                              │  │  (Qiskit          │  │
                                              │  │  Statevector /    │  │
                                              │  │  AerSimulator)    │  │
                                              │  └───────────────────┘  │
                                              └────────────────────────┘
                                                         ▲
                                                         │ REST (FastAPI)
                                                         │ POST /predict
                                              ┌──────────┴──────────┐
                                              │   api/main.py       │
                                              └─────────────────────┘
```

O componente quântico **coexiste** com o clássico como um motor de
inferência alternável (`modelo: "classico" | "quantico"` no payload da
API) — não substitui o clássico, permitindo comparação lado a lado em
produção, exatamente como validado nos Sprints 1/2.

## 2. Estrutura do projeto

```
sprint3/
├── data/
│   └── generate_dataset.py     # gera o dataset sintético (mesma lógica do Sprint 1)
├── training/
│   └── train_models.py         # treina e serializa os 4 modelos (SVM, RF, QSVC, VQC)
├── inference/
│   ├── quantum_utils.py        # feature maps, kernel quântico, ansatz (Sprint 1/2)
│   └── pipeline.py             # HybridInferencePipeline — o núcleo da integração
├── api/
│   ├── main.py                 # FastAPI: /health, /models, /predict
│   └── schemas.py              # contratos de entrada/saída (Pydantic)
├── dashboard/
│   └── app.py                  # Streamlit — consome a API
├── models/                     # artefatos treinados (gerados por train_models.py)
├── requirements.txt
└── README.md
```

## 3. Como rodar

```bash
pip install -r requirements.txt

# 1) Gerar dataset + treinar/serializar os modelos (uma vez só)
python training/train_models.py

# 2) Subir a API de predição
uvicorn api.main:app --reload --port 8000
# docs interativas em http://localhost:8000/docs

# 3) Subir o dashboard (em outro terminal, com a API no ar)
streamlit run dashboard/app.py
```

## 4. Contrato da API

**POST `/predict`**

Requisição:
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

Resposta:
```json
{
  "ativo_id": "MOTOR-FORZY-014",
  "anomalia": {
    "cenario": "deteccao_anomalia",
    "modelo_usado": "classico",
    "classe": "normal",
    "confianca": 0.9392,
    "probabilidades": {"normal": 0.9392, "anomalia": 0.0608},
    "latencia_ms": 0.75
  },
  "manutencao": {
    "cenario": "risco_manutencao",
    "modelo_usado": "classico",
    "classe": "normal",
    "confianca": 1.0,
    "probabilidades": {"normal": 1.0, "alerta": 0.0, "critico": 0.0},
    "latencia_ms": 7.3
  },
  "latencia_total_ms": 8.05
}
```

`GET /models` retorna as métricas de validação dos 4 modelos (acurácia,
F1, AUC-ROC, tempo de treino) — os mesmos números reportados nos Sprints
1/2, usados aqui como "ficha técnica" do modelo em produção.

## 5. Avaliação da solução integrada (dados reais medidos nesta integração)

| Motor | Cenário | Latência de inferência (1 amostra) |
|---|---|---|
| Clássico (SVM/RF) | Anomalia / Manutenção | < 1 ms / ~6–8 ms |
| Quântico (QSVC, kernel vs. 140 refs) | Anomalia | ~200–250 ms |
| Quântico (VQC, 3 classificadores OvR) | Manutenção | ~5 ms |

**Leitura para o roadmap:** o QSVC é o gargalo de latência porque o kernel
quântico é O(n_treino) por inferência — cada nova leitura precisa ser
comparada contra todo o conjunto de referência via `Statevector`. Isso é
aceitável para diagnóstico sob demanda, mas **não é viável hoje para
streaming em tempo real de muitos ativos simultâneos** rodando em
simulador. O VQC, por já ter os parâmetros treinados, tem custo de
inferência baixo — o custo dele está concentrado no treino (COBYLA),
não na predição.

## 6. Roadmap de evolução quântica

| Prazo | Etapa | O que muda |
|---|---|---|
| Curto (atual) | Simulador Qiskit (Statevector/AerSimulator), 3 qubits, poucas centenas de amostras de referência | Sem ruído, mas custo O(n) por inferência do QSVC limita escala |
| Médio | Hardware quântico real (IBM Quantum, IonQ) para os cenários onde o quântico já se aproxima do clássico (Cenário 1 — QSVC) | Ruído NISQ entra em jogo; precisa de mitigação de erro; útil para validar se a vantagem se mantém fora do simulador |
| Longo | Produção integrada ao Digital Twin, com fila de inferência híbrida decidindo por leitura qual motor usar (custo x confiança) | QML deixa de ser "modo alternativo" e vira parte do roteamento de decisão do gêmeo digital |

**Quando o QML compensa hoje:** nenhum cenário desta POC mostra o QML
superando o clássico em métricas — o valor está em mapear onde a distância
é pequena (Cenário 1: AUC 0,9975 vs 1,000) versus onde é grande (Cenário
2: VQC ainda muito abaixo do Random Forest). Isso orienta onde investir
esforço de otimização (feature maps, ansatz, hardware real) primeiro.

## 7. Governança

- **Qualidade e procedência dos dados:** dataset desta POC é sintético
  (seed fixa, documentada); em produção, a procedência de cada leitura de
  sensor (OPC-UA/IoT) e seu timestamp devem ser auditáveis.
- **Rastreabilidade das decisões:** cada resposta da API expõe
  `modelo_usado`, `confianca` e `probabilidades` — nunca só a classe final
  — para permitir auditoria de por que um alerta foi (ou não) disparado.
- **LGPD:** as leituras de sensores de um motor industrial não são dado
  pessoal, mas o `ativo_id` pode ser vinculado a um responsável/operador;
  esse vínculo deve ser tratado com controle de acesso, não fica exposto
  na API de diagnóstico.
- **Responsabilidade sobre alertas:** a API é uma ferramenta de apoio à
  decisão, não substitui inspeção humana — alertas de risco "crítico"
  devem sempre requerer confirmação de um responsável técnico antes de
  qualquer ação sobre o ativo.

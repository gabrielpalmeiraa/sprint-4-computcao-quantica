# FORZY · QML integrado ao Digital Twin de motores industriais

Challenge FORZY, disciplina de **Computação Quântica e IA** (FIAP, turma 2TIAPY).

**Integrantes:** Gabriel Palmeira (RM 563522) e Mayara Mota (RM 563887)

Este repositório reúne todo o projeto, da prova de conceito (Sprint 1) até a
documentação final (Sprint 4): detecção de anomalias e predição de risco de
manutenção em motores 220V com modelos clássicos (SVM RBF, Random Forest) e
quânticos (QSVC, VQC) simulados em Qiskit, servidos por uma API e exibidos em
um dashboard estilo Digital Twin.

## Como navegar

```
sprint-4-computcao-quantica/
├── sprint1_poc/            Sprint 1: POC em notebook (1.440 registros, QSVC x SVM, VQC x RF)
├── sprint2_validacao/      Sprint 2: dataset ampliado (6.120 registros), pipeline híbrido, feature maps
├── produto/                Sprints 3 e 4: produto funcional (pipeline + API + dashboard), versão 3.1.0
│   ├── data/               gerador do dataset sintético (mesma lógica e seed da Sprint 1)
│   ├── training/           treino e serialização dos 4 modelos
│   ├── inference/          pipeline de inferência híbrida e utilitários quânticos
│   ├── api/                FastAPI: /health, /models, /predict
│   ├── dashboard/          Streamlit, consome a API
│   ├── models/             artefatos treinados (prontos para uso)
│   ├── scripts/            benchmark de latência ponta a ponta
│   └── tests/              teste de equivalência do kernel quântico
├── docs/
│   ├── relatorios/         relatórios entregues nas Sprints 1, 2 e 3 (PDF)
│   └── evidencias/         métricas, benchmarks antes/depois e prints do dashboard
└── CHANGELOG.md            o que mudou da entrega da Sprint 3 (v3.0.0) para a v3.1.0
```

| Sprint | Foco | Onde está |
|---|---|---|
| 1 | Prova de conceito de QML | `sprint1_poc/` e `docs/relatorios/sprint1_relatorio_poc.pdf` |
| 2 | Validação e aprimoramento | `sprint2_validacao/` e `docs/relatorios/sprint2_relatorio_validacao.pdf` |
| 3 | Integração em produto funcional | `produto/` (commit `58c27e7`, v3.0.0) e `docs/relatorios/sprint3_relatorio_integracao.pdf` |
| 4 | Documentação final e fechamento | `CHANGELOG.md` e `docs/evidencias/` (o Relatório Final e os slides foram entregues em PDF à parte) |

Os notebooks das Sprints 1 e 2 rodam no Google Colab (célula de instalação no início de cada um).

## Como rodar o produto

Requer Python 3.9 a 3.12 (testado em 3.9 e 3.11). No macOS, use sempre
`python3 -m ...` para garantir que pip, uvicorn e streamlit usem o mesmo Python.

```bash
cd produto
python3 -m venv .venv && source .venv/bin/activate      # opcional, recomendado
python3 -m pip install -r requirements.txt

# Terminal 1: API (docs interativas em http://localhost:8000/docs)
python3 -m uvicorn api.main:app --port 8000

# Terminal 2: dashboard (abre em http://localhost:8501)
python3 -m streamlit run dashboard/app.py
```

Os modelos já vêm treinados em `produto/models/`. Para retreinar do zero
(cerca de 1 minuto, resultado idêntico com as versões fixadas):

```bash
python3 training/train_models.py
```

Verificações opcionais:

```bash
python3 -m tests.test_kernel_equivalencia          # kernel v3.1.0 idêntico ao da v3.0.0
python3 scripts/benchmark.py --n 30                # com a API no ar
```

## Resultados principais (v3.1.0)

| Cenário | Modelo | Acurácia | F1 | AUC-ROC |
|---|---|---|---|---|
| 1: Anomalia | SVM RBF (clássico) | 0,9833 | 0,9744 | 1,0000 |
| 1: Anomalia | QSVC, ZZFeatureMap (quântico) | 0,9667 | 0,9474 | 0,9975 |
| 2: Manutenção | Random Forest (clássico) | 0,9500 | 0,9402 | 0,9100 |
| 2: Manutenção | VQC, RealAmplitudes (quântico) | 0,6000 | 0,6334 | 0,6260 |

Latência mediana de um diagnóstico completo via HTTP: cerca de 7 ms no modo
clássico e de 9 a 13 ms no modo quântico (era de 186 a 199 ms na v3.0.0).
Detalhes e comparação em `CHANGELOG.md` e `docs/evidencias/`.

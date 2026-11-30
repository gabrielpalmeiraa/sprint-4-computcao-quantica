# Changelog

Registro do que mudou no produto entre a entrega da Sprint 3 e a apresentação final.
Todas as medições abaixo foram feitas no mesmo ambiente (Python 3.9, dependências
de `produto/requirements.txt`), com as duas versões rodando a mesma API via HTTP,
30 requisições por cenário. Arquivos brutos em `docs/evidencias/`.

## [3.1.0] · 30/11/2026 · Sprint 4

### Corrigido
- **Dashboard não abria** (`36a8d78`): `st.set_page_config` era chamado depois de
  `st.sidebar`, e o Streamlit lançava `StreamlitAPIException`. Na Sprint 3 a correção
  foi feita à mão no Mac durante os testes, mas não estava no pacote entregue.
- **Resultados do VQC mudavam conforme o ambiente** (`58d5cbb`): sem versões fixas,
  o mesmo código dava AUC 0,5639 em um ambiente e 0,5076 em outro. Com
  `requirements.txt` fixado, o treino reproduz exatamente as métricas do relatório
  da Sprint 3, em Python 3.9 e 3.11.

### Melhorado
- **Latência do modo quântico** (`bad5264`): os 140 estados de referência do kernel
  do QSVC eram simulados de novo a cada requisição. Agora são simulados uma vez na
  inicialização, e o kernel virou uma multiplicação de matrizes. As previsões são
  idênticas (diferença máxima de 6,7e-16 no kernel, teste em `produto/tests/`).

  | Modo / cenário | v3.0.0 (mediana HTTP) | v3.1.0 (mediana HTTP) |
  |---|---|---|
  | Quântico / normal | 199,4 ms | 8,7 ms |
  | Quântico / sobrecarga | 186,3 ms | 9,3 ms |
  | Quântico / degradação | 196,8 ms | 12,9 ms |
  | Clássico (3 cenários) | 7,0 a 8,4 ms | 6,6 a 7,5 ms |

- **VQC** (`405e92e`): a função de perda passou da taxa de erro 0/1 (um degrau,
  que o otimizador COBYLA não consegue seguir) para entropia cruzada balanceada
  por classe. As probabilidades passaram a ser normalizadas pela soma, no lugar
  do softmax que deixava toda confiança perto de 34%.

  | Métrica do VQC | v3.0.0 | v3.1.0 |
  |---|---|---|
  | Acurácia (validação, 60 amostras) | 0,2833 | 0,6000 |
  | F1 ponderado | 0,3350 | 0,6334 |
  | AUC-ROC | 0,5076 | 0,6260 |
  | Acurácia no dataset completo (1.440) | 0,2674 | 0,5806 |
  | Tempo de treino | 16,7 s | 38,2 s |

### Adicionado
- `/health` e `/models` informam a versão da API; `/models` traz também as
  métricas da v3.0.0 para comparação.
- Aviso no dashboard, no modo quântico, de que o VQC ainda é experimental.
- `produto/scripts/benchmark.py` (latência ponta a ponta) e
  `produto/tests/test_kernel_equivalencia.py`.
- Repositório reorganizado com Sprints 1 a 4, README de navegação e relatórios.

### Limitações que continuam (detalhes na Documentação Final)
- O VQC ainda erra a leitura extrema de sobrecarga (classifica como "normal",
  58%). A hipótese de a codificação por ângulo "dar a volta" foi testada e
  descartada: os valores codificados ficam dentro de [0, π].
- Com 200 iterações do COBYLA o VQC não passa de 0,60 de acurácia: o limite agora
  é a arquitetura (3 qubits, ansatz raso, PCA), não o otimizador.

## [3.0.0] · Sprint 3
Entrega original: pipeline de inferência híbrida, API FastAPI e dashboard Streamlit.

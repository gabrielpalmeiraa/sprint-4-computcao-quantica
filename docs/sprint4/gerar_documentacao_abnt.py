# -*- coding: utf-8 -*-
"""Documentação Final da Sprint 4 formatada conforme ABNT
(NBR 14724 estrutura e apresentação, NBR 6024 numeração progressiva,
NBR 6027 sumário, NBR 6028 resumo, normas IBGE para tabelas e quadros).
Sem seção de Referências, a pedido do autor."""
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                PageBreak, Table, TableStyle, Image, NextPageTemplate, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents
from PIL import Image as PILImage

L = "/usr/share/fonts/truetype/liberation/"
pdfmetrics.registerFont(TTFont("TNR", L + "LiberationSerif-Regular.ttf"))
pdfmetrics.registerFont(TTFont("TNR-B", L + "LiberationSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("TNR-I", L + "LiberationSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("TNR-BI", L + "LiberationSerif-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))
addMapping("TNR", 0, 0, "TNR"); addMapping("TNR", 1, 0, "TNR-B")
addMapping("TNR", 0, 1, "TNR-I"); addMapping("TNR", 1, 1, "TNR-BI")

FIG = "/home/claude/work/fig/out/"
REPO = "https://github.com/gabrielpalmeiraa/Sprint-4-computacao-quantica"
OUT = "/home/claude/work/Sprint4_Documentacao_Final_FORZY_CQ_2TIAPY_ABNT.pdf"
FONTE_AUT = "Fonte: elaborado pelos autores (2026)."
FONTE_TAB = "Fonte: elaborada pelos autores (2026)."
FONTE_TELA = "Fonte: captura de tela do painel do projeto (2026)."

# ---- estilos ABNT: Times New Roman 12, entrelinha 1,5, justificado, recuo 1,25 cm
body = ParagraphStyle("body", fontName="TNR", fontSize=12, leading=18, alignment=TA_JUSTIFY,
                      firstLineIndent=1.25 * cm, spaceAfter=0, spaceBefore=0)
body0 = ParagraphStyle("body0", parent=body, firstLineIndent=0)
bul = ParagraphStyle("bul", parent=body, firstLineIndent=0, leftIndent=1.25 * cm,
                     bulletIndent=0.6 * cm, spaceAfter=6)
# seção primária: caixa alta, negrito, à esquerda (NBR 6024)
h1 = ParagraphStyle("h1", fontName="TNR-B", fontSize=12, leading=18, alignment=TA_LEFT,
                    spaceAfter=18, keepWithNext=1)
# seção secundária: negrito, caixa baixa
h2 = ParagraphStyle("h2", fontName="TNR-B", fontSize=12, leading=18, alignment=TA_LEFT,
                    spaceBefore=18, spaceAfter=9, keepWithNext=1)
# títulos sem indicativo numérico: centralizados
hc = ParagraphStyle("hc", fontName="TNR-B", fontSize=12, leading=18, alignment=TA_CENTER,
                    spaceAfter=18, keepWithNext=1)
# legendas e fontes de ilustrações: fonte 10, espaçamento simples
leg = ParagraphStyle("leg", fontName="TNR", fontSize=10, leading=12, alignment=TA_CENTER,
                     spaceAfter=4, keepWithNext=1)
fon = ParagraphStyle("fon", fontName="TNR", fontSize=10, leading=12, alignment=TA_CENTER,
                     spaceBefore=4, spaceAfter=18)
cell = ParagraphStyle("cell", fontName="TNR", fontSize=10, leading=12, alignment=TA_LEFT)
cellb = ParagraphStyle("cellb", parent=cell, fontName="TNR-B")
cellc = ParagraphStyle("cellc", parent=cell, alignment=TA_CENTER)
code = ParagraphStyle("code", fontName="Mono", fontSize=8.5, leading=11.5, leftIndent=1.25 * cm,
                      spaceBefore=6, spaceAfter=12)
capa_i = ParagraphStyle("capa_i", fontName="TNR", fontSize=12, leading=18, alignment=TA_CENTER)
capa_t = ParagraphStyle("capa_t", fontName="TNR-B", fontSize=14, leading=21, alignment=TA_CENTER)
capa_s = ParagraphStyle("capa_s", fontName="TNR", fontSize=12, leading=18, alignment=TA_CENTER)
nota = ParagraphStyle("nota", fontName="TNR", fontSize=10, leading=12, alignment=TA_JUSTIFY,
                      leftIndent=8 * cm)
resumo_p = ParagraphStyle("resumo_p", fontName="TNR", fontSize=12, leading=18,
                          alignment=TA_JUSTIFY, firstLineIndent=0)
t1 = ParagraphStyle("t1", fontName="TNR-B", fontSize=12, leading=18)
t2 = ParagraphStyle("t2", fontName="TNR", fontSize=12, leading=18, leftIndent=0.9 * cm)
tl = ParagraphStyle("tl", fontName="TNR", fontSize=12, leading=18)


class ListaIlustr(TableOfContents):
    tipo = "LOFEntry"
    def notify(self, kind, stuff):
        if kind == self.tipo:
            self.addEntry(*stuff)


class ListaTab(ListaIlustr):
    tipo = "LOTEntry"


class Doc(BaseDocTemplate):
    first_textual = 99

    def afterFlowable(self, f):
        if not isinstance(f, Paragraph):
            return
        lvl = getattr(f, "toc_level", None)
        if lvl is not None:
            k = f"h{id(f)}"
            self.canv.bookmarkPage(k)
            self.notify("TOCEntry", (lvl, f.getPlainText(), self.page - 1, k))
        tipo = getattr(f, "lista", None)
        if tipo:
            self.notify(tipo, (0, f.getPlainText(), self.page - 1, None))


def H1(num, txt):
    p = Paragraph(f"{num} {txt.upper()}", h1); p.toc_level = 0; return p


def H2(num, txt):
    p = Paragraph(f"{num} {txt}", h2); p.toc_level = 1; return p


def HC(txt, toc=True):
    p = Paragraph(txt.upper(), hc)
    if toc: p.toc_level = 0
    return p


def P(t): return Paragraph(t, body)
def P0(t): return Paragraph(t, body0)
def B(items): return [Paragraph(i, bul, bulletText="•") for i in items]


nfig = [0]; ntab = [0]; nqua = [0]
W_USABLE = 16.0  # 21 - 3 (esq) - 2 (dir)


def fig(path, largura_cm, titulo, fonte=FONTE_AUT):
    nfig[0] += 1
    w, h = PILImage.open(path).size
    alt = largura_cm * cm * h / w
    img = Image(path, width=largura_cm * cm, height=alt)
    img.hAlign = "CENTER"
    cap = Paragraph(f"Figura {nfig[0]} – {titulo}", leg)
    cap.lista = "LOFEntry"
    return [CondPageBreak(alt + 2.6 * cm), cap, img, Paragraph(fonte, fon)]


def _grade(rows, widths, titulo, rotulo, fonte, quadro):
    esc = W_USABLE / sum(widths)
    data = []
    for i, r in enumerate(rows):
        st = cellb if i == 0 else cell
        data.append([c if not isinstance(c, str) else Paragraph(c, st) for c in r])
    t = Table(data, colWidths=[w * esc * cm for w in widths], repeatRows=1)
    sty = [("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
           ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
           ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black),
           ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black)]
    if quadro:  # quadro: moldura fechada (dados qualitativos)
        sty.append(("GRID", (0, 0), (-1, -1), 0.6, colors.black))
    else:       # tabela: laterais abertas (norma IBGE, dados quantitativos)
        sty.append(("LINEBELOW", (0, 1), (-1, -2), 0.4, colors.HexColor("#999999")))
    t.setStyle(TableStyle(sty))
    cap = Paragraph(f"{rotulo} – {titulo}", leg)
    cap.lista = "LOTEntry"
    return [CondPageBreak(4 * cm), cap, t, Paragraph(fonte, fon)]


def quadro(rows, widths, titulo, fonte=FONTE_AUT):
    nqua[0] += 1
    return _grade(rows, widths, titulo, f"Quadro {nqua[0]}", fonte, True)


def tabela(rows, widths, titulo, fonte=FONTE_TAB):
    ntab[0] += 1
    return _grade(rows, widths, titulo, f"Tabela {ntab[0]}", fonte, False)


def num_pagina(c, d):
    """Numeração em algarismos arábicos, canto superior direito, a 2 cm da borda."""
    c.saveState()
    c.setFont("TNR", 10); c.setFillColor(colors.black)
    c.drawRightString(A4[0] - 2 * cm, A4[1] - 2 * cm - 2, str(d.page - 1))
    c.restoreState()


def sem_numero(c, d):
    pass


doc = Doc(OUT, pagesize=A4,
          leftMargin=3 * cm, rightMargin=2 * cm, topMargin=3 * cm, bottomMargin=2 * cm,
          title="Documentação Final do Projeto: QML integrado ao Digital Twin de motores industriais",
          author="Gabriel Palmeira; Mayara Mota", subject="Challenge FORZY, Sprint 4")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f",
              leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("pre", [frame], onPage=sem_numero),
                      PageTemplate("textual", [frame], onPage=num_pagina)])

E = "/home/claude/work/forzy-qml-digital-twin/docs/evidencias/"
ba = json.load(open(E + "benchmark_api_v3.0.0.json")); bb = json.load(open(E + "benchmark_api_v3.1.0.json"))
def ms(d, k): return f"{d[k]['http_mediana_ms']:.1f}".replace(".", ",") + " ms"

S = []

# =============================================== CAPA (elemento obrigatório)
S += [Spacer(1, 0.4 * cm),
      Paragraph("FACULDADE DE INFORMÁTICA E ADMINISTRAÇÃO PAULISTA", capa_i),
      Paragraph("GRADUAÇÃO EM INTELIGÊNCIA ARTIFICIAL", capa_i),
      Spacer(1, 3.2 * cm),
      Paragraph("GABRIEL PALMEIRA", capa_i),
      Paragraph("MAYARA MOTA", capa_i),
      Spacer(1, 4.2 * cm),
      Paragraph("DOCUMENTAÇÃO FINAL DO PROJETO", capa_t),
      Spacer(1, 0.5 * cm),
      Paragraph("QML integrado ao Digital Twin de motores industriais: "
                "consolidação do Challenge FORZY", capa_s),
      Spacer(1, 6.5 * cm),
      Paragraph("SÃO PAULO", capa_i),
      Paragraph("2026", capa_i),
      PageBreak()]

# =============================================== FOLHA DE ROSTO (obrigatório)
S += [Spacer(1, 0.4 * cm),
      Paragraph("GABRIEL PALMEIRA", capa_i),
      Paragraph("MAYARA MOTA", capa_i),
      Spacer(1, 4.5 * cm),
      Paragraph("DOCUMENTAÇÃO FINAL DO PROJETO", capa_t),
      Spacer(1, 0.5 * cm),
      Paragraph("QML integrado ao Digital Twin de motores industriais: "
                "consolidação do Challenge FORZY", capa_s),
      Spacer(1, 3.0 * cm),
      Paragraph("Documentação final apresentada à disciplina de Computação Quântica e IA "
                "do curso de Inteligência Artificial da Faculdade de Informática e Administração "
                "Paulista, turma 2TIAPY, como requisito parcial de avaliação da Sprint 4 do "
                "Challenge FORZY.", nota),
      Spacer(1, 0.6 * cm),
      Paragraph("Integrantes: Gabriel Palmeira (RM 563522) e Mayara Mota (RM 563887).", nota),
      Spacer(1, 4.5 * cm),
      Paragraph("SÃO PAULO", capa_i),
      Paragraph("2026", capa_i),
      PageBreak()]

# =============================================== RESUMO (NBR 6028)
S += [HC("Resumo", toc=False),
      Paragraph("Este documento consolida a documentação final do Challenge FORZY na disciplina de "
                "Computação Quântica e IA, cujo objetivo foi avaliar a aplicação de Aprendizado de "
                "Máquina Quântico à detecção de anomalias e à predição de risco de manutenção em "
                "motores industriais de 220 V, no contexto da plataforma de Digital Twin do cliente. "
                "O projeto percorreu quatro etapas: prova de conceito com dataset sintético de 1.440 "
                "leituras, validação com dataset ampliado e comparação de mapas de características, "
                "integração dos modelos validados em um produto funcional com interface de programação "
                "de aplicações e painel de monitoramento, e consolidação documental. Nesta última etapa "
                "não foram criadas funcionalidades novas: o produto entregue foi reexecutado e revisado, "
                "o que resultou na versão 3.1.0, com correção do painel, fixação das versões das "
                "dependências, redução da latência do modo quântico de cerca de 199 ms para cerca de "
                "9 ms sem alteração das previsões, e refinamento da função de perda do classificador "
                "variacional, que elevou sua acurácia de 0,2833 para 0,6000. Os resultados confirmam "
                "que, em simulador, o classificador quântico por kernel se aproxima do baseline clássico "
                "na detecção de anomalias, com AUC-ROC de 0,9975 contra 1,0000, enquanto o classificador "
                "variacional permanece distante do Random Forest na predição de manutenção. Conclui-se "
                "que, em aprendizado de máquina quântico aplicado, a engenharia clássica ao redor do "
                "circuito pesa tanto quanto o próprio circuito.", resumo_p),
      Spacer(1, 18),
      Paragraph("<b>Palavras-chave:</b> Aprendizado de máquina quântico; Digital Twin; "
                "Manutenção preditiva; Detecção de anomalias; Qiskit.", resumo_p),
      PageBreak()]

# =============================================== SUMÁRIO (NBR 6027)
S.append(HC("Sumário", toc=False))
toc = TableOfContents(); toc.levelStyles = [t1, t2]; toc.dotsMinLevel = 0
S += [toc, PageBreak()]

# =============================================== LISTAS DE ILUSTRAÇÕES
S.append(HC("Lista de ilustrações", toc=False))
lof = ListaIlustr(); lof.levelStyles = [tl]; lof.dotsMinLevel = 0
S += [lof, Spacer(1, 24)]
S.append(HC("Lista de quadros e tabelas", toc=False))
lot = ListaTab(); lot.levelStyles = [tl]; lot.dotsMinLevel = 0
S += [lot, NextPageTemplate("textual"), PageBreak()]

# =============================================== 1 INTRODUÇÃO
S.append(H1("1", "Introdução"))
S.append(H2("1.1", "Contexto do cliente"))
S.append(P("A FORZY desenvolve uma plataforma de Digital Twin para motores elétricos industriais de "
           "220 V. Esses motores operam em regime contínuo e uma parada não planejada interrompe a linha "
           "de produção, gera custo de reparo e compromete prazos. O gêmeo digital acompanha cada ativo a "
           "partir de cinco sinais de sensores: tensão (V), corrente (A), temperatura (°C), rotação (RPM) "
           "e vibração (mm/s)."))
S.append(H2("1.2", "Problema"))
S.append(P("O projeto trata dois problemas do monitoramento preditivo, mantidos iguais do início ao fim "
           "do Challenge:"))
S += B(["<b>Cenário 1, detecção de anomalias:</b> classificar cada leitura como normal ou anômala, "
        "problema binário;",
        "<b>Cenário 2, predição de manutenção:</b> classificar a urgência como normal, alerta ou "
        "crítico, problema com três classes."])
S.append(P("A pergunta de pesquisa que atravessa as quatro sprints é se modelos de Aprendizado de Máquina "
           "Quântico conseguem competir com modelos clássicos nesses dois cenários e o que seria preciso "
           "para levá-los a uso real dentro do Digital Twin."))
S.append(H2("1.3", "Objetivo do projeto e desta sprint"))
S.append(P("O objetivo do projeto foi construir e avaliar, de forma honesta, uma solução híbrida "
           "clássico-quântica para os dois cenários, partindo de uma prova de conceito na Sprint 1, "
           "passando pela validação na Sprint 2 até um produto funcional com interface de programação de "
           "aplicações e painel de monitoramento na Sprint 3. Esta Sprint 4 não cria funcionalidades "
           "novas: ela consolida a jornada, registra o que avançou depois da entrega da Sprint 3, "
           "apresenta os resultados com evidências e documenta o que ficou pendente, com justificativas e "
           "melhorias futuras."))
S.append(H2("1.4", "Organização do documento"))
S.append(P("O Quadro 1 relaciona cada seção deste documento ao critério de avaliação da Sprint 4 que ela atende."))
S += quadro([["Seção", "Conteúdo", "Critério de avaliação"],
             ["2 e 3", "Narrativa do POC ao produto e arquitetura da solução", "Clareza e organização"],
             ["4", "Evolução da Sprint 3 até a apresentação final, com antes e depois", "Evolução (20%)"],
             ["5", "Diferenciais, resultados consolidados e leitura crítica", "Diferenciais e resultados (25%)"],
             ["6", "Pendências, justificativas e melhorias futuras", "Pendências e melhorias (20%)"],
             ["7 e Apêndice A", "Conclusão, estrutura do repositório e execução do projeto", "Clareza e organização"]],
            [2.2, 7.0, 4.4], "Correspondência entre as seções e os critérios de avaliação da Sprint 4")
S.append(P(f"Todo o material citado está no repositório do projeto, disponível em "
           f"&lt;{REPO}&gt;, organizado por sprint, com os relatórios anteriores, o código do produto, o "
           "histórico de alterações e as evidências brutas, isto é, métricas, benchmarks e capturas de tela."))

# =============================================== 2 NARRATIVA
S.append(PageBreak())
S.append(H1("2", "Narrativa do projeto: do POC ao produto"))
S.append(P("A Figura 1 resume a trajetória, e o Quadro 2, ao final desta seção, reúne os resultados de "
           "cada etapa."))
S += fig(FIG + "f_timeline.png", 15.5, "Linha do tempo do projeto, da prova de conceito ao fechamento")
S.append(H2("2.1", "Sprint 1: prova de conceito"))
S.append(P("Como a FORZY não forneceu dados reais, foi criado um dataset sintético de 1.440 leituras, "
           "correspondentes a 24 horas de operação com uma leitura por minuto, com três padrões "
           "operacionais: normal, anomalia operacional e degradação gradual. Com 200 amostras, análise de "
           "componentes principais para três componentes e simulação por vetor de estado no Qiskit 1.1, "
           "comparou-se o QSVC, classificador quântico por kernel com ZZFeatureMap, contra o SVM com "
           "kernel RBF no Cenário 1, e o VQC, classificador variacional com ansatz RealAmplitudes "
           "otimizado por COBYLA, contra o Random Forest no Cenário 2. O QSVC alcançou AUC-ROC de 0,9975 "
           "contra 1,000 do SVM, com precisão perfeita. O VQC ficou bem abaixo do Random Forest."))
S.append(H2("2.2", "Sprint 2: validação e aprimoramento"))
S.append(P("O dataset foi ampliado para 6.120 registros em quatro ciclos de operação, com quatro sensores "
           "novos, ruído controlado por relação sinal-ruído, anomalias mascaradas e desvio de calibração. "
           "Foram avaliados três mapas de características, ZZFeatureMap, Fourier e Amplitude Encoding, e um "
           "pipeline híbrido com extração de 54 atributos estatísticos e espectrais. O achado mais "
           "importante foi negativo: o pipeline com atributos sofisticados perdeu para o Quântico Puro, que "
           "usa médias simples por sensor, porque a análise de componentes principais para quatro qubits "
           "reteve cerca de 69% da variância das 54 features contra 99,6% das features simples. O melhor "
           "resultado quântico foi o QSVC com Fourier Feature Map, com AUC-ROC de 0,9776 no Cenário 1."))
S.append(H2("2.3", "Sprint 3: integração em produto funcional"))
S.append(P("Os modelos validados foram empacotados em um serviço de inferência híbrida, exposto por uma "
           "interface de programação de aplicações construída em FastAPI e consumido por um painel "
           "Streamlit. A decisão de arquitetura central foi tornar o motor de inferência alternável por "
           "requisição, clássico ou quântico, em vez de escolher um só. As latências foram medidas na "
           "integração real: de 12 ms a 20 ms no modo clássico e de 160 ms a 270 ms no modo quântico. O "
           "painel mostrou de forma visível a fraqueza do VQC, que divergia do Random Forest no cenário "
           "de sobrecarga."))
S.append(H2("2.4", "Sprint 4: consolidação"))
S.append(P("Nesta etapa o produto entregue foi revisado, tudo foi medido novamente no mesmo ambiente e os "
           "problemas reais encontrados na revisão foram corrigidos, sem criar funcionalidades novas. O "
           "resultado é a versão 3.1.0, descrita na Seção 4."))
S += quadro([["Sprint", "Dados", "Melhor clássico", "Melhor quântico", "Principal aprendizado"],
             ["1", "1.440 registros, 200 amostras", "SVM: AUC 1,000 (C1)<br/>RF: acurácia 0,95 (C2)",
              "QSVC: AUC 0,9975 (C1)<br/>VQC: acurácia 0,32 (C2)",
              "O QSVC já se aproxima do clássico; o VQC é o ponto fraco"],
             ["2", "6.120 registros, 608 janelas", "MLP: AUC 0,9998 (C1)<br/>RF: AUC 0,9974 (C2)",
              "QSVC Fourier: AUC 0,9776 (C1)<br/>VQC Fourier: AUC 0,7568 (C2)",
              "O pré-processamento pesa mais que o mapa de características"],
             ["3", "1.440 registros, modelos da Sprint 1", "SVM e RF servidos pela API",
              "QSVC e VQC servidos pela API",
              "A integração funciona; o quântico custa de 10 a 20 vezes mais tempo"],
             ["4", "Mesmos da Sprint 3", "Sem mudança",
              "QSVC igual e 20 vezes mais rápido;<br/>VQC: acurácia 0,60 (C2)",
              "A engenharia do serviço e da função de perda importam"]],
            [1.1, 2.7, 3.2, 3.5, 3.5],
            "Resumo da evolução dos resultados ao longo das quatro sprints (C1: Cenário 1; C2: Cenário 2)")
S.append(P("Cabe uma observação sobre a leitura do quadro: a acurácia do VQC no Cenário 2 aparece como "
           "0,32 na Sprint 1 e como 0,2833 nas seções seguintes. Não se trata de divergência. O primeiro "
           "valor vem da execução original em notebook e o segundo do retreino feito na Sprint 3 para "
           "empacotar os modelos no serviço, com a mesma metodologia e a mesma semente aleatória. A "
           "diferença entre execuções era justamente o sintoma investigado na Seção 4.3."))

# =============================================== 3 ARQUITETURA
S.append(PageBreak())
S.append(H1("3", "Arquitetura da solução integrada"))
S.append(P("A Figura 2 mostra o fluxo ponta a ponta e o Quadro 3 detalha o papel de cada camada."))
S += fig(FIG + "f_arquitetura.png", 15.5, "Fluxo ponta a ponta da solução na versão 3.1.0")
S.append(P("Uma leitura de sensores chega à interface de programação de aplicações como JSON. O pipeline "
           "de inferência aplica normalização, análise de componentes principais para três componentes e "
           "codificação por ângulo, e então executa os dois cenários no motor escolhido na própria "
           "requisição. A resposta traz, para cada cenário, a classe, a confiança, a distribuição completa "
           "de probabilidades, o modelo que decidiu e a latência. O painel consome apenas a interface e "
           "mostra status, alertas, gráficos de probabilidade e o histórico da sessão."))
S += quadro([["Camada", "Componente", "Papel"],
             ["Ingestão", "Payload JSON na API", "Representa o gateway IoT ou OPC-UA que existiria em produção"],
             ["Pré-processamento", "StandardScaler, PCA(3), MinMaxScaler [0, π]", "Prepara a leitura para os dois motores"],
             ["Inferência", "inference/pipeline.py", "Executa o Cenário 1 e o Cenário 2, em modo clássico ou quântico"],
             ["Interface (API)", "FastAPI: /health, /models, /predict", "Contrato REST e documentação automática em /docs"],
             ["Visualização", "Streamlit: dashboard/app.py", "Digital Twin visual, histórico e métricas dos modelos"]],
            [2.8, 5.0, 6.2], "Camadas da solução integrada")

# =============================================== 4 EVOLUÇÃO
S.append(PageBreak())
S.append(H1("4", "Evolução da Sprint 3 até a apresentação final"))
S.append(H2("4.1", "Como a evolução foi conduzida e medida"))
S.append(P("Esta sprint não pede funcionalidade nova, e nenhuma foi criada: os dois cenários, os quatro "
           "modelos, o contrato da interface de programação de aplicações e as telas do painel são os "
           "mesmos da Sprint 3. O que esta seção registra são ajustes de integração, correções e melhorias "
           "de usabilidade sobre o que já existia, que é exatamente o tipo de avanço que o registro de "
           "evolução desta sprint pede."))
S.append(P("O trabalho começou pela reabertura do pacote exatamente como foi entregue na Sprint 3, com "
           "execução completa a partir do zero. Essa revisão encontrou quatro problemas reais. Cada "
           "correção virou um commit separado no repositório, a partir do commit 58c27e7, que corresponde "
           "à versão entregue, a 3.0.0, para que o histórico sirva de evidência. O Quadro 4 resume os "
           "cinco avanços e aponta a evidência de cada um."))
S.append(P("Para comparar antes e depois de forma justa, as duas versões foram executadas no mesmo "
           "ambiente, Python 3.9 com as dependências fixadas, cada uma servindo a mesma interface via "
           "HTTP, com 30 requisições por cenário. Os números absolutos deste ambiente diferem um pouco dos "
           "medidos no computador usado na Sprint 3, de 160 ms a 270 ms no modo quântico; a versão 3.0.0 "
           "marcou de 186 ms a 199 ms aqui, valor coerente com aquela faixa."))
S += quadro([["Data", "Item", "Antes (v3.0.0)", "Depois (v3.1.0)", "Evidência"],
             ["30/11/2026", "Painel não abria", "StreamlitAPIException ao abrir; corrigido à mão no computador, fora do pacote",
              "Abre direto a partir do repositório", "commit 36a8d78"],
             ["30/11/2026", "Latência do modo quântico", f"{ms(ba,'quantico/sobrecarga')} a {ms(ba,'quantico/normal')} (mediana HTTP)",
              f"{ms(bb,'quantico/normal')} a {ms(bb,'quantico/degradacao')}, mesmas previsões", "commit bad5264;<br/>Figura 3"],
             ["30/11/2026", "Métricas reprodutíveis", "VQC com AUC 0,5639 ou 0,5076 conforme o ambiente",
              "Métricas idênticas em Python 3.9 e 3.11", "commit 58d5cbb"],
             ["30/11/2026", "Qualidade do VQC", "Acurácia 0,2833; confiança presa em cerca de 34%",
              "Acurácia 0,6000; confiança proporcional", "commit 405e92e;<br/>Figuras 4 e 5"],
             ["30/11/2026", "Organização e documentação", "Código em arquivo compactado, sem histórico e sem versão na API",
              "Repositório por sprint, README, CHANGELOG, API 3.1.0", "commits 724b4bc e 0118dc8"]],
            [1.7, 2.3, 3.7, 3.4, 2.1], "Registro de avanços após a Sprint 3")

S.append(H2("4.2", "Latência do modo quântico"))
S.append(P("Na versão 3.0.0, cada diagnóstico no modo quântico simulava novamente os 140 estados quânticos "
           "das amostras de referência do kernel do QSVC, embora eles nunca mudem. Na versão 3.1.0 esses "
           "estados são simulados uma única vez, quando a interface sobe, e cada requisição simula apenas o "
           "estado da leitura nova; o kernel passou a ser uma multiplicação de matrizes. Um teste "
           "automatizado compara o kernel novo com o laço original: a maior diferença é de "
           "6,7 × 10<super>-16</super>, ou seja, as previsões são idênticas. Em 50 leituras aleatórias, "
           "classes e probabilidades coincidiram em todos os casos."))
S += fig(FIG + "f_latencia.png", 15.0,
         "Latência mediana de um diagnóstico completo via HTTP, versão 3.0.0 contra 3.1.0, no mesmo ambiente")
S.append(P("O modo quântico ficou cerca de 20 vezes mais rápido e passou a responder na mesma ordem de "
           "grandeza do clássico. Isso não representa vantagem quântica: o ganho veio de engenharia do "
           "serviço, e o custo de simulação do kernel continua crescendo com o tamanho do conjunto de "
           "referência. Mas remove o argumento de latência como impedimento para usar o QSVC sob demanda "
           "no painel."))

S.append(H2("4.3", "Reprodutibilidade das métricas"))
S.append(P("O arquivo de métricas que acompanhava o pacote da Sprint 3 registrava o VQC com AUC-ROC de "
           "0,5639, mas o relatório da mesma sprint reportava 0,5076, valor retornado pela interface no "
           "computador utilizado. O código era o mesmo: a diferença vinha das versões das bibliotecas, que "
           "não estavam fixadas no arquivo de dependências. Com as versões fixadas, o treino reproduz "
           "exatamente as métricas do relatório da Sprint 3, tanto em Python 3.9 quanto em 3.11. Os dois "
           "arquivos de métricas estão guardados no repositório como evidência."))

S.append(H2("4.4", "Refinamento do VQC"))
S.append(P("A revisão do código de treino explicou boa parte da fraqueza do VQC. A função de perda era a "
           "taxa de erro, zero ou um por amostra. Essa função é um degrau: mudanças pequenas nos parâmetros "
           "quase nunca alteram o valor e o COBYLA, que só enxerga valores da função, fica sem direção. A "
           "perda foi substituída por entropia cruzada binária com peso por classe, que usa a probabilidade "
           "medida de forma contínua e compensa o desbalanceamento do treino, com 94 amostras normais, 36 "
           "críticas e apenas 10 de alerta. A função softmax final também foi substituída por uma "
           "normalização pela soma: como os escores ficam entre zero e um, o softmax achatava todas as "
           "classes perto de um terço, e por isso o painel sempre mostrava cerca de 34% de confiança."))
S.append(P("A Figura 4 compara as métricas antes e depois, e a Figura 5 mostra onde o modelo passou a "
           "acertar."))
S += fig(FIG + "f_vqc.png", 14.5,
         "Métricas do VQC antes e depois do refinamento, com o Random Forest e o acaso como referência")
S += fig(FIG + "f_matrizes.png", 14.5,
         "Matrizes de confusão do VQC sobre as 1.440 leituras do dataset, normalizadas por linha")
S.append(P("A acurácia de validação dobrou, de 0,2833 para 0,6000, e o modelo passou a acertar a maior "
           "parte das leituras normais, em vez de atribuir 54% delas à classe alerta. Foram testadas também "
           "200 iterações do COBYLA: o resultado permaneceu em 0,60, o que indica que o limite agora está "
           "na arquitetura e não no otimizador. O VQC continua longe do Random Forest, com 0,95, e segue "
           "tratado como experimental, conforme a Seção 6. O QSVC, o SVM e o Random Forest não foram "
           "alterados."))

S.append(H2("4.5", "Comportamento do painel antes e depois"))
S += fig(FIG + "print_antes_sobrecarga.png", 15.5,
         "Versão 3.0.0, captura da Sprint 3: sobrecarga em modo quântico, 162,7 ms, com as probabilidades "
         "do VQC achatadas em torno de 0,33", FONTE_TELA)
S += fig(FIG + "print_depois_sobrecarga.png", 13.5,
         "Versão 3.1.0: mesma leitura em modo quântico, 9,6 ms, com aviso de que o VQC é experimental",
         FONTE_TELA)
S.append(P("As duas capturas mostram a mesma leitura de sobrecarga. A latência caiu de 162,7 ms para "
           "9,6 ms e as probabilidades do VQC deixaram de ser praticamente iguais. A comparação também "
           "deixa claro um ponto fraco que continua existindo: nessa leitura extrema, o VQC refinado "
           "classifica o risco como normal, com 58%, enquanto o Random Forest indica crítico. Por isso o "
           "painel passou a exibir, no modo quântico, um aviso para confirmar alertas de manutenção com o "
           "modo clássico."))
S += fig(FIG + "print_depois_degradacao.png", 13.5,
         "Versão 3.1.0: degradação gradual em modo quântico, com o QSVC indicando anomalia (99%) e o VQC "
         "indicando alerta (62%)", FONTE_TELA)

# =============================================== 5 DIFERENCIAIS
S.append(PageBreak())
S.append(H1("5", "Diferenciais e resultados da solução"))
S.append(H2("5.1", "Diferenciais"))
S += B(["<b>Solução híbrida de fato, alternável por requisição.</b> O motor quântico não substitui o "
        "clássico; os dois convivem atrás do mesmo contrato de interface e podem ser comparados sobre a "
        "mesma leitura, o que permite adotar QML de forma gradual, cenário por cenário, sem arriscar a "
        "operação.",
        "<b>Integração ponta a ponta executada, e não apenas desenhada.</b> Sensores, pré-processamento, "
        "inferência, interface e painel funcionam em conjunto, e todas as métricas e latências deste "
        "documento foram medidas com o sistema em funcionamento.",
        "<b>Leitura crítica baseada em medição.</b> Os resultados negativos foram mantidos e explicados: o "
        "VQC fraco na Sprint 1, o pipeline híbrido pior que o Quântico Puro na Sprint 2, a divergência do "
        "VQC em produção na Sprint 3 e a leitura de sobrecarga que o VQC ainda erra na Sprint 4.",
        "<b>Rastreabilidade das decisões.</b> Nenhuma resposta da interface expõe apenas o rótulo: "
        "acompanham-na a confiança, as probabilidades, o modelo utilizado e a latência, e o endpoint de "
        "modelos publica as métricas dos modelos em uso e as da versão anterior.",
        "<b>Reprodutibilidade.</b> Versões fixadas, semente documentada, modelos versionados, teste de "
        "equivalência e script de benchmark permitem refazer os números a partir do repositório."])
S.append(H2("5.2", "Resultados consolidados da versão 3.1.0"))
S.append(P("A Tabela 1 traz as métricas de validação dos quatro modelos em produção e a Tabela 2 reúne a "
           "latência de inferência e o custo de simulação."))
S += tabela([["Cenário", "Modelo", "Tipo", "Acurácia", "F1", "AUC-ROC", "Treino (s)"],
             ["1: Anomalia", "SVM RBF", "Clássico", "0,9833", "0,9744", "1,0000", "0,002"],
             ["1: Anomalia", "QSVC (ZZFeatureMap)", "Quântico", "0,9667", "0,9474", "0,9975", "0,55"],
             ["2: Manutenção", "Random Forest", "Clássico", "0,9500", "0,9402", "0,9100", "0,06"],
             ["2: Manutenção", "VQC (RealAmplitudes)", "Quântico", "0,6000", "0,6334", "0,6260", "38,19"]],
            [2.3, 4.0, 1.7, 1.7, 1.5, 1.7, 1.7],
            "Métricas de validação dos quatro modelos em produção, com 60 amostras de teste, "
            "simulador de vetor de estado e três qubits")
S += tabela([["Indicador", "Clássico", "Quântico (simulador)"],
             ["Latência mediana via HTTP, diagnóstico completo",
              f"{ms(bb,'classico/normal')} a {ms(bb,'classico/degradacao')}",
              f"{ms(bb,'quantico/normal')} a {ms(bb,'quantico/degradacao')}"],
             ["Tempo de inferência dentro do modelo", "cerca de 4 ms a 5 ms", "cerca de 6 ms a 9 ms"],
             ["Custo de simulação no treino, Cenário 1", "não se aplica",
              "kernel 140 × 140, isto é, 19.600 fidelidades, em 0,55 s"],
             ["Custo de simulação no treino, Cenário 2", "não se aplica",
              "3 classificadores × 80 iterações × 140 circuitos, em 38 s"],
             ["Custo por inferência", "uma predição do modelo clássico",
              "1 estado simulado e 140 produtos internos (QSVC); 3 circuitos (VQC)"],
             ["Inicialização da interface", "carrega os modelos",
              "simula 140 estados de referência uma única vez"]],
            [5.6, 4.0, 6.4], "Latência e custo de simulação medidos na versão 3.1.0")

S.append(H2("5.3", "Leitura crítica dos resultados"))
S.append(P("<b>O QML superou o clássico?</b> Não, em nenhum cenário. No Cenário 1 o QSVC fica muito "
           "próximo do SVM, com AUC-ROC de 0,9975 contra 1,0000 e 1,7 ponto percentual de diferença na "
           "acurácia, e essa proximidade manteve-se nas quatro sprints. No Cenário 2 o VQC melhorou de "
           "forma expressiva nesta sprint, mas ainda está 35 pontos percentuais de acurácia abaixo do "
           "Random Forest."))
S.append(P("<b>O que isso significa para a FORZY?</b> A detecção binária de anomalias é o caso de uso em "
           "que vale a pena continuar investindo em QML: a distância para o clássico já é pequena em "
           "simulador, o que justifica validar em hardware real. A predição de manutenção em três classes "
           "ainda não está pronta para decidir sozinha; deve continuar com o Random Forest, e o VQC fica "
           "como linha de pesquisa."))
S.append(P("<b>A latência deixou de ser o gargalo?</b> No uso sob demanda do painel, sim: depois da "
           "otimização, os dois modos respondem em cerca de 10 ms. Para um parque com muitos motores, o "
           "custo do kernel continua proporcional ao conjunto de referência e cresceria com mais dados de "
           "treino. Em hardware real, a latência de rede e de fila dos provedores quânticos passaria a "
           "dominar, por isso o roteiro previsto começa por diagnósticos sob demanda e não por fluxo "
           "contínuo."))
S.append(P("<b>O que mais pesou nos resultados?</b> Assim como na Sprint 2, as escolhas clássicas ao redor "
           "do circuito pesaram mais que o circuito em si: o pré-processamento na Sprint 2, a função de "
           "perda e a normalização das probabilidades na Sprint 4. Para a FORZY, a recomendação é tratar "
           "essas escolhas como parte do modelo quântico, e não como detalhes de implementação."))

# =============================================== 6 PENDÊNCIAS
S.append(PageBreak())
S.append(H1("6", "Pendências, justificativas e melhorias futuras"))
S.append(P("O Quadro 5 registra o que ficou fora do escopo entregue, por que não foi feito e o que se "
           "propõe como próximo passo. As pendências estão ordenadas pelo impacto que teriam para a FORZY."))
S += quadro([["Pendência", "Por que não foi feito", "Melhoria futura"],
             ["VQC ainda fraco no Cenário 2, com acurácia de 0,60, e erro na leitura extrema de sobrecarga",
              "Limite de arquitetura: três qubits após a redução de dimensionalidade, ansatz com uma camada "
              "e 140 amostras de treino. Duzentas iterações não melhoraram o resultado. A hipótese de a "
              "codificação por ângulo exceder o intervalo com valores extremos foi testada e descartada, "
              "pois todos os valores permaneceram dentro de [0, π].",
              "Mais qubits, para usar os cinco sensores sem redução de dimensionalidade; ansatz mais "
              "profundo; otimizador baseado em gradiente (parameter shift); e mais dados de treino, "
              "sobretudo da classe alerta."],
             ["Mapas de características da Sprint 2 ausentes no produto",
              "Priorização: o produto usa leituras instantâneas de cinco sensores. Os modelos da Sprint 2 "
              "usam janelas de 20 leituras e nove sensores, o que exigiria alterar a ingestão e o contrato "
              "da interface.",
              "Endpoint que receba janelas de leituras e modelos treinados sobre elas, mantendo o endpoint "
              "atual."],
             ["Hardware quântico real não foi testado",
              "Custo e fila de acesso aos provedores, prazo da disciplina e necessidade de mitigação de "
              "ruído NISQ para resultados comparáveis.",
              "Executar o QSVC do Cenário 1 em hardware real com mitigação de erro e comparar métricas e "
              "latência com o simulador."],
             ["Dados reais da FORZY",
              "Não foram disponibilizados; todo o projeto usa dados sintéticos com semente fixa.",
              "Piloto com dados reais de sensores para recalibrar o pré-processamento e revalidar todos os "
              "modelos."],
             ["Interface não está pronta para produção",
              "Fora do escopo acadêmico: sem autenticação, com CORS liberado para qualquer origem, "
              "histórico apenas na sessão do painel e sem monitoramento.",
              "Chave de acesso ou JWT, CORS restrito, banco de séries temporais, logs estruturados, "
              "contêiner e testes em integração contínua."],
             ["Roteamento híbrido automático",
              "Depende de um VQC confiável e de uma regra de custo e confiança validada com o cliente.",
              "Política que escolha o motor por leitura, por exemplo o QSVC quando ele concordar com o "
              "clássico e o clássico como desempate."],
             ["Sensores adicionais de pressão, eficiência, harmônicos e corrente de partida",
              "Existiam no dataset da Sprint 2, mas o produto manteve os cinco sensores da Sprint 1 para "
              "não alterar o contrato.",
              "Incluir os novos sensores junto com o endpoint de janelas."]],
            [3.4, 6.2, 5.4], "Pendências, justificativas e melhorias futuras")
S.append(H2("6.1", "Roteiro de evolução atualizado"))
S.append(P("O Quadro 6 reorganiza o roteiro das sprints anteriores à luz do que foi medido aqui: o "
           "Cenário 1 avança para hardware real, enquanto o Cenário 2 permanece em pesquisa."))
S += quadro([["Prazo", "Etapa", "O que muda"],
             ["Curto (atual)", "Simulador de vetor de estado, três qubits, versão 3.1.0",
              "QSVC viável sob demanda, com cerca de 10 ms; VQC experimental"],
             ["Médio", "Hardware real para o Cenário 1; VQC com mais qubits e otimização por gradiente; dados reais",
              "Valida se a proximidade do QSVC se mantém com ruído real"],
             ["Longo", "Produção integrada ao Digital Twin, com roteamento híbrido",
              "O QML passa a fazer parte da decisão, e não apenas a ser um modo alternativo"]],
            [2.4, 6.4, 6.2], "Roteiro de evolução quântica, atualizado com os resultados da Sprint 4")

# =============================================== 7 CONCLUSÃO
S.append(PageBreak())
S.append(H1("7", "Conclusão"))
S.append(P("Ao longo de quatro sprints, o projeto saiu de uma prova de conceito em notebook para um "
           "produto funcional e reprodutível, no qual modelos quânticos e clássicos convivem atrás da mesma "
           "interface de programação de aplicações e do mesmo painel do Digital Twin da FORZY. A resposta "
           "honesta à pergunta inicial é que, hoje e em simulador, o Aprendizado de Máquina Quântico não "
           "supera os modelos clássicos. Ele chega muito perto, porém, na detecção de anomalias, e esse é o "
           "caso de uso que justifica o próximo passo em hardware real."))
S.append(P("A Sprint 4 mostrou que ainda havia ganhos importantes sem criar funcionalidades novas: corrigir "
           "o painel, fixar versões, evitar recálculos desnecessários e trocar uma função de perda mal "
           "escolhida deixaram o modo quântico cerca de 20 vezes mais rápido e dobraram a acurácia do VQC. "
           "A lição que fica para a FORZY é que, em Aprendizado de Máquina Quântico aplicado, a engenharia "
           "ao redor do circuito, isto é, dados, pré-processamento, otimização e serviço, pesa tanto quanto "
           "o circuito e precisa ser medida com o mesmo cuidado."))

# =============================================== APÊNDICE A
S.append(PageBreak())
S.append(HC("Apêndice A – Repositório e execução do projeto"))
S.append(P0("<b>A.1 Estrutura do repositório</b>"))
S.append(Paragraph("Sprint-4-computacao-quantica/<br/>"
                   "├── sprint1_poc/          notebook da prova de conceito<br/>"
                   "├── sprint2_validacao/    notebook da validação<br/>"
                   "├── produto/              produto funcional v3.1.0 (Sprints 3 e 4)<br/>"
                   "│   ├── data/ training/ inference/ api/ dashboard/ models/<br/>"
                   "│   ├── scripts/          benchmark de latência<br/>"
                   "│   └── tests/            equivalência do kernel quântico<br/>"
                   "├── docs/relatorios/      relatórios das Sprints 1, 2 e 3<br/>"
                   "├── docs/evidencias/      métricas, benchmarks e capturas<br/>"
                   "├── docs/sprint4/         esta documentação e a apresentação<br/>"
                   "└── CHANGELOG.md          o que mudou da versão 3.0.0 para a 3.1.0", code))
S.append(P0("<b>A.2 Como executar</b>"))
S.append(P("O projeto requer Python 3.9 a 3.12. Em macOS, recomenda-se usar sempre a forma "
           "<font name='Mono' size='10'>python3 -m</font> para garantir que o instalador de pacotes, o "
           "servidor e o painel utilizem o mesmo interpretador."))
S.append(Paragraph("git clone " + REPO + ".git<br/>cd Sprint-4-computacao-quantica/produto<br/>"
                   "python3 -m pip install -r requirements.txt<br/><br/>"
                   "# terminal 1: interface (documentação em http://localhost:8000/docs)<br/>"
                   "python3 -m uvicorn api.main:app --port 8000<br/><br/>"
                   "# terminal 2: painel (http://localhost:8501)<br/>"
                   "python3 -m streamlit run dashboard/app.py<br/><br/>"
                   "# verificações opcionais<br/>"
                   "python3 training/train_models.py          # retreina, cerca de 1 min<br/>"
                   "python3 -m tests.test_kernel_equivalencia<br/>"
                   "python3 scripts/benchmark.py --n 30       # com a interface no ar", code))
S.append(P("Os modelos treinados já estão disponíveis em <font name='Mono' size='10'>produto/models/</font>. "
           "O histórico completo de alterações está em <font name='Mono' size='10'>CHANGELOG.md</font> e as "
           "evidências brutas em <font name='Mono' size='10'>docs/evidencias/</font>."))

doc.multiBuild(S)
print("ok")

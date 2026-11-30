"""
Dashboard / Digital Twin visual — FORZY (Sprint 3, revisado na Sprint 4).

Consome a API de predição (api/main.py) e exibe o estado do motor
industrial em tempo quase real: leituras dos sensores, alertas de
anomalia, risco de manutenção e histórico da sessão.

Rodar (com a API já no ar):
    python3 -m streamlit run dashboard/app.py
"""

import time
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

# set_page_config precisa ser a primeira chamada Streamlit do script.
# Na v3.0.0 ele vinha depois de st.sidebar e o dashboard quebrava ao abrir.
st.set_page_config(page_title="Digital Twin — FORZY", page_icon="⚙️", layout="wide")

API_URL = st.sidebar.text_input("URL da API", "http://localhost:8000")
st.title("⚙️ Digital Twin FORZY — Monitoramento de Motor Industrial")
st.caption("Inferência híbrida clássico/QML integrada ao gêmeo digital do ativo.")

if "historico" not in st.session_state:
    st.session_state.historico = []

# --------------------------------------------------------------------- #
# Barra lateral — leitura de sensores (simulação manual ou aleatória)
# --------------------------------------------------------------------- #
st.sidebar.header("Leitura de sensores")
ativo_id = st.sidebar.text_input("ID do ativo", "MOTOR-FORZY-014")
modelo = st.sidebar.radio("Motor de inferência", ["classico", "quantico"], horizontal=True,
                           help="clássico = SVM/RF (rápido) · quântico = QSVC/VQC no simulador Qiskit (mais lento, ilustra o roadmap)")

preset = st.sidebar.selectbox("Cenário de exemplo", ["Normal", "Anomalia / sobrecarga", "Degradação gradual", "Manual"])

presets = {
    "Normal": dict(tensao_V=220.0, corrente_A=15.0, temperatura_C=65.0, rotacao_RPM=1750.0, vibracao_mms=1.5),
    "Anomalia / sobrecarga": dict(tensao_V=195.0, corrente_A=28.0, temperatura_C=105.0, rotacao_RPM=1600.0, vibracao_mms=4.5),
    "Degradação gradual": dict(tensao_V=208.0, corrente_A=20.0, temperatura_C=90.0, rotacao_RPM=1700.0, vibracao_mms=3.0),
}

if preset != "Manual":
    valores = presets[preset]
else:
    valores = dict(
        tensao_V=st.sidebar.number_input("Tensão (V)", value=220.0),
        corrente_A=st.sidebar.number_input("Corrente (A)", value=15.0),
        temperatura_C=st.sidebar.number_input("Temperatura (°C)", value=65.0),
        rotacao_RPM=st.sidebar.number_input("Rotação (RPM)", value=1750.0),
        vibracao_mms=st.sidebar.number_input("Vibração (mm/s)", value=1.5),
    )

if preset != "Manual":
    st.sidebar.write(pd.DataFrame([valores]))

consultar = st.sidebar.button("🔍 Consultar diagnóstico", type="primary", use_container_width=True)

# --------------------------------------------------------------------- #
# Corpo principal
# --------------------------------------------------------------------- #
if consultar:
    payload = {"ativo_id": ativo_id, "modelo": modelo, **valores}
    try:
        t0 = time.time()
        resp = requests.post(f"{API_URL}/predict", json=payload, timeout=30)
        resp.raise_for_status()
        diag = resp.json()
        st.session_state.historico.append({
            "hora": datetime.now().strftime("%H:%M:%S"),
            "ativo": ativo_id,
            "modelo": modelo,
            "anomalia": diag["anomalia"]["classe"],
            "manutencao": diag["manutencao"]["classe"],
            "confianca_anomalia": diag["anomalia"]["confianca"],
            "confianca_manutencao": diag["manutencao"]["confianca"],
            "latencia_ms": diag["latencia_total_ms"],
        })
    except requests.exceptions.RequestException as e:
        st.error(f"Não foi possível falar com a API em {API_URL}: {e}")
        diag = None
else:
    diag = None

col1, col2, col3 = st.columns(3)

if diag:
    anom = diag["anomalia"]
    manu = diag["manutencao"]

    cor_anom = "🟢" if anom["classe"] == "normal" else "🔴"
    cor_manu = {"normal": "🟢", "alerta": "🟡", "critico": "🔴"}[manu["classe"]]

    col1.metric("Status de anomalia", f"{cor_anom} {anom['classe'].upper()}", f"{anom['confianca']:.0%} confiança")
    col2.metric("Risco de manutenção", f"{cor_manu} {manu['classe'].upper()}", f"{manu['confianca']:.0%} confiança")
    col3.metric("Latência do diagnóstico", f"{diag['latencia_total_ms']:.1f} ms", diag["anomalia"]["modelo_usado"])

    if anom["modelo_usado"] == "quantico":
        st.info("ℹ️ Modo quântico: o diagnóstico de anomalia (QSVC) acompanha o clássico de perto, "
                "mas o risco de manutenção (VQC) ainda é experimental (acurácia de validação 0,60 contra "
                "0,95 do Random Forest). Confirme alertas de manutenção com o modo clássico.")

    if anom["classe"] != "normal" or manu["classe"] in ("alerta", "critico"):
        st.warning(f"⚠️ Ativo **{ativo_id}** requer atenção — anomalia: **{anom['classe']}**, "
                   f"manutenção: **{manu['classe']}** (modelo: {anom['modelo_usado']}).")
    else:
        st.success(f"✅ Ativo **{ativo_id}** operando dentro dos parâmetros normais.")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Probabilidades — Anomalia")
        st.bar_chart(pd.Series(anom["probabilidades"]))
    with c2:
        st.subheader("Probabilidades — Manutenção")
        st.bar_chart(pd.Series(manu["probabilidades"]))

    with st.expander("Leitura de sensores enviada"):
        st.json(diag["leitura"])
else:
    st.info("Escolha um cenário de sensores na barra lateral e clique em **Consultar diagnóstico**.")

st.divider()
st.subheader("📜 Histórico da sessão")
if st.session_state.historico:
    hist_df = pd.DataFrame(st.session_state.historico)
    st.dataframe(hist_df, use_container_width=True, hide_index=True)
    if st.button("Limpar histórico"):
        st.session_state.historico = []
        st.rerun()
else:
    st.caption("Nenhuma consulta realizada ainda nesta sessão.")

st.divider()
try:
    info = requests.get(f"{API_URL}/models", timeout=5).json()
    with st.expander(f"ℹ️ Métricas dos modelos em produção (API v{info.get('versao', '?')})"):
        st.json(info["metrics"])
except requests.exceptions.RequestException:
    st.caption("Não foi possível obter as métricas dos modelos (API fora do ar?).")

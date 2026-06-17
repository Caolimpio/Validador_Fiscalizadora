"""
Validador de Relatorios Operacionais ARTESP - Via Appia Concessoes
RAC17 (Acidentes) e ANI (Animais).

- Os dados originais do upload NAO sao alterados.
- As linhas com inconsistencia sao pintadas de amarelo.
- E adicionada UMA coluna "OBS" no FINAL com a descricao da correcao necessaria.
"""
import pandas as pd
import streamlit as st

from utils.styles import load_css, header, metric_card
from utils.excel_writer import gerar_excel_pintando_original, gerar_excel_dataframe
from utils.mes_referencia import identificar_mes_referencia
from utils.loader import carregar
from validators import (detectar_tipo_relatorio, validar_rac17,
                        gerar_email_rac17, validar_ani, gerar_email_ani)

st.set_page_config(page_title="Validador ARTESP | Via Appia", page_icon="\U0001F6E3\uFE0F", layout="wide")

load_css()
header("Validador de Relatorios Operacionais ARTESP",
       "Via Appia Concessoes - linhas com erro em amarelo e coluna OBS ao final com a correcao necessaria")

st.sidebar.markdown("### Como usar")
st.sidebar.write(
    "1. Faca upload do relatorio (Acidentes ou Animais)\n"
    "2. O sistema identifica o tipo automaticamente\n"
    "3. Veja o resumo das inconsistencias\n"
    "4. Baixe a planilha (linhas em amarelo + coluna OBS no final)\n"
    "5. Copie o modelo de e-mail"
)

arquivo = st.file_uploader("Selecione o relatorio operacional", type=["xlsx", "xls"])
if arquivo is None:
    st.info("Aguardando o upload de um arquivo para iniciar a validacao.")
    st.stop()

try:
    df, formato, meta = carregar(arquivo)
except Exception as e:
    st.error(f"Nao foi possivel ler o arquivo: {e}")
    st.stop()

tipo = detectar_tipo_relatorio(df, formato)
mes_ref = identificar_mes_referencia(df)

ca, cb = st.columns(2)
ca.markdown(f'<span class="badge">Tipo detectado: {tipo}</span>', unsafe_allow_html=True)
cb.markdown(f'<span class="badge">Mes de referencia: {mes_ref}</span>', unsafe_allow_html=True)

if tipo == "DESCONHECIDO":
    st.warning("Tipo nao identificado automaticamente. Selecione abaixo.")
    tipo = st.selectbox("Tipo de relatorio", ["RAC17", "ANI"])

st.divider()

if tipo == "RAC17":
    linhas_erro, detalhes = validar_rac17(df)
    email = gerar_email_rac17(mes_ref); nome = "RAC17_validado.xlsx"
else:
    linhas_erro, detalhes = validar_ani(df)
    email = gerar_email_ani(mes_ref); nome = "ANI_validado.xlsx"

total = sum(len(v) for v in detalhes.values())

c1, c2, c3 = st.columns(3)
with c1: metric_card("Linhas analisadas", len(df))
with c2: metric_card("Linhas com inconsistencia", len(linhas_erro))
with c3: metric_card("Total de inconsistencias", total)

st.divider()
st.subheader("Resumo das inconsistencias")
if detalhes:
    linhas_tab = [{"Linha (Excel)": i + meta["data_row_offset"],
                   "OBS": " | ".join(detalhes[i])} for i in sorted(detalhes)]
    st.dataframe(pd.DataFrame(linhas_tab), use_container_width=True, height=320)
else:
    st.success("Nenhuma inconsistencia encontrada nos criterios configurados.")

st.divider()
st.subheader("Pre-visualizacao (linhas com erro em amarelo)")

prev = df.copy()
prev["OBS"] = [" | ".join(detalhes.get(i, [])) for i in prev.index]

def _hl(row):
    cor = "background-color:#FFF7CC" if row.name in linhas_erro else ""
    return [cor] * len(row)

st.dataframe(prev.style.apply(_hl, axis=1), use_container_width=True, height=420)

st.divider()
cdl, cem = st.columns([1, 2])
with cdl:
    st.subheader("Download")
    if meta.get("nativo_xlsx"):
        excel_bytes = gerar_excel_pintando_original(
            meta["conteudo"], detalhes, meta["data_row_offset"], meta["sheet_index"])
    else:
        excel_bytes = gerar_excel_dataframe(df, detalhes, sheet_name=tipo)
    st.download_button("Baixar planilha (amarelo + coluna OBS)",
                       data=excel_bytes, file_name=nome,
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
with cem:
    st.subheader("Modelo de e-mail para o CCO")
    st.markdown(f'<div class="email-box">{email}</div>', unsafe_allow_html=True)
    st.text_area("Copiar e-mail", value=email, height=220, label_visibility="collapsed")

"""Carregamento do CSS e componentes visuais com as cores da empresa."""
import os
import streamlit as st

VERDE = "#1b5d5d"
LARANJA = "#ff5400"
BRANCO = "#ffffff"

def load_css() -> None:
    css_path = os.path.join(os.path.dirname(__file__), "..", "assets", "style.css")
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="app-header"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )

def metric_card(label: str, value) -> None:
    st.markdown(
        f'<div class="metric-card"><div class="v">{value}</div>'
        f'<div class="l">{label}</div></div>',
        unsafe_allow_html=True,
    )

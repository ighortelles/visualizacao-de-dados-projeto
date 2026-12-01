"""Ponto de entrada do painel do Projeto Pescar.

Execute na raiz do repositório:
    uv run streamlit run app/streamlit_app.py
"""

from pathlib import Path

import streamlit as st
from componentes import marca_final
from painel import renderizar_painel
from sobre import renderizar_sobre

APP_DIR = Path(__file__).resolve().parent
ASSETS_DIR = APP_DIR / "assets"

st.set_page_config(
    page_title="Projeto Pescar | Dashboard",
    page_icon=str(ASSETS_DIR / "icone_pescar.png"),
    layout="wide",
)

st.html(
    """
    <style>
    .stApp {
        --painel-margem: clamp(1rem, 4vw, 5rem);
    }
    [data-testid="stMainBlockContainer"] {
        max-width: none;
        padding: 0 var(--painel-margem) 3rem;
    }
    [data-testid="stHeader"] {
        background-color: var(--secondary-background-color, #f1f5f9);
    }
    [data-testid="stMetricDelta"] {
        background: none;
        padding: 0;
        color: var(--text-color, #0b0b0b);
        opacity: 0.6;
    }
    .st-key-cabecalho {
        background-color: var(--secondary-background-color, #f1f5f9);
        box-shadow: 0 0 0 100vmax var(--secondary-background-color, #f1f5f9);
        clip-path: inset(0 -100vmax);
        border-radius: 0;
        padding: 5rem 0 2rem;
        margin-bottom: 1rem;
    }
    </style>
    """
)
with st.container(key="cabecalho"):
    st.image(str(ASSETS_DIR / "logo_pescar_horizontal.png"), width=220)
    st.title("Projeto Pescar - Painel de Inscrições")
    st.caption(
        "Inscrições de 2025 e 2026 em 29 unidades do RS · Fontes: planilhas de inscritos, "
        "Controle de Turma (NIGE) e endereços das unidades"
    )

aba_painel, aba_sobre = st.tabs(
    ["Painel de inscrições", "Sobre o projeto e os dados"]
)
with aba_painel:
    renderizar_painel()
with aba_sobre:
    renderizar_sobre()
    marca_final()

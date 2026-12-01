"""Ponto de entrada do painel do Projeto Pescar.

Execute na raiz do repositório:
    uv run streamlit run app/streamlit_app.py
"""

from pathlib import Path

import streamlit as st
from atualizacao import renderizar_atualizacao
from componentes import em_lista, marca_final, nome_recorte
from dados import carregar_dados
from envio import aviso_de_envio, renderizar_envio
from filtros import renderizar_filtros
from painel import renderizar_painel
from sobre import renderizar_sobre

from analise.vulnerabilidade import estados_das_unidades

APP_DIR = Path(__file__).resolve().parent
ASSETS_DIR = APP_DIR / "assets"

st.set_page_config(
    page_title="Projeto Pescar | Dashboard",
    page_icon=str(ASSETS_DIR / "icone_pescar.png"),
    layout="wide",
    initial_sidebar_state="expanded",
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
inscritos = carregar_dados()[0]
anos, unidades = renderizar_filtros(inscritos)
anos_disponiveis = sorted(inscritos["ano"].dropna().unique())
with st.container(key="cabecalho"):
    st.image(str(ASSETS_DIR / "logo_pescar_horizontal.png"), width=220)
    st.title("Projeto Pescar - Painel de Inscrições")
    st.caption(
        f"Inscrições de {em_lista(anos_disponiveis)} em {inscritos['unidade'].nunique()} "
        f"unidades ({nome_recorte(estados_das_unidades(inscritos))}) · Fontes: planilhas de "
        "inscritos, Controle de Turma (NIGE) e endereços das unidades"
    )

aviso_de_envio()
aba_painel, aba_sobre = st.tabs(
    ["Painel de inscrições", "Sobre o projeto e os dados"]
)
with aba_painel:
    renderizar_painel(anos, unidades)
with aba_sobre:
    renderizar_sobre()
    marca_final()
renderizar_envio()
renderizar_atualizacao()

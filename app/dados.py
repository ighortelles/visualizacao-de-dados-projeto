"""Carga dos dados processados usados pelo painel."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analise.atratividade import atratividade_por_unidade  # noqa: E402
from analise.permanencia import com_estado  # noqa: E402
from utils.paths import (  # noqa: E402
    CONTROLE_TURMA_PROCESSADO_PATH,
    INSCRITOS_UNIFICADOS_PATH,
    PROCESSED_DATA_DIR,
    REGISTRO_DD_PROCESSADO_PATH,
)

DISTANCIAS_PATH = PROCESSED_DATA_DIR / "distancias_inscritos.csv"


@st.cache_data
def carregar_dados() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    inscritos = pd.read_csv(INSCRITOS_UNIFICADOS_PATH, low_memory=False)
    inscritos["ano"] = inscritos["ano_inscricao"].astype(str)
    distancias = pd.read_csv(DISTANCIAS_PATH, low_memory=False)
    distancias["ano"] = distancias["ano_inscricao"].astype(str)
    turmas = pd.read_csv(CONTROLE_TURMA_PROCESSADO_PATH).iloc[1:]
    return inscritos, distancias, atratividade_por_unidade(distancias, turmas)


@st.cache_data
def carregar_permanencia() -> pd.DataFrame:
    registros = pd.read_csv(REGISTRO_DD_PROCESSADO_PATH)
    turmas = pd.read_csv(CONTROLE_TURMA_PROCESSADO_PATH).iloc[1:]
    return com_estado(registros, turmas)

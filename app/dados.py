"""Carga dos dados do painel: a base processada, com as planilhas enviadas na sessão por cima."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analise.atratividade import atratividade_por_unidade  # noqa: E402
from analise.permanencia import com_estado  # noqa: E402
from utils.paths import (  # noqa: E402
    CONTROLE_TURMA_PROCESSADO_PATH,
    DISTANCIAS_INSCRITOS_PATH,
    ENDERECOS_PROCESSADOS_PATH,
    INSCRITOS_UNIFICADOS_PATH,
    REGISTRO_DD_PROCESSADO_PATH,
)


@st.cache_data
def carregar_base() -> dict[str, pd.DataFrame]:
    return {
        "inscritos": pd.read_csv(INSCRITOS_UNIFICADOS_PATH, low_memory=False),
        "distancias": pd.read_csv(DISTANCIAS_INSCRITOS_PATH, low_memory=False),
        "controle_turma": pd.read_csv(CONTROLE_TURMA_PROCESSADO_PATH),
        "registro_dd": pd.read_csv(REGISTRO_DD_PROCESSADO_PATH),
        "enderecos": pd.read_csv(ENDERECOS_PROCESSADOS_PATH),
    }


def versao_dos_dados() -> str:
    return st.session_state.get("envio_versao", "base")


def tabelas() -> dict[str, pd.DataFrame]:
    return {**carregar_base(), **st.session_state.get("envio", {})}


@st.cache_data
def preparar(
    versao: str, _inscritos: pd.DataFrame, _distancias: pd.DataFrame, _controle: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    inscritos = _inscritos.assign(ano=_inscritos["ano_inscricao"].astype(str))
    distancias = _distancias.assign(ano=_distancias["ano_inscricao"].astype(str))
    return inscritos, distancias, atratividade_por_unidade(distancias, _controle.iloc[1:])


def carregar_dados() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    atuais = tabelas()
    return preparar(
        versao_dos_dados(), atuais["inscritos"], atuais["distancias"], atuais["controle_turma"]
    )


def carregar_turmas() -> pd.DataFrame:
    return tabelas()["controle_turma"].iloc[1:]


@st.cache_data
def preparar_permanencia(
    versao: str, _registros: pd.DataFrame, _controle: pd.DataFrame
) -> pd.DataFrame:
    return com_estado(_registros, _controle.iloc[1:])


def carregar_permanencia() -> pd.DataFrame:
    atuais = tabelas()
    return preparar_permanencia(
        versao_dos_dados(), atuais["registro_dd"], atuais["controle_turma"]
    )

"""Presença do Pescar e renda dos candidatos frente à vulnerabilidade dos municípios."""

import re

import pandas as pd

from .atratividade import chave

MEIO_SALARIO_MINIMO = {2025: 759.0, 2026: 810.5}
MUNICIPIO_CORRIGIDO = {"TUPACIRETA": "TUPANCIRETA"}


def chave_municipio(nome: object) -> str:
    """Normaliza um nome de município: maiúsculas, sem acentos nem pontuação."""
    texto = re.sub(r"[^A-Z0-9]+", " ", chave(nome)).strip()
    return MUNICIPIO_CORRIGIDO.get(texto, texto)


def com_concentracao(municipios: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta a chave de junção e as famílias no Bolsa Família por 100 domicílios."""
    return municipios.assign(
        chave=municipios["municipio"].map(chave_municipio),
        familias_por_100_domicilios=municipios["familias_pbf"]
        / municipios["domicilios_2022"] * 100,
    )


def presenca_por_municipio(municipios: pd.DataFrame, turmas: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta as vagas e turmas do Pescar a cada município.

    ``municipios`` deve vir de ``com_concentracao`` e ``turmas`` sem a primeira
    linha agregada do Controle de Turma.
    """
    vagas = (
        turmas.assign(chave=turmas["municipio"].map(chave_municipio))
        .groupby(["chave", "uf"])
        .agg(vagas=("numero_vagas", "sum"), turmas=("numero_vagas", "size"))
        .reset_index()
    )
    resultado = municipios.merge(vagas, on=["chave", "uf"], how="left")
    resultado[["vagas", "turmas"]] = resultado[["vagas", "turmas"]].fillna(0).astype(int)
    return resultado


def renda_candidatos_por_municipio(
    inscritos: pd.DataFrame, municipios: pd.DataFrame, minimo: int = 30
) -> pd.DataFrame:
    """Renda per capita dos candidatos por município de residência.

    Conta só candidatos com renda informada e mantém os municípios com pelo
    menos ``minimo`` deles. ``pct_ate_meio_sm`` usa o critério de renda do
    CadÚnico: ½ salário mínimo por pessoa, no valor do ano da inscrição.
    """
    renda = inscritos.dropna(subset=["renda_familiar_per_capita"])
    limite = renda["ano_inscricao"].map(MEIO_SALARIO_MINIMO)
    renda = renda.assign(
        chave=renda["cidade"].map(chave_municipio),
        ate_meio_sm=renda["renda_familiar_per_capita"] <= limite,
    )
    grupos = (
        renda.groupby(["chave", "uf"])
        .agg(
            candidatos=("ate_meio_sm", "size"),
            pct_ate_meio_sm=("ate_meio_sm", "mean"),
            renda_mediana=("renda_familiar_per_capita", "median"),
        )
        .reset_index()
    )
    grupos["pct_ate_meio_sm"] *= 100
    return municipios.merge(grupos[grupos["candidatos"] >= minimo], on=["chave", "uf"])

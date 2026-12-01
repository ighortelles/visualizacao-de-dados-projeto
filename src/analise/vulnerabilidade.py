"""Presença do Pescar e renda dos candidatos frente à vulnerabilidade dos municípios."""

import re

import numpy as np
import pandas as pd

from .atratividade import chave

MEIO_SALARIO_MINIMO = {2025: 759.0, 2026: 810.5}
MUNICIPIO_CORRIGIDO = {"TUPACIRETA": "TUPANCIRETA"}


def meio_salario_minimo(ano: int) -> float:
    """½ salário mínimo do ano; para anos sem valor cadastrado, usa o último conhecido."""
    return MEIO_SALARIO_MINIMO.get(ano, MEIO_SALARIO_MINIMO[max(MEIO_SALARIO_MINIMO)])


def chave_municipio(nome: object) -> str:
    """Normaliza um nome de município: maiúsculas, sem acentos nem pontuação."""
    texto = re.sub(r"[^A-Z0-9]+", " ", chave(nome)).strip()
    return MUNICIPIO_CORRIGIDO.get(texto, texto)


def com_concentracao(municipios: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta a chave de junção e as famílias no Bolsa Família por 100 habitantes."""
    return municipios.assign(
        chave=municipios["municipio"].map(chave_municipio),
        familias_por_100_hab=municipios["familias_pbf"]
        / municipios["populacao"] * 100,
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
    limite = renda["ano_inscricao"].map(meio_salario_minimo)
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


def candidatos_com_renda(inscritos: pd.DataFrame, municipios: pd.DataFrame) -> pd.DataFrame:
    """Um candidato por linha, com a renda per capita e o município onde mora.

    Mantém só candidatos com renda informada e município encontrado em
    ``municipios``, que deve vir de ``com_concentracao``.
    """
    renda = inscritos.dropna(subset=["renda_familiar_per_capita"])
    renda = renda.assign(chave=renda["cidade"].map(chave_municipio))
    colunas = ["chave", "uf", "municipio", "familias_por_100_hab"]
    return renda[["chave", "uf", "ano_inscricao", "renda_familiar_per_capita"]].merge(
        municipios[colunas], on=["chave", "uf"]
    )


def faixas_de_vulnerabilidade(
    presenca: pd.DataFrame, faixas: int = 5
) -> tuple[pd.Series, np.ndarray]:
    """Faixa de cada cidade e os limites das faixas.

    As cidades são divididas em ``faixas`` grupos com o mesmo número de cidades,
    da menor para a maior concentração de famílias no Bolsa Família por
    habitante; a faixa 0 é a menos vulnerável.
    """
    return pd.qcut(
        presenca["familias_por_100_hab"], faixas, labels=False, retbins=True,
        duplicates="drop",
    )


def vagas_por_faixa(presenca: pd.DataFrame, faixas: int = 5) -> pd.DataFrame:
    """Famílias no Bolsa Família e vagas do Pescar por faixa de vulnerabilidade.

    ``presenca`` deve vir de ``presenca_por_municipio``; as faixas seguem
    ``faixas_de_vulnerabilidade``.
    """
    faixa, limites = faixas_de_vulnerabilidade(presenca, faixas)
    grupos = (
        presenca.groupby(faixa)
        .agg(
            cidades=("municipio", "size"),
            cidades_com_pescar=("vagas", lambda vagas: int((vagas > 0).sum())),
            familias=("familias_pbf", "sum"),
            vagas=("vagas", "sum"),
        )
        .reset_index(names="faixa")
    )
    grupos["inicio"] = limites[grupos["faixa"].to_numpy()]
    grupos["fim"] = limites[grupos["faixa"].to_numpy() + 1]
    grupos["pct_familias"] = grupos["familias"] / grupos["familias"].sum() * 100
    total_vagas = grupos["vagas"].sum()
    grupos["pct_vagas"] = grupos["vagas"] / total_vagas * 100 if total_vagas else 0.0
    return grupos


def caixas_de_renda(candidatos: pd.DataFrame) -> pd.DataFrame:
    """Quartis e limites dos bigodes da renda per capita por município.

    Os bigodes vão até o valor mais extremo dentro de 1,5 vez a amplitude
    interquartil; ``fora`` conta as respostas além desse limite.
    """
    linhas = []
    for (municipio, uf), grupo in candidatos.groupby(["municipio", "uf"]):
        renda = grupo["renda_familiar_per_capita"]
        q1, mediana, q3 = renda.quantile([0.25, 0.5, 0.75])
        amplitude = q3 - q1
        dentro = renda[renda.between(q1 - 1.5 * amplitude, q3 + 1.5 * amplitude)]
        linhas.append({
            "municipio": municipio,
            "uf": uf,
            "familias_por_100_hab": grupo["familias_por_100_hab"].iloc[0],
            "respostas": len(renda),
            "q1": q1,
            "mediana": mediana,
            "q3": q3,
            "minimo": dentro.min(),
            "maximo": dentro.max(),
            "fora": len(renda) - len(dentro),
        })
    return pd.DataFrame(linhas)


def estado_por_unidade(inscritos: pd.DataFrame) -> pd.Series:
    """Estado de cada unidade, indexado pelo nome da unidade.

    O estado é a UF mais frequente entre os candidatos da unidade, o que ignora
    cadastros isolados com UF errada.
    """
    com_uf = inscritos.dropna(subset=["uf"])
    return com_uf.groupby("unidade")["uf"].agg(lambda ufs: ufs.mode().iloc[0])


def estados_das_unidades(inscritos: pd.DataFrame) -> list[str]:
    """Estados das unidades presentes nos inscritos, em ordem alfabética."""
    return sorted(estado_por_unidade(inscritos).unique())

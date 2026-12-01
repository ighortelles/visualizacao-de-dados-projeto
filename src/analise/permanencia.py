"""Desistências e desligamentos registrados nas turmas (Registro DD)."""

import re

import pandas as pd

from .atratividade import UNIDADE_TURMA, chave

MESES = [
    "JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO",
    "JULHO", "AGOSTO", "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO",
]
SEM_MOTIVO = "Não informado"


def chave_unidade(nome: object) -> str:
    """Nome de unidade em maiúsculas, sem acentos nem pontuação."""
    return re.sub(r"[^A-Z0-9]+", " ", chave(nome)).strip()


def com_estado(registros: pd.DataFrame, turmas: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta ``mes_numero`` e o estado da unidade, vindo do Controle de Turma.

    A unidade do registro casa com a da turma pelo nome igual ou quando um nome
    começa com o outro; sem correspondência, o estado fica vazio.
    """
    estados = (
        turmas.assign(chave=turmas["unidade"].map(chave_unidade))
        .drop_duplicates("chave")
        .set_index("chave")["uf"]
    )
    candidatas = sorted(estados.index, key=len, reverse=True)

    def estado(nome: object) -> object:
        alvo = chave_unidade(nome)
        if alvo in estados.index:
            return estados[alvo]
        for candidata in candidatas:
            if alvo.startswith(candidata) or candidata.startswith(alvo):
                return estados[candidata]
        return pd.NA

    return registros.assign(
        uf=registros["unidade"].map(estado),
        mes_numero=registros["mes"].map({mes: numero for numero, mes in enumerate(MESES, 1)}),
    )


def filtrar_unidades(registros: pd.DataFrame, unidades: list[str]) -> pd.DataFrame:
    """Mantém os registros das unidades de inscritos escolhidas.

    Usa os mesmos prefixos de ``UNIDADE_TURMA`` que ligam inscritos e turmas.
    """
    prefixos = tuple(
        chave_unidade(prefixo)
        for unidade in unidades
        for prefixo in UNIDADE_TURMA.get(chave(unidade), [chave(unidade)])
    )
    return registros[registros["unidade"].map(chave_unidade).str.startswith(prefixos)]


def registros_por_mes(registros: pd.DataFrame, periodo: pd.DataFrame) -> pd.DataFrame:
    """Contagem de registros por ano e mês, com os meses fora de ``periodo`` vazios.

    ``periodo`` é o arquivo completo: os meses entre o primeiro e o último
    registro dele contam como zero quando não têm registros.
    """
    inicio = periodo["ano"].min() * 12 + periodo.loc[
        periodo["ano"] == periodo["ano"].min(), "mes_numero"
    ].min()
    fim = periodo["ano"].max() * 12 + periodo.loc[
        periodo["ano"] == periodo["ano"].max(), "mes_numero"
    ].max()
    contagem = registros.groupby(["ano", "mes_numero"]).size()
    linhas = []
    for ano in sorted(periodo["ano"].unique()):
        for mes in range(1, 13):
            dentro = inicio <= ano * 12 + mes <= fim
            linhas.append({
                "ano": ano,
                "mes_numero": mes,
                "registros": float(contagem.get((ano, mes), 0)) if dentro else float("nan"),
            })
    return pd.DataFrame(linhas)


def motivos(registros: pd.DataFrame) -> pd.DataFrame:
    """Registros por motivo, com os sem motivo como ``SEM_MOTIVO`` no fim."""
    contagem = registros["motivo"].fillna(SEM_MOTIVO).value_counts()
    ordem = [motivo for motivo in contagem.index if motivo != SEM_MOTIVO]
    if SEM_MOTIVO in contagem.index:
        ordem.append(SEM_MOTIVO)
    return contagem.reindex(ordem).rename("registros").rename_axis("motivo").reset_index()

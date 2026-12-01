"""Atratividade (candidatos por vaga), modalidade e distância por unidade e ano."""

import unicodedata

import pandas as pd

# Unidade em inscritos -> prefixos do nome da unidade no Controle de Turma
UNIDADE_TURMA = {
    "CJT ESA": ["COMUNIDADE JURIDICO TRABALHISTA ESA", "CJT ESA"],
    "CJT TRT4": ["COMUNIDADE JURIDICO TRABALHISTA TRT4", "CJT TRT4"],
    "HUB - ASSISTENTE ADMINISTRATIVO": ["HUB PESCAR - ADM"],
    "HUB - SERVICOS DE COMERCIO": ["HUB PESCAR - SCOM"],
    "UNICRED": ["UNICRED", "INSTITUTO UNICRED"],
    "LINCK MAQUINAS": ["LINCK"],
    "MIDEA CARRIER": ["MIDEA"],
}


def chave(texto: object) -> str:
    """Normaliza um nome de unidade: maiúsculas e sem acentos."""
    texto = unicodedata.normalize("NFKD", str(texto).upper())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()


def atratividade_por_unidade(
    distancias: pd.DataFrame, turmas: pd.DataFrame
) -> pd.DataFrame:
    """Uma linha por unidade e ano com vagas, modalidade e distância mediana.

    ``turmas`` deve vir sem a primeira linha agregada do Controle de Turma.
    Combinações sem vagas no Controle de Turma ficam de fora. A distância usa
    só candidatos com bairro geocodificado.
    """
    chaves_turma = turmas["unidade"].map(chave)
    linhas = []
    for (unidade, ano), grupo in distancias.groupby(["unidade", "ano_inscricao"]):
        prefixos = UNIDADE_TURMA.get(chave(unidade), [chave(unidade)])
        turma = turmas[
            chaves_turma.str.startswith(tuple(prefixos))
            & (turmas["ano_letivo"] == ano)
        ]
        if turma["numero_vagas"].sum() == 0:
            continue
        bairro = grupo[grupo["residencia_precisao"] == "bairro"]["distancia_unidade_km"]
        linhas.append({
            "unidade": unidade,
            "ano": str(ano),
            "modalidade": "/".join(sorted(turma["modalidade"].unique())),
            "inscritos": len(grupo),
            "vagas": turma["numero_vagas"].sum(),
            "distancia_mediana_km": bairro.median(),
            "pct_acima_10km": (bairro > 10).mean() * 100,
        })
    resultado = pd.DataFrame(linhas)
    resultado["candidatos_por_vaga"] = resultado["inscritos"] / resultado["vagas"]
    return resultado


def distribuicao_distancias(
    pontos: pd.DataFrame, largura_km: float = 2, limite_km: float = 40
) -> pd.DataFrame:
    """Percentual de candidatos de cada unidade por faixa de distância.

    ``pontos`` traz um candidato por linha, com ``unidade``, ``modalidade`` e
    ``distancia_unidade_km``. O percentual usa o total de candidatos da unidade,
    inclusive os que moram além de ``limite_km``, que ficam fora das faixas.
    """
    totais = pontos.groupby("unidade").agg(
        total=("distancia_unidade_km", "size"),
        mediana_km=("distancia_unidade_km", "median"),
    )
    dentro = pontos[pontos["distancia_unidade_km"] < limite_km]
    faixa = (dentro["distancia_unidade_km"] // largura_km) * largura_km
    contagem = (
        dentro.assign(inicio_km=faixa)
        .groupby(["unidade", "modalidade", "inicio_km"])
        .size()
        .rename("candidatos")
        .reset_index()
        .join(totais, on="unidade")
    )
    contagem["pct"] = contagem["candidatos"] / contagem["total"] * 100
    contagem["centro_km"] = contagem["inicio_km"] + largura_km / 2
    return contagem

"""Análise de baixa renda e presença, integrada aos filtros gerais do painel."""

import pandas as pd
import plotly.express as px
import streamlit as st

from analise.vulnerabilidade import (
    com_concentracao,
    presenca_por_municipio,
    renda_candidatos_por_municipio,
)
from utils.paths import BAIXA_RENDA_MUNICIPIOS_PATH, CONTROLE_TURMA_PROCESSADO_PATH

COR_NEUTRA = "#475569"
COR_UNIDADE = "#E3312D"
COR_SEM_VAGAS = "#b4b8bf"
COR_TEXTO = "#0b0b0b"


@st.cache_data
def carregar_baixa_renda() -> tuple[pd.DataFrame, pd.DataFrame]:
    municipios = com_concentracao(pd.read_csv(BAIXA_RENDA_MUNICIPIOS_PATH))
    return municipios, pd.read_csv(CONTROLE_TURMA_PROCESSADO_PATH).iloc[1:]


def numero(valor: float, casas: int = 0) -> str:
    if pd.isna(valor):
        return "—"
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))



def taxa_baixa_renda(frame: pd.DataFrame) -> float:
    domicilios = frame["domicilios_2022"].sum()
    return frame["familias_pbf"].sum() / domicilios * 100 if domicilios else float("nan")


def renderizar_renda(ins: pd.DataFrame, anos: list[str]) -> None:
    if not BAIXA_RENDA_MUNICIPIOS_PATH.exists():
        st.info("Os dados de baixa renda por município ainda não estão disponíveis nesta instalação.")
        return
    municipios, turmas = carregar_baixa_renda()
    if municipios.empty:
        st.info("A base de baixa renda por município está vazia.")
        return
    mes = str(municipios["mes_referencia"].iloc[0])
    st.subheader("Baixa renda e presença do Pescar")
    st.caption(
        "O Pescar oferece vagas onde se concentram as famílias de baixa renda, "
        "e a renda dos candidatos reflete essa vulnerabilidade?"
    )
    st.caption(
        "A oferta de vagas considera todos os municípios nos anos selecionados. "
        "A renda dos candidatos considera os anos e as unidades dos filtros gerais. "
        "O filtro de estados abaixo afeta apenas a análise de presença nos municípios."
    )
    ufs = st.multiselect(
        "Estados", sorted(municipios["uf"].unique()), placeholder="Todos os estados",
        key="renda_estados",
        help="Vale para o gráfico de municípios; os candidatos seguem os filtros do topo.",
    )
    presenca = presenca_por_municipio(
        municipios, turmas[turmas["ano_letivo"].astype(str).isin(anos)]
    ).dropna(subset=["baixa_renda_por_100_domicilios"])
    if ufs:
        presenca = presenca[presenca["uf"].isin(ufs)]
    presenca = presenca.assign(local=presenca["municipio"] + " (" + presenca["uf"] + ")")
    com_vagas = presenca[presenca["vagas"] > 0]
    renda = renda_candidatos_por_municipio(ins, municipios)
    taxa_geral = taxa_baixa_renda(presenca)
    conjunto = "Estados selecionados" if ufs else "Brasil"
    concentracao = "baixa_renda_por_100_domicilios"
    rotulos = {
        "familias_pbf": "Famílias no Bolsa Família",
        concentracao: "Famílias no Bolsa Família a cada 100 casas",
        "vagas": "Vagas",
        "candidatos": "Candidatos com renda informada",
        "pct_ate_meio_sm": "% de candidatos de baixa renda",
    }

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Cidades com Pescar", numero(len(com_vagas)))
    k2.metric(
        "Bolsa Família nas cidades com Pescar",
        numero(taxa_baixa_renda(com_vagas)) + " a cada 100 casas",
        help="Famílias no Bolsa Família a cada 100 domicílios, nas cidades com vagas do Pescar.",
    )
    k3.metric(
        "Bolsa Família nos estados selecionados" if ufs else "Bolsa Família no Brasil",
        numero(taxa_geral) + " a cada 100 casas",
        help="Famílias no Bolsa Família a cada 100 domicílios, em todas as cidades.",
    )
    k4.metric(
        "Candidatos de baixa renda",
        numero((renda["pct_ate_meio_sm"] * renda["candidatos"]).sum() / renda["candidatos"].sum())
        + "%" if len(renda) else "—",
        help="Renda por pessoa da família de até ½ salário mínimo: R$ 759 em 2025 e "
        "R$ 810,50 em 2026, o limite de baixa renda do CadÚnico.",
    )

    col_presenca, col_renda = st.columns(2)
    with col_presenca:
        fig = px.scatter(
            presenca[presenca["vagas"] == 0], x="familias_pbf", y=concentracao,
            log_x=True, hover_name="local",
            hover_data={"familias_pbf": ":,.0f", concentracao: ":.1f", "local": False},
            color_discrete_sequence=[COR_SEM_VAGAS], opacity=0.5, labels=rotulos,
            render_mode="svg", height=540,
            title="O Pescar está nas cidades mais pobres? (cada ponto = uma cidade)",
        )
        fig.update_traces(name="Cidades sem Pescar", showlegend=True)
        if not com_vagas.empty:
            rotulados = [
                *com_vagas["vagas"].nlargest(2).index,
                com_vagas["familias_pbf"].idxmax(),
                com_vagas[concentracao].idxmax(),
            ]
            destaque = px.scatter(
                com_vagas.assign(
                    rotulo=com_vagas["municipio"].where(com_vagas.index.isin(rotulados), "")
                ),
                x="familias_pbf", y=concentracao, size="vagas", size_max=34,
                text="rotulo", hover_name="local",
                hover_data={
                    "familias_pbf": ":,.0f", concentracao: ":.1f", "vagas": True,
                    "rotulo": False,
                },
                color_discrete_sequence=[COR_UNIDADE], labels=rotulos, render_mode="svg",
            )
            destaque.update_traces(
                name="Cidades com Pescar (tamanho = vagas)", showlegend=True,
                textposition="top center", textfont={"color": COR_TEXTO, "size": 12},
                marker={"sizemin": 5, "opacity": 0.9, "line": {"width": 1.5, "color": "white"}},
            )
            fig.add_traces(destaque.data)
        fig.add_hline(
            y=taxa_geral, line_width=1, line_color="#898781",
            annotation_text=f"{conjunto}: {numero(taxa_geral, 1)}",
            annotation_position="top left",
        )
        fig.update_xaxes(
            title="Número de famílias no Bolsa Família",
            tickvals=[10, 100, 1_000, 10_000, 100_000, 1_000_000],
            ticktext=["10", "100", "1 mil", "10 mil", "100 mil", "1 mi"],
        )
        fig.update_layout(legend={"orientation": "h", "y": -0.18}, separators=",.")
        st.plotly_chart(fig, width="stretch")

    with col_renda:
        if renda.empty:
            st.info("Nenhum município com 30 candidatos com renda informada para esses filtros.")
        else:
            rotulados = [
                *renda["candidatos"].nlargest(6).index,
                renda[concentracao].idxmin(), renda[concentracao].idxmax(),
            ]
            fig = px.scatter(
                renda.assign(rotulo=renda["municipio"].where(renda.index.isin(rotulados), "")),
                x=concentracao, y="pct_ate_meio_sm", size="candidatos", size_max=36,
                text="rotulo", hover_name="municipio",
                hover_data={
                    concentracao: ":.1f", "pct_ate_meio_sm": ":.1f", "candidatos": True,
                    "rotulo": False,
                },
                color_discrete_sequence=[COR_NEUTRA], labels=rotulos, height=540,
                title="Cidade mais pobre, candidatos mais pobres? (tamanho = candidatos)",
            )
            fig.update_traces(
                textposition="top center", textfont={"color": COR_TEXTO, "size": 12},
                marker={"sizemin": 5, "line": {"width": 2, "color": "white"}},
            )
            fig.update_layout(separators=",.")
            st.plotly_chart(fig, width="stretch")

    st.caption(
        f"Famílias de baixa renda: beneficiárias do Bolsa Família em {mes[4:]}/{mes[:4]}, a cada "
        "100 domicílios do "
        "Censo 2022 (passa de 100 onde há mais famílias atendidas do que domicílios "
        "recenseados). Vagas: Controle de Turma, nos anos selecionados. Candidatos: município "
        "onde moram, com 30 ou mais que informaram a renda. Fontes: Portal da Transparência "
        "e IBGE."
    )


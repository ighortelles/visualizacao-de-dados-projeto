"""Análise de vulnerabilidade e presença, integrada aos filtros gerais do painel."""

from html import escape

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from filtros import titulo_filtros_da_aba

from analise.vulnerabilidade import (
    MEIO_SALARIO_MINIMO,
    caixas_de_renda,
    candidatos_com_renda,
    com_concentracao,
    faixas_de_vulnerabilidade,
    presenca_por_municipio,
    renda_candidatos_por_municipio,
    vagas_por_faixa,
)
from utils.paths import CONTROLE_TURMA_PROCESSADO_PATH, VULNERABILIDADE_MUNICIPIOS_PATH

COR_NEUTRA = "#475569"
COR_UNIDADE = "#E3312D"
COR_TEXTO = "#0b0b0b"
COR_PUBLICO = "#2a78d6"
COR_PUBLICO_CLARO = "#9ec5f4"
COR_REFERENCIA = "#898781"
INDICADOR = "familias_por_100_hab"
ROTULO_INDICADOR = "Famílias no Bolsa Família a cada 100 habitantes"
NIVEIS_VULNERABILIDADE = ["Muito baixa", "Baixa", "Média", "Alta", "Muito alta"]
LINK_IQR = "https://pt.wikipedia.org/wiki/Amplitude_interquartil"
LINK_BOLSA_FAMILIA = "https://portaldatransparencia.gov.br/download-de-dados/novo-bolsa-familia"
LINK_POPULACAO = "https://sidra.ibge.gov.br/tabela/4714"
MARCAS_POPULACAO = {
    1_000: "1 mil", 10_000: "10 mil", 100_000: "100 mil", 1_000_000: "1 mi", 10_000_000: "10 mi",
}
ROTULOS = {
    "populacao_2022": "População (Censo 2022)",
    "familias_pbf": "Famílias no Bolsa Família",
    INDICADOR: ROTULO_INDICADOR,
    "vagas": "Vagas",
    "candidatos": "Candidatos com renda informada",
    "pct_ate_meio_sm": "% de candidatos com até ½ salário mínimo por pessoa",
    "renda_familiar_per_capita": "Renda por pessoa da família (R$)",
    "municipio": "Cidade",
}


@st.cache_data
def carregar_vulnerabilidade() -> tuple[pd.DataFrame, pd.DataFrame]:
    municipios = com_concentracao(pd.read_csv(VULNERABILIDADE_MUNICIPIOS_PATH))
    return municipios, pd.read_csv(CONTROLE_TURMA_PROCESSADO_PATH).iloc[1:]


def numero(valor: float, casas: int = 0) -> str:
    if pd.isna(valor):
        return "—"
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def habitantes(valor: float) -> str:
    if pd.isna(valor):
        return "—"
    if valor >= 1_000_000:
        return f"{numero(valor / 1_000_000, 1)} mi"
    return f"{numero(valor / 1_000)} mil"


def por_100_hab(valor: float) -> str:
    return "—" if pd.isna(valor) else f"{numero(valor, 1)} por 100 hab."


def indicador(coluna, rotulo: str, valor: str, unidade: str, ajuda: str | None = None) -> None:
    coluna.metric(
        rotulo, valor, delta=unidade, delta_color="off", delta_arrow="off", help=ajuda,
    )


def indicador_comparado(
    coluna, rotulo: str, valores: list[tuple[str, str, str]], unidade: str, ajuda: str
) -> None:
    partes = "".join(
        f'<div class="par"><div class="sub"><span class="chave" style="background:{cor}"></span>'
        f'{escape(nome)}</div><div class="valor">{escape(valor)}</div></div>'
        for nome, valor, cor in valores
    )
    coluna.html(
        f"""
        <style>
        .indicador-comparado {{ font-family: inherit; color: var(--text-color, #0b0b0b); }}
        .indicador-comparado .rotulo {{ font-size: 0.875rem; margin-bottom: 0.25rem; }}
        .indicador-comparado .pares {{
            display: flex; flex-wrap: nowrap; gap: 1rem; align-items: flex-end;
        }}
        .indicador-comparado .par + .par {{
            border-left: 1px solid rgba(11, 11, 11, 0.15); padding-left: 1rem;
        }}
        .indicador-comparado .sub {{ font-size: 0.8rem; opacity: 0.6; white-space: nowrap; }}
        .indicador-comparado .chave {{
            display: inline-block; width: 0.55rem; height: 0.55rem; border-radius: 50%;
            margin-right: 0.35rem;
        }}
        .indicador-comparado .valor {{
            font-size: clamp(1.5rem, 2.4vw, 2.25rem); line-height: 1.3; white-space: nowrap;
        }}
        .indicador-comparado .unidade {{ font-size: 0.875rem; opacity: 0.6; }}
        </style>
        <div class="indicador-comparado" title="{escape(ajuda)}">
            <div class="rotulo">{escape(rotulo)}</div>
            <div class="pares">{partes}</div>
            <div class="unidade">{escape(unidade)}</div>
        </div>
        """
    )


def taxa_vulnerabilidade(frame: pd.DataFrame) -> float:
    populacao = frame["populacao_2022"].sum()
    return frame["familias_pbf"].sum() / populacao * 100 if populacao else float("nan")


def legenda_origem() -> None:
    st.html(
        f"""
        <div style="display:flex;flex-wrap:wrap;gap:0.4rem 1.5rem;font-size:0.85rem;
                    opacity:0.85;margin:0.25rem 0 0.5rem;">
          <span><span style="display:inline-block;width:0.6rem;height:0.6rem;
                border-radius:50%;background:{COR_UNIDADE};margin-right:0.4rem;"></span>
                <b>Dados do Pescar</b>: vagas, turmas e candidatos inscritos</span>
          <span><span style="display:inline-block;width:0.6rem;height:0.6rem;
                border-radius:50%;background:{COR_PUBLICO};margin-right:0.4rem;"></span>
                <b>Dados públicos</b>: Bolsa Família (Portal da Transparência) e população
                (IBGE), de todas as cidades do Brasil</span>
        </div>
        """
    )


def limpar_destaque() -> None:
    st.session_state["faixas_versao"] = st.session_state.get("faixas_versao", 0) + 1


def grafico_faixas(presenca: pd.DataFrame, conjunto: str) -> int | None:
    faixas = vagas_por_faixa(presenca)
    niveis = (
        NIVEIS_VULNERABILIDADE if len(faixas) == len(NIVEIS_VULNERABILIDADE)
        else [f"{posicao + 1}º grupo" for posicao in faixas["faixa"]]
    )
    faixas["nivel"] = niveis
    faixas["intervalo"] = [
        f"{numero(inicio, 1)} a {numero(fim, 1)}"
        for inicio, fim in zip(faixas["inicio"], faixas["fim"], strict=True)
    ]
    series = {
        "pct_familias": "Famílias no Bolsa Família <b>(dado público)</b>",
        "pct_vagas": "Vagas do Pescar",
    }
    dados = faixas.melt(
        id_vars=["nivel", "intervalo", "cidades", "cidades_com_pescar", "vagas"],
        value_vars=list(series), var_name="serie", value_name="percentual",
    )
    dados["serie"] = dados["serie"].map(series)
    total = "do Brasil" if conjunto == "Brasil" else "dos estados selecionados"
    fig = px.bar(
        dados, x="nivel", y="percentual", color="serie", barmode="group",
        text="percentual",
        color_discrete_map=dict(zip(series.values(), [COR_PUBLICO, COR_UNIDADE], strict=True)),
        category_orders={"nivel": niveis},
        hover_data={
            "intervalo": True, "cidades": True, "cidades_com_pescar": True, "vagas": True,
            "nivel": False, "percentual": ":.1f",
        },
        labels={
            "percentual": f"% do total {total}", "nivel": "Vulnerabilidade", "serie": "",
            "intervalo": ROTULO_INDICADOR, "cidades": "Cidades no grupo",
            "cidades_com_pescar": "Cidades com Pescar", "vagas": "Vagas",
        },
        height=500,
        title="Onde estão as famílias no Bolsa Família e as vagas do Pescar?",
        subtitle="Todas as cidades foram divididas em 5 grupos do mesmo tamanho; as barras "
        "mostram que parte do total está em cada grupo",
    )
    fig.update_traces(
        texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False,
        marker_cornerradius=4,
    )
    fig.update_xaxes(title="Vulnerabilidade da cidade (famílias no Bolsa Família por habitante)")
    chave = f"grafico_faixas_{st.session_state.setdefault('faixas_versao', 0)}"
    anterior = st.session_state.get(chave)
    pontos = anterior.selection.points if anterior else []
    nivel = pontos[0].get("x") if pontos else None
    if nivel in niveis:
        fig.update_traces(selectedpoints=[niveis.index(nivel)])
    fig.update_layout(
        bargap=0.3, bargroupgap=0.08, legend={"orientation": "h", "y": -0.22},
        separators=",.", clickmode="event+select",
    )
    st.plotly_chart(
        fig, width="stretch", key=chave, on_select="rerun", selection_mode="points",
    )
    col_texto, col_botao = st.columns([4, 1], vertical_alignment="center")
    col_texto.caption("Clique em um grupo para destacar as cidades dele no gráfico ao lado.")
    if nivel in niveis:
        col_botao.button("Limpar destaque", on_click=limpar_destaque, width="stretch")
    return niveis.index(nivel) if nivel in niveis else None


def grafico_populacao(
    presenca: pd.DataFrame, com_vagas: pd.DataFrame, taxa_geral: float, conjunto: str,
    faixa_cidade: pd.Series, limites: np.ndarray, escolhida: int | None,
) -> None:
    sem_vagas = presenca[presenca["vagas"] == 0]
    no_grupo = faixa_cidade.reindex(sem_vagas.index) == escolhida
    dicas = {
        "populacao_2022": ":,.0f", "familias_pbf": ":,.0f", INDICADOR: ":.1f", "local": False,
    }
    subtitulo = (
        "Cada ponto é uma cidade. Eixo horizontal em escala logarítmica: cada marca vale "
        "10 vezes a anterior"
    )
    if escolhida is not None:
        nivel = NIVEIS_VULNERABILIDADE[escolhida].lower()
        subtitulo = (
            f"Destaque: cidades de vulnerabilidade {nivel}, de "
            f"{numero(limites[escolhida], 1)} a {numero(limites[escolhida + 1], 1)} famílias "
            "a cada 100 habitantes"
        )
    fig = px.scatter(
        sem_vagas[~no_grupo], x="populacao_2022", y=INDICADOR, log_x=True,
        hover_name="local", hover_data=dicas,
        color_discrete_sequence=[COR_PUBLICO_CLARO],
        opacity=0.12 if escolhida is not None else 0.35, labels=ROTULOS,
        render_mode="svg", height=500,
        title="O Pescar está nas cidades com maior vulnerabilidade social?",
        subtitle=subtitulo,
    )
    fig.update_traces(
        name="Cidades sem Pescar <b>(dado público)</b>", showlegend=True, marker={"size": 5},
    )
    if escolhida is not None:
        grupo = px.scatter(
            sem_vagas[no_grupo], x="populacao_2022", y=INDICADOR, hover_name="local",
            hover_data=dicas, color_discrete_sequence=[COR_PUBLICO], opacity=0.7,
            labels=ROTULOS, render_mode="svg",
        )
        grupo.update_traces(
            name=f"Cidades sem Pescar, vulnerabilidade {nivel}", showlegend=True,
            marker={"size": 6},
        )
        fig.add_traces(grupo.data)
        fig.add_hrect(
            y0=limites[escolhida], y1=limites[escolhida + 1], fillcolor=COR_PUBLICO,
            opacity=0.08, line_width=0, layer="below",
        )
    if not com_vagas.empty:
        rotulados = [
            com_vagas["vagas"].idxmax(),
            com_vagas["populacao_2022"].idxmax(),
            com_vagas[INDICADOR].idxmax(),
        ]
        destaque = px.scatter(
            com_vagas.assign(
                rotulo=com_vagas["municipio"].where(com_vagas.index.isin(rotulados), "")
            ),
            x="populacao_2022", y=INDICADOR, size="vagas", size_max=34,
            text="rotulo", hover_name="local",
            hover_data={
                "populacao_2022": ":,.0f", "familias_pbf": ":,.0f", INDICADOR: ":.1f",
                "vagas": True, "rotulo": False,
            },
            color_discrete_sequence=[COR_UNIDADE], labels=ROTULOS, render_mode="svg",
        )
        opacidade = (
            0.9 if escolhida is None
            else np.where(faixa_cidade.reindex(com_vagas.index) == escolhida, 0.95, 0.2)
        )
        destaque.update_traces(
            name="Cidades com Pescar (tamanho = vagas)", showlegend=True,
            textposition="top center", textfont={"color": COR_TEXTO, "size": 12},
            marker={"sizemin": 5, "opacity": opacidade,
                    "line": {"width": 1.5, "color": "white"}},
        )
        fig.add_traces(destaque.data)
    fig.add_hline(
        y=taxa_geral, line_width=1, line_color=COR_REFERENCIA,
        annotation_text=f"{conjunto}: {por_100_hab(taxa_geral)}",
        annotation_position="top right",
    )
    fig.update_xaxes(
        title="População da cidade (Censo 2022)",
        tickvals=list(MARCAS_POPULACAO), ticktext=list(MARCAS_POPULACAO.values()),
    )
    fig.update_yaxes(title="Famílias no Bolsa Família<br>a cada 100 habitantes")
    fig.update_layout(legend={"orientation": "h", "y": -0.2}, separators=",.")
    st.plotly_chart(fig, width="stretch")


def tabela_cidades(com_vagas: pd.DataFrame) -> None:
    inteiros = ["População (Censo 2022)", "Famílias no Bolsa Família", "Vagas", "Turmas"]
    tabela = com_vagas.sort_values(INDICADOR, ascending=False)[
        ["municipio", "uf", "populacao_2022", "familias_pbf", INDICADOR, "vagas", "turmas"]
    ].rename(columns={**ROTULOS, "uf": "UF", "turmas": "Turmas"})
    estilo = (
        tabela.style
        .format(precision=0, thousands=".", decimal=",", subset=inteiros)
        .format(precision=1, thousands=".", decimal=",", subset=[ROTULO_INDICADOR])
    )
    st.dataframe(estilo, hide_index=True, width="stretch")


def grafico_renda_cidades(renda: pd.DataFrame) -> None:
    rotulados = [
        *renda["candidatos"].nlargest(6).index,
        renda[INDICADOR].idxmin(), renda[INDICADOR].idxmax(),
    ]
    fig = px.scatter(
        renda.assign(rotulo=renda["municipio"].where(renda.index.isin(rotulados), "")),
        x=INDICADOR, y="pct_ate_meio_sm", size="candidatos", size_max=36,
        text="rotulo", hover_name="municipio",
        hover_data={
            INDICADOR: ":.1f", "pct_ate_meio_sm": ":.1f", "candidatos": True,
            "rotulo": False,
        },
        color_discrete_sequence=[COR_NEUTRA], labels=ROTULOS, height=540,
        title="Cidades mais vulneráveis, candidatos mais vulneráveis?",
        subtitle="Tamanho = candidatos com renda informada",
    )
    fig.update_traces(
        name="Cidades (tamanho = candidatos)", showlegend=True,
        textposition="top center", textfont={"color": COR_TEXTO, "size": 12},
        marker={"sizemin": 5, "line": {"width": 2, "color": "white"}},
    )
    if len(renda) >= 3:
        inclinacao, intercepto = np.polyfit(renda[INDICADOR], renda["pct_ate_meio_sm"], 1)
        extremos = np.array([renda[INDICADOR].min(), renda[INDICADOR].max()])
        fig.add_scatter(
            x=extremos, y=inclinacao * extremos + intercepto, mode="lines",
            line={"color": COR_REFERENCIA, "width": 1.5}, hoverinfo="skip",
            name="Tendência das cidades",
        )
    fig.update_xaxes(
        title="Famílias no Bolsa Família a cada 100 habitantes da cidade <b>(dado público)</b>"
    )
    fig.update_yaxes(title="% de candidatos do Pescar com até<br>½ salário mínimo por pessoa")
    fig.update_layout(legend={"orientation": "h", "y": -0.2}, separators=",.")
    st.plotly_chart(fig, width="stretch")
    st.caption(
        "A reta mostra a tendência geral entre as cidades (regressão linear simples). "
        "Ela indica direção, não causa."
    )


def boxplot_renda(candidatos: pd.DataFrame, renda: pd.DataFrame, anos: list[str]) -> None:
    dados = candidatos.merge(renda[["chave", "uf"]], on=["chave", "uf"])
    caixas = caixas_de_renda(dados).sort_values(INDICADOR)
    ano_limite = max(
        (int(ano) for ano in anos if int(ano) in MEIO_SALARIO_MINIMO),
        default=max(MEIO_SALARIO_MINIMO),
    )
    limite = MEIO_SALARIO_MINIMO[ano_limite]
    fig = go.Figure(
        go.Box(
            y=caixas["municipio"], q1=caixas["q1"], median=caixas["mediana"],
            q3=caixas["q3"], lowerfence=caixas["minimo"], upperfence=caixas["maximo"],
            orientation="h", marker_color=COR_NEUTRA, fillcolor="rgba(71, 85, 105, 0.25)",
            line={"width": 1.5}, showlegend=False, name="",
        )
    )
    fig.add_vline(x=limite, line_width=1.5, line_color=COR_UNIDADE)
    fig.add_annotation(
        x=limite, y=1, xref="x", yref="paper", yanchor="bottom", showarrow=False,
        text=f"½ salário mínimo ({ano_limite}): R$ {numero(limite, 2)}",
        font={"color": COR_TEXTO, "size": 12},
    )
    fig.update_xaxes(title=ROTULOS["renda_familiar_per_capita"], rangemode="tozero")
    fig.update_yaxes(
        title="", categoryorder="array", categoryarray=caixas["municipio"].tolist(),
    )
    fig.update_layout(
        height=540, separators=",.",
        title={"text": "Renda por pessoa dos candidatos, por cidade",
               "subtitle": {"text": "Renda informada pelos candidatos do Pescar; cidades da "
                            "mais vulnerável (topo) para a menos vulnerável"}},
    )
    st.plotly_chart(fig, width="stretch")
    st.caption(
        "A linha dentro de cada caixa é a mediana, e a caixa reúne os 50% centrais das "
        "respostas. Os bigodes vão até 1,5 vez a "
        f"[amplitude interquartil (IQR)]({LINK_IQR}); as {numero(caixas['fora'].sum())} "
        "respostas além disso não aparecem, mas entram no cálculo da mediana e da caixa."
    )


def renderizar_presenca(ins: pd.DataFrame, anos: list[str]) -> None:
    if not VULNERABILIDADE_MUNICIPIOS_PATH.exists():
        st.info("Os dados de vulnerabilidade por município ainda não estão disponíveis nesta instalação.")
        return
    municipios, turmas = carregar_vulnerabilidade()
    if municipios.empty:
        st.info("A base de vulnerabilidade por município está vazia.")
        return
    mes = str(municipios["mes_referencia"].iloc[0])
    st.subheader("Vulnerabilidade e presença do Pescar")
    st.caption(
        "O Projeto Pescar está presente e oferecendo vagas nos municípios com maior "
        "concentração de famílias em situação de vulnerabilidade, e a renda dos candidatos "
        "inscritos reflete a vulnerabilidade financeira dessas localidades?"
    )
    legenda_origem()
    titulo_filtros_da_aba()
    ufs = st.sidebar.multiselect(
        "Estados", sorted(municipios["uf"].unique()), placeholder="Todos os estados",
        key="filtro_estados", persist_state="page",
        help="Afeta só a presença nas cidades (indicadores de cidades e Bolsa Família e os "
        "dois primeiros gráficos). A renda dos candidatos segue os filtros gerais de ano e "
        "unidade, e a oferta de vagas considera os anos selecionados.",
    )
    presenca = presenca_por_municipio(
        municipios, turmas[turmas["ano_letivo"].astype(str).isin(anos)]
    ).dropna(subset=[INDICADOR])
    if ufs:
        presenca = presenca[presenca["uf"].isin(ufs)]
    presenca = presenca.assign(local=presenca["municipio"] + " (" + presenca["uf"] + ")")
    com_vagas = presenca[presenca["vagas"] > 0]
    renda = renda_candidatos_por_municipio(ins, municipios)
    taxa_geral = taxa_vulnerabilidade(presenca)
    conjunto = "Estados selecionados" if ufs else "Brasil"

    k1, k2, k3, k4 = st.columns(4)
    indicador(k1, "Cidades com Pescar", numero(len(com_vagas)), "com vagas nos anos selecionados")
    indicador_comparado(
        k2, "Habitantes na cidade típica",
        [
            (conjunto, habitantes(presenca["populacao_2022"].median()), COR_REFERENCIA),
            ("Cidades com Pescar", habitantes(com_vagas["populacao_2022"].median()),
             COR_UNIDADE),
        ],
        "habitantes",
        "Cidade típica é a mediana: metade das cidades tem menos habitantes e metade tem mais.",
    )
    indicador_comparado(
        k3, "Famílias no Bolsa Família",
        [
            (conjunto, numero(taxa_geral, 1), COR_REFERENCIA),
            ("Cidades com Pescar", numero(taxa_vulnerabilidade(com_vagas), 1), COR_UNIDADE),
        ],
        "a cada 100 habitantes",
        "Famílias no Bolsa Família a cada 100 habitantes, somando todas as cidades e somando "
        "só as cidades com vagas do Pescar.",
    )
    indicador(
        k4, "Candidatos com até ½ salário mínimo",
        numero((renda["pct_ate_meio_sm"] * renda["candidatos"]).sum() / renda["candidatos"].sum())
        + "%" if len(renda) else "—",
        "dos candidatos do Pescar",
        "Entre os candidatos que informaram a renda. Renda por pessoa da família de até "
        "½ salário mínimo: R$ 759 em 2025 e R$ 810,50 em 2026, o critério de renda do "
        "CadÚnico.",
    )

    st.divider()
    st.markdown("#### Onde o Pescar oferece vagas")
    faixa_cidade, limites = faixas_de_vulnerabilidade(presenca)
    col_faixas, col_populacao = st.columns(2)
    with col_faixas:
        escolhida = grafico_faixas(presenca, conjunto)
    with col_populacao:
        grafico_populacao(
            presenca, com_vagas, taxa_geral, conjunto, faixa_cidade, limites, escolhida,
        )
    with st.expander("Ver tabela das cidades com Pescar"):
        tabela_cidades(com_vagas)

    st.divider()
    st.markdown("#### A renda dos candidatos reflete a vulnerabilidade da cidade?")
    if renda.empty:
        st.info("Nenhum município com 30 candidatos com renda informada para esses filtros.")
    else:
        col_renda, col_box = st.columns(2)
        with col_renda:
            grafico_renda_cidades(renda)
        with col_box:
            boxplot_renda(candidatos_com_renda(ins, municipios), renda, anos)

    st.caption(
        f"Vulnerabilidade da cidade: famílias beneficiárias do Bolsa Família em "
        f"{mes[4:]}/{mes[:4]}, a cada 100 habitantes do Censo 2022. Vagas: Controle de Turma, "
        "nos anos selecionados. Candidatos: município onde moram, com 30 ou mais que "
        "informaram a renda. Fontes: [Portal da Transparência, Novo Bolsa Família]"
        f"({LINK_BOLSA_FAMILIA}) e [IBGE, Censo 2022, tabela 4714]({LINK_POPULACAO})."
    )

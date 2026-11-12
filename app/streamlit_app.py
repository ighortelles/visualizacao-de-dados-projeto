"""Dashboard das perguntas de negócio do Projeto Pescar.

Execute a partir da raiz do repositório:
    uv run streamlit run app/streamlit_app.py
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analise.atratividade import atratividade_por_unidade  # noqa: E402
from analise.vulnerabilidade import (  # noqa: E402
    com_concentracao,
    presenca_por_municipio,
    renda_candidatos_por_municipio,
)
from preprocess import NAO_INFORMADO  # noqa: E402
from utils.paths import (  # noqa: E402
    BAIXA_RENDA_MUNICIPIOS_PATH,
    CONTROLE_TURMA_PROCESSADO_PATH,
    INSCRITOS_UNIFICADOS_PATH,
    PROCESSED_DATA_DIR,
)

DISTANCIAS_PATH = PROCESSED_DATA_DIR / "distancias_inscritos.csv"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOGO_PATH = ASSETS_DIR / "logo_pescar_horizontal.png"
ICONE_PATH = ASSETS_DIR / "icone_pescar.png"

# Cores fixas por entidade (paleta validada para daltonismo).
CORES_ANO = {"2025": "#1f6fb5", "2026": "#d95f0a"}
CORES_MODALIDADE = {"APRENDIZ": "#6250d6", "SOCIAL": "#1baf7a"}
COR_NEUTRA = "#475569"
COR_UNIDADE = "#E3312D"
COR_SEM_VAGAS = "#b4b8bf"
COR_TEXTO = "#0b0b0b"
AUSENTES = {NAO_INFORMADO, "Não declarada"}

VARIAVEIS_CATEGORICAS = {
    "Sexo": "sexo",
    "Raça/cor": "raca",
    "Escolaridade": "escolaridade",
    "Turno escolar": "turno_escolar",
    "Tipo de moradia": "tipo_moradia",
    "Estuda atualmente": "estuda_atualmente",
    "Já trabalhou com carteira ou estágio": "trabalho_formal",
    "Fez curso profissionalizante": "curso_profissionalizante",
    "Como conheceu o Pescar": "canal_conhecimento",
}
METRICAS_UNIDADE = {
    "Renda per capita mediana (R$)": "renda_per_capita_mediana",
    "% feminino": "pct_feminino",
    "% brancos": "pct_branca",
    "Idade mediana": "idade_mediana",
    "Inscritos": "inscritos",
}

st.set_page_config(page_title="Projeto Pescar | Inscritos", page_icon=str(ICONE_PATH), layout="wide")


@st.cache_data
def carregar_dados() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    inscritos = pd.read_csv(INSCRITOS_UNIFICADOS_PATH, low_memory=False)
    inscritos["ano"] = inscritos["ano_inscricao"].astype(str)
    distancias = pd.read_csv(DISTANCIAS_PATH, low_memory=False)
    distancias["ano"] = distancias["ano_inscricao"].astype(str)
    turmas = pd.read_csv(CONTROLE_TURMA_PROCESSADO_PATH).iloc[1:]  # 1ª linha é total
    return inscritos, distancias, atratividade_por_unidade(distancias, turmas)


@st.cache_data
def carregar_baixa_renda() -> tuple[pd.DataFrame, pd.DataFrame]:
    municipios = com_concentracao(pd.read_csv(BAIXA_RENDA_MUNICIPIOS_PATH))
    return municipios, pd.read_csv(CONTROLE_TURMA_PROCESSADO_PATH).iloc[1:]


def numero(valor: float, casas: int = 0) -> str:
    if pd.isna(valor):
        return "—"
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def preenchido(serie: pd.Series) -> pd.Series:
    return serie.notna() & ~serie.isin(AUSENTES)


def mediana_formatada(serie: pd.Series, formato: str) -> str:
    valor = serie.median()
    return "—" if pd.isna(valor) else formato.format(valor).replace(",", ".")


inscritos, distancias, unidade_ano = carregar_dados()

# ---------------------------------------------------------------- Cabeçalho
col_logo, col_titulo = st.columns([1, 4], vertical_alignment="center")
col_logo.image(str(LOGO_PATH), width=220)
col_titulo.title("Quem se inscreve no Projeto Pescar?")
col_titulo.caption(
    "Inscrições de 2025 e 2026 em 29 unidades do RS · Fontes: planilhas de inscritos, "
    "Controle de Turma (NIGE) e endereços das unidades"
)

# ---------------------------------------------------------------- Filtros
col_ano, col_unidade = st.columns([1, 3])
anos = col_ano.multiselect("Ano", ["2025", "2026"], default=["2025", "2026"])
unidades = col_unidade.multiselect(
    "Unidades", sorted(inscritos["unidade"].unique()), placeholder="Todas as unidades"
)
if not anos:
    st.warning("Selecione pelo menos um ano.")
    st.stop()


def filtrar(frame: pd.DataFrame) -> pd.DataFrame:
    filtro = frame["ano"].isin(anos)
    if unidades:
        filtro &= frame["unidade"].isin(unidades)
    return frame[filtro]


ins = filtrar(inscritos)
dist = filtrar(distancias)
ua = filtrar(unidade_ano)
if ins.empty:
    st.warning("Nenhum inscrito para os filtros selecionados.")
    st.stop()

aba_perfil, aba_distancia, aba_renda, aba_sobre = st.tabs(
    [
        "Perfil dos inscritos",
        "Distância e atratividade",
        "Baixa renda e presença",
        "Sobre os dados",
    ]
)

# ---------------------------------------------------------------- Pergunta 1
with aba_perfil:
    st.subheader(
        "Qual é o perfil predominante dos inscritos e como ele varia entre anos e unidades?"
    )
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Inscritos", f"{len(ins):,}".replace(",", "."))
    k2.metric("Unidades", ins["unidade"].nunique())
    k3.metric("Mulheres", f"{(ins['sexo'] == 'Feminino').mean():.0%}")
    k4.metric("Idade mediana", mediana_formatada(ins["idade_cadastro"], "{:.0f} anos"))
    k5.metric(
        "Renda per capita",
        mediana_formatada(ins["renda_familiar_per_capita"], "R$ {:,.0f}"),
        help="Mediana da renda familiar mensal dividida pelo número de moradores.",
    )

    col_esq, col_dir = st.columns(2)
    with col_esq:
        rotulo = st.selectbox("Característica", list(VARIAVEIS_CATEGORICAS))
        coluna = VARIAVEIS_CATEGORICAS[rotulo]
        validos = ins[preenchido(ins[coluna])]
        ordem = validos[coluna].value_counts().index[:8].tolist()
        dados = (
            validos[validos[coluna].isin(ordem)]
            .groupby("ano")[coluna].value_counts()
            .div(validos.groupby("ano").size(), level="ano")
            .mul(100).rename("percentual").reset_index()
        )
        fig = px.bar(
            dados, x="percentual", y=coluna, color="ano", barmode="group",
            orientation="h", text="percentual", color_discrete_map=CORES_ANO,
            category_orders={coluna: ordem, "ano": ["2025", "2026"]},
            labels={"percentual": "% dos que responderam", coluna: "", "ano": "Ano"},
            title=f"{rotulo} — respondido por {len(validos) / len(ins):.0%}",
        )
        fig.update_traces(
            texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False,
            marker_cornerradius=4,
        )
        fig.update_layout(
            height=max(420, 180 + 55 * len(ordem)), bargap=0.25, legend={"orientation": "h", "y": -0.2},
        )
        st.plotly_chart(fig, width="stretch")

    with col_dir:
        fig = px.box(
            ins.dropna(subset=["renda_familiar_per_capita"]),
            x="ano", y="renda_familiar_per_capita", color="ano", points=False,
            color_discrete_map=CORES_ANO, category_orders={"ano": ["2025", "2026"]},
            labels={"renda_familiar_per_capita": "Renda per capita (R$)", "ano": "Ano"},
            title=(
                "Renda per capita — respondida por "
                f"{ins['renda_familiar_per_capita'].notna().mean():.0%}"
            ),
        )
        fig.update_yaxes(range=[0, 3000])
        fig.update_layout(showlegend=False, height=max(420, 180 + 55 * len(ordem)))
        st.plotly_chart(fig, width="stretch")

    st.markdown("#### Comparação entre unidades")
    metrica_rotulo = st.selectbox("Métrica", list(METRICAS_UNIDADE))
    metrica = METRICAS_UNIDADE[metrica_rotulo]
    perfil_unidade = ins.groupby("unidade").agg(
        inscritos=("sexo", "size"),
        pct_feminino=("sexo", lambda s: (s == "Feminino").mean() * 100),
        pct_branca=("raca", lambda s: (s == "Branca").mean() * 100),
        idade_mediana=("idade_cadastro", "median"),
        renda_per_capita_mediana=("renda_familiar_per_capita", "median"),
    ).round(1).reset_index().sort_values(metrica)
    fig = px.bar(
        perfil_unidade, x=metrica, y="unidade", orientation="h", text=metrica,
        color_discrete_sequence=[COR_NEUTRA], hover_data=["inscritos"],
        labels={metrica: metrica_rotulo, "unidade": ""},
    )
    fig.update_traces(
        texttemplate="%{text:.0f}", textposition="outside", cliponaxis=False,
        marker_cornerradius=4,
    )
    fig.update_layout(height=120 + 24 * len(perfil_unidade), bargap=0.2, margin={"r": 60})
    st.plotly_chart(fig, width="stretch")
    with st.expander("Ver tabela por unidade"):
        st.dataframe(perfil_unidade, hide_index=True, width="stretch")

# ---------------------------------------------------------------- Pergunta 2
def mostrar_distancia() -> None:
    st.subheader(
        "Os candidatos vão mais longe por unidades mais concorridas ou com benefício?"
    )
    modalidades = st.segmented_control(
        "Modalidade", list(CORES_MODALIDADE), default=list(CORES_MODALIDADE),
        selection_mode="multi",
        help="APRENDIZ: contrato remunerado. SOCIAL: sem remuneração.",
    )
    ua_mod = ua[ua["modalidade"].isin(modalidades or [])]
    pontos = dist[dist["residencia_precisao"] == "bairro"].merge(
        ua_mod[["unidade", "ano", "modalidade"]], on=["unidade", "ano"]
    )
    if pontos.empty:
        st.info("Sem candidatos com vagas no Controle de Turma para esses filtros.")
        return

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Distância mediana", f"{pontos['distancia_unidade_km'].median():.1f} km")
    k2.metric("Moram a mais de 10 km", f"{(pontos['distancia_unidade_km'] > 10).mean():.0%}")
    k3.metric("Candidatos por vaga (mediana)", f"{ua_mod['candidatos_por_vaga'].median():.1f}")
    correlacao = (
        ua_mod["candidatos_por_vaga"].corr(ua_mod["distancia_mediana_km"], method="spearman")
        if len(ua_mod) >= 5 else float("nan")
    )
    k4.metric(
        "Correlação concorrência × distância",
        "—" if pd.isna(correlacao) else f"{correlacao:.2f}",
        help="Spearman entre candidatos/vaga e distância mediana (mínimo de 5 unidades-ano). "
        "0 = sem relação, 1 = relação perfeita.",
    )

    col_mapa, col_disp = st.columns(2)
    with col_mapa:
        bairros = (
            pontos.groupby(["bairro", "cidade", "residencia_lat", "residencia_lon"])
            .size().rename("candidatos").reset_index()
        )
        fig = px.scatter_map(
            bairros, lat="residencia_lat", lon="residencia_lon", size="candidatos",
            size_max=22, hover_name="bairro",
            hover_data={"cidade": True, "candidatos": True,
                        "residencia_lat": False, "residencia_lon": False},
            color_discrete_sequence=[CORES_ANO["2025"]], opacity=0.5,
            center={"lat": bairros["residencia_lat"].median(),
                    "lon": bairros["residencia_lon"].median()},
            zoom=8, map_style="carto-positron", height=520,
            title="Onde moram os candidatos (bolha = bairro)",
        )
        fig.data[0].name = "Candidatos por bairro"
        fig.data[0].showlegend = True
        unidades_mapa = pontos.drop_duplicates("unidade")
        fig.add_scattermap(
            lat=unidades_mapa["unidade_lat"], lon=unidades_mapa["unidade_lon"],
            mode="markers", marker={"size": 12, "color": COR_UNIDADE},
            text=unidades_mapa["unidade"], hoverinfo="text", name="Unidade",
        )
        fig.update_layout(
            coloraxis_showscale=False, legend={"orientation": "h", "y": -0.05},
            margin={"l": 0, "r": 0, "b": 0},
        )
        st.plotly_chart(fig, width="stretch")

    with col_disp:
        fig = px.scatter(
            ua_mod, x="distancia_mediana_km", y="candidatos_por_vaga", color="modalidade",
            size="inscritos", size_max=28, hover_name="unidade",
            hover_data={"ano": True, "vagas": True, "inscritos": True,
                        "distancia_mediana_km": ":.1f", "candidatos_por_vaga": ":.1f"},
            color_discrete_map=CORES_MODALIDADE, height=520,
            labels={
                "distancia_mediana_km": "Distância mediana até a unidade (km)",
                "candidatos_por_vaga": "Candidatos por vaga",
                "modalidade": "Modalidade",
            },
            title="Concorrência × distância (cada ponto = unidade em um ano)",
        )
        fig.update_traces(marker={"line": {"width": 2, "color": "white"}})
        fig.update_layout(legend={"orientation": "h", "y": -0.15})
        st.plotly_chart(fig, width="stretch")

    col_hist, col_box = st.columns(2)
    with col_hist:
        fig = px.histogram(
            pontos[pontos["distancia_unidade_km"] <= 50], x="distancia_unidade_km", nbins=50,
            color_discrete_sequence=[COR_NEUTRA],
            labels={"distancia_unidade_km": "Distância até a unidade (km)"},
            title="Distância casa → unidade (até 50 km)",
        )
        fig.update_layout(yaxis_title="Candidatos", bargap=0.05)
        st.plotly_chart(fig, width="stretch")
    with col_box:
        fig = px.box(
            pontos, x="modalidade", y="distancia_unidade_km", color="modalidade",
            points=False, color_discrete_map=CORES_MODALIDADE,
            labels={"distancia_unidade_km": "Distância (km)", "modalidade": "Modalidade"},
            title="Distância por modalidade (eixo limitado a 40 km)",
        )
        fig.update_yaxes(range=[0, 40])
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, width="stretch")

    with st.expander("Ver tabela por unidade e ano"):
        st.dataframe(
            ua_mod.sort_values("candidatos_por_vaga", ascending=False).round(1),
            hide_index=True, width="stretch",
        )
    st.caption(
        "Distância em linha reta entre o centro do bairro do candidato e o endereço da unidade "
        "(OpenStreetMap/Nominatim). Yara, Hub e Instituto Horizonte usam o centro da cidade. "
        "O endereço da Sulgás (Canoas) diverge do município da turma (Porto Alegre)."
    )

with aba_distancia:
    mostrar_distancia()


# ---------------------------------------------------------------- Pergunta 3
def taxa_baixa_renda(frame: pd.DataFrame) -> float:
    domicilios = frame["domicilios_2022"].sum()
    return frame["familias_pbf"].sum() / domicilios * 100 if domicilios else float("nan")


def mostrar_baixa_renda() -> None:
    municipios, turmas = carregar_baixa_renda()
    mes = str(municipios["mes_referencia"].iloc[0])
    st.subheader(
        "O Pescar oferece vagas onde se concentram as famílias de baixa renda, "
        "e a renda dos candidatos reflete essa vulnerabilidade?"
    )
    ufs = st.multiselect(
        "Estados", sorted(municipios["uf"].unique()), placeholder="Todos os estados",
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


with aba_renda:
    mostrar_baixa_renda()

# ---------------------------------------------------------------- Sobre
with aba_sobre:
    st.markdown(
        """
**Perguntas de negócio**
1. Qual é o perfil social, demográfico, escolar e profissional predominante entre os inscritos e
   como ele varia entre 2025 e 2026 e entre unidades, considerando a cobertura de cada variável?
2. Os candidatos aceitam se deslocar mais longe por unidades mais concorridas ou que oferecem
   benefício (modalidade Aprendiz, remunerada)?
3. O Projeto Pescar está presente e oferecendo vagas nos municípios com maior concentração de
   famílias de baixa renda, e a renda dos candidatos reflete a vulnerabilidade dessas localidades?

**Limitações**
- 99% dos inscritos são de unidades do RS.
- Cerca de 18% dos inscritos não respondeu ao questionário socioeconômico; percentuais são
  calculados sobre quem respondeu.
- Os dados são de **candidatos**, não de alunos matriculados. Não há como ligar um candidato à sua
  matrícula ou conclusão.
- Vagas e modalidade vêm do Controle de Turma; unidades-ano sem turma correspondente ficam fora da
  análise de distância.
- A baixa renda por município vem do Bolsa Família (Portal da Transparência), cujas famílias saem
  do CadÚnico com renda per capita de até R$ 218, dividida pelos domicílios do Censo 2022 (IBGE).
- A renda dos candidatos é autodeclarada na inscrição; a dos municípios vem de registros
  administrativos. A comparação mostra tendência, não equivalência entre as duas medidas.
"""
    )
    st.markdown("**Cobertura de cada variável (% preenchido)**")
    cobertura = (
        pd.DataFrame({r: preenchido(ins[c]) for r, c in VARIAVEIS_CATEGORICAS.items()})
        .assign(**{"Renda per capita": ins["renda_familiar_per_capita"].notna()})
        .groupby(ins["ano"]).mean().mul(100).round(1).T
    )
    st.dataframe(cobertura, width="stretch")

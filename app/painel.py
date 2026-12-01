"""Dashboard das perguntas de negócio do Projeto Pescar.

Execute a partir da raiz do repositório:
    uv run streamlit run app/streamlit_app.py
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from componentes import COR_UNIDADE, legenda_origem, marca_final

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dados import carregar_dados, carregar_permanencia  # noqa: E402
from filtros import titulo_filtros_da_aba  # noqa: E402
from presenca import renderizar_presenca  # noqa: E402

from analise.atratividade import distribuicao_distancias  # noqa: E402
from analise.permanencia import (  # noqa: E402
    MESES,
    SEM_MOTIVO,
    filtrar_unidades,
    motivos,
    registros_por_mes,
)
from analise.vulnerabilidade import estados_das_unidades  # noqa: E402
from preprocess import NAO_INFORMADO  # noqa: E402

# Cores fixas por entidade (paleta validada para daltonismo).
CORES_ANO = {"2025": "#1f6fb5", "2026": "#d95f0a"}
CORES_ANOS_NOVOS = ["#b3367f", "#3d8b37", "#8c6d1f", "#5b6bbf"]
CORES_MODALIDADE = {"APRENDIZ": "#6250d6", "SOCIAL": "#1baf7a"}
COR_NEUTRA = "#475569"
LINK_OPENSTREETMAP = "https://www.openstreetmap.org/copyright"
LINK_NOMINATIM = "https://nominatim.org/"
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


def preenchido(serie: pd.Series) -> pd.Series:
    return serie.notna() & ~serie.isin(AUSENTES)


def decimal(valor: float, casas: int = 1) -> str:
    return "—" if pd.isna(valor) else f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def mediana_formatada(serie: pd.Series, formato: str) -> str:
    valor = serie.median()
    return "—" if pd.isna(valor) else formato.format(valor).replace(",", ".")


def renderizar_painel(anos: list[str], unidades: list[str]) -> None:
    inscritos, distancias, unidade_ano = carregar_dados()

    def filtrar(frame: pd.DataFrame) -> pd.DataFrame:
        filtro = frame["ano"].isin(anos)
        if unidades:
            filtro &= frame["unidade"].isin(unidades)
        return frame[filtro]


    novos = sorted(set(inscritos["ano"]) - set(CORES_ANO))
    cores_ano = {
        **CORES_ANO,
        **{ano: CORES_ANOS_NOVOS[i % len(CORES_ANOS_NOVOS)] for i, ano in enumerate(novos)},
    }
    ins = filtrar(inscritos)
    dist = filtrar(distancias)
    ua = filtrar(unidade_ano)
    if ins.empty:
        st.warning("Nenhum inscrito para os filtros selecionados.")
        marca_final()
        return

    aba_perfil, aba_distancia, aba_renda = st.tabs(
        ["Perfil dos inscritos", "Distância, atratividade e permanência",
         "Vulnerabilidade e presença"],
        key="aba", bind="query-params",
    )

    # ---------------------------------------------------------------- Pergunta 1
    def mostrar_perfil() -> None:
        st.subheader("Visão geral dos inscritos")
        st.caption(
            "Os indicadores consideram os anos e as unidades selecionados na barra lateral."
        )
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Inscritos", f"{len(ins):,}".replace(",", "."))
        k2.metric("Unidades", ins["unidade"].nunique())
        sexo_valido = ins.loc[preenchido(ins["sexo"]), "sexo"]
        k3.metric(
            "Mulheres entre respondentes",
            "—" if sexo_valido.empty else f"{(sexo_valido == 'Feminino').mean():.0%}",
            help="Percentual entre os inscritos que informaram sexo.",
        )
        k4.metric("Idade mediana", mediana_formatada(ins["idade_cadastro"], "{:.0f} anos"))
        k5.metric(
            "Renda per capita mediana",
            mediana_formatada(ins["renda_familiar_per_capita"], "R$ {:,.0f}"),
            help="Mediana da renda familiar mensal dividida pelo número de moradores, "
            "considerando apenas respostas válidas.",
        )

        st.divider()
        st.subheader("Características dos inscritos")
        rotulo = st.selectbox(
            "Característica", list(VARIAVEIS_CATEGORICAS), key="perfil_caracteristica"
        )
        coluna = VARIAVEIS_CATEGORICAS[rotulo]
        validos = ins[preenchido(ins[coluna])]
        ordem = validos[coluna].value_counts().index[:8].tolist()
        if validos.empty:
            st.info("Não há respostas válidas para esta característica no recorte selecionado.")
        else:
            dados = (
                validos[validos[coluna].isin(ordem)]
                .groupby("ano")[coluna].value_counts()
                .div(validos.groupby("ano").size(), level="ano")
                .mul(100).rename("percentual").reset_index()
            )
            fig = px.bar(
                dados, x="percentual", y=coluna, color="ano", barmode="group",
                orientation="h", text="percentual", color_discrete_map=cores_ano,
                category_orders={coluna: ordem, "ano": sorted(anos)},
                labels={"percentual": "% dos que responderam", coluna: "", "ano": "Ano"},
                title=f"{rotulo} por ano",
            )
            fig.update_traces(
                texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False,
                marker_cornerradius=4,
                hovertemplate="%{y}: %{x:.1f}%<extra>%{fullData.name}</extra>",
            )
            fig.update_layout(
                height=max(350, 150 + 55 * len(ordem)), bargap=0.25,
                legend={"orientation": "h", "y": -0.2}, separators=",.",
                margin={"r": 60},
            )
            st.plotly_chart(fig, width="stretch")
        st.caption(
            f"Respondido por {len(validos) / len(ins):.0%} dos inscritos deste recorte "
            f"({len(validos):,} de {len(ins):,}). Os percentuais de cada ano consideram "
            "apenas suas respostas válidas.".replace(",", ".")
        )
        if validos[coluna].nunique() > 8:
            st.caption("Exibidas as oito categorias mais frequentes do recorte.")

        st.divider()
        st.subheader("Distribuição de renda")
        renda = ins.dropna(subset=["renda_familiar_per_capita"])
        if renda.empty:
            st.info("Não há respostas válidas de renda no recorte selecionado.")
        else:
            fig = px.box(
                renda, x="ano", y="renda_familiar_per_capita", color="ano", points=False,
                color_discrete_map=cores_ano, category_orders={"ano": sorted(anos)},
                labels={"renda_familiar_per_capita": "Renda per capita (R$)", "ano": "Ano"},
                title="Renda per capita por ano",
            )
            fig.update_yaxes(range=[0, 3000])
            fig.update_layout(showlegend=False, height=400, separators=",.")
            st.plotly_chart(fig, width="stretch")
            st.caption(
                "A linha dentro da caixa indica a mediana; a caixa reúne os 50% centrais "
                "dos valores. O eixo exibe de R$ 0 a R$ 3.000. "
                f"Respostas acima desse limite: {(renda['renda_familiar_per_capita'] > 3000).sum()}. "
                "Todas as respostas válidas entram no cálculo."
            )
        st.caption(
            f"Renda informada por {len(renda) / len(ins):.0%} dos inscritos deste recorte "
            f"({len(renda):,} de {len(ins):,}).".replace(",", ".")
        )

        st.divider()
        st.subheader("Comparação entre unidades")
        col_indicador, col_comparacao, col_ordem = st.columns([2, 2, 2])
        metrica_rotulo = col_indicador.selectbox(
            "Indicador", list(METRICAS_UNIDADE), key="perfil_indicador"
        )
        comparacao = col_comparacao.selectbox(
            "Comparação", ["Consolidado do período", "Por ano"], key="perfil_comparacao"
        )
        ordenacao = col_ordem.selectbox(
            "Ordenação", ["Maior para menor", "Menor para maior"], key="perfil_ordenacao"
        )
        por_ano = comparacao == "Por ano"
        metrica = METRICAS_UNIDADE[metrica_rotulo]
        grupos = ["unidade", "ano"] if por_ano else ["unidade"]

        def percentual_respostas(serie: pd.Series, categoria: str) -> float:
            respostas = serie[preenchido(serie)]
            return (respostas == categoria).mean() * 100

        perfil_unidade = ins.groupby(grupos).agg(
            inscritos=("sexo", "size"),
            pct_feminino=("sexo", lambda s: percentual_respostas(s, "Feminino")),
            pct_branca=("raca", lambda s: percentual_respostas(s, "Branca")),
            idade_mediana=("idade_cadastro", "median"),
            renda_per_capita_mediana=("renda_familiar_per_capita", "median"),
            respostas_sexo=("sexo", lambda s: preenchido(s).sum()),
            respostas_raca=("raca", lambda s: preenchido(s).sum()),
            respostas_idade=("idade_cadastro", "count"),
            respostas_renda=("renda_familiar_per_capita", "count"),
        ).reset_index()
        ordem_unidades = (
            perfil_unidade.groupby("unidade")[metrica].mean()
            .sort_values(ascending=ordenacao == "Menor para maior", na_position="last")
            .index.tolist()
        )
        base_metrica = {
            "pct_feminino": "respostas_sexo", "pct_branca": "respostas_raca",
            "idade_mediana": "respostas_idade",
            "renda_per_capita_mediana": "respostas_renda", "inscritos": "inscritos",
        }[metrica]
        rotulos_tabela = {
            "unidade": "Unidade", "ano": "Ano", "inscritos": "Inscritos",
            "pct_feminino": "Mulheres (%)", "pct_branca": "Brancos (%)",
            "idade_mediana": "Idade mediana (anos)",
            "renda_per_capita_mediana": "Renda per capita mediana (R$)",
            "respostas_sexo": "Respostas de sexo", "respostas_raca": "Respostas de raça/cor",
            "respostas_idade": "Respostas de idade", "respostas_renda": "Respostas de renda",
        }
        dados_grafico = perfil_unidade.dropna(subset=[metrica])
        if dados_grafico.empty:
            st.info("Não há respostas válidas para este indicador no recorte selecionado.")
        else:
            fig = px.bar(
                dados_grafico, x=metrica, y="unidade", orientation="h", text=metrica,
                color="ano" if por_ano else None, barmode="group",
                color_discrete_map=cores_ano, color_discrete_sequence=[COR_NEUTRA],
                category_orders={"unidade": ordem_unidades, "ano": sorted(anos)},
                hover_data=list(dict.fromkeys(["inscritos", base_metrica])),
                labels={**rotulos_tabela, metrica: metrica_rotulo, "unidade": ""},
                title=f"{metrica_rotulo} por unidade",
            )
            formato = (
                "R$ %{text:,.0f}" if metrica == "renda_per_capita_mediana"
                else "%{text:.1f}%" if metrica.startswith("pct_")
                else "%{text:.1f} anos" if metrica == "idade_mediana"
                else "%{text:,.0f}"
            )
            fig.update_traces(
                texttemplate=formato, textposition="outside", cliponaxis=False,
                marker_cornerradius=4,
            )
            fig.update_layout(
                height=max(350, 150 + (48 if por_ano else 28) * len(ordem_unidades)),
                bargap=0.2, margin={"r": 100}, separators=",.",
                legend={"orientation": "h", "y": -0.1},
            )
            st.plotly_chart(fig, width="stretch")
        st.caption(
            "Percentuais calculados entre respostas válidas de cada característica. "
            "Passe o cursor sobre as barras para consultar a base de respostas e os inscritos. "
            "Unidades sem respostas válidas para o indicador aparecem apenas na tabela."
        )
        if por_ano:
            st.caption(
                "Cada cor representa um ano. A ordenação considera a média dos valores "
                "anuais disponíveis de cada unidade."
            )
        else:
            st.caption("O consolidado reúne as inscrições de todos os anos selecionados.")
        with st.expander("Ver tabela por unidade e ano" if por_ano else "Ver tabela por unidade"):
            tabela = perfil_unidade.assign(
                unidade=pd.Categorical(perfil_unidade["unidade"], categories=ordem_unidades, ordered=True)
            ).sort_values(grupos).round(1).rename(columns=rotulos_tabela)
            st.dataframe(tabela, hide_index=True, width="stretch")

        marca_final()

    # ---------------------------------------------------------------- Pergunta 2
    def mostrar_distancia() -> None:
        st.subheader(
            "Os candidatos vão mais longe por unidades mais concorridas ou com benefício?"
        )
        legenda_origem(
            "bairro e cidade informados na inscrição, endereço das unidades e vagas do "
            "Controle de Turma",
            "localização dos bairros e das unidades, obtida no "
            f'<a href="{LINK_OPENSTREETMAP}" target="_blank">OpenStreetMap</a> e usada no '
            "mapa e no cálculo da distância em linha reta",
        )
        titulo_filtros_da_aba()
        modalidades = st.sidebar.segmented_control(
            "Modalidade", list(CORES_MODALIDADE), default=list(CORES_MODALIDADE),
            selection_mode="multi", key="filtro_modalidade", persist_state="page",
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
        k1.metric("Distância mediana", f"{decimal(pontos['distancia_unidade_km'].median())} km")
        k2.metric("Moram a mais de 10 km", f"{(pontos['distancia_unidade_km'] > 10).mean():.0%}")
        k3.metric("Candidatos por vaga (mediana)", decimal(ua_mod["candidatos_por_vaga"].median()))
        correlacao = (
            ua_mod["candidatos_por_vaga"].corr(ua_mod["distancia_mediana_km"], method="spearman")
            if len(ua_mod) >= 5 else float("nan")
        )
        k4.metric(
            "Correlação concorrência × distância",
            decimal(correlacao, 2),
            help="Spearman entre candidatos/vaga e distância mediana (mínimo de 5 unidades-ano). "
            "0 = sem relação, 1 = relação perfeita. Correlação não indica causa.",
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
            fig.update_layout(legend={"orientation": "h", "y": -0.15}, separators=",.")
            st.plotly_chart(fig, width="stretch")
            st.caption(
                "Tamanho = inscritos. A correlação ao lado resume a relação entre os eixos e "
                "não indica causa."
            )

        st.markdown("#### Quão longe moram os candidatos de cada unidade?")
        fig = px.box(
            pontos, x="distancia_unidade_km", y="modalidade", color="modalidade",
            orientation="h", points="outliers", color_discrete_map=CORES_MODALIDADE,
            category_orders={"modalidade": list(CORES_MODALIDADE)},
            labels={"distancia_unidade_km": "Distância até a unidade (km)", "modalidade": ""},
            height=260, title="Distância por modalidade, todas as unidades",
        )
        fig.update_traces(marker={"opacity": 0}, hoveron="boxes")
        fig.update_xaxes(range=[0, 40])
        fig.update_layout(showlegend=False, separators=",.")
        st.plotly_chart(fig, width="stretch")

        distribuicao = distribuicao_distancias(pontos)
        medianas = distribuicao.drop_duplicates("unidade").sort_values(
            "mediana_km", ascending=False
        )
        rotulos_painel = {
            unidade: f"{unidade} · {decimal(mediana)} km"
            for unidade, mediana in zip(medianas["unidade"], medianas["mediana_km"], strict=True)
        }
        distribuicao["painel"] = distribuicao["unidade"].map(rotulos_painel)
        colunas = 5
        linhas = -(-len(rotulos_painel) // colunas)
        fig = px.bar(
            distribuicao, x="centro_km", y="pct", color="modalidade",
            facet_col="painel", facet_col_wrap=colunas, facet_row_spacing=0.35 / max(linhas, 1),
            category_orders={"painel": list(rotulos_painel.values()),
                             "modalidade": list(CORES_MODALIDADE)},
            color_discrete_map=CORES_MODALIDADE,
            hover_data={"inicio_km": True, "candidatos": True, "pct": ":.1f",
                        "centro_km": False, "painel": False},
            labels={"centro_km": "km", "pct": "% dos candidatos", "modalidade": "Modalidade",
                    "inicio_km": "A partir de (km)", "candidatos": "Candidatos"},
            height=160 + 175 * linhas,
            title="Distância casa → unidade, uma unidade por painel",
            subtitle="Unidades da que atrai de mais longe para a que atrai de mais perto; "
            "o número no título é a distância mediana. Barras de 2 em 2 km, até 40 km",
        )
        fig.for_each_annotation(lambda anotacao: anotacao.update(
            text=anotacao.text.split("=", 1)[-1], font={"size": 11},
        ))
        fig.update_traces(marker_line_width=0)
        fig.update_xaxes(range=[0, 40], dtick=10, title="")
        topo = distribuicao.groupby(["unidade", "centro_km"])["pct"].sum().max()
        fig.update_yaxes(title="", ticksuffix="%", range=[0, topo * 1.08])
        fig.update_layout(
            bargap=0.05, separators=",.",
            legend={"orientation": "h", "yanchor": "top", "y": -0.3 / linhas, "x": 0},
        )
        st.plotly_chart(fig, width="stretch")
        alem = (pontos["distancia_unidade_km"] >= 40).sum()
        st.caption(
            "Cada painel mostra que parte dos candidatos da unidade mora em cada faixa de "
            "distância; os eixos são iguais em todos os painéis para permitir comparar. "
            f"{alem} candidatos moram a 40 km ou mais e ficam fora das barras."
        )

        with st.expander("Ver tabela por unidade e ano"):
            st.dataframe(
                ua_mod.sort_values("candidatos_por_vaga", ascending=False).round(1),
                hide_index=True, width="stretch",
            )
        st.caption(
            "Distância em linha reta entre o centro do bairro do candidato e o endereço da unidade "
            f"([OpenStreetMap]({LINK_OPENSTREETMAP}), via [Nominatim]({LINK_NOMINATIM})). "
            "Yara, Hub e Instituto Horizonte usam o centro da cidade. "
            "O endereço da Sulgás (Canoas) diverge do município da turma (Porto Alegre)."
        )

    def mostrar_permanencia() -> None:
        st.divider()
        st.markdown(
            "#### Permanência nas turmas: quando ocorrem as desistências e os desligamentos?"
        )
        st.caption(
            "Informação complementar à pergunta da aba: além de atrair candidatos, as turmas "
            "mantêm os jovens até o fim? Fonte: Registro DD da Fundação."
        )
        registros = carregar_permanencia()
        do_periodo = registros[registros["ano"].astype(str).isin(anos)]
        recorte = do_periodo[do_periodo["uf"].isin(estados_das_unidades(ins))]
        if unidades:
            recorte = filtrar_unidades(recorte, unidades)
        if recorte.empty:
            st.info("Nenhum registro de desistência ou desligamento para esses filtros.")
            return

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Registros", len(recorte))
        k2.metric("Desistências", int((recorte["desistencia"] > 0).sum()))
        k3.metric("Desligamentos", int((recorte["desligado"] > 0).sum()))
        k4.metric(
            "Motivo informado", f"{recorte['motivo'].notna().mean():.0%}",
            help="Parte dos registros que traz o motivo da saída.",
        )

        grade = registros_por_mes(recorte, do_periodo)
        tabela = grade.pivot(index="ano", columns="mes_numero", values="registros")
        valores = tabela.astype("float").to_numpy()
        textos = [["" if pd.isna(valor) else f"{int(valor)}" for valor in linha] for linha in valores]
        primeiro = do_periodo.sort_values(["ano", "mes_numero"]).iloc[0]
        ultimo = do_periodo.sort_values(["ano", "mes_numero"]).iloc[-1]
        periodo = (
            f"{MESES[int(primeiro['mes_numero']) - 1][:3].lower()}/{primeiro['ano']} a "
            f"{MESES[int(ultimo['mes_numero']) - 1][:3].lower()}/{ultimo['ano']}"
        )
        col_calendario, col_motivos = st.columns([3, 2])
        with col_calendario:
            fig = go.Figure(go.Heatmap(
                z=valores, x=[mes[:3].lower() for mes in MESES],
                y=[str(ano) for ano in tabela.index], text=textos, texttemplate="%{text}",
                colorscale=[[0, "#e8f1fc"], [1, "#104281"]], zmin=0, xgap=3, ygap=3,
                colorbar={"title": {"text": "Registros"}, "thickness": 12},
                hovertemplate="%{x}/%{y}: %{z} registros<extra></extra>",
            ))
            fig.update_yaxes(autorange="reversed", type="category")
            fig.update_layout(
                height=160 + 70 * len(tabela), separators=",.",
                title={"text": "Registros por mês",
                       "subtitle": {"text": f"Em branco: meses fora do período do arquivo ({periodo})"}},
                plot_bgcolor="white",
            )
            st.plotly_chart(fig, width="stretch")
        with col_motivos:
            por_motivo = motivos(recorte)
            fig = px.bar(
                por_motivo, x="registros", y="motivo", orientation="h", text="registros",
                color=por_motivo["motivo"].eq(SEM_MOTIVO).map({True: "sem", False: "com"}),
                color_discrete_map={"com": COR_NEUTRA, "sem": "#b4b8bf"},
                category_orders={"motivo": por_motivo["motivo"].tolist()},
                labels={"registros": "Registros", "motivo": ""},
                height=160 + 70 * len(tabela) + 60, title="Motivos registrados",
            )
            fig.update_traces(textposition="outside", cliponaxis=False, marker_cornerradius=4)
            fig.update_layout(showlegend=False, bargap=0.3, margin={"r": 40})
            st.plotly_chart(fig, width="stretch")
        sem_estado = int(do_periodo["uf"].isna().sum())
        sem_modalidade = registros["modalidade"].isna().mean()
        st.caption(
            "Contagem de registros, não taxa: o arquivo não informa quantos jovens estavam "
            "matriculados em cada mês. O estado da unidade vem do Controle de Turma; "
            f"{sem_estado} registros de unidades sem estado identificado ficam fora. O filtro de "
            f"modalidade não vale aqui, porque {sem_modalidade:.0%} dos registros não a informam."
        )

    if aba_perfil.open:
        with aba_perfil:
            mostrar_perfil()
    if aba_distancia.open:
        with aba_distancia:
            mostrar_distancia()
            mostrar_permanencia()
            marca_final()
    if aba_renda.open:
        with aba_renda:
            renderizar_presenca(ins, anos)
            marca_final()

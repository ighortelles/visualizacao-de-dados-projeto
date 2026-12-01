"""Filtros do painel, na barra lateral."""

import pandas as pd
import streamlit as st
from componentes import em_lista, nome_recorte

from analise.vulnerabilidade import estado_por_unidade


def limpar_filtros() -> None:
    st.session_state["filtro_anos"] = []
    st.session_state["filtro_estados"] = []
    st.session_state["filtro_unidades"] = []


def titulo_filtros_da_aba() -> None:
    st.sidebar.divider()
    st.sidebar.markdown("**Filtros desta aba**")


def renderizar_filtros(inscritos: pd.DataFrame) -> tuple[list[str], list[str]]:
    anos_disponiveis = sorted(inscritos["ano"].dropna().unique().tolist())
    st.session_state.setdefault("filtro_anos", [])
    st.session_state.setdefault("filtro_estados", [])
    st.session_state.setdefault("filtro_unidades", [])
    estado_unidade = estado_por_unidade(inscritos)
    estados_disponiveis = sorted(estado_unidade.unique())
    with st.sidebar:
        st.markdown("**Filtros gerais**")
        anos_selecionados = st.multiselect(
            "Ano", anos_disponiveis, key="filtro_anos", placeholder="Todos os anos",
            help="Sem seleção, inclui todos os anos disponíveis.",
        )
        anos = anos_selecionados or anos_disponiveis
        estados = []
        if len(estados_disponiveis) > 1:
            estados = st.multiselect(
                "Estado", estados_disponiveis, key="filtro_estados",
                placeholder="Todos os estados",
                help="Estado onde fica cada unidade. Sem seleção, inclui todos.",
            )
        unidades_do_periodo = inscritos.loc[inscritos["ano"].isin(anos), "unidade"].dropna()
        if estados:
            unidades_do_periodo = unidades_do_periodo[
                unidades_do_periodo.map(estado_unidade).isin(estados)
            ]
        unidades_disponiveis = sorted(unidades_do_periodo.unique().tolist())
        selecionadas = st.session_state["filtro_unidades"]
        unidades_validas = [u for u in selecionadas if u in unidades_disponiveis]
        if selecionadas != unidades_validas:
            st.session_state["filtro_unidades"] = unidades_validas
        unidades = st.multiselect(
            "Unidades", unidades_disponiveis, key="filtro_unidades",
            placeholder="Todas as unidades do período",
            help="Sem seleção, inclui todas as unidades dos anos escolhidos. "
            "Ao mudar os anos, seleções indisponíveis são removidas.",
        )
        st.button(
            "Limpar filtros", on_click=limpar_filtros, width="stretch",
            help="Restaura todos os anos, estados e unidades.",
        )
        todos_anos = not anos_selecionados or set(anos) == set(anos_disponiveis)
        resumo_anos = "Todos os anos" if todos_anos else em_lista(sorted(anos))
        todas_unidades = not unidades or set(unidades) == set(unidades_disponiveis)
        resumo_unidades = (
            "Todas as unidades do período" if todas_unidades else ", ".join(unidades)
        )
        resumo_estados = nome_recorte(estados or estados_disponiveis)
        st.caption(f"Seleção atual: {resumo_anos} · {resumo_estados} · {resumo_unidades}")
        if selecionadas != unidades_validas:
            st.caption("Unidades indisponíveis nos anos escolhidos foram removidas da seleção.")
    if unidades or not estados:
        return anos, unidades
    return anos, unidades_disponiveis or ["(nenhuma unidade nos estados escolhidos)"]

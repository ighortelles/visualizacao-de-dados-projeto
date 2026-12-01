"""Filtros do painel, na barra lateral."""

import pandas as pd
import streamlit as st


def limpar_filtros() -> None:
    st.session_state["filtro_anos"] = []
    st.session_state["filtro_unidades"] = []


def titulo_filtros_da_aba() -> None:
    st.sidebar.divider()
    st.sidebar.markdown("**Filtros desta aba**")


def renderizar_filtros(inscritos: pd.DataFrame) -> tuple[list[str], list[str]]:
    anos_disponiveis = sorted(inscritos["ano"].dropna().unique().tolist())
    st.session_state.setdefault("filtro_anos", [])
    st.session_state.setdefault("filtro_unidades", [])
    with st.sidebar:
        st.markdown("**Filtros gerais**")
        anos_selecionados = st.multiselect(
            "Ano", anos_disponiveis, key="filtro_anos", placeholder="Todos os anos",
            help="Sem seleção, inclui todos os anos disponíveis.",
        )
        anos = anos_selecionados or anos_disponiveis
        unidades_disponiveis = sorted(
            inscritos.loc[inscritos["ano"].isin(anos), "unidade"].dropna().unique().tolist()
        )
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
            help="Restaura todos os anos e todas as unidades.",
        )
        todos_anos = not anos_selecionados or set(anos) == set(anos_disponiveis)
        resumo_anos = "Todos os anos" if todos_anos else " e ".join(sorted(anos))
        todas_unidades = not unidades or set(unidades) == set(unidades_disponiveis)
        resumo_unidades = (
            "Todas as unidades do período" if todas_unidades else ", ".join(unidades)
        )
        st.caption(f"Seleção atual: {resumo_anos} · {resumo_unidades}")
        if selecionadas != unidades_validas:
            st.caption("Unidades indisponíveis nos anos escolhidos foram removidas da seleção.")
    return anos, unidades

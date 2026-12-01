"""Elementos visuais compartilhados pelo painel."""

from base64 import b64encode
from pathlib import Path

import streamlit as st

TOTAL_ESTADOS = 27
COR_UNIDADE = "#E3312D"
COR_PUBLICO = "#2a78d6"


def em_lista(itens: list[str]) -> str:
    itens = list(itens)
    return " e ".join([", ".join(itens[:-1]), itens[-1]]) if len(itens) > 1 else "".join(itens)


def nome_recorte(ufs: list[str]) -> str:
    if not ufs or len(ufs) >= TOTAL_ESTADOS:
        return "Brasil"
    if len(ufs) > 3:
        return f"{len(ufs)} estados"
    return em_lista(ufs)


def legenda_origem(pescar: str, publico: str) -> None:
    ponto = "display:inline-block;width:0.6rem;height:0.6rem;border-radius:50%;margin-right:0.4rem;"
    st.html(
        f"""
        <div style="display:flex;flex-wrap:wrap;gap:0.4rem 1.5rem;font-size:0.85rem;
                    opacity:0.85;margin:0.25rem 0 0.5rem;">
          <span><span style="{ponto}background:{COR_UNIDADE};"></span>
                <b>Dados do Pescar</b>: {pescar}</span>
          <span><span style="{ponto}background:{COR_PUBLICO};"></span>
                <b>Dados públicos</b>: {publico}</span>
        </div>
        """
    )


def marca_final() -> None:
    logo = Path(__file__).resolve().parent / "assets" / "logo_pescar_horizontal.png"
    imagem = b64encode(logo.read_bytes()).decode("ascii")
    st.html(
        '<div style="display:flex;justify-content:center;padding:3rem 0 1.5rem;'
        'background-color:var(--secondary-background-color, #f1f5f9);'
        'box-shadow:0 0 0 100vmax var(--secondary-background-color, #f1f5f9);'
        'clip-path:inset(0 -100vmax -100vmax);">'
        f'<img src="data:image/png;base64,{imagem}" alt="Fim do conteúdo — Projeto Pescar" '
        'style="width:150px;max-width:50%;height:auto;opacity:0.2;">'
        '</div>'
    )

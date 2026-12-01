"""Elementos visuais compartilhados pelo painel."""

from base64 import b64encode
from pathlib import Path

import streamlit as st

TOTAL_ESTADOS = 27


def nome_recorte(ufs: list[str]) -> str:
    if not ufs or len(ufs) >= TOTAL_ESTADOS:
        return "Brasil"
    if len(ufs) > 3:
        return f"{len(ufs)} estados"
    return " e ".join([", ".join(ufs[:-1]), ufs[-1]]) if len(ufs) > 1 else ufs[0]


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

"""Operações genéricas de limpeza e exportação de dados tabulares."""

import re
from pathlib import Path

import pandas as pd


def clean_text(value: object) -> object:
    """Remove espaços extras e marcadores de um valor textual."""
    if pd.isna(value):
        return pd.NA
    text = re.sub(r"\s+", " ", str(value)).strip(" |")
    return text or pd.NA


def parse_number(value: object) -> object:
    """Converte números formatados em texto para ``float``."""
    if pd.isna(value):
        return pd.NA
    if isinstance(value, (int, float)):
        return float(value)
    text = re.sub(r"[^0-9,.-]", "", str(value))
    if "," in text and "." in text:
        text = (
            text.replace(".", "").replace(",", ".")
            if text.rfind(",") > text.rfind(".")
            else text.replace(",", "")
        )
    elif "," in text:
        text = text.replace(",", ".")
    elif text.count(".") == 1 and len(text.rsplit(".", 1)[1]) == 3:
        text = text.replace(".", "")
    try:
        return float(text)
    except ValueError:
        return pd.NA


def drop_columns(
    frame: pd.DataFrame, columns_to_drop: list[str]
) -> pd.DataFrame:
    """Remove do DataFrame as colunas informadas que estiverem presentes."""
    existing_columns = [column for column in columns_to_drop if column in frame]
    return frame.drop(columns=existing_columns)


def save_processed_data(frame: pd.DataFrame, output_path: Path | str) -> None:
    """Salva um DataFrame processado como CSV UTF-8, sem deixar arquivo pela metade."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(".tmp")
    frame.to_csv(temporary, index=False, encoding="utf-8")
    temporary.replace(output_path)

"""Leitura, harmonização e validação específicas do dataset de inscritos."""

import re
import unicodedata
from pathlib import Path

import pandas as pd

from .inscritos_constants import (
    BOOLEAN_COLUMNS,
    COLUMNS_TO_DROP,
    HEADER_PREFIXES,
    NUMERIC_COLUMNS,
    QUALITY_RULES,
)
from .pipeline import clean_text, drop_columns, parse_number


def normalize_label(value: object) -> str:
    """Normaliza um valor para comparação, removendo acentos e caixa."""
    if pd.isna(value):
        return ""
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower().strip()


def canonical_column(column: object) -> str | None:
    """Converte um cabeçalho de planilha para o nome canônico de inscritos."""
    key = normalize_label(column)
    if key.startswith(("coluna", "unnamed")):
        return None
    matches = [
        (prefix, target)
        for prefix, target in HEADER_PREFIXES.items()
        if key.startswith(prefix)
    ]
    return max(matches, key=lambda item: len(item[0]))[1] if matches else None


def parse_yes_no(value: object) -> str:
    """Padroniza respostas de inscritos em ``Sim``, ``Não`` ou não informado."""
    text = clean_text(value)
    if pd.isna(text):
        return "Não informado"
    key = normalize_label(text)
    if key.startswith(("nao", "ainda nao", "nunca", "nenhum")):
        return "Não"
    if key.startswith(("sim", "se sim", "ja ")):
        return "Sim"
    return "Não informado"


def source_metadata(path: Path) -> tuple[str, int]:
    """Extrai unidade e ano do nome de um arquivo de inscrições."""
    match = re.match(r"^(.*?)\s+(20\d{2})(?:\s+-\s+\d+)?$", path.stem.strip())
    if not match:
        raise ValueError(f"Nome fora do padrão: {path.name}")
    unit, year = match.groups()
    return re.sub(r"\s+", " ", unit).strip(), int(year)


def read_registration_file(path: Path) -> pd.DataFrame:
    """Lê e estrutura uma planilha de inscrições com metadados de origem."""
    with pd.ExcelFile(path) as excel:
        sheets = []
        for sheet in excel.sheet_names:
            candidate = pd.read_excel(excel, sheet_name=sheet, dtype=object).dropna(
                how="all"
            )
            if not candidate.empty:
                sheets.append((sheet, candidate))
    if len(sheets) != 1:
        raise ValueError(
            f"{path.name}: esperada uma aba preenchida; encontradas {len(sheets)}"
        )
    sheet, raw = sheets[0]
    selected = {
        canonical_column(column): raw[column]
        for column in raw
        if canonical_column(column)
    }
    frame = pd.DataFrame(selected)
    unit, year = source_metadata(path)
    frame.insert(0, "aba_origem", sheet)
    frame.insert(0, "arquivo_origem", path.name)
    frame.insert(0, "ano_inscricao", year)
    frame.insert(0, "unidade", unit)
    return frame


def _ensure_columns(frame: pd.DataFrame) -> None:
    """Cria colunas esperadas de inscritos que não vieram nas planilhas."""
    required_columns = set(NUMERIC_COLUMNS) | {
        "sexo",
        "raca",
        "uf",
        "bairro",
        "cidade",
        "data_nascimento",
    }
    for column in required_columns:
        if column not in frame:
            frame[column] = pd.NA


def preprocess_registrations(input_dir: Path | str) -> pd.DataFrame:
    """Processa e unifica os arquivos XLSX do dataset de inscritos."""
    registration_files = sorted(Path(input_dir).glob("*.xlsx"))
    if not registration_files:
        raise FileNotFoundError(f"Nenhum arquivo XLSX encontrado em {input_dir}")

    frame = pd.concat(
        [read_registration_file(path) for path in registration_files],
        ignore_index=True,
        sort=False,
    )
    _ensure_columns(frame)

    text_columns = [column for column in frame if column not in NUMERIC_COLUMNS]
    for column in text_columns:
        frame[column] = frame[column].map(clean_text)
    for column in BOOLEAN_COLUMNS:
        if column in frame:
            frame[column] = frame[column].map(parse_yes_no)
    for column in NUMERIC_COLUMNS:
        if column in frame:
            frame[column] = pd.to_numeric(
                frame[column].map(parse_number), errors="coerce"
            )

    frame["sexo"] = frame["sexo"].map(
        {"F": "Feminino", "M": "Masculino"}
    ).fillna("Não informado")
    race_map = {
        "branca": "Branca",
        "parda": "Parda",
        "preta": "Preta",
        "amarela": "Amarela",
        "indigena": "Indígena",
    }
    frame["raca"] = frame["raca"].map(
        lambda value: race_map.get(normalize_label(value), "Não declarada")
    )
    frame["uf"] = frame["uf"].str.upper().where(frame["uf"].str.len() == 2)
    for column in ["bairro", "cidade"]:
        frame[column] = frame[column].str.title()

    frame = frame.drop_duplicates(
        subset=["unidade", "ano_inscricao", "codigo_candidato"], keep="first"
    ).copy()

    birth_date = pd.to_datetime(frame["data_nascimento"], errors="coerce")
    frame["ano_nascimento"] = birth_date.dt.year.astype("Int64")
    invalid_quality = pd.Series(False, index=frame.index)
    for column, (minimum, maximum) in QUALITY_RULES.items():
        flag = frame[column].notna() & ~frame[column].between(minimum, maximum)
        invalid_quality |= flag
        frame.loc[flag, column] = pd.NA

    frame["renda_familiar_per_capita"] = (
        frame["renda_familiar_mensal"]
        / frame["moradores_domicilio"].where(frame["moradores_domicilio"] > 0)
    ).round(2)
    duplicate_basis = [
        column
        for column in frame
        if column
        not in COLUMNS_TO_DROP
    ]
    frame["possivel_duplicata_no_arquivo"] = frame.duplicated(
        duplicate_basis, keep=False
    )
    frame["possui_alerta_qualidade"] = (
        invalid_quality | frame["possivel_duplicata_no_arquivo"]
    )
    return drop_columns(frame, COLUMNS_TO_DROP)

"""Leitura, harmonização e validação específicas do dataset de inscritos."""

import re
import unicodedata
from pathlib import Path

import pandas as pd

from .inscritos_constants import (
    BOOLEAN_COLUMNS,
    COLUMNS_TO_DROP,
    HEADER_PREFIXES,
    NAO_INFORMADO,
    NUMERIC_COLUMNS,
    QUALITY_RULES,
    TIPOS_MORADIA_VALIDOS,
    TURNOS_ESCOLARES_VALIDOS,
)
from .pipeline import clean_text, drop_columns, parse_number


def normalize_label(value: object) -> str:
    """Normaliza um valor para comparação, removendo acentos e caixa."""
    if pd.isna(value):
        return ""
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower().strip()


def _canonical_option(value: object, options: tuple[str, ...]) -> object:
    """Retorna a opção canônica, a marca de ausência ou nulo se inválida."""
    if pd.isna(value):
        return NAO_INFORMADO
    normalized_value = normalize_label(value)
    if normalized_value == normalize_label(NAO_INFORMADO):
        return NAO_INFORMADO
    key = re.sub(r"[^a-z0-9]", "", normalized_value)
    for option in options:
        option_key = re.sub(r"[^a-z0-9]", "", normalize_label(option))
        if key == option_key:
            return option
    return pd.NA


def _clean_registration_text(value: object) -> object:
    """Limpa texto e padroniza variações de ``Não informado``."""
    text = clean_text(value)
    if pd.isna(text):
        return pd.NA
    if normalize_label(text) == normalize_label(NAO_INFORMADO):
        return NAO_INFORMADO
    return text


def _is_valid_schooling(value: object) -> bool:
    """Mantém respostas que identifiquem nível, etapa ou ano escolar."""
    key = normalize_label(value)
    if not key:
        return False
    education_level = re.search(
        r"\b(?:ensino|eja|fundamental|medio|superior|tecnico|graduacao|"
        r"educacao|alfabetizacao|pre[- ]escola|serie)\b",
        key,
    )
    school_year = re.search(r"\b\d+\s*(?:º|°|ª)?\s*(?:ano|serie)\b", key)
    return bool(education_level or school_year)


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
        return NAO_INFORMADO
    key = normalize_label(text)
    if key == normalize_label(NAO_INFORMADO):
        return NAO_INFORMADO
    if key.startswith(("nao", "ainda nao", "nunca", "nenhum")):
        return "Não"
    if key.startswith(("sim", "se sim", "ja ")):
        return "Sim"
    return NAO_INFORMADO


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
        "tipo_moradia",
        "escolaridade",
        "turno_escolar",
    }
    for column in required_columns:
        if column not in frame:
            frame[column] = pd.NA


def preprocess_registrations(input_dir: Path | str) -> pd.DataFrame:
    """Processa e unifica os arquivos XLSX do dataset de inscritos."""
    registration_files = sorted(Path(input_dir).glob("*.xlsx"))
    if not registration_files:
        raise FileNotFoundError(f"Nenhum arquivo XLSX encontrado em {input_dir}")
    return preprocess_registration_files(registration_files)


def preprocess_registration_files(paths: list[Path]) -> pd.DataFrame:
    """Processa e unifica planilhas de inscritos informadas uma a uma."""
    frame = pd.concat(
        [read_registration_file(path) for path in paths],
        ignore_index=True,
        sort=False,
    )
    _ensure_columns(frame)

    text_columns = [column for column in frame if column not in NUMERIC_COLUMNS]
    for column in text_columns:
        frame[column] = frame[column].map(_clean_registration_text)
    for column in BOOLEAN_COLUMNS:
        if column in frame:
            frame[column] = frame[column].map(parse_yes_no)
    for column in NUMERIC_COLUMNS:
        if column in frame:
            frame[column] = pd.to_numeric(
                frame[column].map(parse_number), errors="coerce"
            )

    frame["tipo_moradia"] = frame["tipo_moradia"].map(
        lambda value: _canonical_option(value, TIPOS_MORADIA_VALIDOS)
    )
    frame["escolaridade"] = frame["escolaridade"].map(
        lambda value: value if _is_valid_schooling(value) else pd.NA
    )
    frame["turno_escolar"] = frame["turno_escolar"].map(
        lambda value: _canonical_option(value, TURNOS_ESCOLARES_VALIDOS)
    )

    frame["sexo"] = frame["sexo"].map(
        {"F": "Feminino", "M": "Masculino"}
    ).fillna(NAO_INFORMADO)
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

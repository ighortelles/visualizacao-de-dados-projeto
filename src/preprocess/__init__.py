"""Pipelines genérico e específico para o dataset de inscritos."""

from .inscritos import canonical_column, preprocess_registrations
from .inscritos_constants import (
    BOOLEAN_COLUMNS,
    HEADER_PREFIXES,
    COLUMNS_TO_DROP,
    NUMERIC_COLUMNS,
    QUALITY_RULES,
    NAO_INFORMADO,
    TIPOS_MORADIA_VALIDOS,
    TURNOS_ESCOLARES_VALIDOS,
)
from .nige import preprocess_control_turma, preprocess_registro_dd
from .pipeline import clean_text, drop_columns, parse_number, save_processed_data

__all__ = [
    "BOOLEAN_COLUMNS",
    "HEADER_PREFIXES",
    "COLUMNS_TO_DROP",
    "NUMERIC_COLUMNS",
    "QUALITY_RULES",
    "NAO_INFORMADO",
    "TIPOS_MORADIA_VALIDOS",
    "TURNOS_ESCOLARES_VALIDOS",
    "canonical_column",
    "clean_text",
    "drop_columns",
    "parse_number",
    "preprocess_control_turma",
    "preprocess_registro_dd",
    "preprocess_registrations",
    "save_processed_data",
]

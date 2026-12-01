"""Configurações e pré-processamento das abas do arquivo NIGE."""

from numbers import Number
import re
import unicodedata

import pandas as pd

CONTROLE_TURMA_HEADER_MAP = {
    "id": "id",
    "modalidade": "modalidade",
    "ano_letivo": "ano_letivo",
    "semestre": "semestre",
    "coordenador_a": "coordenador",
    "educador_a_social": "educador_social",
    "unidade": "unidade",
    "curso": "curso",
    "carga_horaria": "carga_horaria",
    "carga_horaria_diaria": "carga_horaria_diaria",
    "grade_curricular": "grade_curricular",
    "jornada": "jornada",
    "turno": "turno",
    "nome_da_turma": "nome_turma",
    "data_de_inicio": "data_inicio",
    "data_de_termino": "data_termino",
    "municipio": "municipio",
    "uf": "uf",
    "no_de_vagas": "numero_vagas",
    "no_matriculados": "numero_matriculados",
    "jovens_masc": "jovens_masculino",
    "jovens_fem": "jovens_feminino",
    "jonvens_trans": "jovens_trans",
    "qtd_em_licenca": "quantidade_em_licenca",
    "transferencia_de_unidade": "transferencia_unidade",
    "status": "status",
    "mes": "mes",
    "ano_i": "ano_inicio",
    "ano_t": "ano_termino",
}

CONTROLE_TURMA_CATEGORICAL_COLUMNS = [
    "modalidade",
    "coordenador",
    "educador_social",
    "unidade",
    "curso",
    "carga_horaria_diaria",
    "grade_curricular",
    "jornada",
    "turno",
    "nome_turma",
    "municipio",
    "uf",
    "status",
]
CONTROLE_TURMA_DATE_COLUMNS = ["data_inicio", "data_termino"]
CONTROLE_TURMA_NUMERIC_COLUMNS = [
    "id",
    "ano_letivo",
    "semestre",
    "carga_horaria",
    "numero_vagas",
    "numero_matriculados",
    "jovens_masculino",
    "jovens_feminino",
    "jovens_trans",
    "quantidade_em_licenca",
    "transferencia_unidade",
    "mes",
    "ano_inicio",
    "ano_termino",
]

REGISTRO_DD_HEADER_MAP = {
    "id": "id",
    "data_do_registro": "data_registro",
    "modalidade": "modalidade",
    "ano": "ano",
    "semestre": "semestre",
    "mes": "mes",
    "numero_de_matricula": "numero_matricula",
    "coordenador_a": "coordenador",
    "unidade": "unidade",
    "desistencia": "desistencia",
    "desligado": "desligado",
    "motivo": "motivo",
}
REGISTRO_DD_CATEGORICAL_COLUMNS = [
    "modalidade",
    "mes",
    "coordenador",
    "unidade",
    "motivo",
]
REGISTRO_DD_DATE_COLUMNS = ["data_registro"]
REGISTRO_DD_STRING_COLUMNS = ["numero_matricula"]
REGISTRO_DD_NUMERIC_COLUMNS = [
    "id",
    "ano",
    "semestre",
    "desistencia",
    "desligado",
]


def _normalize_header(header: object) -> str:
    text = unicodedata.normalize("NFKD", str(header).strip().lower())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", "_", text).strip("_")


def standardize_control_headers(frame: pd.DataFrame) -> pd.DataFrame:
    """Converte os cabeçalhos de Controle de Turma para nomes padronizados."""
    result = frame.copy()
    result.columns = [
        CONTROLE_TURMA_HEADER_MAP.get(
            _normalize_header(column), _normalize_header(column)
        )
        for column in result.columns
    ]
    return result


def standardize_registro_dd_headers(frame: pd.DataFrame) -> pd.DataFrame:
    """Converte os cabeçalhos de Registro DD para nomes padronizados."""
    result = frame.copy()
    result.columns = [
        REGISTRO_DD_HEADER_MAP.get(
            _normalize_header(column), _normalize_header(column)
        )
        for column in result.columns
    ]
    return result


def _normalize_category(value: object, column: str) -> object:
    if pd.isna(value):
        return pd.NA
    text = re.sub(r"\s+", " ", str(value)).strip().upper()
    if not text:
        return pd.NA

    if column == "carga_horaria_diaria":
        match = re.fullmatch(r"(\d+)(?::(\d*))?\s*HS", text)
        if match:
            hours, minutes = match.groups()
            return f"{int(hours)}:{minutes}HS" if minutes else f"{int(hours)}HS"

    if column == "grade_curricular":
        match = re.fullmatch(
            r"COD\s*\.?\s*(\d{2,3})\s*/\s*(?:ANO\s*)?(\d{4})", text
        )
        if match:
            code, year = match.groups()
            return f"COD. {int(code):03d}/ANO {year}"

    return text


def preprocess_control_turma(frame: pd.DataFrame) -> pd.DataFrame:
    """Remove colunas vazias e padroniza headers, categorias e datas."""
    result = frame.dropna(how="all").dropna(axis=1, how="all")
    result = standardize_control_headers(result)

    for column in CONTROLE_TURMA_CATEGORICAL_COLUMNS:
        if column in result:
            result[column] = result[column].map(
                lambda value: _normalize_category(value, column)
            )

    for column in CONTROLE_TURMA_DATE_COLUMNS:
        if column in result:
            result[column] = pd.to_datetime(result[column], errors="coerce")

    return result


def _matricula_as_string(value: object) -> object:
    if pd.isna(value):
        return pd.NA
    if isinstance(value, Number) and float(value).is_integer():
        return str(int(value))
    return str(value).strip()


def preprocess_registro_dd(frame: pd.DataFrame) -> pd.DataFrame:
    """Padroniza cabeçalhos, matrícula como texto e a data do registro."""
    result = standardize_registro_dd_headers(frame).iloc[1:].reset_index(drop=True)

    for column in REGISTRO_DD_STRING_COLUMNS:
        if column in result:
            result[column] = result[column].map(_matricula_as_string).astype("string")

    for column in REGISTRO_DD_DATE_COLUMNS:
        if column in result:
            result[column] = pd.to_datetime(result[column], errors="coerce")

    return result

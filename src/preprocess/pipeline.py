"""Leitura, harmonizacao, limpeza e validacao dos dados de inscritos."""

import re
import unicodedata
from hashlib import sha256
from pathlib import Path

import pandas as pd

from .constants import (
    BOOLEAN_COLUMNS,
    HEADER_PREFIXES,
    NUMERIC_COLUMNS,
    PII_COLUMNS,
    QUALITY_RULES,
)


def normalize_label(value: object) -> str:
    """Definição da função: normaliza um valor para comparação textual.

    Args:
        value: Valor que será convertido e normalizado.

    Return:
        Texto sem acentos e em minúsculas.
    """
    if pd.isna(value):
        return ""
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char)).lower().strip()


def canonical_column(column: object) -> str | None:
    """Definição da função: converte um cabeçalho para o nome canônico.

    Args:
        column: Cabeçalho original da planilha.

    Return:
        Nome canônico correspondente ou `None` quando o cabeçalho é ignorado.
    """
    key = normalize_label(column)
    if key.startswith(("coluna", "unnamed")):
        return None
    matches = [
        (prefix, target)
        for prefix, target in HEADER_PREFIXES.items()
        if key.startswith(prefix)
    ]
    return max(matches, key=lambda item: len(item[0]))[1] if matches else None


def clean_text(value: object) -> object:
    """Definição da função: limpa espaços e marcadores de um valor textual.

    Args:
        value: Valor original da célula.

    Return:
        Texto limpo ou um marcador de valor ausente.
    """
    if pd.isna(value):
        return pd.NA
    text = re.sub(r"\s+", " ", str(value)).strip(" |")
    return text or pd.NA


def parse_number(value: object) -> object:
    """Definição da função: converte valores numéricos locais para `float`.

    Args:
        value: Valor original da célula, possivelmente formatado como texto.

    Return:
        Número convertido ou um marcador de valor ausente.
    """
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


def parse_yes_no(value: object) -> str:
    """Definição da função: padroniza respostas afirmativas e negativas.

    Args:
        value: Resposta original da célula.

    Return:
        Resposta como `Sim`, `Não` ou `Não informado`.
    """
    text = clean_text(value)
    if pd.isna(text):
        return "Não informado"
    key = normalize_label(text)
    if key.startswith(("nao", "ainda nao", "nunca", "nenhum")):
        return "Não"
    if key.startswith(("sim", "se sim", "ja ")):
        return "Sim"
    return "Não informado"


def source_metadata(path: Path) -> tuple[str, int, str | None]:
    """Definição da função: extrai unidade, ano e lote do nome do arquivo.

    Args:
        path: Caminho do arquivo de inscrições.

    Return:
        Tupla com unidade, ano de inscrição e lote opcional.
    """
    match = re.match(r"^(.*?)\s+(20\d{2})(?:\s+-\s+(\d+))?$", path.stem.strip())
    if not match:
        raise ValueError(f"Nome fora do padrão: {path.name}")
    unit, year, batch = match.groups()
    return re.sub(r"\s+", " ", unit).strip(), int(year), batch


def read_registration_file(path: Path) -> pd.DataFrame:
    """Definição da função: lê e estrutura um arquivo de inscrições.

    Args:
        path: Caminho do arquivo XLSX a ser lido.

    Return:
        DataFrame com os registros e metadados de origem.
    """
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
    unit, year, batch = source_metadata(path)
    frame.insert(0, "linha_origem", range(2, len(frame) + 2))
    frame.insert(0, "aba_origem", sheet)
    frame.insert(0, "arquivo_origem", path.name)
    frame.insert(0, "lote", batch)
    frame.insert(0, "ano_inscricao", year)
    frame.insert(0, "unidade", unit)
    codes = frame.get("codigo_candidato", pd.Series(pd.NA, index=frame.index))
    ids = [
        sha256(f"{path.name}|{row}|{code}".encode()).hexdigest()[:16]
        for row, code in zip(frame.linha_origem, codes, strict=True)
    ]
    frame.insert(0, "id_registro", ids)
    return frame


def _ensure_columns(frame: pd.DataFrame) -> None:
    """Definição da função: cria como ausentes colunas esperadas não presentes.

    Args:
        frame: DataFrame que será completado em place.

    Return:
        Nenhum valor; o DataFrame recebido é alterado.
    """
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
    """Definição da função: processa todos os XLSX de um diretório.

    Args:
        input_dir: Diretório com os arquivos XLSX de inscrições.

    Return:
        DataFrame unificado, limpo e com alertas de qualidade.
    """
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

    birth_date = pd.to_datetime(frame["data_nascimento"], errors="coerce")
    frame["ano_nascimento"] = birth_date.dt.year.astype("Int64")
    frame["idade"] = frame["idade_declarada"].fillna(frame["idade_cadastro"])

    for column, (minimum, maximum) in QUALITY_RULES.items():
        flag = frame[column].notna() & ~frame[column].between(minimum, maximum)
        frame[f"{column}_invalido"] = flag
        frame.loc[flag, column] = pd.NA

    frame["renda_familiar_per_capita"] = (
        frame["renda_familiar_mensal"]
        / frame["moradores_domicilio"].where(frame["moradores_domicilio"] > 0)
    ).round(2)
    duplicate_basis = [
        column
        for column in frame
        if column not in PII_COLUMNS + ["id_registro", "linha_origem"]
    ]
    frame["possivel_duplicata_no_arquivo"] = frame.duplicated(
        duplicate_basis, keep=False
    )
    alert_columns = [f"{column}_invalido" for column in QUALITY_RULES] + [
        "possivel_duplicata_no_arquivo"
    ]
    frame["possui_alerta_qualidade"] = frame[alert_columns].any(axis=1)
    return frame.drop(columns=[column for column in PII_COLUMNS if column in frame])


def save_processed_data(frame: pd.DataFrame, output_path: Path | str) -> None:
    """Definição da função: salva o dataset processado em CSV.

    Args:
        frame: DataFrame processado que será exportado.
        output_path: Caminho do arquivo CSV de saída.

    Return:
        Nenhum valor; o arquivo CSV é criado ou sobrescrito.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_path, index=False, encoding="utf-8")

"""Transformações específicas do dataset de endereços das unidades."""

import re

import pandas as pd

from .pipeline import clean_text

STATE_CODES = {
    "AC",
    "AL",
    "AP",
    "AM",
    "BA",
    "CE",
    "DF",
    "ES",
    "GO",
    "MA",
    "MT",
    "MS",
    "MG",
    "PA",
    "PB",
    "PR",
    "PE",
    "PI",
    "RJ",
    "RN",
    "RS",
    "RO",
    "RR",
    "SC",
    "SP",
    "SE",
    "TO",
}

HEADER_MAP = {
    "status(ativa/inativa)": "status",
    "nome_da_unidade": "nome_unidade",
    "cep": "cep",
    "tipo": "tipo",
    "logradouro": "logradouro",
    "número": "numero",
    "numero": "numero",
    "complemento": "complemento",
    "bairro": "bairro",
    "cidade": "cidade",
    "estado": "estado",
}


def standardize_address_headers(frame: pd.DataFrame) -> pd.DataFrame:
    """Padroniza os cabeçalhos do dataset de endereços usando ``HEADER_MAP``."""
    result = frame.copy()
    renames = {}
    for column in result.columns:
        key = re.sub(r"\s+", "_", str(column).strip().lower())
        key = key.replace("(ativa/inativa)", "")
        renames[column] = HEADER_MAP.get(key, key)
    return result.rename(columns=renames)


def split_unit_name(
    unit_name: object, known_city: object = pd.NA, known_state: object = pd.NA
) -> tuple[object, object, object]:
    """Separa nome, cidade e UF quando cidade e UF aparecem no final do nome.

    Nomes sem o sufixo esperado são devolvidos sem alteração e com cidade/UF
    ausentes. O delimitador `` - `` permite preservar hífens internos no nome.
    """
    if pd.isna(unit_name):
        return pd.NA, pd.NA, pd.NA

    original = re.sub(r"\s+", " ", str(unit_name)).strip()
    state_match = re.search(r"(?:^|[\s-])([A-Za-z]{2})\*?$", original)
    if state_match and state_match.group(1).upper() in STATE_CODES:
        state = state_match.group(1).upper()
        base = original[: state_match.start()].strip(" -")
        parts = re.split(r"\s*-\s*", base)
        if len(parts) >= 2:
            unit = " - ".join(parts[:-1]).strip()
            city = parts[-1].strip()
            if unit and city:
                return unit, city, state

        # Em nomes sem separador entre unidade e cidade, use a cidade já
        # cadastrada para localizar o sufixo textual no próprio nome.
        if not pd.isna(known_city):
            city = str(known_city).strip()
            if city and base.casefold().endswith(city.casefold()):
                city_start = len(base) - len(city)
                separator_start = city_start
                while separator_start > 0 and base[separator_start - 1] in " -":
                    separator_start -= 1
                unit = base[:separator_start].strip()
                extracted_city = base[city_start:].strip()
                if unit:
                    return unit, extracted_city, state

        if not pd.isna(known_state) and str(known_state).strip().upper() == state:
            return base, pd.NA, state

    return original, pd.NA, pd.NA


def preprocess_addresses(frame: pd.DataFrame) -> pd.DataFrame:
    """Padroniza, deduplica e trata os dados das unidades e seus endereços."""
    result = frame.dropna(how="all").dropna(axis=1, how="all")
    result = standardize_address_headers(result)
    text_columns = result.select_dtypes(include=["object", "string"]).columns
    for column in text_columns:
        result[column] = result[column].map(clean_text)
    result = result.drop_duplicates().copy()
    result = result.dropna(axis=0, subset=["nome_unidade", "cep", "logradouro"])
    if "nome_unidade" not in result:
        raise KeyError("Coluna obrigatória ausente: 'nome_unidade'")

    parsed = result.apply(
        lambda row: split_unit_name(
            row["nome_unidade"],
            row.get("cidade", pd.NA),
            row.get("estado", pd.NA),
        ),
        axis=1,
    )
    result["nome_unidade"] = parsed.map(lambda values: values[0])
    for column, index in [
        ("cidade_nome_unidade", 1),
        ("estado_nome_unidade", 2),
    ]:
        extracted = parsed.map(lambda values: values[index])
        existing = result.get(column, pd.Series(pd.NA, index=result.index))
        result[column] = existing.replace("", pd.NA).fillna(extracted)
    return result

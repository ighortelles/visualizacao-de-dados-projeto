"""Famílias no Bolsa Família e domicílios do Censo 2022 por município.

Execute a partir da raiz do repositório:
    uv run python src/preprocess/vulnerabilidade_municipal.py
"""

import json
import re
import shutil
import unicodedata
import urllib.request
from pathlib import Path

import pandas as pd

USER_AGENT = "puc-visualizacao-dados-projeto-pescar/0.1"
MES_REFERENCIA = "202609"
DOMICILIOS_URL = "https://apisidra.ibge.gov.br/values/t/4712/n6/all/v/381/p/2022"
BOLSA_FAMILIA_URL = (
    "https://portaldatransparencia.gov.br/download-de-dados/novo-bolsa-familia/{mes}"
)


def _open(url: str):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    return urllib.request.urlopen(request, timeout=600)


def _key(name: object) -> str:
    text = unicodedata.normalize("NFKD", str(name).upper())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^A-Z0-9]+", " ", text).strip()


def load_households() -> pd.DataFrame:
    """Domicílios ocupados do Censo 2022 por município, com código, nome e UF."""
    with _open(DOMICILIOS_URL) as response:
        rows = json.load(response)[1:]
    names = pd.Series([row["D1N"] for row in rows])
    frame = names.str.extract(r"^(?P<municipio>.*) - (?P<uf>\w{2})$")
    frame.insert(0, "codigo_ibge", [int(row["D1C"]) for row in rows])
    frame["domicilios_2022"] = [int(row["V"]) for row in rows]
    return frame


def download_bolsa_familia(mes: str, raw_dir: Path) -> Path:
    """Baixa os pagamentos do Bolsa Família do mês, se ainda não estiverem em disco."""
    path = raw_dir / f"{mes}_NovoBolsaFamilia.zip"
    if not path.exists():
        raw_dir.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(".part")
        url = BOLSA_FAMILIA_URL.format(mes=mes)
        with _open(url) as response, open(partial, "wb") as file:
            shutil.copyfileobj(response, file)
        partial.rename(path)
    return path


def count_bolsa_familia_families(zip_path: Path) -> pd.DataFrame:
    """Famílias com parcela do mês de competência, por UF e nome do município."""
    chunks = pd.read_csv(
        zip_path, sep=";", encoding="latin-1", dtype=str, chunksize=2_000_000,
        usecols=["MÊS COMPETÊNCIA", "MÊS REFERÊNCIA", "UF", "NOME MUNICÍPIO"],
    )
    counts = [
        chunk[chunk["MÊS COMPETÊNCIA"] == chunk["MÊS REFERÊNCIA"]]
        .groupby(["UF", "NOME MUNICÍPIO"]).size()
        for chunk in chunks
    ]
    families = pd.concat(counts).groupby(level=[0, 1]).sum().rename("familias_pbf")
    return families.reset_index()


def build_low_income_municipalities(
    raw_dir: Path | str, mes: str = MES_REFERENCIA
) -> pd.DataFrame:
    """Uma linha por município com domicílios e famílias no Bolsa Família.

    As duas fontes são unidas por nome e UF; municípios com grafia diferente
    entre elas ficam sem ``familias_pbf``.
    """
    families = count_bolsa_familia_families(download_bolsa_familia(mes, Path(raw_dir)))
    families = families.assign(chave=families["NOME MUNICÍPIO"].map(_key), uf=families["UF"])
    result = load_households()
    result = result.assign(chave=result["municipio"].map(_key), mes_referencia=mes)
    result = result.merge(
        families[["chave", "uf", "familias_pbf"]], on=["chave", "uf"], how="left"
    ).drop(columns="chave")
    result["familias_pbf"] = result["familias_pbf"].astype("Int64")
    return result


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from preprocess.pipeline import save_processed_data
    from utils.paths import RAW_EXTERNOS_DIR, VULNERABILIDADE_MUNICIPIOS_PATH

    municipios = build_low_income_municipalities(RAW_EXTERNOS_DIR)
    save_processed_data(municipios, VULNERABILIDADE_MUNICIPIOS_PATH)
    print(
        f"{len(municipios)} municípios · "
        f"{municipios['familias_pbf'].sum()} famílias no Bolsa Família · "
        f"{municipios['familias_pbf'].isna().sum()} municípios sem correspondência de nome"
    )

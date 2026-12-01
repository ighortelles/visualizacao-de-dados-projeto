"""Famílias no Bolsa Família e população estimada pelo IBGE por município.

Execute a partir da raiz do repositório:
    uv run python src/preprocess/vulnerabilidade_municipal.py
"""

import json
import re
import shutil
import unicodedata
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

USER_AGENT = "puc-visualizacao-dados-projeto-pescar/0.1"
POPULACAO_URL = "https://apisidra.ibge.gov.br/values/t/6579/n6/all/v/9324/p/last"
BOLSA_FAMILIA_URL = (
    "https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/"
    "novo-bolsa-familia/{mes}_NovoBolsaFamilia.zip"
)
MESES_PROCURADOS = 6


def _open(url: str, method: str = "GET", timeout: int = 600):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method=method)
    return urllib.request.urlopen(request, timeout=timeout)


def _key(name: object) -> str:
    text = unicodedata.normalize("NFKD", str(name).upper())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^A-Z0-9]+", " ", text).strip()


def load_population() -> pd.DataFrame:
    """Estimativa mais recente da população residente por município, com código, nome e UF."""
    with _open(POPULACAO_URL) as response:
        rows = json.load(response)[1:]
    names = pd.Series([row["D1N"] for row in rows])
    frame = names.str.extract(r"^(?P<municipio>.+?) (?:- |\()(?P<uf>[A-Z]{2})\)?$")
    frame.insert(0, "codigo_ibge", [int(row["D1C"]) for row in rows])
    frame["populacao"] = [int(row["V"]) for row in rows]
    frame["ano_populacao"] = [int(row["D3N"]) for row in rows]
    return frame


def latest_bolsa_familia_month(today: date | None = None) -> str:
    """Mês mais recente (AAAAMM) já publicado, procurando do mês atual para trás."""
    today = today or date.today()
    for back in range(MESES_PROCURADOS):
        total = today.year * 12 + today.month - 1 - back
        mes = f"{total // 12}{total % 12 + 1:02d}"
        try:
            with _open(BOLSA_FAMILIA_URL.format(mes=mes), method="HEAD", timeout=30):
                return mes
        except urllib.error.HTTPError as error:
            if error.code not in (403, 404):
                raise
    raise RuntimeError(f"nenhum arquivo publicado nos últimos {MESES_PROCURADOS} meses")


def download_bolsa_familia(mes: str, raw_dir: Path) -> Path:
    """Baixa os pagamentos do Bolsa Família do mês e apaga os arquivos de outros meses."""
    path = raw_dir / f"{mes}_NovoBolsaFamilia.zip"
    if not path.exists():
        raw_dir.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(".part")
        url = BOLSA_FAMILIA_URL.format(mes=mes)
        with _open(url) as response, open(partial, "wb") as file:
            shutil.copyfileobj(response, file)
        partial.rename(path)
    for other in raw_dir.glob("*_NovoBolsaFamilia.zip"):
        if other != path:
            other.unlink()
    return path


def count_bolsa_familia_families(zip_path: Path) -> pd.DataFrame:
    """Famílias com parcela do mês de competência, por UF e nome do município."""
    chunks = pd.read_csv(
        zip_path, sep=";", encoding="latin-1", dtype=str, chunksize=500_000,
        usecols=["MÊS COMPETÊNCIA", "MÊS REFERÊNCIA", "UF", "NOME MUNICÍPIO"],
    )
    counts = [
        chunk[chunk["MÊS COMPETÊNCIA"] == chunk["MÊS REFERÊNCIA"]]
        .groupby(["UF", "NOME MUNICÍPIO"]).size()
        for chunk in chunks
    ]
    families = pd.concat(counts).groupby(level=[0, 1]).sum().rename("familias_pbf")
    return families.reset_index()


def merge_families(
    population: pd.DataFrame, families: pd.DataFrame, mes: str
) -> pd.DataFrame:
    """Une a população às famílias no Bolsa Família do mês, por nome e UF.

    Municípios com grafia diferente entre as fontes ficam sem ``familias_pbf``.
    """
    families = families.assign(chave=families["NOME MUNICÍPIO"].map(_key), uf=families["UF"])
    result = population.assign(chave=population["municipio"].map(_key), mes_referencia=mes)
    result = result.merge(
        families[["chave", "uf", "familias_pbf"]], on=["chave", "uf"], how="left"
    ).drop(columns="chave")
    result["familias_pbf"] = result["familias_pbf"].astype("Int64")
    return result


def build_municipalities(raw_dir: Path | str, mes: str | None = None) -> pd.DataFrame:
    """Uma linha por município com população e famílias no Bolsa Família.

    Sem ``mes``, usa o mês mais recente publicado no Portal da Transparência.
    """
    mes = mes or latest_bolsa_familia_month()
    families = count_bolsa_familia_families(download_bolsa_familia(mes, Path(raw_dir)))
    result = merge_families(load_population(), families, mes)
    return result.assign(atualizado_em=date.today().isoformat())


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from preprocess.pipeline import save_processed_data
    from utils.paths import RAW_EXTERNOS_DIR, VULNERABILIDADE_MUNICIPIOS_PATH

    municipios = build_municipalities(RAW_EXTERNOS_DIR)
    save_processed_data(municipios, VULNERABILIDADE_MUNICIPIOS_PATH)
    print(
        f"{len(municipios)} municípios · "
        f"{municipios['familias_pbf'].sum()} famílias no Bolsa Família · "
        f"{municipios['familias_pbf'].isna().sum()} municípios sem correspondência de nome"
    )

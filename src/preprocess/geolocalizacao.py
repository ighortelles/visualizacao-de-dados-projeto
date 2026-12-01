"""Geocodificação de unidades e bairros e cálculo de distância até a unidade."""

import json
import math
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "puc-visualizacao-dados-projeto-pescar/0.1"
# Resultados de bairro mais distantes que isto do centro da cidade são
# considerados homônimos de outra cidade e descartados.
MAX_KM_DO_CENTRO = 60

# Unidade em inscritos -> nome_unidade em enderecos_processados.csv
UNIDADE_ENDERECO = {
    "Ambientaly": "Ambientaly Global Solutions",
    "CJT ESA": "Comunidade Jurídico Trabalhista ESA",
    "CJT TRT4": "Comunidade Jurídico Trabalhista TRT4",
    "Refinaria de Petróleo": "Refinaria de Petróleo Riograndense",
    "Unimed": "UNIMED Porto Alegre",
    "Yara": "Yara Fertilizantes",
}
# Unidades sem endereço cadastrado: usa o centro da cidade (precisão "cidade").
UNIDADE_CIDADE = {
    "Hub - Assistente Administrativo": "Porto Alegre",
    "Hub - Serviços de comércio": "Porto Alegre",
    "Instituto Horizonte": "Cachoeirinha",
}


def _key(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value).casefold())
    return "".join(char for char in text if not unicodedata.combining(char)).strip()


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    """Distância em linha reta, em km, entre dois pontos."""
    if any(pd.isna(value) for value in (lat1, lon1, lat2, lon2)):
        return math.nan
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    a = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * 6371 * math.asin(math.sqrt(a))


class Geocoder:
    """Consulta o Nominatim respeitando 1 req/s e guardando cache em CSV.

    Com ``offline``, só usa o cache: consultas fora dele voltam vazias e ficam
    em ``pending``.
    """

    def __init__(self, cache_path: Path | str, offline: bool = False):
        self.cache_path = Path(cache_path)
        self.offline = offline
        self.pending: set[str] = set()
        self.cache: dict[str, tuple[float, float] | None] = {}
        if self.cache_path.exists():
            for row in pd.read_csv(self.cache_path).itertuples():
                found = not (pd.isna(row.lat) or pd.isna(row.lon))
                self.cache[row.consulta] = (row.lat, row.lon) if found else None
        self._last_request = 0.0

    def search(self, query: str) -> tuple[float, float] | None:
        if query in self.cache:
            return self.cache[query]
        if self.offline:
            self.pending.add(query)
            return None
        time.sleep(max(0.0, 1.1 - (time.monotonic() - self._last_request)))
        params = urllib.parse.urlencode(
            {"q": query, "format": "json", "limit": 1, "countrycodes": "br"}
        )
        request = urllib.request.Request(
            f"{NOMINATIM_URL}?{params}", headers={"User-Agent": USER_AGENT}
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            results = json.load(response)
        self._last_request = time.monotonic()
        result = (float(results[0]["lat"]), float(results[0]["lon"])) if results else None
        self.cache[query] = result
        return result

    def save(self) -> None:
        rows = [
            {"consulta": query, "lat": coords[0] if coords else pd.NA,
             "lon": coords[1] if coords else pd.NA}
            for query, coords in self.cache.items()
        ]
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.cache_path.with_suffix(".tmp")
        pd.DataFrame(rows).to_csv(temporary, index=False, encoding="utf-8")
        temporary.replace(self.cache_path)


def geocode_units(units: list[str], addresses: pd.DataFrame, geocoder: Geocoder) -> pd.DataFrame:
    """Retorna latitude, longitude e precisão da localização de cada unidade."""
    by_name = {_key(name): row for name, row in addresses.set_index("nome_unidade").iterrows()}
    rows = []
    for unit in units:
        address = by_name.get(_key(UNIDADE_ENDERECO.get(unit, unit)))
        coords, precision = None, pd.NA
        if address is not None:
            city = f"{address['cidade']}, {address['estado']}, Brasil"
            city_coords = geocoder.search(city)
            street = str(address["logradouro"])
            tipo = address["tipo"]
            if not pd.isna(tipo) and not _key(street).startswith(_key(tipo)[:2]):
                street = f"{tipo} {street}"
            number = "" if pd.isna(address["numero"]) else f" {address['numero']}"
            for query, level in [
                (f"{street}{number}, {city}", "endereco"),
                (f"{street}, {city}", "logradouro"),
                (f"{address['bairro']}, {city}", "bairro"),
            ]:
                coords = geocoder.search(query)
                if coords and (
                    city_coords is None
                    or haversine_km(*coords, *city_coords) <= MAX_KM_DO_CENTRO
                ):
                    precision = level
                    break
                coords = None
            if coords is None and city_coords:
                coords, precision = city_coords, "cidade"
        elif unit in UNIDADE_CIDADE:
            coords = geocoder.search(f"{UNIDADE_CIDADE[unit]}, RS, Brasil")
            precision = "cidade" if coords else pd.NA
        rows.append({
            "unidade": unit,
            "unidade_lat": coords[0] if coords else pd.NA,
            "unidade_lon": coords[1] if coords else pd.NA,
            "unidade_precisao": precision,
        })
    return pd.DataFrame(rows)


def geocode_neighborhoods(pairs: pd.DataFrame, geocoder: Geocoder) -> pd.DataFrame:
    """Geocodifica pares (bairro, cidade, uf); sem bairro válido, usa a cidade."""
    rows = []
    for bairro, cidade, uf in pairs[["bairro", "cidade", "uf"]].itertuples(index=False):
        city_coords = None if pd.isna(cidade) else geocoder.search(f"{cidade}, {uf}, Brasil")
        coords, precision = city_coords, "cidade" if city_coords else pd.NA
        if city_coords and not pd.isna(bairro):
            found = geocoder.search(f"{bairro}, {cidade}, {uf}, Brasil")
            if found and haversine_km(*found, *city_coords) <= MAX_KM_DO_CENTRO:
                coords, precision = found, "bairro"
        rows.append({
            "bairro": bairro, "cidade": cidade, "uf": uf,
            "residencia_lat": coords[0] if coords else pd.NA,
            "residencia_lon": coords[1] if coords else pd.NA,
            "residencia_precisao": precision,
        })
    return pd.DataFrame(rows)


def add_distance_to_unit(
    registrations: pd.DataFrame, addresses: pd.DataFrame, geocoder: Geocoder
) -> pd.DataFrame:
    """Acrescenta coordenadas e ``distancia_unidade_km`` a cada inscrito.

    Não grava o cache: chame ``geocoder.save()`` depois, mesmo em caso de erro.
    """
    result = registrations.assign(uf=registrations["uf"].fillna("RS"))
    units = geocode_units(sorted(result["unidade"].unique()), addresses, geocoder)
    pairs = result[["bairro", "cidade", "uf"]].drop_duplicates()
    places = geocode_neighborhoods(pairs, geocoder)
    result = result.merge(units, on="unidade", how="left")
    result = result.merge(places, on=["bairro", "cidade", "uf"], how="left")
    result["distancia_unidade_km"] = [
        round(haversine_km(*values), 1)
        for values in result[
            ["residencia_lat", "residencia_lon", "unidade_lat", "unidade_lon"]
        ].itertuples(index=False)
    ]
    return result

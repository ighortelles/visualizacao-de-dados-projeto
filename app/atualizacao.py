"""Atualização dos dados externos: Bolsa Família, população do IBGE e bairros."""

from datetime import date

import pandas as pd
import streamlit as st
from dados import tabelas

from preprocess.envios import COLUNAS_ENDERECO, como_csv
from preprocess.geolocalizacao import Geocoder, add_distance_to_unit
from preprocess.pipeline import save_processed_data
from preprocess.vulnerabilidade_municipal import (
    count_bolsa_familia_families,
    download_bolsa_familia,
    latest_bolsa_familia_month,
    load_population,
    merge_families,
)
from utils.paths import (
    DISTANCIAS_INSCRITOS_PATH,
    GEOCODIFICACAO_CACHE_PATH,
    RAW_EXTERNOS_DIR,
    VULNERABILIDADE_MUNICIPIOS_PATH,
)

COLUNAS_POPULACAO = ["codigo_ibge", "municipio", "uf", "populacao", "ano_populacao"]
COLUNAS_FAMILIAS = ["codigo_ibge", "mes_referencia", "familias_pbf"]
POPULACAO = "População (IBGE)"
BOLSA_FAMILIA = "Bolsa Família"
BAIRROS = "Localização dos bairros (OpenStreetMap)"


def mes_legivel(mes: object) -> str:
    mes = str(mes)
    return f"{mes[4:]}/{mes[:4]}"


def situacao_atual() -> str:
    municipios = pd.read_csv(VULNERABILIDADE_MUNICIPIOS_PATH)
    texto = (
        f"Bolsa Família {mes_legivel(municipios['mes_referencia'].iloc[0])} · "
        f"população estimada de {municipios['ano_populacao'].iloc[0]}"
    )
    if "atualizado_em" in municipios:
        texto += f" · atualizado em {date.fromisoformat(municipios['atualizado_em'].iloc[0]):%d/%m/%Y}"
    return texto


def atualizar_municipios(resultados: dict[str, tuple[str, str]]) -> None:
    atual = pd.read_csv(VULNERABILIDADE_MUNICIPIOS_PATH)
    populacao = atual[COLUNAS_POPULACAO]
    familias = atual[COLUNAS_FAMILIAS]
    mudou = False

    st.write("Consultando a população no IBGE…")
    try:
        nova = load_population()
        if nova.astype(str).equals(populacao.astype(str)):
            resultados[POPULACAO] = ("mesma", f"estimativa de {nova['ano_populacao'].iloc[0]}")
        else:
            populacao, mudou = nova, True
            resultados[POPULACAO] = ("atualizada", f"estimativa de {nova['ano_populacao'].iloc[0]}")
    except Exception as erro:
        resultados[POPULACAO] = ("falha", str(erro))

    st.write("Procurando o mês mais recente do Bolsa Família…")
    try:
        mes = latest_bolsa_familia_month()
        if mes == str(atual["mes_referencia"].iloc[0]):
            resultados[BOLSA_FAMILIA] = ("mesma", mes_legivel(mes))
        else:
            st.write(f"Baixando o Bolsa Família de {mes_legivel(mes)} (cerca de 330 MB)…")
            arquivo = download_bolsa_familia(mes, RAW_EXTERNOS_DIR)
            st.write("Contando as famílias por cidade…")
            contagem = count_bolsa_familia_families(arquivo)
            familias = merge_families(populacao, contagem, mes)[COLUNAS_FAMILIAS]
            mudou = True
            resultados[BOLSA_FAMILIA] = ("atualizada", mes_legivel(mes))
    except Exception as erro:
        resultados[BOLSA_FAMILIA] = ("falha", str(erro))

    if mudou:
        tabela = populacao.merge(familias, on="codigo_ibge", how="left")
        tabela["familias_pbf"] = tabela["familias_pbf"].astype("Int64")
        tabela["atualizado_em"] = date.today().isoformat()
        save_processed_data(tabela, VULNERABILIDADE_MUNICIPIOS_PATH)


def atualizar_bairros(resultados: dict[str, tuple[str, str]]) -> None:
    st.write("Procurando bairros sem coordenadas…")
    try:
        atuais = tabelas()
        registros = atuais["inscritos"][COLUNAS_ENDERECO]
        enderecos = atuais["enderecos"]
        consulta = Geocoder(GEOCODIFICACAO_CACHE_PATH, offline=True)
        add_distance_to_unit(registros, enderecos, consulta)
        if not consulta.pending:
            resultados[BAIRROS] = ("mesma", "nenhum bairro novo")
            return
        st.write("Consultando o Nominatim (1 consulta por segundo)…")
        geocoder = Geocoder(GEOCODIFICACAO_CACHE_PATH)
        antes = len(geocoder.cache)
        try:
            distancias = add_distance_to_unit(registros, enderecos, geocoder)
        finally:
            geocoder.save()
        if "envio" in st.session_state:
            st.session_state["envio"]["distancias"] = como_csv(distancias)
        else:
            save_processed_data(distancias, DISTANCIAS_INSCRITOS_PATH)
        novas = len(geocoder.cache) - antes
        resultados[BAIRROS] = ("atualizada", f"{novas} consulta{'s' if novas > 1 else ''} nova{'s' if novas > 1 else ''}")
    except Exception as erro:
        resultados[BAIRROS] = ("falha", str(erro))


def mostrar_resultados(resultados: dict[str, tuple[str, str]]) -> None:
    for fonte, (situacao, detalhe) in resultados.items():
        if situacao == "falha":
            st.warning(
                f"**{fonte}:** fonte indisponível agora; os dados anteriores foram mantidos. "
                f"Detalhe: {detalhe}",
                icon=":material/cloud_off:",
            )
        elif situacao == "atualizada":
            st.caption(f":material/check_circle: **{fonte}:** dados atualizados agora ({detalhe})")
        else:
            st.caption(f":material/check: **{fonte}:** dados já estavam atualizados ({detalhe})")


def renderizar_atualizacao() -> None:
    with st.sidebar:
        st.divider()
        st.markdown("**Dados externos**")
        st.caption(situacao_atual())
        if st.button(
            "Atualizar dados externos", width="stretch",
            help="Busca o mês mais recente do Bolsa Família, a estimativa de população mais "
            "recente do IBGE e as "
            "coordenadas de bairros ainda sem localização. Pode levar alguns minutos.",
        ):
            resultados: dict[str, tuple[str, str]] = {}
            with st.status("Atualizando dados externos…", expanded=True):
                atualizar_municipios(resultados)
                atualizar_bairros(resultados)
            st.session_state["atualizacao"] = resultados
            st.cache_data.clear()
            st.rerun()
        mostrar_resultados(st.session_state.get("atualizacao", {}))

"""Envio de planilhas do Pescar pela barra lateral, processadas só para a sessão."""

import streamlit as st
from dados import carregar_base, versao_dos_dados

from preprocess.envios import processar_envio, salvar_originais
from utils.paths import GEOCODIFICACAO_CACHE_PATH, RAW_UPLOADS_DIR

TAMANHO_MAXIMO_MB = 50


def voltar_aos_originais() -> None:
    for chave in ("envio", "envio_versao", "envio_relatorio", "envio_fora_do_cache"):
        st.session_state.pop(chave, None)


def processar(arquivos: list) -> None:
    caminhos = salvar_originais(
        [(arquivo.name, arquivo.getvalue()) for arquivo in arquivos], RAW_UPLOADS_DIR
    )
    base = {**carregar_base(), **st.session_state.get("envio", {})}
    tabelas, relatorio, fora_do_cache = processar_envio(caminhos, base, GEOCODIFICACAO_CACHE_PATH)
    if tabelas:
        st.session_state["envio"] = {**st.session_state.get("envio", {}), **tabelas}
        st.session_state["envio_versao"] = caminhos[0].parent.name
    st.session_state["envio_relatorio"] = relatorio
    st.session_state["envio_fora_do_cache"] = fora_do_cache


def mostrar_relatorio() -> None:
    relatorio = st.session_state.get("envio_relatorio")
    if not relatorio:
        return
    for linha in relatorio:
        if "erro" in linha:
            st.error(f"**{linha['arquivo']}:** {linha['erro']}", icon=":material/error:")
            continue
        texto = f":material/check_circle: **{linha['arquivo']}:** {linha['tipo']}, {linha['linhas']} linhas"
        st.caption(texto)
        if "aviso" in linha:
            st.warning(f"**{linha['arquivo']}:** {linha['aviso']}", icon=":material/location_off:")
    if st.session_state.get("envio_fora_do_cache"):
        st.warning(
            "Há bairros ou unidades ainda sem localização. Use **Atualizar dados externos** "
            "para buscá-los no OpenStreetMap; até lá, eles ficam fora da análise de distância.",
            icon=":material/location_off:",
        )


def renderizar_envio() -> None:
    with st.sidebar:
        st.divider()
        st.markdown("**Planilhas do Pescar**")
        arquivos = st.file_uploader(
            "Enviar planilhas", type=["xlsx", "xlsm"], accept_multiple_files=True,
            max_upload_size=TAMANHO_MAXIMO_MB, key=f"arquivos_envio_{versao_dos_dados()}",
            help="Inscritos: um arquivo por unidade e ano, com o nome \"<Unidade> <Ano>.xlsx\". "
            "NIGE: arquivo com as abas \"Controle de Turma\" e \"Registro DD\". Endereços: "
            "planilha com nome da unidade, CEP e logradouro. O tipo é reconhecido sozinho; "
            "o original fica arquivado e a versão tratada vale só nesta sessão.",
        )
        if st.button("Processar planilhas", disabled=not arquivos, width="stretch"):
            with st.spinner("Processando as planilhas…"):
                processar(arquivos)
            st.rerun()
        mostrar_relatorio()
        if "envio" in st.session_state:
            st.button(
                "Voltar aos dados originais", on_click=voltar_aos_originais, width="stretch",
                help="Descarta as planilhas enviadas nesta sessão. Os originais continuam arquivados.",
            )


def aviso_de_envio() -> None:
    if "envio" not in st.session_state:
        return
    st.info(
        "**Usando planilhas enviadas nesta sessão.** Só você vê esta versão; para voltar, "
        "use **Voltar aos dados originais** na barra lateral.",
        icon=":material/upload_file:",
    )


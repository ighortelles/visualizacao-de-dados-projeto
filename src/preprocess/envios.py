"""Planilhas do Pescar enviadas pelo painel: arquivamento, identificação e processamento."""

import io
from datetime import datetime
from pathlib import Path

import pandas as pd

from .enderecos import preprocess_addresses, standardize_address_headers
from .geolocalizacao import Geocoder, add_distance_to_unit
from .inscritos import canonical_column, preprocess_registration_files, source_metadata
from .nige import preprocess_control_turma, preprocess_registro_dd

ABA_CONTROLE = "Controle de Turma"
ABA_REGISTRO_DD = "Registro DD"
COLUNAS_ENDERECO = ["unidade", "ano_inscricao", "bairro", "cidade", "uf"]


def salvar_originais(arquivos: list[tuple[str, bytes]], pasta_uploads: Path) -> list[Path]:
    """Grava cada arquivo como veio, em ``pasta_uploads/AAAAMMDD-HHMMSS/``."""
    pasta = pasta_uploads / datetime.now().strftime("%Y%m%d-%H%M%S")
    pasta.mkdir(parents=True, exist_ok=True)
    caminhos = []
    for nome, conteudo in arquivos:
        caminho = pasta / Path(nome).name
        caminho.write_bytes(conteudo)
        caminhos.append(caminho)
    return caminhos


def identificar(caminho: Path) -> str:
    """Tipo da planilha: ``nige``, ``enderecos`` ou ``inscritos``."""
    with pd.ExcelFile(caminho) as excel:
        if ABA_CONTROLE in excel.sheet_names:
            return "nige"
        colunas = [
            coluna
            for aba in excel.sheet_names
            for coluna in pd.read_excel(excel, sheet_name=aba, nrows=0).columns
        ]
    padronizadas = standardize_address_headers(pd.DataFrame(columns=colunas)).columns
    if {"nome_unidade", "cep", "logradouro"} <= set(padronizadas):
        return "enderecos"
    if "codigo_candidato" in {canonical_column(coluna) for coluna in colunas}:
        try:
            source_metadata(caminho)
        except ValueError:
            raise ValueError('inscritos com nome fora do padrão "<Unidade> <Ano>.xlsx"') from None
        return "inscritos"
    raise ValueError("não reconhecida como inscritos, NIGE ou endereços")


def como_csv(frame: pd.DataFrame) -> pd.DataFrame:
    """Mesmos tipos de uma tabela salva em CSV e lida de novo, como a base."""
    return pd.read_csv(io.StringIO(frame.to_csv(index=False)), low_memory=False)


def processar_envio(
    caminhos: list[Path], base: dict[str, pd.DataFrame], cache_geocodificacao: Path
) -> tuple[dict[str, pd.DataFrame], list[dict[str, object]], bool]:
    """Processa as planilhas enviadas sobre as tabelas da ``base``.

    Inscritos substituem as combinações de unidade e ano enviadas e acrescentam
    as novas; NIGE e endereços substituem a tabela inteira. As distâncias usam
    só o cache de geocodificação. Devolve as tabelas alteradas, uma linha de
    relatório por arquivo e se ficaram bairros ou unidades fora do cache.
    """
    tabelas: dict[str, pd.DataFrame] = {}
    relatorio: list[dict[str, object]] = []
    novos = []
    for caminho in caminhos:
        try:
            tipo = identificar(caminho)
            if tipo == "inscritos":
                frame = preprocess_registration_files([caminho])
                unidade, ano = source_metadata(caminho)
                novos.append(frame)
                descricao = f"Inscritos de {unidade} {ano}"
                relatorio.append({"arquivo": caminho.name, "tipo": descricao, "linhas": len(frame), "unidade": unidade})
                continue
            elif tipo == "nige":
                frame = preprocess_control_turma(
                    pd.read_excel(caminho, sheet_name=ABA_CONTROLE, header=1)
                )
                tabelas["controle_turma"] = como_csv(frame)
                tabelas["registro_dd"] = como_csv(preprocess_registro_dd(
                    pd.read_excel(caminho, sheet_name=ABA_REGISTRO_DD, header=1)
                ))
                descricao = "NIGE (Controle de Turma e Registro DD)"
            else:
                frame = preprocess_addresses(pd.read_excel(caminho))
                tabelas["enderecos"] = como_csv(frame)
                descricao = "Endereços das unidades"
            relatorio.append({"arquivo": caminho.name, "tipo": descricao, "linhas": len(frame)})
        except Exception as erro:
            relatorio.append({"arquivo": caminho.name, "tipo": "Não processado", "erro": str(erro)})

    if novos:
        enviados = como_csv(pd.concat(novos, ignore_index=True, sort=False))
        chaves = pd.MultiIndex.from_frame(enviados[["unidade", "ano_inscricao"]]).unique()
        anteriores = base["inscritos"]
        substituidos = pd.MultiIndex.from_frame(
            anteriores[["unidade", "ano_inscricao"]]
        ).isin(chaves)
        tabelas["inscritos"] = pd.concat(
            [anteriores[~substituidos], enviados], ignore_index=True, sort=False
        )

    fora_do_cache = False
    if "inscritos" in tabelas or "enderecos" in tabelas:
        atuais = {**base, **tabelas}
        geocoder = Geocoder(cache_geocodificacao, offline=True)
        distancias = add_distance_to_unit(
            atuais["inscritos"][COLUNAS_ENDERECO], atuais["enderecos"], geocoder
        )
        tabelas["distancias"] = como_csv(distancias)
        fora_do_cache = bool(geocoder.pending)
        localizadas = set(distancias.loc[distancias["unidade_lat"].notna(), "unidade"])
        for linha in relatorio:
            if linha.get("unidade") and linha["unidade"] not in localizadas:
                linha["aviso"] = "unidade sem endereço cadastrado; a distância não é calculada"
    for linha in relatorio:
        linha.pop("unidade", None)
    return tabelas, relatorio, fora_do_cache

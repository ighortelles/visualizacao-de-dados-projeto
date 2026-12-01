"""Caminhos usados pelo projeto.

Importe estas constantes em notebooks e módulos para evitar caminhos relativos
espalhados pelo código.
"""

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]

SRC_DIR = PROJECT_DIR / "src"
NOTEBOOKS_DIR = PROJECT_DIR / "notebooks"
DOCS_DIR = PROJECT_DIR / "docs"

DATA_DIR = PROJECT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
RAW_INSCRITOS_DIR = RAW_DATA_DIR / "inscritos"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
METADATA_DIR = DATA_DIR / "metadata"

PROJECT_SPECIFICATION_PATH = (
	DOCS_DIR / "specifications" / "2026-2-EspecificacaoProjetoFinal.pdf"
)
CONTROLE_NIGE_PATH = RAW_DATA_DIR / "Controle_NIGE_editado.xlsm"
ENDERECOS_UNIDADES_PATH = RAW_DATA_DIR / "Endereços unidades Pescar(1).xlsx"
INSCRITOS_UNIFICADOS_PATH = PROCESSED_DATA_DIR / "inscritos_unificados.csv"
ENDERECOS_PROCESSADOS_PATH = PROCESSED_DATA_DIR / "enderecos_processados.csv"
CONTROLE_TURMA_PROCESSADO_PATH = PROCESSED_DATA_DIR / "controle_turma_processado.csv"
REGISTRO_DD_PROCESSADO_PATH = PROCESSED_DATA_DIR / "registro_dd_processado.csv"
RAW_EXTERNOS_DIR = RAW_DATA_DIR / "externos"
RAW_UPLOADS_DIR = RAW_DATA_DIR / "uploads"
VULNERABILIDADE_MUNICIPIOS_PATH = PROCESSED_DATA_DIR / "vulnerabilidade_municipios.csv"
DISTANCIAS_INSCRITOS_PATH = PROCESSED_DATA_DIR / "distancias_inscritos.csv"
GEOCODIFICACAO_CACHE_PATH = METADATA_DIR / "geocodificacao_cache.csv"

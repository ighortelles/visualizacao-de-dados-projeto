"""Constantes do pipeline de pré-processamento."""

HEADER_PREFIXES = {
    # Dados pessoais
    "codigo do candidato": "codigo_candidato",
    "idade": "idade_cadastro",
    "qual sua idade": "idade_declarada",
    "data nascimento": "data_nascimento",
    "sexo": "sexo",
    "raca": "raca",
    "telefone": "telefone",
    "deixe um telefone": "telefone_recado",
    "tem deficiencia": "tem_deficiencia",
    "tipo deficiencia": "tipo_deficiencia",
    "descricao deficiencia": "descricao_deficiencia",

    # Dados socioeconômicos e de programas sociais
    "respondeu ao questionario socioeconomico": "respondeu_socioeconomico",
    "como voce conheceu": "canal_conhecimento",
    "renda familiar mensal": "renda_familiar_mensal",
    "quantas pessoas trabalham na sua casa ou possuem renda": "pessoas_com_renda",
    "quantas pessoas trabalham": "pessoas_com_renda",
    "sua familia faz parte": "programa_transferencia_renda",
    "possui cadastro unico": "cadunico",

    # Dados de moradia e localização
    "bairro": "bairro",
    "cidade": "cidade",
    "unidade federativa": "uf",
    "situacao da moradia": "situacao_moradia",
    "a moradia e": "tipo_moradia",
    "qual o tipo de sua moradia": "tipo_moradia",

    # Composição familiar e do domicílio
    "quantas pessoas moram com voce": "moradores_domicilio",
    "quantas pessoas moram": "moradores_domicilio",
    "quantas sao criancas de 0 a 3": "criancas_0_3",
    "quantas criancas de 4 a 12": "criancas_4_12",
    "quantos adolescentes": "adolescentes_13_18",
    "quantos idosos": "idosos_65_mais",
    "quantidade de pessoas deficientes": "pessoas_com_deficiencia_domicilio",
    "grau de parentesco": "parentesco_representante",

    # Dados escolares
    "vida escolar": "estuda_atualmente",
    "ate que ano": "escolaridade",
    "sua escola e": "tipo_escola",
    "qual o nome da sua escola": "nome_escola",
    "horario das aulas": "turno_escolar",

    # Experiência profissional e interesses de formação
    "possui carteira profissional": "possui_ctps",
    "ja fez algum curso": "curso_profissionalizante",
    "ja trabalhou com carteira": "trabalho_formal",
    "ja teve algum trabalho informal": "trabalho_informal",
    "ja foi jovem aprendiz": "jovem_aprendiz",
    "voce ja participou": "participou_pescar",
    "voce gostaria de fazer outros cursos": "interesse_outros_cursos",
}

COLUMNS_TO_DROP = [
    # PII data
    "data_nascimento",
    "telefone",
    "telefone_recado",
    "descricao_deficiencia",

    # Poquíssimos valores existentes
    "tem_deficiencia",
    "tipo_deficiencia",
    "criancas_0_3",
    "criancas_4_12",
    "adolescentes_13_18",
    "idosos_65_mais",
    "pessoas_com_deficiencia_domicilio",
    "parentesco_representante",
    "programa_transferencia_renda",
    "cadunico",
    "situacao_moradia",
    "possui_ctps",
]

BOOLEAN_COLUMNS = [
    "respondeu_socioeconomico",
    "tem_deficiencia",
    "programa_transferencia_renda",
    "cadunico",
    "estuda_atualmente",
    "possui_ctps",
    "curso_profissionalizante",
    "trabalho_formal",
    "trabalho_informal",
    "jovem_aprendiz",
    "participou_pescar",
    "interesse_outros_cursos",
]

NUMERIC_COLUMNS = [
    "idade_cadastro",
    "idade_declarada",
    "moradores_domicilio",
    "criancas_0_3",
    "criancas_4_12",
    "adolescentes_13_18",
    "idosos_65_mais",
    "pessoas_com_deficiencia_domicilio",
    "pessoas_com_renda",
    "renda_familiar_mensal",
]

QUALITY_RULES = {
    "idade_cadastro": (10, 100),
    "moradores_domicilio": (1, 30),
    "pessoas_com_renda": (0, 30),
    "renda_familiar_mensal": (0, 100_000),
}

TIPOS_MORADIA_VALIDOS = (
    "Própria",
    "Financiada",
    "Alugada",
    "Emprestada",
    "Ocupação/Invasão",
    "Não",
    "Instituição/Abrigo",
)

TURNOS_ESCOLARES_VALIDOS = ("Manhã", "Tarde", "Noite", "Integral")

NAO_INFORMADO = "Não informado"


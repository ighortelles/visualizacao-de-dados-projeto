"""Informações descritivas do projeto, sem tabelas ou bases analíticas."""

import streamlit as st


def divisor_centralizado() -> None:
    _, centro, _ = st.columns([1, 2, 1])
    with centro:
        st.divider()


def renderizar_sobre() -> None:
    st.header("O projeto")
    st.markdown(
        """
    Este painel integra um projeto acadêmico da disciplina de **Visualização de Dados da PUCRS**.
    O trabalho organiza e explora informações da Fundação Projeto Pescar para apoiar a compreensão
    do perfil dos inscritos e de sua relação com as unidades e as vagas oferecidas.

    O Projeto Pescar promove formação socioprofissionalizante para adolescentes e jovens em
    situação de vulnerabilidade social, em parceria com empresas e organizações.

    Conheça a iniciativa no [site oficial do Projeto Pescar](https://www.projetopescar.org.br/).
    """
    )
    divisor_centralizado()

    st.header("Objetivos e perguntas de análise")
    st.markdown(
        """
    A solução reúne fontes de diferentes períodos, prepara os dados para comparação e apresenta
    visualizações interativas. O painel de inscrições contempla três frentes:

    - **Perfil dos inscritos:** características sociais, demográficas, escolares e profissionais,
      com comparação entre 2025 e 2026 e entre unidades.
    - **Distância, atratividade e permanência:** distribuição territorial dos candidatos, relação
      entre a distância até as unidades, a concorrência por vagas e a modalidade de formação e,
      como complemento, os meses e motivos de desistências e desligamentos nas turmas.

    - **Vulnerabilidade e presença:** oferta de vagas em municípios com maior concentração de famílias
      em situação de vulnerabilidade, medida pelo Bolsa Família, e relação com a renda declarada
      pelos candidatos.
    """
    )
    divisor_centralizado()

    st.header("Fontes e abrangência dos dados")
    st.markdown(
        """
    **Planilhas de inscritos:** registros de inscrições de 2025 e 2026, com identificação da unidade,
    idade e respostas sobre características demográficas, renda e composição familiar, moradia,
    escolaridade e experiências profissionais. A análise tem foco nas unidades do Rio Grande do Sul.

    **Controle de Turma (NIGE):** informações de ano letivo, unidade, modalidade e vagas, utilizadas
    para relacionar a oferta de formação às inscrições. Na análise de distância e atratividade,
    entram apenas combinações de unidade e ano com correspondência e vagas no Controle de Turma.

    **Endereços das unidades e geolocalização:** dados de localização das unidades e dos bairros dos
    candidatos, usados para estimar distâncias. A geocodificação utiliza OpenStreetMap/Nominatim.

    **Vulnerabilidade por município:** famílias beneficiárias do Bolsa Família, a partir do Portal da
    Transparência, combinadas com a estimativa de população mais recente do IBGE, calculada a
    partir do Censo 2022. O mês de referência
    do Bolsa Família é informado na aba de vulnerabilidade e presença.

    **Atualização dos dados externos:** o botão "Atualizar dados externos", na barra lateral,
    busca o mês mais recente do Bolsa Família, a estimativa de população mais recente do IBGE e
    as coordenadas de bairros
    ainda sem localização. Se uma fonte estiver fora do ar, os dados anteriores são mantidos e o
    painel avisa qual fonte falhou.

    **Envio de planilhas do Pescar:** na barra lateral, é possível enviar planilhas de inscritos
    (uma por unidade e ano, com o nome "<Unidade> <Ano>.xlsx"), o arquivo NIGE ou a planilha de
    endereços das unidades. O painel reconhece o tipo de cada arquivo, arquiva o original como veio
    e aplica o mesmo tratamento da base. Inscritos de uma unidade e ano já existentes substituem os
    anteriores. A versão tratada vale só para a sessão de quem enviou.

    **Registro de desistências e desligamentos (NIGE):** registros mensais de desistências e
    desligamentos nas turmas, com o motivo quando informado. Aparecem na seção de permanência da
    aba de distância, como contagem, porque o arquivo não informa o total de jovens matriculados.
    """
    )
    divisor_centralizado()

    st.header("Preparação dos dados")
    st.markdown(
        """
    As planilhas passam por padronização de nomes de campos, textos e categorias, tratamento de
    valores ausentes e conversão de números e datas. As inscrições são consolidadas, e duplicidades
    são identificadas pela combinação de unidade, ano e código do candidato, mantendo a primeira
    ocorrência encontrada.

    A renda per capita é calculada a partir da renda familiar e do número de moradores. Valores
    fora dos critérios de validação do processamento são tratados como ausentes. A integração
    entre fontes utiliza unidade e ano, com harmonização de nomes de unidades.

    Campos pessoais, como telefones e data completa de nascimento, são removidos na preparação.
    As visualizações do painel apresentam informações agregadas.
    """
    )
    divisor_centralizado()

    st.header("Como interpretar o painel")
    st.markdown(
        """
    - **Barra lateral de filtros:** fica fixa à esquerda e pode ser recolhida. Os filtros gerais
      (anos e unidades) delimitam todas as análises; deixar a seleção de anos vazia inclui todos os
      anos disponíveis, e deixar a de unidades vazia inclui todas as unidades do período. Abaixo
      deles aparecem os filtros da aba aberta, como a modalidade.
    - **Respostas válidas:** os percentuais de características consideram quem respondeu ao campo.
      A cobertura pode variar entre características, unidades e anos.
    - **Mediana:** representa o valor central das respostas válidas ordenadas e é utilizada nos
      indicadores de idade, renda e distância.
    - **Consolidado e comparação por ano:** o consolidado reúne as inscrições do período selecionado;
      a comparação anual apresenta os resultados de cada ano separadamente.
    - **Candidatos por vaga:** relaciona as inscrições às vagas registradas para a unidade e o ano.
      Esse indicador descreve a concorrência, sem representar uma taxa de matrícula.
    - **Vulnerabilidade e presença:** os anos filtram a oferta de vagas; os anos e as unidades filtram
      os candidatos. As cidades e vagas analisadas seguem os estados das unidades presentes nas
      planilhas de inscritos; outros estados entram quando houver planilhas de unidades deles.
    - **Modalidades:** Aprendiz corresponde à formação com contrato remunerado; Social, à formação
      sem remuneração.

    Os filtros afetam as análises do painel de inscrições. Esta aba apresenta informações
    gerais sobre o projeto e suas fontes, independentemente da seleção de filtros.
    """
    )
    divisor_centralizado()

    st.header("Limitações e cuidados de interpretação")
    st.markdown(
        """
    Os registros representam **inscrições de candidatos**, sem vínculo que permita acompanhar sua
    matrícula ou conclusão. Como a deduplicação considera unidade e ano, uma pessoa pode aparecer
    em mais de uma unidade ou período; os totais não representam necessariamente pessoas únicas.

    O preenchimento das planilhas varia entre unidades e períodos. Diferenças no perfil observado
    podem refletir também mudanças na cobertura das respostas. Comparações com poucas respostas
    devem ser interpretadas considerando o tamanho de sua base.

    As distâncias são estimativas **em linha reta entre o centro do bairro e a unidade**. Não
    representam percurso por ruas, tempo de viagem ou condições de transporte. A análise utiliza
    candidatos com localização identificada no nível de bairro. Algumas unidades usam o centro da
    cidade como referência; há também uma divergência conhecida entre o endereço da Sulgás em
    Canoas e o município da turma, Porto Alegre.

    Na análise municipal, a concentração representa famílias beneficiárias do Bolsa Família a cada
    100 habitantes, pela estimativa de população do IBGE. A estimativa é uma projeção feita a
    partir do Censo 2022, menos precisa em cidades pequenas, e as fontes contam unidades diferentes
    (famílias e pessoas); o indicador não representa a proporção de pessoas em situação de
    vulnerabilidade.
    A renda dos candidatos é autodeclarada; os dados municipais são registros administrativos.
    A comparação de renda municipal inclui localidades com pelo menos 30 candidatos com renda
    informada e não estabelece equivalência entre essas duas medidas.

    Os resultados são descritivos. Uma associação entre distância, concorrência e modalidade não
    demonstra que os candidatos escolhem uma unidade por sua remuneração ou aceitam deslocamentos
    maiores por esse motivo.
    """
    )
    divisor_centralizado()

    st.header("Documentação e desenvolvimento")
    st.markdown(
        """
    O projeto utiliza Python, pandas, Plotly e Streamlit. O código, os notebooks de análise e a
    documentação das etapas de preparação estão disponíveis no
    [repositório do projeto](https://github.com/ighortelles/visualizacao-de-dados-projeto).
    """
    )
    divisor_centralizado()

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
    **Dados do Pescar**

    - Os registros são **inscrições**, não matrículas: não há vínculo que permita acompanhar a
      matrícula ou a conclusão de cada candidato.
    - Duplicidades são removidas pela combinação de unidade, ano e código do candidato, mantendo a
      primeira ocorrência. Quem se inscreveu em mais de uma unidade ou ano aparece mais de uma vez; os
      totais não representam necessariamente pessoas únicas.
    - O preenchimento das planilhas varia entre unidades e anos. Diferenças no perfil podem refletir
      também mudanças na cobertura das respostas, e comparações com poucas respostas pedem cautela.
    - 90 candidatos (0,7% dos que informaram o estado) aparecem com estado diferente do da unidade,
      quase sempre por erro de preenchimento: "Porto Alegre do Norte (MT)", por exemplo, aparece 29
      vezes. Os dados foram mantidos como vieram.

    **Recorte por estado**

    - Os estados analisados são os das unidades presentes nas planilhas de inscritos; hoje, só o RS.
      O Controle de Turma registra vagas em outros 10 estados (1.361 das 2.736 vagas de 2025 e 2026),
      que ficam fora da análise de vulnerabilidade até que sejam enviadas planilhas de inscritos
      dessas unidades.

    **Distância**

    - As distâncias são **em linha reta entre o centro do bairro do candidato e a unidade**. Não
      representam percurso por ruas, tempo de viagem ou condições de transporte.
    - A localização vem do OpenStreetMap, e a análise usa só candidatos com bairro localizado. Yara,
      Hub e Instituto Horizonte usam o centro da cidade como referência, e o endereço da Sulgás, em
      Canoas, diverge do município da turma, Porto Alegre.

    **Permanência (Registro DD)**

    - A seção mostra **contagens, não taxas**: o arquivo não informa quantos jovens estavam
      matriculados em cada turma.
    - O arquivo cobre de junho de 2025 a setembro de 2026. O motivo da saída foi informado em 0% dos
      registros de 2025 e em 98% dos de 2026, e 40% dos registros não informam a modalidade.
    - 22 dos 203 registros são de unidades cujo estado não foi identificado no Controle de Turma e
      ficam fora do recorte.

    **Vulnerabilidade: Bolsa Família no lugar do CadÚnico**

    - **Intenção original:** medir a vulnerabilidade de cada cidade pelas famílias do CadÚnico com
      até ½ salário mínimo por pessoa, a mesma régua usada para os candidatos, pela API MiSocial do
      Ministério do Desenvolvimento e Assistência Social.
    - **O que aconteceu:** a API está fora do ar desde 21/10/2026, em manutenção de segurança do
      ministério, assim como o CECAD e o VIS DATA; em 01/12/2026 seguia indisponível. Por isso o
      painel usa as famílias beneficiárias do Bolsa Família.
    - **Impacto no formato dos dados:** o Bolsa Família é um arquivo mensal de pagamentos, com uma
      linha por família e cerca de 330 MB. Ele não traz o código IBGE do município, então a junção com
      a população é feita por nome e UF, e 32 municípios ficam sem correspondência. O arquivo conta
      famílias, sem número de pessoas nem renda.
    - **Impacto na lógica do negócio:** o Bolsa Família cobre só as famílias com até R$ 218 por pessoa
      que recebem o benefício. Ficam de fora as famílias entre R$ 218 e ½ salário mínimo e as que têm
      direito, mas não recebem. Por isso o indicador subestima a vulnerabilidade, e diferenças entre
      cidades podem refletir também a cobertura do programa. Além disso, os candidatos são medidos
      por ½ salário mínimo e as cidades pelo Bolsa Família: são réguas diferentes, e a comparação
      indica tendência, não equivalência.
    - **Evidência:** nos 144 municípios do Pará com cópia da resposta da API de 09/2026 no Internet
      Archive, as contagens das duas fontes tiveram correlação de 0,99. As cidades se ordenam de forma
      parecida, embora os totais sejam diferentes.

    **Indicador municipal**

    - O indicador é o número de famílias no Bolsa Família a cada 100 habitantes, com a estimativa de
      população do IBGE. A estimativa é uma projeção feita a partir do Censo 2022, menos precisa em
      cidades pequenas.
    - Famílias e pessoas são unidades diferentes: o indicador não representa a proporção de pessoas
      em situação de vulnerabilidade.
    - A renda dos candidatos é autodeclarada; os dados municipais são registros administrativos. A
      comparação por cidade inclui só as cidades com 30 ou mais candidatos com renda informada.

    **Publicação e planilhas enviadas**

    - Na versão online, os dados atualizados pelo botão e as planilhas enviadas ficam no servidor só
      até ele reiniciar; depois, volta a valer a base do repositório.
    - As planilhas enviadas valem só na sessão de quem enviou.

    **Interpretação**

    - Os resultados são descritivos. Uma associação entre distância, concorrência e modalidade não
      demonstra que os candidatos escolhem uma unidade pela remuneração ou aceitam deslocamentos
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

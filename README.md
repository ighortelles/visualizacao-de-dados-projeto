![Logo da Fundação Projeto Pescar](docs/images/projeto_pescar_logo.png)

# Fundação Projeto Pescar — Solução de Visualização

Projeto acadêmico da disciplina **Visualização de Dados (98H07-04), da PUCRS**, desenvolvido a partir da especificação do projeto final disponível em [`docs/specifications/2026-2-EspecificacaoProjetoFinal.pdf`](docs/specifications/2026-2-EspecificacaoProjetoFinal.pdf).

O trabalho explora dados dos programas e dos inscritos da Fundação Projeto Pescar, prepara fontes de diferentes períodos para análise e propõe visualizações interativas que apoiem perguntas de negócio. O projeto está na etapa de análise e preparação: os notebooks exploratórios e os pipelines de pré-processamento estão no repositório; o dashboard ainda será especificado e implementado.

## Contexto

O Projeto Pescar é uma iniciativa de formação socioprofissionalizante voltada a adolescentes e jovens, preferencialmente entre 14 e 19 anos, em situação de vulnerabilidade social. Em parceria com empresas e organizações, a Fundação oferece cursos gratuitos em diferentes regiões do Brasil. A formação combina conteúdos profissionais com desenvolvimento pessoal, social e cidadão.

O desafio de visualização é organizar dados distribuídos em planilhas e períodos diferentes para permitir comparações, explorar padrões e apoiar a tomada de decisão. Mais informações institucionais estão no [site da Fundação Projeto Pescar](https://www.projetopescar.org.br/fundacao-projeto-pescar).

## Objetivos do projeto

Os objetivos definidos para o trabalho são:

- Entender e organizar as planilhas fornecidas.
- Identificar indicadores relevantes e analisar a qualidade dos dados.
- Limpar, transformar e integrar fontes heterogêneas, preservando uma estrutura reutilizável para novos períodos.
- Formular perguntas de negócio a partir das necessidades da Fundação e das informações disponíveis.
- Projetar e implementar visualizações e dashboards interativos para análise temporal e comparativa.
- Avaliar se as visualizações permitem responder às perguntas e interpretar os resultados.

O enunciado divide o trabalho em duas partes, alinhadas às etapas de entendimento do negócio e dos dados, preparação, projeto, implementação e avaliação. A Parte I concentra-se na análise, preparação e especificação da solução. A Parte II implementa, testa e valida o dashboard.

### Situação atual

| Frente | Situação registrada neste repositório |
|---|---|
| Inventário e análise exploratória das fontes | Documentados no notebook 01. |
| Pipelines e exportação dos quatro datasets | Implementados em `src/preprocess/` e executados pelo notebook 02. |
| Análise dos dados processados | Gráficos Plotly e tabelas estão no notebook 03. |
| Perguntas de negócio | Uma pergunta está registrada no notebook; este README sugere outras para chegar ao mínimo de três exigido. A seleção final ainda precisa ser confirmada. |
| Ambiente gratuito para o dashboard | A escolher e justificar. |
| Dashboard, avaliação, publicação e relatório final | Ainda não implementados neste repositório. |

## Perguntas de negócio

O notebook 03 registra atualmente esta pergunta exploratória:

1. Qual é o perfil social, demográfico, escolar e profissional predominante entre os inscritos? Esse perfil varia entre anos e unidades? Quais características estão associadas às diferenças observadas?

O enunciado exige **no mínimo três perguntas de negócio**. As questões abaixo são propostas de trabalho, derivadas das fontes disponíveis, e ainda precisam ser discutidas e confirmadas pelo grupo:

2. Como a distribuição dos inscritos por cidade e estado se relaciona à localização e à situação das unidades da Fundação?
3. Como variam, por ano letivo e modalidade, o número de turmas, as vagas oferecidas e as matrículas registradas?
4. Como os registros de desistência e desligamento, incluindo seus motivos e meses de ocorrência, variam entre anos, unidades e modalidades?

As perguntas finais devem ser delimitadas de acordo com a qualidade, a cobertura e a possibilidade de integração das fontes. Por exemplo, a análise de desistências não deve ser apresentada como taxa sem um denominador confiável de jovens matriculados e expostos ao risco de desistência.

## Fontes de dados

Os arquivos originais estão em `data/raw/`. Os notebooks tratam essas fontes como entrada e não as alteram. Os arquivos processados são gravados em `data/processed/`.

| Dataset | Fonte original | Estrutura observada | Arquivo processado |
|---|---|---|---|
| Inscritos | 53 planilhas `.xlsx`, nomeadas principalmente como `<unidade> <ano>.xlsx` | O notebook de dados brutos registra 12.782 linhas, 51 cabeçalhos distintos e esquemas com 26 a 39 colunas. As planilhas têm perguntas repetidas com cabeçalhos diferentes e algumas colunas aparecem em poucos arquivos. | `inscritos_unificados.csv` |
| Endereços | `Endereços unidades Pescar(1).xlsx` | A exploração registra 110 linhas e 10 colunas com situação da unidade e componentes do endereço. | `enderecos_processados.csv` |
| Controle de Turma | Aba “Controle de Turma” de `Controle_NIGE_editado.xlsm` | A exploração registra 145 linhas e 29 colunas com modalidade, ano letivo, curso, datas, localidade, vagas e matrículas. | `controle_turma_processado.csv` |
| Registro DD | Aba “Registro DD” de `Controle_NIGE_editado.xlsm` | A exploração registra 204 linhas e 12 colunas com registros de desistência e desligamento. A primeira linha é agregada e removida no pré-processamento. | `registro_dd_processado.csv` |

No snapshot processado analisado pelos notebooks, há 12.618 registros de inscritos, 102 endereços, 145 turmas e 203 registros DD. Esses números descrevem os arquivos disponíveis neste momento e podem mudar quando novas planilhas forem incluídas ou as regras de limpeza forem atualizadas.

### Campos e conteúdo principal

- **Inscritos:** unidade e ano da inscrição, código do candidato, idade cadastrada e declarada, sexo, raça/cor, bairro, cidade e UF; composição e renda familiar; tipo de moradia; situação escolar, escolaridade, escola e turno; experiência de trabalho e participação em cursos ou no Projeto Pescar.
- **Endereços:** status e nome da unidade, CEP, tipo e nome do logradouro, número, complemento, bairro, cidade e estado. O pré-processamento também extrai cidade e UF que apareçam ao final do nome da unidade, permitindo comparar os valores extraídos com as colunas originais.
- **Controle de Turma:** modalidade, ano letivo e semestre, coordenação e educador social, unidade, curso, carga horária, jornada, turno, datas de início e término, município e UF, vagas, matrículas e contagens de jovens.
- **Registro DD:** ano, semestre e mês, modalidade, unidade, coordenador, data de registro, matrícula, motivo e campos de desistência e desligamento.

### Dados externos de vulnerabilidade

A pergunta sobre a presença do Pescar em municípios com maior vulnerabilidade social usa duas fontes públicas, reunidas por `src/preprocess/vulnerabilidade_municipal.py` em `data/processed/vulnerabilidade_municipios.csv`, com uma linha por município.

| Dado | Fonte | Uso |
|---|---|---|
| Famílias beneficiárias do Bolsa Família em 09/2026 | Portal da Transparência (CGU), arquivo mensal de pagamentos | Famílias em situação de vulnerabilidade por município. O arquivo, de cerca de 330 MB, fica em `data/raw/externos/`; só a contagem por município vai para o CSV. |
| População residente do Censo 2022 | IBGE/SIDRA, tabela 4714 | Tamanho da cidade e denominador do indicador: famílias no Bolsa Família a cada 100 habitantes. |

As famílias do Bolsa Família são selecionadas no CadÚnico, entre as que têm renda per capita de até R$ 218. As duas fontes são unidas por nome do município e UF; os poucos municípios com grafia diferente entre elas ficam fora da análise.

## Análise exploratória

Os notebooks estão organizados por etapa:

### 01. Dados brutos

[`notebooks/01_analise_exploratoria_dados_brutos.ipynb`](notebooks/01_analise_exploratoria_dados_brutos.ipynb) inspeciona os arquivos originais, os cabeçalhos, a cobertura e os valores de cada fonte. A exploração identifica, entre outros pontos:

- Variação de nomes e quantidade de colunas entre planilhas de inscritos, incluindo perguntas equivalentes com cabeçalhos diferentes e campos sem identificação clara.
- Campos pouco preenchidos ou específicos de poucos arquivos, que precisam ser avaliados pelo significado antes de serem removidos ou mantidos.
- Campos de endereço que devem ser lidos como texto, como CEP e número, e ausência frequente de complemento.
- Problemas de consistência em Controle de Turma, como grafias diferentes para carga horária diária e uma linha inicial agregada com 370 matrículas e zero vagas.
- Ausências relevantes em data, matrícula e motivo em Registro DD, além de valores atípicos em modalidade e uma linha inicial agregada.

### 02. Pré-processamento

[`notebooks/02_preprocessamento.ipynb`](notebooks/02_preprocessamento.ipynb) documenta e executa os pipelines de `src/preprocess/`. Os resultados são exportados para `data/processed/`.

**Inscritos** — `preprocess_registrations` reúne os arquivos em ordem alfabética, extrai unidade e ano do nome do arquivo, harmoniza cabeçalhos e preserva arquivo e aba de origem. Padroniza textos e respostas binárias, interpreta números em formato brasileiro, trata categorias de sexo e raça/cor, valida UF, moradia, escolaridade e turno, converte data de nascimento em ano e calcula renda per capita. Valores fora das faixas definidas para idade, moradores, pessoas com renda e renda mensal passam a nulos. Registros com a mesma combinação de `unidade`, `ano_inscricao` e `codigo_candidato` são considerados o mesmo candidato; mantém-se a primeira ocorrência. A grafia de ausência é padronizada como `Não informado`.

Campos pessoais ou sensíveis, como data completa de nascimento, telefones e descrição livre de deficiência, são removidos. A informação do ano de nascimento é preservada. Algumas colunas de baixa cobertura também são removidas conforme as regras documentadas no notebook 02. O código do candidato permanece na tabela processada para permitir a deduplicação e deve ser tratado como identificador no uso e compartilhamento dos dados.

**Endereços** — `preprocess_addresses` padroniza os cabeçalhos, remove espaços excedentes no início e no fim e consolida espaços repetidos em todas as colunas textuais, remove duplicatas e descarta registros sem nome de unidade, CEP ou logradouro. Quando possível, separa cidade e UF do final do nome da unidade. Valores ausentes continuam nulos.

**Controle de Turma** — `preprocess_control_turma` padroniza cabeçalhos, uniformiza categorias em maiúsculas, harmoniza formatos de carga horária diária e códigos de grade curricular, e converte datas para tipo data.

**Registro DD** — `preprocess_registro_dd` remove a primeira linha agregada, padroniza cabeçalhos, preserva número de matrícula como texto e converte a data de registro. Os demais campos permanecem como recebidos.

### 03. Dados processados

[`notebooks/03_analise_exploratoria_dados_processados.ipynb`](notebooks/03_analise_exploratoria_dados_processados.ipynb) lê os quatro CSVs processados e apresenta tabelas de cobertura e valores ausentes, além de gráficos interativos com Plotly.

- **Inscritos:** volume por ano, comparação por unidade, sexo, raça/cor, idade e cidade; perfil familiar, escolar e profissional; renda mensal e per capita. Os gráficos comparativos distinguem 2025 de 2026. Nos histogramas de idade, os bins são comuns e sobrepostos.
- **Endereços:** situação ativa/inativa, distribuição por estado, cidades com mais unidades, tipo de logradouro e divergências entre cidade/UF do endereço e cidade/UF extraídas do nome da unidade.
- **Controle de Turma:** turmas por ano e modalidade, situação, comparação entre vagas e matrículas, relação vagas/matrículas por turma e cursos com mais turmas.
- **Registro DD:** registros por mês e ano, motivos mais frequentes, distribuição dos valores registrados em desistência e registros marcados como desligamento.

As visualizações nos notebooks apoiam exploração por hover, legenda e zoom. Elas ainda não estão organizadas em um dashboard publicado.

## Cuidados e limitações conhecidos

O mesmo conteúdo aparece no painel, na aba "Sobre o projeto e os dados".

### Dados do Pescar

- Os registros são **inscrições**, não matrículas: não há vínculo que permita acompanhar a matrícula ou a conclusão de cada candidato.
- Duplicidades são removidas pela combinação de unidade, ano e código do candidato, mantendo a primeira ocorrência. Quem se inscreveu em mais de uma unidade ou ano aparece mais de uma vez; os totais não representam necessariamente pessoas únicas.
- O preenchimento das planilhas varia entre unidades e anos. Diferenças no perfil podem refletir também mudanças na cobertura das respostas, e comparações com poucas respostas pedem cautela.
- 90 candidatos (0,7% dos que informaram o estado) aparecem com estado diferente do da unidade, quase sempre por erro de preenchimento: "Porto Alegre do Norte (MT)", por exemplo, aparece 29 vezes. Os dados foram mantidos como vieram.

### Recorte por estado

- Os estados analisados são os das unidades presentes nas planilhas de inscritos; hoje, só o RS. O Controle de Turma registra vagas em outros 10 estados (1.361 das 2.736 vagas de 2025 e 2026), que ficam fora da análise de vulnerabilidade até que sejam enviadas planilhas de inscritos dessas unidades.

### Distância

- As distâncias são **em linha reta entre o centro do bairro do candidato e a unidade**. Não representam percurso por ruas, tempo de viagem ou condições de transporte.
- A localização vem do OpenStreetMap, e a análise usa só candidatos com bairro localizado. Yara, Hub e Instituto Horizonte usam o centro da cidade como referência, e o endereço da Sulgás, em Canoas, diverge do município da turma, Porto Alegre.

### Permanência (Registro DD)

- A seção mostra **contagens, não taxas**: o arquivo não informa quantos jovens estavam matriculados em cada turma.
- O arquivo cobre de junho de 2025 a setembro de 2026. O motivo da saída foi informado em 0% dos registros de 2025 e em 98% dos de 2026, e 40% dos registros não informam a modalidade.
- 22 dos 203 registros são de unidades cujo estado não foi identificado no Controle de Turma e ficam fora do recorte.

### Vulnerabilidade: Bolsa Família no lugar do CadÚnico

- **Intenção original:** medir a vulnerabilidade de cada cidade pelas famílias do CadÚnico com até ½ salário mínimo por pessoa, a mesma régua usada para os candidatos, pela API MiSocial do Ministério do Desenvolvimento e Assistência Social.
- **O que aconteceu:** a API está fora do ar desde 21/10/2026, em manutenção de segurança do ministério, assim como o CECAD e o VIS DATA; em 01/12/2026 seguia indisponível. Por isso o painel usa as famílias beneficiárias do Bolsa Família.
- **Impacto no formato dos dados:** o Bolsa Família é um arquivo mensal de pagamentos, com uma linha por família e cerca de 330 MB. Ele não traz o código IBGE do município, então a junção com a população é feita por nome e UF, e 32 municípios ficam sem correspondência. O arquivo conta famílias, sem número de pessoas nem renda.
- **Impacto na lógica do negócio:** o Bolsa Família cobre só as famílias com até R$ 218 por pessoa que recebem o benefício. Ficam de fora as famílias entre R$ 218 e ½ salário mínimo e as que têm direito, mas não recebem. Por isso o indicador subestima a vulnerabilidade, e diferenças entre cidades podem refletir também a cobertura do programa. Além disso, os candidatos são medidos por ½ salário mínimo e as cidades pelo Bolsa Família: são réguas diferentes, e a comparação indica tendência, não equivalência.
- **Evidência:** nos 144 municípios do Pará com cópia da resposta da API de 09/2026 no Internet Archive, as contagens das duas fontes tiveram correlação de 0,99. As cidades se ordenam de forma parecida, embora os totais sejam diferentes.

### Indicador municipal

- O indicador é o número de famílias no Bolsa Família a cada 100 habitantes, com a estimativa de população do IBGE. A estimativa é uma projeção feita a partir do Censo 2022, menos precisa em cidades pequenas.
- Famílias e pessoas são unidades diferentes: o indicador não representa a proporção de pessoas em situação de vulnerabilidade.
- A renda dos candidatos é autodeclarada; os dados municipais são registros administrativos. A comparação por cidade inclui só as cidades com 30 ou mais candidatos com renda informada.

### Publicação e planilhas enviadas

- Na versão online, os dados atualizados pelo botão e as planilhas enviadas ficam no servidor só até ele reiniciar; depois, volta a valer a base do repositório.
- As planilhas enviadas valem só na sessão de quem enviou.

### Interpretação

- Os resultados são descritivos. Uma associação entre distância, concorrência e modalidade não demonstra que os candidatos escolhem uma unidade pela remuneração ou aceitam deslocamentos maiores por esse motivo.

## Proposta inicial de visualizações para o dashboard

A especificação exige escolher diferentes formas de visualização, justificar sua adequação às perguntas e indicar dados e interações. A tabela abaixo registra uma direção inicial; as escolhas devem ser confirmadas e refinadas antes da implementação.

| Pergunta/tema | Dados | Representações iniciais | Interações a especificar |
|---|---|---|---|
| Perfil e mudanças entre períodos | Inscritos, ano, unidade e atributos demográficos, escolares e familiares | Gráficos de barras agrupadas, histogramas sobrepostos e boxplots | Filtros por ano e unidade; hover para valores; comparação de distribuições |
| Cobertura territorial das unidades e inscritos | Endereços e localidade dos inscritos | Barras por UF/cidade; mapa somente se houver geocodificação validada | Filtros por status, estado e cidade; seleção coordenada entre vistas |
| Oferta e preenchimento das turmas | Controle de Turma: ano letivo, modalidade, vagas, matrículas, curso e unidade | Séries temporais ou small multiples, barras comparativas e dispersão vagas versus matrículas | Filtros por período, modalidade, unidade e curso; destaque de turmas com vagas e matrículas divergentes |
| Desistências e desligamentos | Registro DD: mês, ano, motivo, unidade e modalidade | Barras por período e motivo; calendar heatmap se a cobertura temporal permitir | Filtros por ano, unidade e modalidade; inspeção de motivos e registros |

## Requisitos do enunciado e entregáveis

O trabalho é desenvolvido em grupo de 3 a 4 alunos. O ambiente de desenvolvimento do dashboard deve ser gratuito, por exemplo Streamlit ou Dash; a escolha ainda não está registrada como decisão final neste repositório.

### Parte I — análise e proposta

O relatório escrito deve conter, cada item sob seu próprio título:

1. Nomes dos integrantes do grupo.
2. Descrição dos conjuntos de dados, insights da análise exploratória visual, enriquecimento realizado (se houver) e pré-processamento, incluindo integração das planilhas.
3. Pelo menos três perguntas de negócio.
4. Ambiente de desenvolvimento escolhido e justificativa.
5. Visualizações e interações que serão implementadas, a pergunta que cada uma responde, dados utilizados e justificativa da escolha.

O enunciado pede um documento objetivo, não uma apresentação de slides. Recomenda página A4 retrato, uma coluna, fonte 12, espaçamento simples e títulos maiores em negrito. Também prevê um pitch de 10 a 12 minutos sobre análise, preparação, perguntas e solução proposta.

### Parte II — implementação e avaliação

O dashboard deverá organizar as visualizações e interações de forma efetiva e intuitiva, responder às perguntas definidas na Parte I e ser testado e avaliado. A solução deverá ser publicada online, com o código no GitHub e os links incluídos no relatório. O relatório da Parte II deve incluir:

1. Nomes dos integrantes.
2. Visualizações e interações implementadas e padrões de design utilizados.
3. Análises, respostas às perguntas de negócio e insights obtidos com a solução.
4. Benefícios, limitações e melhorias futuras.
5. Links para a solução online e para o código no GitHub.

Também está previsto um pitch de 10 a 12 minutos, apresentando funcionamento, vantagens, inovação, resultados e limitações. O enunciado da disciplina registra checkpoints em 01/10/2026 e 12/11/2026, e entregas/apresentações das Partes I e II em 15/10/2026 e 01/12/2026, respectivamente.

## Como executar localmente

### Pré-requisitos

- Python 3.13 ou superior.
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) para instalar as dependências do projeto.
- Um editor com suporte a Jupyter, como Visual Studio Code com a extensão Jupyter.

### Configuração

Clone o repositório e entre na pasta do projeto:

```bash
git clone git@github.com:ighortelles/visualizacao-de-dados-projeto.git
cd visualizacao-de-dados-projeto
```

Crie ou sincronize o ambiente virtual a partir de `pyproject.toml` e `uv.lock`:

```bash
uv sync
```

Abra a pasta no editor, selecione o interpretador de `.venv` e execute as células dos notebooks na ordem:

1. `notebooks/01_analise_exploratoria_dados_brutos.ipynb` — inspeciona as fontes originais.
2. `notebooks/02_preprocessamento.ipynb` — executa os pipelines e atualiza os CSVs em `data/processed/`.
3. `notebooks/03_analise_exploratoria_dados_processados.ipynb` — analisa os CSVs processados. Execute depois do notebook 02.
4. `notebooks/04_perguntas_negocio.ipynb` — responde às perguntas de negócio. Usa `data/processed/distancias_inscritos.csv`, gerado por `add_distance_to_unit` em `src/preprocess/geolocalizacao.py` (geocodificação via Nominatim, com cache em `data/metadata/geocodificacao_cache.csv`).

Os notebooks calculam os caminhos do projeto por meio de `src/utils/paths.py`; podem ser abertos a partir da raiz do repositório ou da pasta `notebooks`.

### Dashboard

Na raiz do repositório:

```bash
uv run streamlit run app/streamlit_app.py
```

O dashboard abre em `http://localhost:8501` e lê apenas os CSVs de `data/processed/`.

Para atualizar os dados externos de vulnerabilidade usados na aba "Vulnerabilidade e presença":

```bash
uv run python src/preprocess/vulnerabilidade_municipal.py
```

### Acesso online

O dashboard ainda não foi publicado. O link da aplicação será acrescentado quando houver uma versão disponível.

## Estrutura do repositório

```text
data/
  metadata/       # metadados auxiliares para inspeção
  processed/      # CSVs gerados pelos pipelines
  raw/            # planilhas originais
docs/
  images/         # imagens usadas na documentação
  specifications/ # enunciado do projeto final
notebooks/
  01_analise_exploratoria_dados_brutos.ipynb
  02_preprocessamento.ipynb
  03_analise_exploratoria_dados_processados.ipynb
src/
  preprocess/     # transformação e integração das fontes
  utils/          # caminhos compartilhados do projeto
pyproject.toml    # dependências e configuração de ferramentas
uv.lock           # versões resolvidas das dependências
```

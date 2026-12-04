# Estratégia para o 1º lugar · Study-a-thon RWE Brasil 2026

> Documento de trabalho da equipe. Resume a pesquisa sobre competições parecidas, o que o edital permite,
> as 5 perguntas de treino e os paralelos com genética. Atualizado em 04/12/2026.

---

## 1. O que aprendemos com competições parecidas

Esta é a **1ª edição** do Study-a-thon da Dasa: não existem vencedores anteriores para copiar. Também não
encontramos uma lista pública de vencedores de competições com DATASUS e doença cardiovascular. Os
modelos mais próximos são estes:

### 1.1 Study-a-thons da OHDSI/EHDEN (o formato que inspirou o nome)
- Um estudo de 2022 (JAMIA Open) analisou **6 study-a-thons** realizados desde 2017. O primeiro, em Oxford (2018),
  reuniu cerca de 40 especialistas por **uma semana** e comparou prótese parcial × total de joelho. O resultado foi
  **publicado na *Lancet Rheumatology***. O study-a-thon de COVID-19 (2020) teve mais de 330 participantes de 30 países
  e gerou 10 estudos publicados até 2021.
- **O que eles entregavam:** um **protocolo pré-especificado** (pergunta, definição de caso, desfecho, análise),
  execução rápida, **diagnósticos e análises de sensibilidade**, e um texto pronto para submeter.
- **Lição para nós:** os vencedores desse formato não são os que fazem "mais gráficos", e sim os que chegam ao
  fim com **pergunta clara + método defensável + resultado publicável**. Escrever o protocolo nas primeiras horas
  é o que separa os melhores trabalhos.

### 1.2 Datathon de Dados Abertos de Saúde Pública (Brasil, c. 2018)
- Teve 574 participantes. A equipe vencedora (Sociedade dos Dados, DF) analisou a **cobertura vacinal contra o HPV**. Também se
  destacaram trabalhos sobre suicídio, diabetes e atenção básica.
- **Lição:** venceu um tema com **política pública clara** (vacina) e **recomendação acionável**: quem é o gestor,
  o que ele deve fazer amanhã.

### 1.3 Hackathons de saúde na América Latina (Harvard HSIL)
- As equipes premiadas na trilha cardiovascular propuseram **soluções implementáveis**, como adesão a medicamento e
  diagnóstico precoce.
- **Lição:** a banca valoriza o **"e daí?"**: o achado precisa virar uma ação.

### 1.4 O que a literatura recente já fez (para não repetir e para se diferenciar)
- **Já bem explorado:** tendências de mortalidade cardiovascular por região/UF (2010–2023; 2003–2023 com análise
  espacial), carga de doença cardiovascular 1996–2023 com ênfase em IAM, mortalidade por IAM dentro e fora do hospital nas capitais
  (2007–2016: **41,7% fora do hospital**), óbitos domiciliares na pandemia em Belo Horizonte.
- **Lacunas que encontramos:** não achamos análise **nacional** da **letalidade hospitalar do IAM no SIH** nem do
  **acesso à reperfusão (angioplastia) por região**. A carga de dados é viável para nós (já temos o SIH com o
  procedimento realizado). → **Pergunta 1.**

### 1.5 Como transformar isso em pontos (critérios do edital, de 0 a 10 cada; o texto fala em seis, a tabela lista sete)

| Critério | O que faz a nota 10 | Nossa tática |
|---|---|---|
| Pergunta | Relevante, delimitada, com impacto no SUS | PICOT + "quem decide o quê" com o achado |
| Dados e método | Rigor, vieses reconhecidos, reprodutível | Padronização por idade, quase-Poisson, **2 análises de sensibilidade**, código aberto |
| Achados | Coerentes, originais, úteis | 1 achado principal com IC 95% + 1 número de impacto (vidas ou R$) |
| Dashboard | Claro, interativo, boa experiência | Pronto antes do sprint; só adaptamos ao recorte. Aba de **cenários** é o diferencial |
| Equipe | Competências complementares | Clínico + dados + epidemio/estatística + comunicação |
| Apresentação | Clara, próximos passos | Roteiro pronto (`modelos/04_...`), demo ensaiada, plano B em vídeo |
| Perguntas e respostas | Segurança | Banco de perguntas prováveis com respostas prontas, treinado em voz alta |

---

## 2. Podemos usar outros dados?

**Regra do edital (item 1.4):** "As equipes participantes trabalharão **exclusivamente com bases de dados públicas
disponibilizadas pelo DATASUS**". Pode ser a base da Precision Data ou o acesso direto (ex.: PySUS).

| Fonte | Pode? | Observação |
|---|---|---|
| SIM, SIH, SINASC, CNES, SIA, SINAN | ✅ Sim | São do DATASUS |
| População do IBGE **disponibilizada pelo DATASUS** (projeções, Censo) | ✅ Sim | É o que usamos como denominador |
| Indicadores do Censo no FTP do DATASUS (renda, alfabetização 1991–2010) | ✅ Provavelmente | Estão no DATASUS; confirmar com a organização |
| Vigitel, PNS, GBD, IBGE direto, ANS (planos de saúde) | ⚠️ Só como **contexto** | Citar na introdução ou discussão, **não** como dado da análise, salvo autorização |
| Dados genéticos, prontuários, dados privados | ❌ Não | Fora do escopo e da regra |

**Ação:** na abertura (ou no WhatsApp oficial), perguntar à Comissão: *"Podemos usar dados públicos complementares
(ex.: IBGE, ANS) como covariáveis, ou apenas DATASUS?"* (item 8.7: casos omissos são decididos pela Comissão).
Até a resposta, **todo o plano usa só DATASUS**.

---

## 3. Dados que estamos baixando (todos do DATASUS)

| Base | Recorte | Período | Para quê |
|---|---|---|---|
| **SIM** (óbitos) | **Todas as causas** | 2015–2024 | Causas competidoras (COVID-19), códigos mal definidos, Chagas, falciforme, diabetes, morte fora do hospital |
| **SIH** (internações) | Capítulo IX + Chagas (B57), falciforme (D57), diabetes (E10–E14), dislipidemias (E78), DRC (N18), cardiopatias congênitas (Q20–Q28) | 2019–2025 | Letalidade, procedimentos (angioplastia), custo, UTI |
| **SINASC** (nascidos vivos) | Anomalias congênitas + total de nascidos | 2013–2022 | Cardiopatia congênita e síndrome de Down ao nascer |
| **População** | UF × sexo × idade (IBGE, via DATASUS) | 2010–2030 | Denominador e projeções |

**Próximos candidatos (baixar se a pergunta pedir):**
- **CNES**: leitos de UTI, serviços habilitados em alta complexidade cardiovascular e hemodinâmica por UF/município
  (oferta × desfecho).
- **SIA/APAC**: terapia renal substitutiva (DRC → risco cardiovascular) e procedimentos ambulatoriais de alta complexidade.
- **Indicadores do Censo no FTP do DATASUS** (renda/alfabetização municipal) como proxy socioeconômico.

---

## 4. Genética: paralelos que valem ouro (e que conversam com a Dasa)

O DATASUS **não tem dado genético**. Mas várias doenças cardiovasculares têm forte componente hereditário e
aparecem nos registros. Isso permite **estudar o fenótipo populacional** e propor, como próximo passo, **rastreamento
genético direcionado**. É um gancho natural para a organizadora: a Dasa tem uma área de genômica, e um cardiologista da
Dasa Genômica defende em entrevistas a investigação genética quando há histórico familiar.

| Condição genética | O que se sabe | O que dá para medir no DATASUS | Paralelo / próximo passo |
|---|---|---|---|
| **Hipercolesterolemia familiar (HF)** | Cerca de 1 em 250 no mundo; ELSA-Brasil estima 1 em 263 com critério clínico (cerca de 760 mil brasileiros). O HipercolBrasil já identificou mais de 2.000 portadores de variantes, e há **agrupamentos geográficos** em municípios pequenos | **IAM precoce** (homens <55, mulheres <65): tendência e municípios com excesso. E78.0 quase não aparece (subdiagnóstico) | Municípios com excesso de IAM precoce → candidatos a **rastreamento em cascata** (Pergunta 4) |
| **Cardiopatias congênitas** (Q20–Q28) | Cerca de 1% dos nascidos no mundo; maior na síndrome de Down | SINASC: prevalência **registrada** ao nascer por UF; SIH: cirurgias; SIM: óbitos infantis | Diferença entre esperado e registrado = **subdiagnóstico** → teste do coraçãozinho (Pergunta 5) |
| **Doença falciforme** (D57) | Hereditária, mais frequente na população negra; causa **AVC na infância** | SIH D57 (151 mil internações 2008–2022, segundo a literatura); AVC em crianças e adolescentes | Doppler transcraniano para prevenção primária de AVC |
| **Cardiomiopatias hereditárias / morte súbita no jovem** | Até 40% das cardiomiopatias dilatadas têm variante patogênica | SIM: I42, I46, I49 e R96/R98 em 1–39 anos | Investigação familiar após morte súbita em jovem |
| **Doença de Chagas** (B57.2) | Infecciosa, não genética, mas negligenciada; SaMi-Trop estima **54% de sub-registro** de óbitos | SIM/SIH B57.2 por UF e tendência | Pode virar pergunta de "doença esquecida" |

⚠️ **Cuidado com raça/cor:** diferenças por raça/cor no Brasil refletem sobretudo **determinantes sociais** e acesso.
Não atribua a genética sem dado genético. A banca pode testar isso.

---

## 5. As 5 perguntas de treino (vamos aprofundar uma por uma)

Critérios usados na escolha: relevância para o SUS, ineditismo frente à literatura, viabilidade em 3 dias com
DATASUS, potencial de dashboard com cenários e de "história" na apresentação.

### P1 · Infarto no SUS: onde se morre mais no hospital, e o acesso à angioplastia explica?
- **P:** internações por IAM (I21–I22) no SUS, adultos · **I:** residir em UF/região com menor uso de angioplastia
  · **C:** UFs com maior uso · **O:** letalidade hospitalar padronizada por idade e sexo; % de angioplastia
  · **T:** 2019–2025
- **Por que pode vencer:** lacuna na literatura (não achamos análise nacional pelo SIH), mensagem acionável
  (rede de reperfusão e linha de cuidado do IAM) e cenário poderoso: "se todas as UFs tivessem a taxa de angioplastia do
  melhor quartil, X mortes a menos".
- **Base:** SIH (`PROC_REA` grupo 0406030… intervenção coronariana; `MORTE`; `UTI`; `CAR_INT`).
- **Análise:** letalidade ajustada (Poisson com offset de internações), razão de letalidade por região, correlação
  ecológica entre % de angioplastia e letalidade, tendência 2019–2025.

### P2 · Morrer antes de chegar: o óbito cardiovascular fora do hospital
- **P:** óbitos por IAM e AVC · **I:** Norte/Nordeste, municípios do interior, idosos · **C:** Sudeste/Sul
  · **O:** % de óbitos em domicílio ou via pública · **T:** 2015–2024
- **Por que pode vencer:** amplia para o país inteiro e para 2024 um achado conhecido só nas capitais (41,7%
  fora do hospital entre 2007 e 2016). Conversa com o SAMU e o acesso.
- **Base:** SIM (`LOCOCOR`, `CODMUNRES`, idade, escolaridade).
- **Análise:** proporções ajustadas (regressão de Poisson/log-binomial), tendência, mapa.

### P3 · A pandemia e o coração: quanto cuidado cardiovascular se perdeu e se recuperou?
- **P:** brasileiros com 40 anos ou mais · **I:** período pandêmico (mar/2020–dez/2021) · **C:** tendência esperada pré-pandemia
  · **O:** internações por IAM/AVC (SIH), óbitos cardiovasculares em domicílio (SIM) · **T:** 2015/2019–2024
- **Por que pode vencer:** a série interrompida é um método elegante e já está implementado; mostra o
  **"déficit de cuidado"** e se houve recuperação (2022–2024), algo pouco publicado.
- **Base:** SIM (todas as causas, para separar COVID-19) + SIH.
- **Análise:** `analise.serie_interrompida()` com sazonalidade; excesso observado − esperado.

### P4 · Infarto precoce como pista de hipercolesterolemia familiar (paralelo genético)
- **P:** residentes no Brasil · **I:** municípios/UFs com excesso de IAM precoce (homens <55, mulheres <65)
  · **C:** média nacional esperada para idade e sexo · **O:** razão de mortalidade/internação padronizada (SMR)
  · **T:** 2015–2024
- **Por que pode vencer:** original, conecta RWE com **genômica** (gancho com a Dasa) e propõe uma política concreta:
  rastreamento em cascata **direcionado** onde há excesso, como o HipercolBrasil fez com municípios pequenos.
- **Base:** SIM + SIH (microdados por município).
- **Análise:** padronização indireta (SMR) por município, suavização bayesiana empírica, mapa de excesso.

### P5 · Cardiopatia congênita: o Brasil está deixando de diagnosticar ao nascer?
- **P:** nascidos vivos no Brasil · **I:** UFs/regiões · **C:** prevalência esperada (cerca de 1% na literatura) e
  melhores UFs · **O:** prevalência registrada de Q20–Q28 no SINASC; Down com cardiopatia; óbitos infantis por
  Q20–Q28 · **T:** 2013–2022
- **Por que pode vencer:** tema genético e pediátrico pouco explorado no evento; mensagem forte
  ("X mil bebês por ano sem diagnóstico registrado"); política clara (teste do coraçãozinho, rede de cirurgia
  cardíaca pediátrica).
- **Base:** SINASC + SIM (óbitos <1 ano por Q20–Q28) + SIH (internações Q20–Q28).
- **Análise:** prevalência por 10 mil nascidos com IC; razão registrado/esperado; tendência; mortalidade infantil.

**Ideias reserva:** Chagas como cardiopatia negligenciada; AVC na doença falciforme; qualidade da certificação
(códigos-lixo) como análise de sensibilidade transversal a qualquer pergunta.

---

## 6. Fontes consultadas
- Evaluating a novel approach to stimulate open science collaborations: a case series of "study-a-thon" events within the OHDSI and European IMI communities. JAMIA Open, 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC9670330/
- Global OHDSI COVID-19 study-a-thon. https://aws.amazon.com/blogs/industries/global-ohdsi-covid-19-study-a-thon-produces-important-insights
- Datathon de saúde pública: análise sobre HPV vence (Metrópoles). https://www.metropoles.com/distrito-federal/ciencia-e-tecnologia-df/analise-sobre-virus-hpv-vence-primeiro-datathon-de-saude-publica
- Datathon registra 574 competidores (CONASS). https://www.conass.org.br/datathon-desafio-de-dados-da-saude-publica-no-brasil-registra-574-competidores-de-todo-pais/
- HSIL Hackathon (Harvard). https://hsph.harvard.edu/wp-content/uploads/2024/10/HSIL-Hackathon-external-report_2July2024-1.pdf
- Burden of cardiovascular disease in Brazil, 1996–2023. https://pmc.ncbi.nlm.nih.gov/articles/PMC13683861
- Time trends in mortality from CVD, Brazil's regions and states, 2010–2023 (ABC Cardiol). https://abccardiol.org/en/article/time-trends-in-mortality-from-cardiovascular-diseases-an-ecological-study-of-brazils-regions-and-states-2010-2023/
- CVD mortality: time series and spatial analysis, Brazil, 2003–2023. https://pmc.ncbi.nlm.nih.gov/articles/PMC13686314/
- In- and out-of-hospital deaths by AMI in Brazilian state capitals. https://scielo.br/j/abc/a/G8DshvCg8jGbTLcN6FqJZ7J/?lang=en
- Cardiovascular deaths at home during COVID-19, Belo Horizonte. https://pmc.ncbi.nlm.nih.gov/articles/PMC8877643
- HipercolBrasil: rastreamento em pequenos municípios. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9007005/
- Sickle cell disease in Brazil 2008–2022. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11960578/
- Under-registration of Chagas mortality (SaMi-Trop/REDS). https://www.scielo.br/j/rimtsp/a/7qPRwjWLHGqkpfTstZ3myzN
- DNA e cardiologia (Dasa Genômica). https://medicinasa.com.br/?p=162599

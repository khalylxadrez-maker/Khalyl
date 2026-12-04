# Dicionário de dados

## Tabelas geradas

### `dados/agregados/sim.parquet`: óbitos por ano (uma linha por combinação)
| Coluna | Descrição |
|---|---|
| `ano` | Ano do óbito (`DTOBITO`) |
| `uf` | UF de **residência** (`CODMUNRES`) |
| `sexo` | Feminino, Masculino, Ignorado |
| `faixa` | Faixa etária quinquenal (`00-04` … `80-84`, `85+`, Ignorado) |
| `raca_cor` | Branca, Preta, Amarela, Parda, Indígena, Ignorado |
| `grupo` | Agrupamento da CID-10 no capítulo IX (ex.: Doenças cerebrovasculares) |
| `condicao` | Condição específica (ex.: Infarto agudo do miocárdio, AVC isquêmico) |
| `local_obito` | Hospital, Domicílio, Via pública, … (`LOCOCOR`) |
| `obitos` | Número de óbitos |

### `dados/agregados/sih.parquet`: internações no SUS por ano
Mesmas dimensões, com `carater` (Eletivo, Urgência, Outros) no lugar de `local_obito`, e as medidas:
`internacoes`, `obitos_hosp` (óbito durante a internação), `internacoes_uti`, `dias_perm` (soma),
`valor_total` (soma, em R$ da tabela SUS, sem correção pela inflação).

### `dados/agregados/*_mensal.parquet`
Séries mensais (`ano`, `mes`, `uf`, `sexo`, `faixa`, `grupo`, `condicao`) para sazonalidade e séries interrompidas.

### `dados/referencia/populacao.parquet`
Projeções da população do IBGE (revisão disponível no DATASUS) por `ano` (2010–2030), `uf`, `sexo` e `faixa`.

### `dados/processados/{sim,sih}.parquet` (gerados localmente, fora do git)
Microdados tratados, **um registro por óbito ou internação**, com colunas extras: `data`, `idade` (anos),
`cod_mun_res` (município IBGE, 6 dígitos), `cid` (4 caracteres), `escolaridade` e `causas_atestado` (SIM);
`n_aih`, `cnes`, `uf_internacao`, `procedimento`, `dias_uti` e `competencia` (SIH).
Use para análises por município, procedimento ou estabelecimento.

## Agrupamentos da CID-10 (capítulo IX)

| Condição (coluna `condicao`) | CID-10 |
|---|---|
| Infarto agudo do miocárdio | I21–I22 |
| Outras doenças isquêmicas do coração | I20, I23–I25 |
| AVC hemorrágico | I60–I62 |
| AVC isquêmico | I63 |
| AVC não especificado | I64 |
| Outras doenças cerebrovasculares e sequelas | I65–I69 |
| Insuficiência cardíaca | I50 |
| Fibrilação e flutter atrial | I48 |
| Parada cardíaca | I46 |
| Doenças hipertensivas | I10–I15 |
| Embolia pulmonar | I26 |
| Doença reumática | I00–I09 |
| Trombose venosa e flebite | I80–I82 |
| Aneurisma e dissecção da aorta | I71 |
| Outras doenças do aparelho circulatório | demais I00–I99 |

Para mudar os agrupamentos, edite `CONDICOES_CID` em `studyathon/config.py` e rode `python -m studyathon processar`.

## Armadilhas de codificação no DATASUS (já tratadas no código)

| Variável | SIM | SIH |
|---|---|---|
| Idade | `IDADE` com 3 dígitos: o 1º é a unidade (0 min, 1 h, 2 dias, 3 meses, 4 anos, 5 = 100+) | `IDADE` + `COD_IDADE` (2 dias, 3 meses, 4 anos, 5 centenas) |
| Sexo | 1 M, 2 F, 0/9 ignorado | 1 M, **3 F** (2 em anos antigos) |
| Raça/cor | 1 Branca, 2 Preta, 3 **Amarela**, 4 **Parda**, 5 Indígena | 01 Branca, 02 Preta, 03 **Parda**, 04 **Amarela**, 05 Indígena, 99 sem informação |
| Datas | `DDMMAAAA` | `AAAAMMDD` |
| Município | 6 dígitos (sem dígito verificador) | 6 dígitos |
| Arquivo | 1 por UF × ano (ano do óbito) | 1 por UF × **mês de competência** (processamento) |

## Documentação oficial
- SIM: estrutura do arquivo DO em <https://datasus.saude.gov.br> (Informações de Saúde → Estatísticas Vitais)
- SIH: "Manual Técnico Operacional do SIH" e o dicionário do RD (Reduzida) no site do DATASUS
- PySUS: <https://github.com/AlertaDengue/PySUS>

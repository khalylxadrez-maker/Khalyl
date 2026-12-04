# Entrega A · Pergunta de pesquisa no formato PICOT

> Preencha durante a primeira manhã do sprint. A pergunta é o critério que mais pesa:
> **relevância, clareza, delimitação, aderência ao desafio e impacto para pacientes e SUS.**

## Adaptando o PICOT para dados do DATASUS

Os dados do DATASUS são **observacionais e agregados por pessoa-evento**: não há ensaio clínico nem
acompanhamento de pacientes. Por isso, o "I" e o "C" viram **exposição** e **grupo de comparação**
(lugar, período, sexo, idade, raça/cor, tipo de serviço), não um tratamento sorteado.

| Letra | Significado | Pergunta-guia | Variável no DATASUS |
|---|---|---|---|
| **P** | População | Quem? Onde? Que idade? Que doença? | UF/município de residência, faixa etária, sexo, CID-10 |
| **I** | Intervenção / exposição | O que diferencia o grupo de interesse? | Período (ex.: pós-pandemia), região, raça/cor, caráter da internação, UTI |
| **C** | Comparação | Comparado com quem/quando? | Outro período, outra região, outro sexo, a média nacional |
| **O** | Desfecho (*outcome*) | O que medimos? | Taxa de mortalidade, de internação, letalidade hospitalar, custo, permanência, óbito em domicílio |
| **T** | Tempo | Em que período? | Anos disponíveis: SIM 2015–2024, SIH 2019–2025 |

## Modelo para preencher

- **P:** ___________________________________________
- **I:** ___________________________________________
- **C:** ___________________________________________
- **O:** ___________________________________________
- **T:** ___________________________________________

**Pergunta em uma frase:**
> Em [P], [I], comparado a [C], está associado a [O] diferente no período [T]?

**Por que importa (2 linhas):** ______________________________

**Hipótese:** ______________________________

**Análise principal planejada:** (marque uma)
- [ ] Tendência temporal: APC por regressão de Poisson → `analise.tendencia()`
- [ ] Comparação entre grupos: razão de taxas ajustada por idade → `analise.razao_de_taxas()`
- [ ] Efeito de um evento: série temporal interrompida → `analise.serie_interrompida()`
- [ ] Descritiva padronizada: taxas padronizadas por idade → `indicadores.taxas()`

## Teste de viabilidade (antes de fechar a pergunta)

- [ ] As variáveis existem na base? (ver `docs/dicionario.md`)
- [ ] O desfecho tem **eventos suficientes** no recorte? (dezenas por ano, no mínimo, por grupo)
- [ ] Há **denominador** (população) para calcular taxa? Por raça/cor e por município não há na projeção anual.
- [ ] Dá para responder em **3 dias**?
- [ ] Qual é o principal **viés**, e como vamos mostrá-lo? (ver `05_limitacoes_e_vieses.md`)

## Exemplos de perguntas viáveis

1. **Desigualdade regional.** Em adultos de 30 a 69 anos residentes no Brasil (P), residir no Norte/Nordeste (I),
   comparado ao Sul/Sudeste (C), está associado a maior mortalidade prematura padronizada por doenças
   cerebrovasculares (O) entre 2015 e 2024 (T)?
2. **Pandemia.** Em brasileiros de 40 anos ou mais (P), o período da pandemia de COVID-19 (mar/2020–dez/2021) (I),
   comparado à tendência esperada pré-pandemia (C), alterou as internações e a letalidade hospitalar por
   infarto agudo do miocárdio (O) no SUS entre 2019 e 2024 (T)?
3. **Morte fora do hospital.** Entre óbitos por IAM no Brasil (P), residir em UF do Norte (I), comparado a
   UF do Sudeste (C), está associado a maior proporção de óbitos em domicílio (O) entre 2015 e 2024 (T)?
4. **Mulheres e IAM.** Em pacientes internados por IAM no SUS (P), ser mulher (I), comparado a ser homem (C),
   está associado a maior letalidade hospitalar ajustada por idade (O) entre 2019 e 2025 (T)?
5. **Qualidade da certificação.** Em óbitos por AVC (P), o uso do código não especificado I64 (O) diminuiu
   de 2015 a 2024 (T), e de forma diferente entre UFs (I vs. C)?

> Dica: perguntas **nacionais com comparação clara** e **desfecho em taxa** são as mais fáceis de defender na banca.

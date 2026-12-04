# Limitações e vieses: checklist para dados do DATASUS

> O critério "Dados e método" avalia o **reconhecimento de limitações e vieses**. Escolha as 3 mais
> relevantes para a sua pergunta e diga **o que foi feito** sobre cada uma.

## SIM (mortalidade)
- [ ] **Subnotificação de óbitos**, maior no Norte/Nordeste e em municípios pequenos. Mitigação: comparar por região; citar a cobertura estimada do SIM.
- [ ] **Causas mal definidas** (capítulo XVIII, R00–R99) e **códigos-lixo** (*garbage codes*), como I46 (parada cardíaca), I50.9, I64 e I10 como causa básica. Subestimam ou deslocam as causas específicas. Mitigação: mostrar a % por UF e fazer análise de sensibilidade com o capítulo IX inteiro.
- [ ] **Causa básica ≠ todas as causas**: diabetes e doença renal podem "esconder" óbitos cardiovasculares. Mitigação: `--causas-associadas` no download.
- [ ] **Mudanças de codificação** ao longo do tempo (investigação de óbitos, COVID-19 em 2020–2021 como causa competidora).
- [ ] **Raça/cor** com preenchimento desigual.

## SIH/SUS (internações)
- [ ] **Só SUS**: exclui a saúde suplementar (cerca de 1 em cada 4 brasileiros tem plano). Taxas subestimam a carga total, sobretudo no Sul/Sudeste e nas capitais.
- [ ] **Unidade = internação, não pessoa**: reinternações e transferências contam mais de uma vez.
- [ ] **Diagnóstico principal administrativo**: escolhido também por razões de faturamento.
- [ ] **Atraso de processamento**: o último ano pode estar incompleto. A competência (mês de processamento) não é o mês da internação.
- [ ] **Letalidade hospitalar ≠ letalidade da doença**: depende de quem chega ao hospital (viés de seleção).
- [ ] **Valores (R$)** da tabela SUS: refletem remuneração, não custo real; não foram corrigidos pela inflação (se for comparar anos, corrija pelo IPCA).

## Desenho e análise
- [ ] **Falácia ecológica**: associações em agregados não valem para indivíduos.
- [ ] **Confundimento** por idade (resolvido com padronização ou ajuste), renda, acesso e urbanização (não medidos).
- [ ] **Denominador**: as projeções do IBGE carregam incerteza, maior entre Censos e em idades avançadas.
- [ ] **Múltiplas comparações**: muitas UFs × anos × condições; algum resultado "significativo" surgirá por acaso.
- [ ] **Pandemia (2020–2021)**: ruptura na série que afeta tendências; considere excluir esse período ou modelá-lo à parte.

## Ética
- Dados públicos e não identificados. **É proibido tentar reidentificar pessoas** (edital, item 8.3), inclusive cruzando com fontes externas.
  Não publique tabelas com células muito pequenas (ex.: menos de 5) por município × idade × sexo.

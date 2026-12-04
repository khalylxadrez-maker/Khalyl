# P1 · Infarto no SUS: letalidade hospitalar e acesso à angioplastia

> Treino aprofundado da pergunta 1. Resultados com os dados completos, gerados por `python exemplos/p1_infarto.py`
> com os dados reais do SIH (2019–2025). Os números saem em `saidas/p1/`.

## 1. Pergunta (PICOT)

> Entre adultos internados por infarto agudo do miocárdio no SUS (P), ser internado em hospital **sem** capacidade
> de angioplastia ou residir no Norte/Nordeste (I), em comparação com hospital **com** angioplastia e com o Sudeste (C),
> está associado a maior **letalidade hospitalar** ajustada por idade, sexo e ano (O), entre 2019 e 2025 (T)?

**Por que importa:** o IAM é a principal causa de morte cardiovascular no Brasil. A reperfusão (angioplastia
primária ou trombólise) é o tratamento que salva vidas, e depende de chegar a tempo a um hospital com hemodinâmica.
A **Linha de Cuidado do IAM** e as redes de urgência existem justamente para isso.

## 2. Definições

| Item | Definição | Variável |
|---|---|---|
| Caso | AIH tipo 1 com diagnóstico principal I21–I22 | `DIAG_PRINC`, `IDENT` |
| Desfecho | Óbito na internação | `MORTE` |
| Angioplastia | Procedimento realizado SIGTAP 0406030xxx | `PROC_REA` |
| Revascularização cirúrgica | SIGTAP 04060109xx | `PROC_REA` |
| Hospital com angioplastia | CNES com 36 ou mais angioplastias por IAM no ano | `CNES` |
| Transferência (sensibilidade) | Motivo de saída 31 | `COBRANCA` |
| Ajuste | Faixa etária quinquenal, sexo, ano (e região) | — |

**Modelo:** Poisson com offset de log(internações) em células agregadas e escala de quase-Poisson. O resultado
é uma **razão de risco (RR)** de óbito.

## 3. O que os dados mostram (preliminar)

| Achado | Número |
|---|---|
| Internações por IAM, 2019–2025 | **1,11 milhão** (de 132 mil em 2019 para 186 mil em 2025) |
| Letalidade hospitalar | **9,8% → 7,0%** (2019 → 2025) |
| Angioplastia | **30% → 37%** das internações |
| Internados em hospital com angioplastia | **53% → 63%** |
| Hospitais com angioplastia (36 ou mais por ano) | 169 → 203 |
| Tendência ajustada da letalidade | **−6,1% ao ano** (RR 0,939); −5,3% ajustando pelo acesso |
| **Hospital com angioplastia × sem** | **RR 0,64** (IC95% 0,63–0,65) |
| Transferências | **32%** das internações em hospital **sem** angioplastia terminam em transferência, contra 5% nos hospitais **com** angioplastia |
| Sensibilidade sem as transferências (16% do total) | **RR 0,46** (IC95% 0,45–0,46): letalidade de 16,3% sem angioplastia × 7,0% com |
| Norte × Sudeste | RR 1,08 → **1,01** ajustando pelo acesso (o excesso **desaparece**) |
| Nordeste × Sudeste | RR 1,10 → **1,09** (o excesso **persiste**) |
| Mulheres × homens | **+16% de óbito** (RR 1,16) e **−7% de angioplastia** (RR 0,93) |
| % internados em hospital com angioplastia | Sul 80%, Centro-Oeste 61%, Sudeste 54%, Nordeste 52%, **Norte 38%** |
| Letalidade ajustada por UF (2022–2024) | de **4,8% (DF)** a **13,4% (AL)**; CE com 11,5% apesar de 46% de angioplastia |
| **Cenário** | Se todas as regiões tivessem a fração do Sul internada em hospital com angioplastia (83% em 2024): **cerca de 1.300 óbitos hospitalares evitáveis por ano** |

### A história em 3 frases (para a banca)
> Bônus: 1 em cada 3 infartados que dão entrada num hospital sem hemodinâmica precisa ser transferido. A rede de
> regulação **já é** a principal intervenção, e o dado mostra onde ela falha.

1. O SUS está **ganhando a batalha** do infarto: a letalidade caiu quase 30% em 6 anos, junto com a expansão da angioplastia.
2. Mas o **CEP** ainda decide: no Norte, só 38% dos infartados chegam a um hospital com hemodinâmica, e isso explica todo o
   excesso de mortes da região. No Nordeste, o excesso persiste mesmo com acesso, o que aponta para **tempo até o tratamento e qualidade**.
3. **Mulheres** morrem mais e recebem menos angioplastia, na mesma idade e no mesmo lugar.

## 4. Vieses e como responder (o que a banca vai perguntar)

| Viés | Direção provável | O que fazemos |
|---|---|---|
| **Transferências**: o paciente transferido vivo conta como "sobrevivente" no 1º hospital e gera uma 2ª AIH | **Subestima** a letalidade dos hospitais sem angioplastia, e o mesmo paciente aparece duas vezes | Feito: excluindo as transferências (`COBRANCA` = 31), o RR vai de 0,64 para **0,46**. A análise principal é **conservadora**: o efeito real fica entre 0,46 e 0,64. Excluir também seleciona (fica quem morreu antes de ser transferido), por isso reportamos os dois |
| **Viés de sobrevivência** (*immortal time*): quem morre cedo não chega a fazer angioplastia | Exagera o benefício da **angioplastia individual** | Por isso a exposição principal é o **hospital**, não o procedimento do paciente |
| **Gravidade não medida** (Killip, tempo de dor) | Indeterminada | Declarar; ajustar por idade e sexo; comorbidades dos diagnósticos secundários (preenchimento fraco) |
| **Só SUS** | O Sul/Sudeste têm mais planos de saúde | Interpretar como "rede SUS" |
| **Aumento de 41% nas internações por IAM** (melhor diagnóstico? troponina? codificação?) | Pode **baixar** a letalidade artificialmente, ao incluir casos mais leves | Mostrar a tendência de óbitos absolutos e da mortalidade por IAM no SIM (pergunta 2 complementa) |
| **Óbitos antes de chegar** ao hospital não estão no SIH | A letalidade hospitalar subestima o problema | Ligação com a P2 (óbitos fora do hospital no SIM) |
| Limiar de 36 angioplastias por ano | Arbitrário | Sensibilidade com 12 e 100 por ano |

## 5. Rascunho de resumo (preencher com os números finais)

**Título:** Acesso a hospitais com angioplastia e letalidade do infarto agudo do miocárdio no SUS, Brasil, 2019–2025

**Introdução:** O IAM é a principal causa de morte cardiovascular no Brasil, e a reperfusão precoce reduz a mortalidade.
**Objetivo:** Avaliar a tendência da letalidade hospitalar por IAM no SUS e sua associação com a internação em hospitais
com capacidade de angioplastia, segundo região e sexo. **Métodos:** Estudo transversal de séries temporais com as AIH
aprovadas no SIH/SUS (I21–I22), 2019–2025. Hospitais com 36 ou mais angioplastias por ano foram classificados como "com angioplastia".
RR de óbito hospitalar foram estimados por regressão de quase-Poisson ajustada por idade, sexo, ano e região.
**Resultados:** Foram 1,11 milhão de internações. A letalidade caiu de 9,8% para 7,0% (RR anual 0,94), e a proporção
internada em hospital com angioplastia subiu de 53% para 63%. A internação nesses hospitais associou-se a menor
letalidade (RR 0,64; IC95% 0,63–0,65). O excesso de letalidade do Norte (RR 1,08) desapareceu após ajuste pelo acesso
(RR 1,01), mas o do Nordeste persistiu (RR 1,09). Mulheres tiveram maior letalidade (RR 1,16) e menor uso de angioplastia
(RR 0,93). **Conclusão:** A letalidade do IAM no SUS caiu de forma consistente, acompanhando a expansão do acesso à
angioplastia, mas persistem desigualdades regionais e de sexo. Ampliar a regulação para hospitais com hemodinâmica
no Norte poderia evitar cerca de [N] óbitos por ano.

## 6. Como fica o dashboard (Entrega B)
- **KPI:** letalidade, % angioplastia, % em hospital com angioplastia.
- **Mapa:** % de infartados que chegam a hospital com angioplastia por UF (o "mapa do acesso").
- **Dispersão:** acesso × letalidade ajustada por UF, com tamanho = volume.
- **Cenário:** o controle deslizante "meta de acesso" mostra os óbitos evitáveis por região.
- **Insight de sexo:** a diferença entre mulheres e homens em angioplastia e letalidade.

## 7. Próximos passos (se der tempo no treino)
- [x] Sensibilidade com transferências (`COBRANCA`): RR 0,46 sem transferências × 0,64 na principal.
- [ ] Repetir com limiares de 12 e 100 angioplastias por ano.
- [ ] Nível municipal: distância ou tempo até o hospital com angioplastia mais próximo (CNES + municípios).
- [ ] Cruzar com o SIM: mortalidade por IAM **fora do hospital** nas UFs com pouco acesso (ponte com a P2).

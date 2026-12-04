# Ideias com ângulo genético (só com dados do DATASUS)

> O edital permite **apenas** dados públicos do DATASUS. Não temos DNA. Usamos a genética de duas formas:
> (1) doenças **monogênicas** com CID próprio, que aparecem no SIM, no SIH e no SINASC;
> (2) **paralelo com a literatura** genética para interpretar padrões (sempre lembrando que raça/cor é social, não genótipo).
> Números preliminares do SIM 2015–2024 e do SINASC 2015–2022 (`causas_atestado` = qualquer linha do atestado).

## G1 · Amiloidose cardíaca por transtirretina: a doença genética que o Brasil não diagnostica
- O gene **TTR** tem uma variante (V142I, antes chamada V122I) presente em cerca de **3–4% das pessoas de ascendência africana**
  nos EUA. Ela causa insuficiência cardíaca em idosos, muitas vezes confundida com "coração hipertensivo".
  Outra variante (V30M) tem origem portuguesa.
- **Dados:** óbitos com amiloidose (E85) em qualquer linha do atestado: **215 (2015) → 502 (2024)**, ou 2,3 vezes mais.
- Entre idosos (60+) que morreram com insuficiência cardíaca ou cardiomiopatia, a amiloidose aparece em
  **14,3 por 10 mil pretos** contra **7,4 por 10 mil brancos e 7,2 pardos**: o dobro, como prevê a genética.
- Mas a amiloidose deveria estar em cerca de 10% desses quadros, e aparece em **menos de 0,2%**: **subdiagnóstico maciço**.
- **Pergunta:** a amiloidose cardíaca está subdiagnosticada no Brasil, e de forma desigual por raça/cor e região?
- **Políticas:** existem tratamentos específicos (tafamidis); verificar o status de incorporação no SUS antes de citar.

## G2 · Doença falciforme: o coração e o cérebro de quem morre aos 30
- **Genética:** mutação no gene da hemoglobina (HbS), herdada da ascendência africana. O "teste do pezinho" faz a triagem
  no SUS desde 2001.
- **Dados:** óbitos com doença falciforme (D57): **688 (2015) → 1.123 (2024)**. **Idade mediana ao morrer: 33 anos.**
- **Por região:** Norte **23 anos**, Nordeste 31, Sudeste 35, Sul 40. São **17 anos de diferença** para a mesma mutação.
- AVC em 6–9% dos atestados. O AVC infantil é evitável com doppler transcraniano e transfusão/hidroxiureia
  (o estudo STOP mostrou cerca de 90% de redução).
- **Pergunta:** a sobrevida na doença falciforme está melhorando, e por que a mesma mutação mata 17 anos mais cedo no Norte?
- No SIH: internações D57 com AVC nos diagnósticos secundários, por idade e UF.

## G3 · Morte súbita e cardiomiopatias em jovens (1–39 anos): o rastro das doenças genéticas do coração
- **Genética:** abaixo dos 35–40 anos, a morte súbita costuma ser genética: cardiomiopatia hipertrófica (MYH7/MYBPC3),
  arritmogênica, canalopatias (QT longo, Brugada). Cada caso é um **alerta para a família** (rastreio em cascata).
- **Dados:** cerca de **1.600 óbitos por ano** de 1 a 39 anos por cardiomiopatia, parada ou arritmia; **73% homens**.
- Cardiomiopatias (I42): 9.943, sendo 3.045 hipertróficas (I421/I422) e 4.283 dilatadas.
- **41–43%** das mortes súbitas (R96/I46) ocorreram **em casa**. Há o campo `NECROPSIA` (se houve autópsia).
- **Pergunta:** qual a carga de morte súbita em jovens no Brasil, quantas famílias ficariam elegíveis para rastreio
  genético em cascata, e onde quase não se faz autópsia?

## G4 · Cardiopatia congênita: a doença que o SINASC não vê (e a síndrome de Down)
- **Genética:** cerca de 8 a 10 por 1.000 nascidos têm cardiopatia congênita; **40–50% dos bebês com síndrome de Down**
  (trissomia 21) também têm.
- **Dados:** registro no SINASC: **26,9 por 10 mil em SP** contra **2,4 no PA/AP/MA**, uma diferença de 11 vezes que é de
  **diagnóstico**, não de biologia.
- Down com cardiopatia registrada: **19% em SP**, **0% em PI/RR** (o esperado seria cerca de 45%).
- Cerca de **3.000 bebês por ano** morrem com cardiopatia congênita como causa básica (SIM).
  - No Norte, 2015–2022: **2.938 óbitos para 864 casos registrados ao nascer** (3,4 óbitos por caso registrado).
  - No Sudeste: 0,6.
- **Pergunta:** o "teste do coraçãozinho" (oximetria, SUS desde 2014) chegou de forma igual ao país? Onde o bebê morre
  antes de ser diagnosticado?

## G5 · Infarto precoce e hipercolesterolemia familiar
- **Genética:** a hipercolesterolemia familiar (LDLR/APOB/PCSK9) afeta cerca de 1 em 250 pessoas e causa infarto antes dos
  50 anos. A maioria nunca é diagnosticada.
- **Dados possíveis:** IAM em homens com menos de 45 anos e mulheres com menos de 55 (SIM e SIH), por município,
  com taxa padronizada e detecção de **aglomerados** espaciais; E78.0 no SIH.
- **Pergunta:** existem municípios com excesso de infarto precoce (possíveis efeitos fundadores) que deveriam ser
  priorizados para rastreio de colesterol em crianças e parentes?
- Cuidado: o tabagismo e a obesidade confundem; usar como **gerador de hipótese**.

## Recomendação
- **G2 (falciforme)** e **G4 (congênitas)** têm o melhor conjunto: genética real, CID específico, desigualdade gritante
  e uma política pública avaliável (teste do pezinho e doppler; teste do coraçãozinho).
- **G1 (amiloidose)** é a mais original e "uau", mas tem números pequenos.
- Se a pergunta oficial for genérica, **G4 + Down** ou **G2** encaixam como um "recorte surpreendente" dentro dela.

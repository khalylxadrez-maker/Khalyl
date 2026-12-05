# O que mudou com o Guia do Sprint e a base Nexus (05/12)

## 1. Regras e entregas (atualizado)
| Antes (edital) | Agora (guia do sprint) |
|---|---|
| Só DATASUS (SIM, SIH, SINASC…) | DATASUS **+ Nexus Cardiometabólico** (Precision Data), que liga SIA e SIH **por paciente** |
| Entrega A: PICOT + análise + **resumo** | **Evidência:** pergunta PICOT + análise + **pôster** |
| Entrega B: dashboard + narrativa de 1 página | **Retrato:** dashboard de **uma afecção ou grupo de afecções** + **vídeo de até 1 minuto** |
| — | Entregas na **pasta do drive** até **seg 07/12, 17h**. Mentorias no Discord (sáb 14–19h; dom 8–12h e 14–19h; seg 8–12h e 13–17h) |

**Regras da Nexus:**
- Só resultados agregados, com **células de menos de 10 pessoas suprimidas**.
- Citar Oliveira et al., *Pharmacoepidemiol Drug Saf* 2026, doi:10.1002/pds.70391.
- Sem reidentificação e **sem redistribuição**: os arquivos ficam em `dados/nexus/`, fora do git.

## 2. Por que a Nexus muda o jogo
O DATASUS público mostra **eventos**; a Nexus mostra **pacientes ao longo do tempo** (2022–2025).
- É possível acompanhar: internou → recebeu remédio? → voltou a internar? → morreu no hospital?
- Isso permite **emulação de ensaio-alvo** (*target trial emulation*), o "padrão ouro" de evidência do mundo real (RWE),
  que é o tema do evento.
- Quem usar só taxas do DATASUS vai entregar o que todo mundo entrega.

**Limites que a banca vai cobrar:**
- Não tem atenção básica nem Farmácia Popular. A sinvastatina e a losartana da UBS **não aparecem**: só os medicamentos
  do componente especializado (APAC).
- Óbito só **dentro do hospital** (não há ligação com o SIM).
- No SIA a data é mensal.
- O diagnóstico secundário vem vazio a partir de 2022.
- 36% dos registros não têm CID.

## 3. Primeiros números (tabelas `pacientes` e `peso_altura`)
- **519.015 pacientes**; 65% "novos" (sem registro cardiometabólico nestes sistemas antes de 2022); 16,7% com menos de 50 anos.
- **IMC calculável para 288 mil (56%)**. A regra de limpeza:
  - 2022–2025;
  - peso de 30–250 kg e altura de 130–210 cm (altura em metros é convertida);
  - IMC de 12–70;
  - mediana por paciente.
- Obesidade (IMC ≥ 30) por grupo:

  | Grupo | Obesidade |
  |---|---|
  | Diabetes | 34,7% |
  | Hipertensão | 34,9% |
  | Outras doenças do coração (inclui insuficiência cardíaca) | 30,6% |
  | Isquêmicas | 28,0% |

  Mulheres têm 35,3%, contra 27,9% dos homens.
- Viés: só tem peso quem recebe medicamento por APAC (86% dos diabéticos, 35% dos hipertensos).

## 4. Perguntas candidatas (agora longitudinais)

### N1 · Insuficiência cardíaca: a lacuna do tratamento que salva vidas ⭐ recomendada
- **P:** adultos com 1ª internação por IC (I50) no SUS, 2022–2025.
- **I:** iniciar dapagliflozina e/ou sacubitril-valsartana em até 90 dias após a alta.
- **C:** não iniciar.
- **O:** reinternação por IC ou óbito hospitalar em 12 meses.
- **T:** 2022–2025.
- **Desenho:** emulação de ensaio-alvo com *landmark* em 90 dias, ponderação por escore de propensão, Kaplan-Meier e Cox.
- **Equidade:** quem recebe? Por região, sexo, raça/cor, idade e município (capital × interior).
- **Por que vence:** a dapagliflozina saltou de 13 mil para 131 mil pacientes por ano; há 33 mil internações por I50.0
  com letalidade de 6,5%; a IC é a afecção ideal para o dashboard; e a recomendação é acionável (regulação e acesso ao
  componente especializado).

### N2 · Depois do infarto: quem volta para o hospital?
- **Coorte:** pacientes com 1ª internação por IAM, angioplastia ou não.
- **Desfecho:** reinternação cardiovascular e óbito em 12 meses.
- **Exposições:** angioplastia na internação índice, clopidogrel e atorvastatina de alta dose no seguimento.
- Conecta com a pergunta 1 que já treinamos (o acesso à angioplastia).

### N3 · Obesidade e desfechos (o "paradoxo da obesidade" na IC e no IAM)
- Usa o IMC limpo do `peso_altura`.
- Desfecho: letalidade e reinternação por faixa de IMC.
- A cirurgia bariátrica (`sia_ab`, cerca de 1.300 pacientes) dá um subestudo antes × depois.

### N4 · Diabetes: quem progride para doença cardiovascular e renal?
- Diabéticos sem DCV em 2022 → 1º evento cardiovascular, diálise (`sia_at`) ou amputação.
- Fatores: idade, sexo, região, insulina, dapagliflozina.

## 5. Genética dentro da Nexus
- **Hipercolesterolemia familiar (provável):**
  - Quem: menos de 55 anos (homens) ou 60 (mulheres), com doença isquêmica e E78.0 (hipercolesterolemia pura, 58 mil
    pacientes na base) ou atorvastatina 80 mg.
  - Pergunta: quantos são e quantos eventos recorrentes têm?
  - Mensagem: rastreio em cascata da família. É um critério parcial de Dutch Lipid Clinic; declarar como "provável".
- **Amiloidose por TTR:** procurar E85 e tafamidis nas APAC. Se aparecer, mostrar quem trata e onde (subdiagnóstico, G1).
- **Cardiopatia reumática (I05–I09):**
  - Não é genética: é a doença cardíaca "da pobreza".
  - É a mais grave da base: 76% com UTI e R$ 22 mil por internação.
  - Pacientes mais jovens (mediana de 59 anos).
- Dica: usar a genética como **subgrupo de destaque** dentro de N1/N2 (ex.: "IAM em jovens: 1 em X tem perfil de HF"),
  e não como a pergunta principal, que precisa de volume.

## 6. Próximos passos
1. Baixar `eventos_2022` … `eventos_2025` (680 MB). O link é pessoal (e-mail da inscrição).
2. Pipeline `studyathon/nexus.py`: carregar com DuckDB, contar internações por `atendimento_id` e montar a coorte de IC.
3. Análise N1, pôster, dashboard de IC e roteiro do vídeo de 1 minuto.

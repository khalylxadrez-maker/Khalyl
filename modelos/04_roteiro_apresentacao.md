# Roteiro da apresentação à banca (terça, 08/12, 19h, online)

> O tempo será informado pela organização. Prepare **duas versões: 5 e 8 minutos**.
> A ordem abaixo segue o que o edital (item 5.1) diz que a apresentação deve mostrar.

| # | Slide | Conteúdo | Tempo (5 min) |
|---|---|---|---|
| 1 | **Título + equipe** | Pergunta em uma frase, nomes e formações (o critério "Equipe" avalia competências complementares) | 0:20 |
| 2 | **Por que importa** | 1 número de impacto + a lacuna | 0:30 |
| 3 | **Pergunta PICOT** | Tabela P-I-C-O-T | 0:30 |
| 4 | **Dados e método** | Bases, CIDs, período, padronização por idade, modelo; 1 frase sobre reprodutibilidade (código aberto) | 0:40 |
| 5 | **Achado principal** | 1 gráfico + 1 número com IC 95% | 0:50 |
| 6 | **Dashboard ao vivo** | Demonstração de 60 s: filtro → mapa → cenário (ensaiado!) | 1:00 |
| 7 | **Limitações** | 3 itens, com o que foi feito para mitigar cada um | 0:30 |
| 8 | **Implicações** | Pacientes · serviços · SUS | 0:30 |
| 9 | **Próximos passos** | O que fariam com mais tempo ou mais dados (linkage, município, CNES) | 0:10 |

**Regras de ouro**
- Um gráfico por slide, com o título contando a conclusão.
- Leve um **plano B** para a demo ao vivo: vídeo de 60 s ou prints, caso a internet falhe.
- Quem apresenta não opera o dashboard: uma pessoa fala, outra clica.

## Perguntas prováveis da banca (critério "Perguntas e respostas")

| Pergunta | Resposta preparada |
|---|---|
| Por que padronizar por idade? | Estruturas etárias diferentes entre UFs e anos; sem padronizar, compararíamos envelhecimento, não risco. |
| O SIH representa a população? | Não: só a rede SUS (própria e conveniada); quem tem plano de saúde, cerca de 1 em cada 4 brasileiros, fica em parte de fora. O viés vai na direção de… [explicar]. |
| E a subnotificação/causas mal definidas? | Mostramos a proporção de códigos pouco específicos por UF; [análise de sensibilidade]. |
| Isso é causal? | Não; o desenho é ecológico/observacional. Descrevemos associações e geramos hipóteses. |
| Internações = pacientes? | Não; reinternações contam de novo. Sem identificador, não fazemos linkage. |
| Por que esse modelo? | Contagens com população como offset → Poisson; quase-Poisson pela superdispersão. |
| Como garantir reprodutibilidade? | Código aberto, versões fixas e dados públicos; um comando refaz tudo. |
| O que mudaria na prática? | [A implicação concreta para o gestor do SUS.] |
| Próximo passo com 6 meses? | [Ex.: nível municipal, CNES para oferta de serviços, linkage SIM-SIH.] |

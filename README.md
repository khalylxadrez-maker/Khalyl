# Kit Study-a-thon RWE Brasil 2026 · Saúde cardiovascular com dados do DATASUS

Kit de preparação para o **Study-a-thon RWE Brasil 2026** (Dasa · 5 a 9 de dezembro de 2026).
Ele deixa pronto antes do sprint tudo o que não depende da pergunta do desafio:

| O que | Onde | Para qual entrega |
|---|---|---|
| Download e tratamento do SIM (óbitos) e do SIH (internações) via **PySUS** | `studyathon/` | A e B |
| **Dados reais já processados** (SIM, SIH, SINASC), todas as UFs | `dados/agregados/` | A e B |
| Taxas padronizadas por idade, tendência (APC), razão de taxas, série interrompida | `studyathon/indicadores.py`, `studyathon/analise.py` | A |
| Exemplo completo de análise, com tabelas, gráficos e rascunho dos resultados | `exemplos/entrega_a.py` | A |
| **Dashboard interativo**: tendência, mapa, perfil, cenários, insights e narrativa | `dashboard/app.py` | B |
| Modelos: PICOT, resumo científico, narrativa, apresentação, vieses, plano do sprint | `modelos/` | A e B |

> ⚠️ **Datas:** inscrição até **sáb 05/12, antes das 10h** (<https://forms.cloud.microsoft/r/wzbdc1ggEj>) ·
> entrega até **seg 07/12, às 17h** · finalistas apresentam ter 08/12, às 19h · premiação presencial em SP qua 09/12.

---

## 1. Instalar (uma vez, no computador)

Pré-requisitos: **Python 3.10 ou mais recente** e **git**.

```bash
git clone https://github.com/khalylxadrez-maker/Khalyl.git
cd Khalyl
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Mac/Linux:    source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Abrir o dashboard (os dados já vêm no repositório)

```bash
streamlit run dashboard/app.py
```

Abre no navegador em `http://localhost:8501`. Use os filtros à esquerda: base (óbitos/internações),
condição, período, região/UF, sexo, faixa etária e padronização.

## 3. Rodar a análise de exemplo (Entrega A)

```bash
python exemplos/entrega_a.py
```

Gera em `saidas/`: tabelas CSV, gráficos HTML interativos e `resumo_resultados.md`, com os números
no formato do resumo científico. Copie o script e troque o recorte (seção 1 do arquivo) para a pergunta da equipe.

## 4. Baixar outros dados (se a pergunta pedir)

Os dados incluídos cobrem: **SIM 2015–2024 (todas as causas)**, **SIH 2019–2025** (capítulo IX + Chagas, doença
falciforme, diabetes, dislipidemias, doença renal crônica e cardiopatias congênitas), **SINASC 2013–2022** (anomalias
congênitas) e população 2010–2030. Para outro recorte:

```bash
# Óbitos por diabetes também (causa básica E10–E14), 2010–2024, só Nordeste
python -m studyathon sim --ufs MA PI CE RN PB PE AL SE BA --anos 2010-2024 --cid I,E10,E11,E12,E13,E14

# Óbitos em que o capítulo IX aparece em QUALQUER linha do atestado (causas múltiplas)
python -m studyathon sim --anos 2015-2024 --causas-associadas

# Internações com diagnóstico secundário cardiovascular
python -m studyathon sih --ufs SP --anos 2023-2024 --diagnosticos-secundarios

# Depois de qualquer download: tratar e regenerar as tabelas do dashboard
python -m studyathon processar
```

- O download é **retomável**: arquivos já baixados são pulados. Para rebaixar, apague o arquivo em `dados/brutos/`.
- `python -m studyathon tudo` refaz o pacote padrão do zero (cerca de 30 a 60 minutos, alguns GB de download).
- Microdados tratados, um registro por óbito ou internação, ficam em `dados/processados/` (fora do git).
  Use para análises por **município**, **estabelecimento (CNES)** ou **procedimento**.

## 5. Usar no Python / Jupyter / Colab

```python
import pandas as pd
from studyathon import indicadores as I, analise as A, config as C

sim = pd.read_parquet("dados/agregados/sim.parquet")
pop = I.carregar_populacao()

iam = sim[sim.condicao == "Infarto agudo do miocárdio"]
I.taxas(iam, pop, por=["ano", "uf"], medida="obitos")        # taxas brutas e padronizadas
A.tendencia(iam, pop, medida="obitos")                        # APC com IC 95%
A.razao_de_taxas(iam, pop, medida="obitos", grupo="sexo")     # RT ajustada por idade e ano
```

## 6. Publicar o dashboard (para a banca acessar por um link)

1. Crie uma conta gratuita em <https://share.streamlit.io> com o GitHub.
2. "Create app" → escolha este repositório, branch, e o arquivo `dashboard/app.py`.
3. Em alguns minutos sai um link público `https://….streamlit.app`.

Plano B: grave um vídeo de 60 s navegando no dashboard (a internet pode falhar na apresentação).

---

## Estrutura

```
studyathon/          código reutilizável
  config.py          códigos do DATASUS, CID-10, UFs, faixas etárias, padrão OMS
  baixar.py          download via PySUS (SIM, SIH, população IBGE)
  tratar.py          decodificação: idade, sexo, raça/cor, CID, datas, valores
  processar.py       junta, deduplica AIH e gera as tabelas agregadas
  indicadores.py     taxas brutas e padronizadas por idade (método direto) com IC 95%
  analise.py         tendência (APC), razão de taxas, série temporal interrompida
dashboard/           app Streamlit (Entrega B) + narrativa.md (texto da equipe)
exemplos/            análise-modelo da Entrega A
modelos/             PICOT, resumo, narrativa, apresentação, vieses, plano do sprint
docs/dicionario.md   variáveis, CIDs e armadilhas de codificação
dados/agregados/     tabelas leves, versionadas (usadas pelo dashboard)
dados/referencia/    população do IBGE por UF, sexo e faixa etária, 2010–2030
```

## Decisões de método (para citar no resumo)

- **Caso:** SIM = causa básica no capítulo IX (I00–I99); SIH = diagnóstico principal no capítulo IX, só AIH tipo 1
  (normal), deduplicada pelo número da AIH. Ano = data do óbito/internação; local = **UF de residência**.
- **Taxas:** por 100 mil, padronizadas por idade pelo método direto (18 faixas quinquenais até 85+), padrão
  mundial da OMS (Ahmad et al., 2001) ou população do Brasil em 2022. Denominador: projeções do IBGE (DATASUS).
- **Modelos:** quase-Poisson com offset do log da população, ajustados por faixa etária e sexo.
- Limitações e vieses: veja `modelos/05_limitacoes_e_vieses.md`.

## Fontes e ética

Dados públicos e anônimos do DATASUS (SIM, SIH/SUS) e projeções do IBGE, obtidos com o
[PySUS](https://github.com/AlertaDengue/PySUS). Conforme o edital (item 8.3), **é vedado tentar identificar
pessoas**, inclusive cruzando com fontes externas.

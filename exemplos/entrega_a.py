"""Exemplo completo de análise para a Entrega A, para copiar e adaptar à pergunta da equipe.

Pergunta de exemplo (PICOT):
  P: adultos de 30 a 69 anos residentes no Brasil
  I: residir no Norte/Nordeste/Centro-Oeste/Sul
  C: residir no Sudeste
  O: mortalidade prematura padronizada por doenças cerebrovasculares (I60-I69)
  T: 2015-2024
E, como análise complementar, o efeito da pandemia nas internações por infarto (SIH).

Rodar:  python exemplos/entrega_a.py
Saídas: pasta saidas/ (tabelas CSV, gráficos HTML interativos e um resumo_resultados.md)
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studyathon import analise  # noqa: E402
from studyathon import config as C  # noqa: E402
from studyathon import indicadores as I  # noqa: E402

SAIDA = C.SAIDAS


def f(x, casas=1, sinal=False):
    """Formata número no padrão brasileiro (1.234,5)."""
    t = f"{x:{'+' if sinal else ''},.{casas}f}"
    return t.replace(",", "X").replace(".", ",").replace("X", ".")

SAIDA.mkdir(exist_ok=True)

# ----------------------------------------------------------------------------
# 1. Definir o recorte (é aqui que a equipe adapta à sua pergunta)
# ----------------------------------------------------------------------------
GRUPO = "Doenças cerebrovasculares"
FAIXAS_30_69 = [f for f in C.FAIXAS if "30" <= f[:2] <= "65" and f != "85+"]
ANOS = list(range(2015, 2025))

sim = pd.read_parquet(C.AGREGADOS / "sim.parquet")
for col in ["uf", "sexo", "faixa", "grupo", "condicao"]:
    sim[col] = sim[col].astype(str)
pop = I.carregar_populacao()

ev = sim[(sim["grupo"] == GRUPO) & sim["faixa"].isin(FAIXAS_30_69) & sim["ano"].isin(ANOS)].copy()
ev["regiao"] = ev["uf"].map(C.REGIAO_POR_SIGLA)
pop_f = I.filtrar_populacao(pop, faixas=FAIXAS_30_69, anos=ANOS).copy()
pop_f["regiao"] = pop_f["uf"].map(C.REGIAO_POR_SIGLA)

print(f"Óbitos incluídos: {ev['obitos'].sum():,}")

# ----------------------------------------------------------------------------
# 2. Descritiva: taxas padronizadas por ano e região
# ----------------------------------------------------------------------------
t_ano = I.taxas(ev, pop_f, ["ano"], "obitos")
t_reg = I.taxas(ev, pop_f, ["ano", "regiao"], "obitos")
t_ano.to_csv(SAIDA / "taxas_por_ano.csv", index=False)
t_reg.to_csv(SAIDA / "taxas_por_ano_regiao.csv", index=False)

fig = px.line(t_reg, x="ano", y="taxa_padronizada", color="regiao", markers=True,
              title=f"Mortalidade por {GRUPO.lower()}, 30–69 anos (por 100 mil, padronizada por idade)")
fig.write_html(SAIDA / "fig1_tendencia_regioes.html")

# ----------------------------------------------------------------------------
# 3. Tendência: APC nacional e por região
# ----------------------------------------------------------------------------
linhas = []
for nome, e, p in [("Brasil", ev, pop_f)] + [(r, ev[ev.regiao == r], pop_f[pop_f.regiao == r]) for r in sorted(ev.regiao.unique())]:
    t = analise.tendencia(e, p, "obitos")
    linhas.append({"local": nome, **{k: v for k, v in t.items() if k != "modelo"}})
apc = pd.DataFrame(linhas)
apc.to_csv(SAIDA / "apc.csv", index=False)
print("\nVariação percentual anual (APC):\n", apc.round(2).to_string(index=False))

# ----------------------------------------------------------------------------
# 4. Comparação: razão de taxas por região (ref. Sudeste), ajustada por idade, sexo e ano
# ----------------------------------------------------------------------------
rt = analise.razao_de_taxas(ev, pop_f, "obitos", "regiao", referencia="Sudeste")
rt.to_csv(SAIDA / "razao_de_taxas_regiao.csv", index=False)
print("\nRazão de taxas por região:\n", rt.round(3).to_string(index=False))

# ----------------------------------------------------------------------------
# 5. Complementar: a pandemia mudou as internações por IAM? (série interrompida, SIH)
# ----------------------------------------------------------------------------
its_txt = ""
arq = C.AGREGADOS / "sih_mensal.parquet"
if arq.exists():
    m = pd.read_parquet(arq)
    m["condicao"] = m["condicao"].astype(str)
    m = m[(m["condicao"] == "Infarto agudo do miocárdio") & m["ano"].between(2019, 2024)]
    serie = m.groupby(["ano", "mes"], as_index=False)["internacoes"].sum()
    pop_ano = pop.groupby("ano")["populacao"].sum()
    serie["populacao"] = serie["ano"].map(pop_ano) / 12  # pessoa-tempo mensal
    if serie["ano"].nunique() >= 4:
        its = analise.serie_interrompida(serie, "internacoes", "2020-03")
        n, t = its["mudanca_nivel"], its["mudanca_tendencia_mensal"]
        its_txt = (f"Na série interrompida, o início da pandemia (mar/2020) associou-se a uma mudança imediata de "
                   f"{f(n['efeito_%'], sinal=True)}% (IC95% {f(n['ic95_inf_%'], sinal=True)} a {f(n['ic95_sup_%'], sinal=True)}) "
                   f"nas internações por IAM no SUS, e a uma mudança de tendência de {f(t['efeito_%'], 2, True)}% ao mês.")
        s = its["serie"].melt("data", var_name="série", value_name="internações")
        px.line(s, x="data", y="internações", color="série",
                title="Internações por IAM no SUS: observado × esperado sem pandemia").write_html(SAIDA / "fig2_its_iam.html")
        print("\n" + its_txt)

# ----------------------------------------------------------------------------
# 6. Rascunho dos resultados para o resumo
# ----------------------------------------------------------------------------
br = apc.iloc[0]
pior = rt.iloc[0]
texto = f"""# Resultados (rascunho gerado automaticamente; confira antes de usar)

Foram analisados {f(ev['obitos'].sum(), 0)} óbitos por {GRUPO.lower()} em pessoas de 30 a 69 anos, {ANOS[0]}–{ANOS[-1]}.
A taxa padronizada passou de {f(t_ano.iloc[0]['taxa_padronizada'])} para {f(t_ano.iloc[-1]['taxa_padronizada'])} por 100 mil
(APC {f(br['apc_%'], sinal=True)}%; IC95% {f(br['ic95_inf_%'], sinal=True)} a {f(br['ic95_sup_%'], sinal=True)}).
A região {pior['regiao']} teve razão de taxas de {f(pior['RT'], 2)} (IC95% {f(pior['ic95_inf'], 2)}–{f(pior['ic95_sup'], 2)})
em relação ao Sudeste, ajustada por idade, sexo e ano.
{its_txt}
"""
(SAIDA / "resumo_resultados.md").write_text(texto, encoding="utf-8")
print(f"\nArquivos salvos em {SAIDA}")

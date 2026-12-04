"""Pergunta de treino 1: infarto no SUS, letalidade hospitalar e acesso à angioplastia.

PICOT
  P: internações por infarto agudo do miocárdio (I21-I22) no SUS, adultos, residentes no Brasil
  I: ser internado em hospital SEM capacidade de angioplastia; residir no Norte/Nordeste
  C: hospital COM angioplastia (36 ou mais por ano); Sudeste
  O: óbito hospitalar (letalidade), ajustado por idade, sexo e ano
  T: 2019-2025

Rodar:  python exemplos/p1_infarto.py     (precisa de dados/processados/sih.parquet)
Saídas: saidas/p1/ (tabelas, gráficos HTML e resumo.md)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import statsmodels.api as sm
import statsmodels.formula.api as smf

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studyathon import config as cfg  # noqa: E402  (não use "C": conflita com C() das fórmulas)

SAIDA = cfg.SAIDAS / "p1"
SAIDA.mkdir(parents=True, exist_ok=True)
ICP = "0406030"            # SIGTAP: angioplastia coronariana (com ou sem stent, primária)
CRM = "04060109"           # SIGTAP: revascularização miocárdica (ponte de safena)
LIMIAR_HOSPITAL_ICP = 36   # angioplastias/ano para considerar o hospital "com hemodinâmica"
ANOS = range(2019, 2026)


def f(x, casas=1, sinal=False):
    t = f"{x:{'+' if sinal else ''},.{casas}f}"
    return t.replace(",", "X").replace(".", ",").replace("X", ".")


# ----------------------------------------------------------------------------
# 1. Dados: só as internações por IAM (lidas com filtro, para caber na memória)
# ----------------------------------------------------------------------------
colunas = ["ano", "uf", "sexo", "faixa", "idade", "procedimento", "obito", "cnes", "dias_perm", "valor_total"]
arq = cfg.PROCESSADOS / "sih.parquet"
import pyarrow.parquet as pq  # noqa: E402

extras = [c for c in ["transferencia", "motivo_saida"] if c in pq.read_schema(arq).names]
i = pd.read_parquet(arq, columns=colunas + extras + ["condicao"],
                    filters=[("condicao", "==", "Infarto agudo do miocárdio")])
for c in ["uf", "sexo", "faixa"]:
    i[c] = i[c].astype(str)
i = i[i["ano"].isin(ANOS)].copy()
i["ano"] = i["ano"].astype(int)
i["obito"] = i["obito"].astype(int)
i["icp"] = i["procedimento"].str.startswith(ICP).astype(int)
i["crm"] = i["procedimento"].str.startswith(CRM).astype(int)
i["regiao"] = i["uf"].map(cfg.REGIAO_POR_SIGLA)

hosp = i.groupby(["cnes", "ano"]).agg(n=("obito", "size"), n_icp=("icp", "sum")).reset_index()
hosp["hosp_icp"] = (hosp["n_icp"] >= LIMIAR_HOSPITAL_ICP).astype(int)
i = i.merge(hosp[["cnes", "ano", "hosp_icp"]], on=["cnes", "ano"])
d = i[i["sexo"].isin(["Masculino", "Feminino"]) & (i["faixa"] != "Ignorado") & i["regiao"].notna()].copy()
print(f"Internações por IAM, {min(ANOS)}–{max(ANOS)}: {len(i):,}")

# ----------------------------------------------------------------------------
# 2. Descritiva por ano e por UF (letalidade ajustada por padronização indireta)
# ----------------------------------------------------------------------------
por_ano = i.groupby("ano").agg(
    internacoes=("obito", "size"), letalidade=("obito", "mean"), angioplastia=("icp", "mean"),
    em_hospital_com_icp=("hosp_icp", "mean"), custo_medio=("valor_total", "mean"),
)
por_ano.to_csv(SAIDA / "por_ano.csv")

esperado = d.groupby(["faixa", "sexo"])["obito"].mean().rename("p")
d = d.join(esperado, on=["faixa", "sexo"])
media = d["obito"].mean()
uf = d.groupby("uf").agg(
    internacoes=("obito", "size"), obitos=("obito", "sum"), esperados=("p", "sum"),
    angioplastia=("icp", "mean"), em_hospital_com_icp=("hosp_icp", "mean"),
)
uf["letalidade_bruta_%"] = uf["obitos"] / uf["internacoes"] * 100
uf["razao_obs_esp"] = uf["obitos"] / uf["esperados"]
uf["letalidade_ajustada_%"] = uf["razao_obs_esp"] * media * 100
uf["regiao"] = uf.index.map(cfg.REGIAO_POR_SIGLA)
if "transferencia" in d:
    uf["transferidos_%"] = d.groupby("uf")["transferencia"].mean() * 100
uf.sort_values("letalidade_ajustada_%", ascending=False).to_csv(SAIDA / "por_uf.csv")

# ----------------------------------------------------------------------------
# 3. Modelos: Poisson em células agregadas (equivale ao modelo individual com covariáveis categóricas)
# ----------------------------------------------------------------------------
g = d.groupby(["ano", "regiao", "sexo", "faixa", "hosp_icp"], as_index=False).agg(
    n=("obito", "size"), obitos=("obito", "sum"), icp=("icp", "sum"))
g["ln"] = np.log(g["n"])
REG = 'C(regiao, Treatment("Sudeste"))'


def rr(y, formula, termo, inverter=False, dados=g):
    m = smf.glm(f"{y} ~ {formula}", data=dados, family=sm.families.Poisson(), offset=dados["ln"]).fit(scale="X2")
    s = -1 if inverter else 1
    lo, hi = sorted(np.exp(s * m.conf_int().loc[termo]))
    return np.exp(s * m.params[termo]), lo, hi


linhas = []
base = "C(faixa) + sexo + C(ano)"
linhas.append(("Hospital com angioplastia × sem", *rr("obitos", f"hosp_icp + {base} + C(regiao)", "hosp_icp")))
linhas.append(("Mulheres × homens (óbito)", *rr("obitos", f"sexo + C(faixa) + C(ano) + C(regiao) + hosp_icp", "sexo[T.Masculino]", True)))
linhas.append(("Mulheres × homens (receber angioplastia)", *rr("icp", f"sexo + C(faixa) + C(ano) + C(regiao) + hosp_icp", "sexo[T.Masculino]", True)))
linhas.append(("Tendência anual da letalidade", *rr("obitos", f"ano + C(faixa) + sexo + C(regiao)", "ano")))
linhas.append(("Tendência anual, ajustada pelo acesso", *rr("obitos", f"ano + C(faixa) + sexo + C(regiao) + hosp_icp", "ano")))
for r in ["Norte", "Nordeste", "Centro-Oeste", "Sul"]:
    t = f"{REG}[T.{r}]"
    linhas.append((f"{r} × Sudeste", *rr("obitos", f"{REG} + {base}", t)))
    linhas.append((f"{r} × Sudeste, ajustado pelo acesso", *rr("obitos", f"{REG} + {base} + hosp_icp", t)))
modelos = pd.DataFrame(linhas, columns=["comparacao", "RR", "ic95_inf", "ic95_sup"])
modelos.to_csv(SAIDA / "modelos.csv", index=False)
print(modelos.round(3).to_string(index=False))

# Sensibilidade: excluir internações que terminaram em transferência (desfecho desconhecido)
sens = ""
if "transferencia" in d:
    g2 = d[d["transferencia"] == 0].groupby(["ano", "regiao", "sexo", "faixa", "hosp_icp"], as_index=False).agg(
        n=("obito", "size"), obitos=("obito", "sum"))
    g2["ln"] = np.log(g2["n"])
    r2 = rr("obitos", f"hosp_icp + {base} + C(regiao)", "hosp_icp", dados=g2)
    sens = (f"Excluindo as internações que terminaram em transferência ({f(d['transferencia'].mean() * 100)}% do total), "
            f"o RR do hospital com angioplastia foi {f(r2[0], 2)} (IC95% {f(r2[1], 2)}–{f(r2[2], 2)}).")
    print(sens)

# ----------------------------------------------------------------------------
# 4. Cenário: e se todas as regiões levassem ao hospital com angioplastia a mesma
#    proporção de pacientes que o Sul leva?
# ----------------------------------------------------------------------------
rr_hosp = modelos.iloc[0]["RR"]
ultimo = d[d["ano"] == 2024]
meta = ultimo.loc[ultimo["regiao"] == "Sul", "hosp_icp"].mean()
cen = []
for r, x in ultimo.groupby("regiao"):
    atual = x["hosp_icp"].mean()
    deslocados = max(meta - atual, 0) * len(x)
    p_sem = x.loc[x["hosp_icp"] == 0, "obito"].mean()
    cen.append({"regiao": r, "internacoes_2024": len(x), "em_hospital_com_icp_%": atual * 100,
                "pacientes_a_deslocar": deslocados, "obitos_evitaveis": deslocados * p_sem * (1 - rr_hosp)})
cen = pd.DataFrame(cen)
cen.to_csv(SAIDA / "cenario.csv", index=False)
evitaveis = cen["obitos_evitaveis"].sum()

# ----------------------------------------------------------------------------
# 5. Gráficos (HTML interativo; abra no navegador)
# ----------------------------------------------------------------------------
pa = por_ano.reset_index()
fig = px.line(pa.melt("ano", ["letalidade", "angioplastia", "em_hospital_com_icp"]), x="ano", y="value",
              color="variable", markers=True, title="IAM no SUS: letalidade cai enquanto o acesso à angioplastia cresce")
fig.update_yaxes(tickformat=".0%", title=None)
fig.write_html(SAIDA / "fig1_tendencia.html")

u = uf.reset_index()
fig = px.scatter(u, x="em_hospital_com_icp", y="letalidade_ajustada_%", size="internacoes", color="regiao",
                 text="uf", title="Quanto mais pacientes chegam a um hospital com angioplastia, menor a letalidade?")
fig.update_xaxes(tickformat=".0%", title="% das internações em hospital com angioplastia")
fig.write_html(SAIDA / "fig2_ufs.html")

# ----------------------------------------------------------------------------
# 6. Resumo
# ----------------------------------------------------------------------------
m = modelos.set_index("comparacao")
texto = f"""# P1 · Resultados (gerado automaticamente; confira antes de usar)

- **{f(len(i), 0)} internações por IAM** no SUS entre {min(ANOS)} e {max(ANOS)}.
- A letalidade hospitalar caiu de **{f(por_ano.letalidade.iloc[0] * 100)}%** para **{f(por_ano.letalidade.iloc[-1] * 100)}%**;
  a angioplastia passou de **{f(por_ano.angioplastia.iloc[0] * 100)}%** para **{f(por_ano.angioplastia.iloc[-1] * 100)}%**, e a fração
  internada em hospital com angioplastia, de **{f(por_ano.em_hospital_com_icp.iloc[0] * 100)}%** para **{f(por_ano.em_hospital_com_icp.iloc[-1] * 100)}%**.
- Tendência ajustada: RR {f(m.loc['Tendência anual da letalidade', 'RR'], 3)} por ano; ajustando pelo acesso, {f(m.loc['Tendência anual, ajustada pelo acesso', 'RR'], 3)}
  (parte da melhora acompanha a expansão do acesso).
- Internação em hospital com angioplastia: **RR {f(rr_hosp, 2)}** (IC95% {f(m.iloc[0]['ic95_inf'], 2)}–{f(m.iloc[0]['ic95_sup'], 2)}).
- Norte × Sudeste: RR {f(m.loc['Norte × Sudeste', 'RR'], 2)} → {f(m.loc['Norte × Sudeste, ajustado pelo acesso', 'RR'], 2)} ajustando pelo acesso.
  Nordeste × Sudeste: {f(m.loc['Nordeste × Sudeste', 'RR'], 2)} → {f(m.loc['Nordeste × Sudeste, ajustado pelo acesso', 'RR'], 2)}.
- Mulheres: RR de óbito {f(m.loc['Mulheres × homens (óbito)', 'RR'], 2)}; RR de receber angioplastia {f(m.loc['Mulheres × homens (receber angioplastia)', 'RR'], 2)}.
- **Cenário:** se todas as regiões levassem ao hospital com angioplastia a mesma fração de pacientes que o Sul
  ({f(meta * 100)}% em 2024), cerca de **{f(evitaveis, 0)} óbitos hospitalares por ano** seriam evitáveis (estimativa ilustrativa).
{sens}
"""
(SAIDA / "resumo.md").write_text(texto, encoding="utf-8")
print(texto)

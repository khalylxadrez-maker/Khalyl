"""Modelos estatísticos prontos para a Entrega A (evidência).

Todos usam regressão de Poisson com o log da população como offset, ou seja,
modelam TAXAS. A escala é estimada pelos dados (quase-Poisson), o que protege
contra a superdispersão comum em contagens do DATASUS.

- tendencia():           variação percentual anual (APC) com IC 95%
- razao_de_taxas():      compara grupos (ex.: regiões, sexos) ajustando por idade
- serie_interrompida():  efeito de um evento (ex.: pandemia, nova política) numa série mensal
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf


def _juntar(eventos: pd.DataFrame, populacao: pd.DataFrame, chaves: list[str], medida: str) -> pd.DataFrame:
    ev = eventos.groupby(chaves, observed=True)[medida].sum().rename("y")
    pop = populacao.groupby(chaves, observed=True)["populacao"].sum()
    df = pd.concat([ev, pop], axis=1).dropna(subset=["populacao"]).fillna({"y": 0}).reset_index()
    df = df[df["populacao"] > 0].copy()
    for c in chaves:  # patsy não entende tipos "nullable" do pandas
        if isinstance(df[c].dtype, pd.CategoricalDtype) or df[c].dtype == object or str(df[c].dtype) == "string":
            df[c] = df[c].astype(str)
        elif pd.api.types.is_numeric_dtype(df[c]):
            df[c] = df[c].astype("int64")
    df["y"] = df["y"].astype(float)
    df["populacao"] = df["populacao"].astype(float)
    df["log_pop"] = np.log(df["populacao"])
    return df


def _ajustar(formula: str, df: pd.DataFrame):
    return smf.glm(formula, data=df, family=sm.families.Poisson(), offset=df["log_pop"]).fit(scale="X2")


def tendencia(eventos, populacao, medida: str, ajustar_por: list[str] = ("faixa", "sexo")) -> dict:
    """APC: quanto a taxa muda, em %, a cada ano. Ajusta por idade e sexo por padrão."""
    ajustar_por = [c for c in ajustar_por]
    df = _juntar(eventos, populacao, ["ano"] + ajustar_por, medida)
    df["ano"] = df["ano"].astype(int)
    formula = "y ~ ano" + "".join(f" + C({c})" for c in ajustar_por)
    m = _ajustar(formula, df)
    b, (li, ls) = m.params["ano"], m.conf_int().loc["ano"]
    return {
        "apc_%": (np.exp(b) - 1) * 100,
        "ic95_inf_%": (np.exp(li) - 1) * 100,
        "ic95_sup_%": (np.exp(ls) - 1) * 100,
        "p_valor": m.pvalues["ano"],
        "anos": f"{df['ano'].min()}–{df['ano'].max()}",
        "modelo": m,
    }


def razao_de_taxas(eventos, populacao, medida: str, grupo: str, referencia=None, ajustar_por=("faixa", "sexo", "ano")) -> pd.DataFrame:
    """Razão de taxas (RT) de cada categoria de `grupo` em relação à `referencia`.

    `grupo` precisa existir também na população (ex.: uf, regiao, sexo, faixa).
    """
    ajustar_por = [c for c in ajustar_por if c != grupo]
    df = _juntar(eventos, populacao, [grupo] + ajustar_por, medida)
    df[grupo] = df[grupo].astype(str)
    ref = referencia if referencia is not None else df.groupby(grupo)["y"].sum().idxmax()
    termo = f"C({grupo}, Treatment(reference='{ref}'))"
    formula = f"y ~ {termo}" + "".join(f" + C({c})" for c in ajustar_por)
    m = _ajustar(formula, df)
    ic = m.conf_int()
    linhas = [{grupo: ref, "RT": 1.0, "ic95_inf": np.nan, "ic95_sup": np.nan, "p_valor": np.nan}]
    for nome in m.params.index:
        if nome.startswith(termo):
            cat = nome.split("[T.")[1].rstrip("]")
            linhas.append({
                grupo: cat,
                "RT": np.exp(m.params[nome]),
                "ic95_inf": np.exp(ic.loc[nome, 0]),
                "ic95_sup": np.exp(ic.loc[nome, 1]),
                "p_valor": m.pvalues[nome],
            })
    return pd.DataFrame(linhas).sort_values("RT", ascending=False)


def serie_interrompida(mensal: pd.DataFrame, medida: str, inicio_intervencao: str, fim_intervencao: str | None = None) -> dict:
    """Série temporal interrompida (ITS) com regressão segmentada de Poisson.

    mensal: colunas 'ano', 'mes', `medida` e 'populacao' (uma linha por mês).
    inicio_intervencao: 'AAAA-MM' (ex.: '2020-03' para a pandemia de COVID-19).
    fim_intervencao: opcional, para excluir o período de transição.

    Devolve a mudança de nível (efeito imediato, em %) e de tendência (por mês),
    ajustando por sazonalidade (mês do ano).
    """
    df = mensal.copy()
    df["ano"], df["mes"] = df["ano"].astype(int), df["mes"].astype(int)
    df["data"] = pd.to_datetime(df["ano"].astype(int).astype(str) + "-" + df["mes"].astype(int).astype(str).str.zfill(2) + "-01")
    df = df.sort_values("data").reset_index(drop=True)
    corte = pd.Timestamp(inicio_intervencao + "-01")
    df["t"] = np.arange(len(df))
    df["pos"] = (df["data"] >= corte).astype(int)
    df["t_pos"] = np.where(df["pos"] == 1, df["t"] - df.loc[df["pos"] == 1, "t"].min(), 0)
    df["y"] = df[medida].astype(float)
    df["log_pop"] = np.log(df["populacao"].astype(float))
    if fim_intervencao:
        df = df[(df["data"] < corte) | (df["data"] >= pd.Timestamp(fim_intervencao + "-01"))]
    m = _ajustar("y ~ t + pos + t_pos + C(mes)", df)
    ic = m.conf_int()

    def pct(nome):
        return {
            "efeito_%": (np.exp(m.params[nome]) - 1) * 100,
            "ic95_inf_%": (np.exp(ic.loc[nome, 0]) - 1) * 100,
            "ic95_sup_%": (np.exp(ic.loc[nome, 1]) - 1) * 100,
            "p_valor": m.pvalues[nome],
        }

    contrafactual = df.assign(pos=0, t_pos=0)
    df["esperado_sem_intervencao"] = m.predict(contrafactual, offset=contrafactual["log_pop"])
    df["ajustado"] = m.predict(df, offset=df["log_pop"])
    return {
        "mudanca_nivel": pct("pos"),
        "mudanca_tendencia_mensal": pct("t_pos"),
        "tendencia_pre_mensal": pct("t"),
        "excesso_observado_menos_esperado": float((df.loc[df.pos == 1, "y"] - df.loc[df.pos == 1, "esperado_sem_intervencao"]).sum()),
        "serie": df[["data", "y", "ajustado", "esperado_sem_intervencao"]],
        "modelo": m,
    }

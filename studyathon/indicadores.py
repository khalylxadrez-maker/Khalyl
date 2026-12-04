"""Taxas brutas e padronizadas por idade.

Por que padronizar? Estados com população mais velha têm mais óbitos
cardiovasculares só por causa da idade. A taxa padronizada responde: "qual
seria a taxa se todos tivessem a mesma estrutura etária?". É o que permite
comparar UFs entre si e o mesmo lugar ao longo dos anos.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C

POR = 100_000  # taxas por 100 mil habitantes


def carregar_populacao() -> pd.DataFrame:
    return pd.read_parquet(C.REFERENCIA / "populacao.parquet")


def pesos_padrao(tipo: str = "oms", pop: pd.DataFrame | None = None, ano: int = 2022) -> pd.Series:
    """Pesos por faixa etária: 'oms' (padrão mundial) ou 'brasil' (população do Brasil no ano)."""
    if tipo == "oms":
        w = pd.Series(C.PADRAO_OMS, dtype=float)
    elif tipo == "brasil":
        pop = carregar_populacao() if pop is None else pop
        w = pop[pop["ano"] == ano].groupby("faixa")["populacao"].sum().astype(float)
    else:
        raise ValueError("tipo deve ser 'oms' ou 'brasil'")
    w.index = w.index.astype(str)
    return w / w.sum()


def taxas(
    eventos: pd.DataFrame,
    populacao: pd.DataFrame,
    por: list[str],
    medida: str,
    padrao: str = "oms",
) -> pd.DataFrame:
    """Calcula, para cada combinação de `por`, eventos, população, taxa bruta e padronizada.

    eventos: tabela agregada (com colunas `por`, 'faixa', 'sexo' e a coluna `medida`).
    populacao: tabela de população JÁ FILTRADA como os eventos (mesmas UFs, sexos e faixas).
    `por` só pode conter colunas que também existem na população: ano, uf, sexo, faixa
    (ou colunas derivadas, como 'regiao', que o código cria a partir da UF).
    """
    ev = eventos.copy()
    pop = populacao.copy()
    for df in (ev, pop):
        if "regiao" in por and "regiao" not in df:
            df["regiao"] = df["uf"].astype(str).map(C.REGIAO_POR_SIGLA)
        df["faixa"] = df["faixa"].astype(str)
        for col in por:
            df[col] = df[col].astype(str) if df[col].dtype.name == "category" else df[col]

    total = ev.groupby(por, observed=True)[medida].sum().rename("eventos")
    pop_total = pop.groupby(por, observed=True)["populacao"].sum()

    out = pd.concat([total, pop_total.rename("populacao")], axis=1)
    out["taxa_bruta"] = out["eventos"] / out["populacao"] * POR

    if "faixa" in por:  # já estratificado por idade: não há o que padronizar
        ep = np.sqrt(out["eventos"]) / out["populacao"] * POR
        out["taxa_padronizada"] = out["taxa_bruta"]
        out["ic95_inf"] = (out["taxa_bruta"] - 1.96 * ep).clip(lower=0)
        out["ic95_sup"] = out["taxa_bruta"] + 1.96 * ep
        return out.reset_index()

    # Padronização direta: só eventos com faixa etária conhecida
    conhecidos = ev[ev["faixa"].isin(C.FAIXAS)]
    n = conhecidos.groupby(por + ["faixa"], observed=True)[medida].sum()
    p = pop.groupby(por + ["faixa"], observed=True)["populacao"].sum()
    estr = pd.concat([n.rename("n"), p.rename("p")], axis=1).fillna({"n": 0})
    estr = estr[estr["p"] > 0]
    w = pesos_padrao(padrao)  # padrão sempre do Brasil inteiro, não do recorte filtrado
    estr["w"] = estr.index.get_level_values("faixa").map(w).astype(float)
    estr["wt"] = estr["w"] * estr["n"] / estr["p"]
    estr["var"] = estr["w"] ** 2 * estr["n"] / estr["p"] ** 2
    soma_w = estr.groupby(level=por)["w"].sum()  # renormaliza se faltar alguma faixa (ex.: filtro de idade)
    padron = estr.groupby(level=por)["wt"].sum() / soma_w * POR
    ep = np.sqrt(estr.groupby(level=por)["var"].sum()) / soma_w * POR

    out["taxa_padronizada"] = padron
    out["ic95_inf"] = (padron - 1.96 * ep).clip(lower=0)
    out["ic95_sup"] = padron + 1.96 * ep
    return out.reset_index()


def filtrar_populacao(pop: pd.DataFrame, ufs=None, sexos=None, faixas=None, anos=None) -> pd.DataFrame:
    m = pd.Series(True, index=pop.index)
    if ufs is not None:
        m &= pop["uf"].isin(ufs)
    if sexos is not None:
        m &= pop["sexo"].isin(sexos)
    if faixas is not None:
        m &= pop["faixa"].isin(faixas)
    if anos is not None:
        m &= pop["ano"].isin(anos)
    return pop[m]


def variacao_percentual(inicio: float, fim: float) -> float:
    return (fim / inicio - 1) * 100 if inicio else np.nan

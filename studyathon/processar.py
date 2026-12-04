"""Junta os recortes baixados, trata e gera as tabelas usadas na análise e no dashboard."""

from __future__ import annotations

import logging

import pandas as pd

from . import config as C
from .tratar import agregar_mensal, agregar_sih, agregar_sim, tratar_sih, tratar_sim

log = logging.getLogger("studyathon")


def _juntar(pasta, funcao):
    arquivos = sorted((C.BRUTOS / pasta).glob("*.parquet"))
    if not arquivos:
        return None
    partes = []
    for a in arquivos:
        try:
            df = pd.read_parquet(a)
        except Exception as e:  # arquivo corrompido (ex.: download interrompido)
            log.error("%s ilegível (%s): apague e baixe de novo", a.name, e)
            continue
        if len(df):
            partes.append(funcao(df))
    if not partes:
        return None
    out = pd.concat(partes, ignore_index=True)
    # concat de categorias diferentes vira object: volta para category
    for col in out.columns:
        if out[col].dtype == object and col not in ("causas_atestado",):
            out[col] = out[col].astype("category")
    return out


def processar(apenas_capitulo_ix: bool = False) -> dict:
    """Gera dados/processados/{sim,sih}.parquet e as tabelas de dados/agregados/."""
    C.PROCESSADOS.mkdir(parents=True, exist_ok=True)
    C.AGREGADOS.mkdir(parents=True, exist_ok=True)
    resumo = {}

    sim = _juntar("sim", tratar_sim)
    if sim is not None:
        if apenas_capitulo_ix:
            sim = sim[sim["grupo"] != "Fora do capítulo IX"]
        sim.to_parquet(C.PROCESSADOS / "sim.parquet", index=False)
        agregar_sim(sim).to_parquet(C.AGREGADOS / "sim.parquet", index=False)
        agregar_mensal(sim, "sim").to_parquet(C.AGREGADOS / "sim_mensal.parquet", index=False)
        resumo["sim"] = len(sim)
        log.info("SIM: %d óbitos processados", len(sim))

    sih = _juntar("sih", tratar_sih)
    if sih is not None:
        # A mesma AIH pode ser reapresentada em outra competência: fica a mais recente
        antes = len(sih)
        sih = sih.sort_values("competencia").drop_duplicates("n_aih", keep="last")
        if antes - len(sih):
            log.info("SIH: %d AIH repetidas removidas", antes - len(sih))
        if apenas_capitulo_ix:
            sih = sih[sih["grupo"] != "Fora do capítulo IX"]
        sih.to_parquet(C.PROCESSADOS / "sih.parquet", index=False)
        agregar_sih(sih).to_parquet(C.AGREGADOS / "sih.parquet", index=False)
        agregar_mensal(sih, "sih").to_parquet(C.AGREGADOS / "sih_mensal.parquet", index=False)
        resumo["sih"] = len(sih)
        log.info("SIH: %d internações processadas", len(sih))

    resumo.update(processar_sinasc())

    if not resumo:
        log.warning("Nada para processar em %s. Rode o download antes.", C.BRUTOS)
    return resumo


def processar_sinasc() -> dict:
    """Prevalência ao nascer de cardiopatias congênitas (Q20-Q28) e síndrome de Down (Q90)."""
    tot = sorted((C.BRUTOS / "sinasc_total").glob("*.parquet"))
    if not tot:
        return {}
    nasc = pd.concat([pd.read_parquet(a) for a in tot], ignore_index=True)
    nasc = nasc.groupby(["ano", "mes", "uf"], as_index=False)["nascidos"].sum()
    partes = [pd.read_parquet(a) for a in sorted((C.BRUTOS / "sinasc").glob("*.parquet"))]
    anom = pd.concat([p for p in partes if len(p)], ignore_index=True)
    cod = anom["CODANOMAL"].astype("string").fillna("").str.upper()
    data = pd.to_datetime(anom["DTNASC"].astype("string").str.strip(), format="%d%m%Y", errors="coerce")
    a = pd.DataFrame({
        "ano": data.dt.year,
        "uf": anom["CODMUNRES"].astype("string").str[:2].map(C.SIGLA_POR_COD),
        "cardiopatia_congenita": cod.str.contains(r"Q2[0-8]", regex=True).astype(int),
        "sindrome_down": cod.str.contains("Q90", regex=False).astype(int),
        "qualquer_anomalia": 1,
    }).dropna(subset=["ano", "uf"])
    a["ano"] = a["ano"].astype("int16")
    ag = a.groupby(["ano", "uf"], as_index=False)[["cardiopatia_congenita", "sindrome_down", "qualquer_anomalia"]].sum()
    ag["down_com_cardiopatia"] = a[(a.sindrome_down == 1) & (a.cardiopatia_congenita == 1)].groupby(["ano", "uf"]).size().reindex(
        pd.MultiIndex.from_frame(ag[["ano", "uf"]])).fillna(0).astype(int).values
    nasc_ano = nasc.groupby(["ano", "uf"], as_index=False)["nascidos"].sum()
    nasc_ano["ano"] = nasc_ano["ano"].astype("int16")
    out = nasc_ano.merge(ag, on=["ano", "uf"], how="left").fillna(0)
    C.AGREGADOS.mkdir(parents=True, exist_ok=True)
    out.to_parquet(C.AGREGADOS / "sinasc.parquet", index=False)
    log.info("SINASC: %d nascidos, %d com cardiopatia congênita registrada", out.nascidos.sum(), out.cardiopatia_congenita.sum())
    return {"sinasc_nascidos": int(out.nascidos.sum())}

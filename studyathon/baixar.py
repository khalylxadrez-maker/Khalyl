"""Download dos dados do DATASUS via PySUS, já recortados para o tema.

Cada arquivo (UF × ano, ou UF × ano × mês no SIH) é baixado, filtrado pelos
CIDs de interesse e salvo em dados/brutos/. Se um arquivo já existir, ele é
pulado: dá para interromper e retomar o download sem perder nada.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

import pandas as pd

from . import config as C
from .tratar import COLUNAS_SIH, COLUNAS_SIM

log = logging.getLogger("studyathon")


def _pysus():
    try:
        import pysus
    except ImportError as e:  # pragma: no cover
        raise SystemExit("PySUS não está instalado. Rode: pip install -r requirements.txt") from e
    return pysus


def _caminhos_locais(bag, tentativas: int = 3) -> list[str]:
    """Baixa os arquivos do PySUS, tentando de novo em caso de falha de rede."""
    import time

    for i in range(tentativas):
        try:
            local = bag.download()
            p = local.paths
            return list(p() if callable(p) else p)
        except Exception:
            if i == tentativas - 1:
                raise
            time.sleep(5 * (i + 1))
    return []


def _ler(caminho: str, colunas: list[str]) -> pd.DataFrame:
    import pyarrow.parquet as pq

    existentes = set(pq.read_schema(caminho).names)
    return pd.read_parquet(caminho, columns=[c for c in colunas if c in existentes])


def _filtrar_cid(df: pd.DataFrame, colunas_cid: list[str], prefixos: tuple[str, ...] | None):
    if not prefixos:
        return df
    mascara = pd.Series(False, index=df.index)
    for col in colunas_cid:
        if col not in df:
            continue
        s = df[col].astype("string").fillna("").str.upper()
        if col.startswith("LINHA"):  # campo com vários CIDs: "*I219*I10X"
            for p in prefixos:
                mascara |= s.str.contains(f"*{p}", regex=False)
        else:
            mascara |= s.str.startswith(prefixos)
    return df[mascara]


def _apagar(caminhos: list[str]):
    for c in caminhos:
        try:
            os.remove(c)
        except OSError:
            pass


# Recorte padrão do SIH: capítulo IX + condições com paralelo clínico/genético.
# (O SIM vem com todas as causas: é pequeno e permite estudar causas competidoras.)
PREFIXOS_SIH = (
    "I", "B57", "D57", "E78", "N18",
    "E10", "E11", "E12", "E13", "E14",
    "Q20", "Q21", "Q22", "Q23", "Q24", "Q25", "Q26", "Q27", "Q28",
)


def baixar_sim(
    ufs: list[str],
    anos: list[int],
    prefixos_cid: tuple[str, ...] | None = None,
    causas_associadas: bool = False,
    manter_cache: bool = False,
) -> list[Path]:
    """Óbitos (SIM-DO). Filtra pela causa básica (ou também pelas causas do atestado)."""
    pysus = _pysus()
    destino = C.BRUTOS / "sim"
    destino.mkdir(parents=True, exist_ok=True)
    colunas_cid = ["CAUSABAS"] + (["LINHAA", "LINHAB", "LINHAC", "LINHAD", "LINHAII"] if causas_associadas else [])
    salvos = []
    for ano in anos:
        for uf in ufs:
            arq = destino / f"{uf}_{ano}.parquet"
            if arq.exists():
                salvos.append(arq)
                continue
            try:
                bag = pysus.ftp.sim(uf, ano, group="DO", show_progress=False)
                caminhos = _caminhos_locais(bag)
                if not caminhos:
                    log.warning("SIM %s %s: arquivo não disponível no DATASUS", uf, ano)
                    continue
                df = pd.concat([_ler(c, COLUNAS_SIM) for c in caminhos], ignore_index=True)
                df = _filtrar_cid(df, colunas_cid, prefixos_cid)
                df.to_parquet(arq, index=False)
                salvos.append(arq)
                log.info("SIM %s %s: %d óbitos salvos", uf, ano, len(df))
                if not manter_cache:
                    _apagar(caminhos)
            except Exception as e:  # segue para o próximo arquivo
                log.error("SIM %s %s: falhou (%s). Rode o comando de novo para tentar só os que faltam.", uf, ano, str(e)[:300])
    return salvos


def baixar_sih(
    ufs: list[str],
    anos: list[int],
    meses: list[int] = list(range(1, 13)),
    prefixos_cid: tuple[str, ...] | None = PREFIXOS_SIH,
    diagnosticos_secundarios: bool = False,
    manter_cache: bool = False,
) -> list[Path]:
    """Internações (SIH-RD). Ano/mês aqui são de COMPETÊNCIA (processamento), não de internação.

    Uma internação de dezembro pode ser processada em janeiro ou fevereiro do
    ano seguinte. Para analisar o ano X completo, baixe também alguns meses
    de X+1 e use a coluna `ano` (data da internação) na análise.
    """
    pysus = _pysus()
    destino = C.BRUTOS / "sih"
    destino.mkdir(parents=True, exist_ok=True)
    colunas_cid = ["DIAG_PRINC"] + (["DIAG_SECUN"] + [f"DIAGSEC{i}" for i in range(1, 10)] if diagnosticos_secundarios else [])
    colunas = COLUNAS_SIH + [c for c in colunas_cid if c not in COLUNAS_SIH]
    salvos = []
    for ano in anos:
        for mes in meses:
            for uf in ufs:
                arq = destino / f"{uf}_{ano}_{mes:02d}.parquet"
                if arq.exists():
                    salvos.append(arq)
                    continue
                try:
                    bag = pysus.ftp.sih(uf, ano, mes, group="RD", show_progress=False)
                    caminhos = _caminhos_locais(bag)
                    if not caminhos:
                        log.warning("SIH %s %s/%02d: arquivo não disponível", uf, ano, mes)
                        continue
                    df = pd.concat([_ler(c, colunas) for c in caminhos], ignore_index=True)
                    df = _filtrar_cid(df, colunas_cid, prefixos_cid)
                    df.to_parquet(arq, index=False)
                    salvos.append(arq)
                    log.info("SIH %s %s/%02d: %d internações salvas", uf, ano, mes, len(df))
                    if not manter_cache:
                        _apagar(caminhos)
                except Exception as e:
                    log.error("SIH %s %s/%02d: falhou (%s). Rode de novo para tentar só os que faltam.", uf, ano, mes, str(e)[:300])
    return salvos


def baixar_populacao(anos: list[int], manter_cache: bool = False) -> Path:
    """Projeção da população do IBGE por UF, sexo e idade simples (0 a 90+).

    Salva em dados/referencia/populacao.parquet já agregada em faixas quinquenais.
    """
    pysus = _pysus()
    partes = []
    for ano in anos:
        try:
            bag = pysus.ftp.ibge(ano, group="PROJ", show_progress=False)
            caminhos = _caminhos_locais(bag)
            if not caminhos:
                log.warning("População %s: não disponível", ano)
                continue
            for c in caminhos:
                partes.append(pd.read_parquet(c))
            if not manter_cache:
                _apagar(caminhos)
            log.info("População %s: ok", ano)
        except Exception as e:
            log.error("População %s: falhou (%s)", ano, e)
    if not partes:
        raise SystemExit("Nenhum ano de população foi baixado.")
    pop = pd.concat(partes, ignore_index=True)
    return salvar_populacao(pop)


def salvar_populacao(pop_ibge: pd.DataFrame) -> Path:
    """Converte a tabela PROJ do IBGE (ANO, UFCOD, IDADE='A0505', SEXO, POPULACAO)."""
    pop = pd.DataFrame({
        "ano": pd.to_numeric(pop_ibge["ANO"]).astype("int16"),
        "uf": pop_ibge["UFCOD"].astype(str).str.zfill(2).map(C.SIGLA_POR_COD),
        "sexo": pop_ibge["SEXO"].map({"M": "Masculino", "F": "Feminino"}),
        "idade": pd.to_numeric(pop_ibge["IDADE"].astype(str).str[1:3]),
        "populacao": pd.to_numeric(pop_ibge["POPULACAO"]),
    }).dropna(subset=["uf", "sexo"])
    pop["faixa"] = C.faixa_etaria(pop["idade"]).astype(str)
    pop = pop.groupby(["ano", "uf", "sexo", "faixa"], as_index=False)["populacao"].sum()
    C.REFERENCIA.mkdir(parents=True, exist_ok=True)
    destino = C.REFERENCIA / "populacao.parquet"
    if destino.exists():  # junta com anos já baixados antes
        antigo = pd.read_parquet(destino)
        antigo = antigo[~antigo["ano"].isin(pop["ano"].unique())]
        pop = pd.concat([antigo, pop], ignore_index=True)
    pop.sort_values(["ano", "uf", "sexo", "faixa"]).to_parquet(destino, index=False)
    return destino


COLUNAS_SINASC = ["DTNASC", "CODMUNRES", "SEXO", "RACACOR", "PESO", "GESTACAO",
                  "IDADEMAE", "CONSULTAS", "IDANOMAL", "CODANOMAL"]


def baixar_sinasc(ufs: list[str], anos: list[int], manter_cache: bool = False) -> list[Path]:
    """Nascidos vivos (SINASC). Salva, por UF e ano:

    - dados/brutos/sinasc/{uf}_{ano}.parquet: só os nascidos com alguma anomalia
      congênita registrada (para estudar cardiopatias congênitas, Q20-Q28);
    - dados/brutos/sinasc_total/{uf}_{ano}.parquet: total de nascidos por mês e
      UF de residência (o denominador da prevalência ao nascer).
    """
    pysus = _pysus()
    destino = C.BRUTOS / "sinasc"
    destino_tot = C.BRUTOS / "sinasc_total"
    destino.mkdir(parents=True, exist_ok=True)
    destino_tot.mkdir(parents=True, exist_ok=True)
    salvos = []
    for ano in anos:
        for uf in ufs:
            arq, arq_tot = destino / f"{uf}_{ano}.parquet", destino_tot / f"{uf}_{ano}.parquet"
            if arq.exists() and arq_tot.exists():
                salvos.append(arq)
                continue
            try:
                bag = pysus.ftp.sinasc(uf, ano, group="DN", show_progress=False)
                caminhos = _caminhos_locais(bag)
                if not caminhos:
                    log.warning("SINASC %s %s: não disponível", uf, ano)
                    continue
                df = pd.concat([_ler(c, COLUNAS_SINASC) for c in caminhos], ignore_index=True)
                data = pd.to_datetime(df["DTNASC"].astype("string").str.strip(), format="%d%m%Y", errors="coerce")
                tot = pd.DataFrame({
                    "ano": data.dt.year, "mes": data.dt.month,
                    "uf": df["CODMUNRES"].astype("string").str[:2].map(C.SIGLA_POR_COD),
                }).dropna().groupby(["ano", "mes", "uf"]).size().rename("nascidos").reset_index()
                tot.to_parquet(arq_tot, index=False)
                cod = df["CODANOMAL"].astype("string").fillna("").str.strip()
                anom = df[(df["IDANOMAL"].astype("string").str.strip() == "1") | (cod != "")]
                anom.to_parquet(arq, index=False)
                salvos.append(arq)
                log.info("SINASC %s %s: %d nascidos, %d com anomalia", uf, ano, len(df), len(anom))
                if not manter_cache:
                    _apagar(caminhos)
            except Exception as e:
                log.error("SINASC %s %s: falhou (%s). Rode de novo para tentar só os que faltam.", uf, ano, str(e)[:300])
    return salvos

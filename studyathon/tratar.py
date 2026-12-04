"""Tratamento dos microdados do SIM e do SIH para um formato padronizado.

As duas bases saem com as mesmas colunas básicas (ano, mes, uf, sexo, faixa,
raca_cor, cid, grupo, condicao), o que permite comparar óbitos e internações.
"""

import numpy as np
import pandas as pd

from . import config as C

# Colunas lidas de cada base (ler só o necessário economiza muita memória)
COLUNAS_SIM = [
    "DTOBITO", "DTNASC", "IDADE", "SEXO", "RACACOR", "ESC", "CODMUNRES",
    "CODMUNOCOR", "LOCOCOR", "CAUSABAS", "LINHAA", "LINHAB", "LINHAC",
    "LINHAD", "LINHAII", "ASSISTMED", "NECROPSIA",
]
COLUNAS_SIH = [
    "N_AIH", "IDENT", "DT_INTER", "DT_SAIDA", "NASC", "IDADE", "COD_IDADE",
    "SEXO", "RACA_COR", "MUNIC_RES", "MUNIC_MOV", "CNES", "DIAG_PRINC",
    "DIAG_SECUN", "PROC_REA", "CAR_INT", "MORTE", "DIAS_PERM", "UTI_MES_TO",
    "MARCA_UTI", "VAL_TOT", "VAL_UTI", "COMPLEX", "ANO_CMPT", "MES_CMPT",
    "COBRANCA",  # motivo de saída: alta, transferência, óbito…
] + [f"DIAGSEC{i}" for i in range(1, 10)]

MOTIVO_SAIDA = {"1": "Alta", "2": "Permanência", "3": "Transferência", "4": "Óbito",
                "5": "Encerramento administrativo", "6": "Alta", "7": "Alta"}

# Comorbidades a partir dos diagnósticos secundários (preenchimento desigual: use com cautela)
COMORBIDADES = {
    "dm": ("E10", "E11", "E12", "E13", "E14"),
    "has": ("I10", "I11", "I12", "I13", "I15"),
    "drc": ("N18",),
    "ic": ("I50",),
}


def _texto(s):
    return s.astype("string").str.strip()


def _uf_de_municipio(cod_mun):
    return _texto(cod_mun).str[:2].map(C.SIGLA_POR_COD).fillna(C.IGNORADO)


def idade_sim(idade):
    """Decodifica a IDADE do SIM (1º dígito = unidade, 2 últimos = valor).

    0 minutos, 1 horas, 2 dias, 3 meses -> menos de 1 ano;
    4 anos; 5 = 100 anos ou mais (5XX = 100 + XX); 9 = ignorado.
    """
    s = _texto(idade).str.zfill(3)
    unidade = s.str[0]
    valor = pd.to_numeric(s.str[1:], errors="coerce")
    anos = pd.Series(np.nan, index=s.index)
    anos[unidade.isin(["0", "1", "2", "3"])] = 0
    anos[unidade == "4"] = valor[unidade == "4"]
    anos[unidade == "5"] = 100 + valor[unidade == "5"]
    return anos


def idade_sih(idade, cod_idade):
    """Decodifica a idade do SIH: COD_IDADE 2 = dias, 3 = meses, 4 = anos, 5 = centenas."""
    valor = pd.to_numeric(idade, errors="coerce")
    cod = _texto(cod_idade)
    anos = pd.Series(np.nan, index=valor.index)
    anos[cod.isin(["0", "1", "2", "3"])] = 0
    anos[cod == "4"] = valor[cod == "4"]
    anos[cod == "5"] = 100 + valor[cod == "5"]
    return anos


def _data(s, formato):
    return pd.to_datetime(_texto(s), format=formato, errors="coerce")


def _base_comum(df, data, idade_anos, sexo, raca, mun_res, cid):
    out = pd.DataFrame(index=df.index)
    out["data"] = data
    out["ano"] = data.dt.year.astype("Int16")
    out["mes"] = data.dt.month.astype("Int8")
    out["cod_mun_res"] = _texto(mun_res).str[:6]
    out["uf"] = _uf_de_municipio(mun_res)
    out["regiao"] = out["uf"].map(C.REGIAO_POR_SIGLA).fillna(C.IGNORADO)
    out["sexo"] = sexo.fillna(C.IGNORADO)
    out["idade"] = idade_anos.astype("Float32")
    out["faixa"] = C.faixa_etaria(idade_anos).cat.add_categories([C.IGNORADO]).fillna(C.IGNORADO)
    out["raca_cor"] = raca.fillna(C.IGNORADO)
    out["cid"] = _texto(cid).str.upper().str[:4]
    out["grupo"], out["condicao"] = C.classificar_cid(out["cid"])
    for col in ["uf", "regiao", "sexo", "raca_cor"]:
        out[col] = out[col].astype("category")
    return out


def tratar_sim(df: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por óbito, com causa básica decodificada."""
    out = _base_comum(
        df,
        data=_data(df["DTOBITO"], "%d%m%Y"),
        idade_anos=idade_sim(df["IDADE"]),
        sexo=_texto(df["SEXO"]).map(C.SEXO_SIM),
        raca=_texto(df["RACACOR"]).map(C.RACA_SIM),
        mun_res=df["CODMUNRES"],
        cid=df["CAUSABAS"],
    )
    out["local_obito"] = (
        _texto(df["LOCOCOR"]).map(C.LOCAL_OBITO_SIM).fillna(C.IGNORADO).astype("category")
    )
    if "ESC" in df:
        out["escolaridade"] = (
            _texto(df["ESC"]).map(C.ESCOLARIDADE_SIM).fillna(C.IGNORADO).astype("category")
        )
    # Todas as causas mencionadas no atestado (útil para causas múltiplas, ex.: diabetes)
    linhas = [c for c in ["LINHAA", "LINHAB", "LINHAC", "LINHAD", "LINHAII"] if c in df]
    if linhas:
        out["causas_atestado"] = (
            df[linhas].astype("string").fillna("").agg("".join, axis=1).str.replace("*", " ", regex=False).str.strip()
        )
    return out


def tratar_sih(df: pd.DataFrame, apenas_aih_principal: bool = True) -> pd.DataFrame:
    """Uma linha por internação (AIH), com diagnóstico principal decodificado.

    Por padrão mantém só AIH tipo 1 (normal). AIH tipo 5 (longa permanência)
    repete a mesma internação e contaria o paciente duas vezes.
    """
    if apenas_aih_principal and "IDENT" in df:
        df = df[_texto(df["IDENT"]) == "1"]
    out = _base_comum(
        df,
        data=_data(df["DT_INTER"], "%Y%m%d"),
        idade_anos=idade_sih(df["IDADE"], df["COD_IDADE"]),
        sexo=_texto(df["SEXO"]).map(C.SEXO_SIH),
        raca=_texto(df["RACA_COR"]).map(C.RACA_SIH),
        mun_res=df["MUNIC_RES"],
        cid=df["DIAG_PRINC"],
    )
    out["data_saida"] = _data(df["DT_SAIDA"], "%Y%m%d")
    out["n_aih"] = _texto(df["N_AIH"])
    out["cnes"] = _texto(df["CNES"])
    out["uf_internacao"] = _uf_de_municipio(df["MUNIC_MOV"]).astype("category")
    out["procedimento"] = _texto(df["PROC_REA"])
    out["carater"] = (
        _texto(df["CAR_INT"]).map(C.CARATER_SIH).fillna("Outros").astype("category")
    )
    out["obito"] = pd.to_numeric(df["MORTE"], errors="coerce").fillna(0).astype("int8")
    out["dias_perm"] = pd.to_numeric(df["DIAS_PERM"], errors="coerce").astype("Float32")
    out["dias_uti"] = pd.to_numeric(df["UTI_MES_TO"], errors="coerce").fillna(0).astype("Float32")
    out["uti"] = (out["dias_uti"] > 0).astype("int8")
    out["valor_total"] = pd.to_numeric(df["VAL_TOT"], errors="coerce").astype("Float64")
    out["competencia"] = _texto(df["ANO_CMPT"]) + "-" + _texto(df["MES_CMPT"]).str.zfill(2)
    if "COBRANCA" in df:
        cob = _texto(df["COBRANCA"]).str.zfill(2)
        out["motivo_saida"] = cob.str[0].map(MOTIVO_SAIDA).fillna("Outros").astype("category")
        out["transferencia"] = (cob == "31").astype("int8")
    sec = [c for c in df.columns if c.startswith("DIAGSEC") or c == "DIAG_SECUN"]
    if sec:
        todos = df[sec[0]].astype("string").fillna("")
        for c in sec[1:]:  # concatenação vetorizada (agg por linha é lenta em milhões de linhas)
            todos = todos + " " + df[c].astype("string").fillna("")
        todos = todos.str.upper()
        for nome, prefixos in COMORBIDADES.items():
            out[nome] = todos.str.contains("|".join(rf"\b{p}" for p in prefixos), regex=True).astype("int8")
    return out


# ---------------------------------------------------------------------------
# Agregação: tabelas leves para o dashboard (uma linha por combinação)
# ---------------------------------------------------------------------------
DIM_COMUNS = ["ano", "uf", "sexo", "faixa", "raca_cor", "grupo", "condicao"]


def _inteiros(df: pd.DataFrame) -> pd.DataFrame:
    for c in ("ano", "mes"):
        if c in df:
            df[c] = df[c].astype("int16")
    return df


def agregar_sim(sim: pd.DataFrame) -> pd.DataFrame:
    dims = DIM_COMUNS + ["local_obito"]
    return _inteiros(
        sim.dropna(subset=["ano"])
        .groupby(dims, observed=True)
        .size()
        .rename("obitos")
        .reset_index()
    )


def agregar_sih(sih: pd.DataFrame) -> pd.DataFrame:
    dims = DIM_COMUNS + ["carater"]
    return _inteiros(
        sih.dropna(subset=["ano"])
        .groupby(dims, observed=True)
        .agg(
            internacoes=("obito", "size"),
            obitos_hosp=("obito", "sum"),
            internacoes_uti=("uti", "sum"),
            dias_perm=("dias_perm", "sum"),
            valor_total=("valor_total", "sum"),
        )
        .reset_index()
    )


DIM_MENSAL = ["ano", "mes", "uf", "sexo", "faixa", "grupo", "condicao"]


def agregar_mensal(df: pd.DataFrame, base: str) -> pd.DataFrame:
    """Série mensal (para sazonalidade e séries interrompidas), com menos dimensões."""
    g = df.dropna(subset=["ano", "mes"]).groupby(DIM_MENSAL, observed=True)
    if base == "sim":
        return _inteiros(g.size().rename("obitos").reset_index())
    return _inteiros(g.agg(
        internacoes=("obito", "size"),
        obitos_hosp=("obito", "sum"),
        valor_total=("valor_total", "sum"),
    ).reset_index())

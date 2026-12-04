"""Códigos, tabelas de referência e caminhos usados no projeto.

Tudo o que é "conhecimento do DATASUS" (o que significa cada código) fica aqui,
para o resto do código ficar limpo e para a equipe ter um só lugar para conferir.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
BRUTOS = DADOS / "brutos"            # recortes baixados (não vão para o git)
PROCESSADOS = DADOS / "processados"  # microdados tratados (não vão para o git)
AGREGADOS = DADOS / "agregados"      # tabelas agregadas, leves, usadas no dashboard
REFERENCIA = DADOS / "referencia"
SAIDAS = RAIZ / "saidas"

# ---------------------------------------------------------------------------
# Unidades da Federação (código IBGE de 2 dígitos)
# ---------------------------------------------------------------------------
UFS = {
    "11": ("RO", "Rondônia", "Norte"),
    "12": ("AC", "Acre", "Norte"),
    "13": ("AM", "Amazonas", "Norte"),
    "14": ("RR", "Roraima", "Norte"),
    "15": ("PA", "Pará", "Norte"),
    "16": ("AP", "Amapá", "Norte"),
    "17": ("TO", "Tocantins", "Norte"),
    "21": ("MA", "Maranhão", "Nordeste"),
    "22": ("PI", "Piauí", "Nordeste"),
    "23": ("CE", "Ceará", "Nordeste"),
    "24": ("RN", "Rio Grande do Norte", "Nordeste"),
    "25": ("PB", "Paraíba", "Nordeste"),
    "26": ("PE", "Pernambuco", "Nordeste"),
    "27": ("AL", "Alagoas", "Nordeste"),
    "28": ("SE", "Sergipe", "Nordeste"),
    "29": ("BA", "Bahia", "Nordeste"),
    "31": ("MG", "Minas Gerais", "Sudeste"),
    "32": ("ES", "Espírito Santo", "Sudeste"),
    "33": ("RJ", "Rio de Janeiro", "Sudeste"),
    "35": ("SP", "São Paulo", "Sudeste"),
    "41": ("PR", "Paraná", "Sul"),
    "42": ("SC", "Santa Catarina", "Sul"),
    "43": ("RS", "Rio Grande do Sul", "Sul"),
    "50": ("MS", "Mato Grosso do Sul", "Centro-Oeste"),
    "51": ("MT", "Mato Grosso", "Centro-Oeste"),
    "52": ("GO", "Goiás", "Centro-Oeste"),
    "53": ("DF", "Distrito Federal", "Centro-Oeste"),
}
SIGLA_POR_COD = {cod: v[0] for cod, v in UFS.items()}
REGIAO_POR_SIGLA = {v[0]: v[2] for v in UFS.values()}
NOME_POR_SIGLA = {v[0]: v[1] for v in UFS.values()}
TODAS_UFS = [v[0] for v in UFS.values()]

# ---------------------------------------------------------------------------
# Faixas etárias (quinquenais até 85+), compatíveis com a padronização da OMS
# ---------------------------------------------------------------------------
FAIXAS = [f"{i:02d}-{i + 4:02d}" for i in range(0, 85, 5)] + ["85+"]


def faixa_etaria(idade_anos):
    """Converte idade em anos (pd.Series numérica) para a faixa quinquenal."""
    import pandas as pd

    limites = list(range(0, 90, 5)) + [200]
    return pd.cut(idade_anos, bins=limites, right=False, labels=FAIXAS)


# População padrão mundial da OMS (Ahmad et al., 2001), pesos por 100.000,
# com as faixas de 85 anos ou mais somadas em "85+".
PADRAO_OMS = dict(zip(FAIXAS, [
    8860, 8690, 8600, 8470, 8220, 7930, 7610, 7150, 6590,
    6040, 5370, 4550, 3720, 2960, 2210, 1520, 910, 635,
]))

# ---------------------------------------------------------------------------
# CID-10, capítulo IX (I00-I99): doenças do aparelho circulatório
# ---------------------------------------------------------------------------
# Grupos do capítulo (agrupamentos oficiais da CID-10)
GRUPOS_CID = [
    ("I00", "I09", "Doença reumática"),
    ("I10", "I15", "Doenças hipertensivas"),
    ("I20", "I25", "Doenças isquêmicas do coração"),
    ("I26", "I28", "Doença cardiopulmonar e da circulação pulmonar"),
    ("I30", "I52", "Outras formas de doença do coração"),
    ("I60", "I69", "Doenças cerebrovasculares"),
    ("I70", "I79", "Doenças das artérias, arteríolas e capilares"),
    ("I80", "I89", "Doenças das veias e vasos linfáticos"),
    ("I95", "I99", "Outros transtornos do aparelho circulatório"),
]

# Condições específicas, mais úteis para perguntas de pesquisa.
# A ordem importa: a primeira regra que casar vence.
CONDICOES_CID = [
    ("I21", "I22", "Infarto agudo do miocárdio"),
    ("I20", "I25", "Outras doenças isquêmicas do coração"),
    ("I60", "I62", "AVC hemorrágico"),
    ("I63", "I63", "AVC isquêmico"),
    ("I64", "I64", "AVC não especificado"),
    ("I65", "I69", "Outras doenças cerebrovasculares e sequelas"),
    ("I50", "I50", "Insuficiência cardíaca"),
    ("I48", "I48", "Fibrilação e flutter atrial"),
    ("I46", "I46", "Parada cardíaca"),
    ("I10", "I15", "Doenças hipertensivas"),
    ("I26", "I26", "Embolia pulmonar"),
    ("I00", "I09", "Doença reumática"),
    ("I80", "I82", "Trombose venosa e flebite"),
    ("I71", "I71", "Aneurisma e dissecção da aorta"),
    ("I00", "I99", "Outras doenças do aparelho circulatório"),
]


# Fora do capítulo IX: causas que importam para perguntas cardiovasculares
# (causas competidoras, códigos mal definidos, doenças com paralelo genético)
CONDICOES_EXTRA_4 = {  # regras de 4 caracteres, avaliadas primeiro
    "B572": "Cardiopatia chagásica crônica",
    "E780": "Hipercolesterolemia pura (inclui familiar)",
    "B342": "COVID-19",  # infecção por coronavírus: usada para COVID-19 em 2020
}
CONDICOES_EXTRA = [
    ("B57", "B57", "Doença de Chagas (outras formas)"),
    ("D57", "D57", "Doença falciforme"),
    ("E10", "E14", "Diabetes mellitus"),
    ("E78", "E78", "Outras dislipidemias"),
    ("N18", "N18", "Doença renal crônica"),
    ("Q20", "Q28", "Malformações congênitas do coração e grandes vasos"),
    ("R00", "R99", "Causas mal definidas (capítulo XVIII)"),
    ("U07", "U07", "COVID-19"),
    ("C00", "D48", "Neoplasias"),
    ("J09", "J18", "Influenza e pneumonia"),
    ("V01", "Y98", "Causas externas"),
]
OUTRAS_CAUSAS = "Outras causas"
CONDICOES_CAP_IX = list(dict.fromkeys(n for _, _, n in CONDICOES_CID))
FORA_IX = "Fora do capítulo IX"


def _faixa_cid(cid3, regras):
    for ini, fim, nome in regras:
        if ini <= cid3 <= fim:
            return nome
    return None


def classificar_cid(cids):
    """Recebe uma Series de códigos CID-10 (ex.: 'I219') e devolve (grupo, condicao).

    No capítulo IX, `grupo` é o agrupamento oficial e `condicao` a condição específica.
    Fora dele, `grupo` = "Fora do capítulo IX" e `condicao` diz qual causa é
    (ex.: Doença de Chagas, Diabetes, Causas mal definidas, COVID-19).
    """
    cid4 = cids.fillna("").str.upper().str[:4]
    uniq = cid4.unique()
    grupo, cond = {}, {}
    for c in uniq:
        c3 = c[:3]
        g = _faixa_cid(c3, GRUPOS_CID) if c3.startswith("I") else None
        if g:
            grupo[c], cond[c] = g, _faixa_cid(c3, CONDICOES_CID)
        else:
            grupo[c] = FORA_IX
            cond[c] = CONDICOES_EXTRA_4.get(c) or _faixa_cid(c3, CONDICOES_EXTRA) or OUTRAS_CAUSAS
    return cid4.map(grupo).astype("category"), cid4.map(cond).astype("category")


# ---------------------------------------------------------------------------
# Códigos das variáveis (atenção: SIM e SIH usam códigos DIFERENTES para raça/cor)
# ---------------------------------------------------------------------------
SEXO_SIM = {"1": "Masculino", "2": "Feminino"}
SEXO_SIH = {"1": "Masculino", "2": "Feminino", "3": "Feminino"}

RACA_SIM = {"1": "Branca", "2": "Preta", "3": "Amarela", "4": "Parda", "5": "Indígena"}
RACA_SIH = {"01": "Branca", "02": "Preta", "03": "Parda", "04": "Amarela", "05": "Indígena"}

LOCAL_OBITO_SIM = {
    "1": "Hospital",
    "2": "Outro estabelecimento de saúde",
    "3": "Domicílio",
    "4": "Via pública",
    "5": "Outros",
    "6": "Aldeia indígena",
}

CARATER_SIH = {"01": "Eletivo", "02": "Urgência"}  # demais códigos = acidentes/outros

ESCOLARIDADE_SIM = {  # variável ESC (anos de estudo)
    "1": "Nenhuma",
    "2": "1 a 3 anos",
    "3": "4 a 7 anos",
    "4": "8 a 11 anos",
    "5": "12 anos ou mais",
}

IGNORADO = "Ignorado"

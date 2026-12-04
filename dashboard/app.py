"""Dashboard (Entrega B): retrato da saúde cardiovascular no Brasil com dados do DATASUS.

Rodar:  streamlit run dashboard/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studyathon import analise  # noqa: E402
from studyathon import config as C  # noqa: E402
from studyathon import indicadores as I  # noqa: E402

st.set_page_config(page_title="Retrato cardiovascular · DATASUS", page_icon="❤️", layout="wide")

CORES_REGIAO = {
    "Norte": "#2a9d8f", "Nordeste": "#e9c46a", "Centro-Oeste": "#f4a261",
    "Sudeste": "#e76f51", "Sul": "#264653",
}
CORES_SEXO = {"Feminino": "#c0392b", "Masculino": "#2c6fbb"}
COR_PRINCIPAL = "#b5172b"

# Mapa em "ladrilhos": cada UF vira um quadrado na posição aproximada do mapa
LADRILHOS = {
    "RR": (0, 2), "AP": (0, 4),
    "AM": (1, 1), "PA": (1, 3), "MA": (1, 4), "CE": (1, 5), "RN": (1, 6),
    "AC": (2, 0), "RO": (2, 1), "MT": (2, 2), "TO": (2, 3), "PI": (2, 4), "PE": (2, 5), "PB": (2, 6),
    "MS": (3, 2), "GO": (3, 3), "DF": (3, 4), "BA": (3, 5), "AL": (3, 6),
    "PR": (4, 2), "SP": (4, 3), "MG": (4, 4), "ES": (4, 5), "SE": (4, 6),
    "SC": (5, 2), "RJ": (5, 4),
    "RS": (6, 2),
}

BASES = {
    "Óbitos (SIM)": {"arquivo": "sim", "medida": "obitos", "nome": "óbitos", "Nome": "Óbitos"},
    "Internações no SUS (SIH)": {"arquivo": "sih", "medida": "internacoes", "nome": "internações", "Nome": "Internações"},
}


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Carregando dados…")
def carregar(arquivo: str):
    anual = pd.read_parquet(C.AGREGADOS / f"{arquivo}.parquet")
    mensal = pd.read_parquet(C.AGREGADOS / f"{arquivo}_mensal.parquet")
    for df in (anual, mensal):
        for col in df.columns:
            if df[col].dtype.name == "category":
                df[col] = df[col].astype(str)
        df["ano"] = df["ano"].astype(int)
    return anual, mensal


@st.cache_data
def carregar_pop():
    return I.carregar_populacao()


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def ano_incompleto(mensal: pd.DataFrame, medida: str, ult: int):
    """Detecta se o último ano ainda está em processamento.

    Compara cada mês com o mesmo mês do ano anterior. O crescimento típico vem do 1º semestre; os meses
    finais que ficam mais de 5% abaixo dele estão incompletos. Devolve (ano, nº de meses completos)
    ou (None, 12).
    """
    tot = mensal.groupby(["ano", "mes"])[medida].sum()
    if (ult - 1) not in tot.index.get_level_values(0):
        return None, 12
    r = [tot.get((ult, m), 0) / max(tot.get((ult - 1, m), 0), 1) for m in range(1, 13)]
    base = float(np.median(r[:6]))
    k = 0
    while k < 12 and r[k] >= 0.95 * base:
        k += 1
    return (ult, k) if 6 <= k < 12 else (None, 12)


def fatores_por_ano(ev_m: pd.DataFrame, medida: str, ano_prov: int, k: int, modo: str) -> dict:
    """Fator que multiplica as contagens anuais de cada ano.

    estimar: no ano provisório, os meses incompletos são completados com o mesmo mês do ano anterior
    vezes o crescimento observado nos meses completos (o fator vale para o recorte filtrado).
    mesmos_meses: todos os anos passam a contar só jan–k (fração jan–k de cada ano).
    """
    t = ev_m.groupby(["ano", "mes"])[medida].sum()
    def soma(a, ate=12, desde=1):
        return sum(t.get((a, m), 0) for m in range(desde, ate + 1))
    if modo == "estimar":
        obs, ant = soma(ano_prov), soma(ano_prov - 1, k)
        if not obs or not ant:
            return {}
        g = soma(ano_prov, k) / ant
        esperado = soma(ano_prov, k) + g * soma(ano_prov - 1, 12, k + 1)
        return {ano_prov: esperado / obs}
    if modo == "mesmos_meses":
        return {a: soma(a, k) / soma(a) for a in t.index.get_level_values(0).unique() if soma(a)}
    return {}


faltando = [f for f in ["sim", "sih"] if not (C.AGREGADOS / f"{f}.parquet").exists()]
if len(faltando) == 2:
    st.error(
        "Nenhum dado encontrado em `dados/agregados/`. Rode antes:\n\n"
        "```\npython -m studyathon tudo\n```"
    )
    st.stop()

# ---------------------------------------------------------------------------
# Filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    opcoes_base = [b for b, v in BASES.items() if v["arquivo"] not in faltando]
    base_nome = st.radio("Base de dados", opcoes_base)
    B = BASES[base_nome]
    anual, mensal = carregar(B["arquivo"])
    pop = carregar_pop()

    presentes = set(anual["condicao"].unique())
    padrao_cond = [c for c in C.CONDICOES_CAP_IX if c in presentes]
    condicoes = padrao_cond + sorted(presentes - set(padrao_cond))
    sel_cond = st.multiselect(
        "Condição (CID-10)", condicoes, default=padrao_cond,
        help="Por padrão, todo o capítulo IX (doenças do aparelho circulatório). Abaixo dele, causas "
             "relacionadas: Chagas, falciforme, diabetes, dislipidemias, cardiopatias congênitas, causas mal definidas, COVID-19…",
    )

    # Descarta anos com cobertura incompleta: no SIH, internações de anos anteriores ao
    # primeiro arquivo baixado (e o último ano, ainda em processamento) aparecem pela metade.
    por_ano_n = anual.groupby("ano")[B["medida"]].sum()
    anos_validos = sorted(a for a, n in por_ano_n.items()
                          if n >= 0.8 * por_ano_n.median() and a in set(pop["ano"]))
    # Último ano ainda em processamento? (AIH chegam com meses de atraso)
    ano_prov, meses_ok = ano_incompleto(mensal, B["medida"], anos_validos[-1])
    modo_prov = "estimar"
    if ano_prov:
        nome_meses = f"jan–{MESES[meses_ok - 1]}"
        modo_prov = st.radio(
            f"{ano_prov} ainda incompleto",
            ["estimar", "mesmos_meses", "excluir"],
            format_func=lambda x: {
                "estimar": f"Estimar {ano_prov} completo (provisório)",
                "mesmos_meses": f"Comparar só {nome_meses} de todos os anos",
                "excluir": f"Deixar {ano_prov} de fora",
            }[x],
            help=f"Em {ano_prov}, só {nome_meses} estão completos no DATASUS: os meses seguintes ainda "
                 "recebem AIH atrasadas. Somar o ano como está criaria uma queda falsa no fim da série.",
        )
        if modo_prov == "excluir":
            anos_validos = anos_validos[:-1]
    a_min, a_max = min(anos_validos), max(anos_validos)
    sel_anos = st.slider("Período", a_min, a_max, (a_min, a_max))

    regioes = list(CORES_REGIAO)
    sel_reg = st.multiselect("Região", regioes, default=regioes)
    ufs_reg = sorted(u for u in C.TODAS_UFS if C.REGIAO_POR_SIGLA[u] in sel_reg)
    sel_ufs = st.multiselect("UF (vazio = todas da região)", ufs_reg, default=[])
    ufs = sel_ufs or ufs_reg

    sel_sexo = st.multiselect("Sexo", ["Feminino", "Masculino"], default=["Feminino", "Masculino"])
    f_ini, f_fim = st.select_slider("Faixa etária", options=C.FAIXAS, value=(C.FAIXAS[0], C.FAIXAS[-1]))
    faixas = C.FAIXAS[C.FAIXAS.index(f_ini): C.FAIXAS.index(f_fim) + 1]

    padrao = st.radio(
        "Padronização por idade", ["oms", "brasil"],
        format_func=lambda x: {"oms": "População mundial (OMS)", "brasil": "População do Brasil (2022)"}[x],
        help="Taxas padronizadas permitem comparar lugares e anos com estruturas etárias diferentes.",
    )
    st.caption("Fontes: SIM e SIH/SUS (DATASUS) via PySUS; projeções de população do IBGE.")

if not sel_cond or not sel_sexo or not ufs:
    st.warning("Selecione ao menos uma condição, um sexo e uma UF.")
    st.stop()

anos = list(range(sel_anos[0], sel_anos[1] + 1))


def filtrar(df, com_anos=True):
    m = df["condicao"].isin(sel_cond) & df["uf"].isin(ufs) & df["sexo"].isin(sel_sexo) & df["faixa"].isin(faixas)
    if com_anos:
        m &= df["ano"].isin(anos)
    return df[m]


ev = filtrar(anual)
ev_m = filtrar(mensal)

# Ano provisório: corrige as contagens anuais (taxas, tendência, mapa e cenários usam a tabela anual)
fatores = fatores_por_ano(filtrar(mensal, com_anos=False), B["medida"], ano_prov, meses_ok, modo_prov) if ano_prov else {}
if fatores:
    ev = ev.copy()
    f_ano = ev["ano"].map(fatores).fillna(1.0)
    for col in [B["medida"], "obitos_hosp", "valor_total"]:
        if col in ev:
            ev[col] = ev[col] * f_ano
prov = ano_prov if (ano_prov and modo_prov == "estimar" and ano_prov in anos) else None
sufixo_periodo = f" (jan–{MESES[meses_ok - 1]})" if (ano_prov and modo_prov == "mesmos_meses") else ""


def marcar_provisorio(fig):
    """Sombreia o ano provisório nos gráficos com eixo de anos."""
    if prov:
        fig.add_vrect(x0=prov - .5, x1=prov + .5, fillcolor="gray", opacity=.12, line_width=0,
                      annotation_text="provisório", annotation_position="top left")
    return fig
pop_f = I.filtrar_populacao(pop, ufs=ufs, sexos=sel_sexo, faixas=faixas, anos=anos)
medida = B["medida"]

if ev.empty:
    st.warning("Nenhum registro com esses filtros.")
    st.stop()

por_ano = I.taxas(ev, pop_f, ["ano"], medida, padrao)
por_ano["ano"] = por_ano["ano"].astype(int)

# ---------------------------------------------------------------------------
# Cabeçalho e indicadores
# ---------------------------------------------------------------------------
st.title("❤️ Retrato da saúde cardiovascular no Brasil")
txt_cond = "todas as doenças do aparelho circulatório" if set(sel_cond) >= set(padrao_cond) else ", ".join(sel_cond)
st.markdown(
    f"**{B['Nome']}** por {txt_cond.lower() if len(sel_cond) < 4 else 'condições selecionadas'} · "
    f"{sel_anos[0]}–{sel_anos[1]} · {'Brasil' if len(ufs) == 27 else ', '.join(ufs)} · "
    f"{' e '.join(s.lower() for s in sel_sexo)} · {f_ini} a {f_fim} anos"
)

primeiro, ultimo = por_ano.iloc[0], por_ano.iloc[-1]
ano_ini, ano_fim = int(primeiro["ano"]), int(ultimo["ano"])
try:
    tend = analise.tendencia(ev, pop_f, medida) if len(anos) >= 3 else None
except Exception:
    tend = None

k = st.columns(5)
k[0].metric(f"{B['Nome']} no período", f"{int(ev[medida].sum()):,}".replace(",", "."))
k[1].metric(
    f"Taxa padronizada {ano_fim}{' (provisória)' if ano_fim == prov else ''}{sufixo_periodo}",
    f"{ultimo['taxa_padronizada']:.1f}",
    f"{I.variacao_percentual(primeiro['taxa_padronizada'], ultimo['taxa_padronizada']):+.1f}% desde {ano_ini}",
    delta_color="inverse",
    help="Por 100 mil habitantes, padronizada por idade.",
)
if tend:
    k[2].metric(
        "Variação anual (APC)", f"{tend['apc_%']:+.1f}%/ano",
        f"IC95% {tend['ic95_inf_%']:+.1f} a {tend['ic95_sup_%']:+.1f}", delta_color="off",
        help="Regressão de Poisson ajustada por idade e sexo, com o log da população como offset.",
    )
if B["arquivo"] == "sih":
    n = ev["internacoes"].sum()
    k[3].metric("Letalidade hospitalar", f"{ev['obitos_hosp'].sum() / n * 100:.1f}%")
    k[4].metric("Custo médio por internação", f"R$ {ev['valor_total'].sum() / n:,.0f}".replace(",", "."),
                f"Total R$ {ev['valor_total'].sum() / 1e6:,.0f} mi".replace(",", "."), delta_color="off")
else:
    loc = ev.groupby("local_obito")[medida].sum()
    fora = loc.drop(["Hospital", "Outro estabelecimento de saúde", "Ignorado"], errors="ignore").sum()
    k[3].metric("Óbitos fora de serviços", f"{fora / loc.sum() * 100:.1f}%",
                help="Domicílio, via pública e outros locais: sinal de acesso tardio ao cuidado.")
    cid_mal = ev[ev["condicao"].isin(["AVC não especificado", "Parada cardíaca"])][medida].sum()
    k[4].metric("Códigos pouco específicos", f"{cid_mal / ev[medida].sum() * 100:.1f}%",
                help="AVC não especificado (I64) e parada cardíaca (I46): indicam qualidade da certificação.")

abas = st.tabs(["📈 Tendência", "🗺️ Território", "👥 Perfil", "🔮 Cenários", "💡 Insights", "📝 Narrativa", "ℹ️ Método e dados"])

# ---------------------------------------------------------------------------
# 1. Tendência
# ---------------------------------------------------------------------------
with abas[0]:
    c1, c2 = st.columns([3, 2])
    with c1:
        por_sexo = st.toggle("Separar por sexo", value=False)
        if por_sexo:
            t = I.taxas(ev, pop_f, ["ano", "sexo"], medida, padrao)
            fig = px.line(t, x="ano", y="taxa_padronizada", color="sexo", markers=True,
                          color_discrete_map=CORES_SEXO, error_y=t["ic95_sup"] - t["taxa_padronizada"])
        else:
            fig = go.Figure([
                go.Scatter(x=list(por_ano["ano"]) + list(por_ano["ano"][::-1]),
                           y=list(por_ano["ic95_sup"]) + list(por_ano["ic95_inf"][::-1]),
                           fill="toself", fillcolor="rgba(181,23,43,.15)", line=dict(width=0),
                           name="IC 95%", hoverinfo="skip"),
                go.Scatter(x=por_ano["ano"][por_ano["ano"] != prov], y=por_ano["taxa_padronizada"][por_ano["ano"] != prov],
                           mode="lines+markers", line=dict(color=COR_PRINCIPAL, width=3), name="Taxa padronizada"),
                go.Scatter(x=por_ano["ano"][por_ano["ano"] >= (prov or 9999) - 1],
                           y=por_ano["taxa_padronizada"][por_ano["ano"] >= (prov or 9999) - 1],
                           mode="lines+markers", line=dict(color=COR_PRINCIPAL, width=3, dash="dash"),
                           marker=dict(symbol="circle-open", size=10), name=f"{prov} estimado (provisório)",
                           visible=True if prov else False),
                go.Scatter(x=por_ano["ano"], y=por_ano["taxa_bruta"], mode="lines",
                           line=dict(color="gray", dash="dot"), name="Taxa bruta"),
            ])
        marcar_provisorio(fig)
        fig.update_layout(title=f"{B['Nome']} por 100 mil habitantes{sufixo_periodo}", yaxis_title="por 100 mil",
                          xaxis_title=None, hovermode="x unified", height=420, legend_title=None)
        st.plotly_chart(fig, width="stretch")
        st.caption("A taxa bruta sobe com o envelhecimento da população; a padronizada mostra o risco descontado esse efeito.")
        if prov:
            st.caption(f"**{prov} é provisório:** só jan–{MESES[meses_ok - 1]} estão completos no DATASUS. Os meses "
                       f"seguintes foram estimados pelo mesmo mês de {prov - 1} vezes o crescimento observado em "
                       f"jan–{MESES[meses_ok - 1]} (fator {fatores[prov]:.3f} sobre o registrado).")
        elif sufixo_periodo:
            st.caption(f"Comparação justa: todos os anos contam só jan–{MESES[meses_ok - 1]}, os meses já completos em {ano_prov}.")
    with c2:
        m = ev_m.groupby(["ano", "mes"])[medida].sum().reset_index()
        m["data"] = pd.to_datetime(dict(year=m["ano"], month=m["mes"], day=1))
        incompleto = (m["ano"] == ano_prov) & (m["mes"] > meses_ok) if ano_prov else pd.Series(False, index=m.index)
        fig = px.line(m[~incompleto], x="data", y=medida, title=f"{B['Nome']} por mês (números absolutos)")
        fig.update_traces(line_color=COR_PRINCIPAL)
        if incompleto.any():
            ponte = m[incompleto | ((m["ano"] == ano_prov) & (m["mes"] == meses_ok))]
            fig.add_scatter(x=ponte["data"], y=ponte[medida], mode="lines", showlegend=False,
                            line=dict(color="gray", dash="dot"), name="ainda em processamento")
        fig.add_vrect(x0="2020-03-01", x1="2021-12-31", fillcolor="gray", opacity=.12, line_width=0,
                      annotation_text="COVID-19", annotation_position="top left")
        if ano_prov and ano_prov in anos:
            fig.add_vrect(x0=f"{ano_prov}-{meses_ok + 1:02d}-01", x1=f"{ano_prov}-12-31", fillcolor="orange",
                          opacity=.18, line_width=0, annotation_text="em processamento",
                          annotation_position="bottom left")
        fig.update_layout(height=420, xaxis_title=None, yaxis_title=None)
        st.plotly_chart(fig, width="stretch")
        saz = m.groupby("mes")[medida].mean()
        st.caption(f"Sazonalidade: o mês com mais {B['nome']} em média é "
                   f"**{['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'][int(saz.idxmax()) - 1]}** "
                   f"({saz.max() / saz.min() * 100 - 100:.0f}% acima do mês mais baixo). O inverno pesa nas doenças cardiovasculares.")

    t_cond = (ev.groupby(["ano", "condicao"])[medida].sum().reset_index())
    fig = marcar_provisorio(px.area(t_cond, x="ano", y=medida, color="condicao", title=f"Composição por condição{sufixo_periodo}"))
    fig.update_layout(height=380, xaxis_title=None, yaxis_title=B["nome"], legend_title=None)
    st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------------------
# 2. Território
# ---------------------------------------------------------------------------
with abas[1]:
    ano_mapa = st.select_slider("Ano", options=anos, value=anos[-1], key="ano_mapa")
    ev_uf = ev[ev["ano"] == ano_mapa]
    pop_uf = pop_f[pop_f["ano"] == ano_mapa]
    tu = I.taxas(ev_uf, pop_uf, ["uf"], medida, padrao)
    tu["regiao"] = tu["uf"].map(C.REGIAO_POR_SIGLA)
    tu["nome"] = tu["uf"].map(C.NOME_POR_SIGLA)
    media = I.taxas(ev_uf, pop_uf, ["ano"], medida, padrao)["taxa_padronizada"].iloc[0]

    c1, c2 = st.columns([1, 1])
    with c1:
        # Grade 7x7: cada UF numa célula, na posição aproximada do mapa
        z = np.full((7, 7), np.nan)
        txt = np.full((7, 7), "", dtype=object)
        hover = np.full((7, 7), "", dtype=object)
        for _, r in tu.iterrows():
            lin, col = LADRILHOS[r["uf"]]
            z[lin, col] = r["taxa_padronizada"]
            txt[lin, col] = f"<b>{r['uf']}</b><br>{r['taxa_padronizada']:.0f}"
            hover[lin, col] = f"{r['nome']}: {r['taxa_padronizada']:.1f} por 100 mil ({int(r['eventos']):,} {B['nome']})".replace(",", ".")
        fig = go.Figure(go.Heatmap(
            z=z, text=txt, texttemplate="%{text}", textfont=dict(size=12), customdata=hover,
            hovertemplate="%{customdata}<extra></extra>", colorscale="Reds", xgap=3, ygap=3,
            colorbar=dict(title="por 100 mil"),
        ))
        fig.update_layout(title=f"Taxa padronizada por UF, {ano_mapa}", height=520, plot_bgcolor="white",
                          xaxis=dict(visible=False), yaxis=dict(visible=False, autorange="reversed", scaleanchor="x"))
        st.plotly_chart(fig, width="stretch")
    with c2:
        tu = tu.sort_values("taxa_padronizada")
        fig = px.bar(tu, x="taxa_padronizada", y="uf", color="regiao", orientation="h",
                     color_discrete_map=CORES_REGIAO, error_x=tu["ic95_sup"] - tu["taxa_padronizada"],
                     hover_data={"nome": True, "eventos": ":,", "taxa_bruta": ":.1f"})
        fig.add_vline(x=media, line_dash="dash", annotation_text=f"Média {media:.0f}")
        fig.update_layout(title="Ranking (com IC 95%)", height=520, yaxis_title=None,
                          yaxis=dict(categoryorder="array", categoryarray=list(tu["uf"])),
                          xaxis_title="por 100 mil", legend_title=None)
        st.plotly_chart(fig, width="stretch")
    if len(tu) > 1:
        maior, menor = tu.iloc[-1], tu.iloc[0]
        st.info(f"Em {ano_mapa}, a taxa de **{maior['nome']}** ({maior['taxa_padronizada']:.0f}) é "
                f"**{maior['taxa_padronizada'] / menor['taxa_padronizada']:.1f} vezes** a de **{menor['nome']}** "
                f"({menor['taxa_padronizada']:.0f}), já descontadas as diferenças de idade.")

# ---------------------------------------------------------------------------
# 3. Perfil
# ---------------------------------------------------------------------------
with abas[2]:
    c1, c2 = st.columns(2)
    with c1:
        tf = I.taxas(ev, pop_f, ["faixa", "sexo"], medida, padrao)
        tf["valor"] = np.where(tf["sexo"] == "Masculino", -tf["taxa_bruta"], tf["taxa_bruta"])
        fig = px.bar(tf, y="faixa", x="valor", color="sexo", orientation="h", color_discrete_map=CORES_SEXO,
                     custom_data=["taxa_bruta", "eventos"])
        fig.update_traces(hovertemplate="%{y}: %{customdata[0]:.0f} por 100 mil (%{customdata[1]:,})<extra></extra>")
        fig.update_layout(title="Pirâmide de risco: taxa por idade e sexo (por 100 mil)", barmode="overlay",
                          height=520, yaxis_title=None, xaxis_title="← homens · mulheres →", legend_title=None,
                          xaxis=dict(tickformat="~s"))
        st.plotly_chart(fig, width="stretch")
    with c2:
        rc = ev.groupby("raca_cor")[medida].sum().reset_index()
        rc["%"] = rc[medida] / rc[medida].sum() * 100
        fig = px.bar(rc.sort_values("%"), x="%", y="raca_cor", orientation="h", text_auto=".1f",
                     color_discrete_sequence=[COR_PRINCIPAL])
        fig.update_layout(title="Distribuição por raça/cor (%)", height=250, yaxis_title=None)
        st.plotly_chart(fig, width="stretch")
        st.caption("Não há projeção de população por raça/cor por ano: aqui são proporções, não taxas. "
                   "Para comparar risco, use o Censo 2022 como denominador e veja o % ignorado.")
        if B["arquivo"] == "sim":
            lo = ev.groupby("local_obito")[medida].sum().reset_index()
            fig = px.pie(lo, names="local_obito", values=medida, hole=.5, title="Local do óbito")
        else:
            lo = ev.groupby("carater")[["internacoes", "obitos_hosp", "internacoes_uti"]].sum().reset_index()
            fig = px.pie(lo, names="carater", values="internacoes", hole=.5, title="Caráter da internação")
        fig.update_layout(height=270)
        st.plotly_chart(fig, width="stretch")

    if B["arquivo"] == "sih":
        cc = ev.groupby("condicao")[["internacoes", "obitos_hosp", "valor_total", "dias_perm", "internacoes_uti"]].sum()
        cc["Letalidade (%)"] = cc["obitos_hosp"] / cc["internacoes"] * 100
        cc["Custo médio (R$)"] = cc["valor_total"] / cc["internacoes"]
        cc["Permanência média (dias)"] = cc["dias_perm"] / cc["internacoes"]
        cc["Uso de UTI (%)"] = cc["internacoes_uti"] / cc["internacoes"] * 100
        cc["Custo total (R$ mi)"] = cc["valor_total"] / 1e6
        st.subheader("Gravidade e custo por condição")
        st.dataframe(cc[["internacoes", "Letalidade (%)", "Uso de UTI (%)", "Permanência média (dias)",
                         "Custo médio (R$)", "Custo total (R$ mi)"]].sort_values("internacoes", ascending=False)
                     .rename(columns={"internacoes": "Internações"}).style.format(precision=1, thousands="."),
                     width="stretch")

# ---------------------------------------------------------------------------
# 4. Cenários
# ---------------------------------------------------------------------------
with abas[3]:
    st.markdown("Simulações simples para discutir **impacto**. São cenários ilustrativos, não previsões.")
    c1, c2 = st.columns(2)
    ano_ref = anos[-1]
    with c1:
        st.subheader("A. E se todas as UFs chegassem ao patamar das melhores?")
        perc = st.slider("Meta: taxa do percentil", 10, 50, 25, 5,
                         help="Ex.: 25 = cada UF acima da taxa do 1º quartil passa a ter essa taxa.")
        tu_ref = I.taxas(ev[ev["ano"] == ano_ref], pop_f[pop_f["ano"] == ano_ref], ["uf"], medida, padrao)
        meta = np.percentile(tu_ref["taxa_padronizada"], perc)
        tu_ref["reducao_rel"] = (1 - meta / tu_ref["taxa_padronizada"]).clip(lower=0)
        tu_ref["evitados"] = tu_ref["eventos"] * tu_ref["reducao_rel"]
        evit = tu_ref["evitados"].sum()
        st.metric(f"{B['Nome']} evitáveis por ano ({ano_ref})", f"{evit:,.0f}".replace(",", "."),
                  f"{evit / tu_ref['eventos'].sum() * 100:.0f}% do total", delta_color="off")
        if B["arquivo"] == "sih":
            custo_medio = ev.loc[ev["ano"] == ano_ref, "valor_total"].sum() / ev.loc[ev["ano"] == ano_ref, "internacoes"].sum()
            st.metric("Economia potencial para o SUS", f"R$ {evit * custo_medio / 1e6:,.1f} milhões/ano".replace(",", "X").replace(".", ",").replace("X", "."))
        fig = px.bar(tu_ref.sort_values("evitados", ascending=False).head(12), x="uf", y="evitados",
                     color_discrete_sequence=[COR_PRINCIPAL], title="Onde está o maior ganho potencial")
        fig.update_layout(height=320, xaxis_title=None, yaxis_title=f"{B['nome']} evitáveis")
        st.plotly_chart(fig, width="stretch")
        st.caption(f"Meta: {meta:.1f} por 100 mil (taxa padronizada). Supõe redução proporcional em todas as idades.")

    with c2:
        st.subheader("B. Projeção até 2030")
        reducao = st.slider("Redução anual extra da taxa (ex.: efeito de uma política)", 0.0, 5.0, 2.0, 0.5, format="%.1f%%")
        anos_proj = list(range(ano_ref + 1, 2031))
        pop_proj = I.filtrar_populacao(pop, ufs=ufs, sexos=sel_sexo, faixas=faixas, anos=[ano_ref] + anos_proj)
        if tend and len(anos_proj) and set(anos_proj) <= set(pop_proj["ano"]):
            # Taxas por faixa e sexo do último ano, aplicadas à população projetada (envelhecimento)
            base_ano = ev[ev["ano"] == ano_ref].groupby(["faixa", "sexo"])[medida].sum()
            pop_base = pop_proj[pop_proj["ano"] == ano_ref].groupby(["faixa", "sexo"])["populacao"].sum()
            taxa_esp = (base_ano / pop_base).fillna(0)
            fator = 1 + tend["apc_%"] / 100
            linhas = []
            for a in anos_proj:
                p = pop_proj[pop_proj["ano"] == a].groupby(["faixa", "sexo"])["populacao"].sum()
                esperado = (taxa_esp.reindex(p.index).fillna(0) * p).sum()
                passo = a - ano_ref
                linhas.append({"ano": a, "Tendência atual": esperado * fator ** passo,
                               "Com política": esperado * (fator * (1 - reducao / 100)) ** passo,
                               "Só envelhecimento (taxas congeladas)": esperado})
            proj = pd.DataFrame(linhas)
            hist = por_ano[["ano", "eventos"]].rename(columns={"eventos": "Observado"})
            fig = go.Figure()
            fig.add_scatter(x=hist["ano"], y=hist["Observado"], name="Observado", line=dict(color="black", width=3))
            for nome, cor, traco in [("Só envelhecimento (taxas congeladas)", "gray", "dot"),
                                     ("Tendência atual", COR_PRINCIPAL, "dash"), ("Com política", "#2a9d8f", "dash")]:
                fig.add_scatter(x=[ano_ref] + list(proj["ano"]), y=[hist["Observado"].iloc[-1]] + list(proj[nome]),
                                name=nome, line=dict(color=cor, dash=traco))
            fig.update_layout(height=380, yaxis_title=B["nome"], legend=dict(orientation="h", y=-0.2),
                              title=f"{B['Nome']} esperados por ano")
            st.plotly_chart(fig, width="stretch")
            ganho = (proj["Tendência atual"] - proj["Com política"]).sum()
            st.metric(f"{B['Nome']} evitados {anos_proj[0]}–2030 com a política", f"{ganho:,.0f}".replace(",", "."))
            st.caption(f"Tendência atual = APC de {tend['apc_%']:+.1f}%/ano estimada no período. A população projetada "
                       "pelo IBGE envelhece: mesmo com taxas estáveis, o número absoluto tende a subir.")
        else:
            st.info("Selecione ao menos 3 anos para estimar a tendência.")

# ---------------------------------------------------------------------------
# 5. Insights automáticos
# ---------------------------------------------------------------------------
with abas[4]:
    st.subheader("Principais achados com os filtros atuais")
    ins = []
    var = I.variacao_percentual(primeiro["taxa_padronizada"], ultimo["taxa_padronizada"])
    ins.append(f"A taxa padronizada de {B['nome']} foi de **{primeiro['taxa_padronizada']:.1f}** "
               f"para **{ultimo['taxa_padronizada']:.1f}** por 100 mil entre {ano_ini} e {ano_fim} "
               f"(**{var:+.1f}%**), enquanto o número absoluto variou "
               f"**{I.variacao_percentual(primeiro['eventos'], ultimo['eventos']):+.1f}%**.")
    if tend:
        sig = "estatisticamente significativa" if tend["p_valor"] < 0.05 else "sem significância estatística"
        ins.append(f"Tendência anual ajustada por idade e sexo: **{tend['apc_%']:+.1f}% ao ano** "
                   f"(IC95% {tend['ic95_inf_%']:+.1f} a {tend['ic95_sup_%']:+.1f}), {sig}.")
    if len(sel_sexo) == 2:
        try:
            rt = analise.razao_de_taxas(ev, pop_f, medida, "sexo", referencia="Feminino")
            r = rt[rt["sexo"] == "Masculino"].iloc[0]
            ins.append(f"Homens têm risco **{r['RT']:.2f} vezes** o das mulheres, na mesma idade "
                       f"(IC95% {r['ic95_inf']:.2f}–{r['ic95_sup']:.2f}).")
        except Exception:
            pass
    if len(ufs) > 1:
        try:
            rr = analise.razao_de_taxas(ev.assign(regiao=ev["uf"].map(C.REGIAO_POR_SIGLA)), pop_f.assign(regiao=pop_f["uf"].map(C.REGIAO_POR_SIGLA)),
                                        medida, "regiao", referencia="Sudeste") if len(sel_reg) > 1 and "Sudeste" in sel_reg else None
            if rr is not None:
                outras = rr[rr["regiao"] != "Sudeste"]
                topo = outras.iloc[0]
                if topo["RT"] > 1:
                    ins.append(f"Região com maior risco ajustado: **{topo['regiao']}**, RT = {topo['RT']:.2f} "
                               f"(IC95% {topo['ic95_inf']:.2f}–{topo['ic95_sup']:.2f}) em relação ao Sudeste.")
                else:
                    baixo = outras.iloc[-1]
                    ins.append(f"O **Sudeste** tem o maior risco ajustado entre as regiões; o menor é o do "
                               f"**{baixo['regiao']}** (RT = {baixo['RT']:.2f}, IC95% {baixo['ic95_inf']:.2f}–{baixo['ic95_sup']:.2f}).")
        except Exception:
            pass
    top = ev.groupby("condicao")[medida].sum().sort_values(ascending=False)
    ins.append(f"As condições mais frequentes são **{top.index[0]}** ({top.iloc[0] / top.sum() * 100:.0f}%) e "
               f"**{top.index[1] if len(top) > 1 else '-'}** ({(top.iloc[1] / top.sum() * 100) if len(top) > 1 else 0:.0f}%).")
    if B["arquivo"] == "sim":
        dom = ev[ev["local_obito"] == "Domicílio"][medida].sum() / ev[medida].sum() * 100
        ins.append(f"**{dom:.0f}%** dos óbitos ocorreram em domicílio: muitos sem chegar a um serviço de saúde.")
    else:
        let = ev.groupby("ano").agg(o=("obitos_hosp", "sum"), n=("internacoes", "sum"))
        let = let["o"] / let["n"] * 100
        ins.append(f"A letalidade hospitalar foi de **{let.iloc[0]:.1f}%** em {let.index[0]} e **{let.iloc[-1]:.1f}%** em {let.index[-1]}.")
    ign = ev[ev["raca_cor"] == "Ignorado"][medida].sum() / ev[medida].sum() * 100
    ins.append(f"Qualidade do dado: raça/cor está **ignorada em {ign:.0f}%** dos registros.")
    for i in ins:
        st.markdown(f"- {i}")
    st.divider()
    st.markdown("#### Implicações (preencha com a equipe em `dashboard/narrativa.md`)")
    st.markdown("- **Para os pacientes:** …\n- **Para os serviços de saúde:** …\n- **Para o SUS:** …")

# ---------------------------------------------------------------------------
# 6. Narrativa (texto da equipe)
# ---------------------------------------------------------------------------
with abas[5]:
    narrativa = Path(__file__).with_name("narrativa.md")
    st.markdown(narrativa.read_text(encoding="utf-8") if narrativa.exists() else "Crie `dashboard/narrativa.md`.")

# ---------------------------------------------------------------------------
# 7. Método
# ---------------------------------------------------------------------------
with abas[6]:
    st.markdown(f"""
**Fontes.** Sistema de Informações sobre Mortalidade (SIM) e Sistema de Informações Hospitalares do SUS
(SIH/SUS, AIH aprovadas), obtidos do DATASUS por meio do PySUS. Denominadores: projeções da população
do IBGE por UF, sexo e idade.

**Definição de caso.** SIM: causa básica do óbito no capítulo IX da CID-10 (I00–I99). SIH: diagnóstico
principal no capítulo IX; só AIH do tipo 1 (normal), sem duplicatas de número de AIH. Ano = ano do óbito ou
da internação; UF = UF de residência. Registros com sexo ou idade ignorados ficam fora das taxas (menos de 1%).

**Indicadores.** Taxas por 100 mil habitantes, brutas e padronizadas por idade pelo método direto
(população padrão: {'OMS, mundial' if padrao == 'oms' else 'Brasil 2022'}; 18 faixas quinquenais, 85+).
IC 95% pela aproximação normal. Tendência (APC) por regressão de quase-Poisson com offset populacional,
ajustada por faixa etária e sexo.

**Limitações.** SIH cobre só a rede pública/conveniada ao SUS, e conta internações, não pessoas
(reinternações contam de novo). Subnotificação e códigos pouco específicos (ex.: I64, I46, causas mal definidas
do capítulo XVIII) variam entre UFs. O ano mais recente do SIH chega aos poucos (AIH com meses de atraso). O painel detecta
os meses ainda incompletos comparando cada mês com o mesmo mês do ano anterior e oferece três opções: estimar o ano
completo (provisório), comparar só os meses já completos de todos os anos, ou excluir o ano.
Raça/cor tem preenchimento desigual. Os dados são agregados, então não permitem inferência causal individual.
""")
    st.download_button("⬇️ Baixar a tabela anual filtrada (CSV)", por_ano.to_csv(index=False).encode("utf-8"),
                       "taxas_filtradas.csv", "text/csv")

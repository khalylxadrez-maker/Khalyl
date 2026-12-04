"""Linha de comando do projeto.

Exemplos:
    python -m studyathon populacao --anos 2015-2025
    python -m studyathon sim --ufs todas --anos 2015-2024
    python -m studyathon sih --ufs SP RJ MG --anos 2023-2025
    python -m studyathon processar
    python -m studyathon tudo            # o pacote padrão, explicado no README
"""

import argparse
import logging
import sys

from . import config as C


def _anos(texto: str) -> list[int]:
    anos = []
    for parte in texto.split(","):
        if "-" in parte:
            ini, fim = parte.split("-")
            anos += list(range(int(ini), int(fim) + 1))
        else:
            anos.append(int(parte))
    return anos


def _ufs(lista: list[str]) -> list[str]:
    if [u.lower() for u in lista] == ["todas"]:
        return C.TODAS_UFS
    ufs = [u.upper() for u in lista]
    invalidas = set(ufs) - set(C.TODAS_UFS)
    if invalidas:
        raise SystemExit(f"UF inválida: {', '.join(sorted(invalidas))}")
    return ufs


def _prefixos(texto: str):
    from .baixar import PREFIXOS_SIH

    if texto.lower() == "todos":
        return None
    if texto.lower() == "padrao":
        return PREFIXOS_SIH
    return tuple(p.strip().upper() for p in texto.split(","))


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m studyathon", description="Dados do DATASUS para o Study-a-thon")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sim", help="baixar óbitos (SIM)")
    s.add_argument("--ufs", nargs="+", default=["todas"])
    s.add_argument("--anos", type=_anos, default=_anos("2015-2024"))
    s.add_argument("--cid", default="todos", help="prefixos CID separados por vírgula (ex.: I,E10) ou 'todos' (padrão)")
    s.add_argument("--causas-associadas", action="store_true", help="filtra também pelas causas das linhas do atestado")
    s.add_argument("--manter-cache", action="store_true")

    h = sub.add_parser("sih", help="baixar internações (SIH)")
    h.add_argument("--ufs", nargs="+", default=["todas"])
    h.add_argument("--anos", type=_anos, default=_anos("2019-2025"))
    h.add_argument("--meses", type=_anos, default=list(range(1, 13)))
    h.add_argument("--cid", default="padrao", help="'padrao' (cap. IX + Chagas, falciforme, diabetes, dislipidemias, DRC, cardiopatias congênitas), 'todos' ou prefixos separados por vírgula")
    h.add_argument("--diagnosticos-secundarios", action="store_true")
    h.add_argument("--manter-cache", action="store_true")

    n = sub.add_parser("sinasc", help="baixar nascidos vivos com anomalias congênitas (SINASC)")
    n.add_argument("--ufs", nargs="+", default=["todas"])
    n.add_argument("--anos", type=_anos, default=_anos("2013-2022"))

    pop = sub.add_parser("populacao", help="baixar projeções de população do IBGE")
    pop.add_argument("--anos", type=_anos, default=_anos("2010-2030"))

    pr = sub.add_parser("processar", help="tratar os dados baixados e gerar as tabelas")
    pr.add_argument("--apenas-capitulo-ix", action="store_true")

    sub.add_parser("tudo", help="população + SIM 2015-2024 + SIH 2019-2025 + SINASC 2013-2022 (todas as UFs) + processar")

    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S", stream=sys.stdout)
    for ruidoso in ("httpx", "httpcore", "pysus"):
        logging.getLogger(ruidoso).setLevel(logging.WARNING)

    from . import baixar, processar

    if a.cmd == "sim":
        baixar.baixar_sim(_ufs(a.ufs), a.anos, _prefixos(a.cid), a.causas_associadas, a.manter_cache)
    elif a.cmd == "sih":
        baixar.baixar_sih(_ufs(a.ufs), a.anos, a.meses, _prefixos(a.cid), a.diagnosticos_secundarios, a.manter_cache)
    elif a.cmd == "sinasc":
        baixar.baixar_sinasc(_ufs(a.ufs), a.anos)
    elif a.cmd == "populacao":
        print("Salvo em", baixar.baixar_populacao(a.anos))
    elif a.cmd == "processar":
        print(processar.processar(a.apenas_capitulo_ix))
    elif a.cmd == "tudo":
        baixar.baixar_populacao(_anos("2010-2030"))
        baixar.baixar_sim(C.TODAS_UFS, _anos("2015-2024"))
        baixar.baixar_sih(C.TODAS_UFS, _anos("2019-2025"))
        baixar.baixar_sinasc(C.TODAS_UFS, _anos("2013-2022"))
        print(processar.processar())


if __name__ == "__main__":
    main()

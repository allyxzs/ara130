"""CLI do ARA 130 Hábitos de Estudo."""
import argparse
import json
import sys

from . import __version__
from .core import (
    DATA_REFERENCIA, ErroEstudo, _data, analisar_rotina, constancia,
    formatar_constancia, formatar_rotina, grafico_svg, texto_demo,
    validar_blocos,
)
from .server import servir


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara130",
        description="ARA 130 · Hábitos de Estudo — rotinas, revisão "
                    "espaçada e constância (local e privado)",
    )
    parser.add_argument("--version", action="version",
                        version=f"ara130 {__version__}")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    p_planejar = sub.add_parser("planejar", help="analisa uma rotina JSON")
    p_planejar.add_argument("arquivo")
    p_grafico = sub.add_parser("grafico", help="gera o SVG de constância")
    p_grafico.add_argument("saida", nargs="?", default="assets/grafico.svg")
    sub.add_parser("serve", help="UI + API em http://127.0.0.1:1300")
    args = parser.parse_args(argv)
    try:
        if args.comando == "demo":
            print(texto_demo())
        elif args.comando == "planejar":
            with open(args.arquivo, encoding="utf-8") as fh:
                dados = json.load(fh)
            blocos = validar_blocos(dados)
            rotina = analisar_rotina(
                blocos, _data(dados.get("dataInicio"), DATA_REFERENCIA))
            print(formatar_rotina(rotina))
            if dados.get("registros"):
                print()
                print(formatar_constancia(constancia(dados["registros"])))
        elif args.comando == "grafico":
            with open(args.saida, "w", encoding="utf-8") as fh:
                fh.write(grafico_svg())
            print(f"gráfico escrito em {args.saida}")
        elif args.comando == "serve":
            servir()
        else:
            parser.print_help()
    except (ErroEstudo, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0

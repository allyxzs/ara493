"""CLI do ARA 493 Flashcards."""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from .core import DATA_DEMO, analisar_demo, estatisticas, ler_baralho
from .grafico import gerar_svg
from .report import relatorio_baralho, relatorio_demo
from .server import PORTA, servir

AJUDA = """ARA 493 Flashcards — cartões de estudo com repetição espaçada (SM-2)
Pendure hoje, lembre amanhã

Uso:
  ara493 demo [--json]              baralho embutido (12 cartões, data fixa)
  ara493 analise <baralho.tsv|.json> [--json] [--data AAAA-MM-DD]
                                    analisa um baralho local (alias: scan)
  ara493 serve                      varal web em http://127.0.0.1:4930
  ara493 grafico [caminho.svg]      gera o gráfico da previsão de 7 dias
  ara493 help                       esta ajuda

Formato TSV: frente<TAB>verso[<TAB>baralho[<TAB>tag1,tag2]] por linha.
Tudo local e privado: nenhum dado sai desta máquina."""


def _opcao(args: list, nome: str):
    if nome in args:
        i = args.index(nome)
        if i + 1 >= len(args):
            raise ValueError(f"{nome} pede um valor")
        return args[i + 1]
    return None


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args[0] if args else "help"
    resto = args[1:]
    try:
        if comando in ("help", "--help", "-h"):
            print(AJUDA)
        elif comando == "demo":
            if "--json" in resto:
                print(json.dumps(analisar_demo(), ensure_ascii=False, indent=2))
            else:
                print(relatorio_demo())
        elif comando in ("analise", "scan"):
            caminho = next((a for a in resto if not a.startswith("--")), None)
            if not caminho:
                print("uso: ara493 analise <baralho.tsv|.json>", file=sys.stderr)
                return 2
            texto = Path(caminho).read_text(encoding="utf-8")
            cartoes = ler_baralho(texto)
            data_txt = _opcao(resto, "--data")
            referencia = date.fromisoformat(data_txt) if data_txt else DATA_DEMO
            if "--json" in resto:
                print(json.dumps({
                    "cartoes": [c.para_dict() for c in cartoes],
                    "estatisticas": estatisticas(cartoes, referencia),
                }, ensure_ascii=False, indent=2))
            else:
                print(relatorio_baralho(cartoes, referencia))
        elif comando == "serve":
            servir(PORTA)
        elif comando == "grafico":
            destino = Path(resto[0]) if resto else Path("assets/grafico.svg")
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(gerar_svg(), encoding="utf-8")
            print(f"gráfico escrito em {destino}")
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (ValueError, OSError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

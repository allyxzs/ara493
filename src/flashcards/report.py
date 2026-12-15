"""Relatório de texto da demo e da análise de um baralho."""
from __future__ import annotations

from .core import DATA_DEMO, analisar_demo, estatisticas


def _pct(valor) -> str:
    return "—" if valor is None else f"{valor:.1f}%".replace(".", ",")


def relatorio_demo() -> str:
    dados = analisar_demo()
    s = dados["estatisticas"]
    linhas = [
        "ARA 493 FLASHCARDS — cartões de estudo com repetição espaçada (SM-2)",
        "Pendure hoje, lembre amanhã",
        f"Origem: baralho embutido · referência fixa {s['referencia']}",
        f"Cartões: {s['total']} em {len(s['baralhos'])} baralhos "
        f"({', '.join(s['baralhos'])})",
        f"Na fila: {s['vencidos']} ({s['atrasados']} atrasados, "
        f"{s['para_hoje']} para hoje) · futuros {s['futuros']}",
        f"Novos {s['novos']} · jovens {s['jovens']} · maduros {s['maduros']} "
        f"(intervalo ≥ 21 dias)",
        f"Revisões registradas: {s['revisoes']} · acertos (qualidade ≥ 3): "
        f"{s['acertos']} · retenção {_pct(s['retencao'])}",
        f"Facilidade média (EF): {s['facilidade_media']:.2f}".replace(".", ",")
        + f" · lapsos {s['lapsos']} · sanguessugas: "
        + (", ".join(s["sanguessugas"]) or "nenhuma"),
        "",
        "Retenção por baralho:",
    ]
    for nome, b in s["baralhos"].items():
        linhas.append(
            f"  {nome:<8} {b['cartoes']} cartões · {b['vencidos']} na fila · "
            f"retenção {_pct(b['retencao'])} ({b['acertos']}/{b['revisoes']})")
    linhas += ["", "Fila de hoje (mais atrasado primeiro): " + ", ".join(s["fila"]),
               "", "Previsão dos próximos 7 dias (hoje inclui os atrasados):"]
    for dia in s["previsao_7d"]:
        barra = "▮" * dia["cartoes"]
        linhas.append(f"  {dia['data']}  {dia['cartoes']:>2} {barra}")
    linhas += ["", "SM-2 no cartão c01 (repetições 3, EF 2,60, intervalo 16 dias):"]
    rotulos = {2: "quase", 3: "difícil", 4: "bom", 5: "fácil"}
    for sim in dados["simulacao_c01"]:
        linhas.append(
            f"  qualidade {sim['qualidade']} ({rotulos[sim['qualidade']]}): "
            f"repetições {sim['repeticoes']}, EF "
            f"{sim['facilidade']:.2f}".replace(".", ",")
            + f", volta em {sim['intervalo']} dia(s) "
              f"({sim['vencimento']})")
    linhas += ["", "Tudo local: nenhum cartão sai desta máquina."]
    return "\n".join(linhas)


def relatorio_baralho(cartoes: list, referencia=DATA_DEMO) -> str:
    s = estatisticas(cartoes, referencia)
    linhas = [
        f"Baralho analisado em {s['referencia']}: {s['total']} cartões, "
        f"{len(s['baralhos'])} baralho(s)",
        f"Na fila: {s['vencidos']} ({s['atrasados']} atrasados) · "
        f"novos {s['novos']} · jovens {s['jovens']} · maduros {s['maduros']}",
        f"Revisões {s['revisoes']} · retenção {_pct(s['retencao'])} · "
        f"lapsos {s['lapsos']}",
    ]
    for nome, b in s["baralhos"].items():
        linhas.append(f"  {nome}: {b['cartoes']} cartões, {b['vencidos']} na fila, "
                      f"retenção {_pct(b['retencao'])}")
    return "\n".join(linhas)

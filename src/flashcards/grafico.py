"""Gráfico SVG gerado pelo próprio código: previsão de 7 dias no varal.

Determinístico byte a byte a partir da demo (sem relógio, sem aleatório).
"""
from __future__ import annotations

from xml.sax.saxutils import escape

from .core import analisar_demo

CORES = ["#c8553d", "#2a7f62", "#38618c", "#d9a441", "#7d4f9e", "#4f772d", "#bc4749"]


def _pregador(x: float, y: float) -> str:
    return (f'<g transform="translate({x:.1f},{y:.1f})">'
            '<rect x="-3" y="-14" width="6" height="22" rx="2" fill="#c99a5c" '
            'stroke="#8a6238" stroke-width="1"/>'
            '<rect x="-3" y="-2" width="6" height="3" fill="#8a8f94"/></g>')


def gerar_svg() -> str:
    dados = analisar_demo()
    s = dados["estatisticas"]
    previsao = s["previsao_7d"]
    maior = max(d["cartoes"] for d in previsao) or 1
    largura, altura = 820, 360
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}" role="img">',
        "<title>ARA 493 Flashcards — previsão de revisões em 7 dias</title>",
        f'<rect width="{largura}" height="{altura}" fill="#f6efe3"/>',
        '<text x="36" y="44" font-family="Georgia,serif" font-size="24" '
        'fill="#33302a">O varal da semana</text>',
        '<text x="36" y="68" font-family="Georgia,serif" font-size="14" '
        'fill="#6b6455">cartões vencendo por dia a partir de '
        f"{s['referencia']} · retenção {s['retencao']:.1f}%".replace(".", ",")
        + f" em {s['revisoes']} revisões</text>",
        # postes e corda com barriga
        '<rect x="28" y="92" width="10" height="226" rx="4" fill="#8a6238"/>',
        '<rect x="782" y="92" width="10" height="226" rx="4" fill="#8a6238"/>',
        '<path d="M33,104 Q410,150 787,104" fill="none" stroke="#7a6a53" '
        'stroke-width="2.5"/>',
    ]
    for i, dia in enumerate(previsao):
        cx = 96 + i * 104
        # altura do cartão proporcional à fila do dia (mínimo visível)
        h = 46 + round(150 * dia["cartoes"] / maior)
        topo = 112 + round(18 * (1 - abs(i - 3) / 3))  # acompanha a barriga
        cor = CORES[i % len(CORES)]
        rot = (-2, 1, -1, 2, -2, 1, -1)[i]
        partes.append(f'<g transform="rotate({rot} {cx} {topo})">')
        partes.append(
            f'<rect x="{cx - 42}" y="{topo}" width="84" height="{h}" rx="5" '
            f'fill="#fffdf6" stroke="{cor}" stroke-width="2.5"/>')
        partes.append(
            f'<rect x="{cx - 42}" y="{topo}" width="84" height="10" fill="{cor}"/>')
        partes.append(
            f'<text x="{cx}" y="{topo + 44}" text-anchor="middle" '
            f'font-family="Georgia,serif" font-size="30" fill="#33302a">'
            f"{dia['cartoes']}</text>")
        rotulo = "hoje" if i == 0 else dia["data"][5:].replace("-", "/")
        partes.append(
            f'<text x="{cx}" y="{topo + h - 12}" text-anchor="middle" '
            f'font-family="Georgia,serif" font-size="13" fill="#6b6455">'
            f"{escape(rotulo)}</text>")
        partes.append("</g>")
        partes.append(_pregador(cx - 26, topo + 2))
        partes.append(_pregador(cx + 26, topo + 2))
    partes.append(
        '<text x="36" y="342" font-family="Georgia,serif" font-size="13" '
        'fill="#6b6455">hoje inclui os atrasados · gerado pelo ARA 493 a '
        "partir da demo embutida</text>")
    partes.append("</svg>")
    return "\n".join(partes) + "\n"

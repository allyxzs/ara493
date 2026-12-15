#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820×460) com PIL.

A cena é o varal desenhado a partir da saída real da demo
(flashcards.core.analisar_demo): mesmos cartões, mesma fila,
mesma retenção. Nada de relógio nem aleatório: rodar de novo
produz os mesmos quadros.
"""
import sys
import textwrap
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from PIL import Image, ImageDraw, ImageFont

from flashcards.core import analisar_demo, cartoes_demo, revisar, DATA_DEMO

L, A = 820, 460
PAREDE = (243, 234, 216)
PAPEL = (255, 253, 246)
TINTA = (51, 48, 42)
SUAVE = (107, 100, 85)
MADEIRA = (201, 154, 92)
MADEIRA_ESC = (138, 98, 56)
CORES = {"Git": (200, 85, 61), "Python": (42, 127, 98), "HTTP": (56, 97, 140)}
FONTES = "/usr/share/fonts/truetype/dejavu/"


def fonte(nome, tam):
    return ImageFont.truetype(FONTES + nome, tam)


def pregador(d, x, y):
    d.rounded_rectangle([x, y, x + 7, y + 30], 3, fill=(220, 176, 120),
                        outline=MADEIRA_ESC)
    d.rounded_rectangle([x + 9, y, x + 16, y + 30], 3, fill=MADEIRA,
                        outline=MADEIRA_ESC)
    d.rounded_rectangle([x - 1, y + 12, x + 17, y + 17], 2, fill=(138, 143, 148))


def corda(d, y0, barriga=26):
    pontos = []
    for x in range(24, L - 23, 8):
        t = (x - 24) / (L - 48)
        y = y0 + barriga * 4 * t * (1 - t)
        pontos.append((x, y))
    d.line(pontos, fill=(122, 106, 83), width=3)
    return pontos


def y_corda(y0, x, barriga=26):
    t = (x - 24) / (L - 48)
    return y0 + barriga * 4 * t * (1 - t)


def cartao(d, x, y, w, h, c, verso=False, destaque=False):
    cor = CORES.get(c["baralho"], (217, 164, 65))
    d.rounded_rectangle([x + 4, y + 7, x + w + 4, y + h + 7], 5,
                        fill=(214, 200, 168))
    d.rounded_rectangle([x, y, x + w, y + h], 5, fill=PAPEL,
                        outline=cor if destaque else (221, 210, 184),
                        width=3 if destaque else 1)
    d.rectangle([x, y, x + w, y + 11], fill=cor)
    for ly in range(y + 52, y + h - 8, 22):
        d.line([x + 8, ly, x + w - 8, ly], fill=(203, 216, 230), width=1)
    rotulo = "RESPOSTA" if verso else f'{c["baralho"].upper()} · {c["id"]}'
    d.text((x + 10, y + 17), rotulo, font=fonte("DejaVuSans-Bold.ttf", 10),
           fill=SUAVE)
    texto = c["verso"] if verso else c["frente"]
    linhas = textwrap.wrap(texto, width=16)[:5]
    for i, linha in enumerate(linhas):
        d.text((x + 9, y + 34 + i * 18), linha,
               font=fonte("DejaVuSerif.ttf", 12), fill=TINTA)
    pregador(d, x + 14, y - 18)
    pregador(d, x + w - 30, y - 18)


def cabecalho(d, s):
    d.text((36, 22), "ARA 493 Flashcards", font=fonte("DejaVuSerif-Bold.ttf", 30),
           fill=TINTA)
    d.text((36, 60), "Pendure hoje, lembre amanhã.",
           font=fonte("DejaVuSerif-Italic.ttf", 16), fill=SUAVE)
    placa = (f'na fila {s["vencidos"]} de {s["total"]} · '
             f'retenção {s["retencao"]:.1f}%'.replace(".", ","))
    d.rounded_rectangle([548, 24, 788, 62], 5, fill=PAPEL,
                        outline=(216, 201, 166))
    d.text((562, 34), placa, font=fonte("DejaVuSans.ttf", 15), fill=(164, 74, 50))


def cena(quadro=0):
    """quadro 0 = print; 1.. = passos do gif (virar, notar, recolher)."""
    dados = analisar_demo()
    s = dados["estatisticas"]
    cartoes = dados["cartoes"]
    img = Image.new("RGB", (L, A), PAREDE)
    d = ImageDraw.Draw(img)
    for y in range(118, A, 118):
        d.line([0, y, L, y], fill=(233, 220, 196), width=2)
    cabecalho(d, s)
    # duas fileiras de varal: 6 + 6 cartões
    for fileira in range(2):
        y0 = 104 + fileira * 168
        d.rectangle([18, y0 - 8, 28, y0 + 150], fill=MADEIRA_ESC)
        d.rectangle([L - 28, y0 - 8, L - 18, y0 + 150], fill=MADEIRA_ESC)
        corda(d, y0)
        for i in range(6):
            c = cartoes[fileira * 6 + i]
            x = 52 + i * 124
            y = int(y_corda(y0, x + 55)) + 12
            verso = quadro >= 2 and c["id"] == "c01"
            destaque = quadro >= 1 and c["id"] == "c01"
            cartao(d, x, y, 112, 118, c, verso=verso, destaque=destaque)
    if quadro == 3:  # nota 4 no c01: selo com o próximo vencimento
        novo = revisar(cartoes_demo()[0], 4, DATA_DEMO)
        selo = f'nota 4 → volta em {novo.intervalo} dias ({novo.vencimento})'
        d.rounded_rectangle([196, 404, 624, 444], 8, fill=(42, 127, 98))
        d.text((216, 415), selo, font=fonte("DejaVuSans-Bold.ttf", 17),
               fill=(253, 243, 227))
    elif quadro == 0:
        rodape = (f'fila: {", ".join(s["fila"])} · '
                  f'previsão 7d: {[p["cartoes"] for p in s["previsao_7d"]]}')
        d.text((36, 428), rodape, font=fonte("DejaVuSans.ttf", 14), fill=SUAVE)
    return img


def main():
    assets = RAIZ / "assets"
    assets.mkdir(exist_ok=True)
    cena(0).save(assets / "print.png")
    quadros = [cena(0), cena(1), cena(1), cena(2), cena(2), cena(3), cena(3),
               cena(0)]
    quadros[0].save(assets / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=1100, loop=0)
    print("assets/print.png e assets/demo.gif gerados (820×460)")


if __name__ == "__main__":
    main()

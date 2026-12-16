#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 130 (PIL, determinístico).

Print: dashboard verde-azulado escuro, vidro, neon ciano, calendário
de constância como herói e rotina/revisões ao lado. GIF: as células
do calendário acendendo semana a semana.
"""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

FUNDO = (4, 24, 28)
CIANO = (34, 211, 238)
VERDE = (45, 212, 191)
TEXTO = (230, 251, 255)
SUAVE = (143, 199, 207)
VIDRO = (10, 38, 44)
APAGADA = (13, 47, 54)

# Grade real da demo (5 semanas × seg..dom), transposta p/ desenho.
GRADE = [
    [1, 1, 1, 1, 1],
    [0, 0, 0, 1, 1],
    [1, 1, 1, 1, 1],
    [0, 0, 0, 1, 0],
    [1, 1, 1, 1, 0],
    [0, 0, 0, 1, 0],
    [0, 0, 0, 0, 0],
]
DIAS = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]


def fonte(tamanho, negrito=False):
    return ImageFont.truetype(SANS_B if negrito else SANS, tamanho)


def cartao(d, caixa):
    d.rounded_rectangle(caixa, radius=26, fill=VIDRO, outline=(24, 74, 84), width=2)


def pilula(d, x, y, texto, ativa=False):
    f = fonte(16, ativa)
    largura = int(d.textlength(texto, font=f)) + 36
    d.rounded_rectangle([x, y, x + largura, y + 40], radius=20,
                        fill=CIANO if ativa else VIDRO,
                        outline=None if ativa else (30, 90, 102), width=2)
    d.text((x + 18, y + 9), texto, font=f, fill=(4, 34, 42) if ativa else TEXTO)
    return x + largura + 12


def cena(semanas_acesas=5):
    img = Image.new("RGB", (1280, 800), FUNDO)
    d = ImageDraw.Draw(img)
    d.ellipse([-240, -320, 560, 240], fill=(8, 44, 52))
    d.text((48, 40), "ARA 130 · ", font=fonte(34, True), fill=TEXTO)
    d.text((48 + d.textlength("ARA 130 · ", font=fonte(34, True)), 40),
           "Hábitos de Estudo", font=fonte(34, True), fill=CIANO)
    d.text((48, 88), "Rotina semanal, revisão espaçada e constância.",
           font=fonte(18), fill=SUAVE)
    x = 880
    for texto, ativa in [("constância", True), ("rotina", False), ("revisões", False)]:
        x = pilula(d, x, 42, texto, ativa)
    cartao(d, [48, 150, 700, 700])
    d.text((84, 182), "Calendário de constância · 5 semanas",
           font=fonte(20, True), fill=TEXTO)
    for linha, dia in enumerate(DIAS):
        y = 232 + linha * 52
        d.text((128, y + 8), dia, font=fonte(16), fill=SUAVE, anchor="ra")
        for coluna in range(5):
            cx = 148 + coluna * 104
            ativa = GRADE[linha][coluna] and coluna < semanas_acesas
            cor = CIANO if ativa else APAGADA
            d.rounded_rectangle([cx, y, cx + 88, y + 40], radius=11, fill=cor)
            if ativa:
                d.rounded_rectangle([cx, y + 26, cx + 88, y + 40], radius=7, fill=VERDE)
    for i, (valor, rotulo) in enumerate([("3", "dias de sequência"),
                                          ("6", "melhor sequência"),
                                          ("485", "min / semana")]):
        cx = 84 + i * 205
        d.text((cx, 606), valor, font=fonte(46, True), fill=CIANO)
        d.text((cx, 662), rotulo.upper(), font=fonte(13), fill=SUAVE)
    cartao(d, [732, 150, 1232, 430])
    d.text((768, 182), "Rotina da semana", font=fonte(20, True), fill=TEXTO)
    blocos = [("seg · Matemática", "19:00 · 60 min"), ("seg · Inglês", "20:15 · 45 min"),
              ("qua · Programação", "20:15 · 75 min"), ("sex · Programação", "19:00 · 90 min")]
    for i, (a, b) in enumerate(blocos):
        y = 226 + i * 48
        d.rounded_rectangle([768, y, 1196, y + 38], radius=12, fill=(8, 32, 38))
        d.text((784, y + 9), a, font=fonte(16), fill=TEXTO)
        d.text((1180, y + 9), b, font=fonte(16), fill=CIANO, anchor="ra")
    cartao(d, [732, 456, 1232, 700])
    d.text((768, 488), "Revisões espaçadas", font=fonte(20, True), fill=TEXTO)
    revisoes = [("Inglês", "2026-12-15 (+1d)"), ("Matemática", "2026-12-15 (+1d)"),
                ("História", "2026-12-16 (+1d)"), ("Programação", "2026-12-17 (+1d)")]
    for i, (a, b) in enumerate(revisoes):
        y = 532 + i * 42
        d.rounded_rectangle([768, y, 1196, y + 34], radius=11, fill=(8, 32, 38))
        d.text((784, y + 8), a, font=fonte(15), fill=TEXTO)
        d.text((1180, y + 8), b, font=fonte(15), fill=VERDE, anchor="ra")
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    cena().save(os.path.join(ASSETS, "print.png"))
    quadros = [cena(min(5, 1 + i // 4)).resize((640, 400)) for i in range(20)]
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=130, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()

"""Genera las texturas de la baraja española (48 cartas + 2 comodines + reverso).
Diseño original, dibujado con formas vectoriales (Pillow). Salida: PNG 640x992.
Uso: python cartas.py <carpeta_salida>
"""
import math, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SS = 2                      # supersampling
W, H = 640 * SS, 992 * SS   # tamaño de trabajo
OUT = sys.argv[1]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PAPEL = (250, 244, 228)
TINTA = (40, 30, 25)
ORO = (232, 185, 35)
ORO_OSC = (150, 100, 10)
ROJO = (192, 38, 45)
AZUL = (31, 78, 156)
VERDE = (60, 125, 45)
VERDE_OSC = (35, 80, 25)
ACERO = (200, 210, 222)
PIEL = (242, 201, 160)

PALOS = ["oros", "copas", "espadas", "bastos"]
COLOR_PALO = {"oros": (200, 140, 0), "copas": ROJO, "espadas": AZUL, "bastos": VERDE}
PAUSAS = {"oros": 0, "copas": 1, "espadas": 2, "bastos": 3}  # cortes del marco
NOMBRES = {10: "SOTA", 11: "CABALLO", 12: "REY"}


def font(sz, sans=False):
    return ImageFont.truetype(FONT_SANS if sans else FONT, int(sz))


# ---------------------------------------------------------------- símbolos
def sym_oro(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, s // 28)
    d.ellipse([lw, lw, s - lw, s - lw], fill=ORO, outline=ORO_OSC, width=lw * 2)
    r2 = s * 0.33
    c = s / 2
    d.ellipse([c - r2, c - r2, c + r2, c + r2], outline=ORO_OSC, width=lw)
    for i in range(12):  # rayos del sol
        a = i * math.pi / 6
        p1 = (c + math.cos(a) * r2 * 0.95, c + math.sin(a) * r2 * 0.95)
        pa = (c + math.cos(a - 0.12) * r2 * 1.32, c + math.sin(a - 0.12) * r2 * 1.32)
        pb = (c + math.cos(a + 0.12) * r2 * 1.32, c + math.sin(a + 0.12) * r2 * 1.32)
        d.polygon([p1, pa, pb], fill=ORO_OSC)
    r3 = s * 0.14
    d.ellipse([c - r3, c - r3, c + r3, c + r3], fill=ROJO, outline=ORO_OSC, width=lw)
    return im


def sym_copa(s):
    w, h = int(s * 0.72), s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, s // 40)
    # cáliz
    d.pieslice([w * 0.05, -h * 0.18, w * 0.95, h * 0.62], 0, 180, fill=ROJO, outline=TINTA, width=lw)
    d.ellipse([w * 0.05, h * 0.16, w * 0.95, h * 0.28], fill=ORO, outline=TINTA, width=lw)
    d.rectangle([w * 0.18, h * 0.36, w * 0.82, h * 0.40], fill=ORO)
    # tallo y nudo
    d.rectangle([w * 0.44, h * 0.6, w * 0.56, h * 0.82], fill=ORO, outline=TINTA, width=lw)
    d.ellipse([w * 0.34, h * 0.64, w * 0.66, h * 0.74], fill=ROJO, outline=TINTA, width=lw)
    # pie
    d.polygon([(w * 0.42, h * 0.8), (w * 0.58, h * 0.8), (w * 0.85, h * 0.93), (w * 0.15, h * 0.93)],
              fill=ROJO, outline=TINTA, width=lw)
    d.ellipse([w * 0.12, h * 0.89, w * 0.88, h * 0.99], fill=ORO, outline=TINTA, width=lw)
    return im


def sym_espada(s):
    w, h = int(s * 0.36), s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, s // 50)
    c = w / 2
    # hoja
    d.polygon([(c - w * 0.13, h * 0.27), (c + w * 0.13, h * 0.27), (c + w * 0.10, h * 0.88), (c, h * 0.995),
               (c - w * 0.10, h * 0.88)], fill=ACERO, outline=AZUL, width=lw)
    d.line([(c, h * 0.29), (c, h * 0.9)], fill=(120, 140, 170), width=lw)
    # guarda
    d.rounded_rectangle([w * 0.02, h * 0.22, w * 0.98, h * 0.28], radius=w * 0.04, fill=AZUL, outline=TINTA, width=lw)
    d.ellipse([0, h * 0.2, w * 0.16, h * 0.30], fill=ORO, outline=TINTA, width=lw)
    d.ellipse([w * 0.84, h * 0.2, w, h * 0.30], fill=ORO, outline=TINTA, width=lw)
    # empuñadura y pomo
    d.rectangle([c - w * 0.08, h * 0.08, c + w * 0.08, h * 0.22], fill=AZUL, outline=TINTA, width=lw)
    for k in range(3):
        y = h * (0.105 + k * 0.04)
        d.line([(c - w * 0.08, y), (c + w * 0.08, y + h * 0.015)], fill=ORO, width=lw)
    d.ellipse([c - w * 0.14, 0, c + w * 0.14, h * 0.09], fill=ORO, outline=TINTA, width=lw)
    return im


def sym_basto(s):
    w, h = int(s * 0.42), s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, s // 50)
    c = w / 2
    body = [(c - w * 0.36, h * 0.06), (c + w * 0.36, h * 0.06), (c + w * 0.17, h * 0.97), (c - w * 0.17, h * 0.97)]
    d.polygon(body, fill=VERDE, outline=TINTA, width=lw)
    d.ellipse([c - w * 0.36, 0, c + w * 0.36, h * 0.12], fill=(110, 160, 70), outline=TINTA, width=lw)
    # nudos alternos
    for k, y in enumerate([0.22, 0.38, 0.54, 0.70]):
        t = y
        half = w * (0.36 - (0.36 - 0.17) * t)
        side = -1 if k % 2 == 0 else 1
        x = c + side * half
        r = w * 0.13
        d.ellipse([x - r, h * y - r, x + r, h * y + r], fill=VERDE_OSC, outline=TINTA, width=lw)
        d.ellipse([x - r * 0.4, h * y - r * 0.4, x + r * 0.4, h * y + r * 0.4], fill=(110, 160, 70))
    # vetas
    d.line([(c - w * 0.05, h * 0.15), (c - w * 0.02, h * 0.9)], fill=VERDE_OSC, width=lw)
    d.line([(c + w * 0.12, h * 0.2), (c + w * 0.06, h * 0.8)], fill=VERDE_OSC, width=lw)
    return im


SYM = {"oros": sym_oro, "copas": sym_copa, "espadas": sym_espada, "bastos": sym_basto}


def paste_sym(card, palo, cx, cy, size, angle=0.0):
    im = SYM[palo](int(size))
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    card.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# ---------------------------------------------------------------- marco
def base_card():
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=int(W * 0.055), fill=PAPEL)
    return card


def marco(card, palo):
    d = ImageDraw.Draw(card)
    m = int(W * 0.1)
    x0, y0, x1, y1 = m, int(H * 0.075), W - m, H - int(H * 0.075)
    lw = int(W * 0.008)
    col = COLOR_PALO[palo]
    n = PAUSAS[palo]
    # los cortes ("pausas") del marco identifican el palo, como en la baraja tradicional
    def lado_h(y):
        if n == 0:
            d.line([(x0, y), (x1, y)], fill=col, width=lw); return
        gap = W * 0.035
        segs = n + 1
        L = (x1 - x0 - gap * n) / segs
        for i in range(segs):
            a = x0 + i * (L + gap)
            d.line([(a, y), (a + L, y)], fill=col, width=lw)
    lado_h(y0); lado_h(y1)
    d.line([(x0, y0), (x0, y1)], fill=col, width=lw)
    d.line([(x1, y0), (x1, y1)], fill=col, width=lw)
    return (x0, y0, x1, y1)


def indices(card, palo, texto):
    col = COLOR_PALO[palo]
    f = font(W * 0.085)
    tmp = Image.new("RGBA", (int(W * 0.12), int(H * 0.08)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.text((tmp.width / 2, tmp.height / 2), texto, font=f, fill=col, anchor="mm")
    card.alpha_composite(tmp, (int(W * 0.0 + W * 0.005), int(H * 0.012)))
    rot = tmp.rotate(180)
    card.alpha_composite(rot, (int(W - tmp.width - W * 0.005), int(H - tmp.height - H * 0.012)))


# ---------------------------------------------------------------- disposición
LAYOUT = {
    2: [(.5, .18), (.5, .82)],
    3: [(.5, .15), (.5, .5), (.5, .85)],
    4: [(.28, .2), (.72, .2), (.28, .8), (.72, .8)],
    5: [(.28, .18), (.72, .18), (.5, .5), (.28, .82), (.72, .82)],
    6: [(.28, .16), (.72, .16), (.28, .5), (.72, .5), (.28, .84), (.72, .84)],
    7: [(.28, .14), (.72, .14), (.5, .32), (.28, .5), (.72, .5), (.28, .86), (.72, .86)],
    8: [(.28, .14), (.72, .14), (.5, .32), (.28, .5), (.72, .5), (.5, .68), (.28, .86), (.72, .86)],
    9: [(.2, .16), (.5, .16), (.8, .16), (.2, .5), (.5, .5), (.8, .5), (.2, .84), (.5, .84), (.8, .84)],
}
PIP_SIZE = {2: .32, 3: .27, 4: .3, 5: .26, 6: .25, 7: .22, 8: .21, 9: .24}


def numeral(palo, n):
    card = base_card()
    x0, y0, x1, y1 = marco(card, palo)
    indices(card, palo, str(n))
    iw, ih = (x1 - x0) * 0.86, (y1 - y0) * 0.9
    ox, oy = x0 + (x1 - x0 - iw) / 2, y0 + (y1 - y0 - ih) / 2
    if n == 1:
        s = ih * (0.5 if palo == "oros" else 0.72)
        paste_sym(card, palo, W / 2, H / 2, s)
        if palo == "oros":  # orla decorativa del as
            d = ImageDraw.Draw(card)
            r = s * 0.62
            d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=ORO_OSC, width=int(W * 0.006))
        return card
    s = ih * PIP_SIZE[n]
    if palo == "oros":
        s *= 0.82
    elif palo == "espadas":
        s *= 1.15
    for i, (u, v) in enumerate(LAYOUT[n]):
        ang = 0
        if palo in ("espadas", "bastos") and n >= 4:
            ang = 14 if (i % 2 == 0) else -14
        paste_sym(card, palo, ox + u * iw, oy + v * ih, s, ang)
    return card


# ---------------------------------------------------------------- figuras
def figura(palo, n):
    card = base_card()
    x0, y0, x1, y1 = marco(card, palo)
    indices(card, palo, str(n))
    col = COLOR_PALO[palo]
    fig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fig)
    lw = int(W * 0.006)
    cx = W / 2
    oscuro = tuple(int(c * 0.6) for c in col)

    def cabeza(x, y, r, barba=False, pelo=(90, 55, 30)):
        d.ellipse([x - r * 1.05, y - r * 1.05, x + r * 1.05, y + r * 0.6], fill=pelo)
        d.ellipse([x - r, y - r, x + r, y + r], fill=PIEL, outline=TINTA, width=lw)
        d.ellipse([x - r * 0.45, y - r * 0.2, x - r * 0.25, y], fill=TINTA)
        d.ellipse([x + r * 0.25, y - r * 0.2, x + r * 0.45, y], fill=TINTA)
        d.arc([x - r * 0.35, y + r * 0.1, x + r * 0.35, y + r * 0.55], 20, 160, fill=TINTA, width=lw)
        if barba:
            d.polygon([(x - r * 0.9, y + r * 0.2), (x + r * 0.9, y + r * 0.2), (x + r * 0.5, y + r * 1.4),
                       (x, y + r * 1.7), (x - r * 0.5, y + r * 1.4)], fill=(200, 200, 205), outline=TINTA, width=lw)
            d.arc([x - r * 0.35, y + r * 0.25, x + r * 0.35, y + r * 0.6], 20, 160, fill=TINTA, width=lw)

    if n == 10:  # SOTA: paje de pie
        top = H * 0.2
        # piernas
        d.rectangle([cx - W * 0.09, H * 0.62, cx - W * 0.02, H * 0.83], fill=oscuro, outline=TINTA, width=lw)
        d.rectangle([cx + W * 0.02, H * 0.62, cx + W * 0.09, H * 0.83], fill=oscuro, outline=TINTA, width=lw)
        d.ellipse([cx - W * 0.12, H * 0.81, cx - W * 0.01, H * 0.85], fill=TINTA)
        d.ellipse([cx + W * 0.01, H * 0.81, cx + W * 0.12, H * 0.85], fill=TINTA)
        # túnica
        d.polygon([(cx - W * 0.12, H * 0.33), (cx + W * 0.12, H * 0.33), (cx + W * 0.2, H * 0.64),
                   (cx - W * 0.2, H * 0.64)], fill=col, outline=TINTA, width=lw)
        d.rectangle([cx - W * 0.15, H * 0.47, cx + W * 0.15, H * 0.5], fill=ORO, outline=TINTA, width=lw)
        for k in range(4):
            yy = H * (0.37 + k * 0.025)
            d.line([(cx, yy), (cx, yy + H * 0.012)], fill=ORO, width=lw * 2)
        # brazos
        d.line([(cx - W * 0.12, H * 0.36), (cx - W * 0.24, H * 0.5)], fill=col, width=int(W * 0.05))
        d.line([(cx + W * 0.12, H * 0.36), (cx + W * 0.22, H * 0.3)], fill=col, width=int(W * 0.05))
        cabeza(cx, H * 0.27, W * 0.075)
        # gorro con pluma
        d.chord([cx - W * 0.11, H * 0.17, cx + W * 0.11, H * 0.26], 180, 360, fill=oscuro, outline=TINTA, width=lw)
        d.line([(cx + W * 0.06, H * 0.2), (cx + W * 0.16, H * 0.13)], fill=(240, 240, 240), width=int(W * 0.018))
        card.alpha_composite(fig)
        paste_sym(card, palo, cx + W * 0.25, H * 0.25, H * 0.17 if palo != "oros" else H * 0.11,
                  -20 if palo in ("espadas", "bastos") else 0)
    elif n == 11:  # CABALLO: jinete a caballo
        caballo = (150, 95, 55) if palo in ("oros", "bastos") else (235, 230, 220)
        crin = (70, 45, 25)
        # patas
        for xx, dx in [(0.27, -0.02), (0.36, 0.02), (0.6, -0.03), (0.7, 0.03)]:
            d.line([(W * xx, H * 0.62), (W * (xx + dx), H * 0.8)], fill=caballo, width=int(W * 0.04))
            d.rectangle([W * (xx + dx) - W * 0.025, H * 0.79, W * (xx + dx) + W * 0.025, H * 0.815], fill=TINTA)
        # cola
        d.line([(W * 0.2, H * 0.52), (W * 0.13, H * 0.68)], fill=crin, width=int(W * 0.04))
        # cuerpo
        d.ellipse([W * 0.18, H * 0.46, W * 0.78, H * 0.66], fill=caballo, outline=TINTA, width=lw)
        # cuello y cabeza
        d.polygon([(W * 0.62, H * 0.52), (W * 0.74, H * 0.32), (W * 0.84, H * 0.36), (W * 0.76, H * 0.56)],
                  fill=caballo, outline=TINTA, width=lw)
        d.polygon([(W * 0.72, H * 0.3), (W * 0.86, H * 0.31), (W * 0.93, H * 0.41), (W * 0.86, H * 0.43),
                   (W * 0.78, H * 0.37)], fill=caballo, outline=TINTA, width=lw)
        d.polygon([(W * 0.74, H * 0.3), (W * 0.77, H * 0.26), (W * 0.79, H * 0.31)], fill=caballo, outline=TINTA, width=lw)
        d.line([(W * 0.72, H * 0.31), (W * 0.63, H * 0.5)], fill=crin, width=int(W * 0.03))
        d.ellipse([W * 0.8, H * 0.335, W * 0.82, H * 0.345], fill=TINTA)
        # gualdrapa
        d.polygon([(W * 0.36, H * 0.47), (W * 0.6, H * 0.47), (W * 0.62, H * 0.6), (W * 0.34, H * 0.6)],
                  fill=col, outline=TINTA, width=lw)
        d.line([(W * 0.34, H * 0.585), (W * 0.62, H * 0.585)], fill=ORO, width=lw * 3)
        # jinete
        d.polygon([(W * 0.42, H * 0.3), (W * 0.56, H * 0.3), (W * 0.58, H * 0.48), (W * 0.4, H * 0.48)],
                  fill=oscuro, outline=TINTA, width=lw)
        d.line([(W * 0.47, H * 0.46), (W * 0.45, H * 0.58)], fill=oscuro, width=int(W * 0.045))
        d.line([(W * 0.43, H * 0.32), (W * 0.33, H * 0.2)], fill=oscuro, width=int(W * 0.04))
        cabeza(W * 0.49, H * 0.24, W * 0.06)
        d.polygon([(W * 0.42, H * 0.2), (W * 0.56, H * 0.2), (W * 0.52, H * 0.15), (W * 0.46, H * 0.15)],
                  fill=col, outline=TINTA, width=lw)
        card.alpha_composite(fig)
        paste_sym(card, palo, W * 0.3, H * 0.17, H * 0.15 if palo != "oros" else H * 0.1,
                  25 if palo in ("espadas", "bastos") else 0)
    else:  # REY: entronizado con corona y manto
        d.polygon([(cx - W * 0.14, H * 0.33), (cx + W * 0.14, H * 0.33), (cx + W * 0.26, H * 0.82),
                   (cx - W * 0.26, H * 0.82)], fill=col, outline=TINTA, width=lw)
        d.polygon([(cx - W * 0.05, H * 0.36), (cx + W * 0.05, H * 0.36), (cx + W * 0.08, H * 0.82),
                   (cx - W * 0.08, H * 0.82)], fill=ORO, outline=TINTA, width=lw)
        # armiño
        d.rounded_rectangle([cx - W * 0.2, H * 0.31, cx + W * 0.2, H * 0.37], radius=W * 0.03, fill=(250, 250, 250),
                            outline=TINTA, width=lw)
        for k in range(6):
            xx = cx - W * 0.16 + k * W * 0.064
            d.ellipse([xx - 4 * SS, H * 0.335, xx + 4 * SS, H * 0.345], fill=TINTA)
        d.line([(cx - W * 0.2, H * 0.84), (cx + W * 0.2, H * 0.84)], fill=TINTA, width=lw * 3)
        d.line([(cx - W * 0.14, H * 0.38), (cx - W * 0.25, H * 0.5)], fill=col, width=int(W * 0.055))
        d.line([(cx + W * 0.14, H * 0.38), (cx + W * 0.24, H * 0.42)], fill=col, width=int(W * 0.055))
        cabeza(cx, H * 0.24, W * 0.08, barba=True, pelo=(200, 200, 205))
        # corona
        r = W * 0.09
        pts = [(cx - r, H * 0.19), (cx - r, H * 0.12), (cx - r * 0.5, H * 0.155), (cx, H * 0.1),
               (cx + r * 0.5, H * 0.155), (cx + r, H * 0.12), (cx + r, H * 0.19)]
        d.polygon(pts, fill=ORO, outline=TINTA, width=lw)
        for xx in (cx - r, cx, cx + r):
            d.ellipse([xx - 7 * SS, H * 0.105 - 7 * SS if xx == cx else H * 0.125 - 7 * SS,
                       xx + 7 * SS, H * 0.105 + 7 * SS if xx == cx else H * 0.125 + 7 * SS], fill=ROJO)
        card.alpha_composite(fig)
        paste_sym(card, palo, cx + W * 0.27, H * 0.4, H * 0.18 if palo != "oros" else H * 0.11,
                  -15 if palo in ("espadas", "bastos") else 0)
    # cartela con el nombre
    d = ImageDraw.Draw(card)
    by = y1 - H * 0.075
    d.rounded_rectangle([x0 + W * 0.06, by, x1 - W * 0.06, by + H * 0.055], radius=W * 0.02, fill=col,
                        outline=TINTA, width=lw)
    d.text((W / 2, by + H * 0.0285), NOMBRES[n], font=font(W * 0.055), fill=(255, 250, 235), anchor="mm")
    return card


# ---------------------------------------------------------------- comodín y reverso
def comodin(idx):
    card = base_card()
    d = ImageDraw.Draw(card)
    lw = int(W * 0.007)
    m = int(W * 0.1)
    d.rounded_rectangle([m, H * 0.075, W - m, H * 0.925], radius=W * 0.04, outline=TINTA, width=lw)
    cols = [(ROJO, AZUL, ORO), (VERDE, ROJO, AZUL)][idx]
    cx, cy = W / 2, H * 0.47
    # gorro de bufón de tres puntas
    tips = [(cx - W * 0.3, cy - H * 0.12), (cx, cy - H * 0.26), (cx + W * 0.3, cy - H * 0.12)]
    for (tx, ty), c in zip(tips, cols):
        d.polygon([(cx - W * 0.16, cy - H * 0.04), (tx, ty), (cx + W * 0.16, cy - H * 0.04)], fill=c,
                  outline=TINTA, width=lw)
        d.ellipse([tx - W * 0.035, ty - W * 0.035, tx + W * 0.035, ty + W * 0.035], fill=ORO, outline=TINTA, width=lw)
    r = W * 0.15
    d.ellipse([cx - r, cy - H * 0.06, cx + r, cy - H * 0.06 + 2 * r], fill=PIEL, outline=TINTA, width=lw)
    d.rectangle([cx - W * 0.17, cy - H * 0.07, cx + W * 0.17, cy - H * 0.035], fill=ORO, outline=TINTA, width=lw)
    ey = cy + H * 0.02
    d.ellipse([cx - r * 0.5, ey, cx - r * 0.3, ey + r * 0.2], fill=TINTA)
    d.ellipse([cx + r * 0.3, ey, cx + r * 0.5, ey + r * 0.2], fill=TINTA)
    d.ellipse([cx - r * 0.12, ey + r * 0.3, cx + r * 0.12, ey + r * 0.55], fill=ROJO)
    d.arc([cx - r * 0.6, ey + r * 0.2, cx + r * 0.6, ey + r * 1.0], 20, 160, fill=TINTA, width=lw * 2)
    # gorguera
    for k in range(7):
        px = cx - W * 0.18 + k * W * 0.06
        d.ellipse([px - W * 0.045, cy + H * 0.125, px + W * 0.045, cy + H * 0.17], fill=(250, 250, 250), outline=TINTA,
                  width=lw)
    d.text((W / 2, H * 0.82), "COMODÍN", font=font(W * 0.08), fill=cols[0], anchor="mm")
    f = font(W * 0.08, sans=True)
    d.text((W * 0.06, H * 0.045), "★", font=f, fill=cols[0], anchor="mm")
    d.text((W * 0.94, H * 0.955), "★", font=f, fill=cols[0], anchor="mm")
    return card


def reverso():
    card = base_card()
    d = ImageDraw.Draw(card)
    m = int(W * 0.05)
    fondo = (150, 28, 38)
    d.rounded_rectangle([m, m, W - m, H - m], radius=W * 0.035, fill=fondo)
    # celosía dorada
    step = W * 0.075
    lw = int(W * 0.006)
    patt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(patt)
    k = -30
    while k * step < W + H:
        pd.line([(k * step, 0), (k * step + H, H)], fill=(220, 170, 60), width=lw)
        pd.line([(k * step, H), (k * step + H, 0)], fill=(220, 170, 60), width=lw)
        k += 1
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([m * 1.6, m * 1.6, W - m * 1.6, H - m * 1.6], radius=W * 0.03, fill=255)
    card.paste(patt, (0, 0), Image.composite(patt.getchannel("A"), Image.new("L", (W, H), 0), mask))
    d.rounded_rectangle([m * 1.6, m * 1.6, W - m * 1.6, H - m * 1.6], radius=W * 0.03, outline=(240, 200, 90),
                        width=lw * 2)
    # medallón central
    cx, cy = W / 2, H / 2
    rx, ry = W * 0.26, H * 0.2
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=PAPEL, outline=(240, 200, 90), width=lw * 3)
    d.ellipse([cx - rx * 0.9, cy - ry * 0.9, cx + rx * 0.9, cy + ry * 0.9], outline=fondo, width=lw)
    s = rx * 0.55
    for (ux, uy), p in zip([(-0.42, -0.42), (0.42, -0.42), (-0.42, 0.42), (0.42, 0.42)], PALOS):
        paste_sym(card, p, cx + ux * rx, cy + uy * ry, s if p != "oros" else s * 0.7)
    return card


def save(card, name):
    # fondo opaco: el borde redondeado ya lo da la malla 3D y así no hay halos negros en los mipmaps
    fondo = Image.new("RGBA", card.size, PAPEL + (255,))
    fondo.alpha_composite(card)
    out = fondo.convert("RGB").resize((W // SS, H // SS), Image.LANCZOS)
    out.save(os.path.join(OUT, name + ".png"), optimize=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for palo in PALOS:
        for n in range(1, 13):
            card = numeral(palo, n) if n <= 9 else figura(palo, n)
            save(card, f"{palo}_{n:02d}")
    save(comodin(0), "comodin_1")
    save(comodin(1), "comodin_2")
    save(reverso(), "reverso")
    print("ok")

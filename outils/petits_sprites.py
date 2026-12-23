#!/usr/bin/env python3
"""v0.42 : petits sprites 16x16 (graphismes/sprites16.png) : les ennemis sur la carte et les souvenirs.
Ordre : OMBRE, AILE, BETE, ARMURE, BOSS, SOUVENIR (2 images chacun)."""
import math, os
from PIL import Image
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F, N, S, M, C, Y, B, R, O, L, G, H = ((255, 0, 255), (14, 10, 26), (50, 30, 82), (92, 58, 144), (156, 110, 216), (255, 232, 120),
                                      (255, 255, 255), (214, 60, 72), (246, 196, 70), (255, 242, 180), (96, 100, 124), (170, 176, 200))


def image():
    return Image.new("RGB", (16, 16), F)


def disque(im, cx, cy, rx, ry, c):
    for y in range(16):
        for x in range(16):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1: im.putpixel((x, y), c)


def contour(im):
    s = im.copy()
    for y in range(16):
        for x in range(16):
            if s.getpixel((x, y)) == F and any(0 <= x + a < 16 and 0 <= y + b < 16 and s.getpixel((x + a, y + b)) not in (F,) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                im.putpixel((x, y), N)
    return im


def yeux(im, x, y, c=Y, e=4):
    for k in (0, e):
        im.putpixel((x + k, y), c); im.putpixel((x + k, y + 1), c)


def ombre(f):
    im = image(); disque(im, 7.5, 8, 5.4, 5.2, M); disque(im, 6.5, 6.5, 3, 2.6, C)
    for k, x in enumerate((3, 6, 9, 12)):
        h = 3 - ((k + f) % 2)
        for y in range(11, 11 + h): im.putpixel((x, y), M); im.putpixel((x - 1, y), S)
    yeux(im, 5, 7); return contour(im)


def aile(f):
    im = image()
    for k in range(6):
        y = 6 + (k // 2 if f else -(k // 2))
        for d in range(3 - k // 3):
            for x in (5 - k, 10 + k):
                if 0 <= x < 16: im.putpixel((x, y + d), M if d else C)
    disque(im, 7.5, 8, 3, 3.6, S); disque(im, 7, 7, 1.6, 1.6, M); yeux(im, 6, 7, e=3)
    return contour(im)


def bete(f):
    im = image(); disque(im, 9, 9, 5, 3, M); disque(im, 4.5, 6.5, 3.2, 2.8, M); disque(im, 9, 8, 3.5, 1.4, C)
    for (x, y) in ((3, 3), (6, 3), (3, 4), (6, 4)): im.putpixel((x, y), M)
    for x in (6 + f, 9 - f, 11 + f, 13 - f):
        for y in (12, 13): im.putpixel((x, y), S)
    for k in range(3): im.putpixel((13 + k // 2, 6 - k + f), M)
    im.putpixel((3, 6), Y); im.putpixel((5, 6), Y); im.putpixel((1, 8), B)
    return contour(im)


def armure(f):
    im = image(); disque(im, 7.5, 9, 5, 5, G); disque(im, 7.5, 5, 3.4, 3.4, H); disque(im, 6.5, 8.5, 2.5, 2.5, H)
    for x in range(5, 11): im.putpixel((x, 5), N)
    im.putpixel((6, 5), Y); im.putpixel((9, 5), Y)
    for y in range(2 + f, 14): im.putpixel((14, y), H)
    im.putpixel((14, 1 + f), B); return contour(im)


def boss(f):
    im = image(); disque(im, 7.5, 9, 6.6, 5.8, S); disque(im, 6.5, 7.5, 4, 3.4, M)
    for (x, h) in ((3, 3), (7, 5), (8, 5), (12, 3)):
        for y in range(5 - h, 5): im.putpixel((x, y + (0 if h > 3 else 1)), O)
    for x in range(3, 13): im.putpixel((x, 5), O)
    im.putpixel((7, 5), R); im.putpixel((8, 5), R)
    yeux(im, 5, 8, R if f else Y, 5)
    for x in range(6, 10): im.putpixel((x, 12), B if x % 2 else N)
    return contour(im)


def souvenir(f):
    im = image(); r = 6.4 if f else 5.4
    for y in range(16):
        for x in range(16):
            a, b = abs(x - 7.5), abs(y - 7.5)
            if a ** .62 + b ** .62 <= r ** .62: im.putpixel((x, y), L if a + b < 3.4 else O)
    im.putpixel((7, 7), B); im.putpixel((8, 7), B); im.putpixel((7, 8), B); im.putpixel((8, 8), B)
    return contour(im)


U = (96, 134, 240)


def masque(n, cote):
    """v0.45 : un petit masque de carnaval (renard, lune, soleil), de face ou de profil."""
    im = image(); c, d = ((R, L), (U, B), (O, L))[n]
    x0, x1 = (4, 11) if not cote else (6, 11)
    for x in range(x0, x1 + 1):
        for y in range(6, 9): im.putpixel((x, y), c)
        im.putpixel((x, 6), d if n else c)
    if n == 0:
        for x in ((x0, x1) if not cote else (x0 + 1,)): im.putpixel((x, 5), c); im.putpixel((x, 4), c)
        im.putpixel((7 if not cote else x1, 9), d); im.putpixel((8 if not cote else x1, 9), d)
    if n == 1: im.putpixel((x1, 5), d); im.putpixel((x1 - 1, 5), c); im.putpixel((x0, 9), c)
    if n == 2:
        for x in range(x0, x1 + 1, 2): im.putpixel((x, 5), O); im.putpixel((x, 4), L)
    for x in ((5, 6, 9, 10) if not cote else (9, 10)): im.putpixel((x, 7), N)
    return contour(im)


def wagon(cote):
    """v0.47 : le wagonnet de Profonde-Veine, vu de face ou de côté."""
    im = image(); x0, x1 = (0, 15) if cote else (2, 13)
    for y in range(5, 13):
        k = (y - 5) // 3
        for x in range(x0 + k, x1 - k + 1): im.putpixel((x, y), H if y < 7 else G)
    for x in range(x0 + 1, x1): im.putpixel((x, 5), B)
    for x in ((3, 11) if cote else (3, 11)):
        for y in (13, 14):
            im.putpixel((x, y), N); im.putpixel((x + 1, y), N)
    for y in range(7, 12): im.putpixel((x0 + 3, y), H); im.putpixel((x1 - 3, y), N)
    im.putpixel((7, 9), O); im.putpixel((8, 9), O); im.putpixel((7, 8), Y); im.putpixel((8, 8), Y)
    return contour(im)


def flamme(petite, f):
    """v0.48 : la flamme qu'on porte jusqu'aux lanternes."""
    im = image(); h = 7 if petite else 13
    for k in range(h):
        w = max(0, round((2.6 if petite else 4.6) * math.sin(math.pi * min(1, (k + 1.6) / (h + 1.2)) ** .8)))
        d = (1 if (k // 3 + f) % 2 else 0) if k > h // 2 else 0
        for x in range(8 - w, 8 + w + (w > 0)):
            im.putpixel((max(0, min(15, x + d)), 14 - k), B if abs(x - 8) < w * .28 and k < h * .4 else Y if abs(x - 8) < w * .62 and k < h * .62 else O)
    return contour(im)


def goutte():
    im = image()
    for k in range(4): im.putpixel((8 - k // 2, 5 + k), B if k > 1 else H)
    return im


def epee_guide(genre):
    """v0.51 : la grande épée à lire (affichée deux fois plus grande) ; le pommeau en haut. 0 claire, 1 rouillée, 2 brisée."""
    im = image(); c, o = ((B, H), (R, U), (H, G))[genre]
    for y in range(6, 15):
        if genre == 2 and y in (10, 11): continue
        d = 2 if genre == 2 and y > 11 else 0
        for x, q in ((7, c), (8, o)): im.putpixel((x + d, y), q)
    if genre == 1:
        for (x, y) in ((7, 8), (8, 11), (7, 13)): im.putpixel((x, y), O)
    for x in range(3, 13): im.putpixel((x, 5), O)
    for y in (2, 3, 4): im.putpixel((7, y), M); im.putpixel((8, y), S)
    for x in (7, 8): im.putpixel((x, 1), Y); im.putpixel((x, 0), O)
    return contour(im)


bande = Image.new("RGB", (16 * 28, 16), F)
for k in range(3): bande.paste(epee_guide(k), ((25 + k) * 16, 0))
for k in range(4): bande.paste(flamme(k >= 2, k % 2), ((20 + k) * 16, 0))
bande.paste(goutte(), (24 * 16, 0))
for k in (0, 1): bande.paste(wagon(k), ((18 + k) * 16, 0))
for k in range(6): bande.paste(masque(k // 2, k % 2), ((12 + k) * 16, 0))
for k, fn in enumerate((ombre, aile, bete, armure, boss, souvenir)):
    for f in (0, 1): bande.paste(fn(f), ((2 * k + f) * 16, 0))
# image indexée, 16 couleurs au plus ; la couleur 0 (magenta) est transparente (voir outils/assets.py)
couleurs = [F, N, S, M, C, Y, B, R, O, L, G, H, U]
p = Image.new("P", bande.size, 0)
p.putpalette([v for c in couleurs for v in c] + [0] * (768 - 3 * len(couleurs)))
p.putdata([couleurs.index(bande.getpixel((x, y))) for y in range(16) for x in range(bande.width)])
p.save(os.path.join(RACINE, "graphismes", "sprites16.png"))
print("petits sprites : 28")

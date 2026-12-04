#!/usr/bin/env python3
"""Décors (tuiles 16x16) de la zone de démonstration — version détaillée.

Produit graphismes/decors.png : une bande de tuiles 16x16 en couleurs réelles.
La conversion pour la DS (256 couleurs) est faite par outils/assets.py.
L'ordre des tuiles doit rester identique à l'énumération T_... de source/graphismes.h.
"""
import os
import random
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))

NOMS = [
    "HERBE_1", "HERBE_2", "HERBE_3", "HERBE_FLEURS", "HERBE_OMBRE",
    "MUR_DESSUS", "MUR_FACE", "MUR_TORCHE",
    "SOL_1", "SOL_2", "SOL_FISSURE", "SOL_OMBRE",
    "INTER_OFF", "INTER_ON", "PORTE_FERMEE", "PORTE_OUVERTE",
    "BUISSON", "ARENE_1", "ARENE_2",
    # prison des âmes
    "VIDE", "BARRIERE", "BARRIERE_BRISEE", "SOL_CELLULE", "RUNE", "PILIER_HERBE",
    "PILIER_SOL", "TAPIS",
    # objets et secrets
    "COFFRE", "COFFRE_OUVERT", "CRISTAL", "PLAQUE", "ETAGERE", "CAISSE", "STATUE",
    "HORLOGE", "PORTE_CODE", "PORTE_SCELLEE",
]

CONTOUR = (28, 22, 32)


def nouvelle():
    return Image.new("RGB", (16, 16))


def melange(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def herbe(img, graine, base=(76, 156, 64), fleurs=False):
    r = random.Random(graine)
    clair, sombre, tres_sombre = (104, 184, 80), (60, 128, 52), (46, 104, 44)
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), base)
    for _ in range(26):
        x, y = r.randrange(16), r.randrange(1, 16)
        img.putpixel((x, y), sombre)
        if y > 0:
            img.putpixel((x, y - 1), clair if r.random() < 0.6 else base)
    for _ in range(6):
        x, y = r.randrange(16), r.randrange(16)
        img.putpixel((x, y), tres_sombre)
    if fleurs:
        for (fx, fy, c) in ((3, 4, (244, 236, 120)), (11, 3, (236, 120, 160)),
                            (7, 10, (250, 250, 250)), (13, 12, (244, 236, 120)),
                            (2, 13, (160, 150, 240))):
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                img.putpixel(((fx + dx) % 16, (fy + dy) % 16), c)
            img.putpixel((fx, fy), (250, 200, 60))


def ombre_haut(img, hauteur=5, force=0.45):
    for y in range(hauteur):
        k = force * (1 - y / hauteur)
        for x in range(16):
            img.putpixel((x, y), melange(img.getpixel((x, y)), (10, 10, 30), k))


def sol(img, graine, fissure=False):
    r = random.Random(graine)
    base, clair, sombre, joint = (150, 142, 132), (172, 164, 152), (128, 120, 112), (96, 88, 84)
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), base)
    # dalles 8x8 décalées
    for (x0, y0) in ((0, 0), (8, 0), (4, 8), (12, 8), (-4, 8)):
        for x in range(x0, x0 + 8):
            if 0 <= x < 16:
                img.putpixel((x, y0), clair)
                img.putpixel((x, y0 + 7), joint)
        for y in range(y0, y0 + 8):
            if 0 <= x0 + 7 < 16:
                img.putpixel((x0 + 7, y), joint)
            if 0 <= x0 < 16:
                img.putpixel((x0, y), clair)
    for _ in range(10):
        x, y = r.randrange(16), r.randrange(16)
        if img.getpixel((x, y)) == base:
            img.putpixel((x, y), sombre if r.random() < 0.6 else clair)
    if fissure:
        for (x, y) in ((3, 2), (4, 3), (4, 4), (5, 5), (6, 5), (6, 6), (7, 7), (10, 10),
                       (11, 11), (11, 12)):
            img.putpixel((x, y), (70, 64, 62))


def mur_dessus(img):
    base, clair, sombre = (112, 104, 116), (140, 132, 144), (84, 78, 90)
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), base)
    for x in range(16):
        img.putpixel((x, 0), clair)
        img.putpixel((x, 15), sombre)
    for (x, y) in ((3, 4), (10, 3), (6, 9), (13, 11), (2, 12)):
        img.putpixel((x, y), sombre)
        img.putpixel((x + 1, y), clair)


# Couleurs animées dans le jeu (palette qui varie) : groupe -> couleurs
ANIM = {"flamme": set(), "barriere": set(), "rune": set(), "cristal": set()}


def animer(groupe, c):
    ANIM[groupe].add(tuple(c))
    return c


def mur_face(img, torche=False):
    pierre, clair, sombre, joint = (124, 112, 120), (150, 138, 146), (100, 90, 98), (60, 52, 62)
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), pierre)
    # rangées de briques
    for rang, y0 in enumerate((0, 5, 10)):
        h = 5 if y0 < 10 else 6
        decal = 0 if rang % 2 == 0 else 4
        for x in range(16):
            img.putpixel((x, y0), clair)
            if y0 + h - 1 < 16:
                img.putpixel((x, y0 + h - 1), joint)
        for xb in range(decal, 16 + 8, 8):
            for y in range(y0, min(16, y0 + h)):
                if 0 <= xb < 16:
                    img.putpixel((xb, y), joint)
                if 0 <= xb + 1 < 16 and y > y0:
                    img.putpixel((xb + 1, y), clair)
        for xb in range(decal + 2, 16, 8):
            for y in range(y0 + 2, min(16, y0 + h - 1)):
                if xb + 4 < 16:
                    img.putpixel((xb + 4, y), sombre)
    # pied du mur plus sombre
    for x in range(16):
        img.putpixel((x, 15), (48, 42, 52))
    if torche:
        for y in range(8, 14):
            img.putpixel((7, y), (90, 60, 36))
            img.putpixel((8, y), (120, 80, 44))
        for (x, y) in ((6, 7), (7, 7), (8, 7), (9, 7)):
            img.putpixel((x, y), (60, 56, 64))
        flamme = [((7, 6), (250, 200, 60)), ((8, 6), (250, 220, 90)),
                  ((7, 5), (250, 150, 40)), ((8, 5), (250, 240, 160)),
                  ((8, 4), (250, 160, 40)), ((7, 4), (230, 90, 30)), ((8, 3), (240, 120, 40)),
                  ((6, 6), (230, 100, 30)), ((9, 6), (230, 100, 30))]
        for (p, c) in flamme:
            img.putpixel(p, animer("flamme", c))
        # halo sur les pierres autour
        for y in range(0, 12):
            for x in range(2, 14):
                d = ((x - 7.5) ** 2 + (y - 5) ** 2) ** 0.5
                if 3 < d < 7 and img.getpixel((x, y)) not in [c for _, c in flamme]:
                    img.putpixel((x, y), melange(img.getpixel((x, y)), (255, 190, 90),
                                                 0.25 * (1 - (d - 3) / 4)))


def interrupteur(img, allume):
    herbe(img, 77)
    for y in range(2, 14):
        for x in range(2, 14):
            img.putpixel((x, y), CONTOUR)
    for y in range(3, 13):
        for x in range(3, 13):
            img.putpixel((x, y), (150, 142, 150))
    for x in range(3, 13):
        img.putpixel((x, 3), (190, 184, 192))
        img.putpixel((x, 12), (100, 94, 104))
    c, c2 = ((250, 210, 70), (255, 245, 180)) if allume else ((90, 84, 96), (120, 112, 124))
    for y in range(5, 11):
        for x in range(5, 11):
            if (x - 7.5) ** 2 + (y - 7.5) ** 2 <= 9:
                img.putpixel((x, y), c)
    img.putpixel((6, 6), c2)
    img.putpixel((7, 6), c2)
    if allume:
        for (x, y) in ((1, 7), (14, 7), (7, 1), (8, 14)):
            img.putpixel((x, y), (255, 240, 150))


def porte(img, ouverte):
    mur_face(img)
    for y in range(1, 16):
        for x in range(2, 14):
            img.putpixel((x, y), CONTOUR)
    if ouverte:
        for y in range(2, 16):
            for x in range(3, 13):
                img.putpixel((x, y), melange((20, 16, 28), (60, 54, 70), y / 16))
    else:
        for y in range(2, 16):
            for x in range(3, 13):
                img.putpixel((x, y), (128, 82, 46) if x % 3 else (100, 62, 34))
        for x in range(3, 13):
            img.putpixel((x, 5), (70, 66, 72))
            img.putpixel((x, 12), (70, 66, 72))
        img.putpixel((10, 9), (240, 200, 80))
        img.putpixel((10, 8), (200, 160, 60))


def buisson(img):
    herbe(img, 91)
    vert, clair, sombre = (44, 120, 56), (80, 170, 80), (30, 84, 40)
    for y in range(1, 15):
        for x in range(1, 15):
            d = ((x - 7.5) ** 2 / 49 + (y - 8) ** 2 / 42)
            if d <= 1:
                img.putpixel((x, y), sombre if d > 0.75 else vert)
    for (x, y) in ((5, 4), (6, 4), (9, 5), (4, 7), (10, 8), (7, 7), (6, 10)):
        img.putpixel((x, y), clair)
    for (x, y) in ((5, 6), (10, 6), (8, 9)):
        img.putpixel((x, y), (220, 60, 60))   # baies
    for x in range(3, 13):
        img.putpixel((x, 15), (40, 96, 40))


def arene(img, variante):
    base, ligne = (46, 34, 66), (72, 52, 100)
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), base)
    for x in range(16):
        img.putpixel((x, 15), ligne)
    for y in range(16):
        img.putpixel((15, y), ligne)
    if variante:
        for (x, y) in ((5, 5), (6, 4), (7, 4), (8, 5), (8, 6), (7, 7), (6, 7), (5, 6)):
            img.putpixel((x, y), (110, 80, 150))
        img.putpixel((6, 5), (150, 120, 200))


def vide(img):
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), (8, 6, 14))


def sol_cellule(img, graine=21):
    r = random.Random(graine)
    base, sombre, clair = (70, 62, 84), (54, 48, 66), (86, 78, 100)
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), base)
    for _ in range(18):
        x, y = r.randrange(16), r.randrange(16)
        img.putpixel((x, y), sombre if r.random() < 0.6 else clair)
    for x in range(16):
        img.putpixel((x, 15), sombre)


def barriere(img, brisee=False):
    sol_cellule(img, 22)
    if brisee:
        # éclats d'énergie au sol
        for (x, y) in ((2, 12), (3, 13), (6, 11), (9, 13), (12, 12), (13, 10), (7, 14)):
            img.putpixel((x, y), (150, 110, 230))
            img.putpixel((x + 1, y), (90, 60, 160))
        for x in range(16):
            img.putpixel((x, 15), (60, 40, 90))
        return
    # barrière magique : barreaux lumineux violets + runes
    for x in range(1, 16, 3):
        for y in range(16):
            v = 0.55 + 0.45 * ((y + x) % 4) / 3
            img.putpixel((x, y), animer("barriere", (int(150 * v), int(100 * v), int(240 * v))))
        for y in range(0, 16, 2):
            img.putpixel((x - 1 if x > 0 else x, y), (90, 70, 170))
    for x in range(16):
        img.putpixel((x, 0), animer("barriere", (200, 170, 255)))
        img.putpixel((x, 7), animer("barriere", (180, 140, 255)))
        img.putpixel((x, 15), animer("barriere", (120, 90, 210)))
    for (x, y) in ((5, 3), (11, 11), (8, 4)):
        img.putpixel((x, y), animer("barriere", (255, 240, 255)))


def rune(img):
    sol(img, 31)
    c1, c2 = animer("rune", (120, 220, 230)), animer("rune", (60, 150, 180))
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if 6.0 <= d <= 7.2:
                img.putpixel((x, y), c1)
            elif 3.2 <= d <= 3.9:
                img.putpixel((x, y), c2)
    for (x, y) in ((7, 1), (8, 1), (1, 7), (1, 8), (14, 7), (14, 8), (7, 14), (8, 14),
                   (7, 7), (8, 8), (7, 8), (8, 7)):
        img.putpixel((x, y), animer("rune", (220, 255, 255)))


def pilier(img, sur_herbe):
    if sur_herbe:
        herbe(img, 41)
    else:
        sol(img, 42)
    pierre, clair, sombre = (150, 144, 160), (190, 186, 200), (100, 94, 112)
    for y in range(1, 16):
        for x in range(4, 12):
            img.putpixel((x, y), pierre)
        img.putpixel((4, y), clair)
        img.putpixel((5, y), clair)
        img.putpixel((11, y), sombre)
        img.putpixel((3, y), CONTOUR)
        img.putpixel((12, y), CONTOUR)
    for x in range(2, 14):
        img.putpixel((x, 0), CONTOUR)
        img.putpixel((x, 1), clair)
        img.putpixel((x, 2), sombre)
        img.putpixel((x, 14), sombre)
        img.putpixel((x, 15), CONTOUR)
    for y in (6, 10):
        for x in range(5, 11):
            img.putpixel((x, y), sombre)


def tapis(img):
    rouge, fonce, or_ = (150, 34, 48), (110, 20, 34), (220, 180, 80)
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), rouge)
    for y in range(16):
        img.putpixel((0, y), (60, 56, 64))
        img.putpixel((1, y), or_)
        img.putpixel((14, y), or_)
        img.putpixel((15, y), (60, 56, 64))
        img.putpixel((2, y), fonce)
        img.putpixel((13, y), fonce)
    for (x, y) in ((7, 3), (8, 3), (6, 4), (9, 4), (7, 5), (8, 5), (7, 11), (8, 11),
                   (6, 12), (9, 12), (7, 13), (8, 13)):
        img.putpixel((x, y), or_)


def coffre(img, ouvert):
    sol(img, 51)
    bois, fonce, metal, or_ = (150, 92, 44), (100, 58, 28), (110, 110, 124), (236, 196, 80)
    for y in range(5, 15):
        for x in range(2, 14):
            img.putpixel((x, y), CONTOUR)
    for y in range(6, 14):
        for x in range(3, 13):
            img.putpixel((x, y), bois if y > 8 else fonce)
    for y in range(6, 14):
        img.putpixel((7, y), metal)
        img.putpixel((8, y), metal)
    if ouvert:
        for y in range(2, 6):
            for x in range(2, 14):
                img.putpixel((x, y), CONTOUR if y == 2 or x in (2, 13) else fonce)
        for x in range(3, 13):
            img.putpixel((x, 7), (30, 20, 16))
            img.putpixel((x, 8), (30, 20, 16))
    else:
        for x in range(3, 13):
            img.putpixel((x, 8), metal)
        img.putpixel((7, 9), or_)
        img.putpixel((8, 9), or_)
        img.putpixel((7, 10), (180, 140, 40))


def cristal(img):
    sol(img, 52)
    for y in range(12, 16):
        for x in range(3, 13):
            img.putpixel((x, y), (90, 84, 100) if y > 12 else CONTOUR)
    forme = [(7, 1), (8, 1), (6, 2), (9, 2), (5, 4), (10, 4), (5, 7), (10, 7), (6, 10),
             (9, 10), (7, 11), (8, 11)]
    for y in range(1, 12):
        demi = [0, 1, 2, 2, 3, 3, 3, 3, 2, 2, 1, 1][y]
        for x in range(8 - demi - 1, 8 + demi + 1):
            img.putpixel((x, y), animer("cristal", melange((120, 220, 250), (40, 120, 220), y / 11)))
    for (x, y) in forme:
        img.putpixel((x, y), (20, 60, 120))
    for (x, y) in ((7, 3), (6, 5), (6, 6), (7, 4)):
        img.putpixel((x, y), animer("cristal", (240, 255, 255)))


def plaque(img):
    mur_face(img)
    for y in range(3, 12):
        for x in range(3, 13):
            img.putpixel((x, y), CONTOUR if y in (3, 11) or x in (3, 12) else (186, 150, 80))
    for y in (5, 7, 9):
        for x in range(5, 11):
            if (x + y) % 3:
                img.putpixel((x, y), (110, 80, 40))


def etagere(img):
    sol(img, 53)
    for y in range(0, 16):
        for x in range(1, 15):
            img.putpixel((x, y), CONTOUR if x in (1, 14) or y in (0, 15) else (110, 70, 36))
    couleurs = [(170, 50, 50), (60, 90, 170), (60, 140, 80), (200, 170, 70), (120, 60, 140)]
    for rang, y0 in enumerate((2, 7, 12)):
        for x in range(2, 14):
            img.putpixel((x, y0 + 3 if y0 < 12 else 14), (80, 48, 24))
        for i, x in enumerate(range(2, 14)):
            c = couleurs[(i + rang * 2) % 5]
            for y in range(y0, min(y0 + 3, 14)):
                if (x + rang) % 4 != 3:
                    img.putpixel((x, y), c)


def caisse(img):
    sol(img, 54)
    for y in range(2, 15):
        for x in range(2, 14):
            img.putpixel((x, y), CONTOUR if x in (2, 13) or y in (2, 14) else (170, 120, 60))
    for i in range(3, 13):
        img.putpixel((i, i + 1 if i + 1 < 14 else 13), (120, 80, 40))
        img.putpixel((i, 3), (200, 150, 90))
        img.putpixel((i, 13), (120, 80, 40))


def statue(img):
    sol(img, 55)
    pierre, clair, sombre = (160, 156, 170), (200, 198, 210), (110, 106, 122)
    for y in range(11, 16):
        for x in range(3, 13):
            img.putpixel((x, y), CONTOUR if y in (11, 15) or x in (3, 12) else sombre)
    for y in range(1, 11):
        for x in range(5, 11):
            img.putpixel((x, y), pierre)
    for y in range(1, 4):
        for x in range(6, 10):
            img.putpixel((x, y), clair)
    for (x, y) in ((4, 4), (11, 4), (3, 3), (12, 3), (2, 2), (13, 2)):   # ailes
        img.putpixel((x, y), clair)
    for y in range(4, 11):
        img.putpixel((5, y), clair)
        img.putpixel((10, y), sombre)


def horloge(img):
    mur_face(img)
    for y in range(1, 15):
        for x in range(1, 15):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d <= 6.6:
                img.putpixel((x, y), CONTOUR if d > 5.8 else (240, 232, 200))
    for y in range(4, 8):
        img.putpixel((8, y), CONTOUR)       # aiguille des minutes (vers 12)
    for x in range(5, 8):
        img.putpixel((x, 8), (160, 30, 30))  # aiguille des heures (vers 6... en dessous)
    for (x, y) in ((8, 8), (7, 9), (7, 10), (7, 11)):
        img.putpixel((x, y), (160, 30, 30))
    for (x, y) in ((8, 2), (13, 8), (8, 13), (2, 8)):
        img.putpixel((x, y), (60, 50, 40))


def porte_code(img):
    porte(img, False)
    for y in range(6, 11):
        for x in range(4, 8):
            img.putpixel((x, y), CONTOUR if x in (4, 7) or y in (6, 10) else (60, 200, 120))
    img.putpixel((5, 8), (200, 255, 220))


def porte_scellee(img):
    mur_face(img)
    for y in range(1, 16):
        for x in range(2, 14):
            img.putpixel((x, y), CONTOUR)
    for y in range(2, 16):
        for x in range(3, 13):
            img.putpixel((x, y), (70, 56, 96))
    for y in range(3, 14):
        for x in range(3, 13):
            d = ((x - 7.5) ** 2 + (y - 8) ** 2) ** 0.5
            if 2.5 <= d <= 3.6:
                img.putpixel((x, y), (240, 200, 90))
    for (x, y) in ((7, 5), (8, 5), (7, 11), (8, 11), (4, 8), (11, 8)):
        img.putpixel((x, y), (250, 230, 150))
    img.putpixel((8, 7), (250, 230, 150))
    img.putpixel((8, 8), (250, 230, 150))
    img.putpixel((7, 8), (250, 230, 150))


def main():
    tuiles = []
    for nom in NOMS:
        img = nouvelle()
        if nom == "HERBE_1": herbe(img, 1)
        elif nom == "HERBE_2": herbe(img, 2)
        elif nom == "HERBE_3": herbe(img, 3)
        elif nom == "HERBE_FLEURS": herbe(img, 4, fleurs=True)
        elif nom == "HERBE_OMBRE": herbe(img, 5); ombre_haut(img)
        elif nom == "MUR_DESSUS": mur_dessus(img)
        elif nom == "MUR_FACE": mur_face(img)
        elif nom == "MUR_TORCHE": mur_face(img, torche=True)
        elif nom == "SOL_1": sol(img, 11)
        elif nom == "SOL_2": sol(img, 12)
        elif nom == "SOL_FISSURE": sol(img, 13, fissure=True)
        elif nom == "SOL_OMBRE": sol(img, 14); ombre_haut(img)
        elif nom == "INTER_OFF": interrupteur(img, False)
        elif nom == "INTER_ON": interrupteur(img, True)
        elif nom == "PORTE_FERMEE": porte(img, False)
        elif nom == "PORTE_OUVERTE": porte(img, True)
        elif nom == "BUISSON": buisson(img)
        elif nom == "ARENE_1": arene(img, 0)
        elif nom == "ARENE_2": arene(img, 1)
        elif nom == "VIDE": vide(img)
        elif nom == "BARRIERE": barriere(img)
        elif nom == "BARRIERE_BRISEE": barriere(img, brisee=True)
        elif nom == "SOL_CELLULE": sol_cellule(img)
        elif nom == "RUNE": rune(img)
        elif nom == "PILIER_HERBE": pilier(img, True)
        elif nom == "PILIER_SOL": pilier(img, False)
        elif nom == "TAPIS": tapis(img)
        elif nom == "COFFRE": coffre(img, False)
        elif nom == "COFFRE_OUVERT": coffre(img, True)
        elif nom == "CRISTAL": cristal(img)
        elif nom == "PLAQUE": plaque(img)
        elif nom == "ETAGERE": etagere(img)
        elif nom == "CAISSE": caisse(img)
        elif nom == "STATUE": statue(img)
        elif nom == "HORLOGE": horloge(img)
        elif nom == "PORTE_CODE": porte_code(img)
        elif nom == "PORTE_SCELLEE": porte_scellee(img)
        tuiles.append(img)
    bande = Image.new("RGB", (16 * len(tuiles), 16))
    for i, t in enumerate(tuiles):
        bande.paste(t, (i * 16, 0))
    bande.save(os.path.join(RACINE, "graphismes", "decors.png"))
    with open(os.path.join(RACINE, "graphismes", "decors.txt"), "w") as f:
        f.write("\n".join("T_" + n for n in NOMS) + "\n")
    with open(os.path.join(RACINE, "graphismes", "decors_anim.txt"), "w") as f:
        for g, cs in ANIM.items():
            for c in sorted(cs):
                f.write("%s %d,%d,%d\n" % (g, c[0], c[1], c[2]))
    print("décors générés :", len(tuiles), "tuiles")


if __name__ == "__main__":
    main()

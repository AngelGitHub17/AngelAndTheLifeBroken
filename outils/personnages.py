#!/usr/bin/env python3
"""PROPOSITION de sprites de personnages en 24 x 48, d'après les fiches de DidiKaria.

Produit :
  graphismes/personnages48.png          bande de sprites 24x48 (taille réelle)
  conception/planche_personnages.png    planche agrandie avec les noms, pour validation

Échelle : 48 px = 2,15 m (Xavier), soit environ 4,5 cm par pixel.
Les éléments absents des fiches (uniforme, tenue de Seth, taille des élèves)
sont des PROPOSITIONS, signalées sur la planche.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))

L, H = 24, 48
CONTOUR = (24, 20, 30)
PEAU_CLAIRE = (246, 214, 190)
PEAU_CLAIRE_OMBRE = (222, 180, 156)
PEAU_TRES_PALE = (238, 234, 238)
PEAU_TRES_PALE_OMBRE = (206, 200, 212)
PEAU_HALEE = (214, 160, 120)
PEAU_HALEE_OMBRE = (180, 128, 92)
BLANC = (242, 242, 246)
OR = (228, 186, 64)
ARGENT = (200, 204, 216)
NOIR = (38, 36, 44)

# Uniforme de l'école (PROPOSITION)
U_VESTE = (36, 48, 96)
U_VESTE_OMBRE = (26, 34, 70)
U_CHEMISE = (236, 236, 242)
U_PANTALON = (72, 72, 84)

TETE = 13  # hauteur de la tête en pixels


def assombrir(c, k=0.75):
    return tuple(int(v * k) for v in c)


def eclaircir(c, k=0.35):
    return tuple(int(v + (255 - v) * k) for v in c)


class Toile:
    def __init__(self):
        self.img = Image.new("RGBA", (L, H), (0, 0, 0, 0))
        self.dy = 0   # décalage vertical (animation : respiration, rebond, jambes)

    def px(self, x, y, c):
        y += self.dy
        if 0 <= x < L and 0 <= y < H and c is not None:
            self.img.putpixel((x, y), tuple(c) + (255,))

    def efface(self, x, y):
        y += self.dy
        if 0 <= x < L and 0 <= y < H:
            self.img.putpixel((x, y), (0, 0, 0, 0))

    def ombre_boite(self, x0, y0, x1, y1, c):
        """Volume d'un bloc déjà dessiné : bord gauche éclairé, droite et bas dans l'ombre."""
        if x1 - x0 < 3 or y1 - y0 < 3:
            return
        self.rect(x0 + 1, y0 + 1, x0 + 1, y1 - 1, eclaircir(c, 0.22))
        self.rect(x1 - 1, y0 + 1, x1 - 1, y1 - 1, assombrir(c, 0.78))
        self.rect(x0 + 1, y1 - 1, x1 - 1, y1 - 1, assombrir(c, 0.78))

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def boite(self, x0, y0, x1, y1, c):
        """Rectangle plein avec contour."""
        self.rect(x0, y0, x1, y1, CONTOUR)
        if x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, c)


def personnage(p, pose=None):
    """Vue de face. pose : corps (décalage du haut du corps), jg / jd (jambe gauche /
    droite levée), bg / bd (bras gauche / droit), yeux_fermes."""
    pose = pose or {}
    corps_dy = pose.get("corps", 0)
    t = Toile()
    t.dy = corps_dy
    h = p["taille_px"]
    haut = H - h                     # première ligne de la tête
    tete_bas = haut + TETE - 1
    pieds = H - 1
    corps = h - TETE
    torse_haut = tete_bas + 1
    torse_bas = torse_haut + corps * 48 // 100
    large = p.get("carrure", 0)
    ex0, ex1 = 7 - large, 16 + large  # épaules / torse

    peau, peau_o = p["peau"], p.get("peau_ombre", assombrir(p["peau"], 0.88))
    cheveux = p["cheveux"]
    reflet = p.get("reflet", eclaircir(cheveux))
    ombre_ch = assombrir(cheveux)
    haut_c = p["haut"]
    pantalon = p["pantalon"]

    # ---------------- queue (derrière) ----------------
    if p.get("queue"):
        q = p["queue"]
        chemin = [(16, torse_bas), (17, torse_bas + 1), (18, torse_bas + 2),
                  (19, torse_bas + 3), (20, torse_bas + 4), (20, torse_bas + 5),
                  (20, torse_bas + 6), (21, torse_bas + 7)]
        for (x, y) in chemin:
            t.px(x, y, q)
            t.px(x + 1, y, CONTOUR)
        fx, fy = 21, torse_bas + 8
        for (x, y) in ((fx, fy), (fx - 1, fy + 1), (fx, fy + 1), (fx + 1, fy + 1),
                       (fx - 2, fy + 2), (fx + 2, fy + 2), (fx, fy + 2)):
            t.px(x, y, q)

    # ---------------- jambes (indépendantes du haut du corps) ----------------
    jambe_bas = pieds - 2
    chauss = p.get("chaussures", NOIR)
    for (x0, x1, sx0, sx1, lever) in ((8, 11, 7, 11, pose.get("jg", 0)),
                                       (12, 15, 12, 16, pose.get("jd", 0))):
        t.dy = -lever
        t.boite(x0, torse_bas - 1, x1, jambe_bas, pantalon)
        t.rect(x0 + 1, torse_bas, x0 + 1, jambe_bas - 1, eclaircir(pantalon, 0.15))
        t.rect(x1 - 1, torse_bas, x1 - 1, jambe_bas - 1, assombrir(pantalon, 0.8))
        t.rect(x0 + 1, jambe_bas - 2, x1 - 1, jambe_bas - 1, assombrir(pantalon, 0.88))  # pli
        t.boite(sx0, pieds - 2, sx1, pieds, chauss)
        t.px(sx0 + 1, pieds - 1, eclaircir(chauss, 0.4))                             # reflet
    t.dy = corps_dy

    # ---------------- torse ----------------
    t.boite(ex0, torse_haut, ex1, torse_bas, haut_c)
    t.ombre_boite(ex0, torse_haut, ex1, torse_bas, haut_c)
    t.px(ex0 + 2, torse_haut + 3, assombrir(haut_c, 0.85))     # plis du tissu
    t.px(ex1 - 3, torse_haut + 5, assombrir(haut_c, 0.85))
    if p.get("chemise"):
        # col en V
        for i in range(4):
            t.px(11 - i // 2, torse_haut + 1 + i, p["chemise"])
            t.px(12 + i // 2, torse_haut + 1 + i, p["chemise"])
        t.rect(11, torse_haut + 1, 12, torse_haut + 5, p["chemise"])
    if p.get("cravate"):
        t.rect(11, torse_haut + 2, 12, torse_haut + 7, p["cravate"])
        t.px(11, torse_haut + 8, p["cravate"])
        t.px(12, torse_haut + 8, assombrir(p["cravate"]))
    if p.get("lisere"):
        for y in range(torse_haut + 1, torse_bas):
            t.px(9, y, p["lisere"])
            t.px(14, y, p["lisere"])
    if p.get("ceinture"):
        t.rect(ex0 + 1, torse_bas - 2, ex1 - 1, torse_bas - 2, p["ceinture"])
        t.rect(11, torse_bas - 2, 12, torse_bas - 2, p.get("boucle", OR))      # boucle

    # ---------------- long manteau ----------------
    if p.get("manteau"):
        m = p["manteau"]
        bas_m = pieds - 4
        t.boite(ex0, torse_haut, ex1, bas_m, m)
        # pans qui s'évasent
        t.rect(ex0 - 1, torse_bas, ex0 - 1, bas_m, CONTOUR)
        t.rect(ex0, torse_bas, ex0, bas_m - 1, m)
        t.rect(ex1 + 1, torse_bas, ex1 + 1, bas_m, CONTOUR)
        t.rect(ex1, torse_bas, ex1, bas_m - 1, m)
        # ouverture
        t.rect(11, torse_haut + 1, 12, torse_bas - 1, p.get("chemise", haut_c))
        t.rect(10, torse_bas, 13, bas_m, pantalon)
        t.rect(10, torse_bas, 10, bas_m, CONTOUR)
        t.rect(13, torse_bas, 13, bas_m, CONTOUR)
        t.rect(ex0 + 1, torse_haut + 1, ex0 + 1, bas_m - 1, eclaircir(m, 0.2))
        t.rect(ex1 - 1, torse_haut + 1, ex1 - 1, bas_m - 1, assombrir(m, 0.8))
        t.rect(ex0 + 2, torse_bas + 2, ex0 + 2, bas_m - 2, assombrir(m, 0.88))  # plis
        t.rect(ex1 - 2, torse_bas + 3, ex1 - 2, bas_m - 2, assombrir(m, 0.88))
        if p.get("doublure"):
            t.rect(10, torse_bas + 1, 10, bas_m - 1, p["doublure"])
            t.rect(13, torse_bas + 1, 13, bas_m - 1, p["doublure"])
        if p.get("manteau_bord"):
            b = p["manteau_bord"]
            for y in range(torse_haut + 1, bas_m):
                t.px(9 if y < torse_bas else 9, y, b)
                t.px(14, y, b)
            t.rect(ex0, bas_m - 1, 9, bas_m - 1, b)
            t.rect(14, bas_m - 1, ex1, bas_m - 1, b)
        if p.get("boutons"):
            for y in range(torse_haut + 3, torse_bas, 3):
                t.px(9, y, p["boutons"])
                t.px(14, y, p["boutons"])
        if p.get("col_haut"):
            t.boite(ex0 + 1, torse_haut - 2, ex0 + 3, torse_haut + 2, m)
            t.boite(ex1 - 3, torse_haut - 2, ex1 - 1, torse_haut + 2, m)
            t.px(ex0 + 2, torse_haut - 1, eclaircir(m, 0.25))

    # ---------------- veste ouverte (Elior) ----------------
    if p.get("veste_ouverte"):
        v = p["veste_ouverte"]
        t.rect(ex0 + 1, torse_haut + 1, 10, torse_bas - 1, v)
        t.rect(13, torse_haut + 1, ex1 - 1, torse_bas - 1, v)
        t.rect(10, torse_haut + 1, 10, torse_bas - 1, CONTOUR)
        t.rect(13, torse_haut + 1, 13, torse_bas - 1, CONTOUR)

    # ---------------- bras (balancement pendant la marche) ----------------
    manche = p.get("manches", p.get("manteau", p.get("veste_ouverte", haut_c)))
    bras_bas = torse_bas + 1
    for (x0, x1, decal, cote) in ((ex0 - 3, ex0, pose.get("bg", 0), 0),
                                  (ex1, ex1 + 3, pose.get("bd", 0), 1)):
        t.dy = corps_dy + decal
        t.boite(x0, torse_haut + 1, x1, bras_bas, manche)
        if cote == 0:
            t.rect(x0 + 1, torse_haut + 2, x0 + 1, bras_bas - 1, eclaircir(manche, 0.2))
        else:
            t.rect(x1 - 1, torse_haut + 2, x1 - 1, bras_bas - 1, assombrir(manche, 0.78))
        t.rect(x0 + 1, bras_bas - 2, x1 - 1, bras_bas - 2, assombrir(manche, 0.85))   # poignet
        xm = x0 + 1
        t.rect(xm, bras_bas - 1, xm + 1, bras_bas + 1, peau)
        t.px(xm + (1 - cote), bras_bas + 1, peau_o)
        t.px(xm, bras_bas + 2, CONTOUR)
        t.px(xm + 1, bras_bas + 2, CONTOUR)
        if p.get("bagues"):
            t.px(xm + cote, bras_bas, p["bagues"])
        if p.get("livre") and cote == 1:
            bx = ex1 + 1
            t.boite(bx - 1, bras_bas - 4, bx + 4, bras_bas + 1, BLANC)
            t.rect(bx, bras_bas - 3, bx + 3, bras_bas - 3, OR)
            t.px(bx + 1, bras_bas - 1, OR)
            t.rect(bx + 3, bras_bas - 2, bx + 3, bras_bas, (200, 196, 210))    # tranche
    t.dy = corps_dy

    # ---------------- pendentif ----------------
    if p.get("pendentif"):
        t.px(10, torse_haut + 1, ARGENT)
        t.px(13, torse_haut + 1, ARGENT)
        t.px(11, torse_haut + 2, ARGENT)
        t.px(12, torse_haut + 2, ARGENT)
        t.rect(11, torse_haut + 3, 12, torse_haut + 4, p["pendentif"])
        t.px(11, torse_haut + 3, eclaircir(p["pendentif"], 0.6))

    # ---------------- cheveux longs (derrière / sur les côtés) ----------------
    style = p.get("style", "court")
    longueur = p.get("longueur", "court")
    fin_long = None
    if longueur in ("epaules", "long", "tres_long"):
        fin_long = {"epaules": torse_haut + 3, "long": torse_bas - 1,
                    "tres_long": pieds - 7}[longueur]
        for (x0, x1) in ((3, 6), (17, 20)):
            t.boite(x0, haut + 4, x1, fin_long, cheveux)
            t.rect(x0 + 1, haut + 6, x0 + 1, fin_long - 1, ombre_ch)
        for y in range(haut + 7, fin_long - 1, 4):
            t.px(5, y, reflet)
            t.px(19, y + 2, reflet)
        if p.get("ondule"):
            for y in range(haut + 9, fin_long, 3):
                t.px(2, y, CONTOUR)
                t.px(21, y + 1, CONTOUR)
                t.px(3, y, cheveux)
                t.px(20, y + 1, cheveux)
        if p.get("meche"):
            for y in range(haut + 8, fin_long - 1, 5):
                t.px(4, y, p["meche"])
                t.px(18, y + 2, p["meche"])

    # ---------------- tête (arrondie) ----------------
    t.boite(6, haut + 1, 17, tete_bas, peau)
    for (x, y) in ((6, haut + 1), (17, haut + 1), (6, tete_bas), (17, tete_bas)):
        t.efface(x, y)
    t.px(7, tete_bas - 1, CONTOUR); t.px(16, tete_bas - 1, CONTOUR)
    t.rect(8, tete_bas - 1, 15, tete_bas - 1, peau_o)       # ombre du menton
    t.rect(7, tete_bas - 3, 7, tete_bas - 2, peau_o)        # joues
    t.rect(16, tete_bas - 3, 16, tete_bas - 2, peau_o)
    t.rect(11, tete_bas, 12, tete_bas + 1, peau_o)          # cou

    oy = haut + 6
    yeux = p["yeux"]
    t.rect(8, oy - 2, 15, oy - 2, peau_o)                     # ombre de la frange
    if p.get("joues"):
        t.px(8, oy + 4, p["joues"]); t.px(15, oy + 4, p["joues"])
    for ex in (8, 14):
        if pose.get("yeux_fermes"):
            t.rect(ex, oy + 1, ex + 1, oy + 1, CONTOUR)       # paupière baissée
            t.rect(ex, oy + 2, ex + 1, oy + 2, peau_o)
        else:
            t.rect(ex, oy, ex + 1, oy + 2, yeux)
            t.px(ex, oy, eclaircir(yeux, 0.65))              # reflet
            t.px(ex + 1, oy + 2, assombrir(yeux, 0.6))       # pupille
            t.rect(ex - 1 if ex == 8 else ex, oy - 1, ex + 1 if ex == 8 else ex + 2,
                   oy - 1, CONTOUR)                          # paupière
            if p.get("cils"):
                t.px(ex - 1 if ex == 8 else ex + 2, oy, CONTOUR)
    t.px(11, oy + 3, peau_o)                                  # nez
    if p.get("lunettes"):
        mont = p.get("monture", (150, 140, 162))
        for (x0, x1) in ((7, 10), (13, 16)):
            t.rect(x0, oy - 2, x1, oy - 2, mont)
            t.rect(x0, oy + 3, x1, oy + 3, mont)
            t.rect(x0, oy - 1, x0, oy + 2, mont)
            t.rect(x1, oy - 1, x1, oy + 2, mont)
        t.rect(11, oy, 12, oy, mont)                          # pont
        if not pose.get("yeux_fermes"):
            t.px(10, oy + 2, (235, 240, 255)); t.px(16, oy + 2, (235, 240, 255))   # reflets
    if p.get("sourire_inquietant"):
        t.rect(10, oy + 5, 13, oy + 5, CONTOUR)
        t.px(9, oy + 4, CONTOUR); t.px(14, oy + 4, CONTOUR)
    elif p.get("sourire"):
        t.px(10, oy + 4, CONTOUR); t.px(13, oy + 4, CONTOUR)
        t.rect(11, oy + 5, 12, oy + 5, CONTOUR)
    else:
        t.rect(11, oy + 5, 12, oy + 5, assombrir(peau, 0.7))
    if p.get("boucles"):
        t.rect(5, oy + 3, 5, oy + 4, p["boucles"])
        t.rect(18, oy + 3, 18, oy + 4, p["boucles"])

    # ---------------- cheveux (dessus) ----------------
    t.rect(7, haut - 1, 16, haut - 1, CONTOUR)
    t.rect(5, haut, 18, haut + 5, CONTOUR)
    t.rect(7, haut, 16, haut + 4, cheveux)
    t.rect(6, haut + 2, 17, haut + 4, cheveux)
    t.rect(8, haut + 1, 11, haut + 1, reflet)
    t.px(7, haut + 2, reflet)
    t.px(12, haut + 2, reflet); t.px(13, haut + 2, reflet)
    for x in (9, 13, 16):
        t.px(x, haut + 4, ombre_ch)                           # mèches
    t.px(6, haut + 4, ombre_ch)
    # frange
    for x in (6, 7, 9, 10, 13, 14, 16, 17):
        t.px(x, haut + 5, cheveux)
    t.rect(6, haut + 5, 6, haut + 9, cheveux)
    t.rect(17, haut + 5, 17, haut + 9, cheveux)
    t.rect(5, haut + 5, 5, haut + 9, CONTOUR)
    t.rect(18, haut + 5, 18, haut + 9, CONTOUR)
    for x in (8, 11, 12, 15):
        t.px(x, haut + 5, peau)
    t.px(11, haut + 4, CONTOUR)

    if style == "decoiffe":
        for (x, y) in ((6, haut - 1), (9, haut - 2), (13, haut - 2), (17, haut - 1),
                       (15, haut - 1), (4, haut + 2), (19, haut + 2), (4, haut + 5)):
            t.px(x, y, cheveux)
            t.px(x, y - 1, CONTOUR)
    elif style == "pointes":
        for x in (7, 10, 13, 16):
            t.px(x, haut - 2, cheveux); t.px(x, haut - 1, cheveux)
            t.px(x, haut - 3, CONTOUR)
            t.px(x - 1, haut - 2, CONTOUR); t.px(x + 1, haut - 2, CONTOUR)
        t.px(4, haut + 3, cheveux); t.px(19, haut + 3, cheveux)
    elif style == "soigne":
        t.rect(12, haut + 1, 16, haut + 1, reflet)
        t.rect(12, haut + 5, 16, haut + 5, cheveux)       # raie sur le côté
        t.px(11, haut + 4, cheveux)
    elif style == "attache":
        t.boite(18, haut + 3, 21, haut + 14, cheveux)
        t.px(19, haut + 6, reflet); t.px(20, haut + 10, reflet)
        t.rect(18, haut + 4, 21, haut + 4, OR)

    if p.get("meche"):
        t.rect(12, haut, 15, haut + 3, p["meche"])
        t.px(14, haut + 5, p["meche"])
        t.px(13, haut + 4, eclaircir(p["meche"], 0.3))

    # ---------------- cornes de bélier ----------------
    if p.get("cornes_belier"):
        c, co = p["cornes_belier"], assombrir(p["cornes_belier"])
        spirale = [(4, haut), (3, haut + 1), (2, haut + 2), (2, haut + 3),
                   (3, haut + 4), (4, haut + 4), (4, haut + 3), (3, haut + 2)]
        for i, (x, y) in enumerate(spirale):
            t.px(x, y, c if i % 2 == 0 else co)
            t.px(23 - x, y, c if i % 2 == 0 else co)
        t.px(5, haut, c); t.px(18, haut, c)

    t.dy = 0
    return t.img


# ===========================================================================
# Vues de dos, de profil, et images de marche
# ===========================================================================
def geometrie(p):
    h = p["taille_px"]
    haut = H - h
    tete_bas = haut + TETE - 1
    pieds = H - 1
    corps = h - TETE
    torse_haut = tete_bas + 1
    torse_bas = torse_haut + corps * 48 // 100
    longueur = p.get("longueur", "court")
    fin_long = {"epaules": torse_haut + 3, "long": torse_bas - 1,
                "tres_long": pieds - 7}.get(longueur)
    return dict(haut=haut, tete_bas=tete_bas, pieds=pieds, torse_haut=torse_haut,
                torse_bas=torse_bas, fin_long=fin_long, large=p.get("carrure", 0))


def personnage_dos(p, pose=None):
    pose = dict(pose or {})
    pose.pop("yeux_fermes", None)       # de dos, on ne voit pas les yeux
    g = geometrie(p)
    q = dict(p)
    for k in ("chemise", "cravate", "lisere", "pendentif", "lunettes", "sourire",
              "sourire_inquietant", "livre", "manteau_bord", "boutons", "doublure",
              "joues", "cils", "boucle"):
        q.pop(k, None)
    if q.get("veste_ouverte"):
        q["haut"] = q.pop("veste_ouverte")
    t = Toile()
    t.img = personnage(q, pose)
    t.dy = pose.get("corps", 0)
    cheveux = p["cheveux"]
    reflet = p.get("reflet", eclaircir(cheveux))
    haut, tb = g["haut"], g["tete_bas"]
    # arrière de la tête couvert de cheveux
    t.rect(6, haut + 1, 17, tb - 1, cheveux)
    t.rect(5, haut + 5, 5, tb - 2, CONTOUR)
    t.rect(18, haut + 5, 18, tb - 2, CONTOUR)
    t.rect(8, haut + 2, 10, haut + 2, reflet)
    t.px(14, haut + 6, reflet)
    for (x, y) in ((9, haut + 5), (12, haut + 7), (15, haut + 4), (7, haut + 8)):
        t.px(x, y, assombrir(cheveux))                       # mèches
    t.rect(7, tb - 1, 16, tb - 1, CONTOUR)
    t.rect(10, tb, 13, tb, p.get("peau_ombre", p["peau"]))  # nuque
    # manteau fermé dans le dos, avec une couture centrale
    if p.get("manteau"):
        m = p["manteau"]
        bas_m = g["pieds"] - 4
        t.rect(10, g["torse_haut"] + 1, 13, bas_m - 1, m)
        t.rect(11, g["torse_bas"] - 2, 12, bas_m - 1, assombrir(m, 0.8))
        if p.get("manteau_bord"):
            t.rect(7 - g["large"], bas_m - 1, 16 + g["large"], bas_m - 1,
                   p["manteau_bord"])
    # cheveux longs qui tombent dans le dos
    if g["fin_long"]:
        f = g["fin_long"]
        t.rect(5, tb - 1, 18, f + 1, CONTOUR)
        t.rect(6, tb - 1, 17, f, cheveux)
        for y in range(tb + 1, f, 3):
            t.px(9, y, assombrir(cheveux))
            t.px(14, y + 1, assombrir(cheveux))
            t.px(12, y + 2, reflet)
        if p.get("meche"):
            for y in range(tb + 1, f, 5):
                t.px(8, y, p["meche"])
                t.px(15, y + 2, p["meche"])
    if p.get("style") == "attache":
        t.boite(10, haut + 4, 13, haut + 18, cheveux)
        t.rect(10, haut + 5, 13, haut + 5, OR)
        t.px(11, haut + 9, reflet)
        t.px(12, haut + 13, reflet)
    if p.get("cornes_belier"):
        c = p["cornes_belier"]
        for (x, y) in ((4, haut), (3, haut + 1), (2, haut + 2), (2, haut + 3),
                       (3, haut + 4), (4, haut + 4)):
            t.px(x, y, c)
            t.px(23 - x, y, c)
    if p.get("queue"):  # la queue part du bas du dos, au centre
        q_ = p["queue"]
        y0 = g["torse_bas"]
        for i in range(8):
            t.px(12 + i // 3, y0 + i, q_)
        fx, fy = 14, y0 + 8
        for (x, y) in ((fx, fy), (fx - 1, fy + 1), (fx, fy + 1), (fx + 1, fy + 1),
                       (fx - 2, fy + 2), (fx + 2, fy + 2), (fx, fy + 2)):
            t.px(x, y, q_)
    t.dy = 0
    return t.img


def personnage_profil(p, pose=None):
    """Vue de profil, tournée vers la droite. pose : jambes (0 serrées, 1 et 2
    écartées, 3 et 4 serrées avec une jambe levée), bras (décalage), corps,
    cheveux (balancement), yeux_fermes."""
    pose = pose or {}
    pas = pose.get("jambes", 0)
    corps_dy = pose.get("corps", 0)
    g = geometrie(p)
    t = Toile()
    t.dy = corps_dy
    haut, tb, pieds = g["haut"], g["tete_bas"], g["pieds"]
    th, tbs = g["torse_haut"], g["torse_bas"]
    large = g["large"]
    x0, x1 = 8 - large, 15 + large
    peau = p["peau"]
    peau_o = p.get("peau_ombre", assombrir(peau, 0.88))
    cheveux = p["cheveux"]
    reflet = p.get("reflet", eclaircir(cheveux))
    pantalon = p["pantalon"]
    chauss = p.get("chaussures", NOIR)
    haut_c = p.get("veste_ouverte", p["haut"])
    manche = p.get("manches", p.get("manteau", haut_c))

    # cheveux longs / queue de cheval dans le dos (ils flottent en marchant)
    cdx = pose.get("cheveux", 0)
    if g["fin_long"]:
        t.boite(4 + cdx, haut + 3, 9, g["fin_long"], cheveux)
        t.rect(5 + cdx, haut + 5, 5 + cdx, g["fin_long"] - 1, assombrir(cheveux))
        for y in range(haut + 6, g["fin_long"] - 1, 4):
            t.px(7, y, reflet)
        if p.get("ondule"):
            for y in range(haut + 8, g["fin_long"], 3):
                t.px(3, y, CONTOUR)
        if p.get("meche"):
            for y in range(haut + 8, g["fin_long"] - 1, 5):
                t.px(6, y, p["meche"])
    if p.get("style") == "attache":
        t.boite(3 + cdx, haut + 4, 7, haut + 15, cheveux)
        t.rect(4 + cdx, haut + 5, 7, haut + 5, OR)
        t.px(5, haut + 9, reflet)
    if p.get("queue"):
        q = p["queue"]
        for i in range(8):
            t.px(7 - i // 2 + (cdx if i > 4 else 0), tbs + i, q)
        fx, fy = 3, tbs + 8
        for (x, y) in ((fx, fy), (fx - 1, fy + 1), (fx, fy + 1), (fx + 1, fy + 1),
                       (fx - 2, fy + 2), (fx + 2, fy + 2), (fx, fy + 2)):
            t.px(x, y, q)

    # jambes (celle de derrière plus sombre) — indépendantes du haut du corps
    def jambe(xa, couleur, chaussure_x, lever=0):
        t.dy = -lever
        t.boite(xa, tbs - 1, xa + 3, pieds - 2, couleur)
        t.rect(xa + 2, tbs, xa + 2, pieds - 3, assombrir(couleur, 0.82))
        t.boite(chaussure_x, pieds - 2, chaussure_x + 4, pieds, chauss)
        t.px(chaussure_x + 3, pieds - 1, eclaircir(chauss, 0.4))
    pant_o = assombrir(pantalon, 0.8)
    if pas == 0:
        jambe(10, pant_o, 10)
        jambe(11, pantalon, 11)
    elif pas in (1, 2):
        arriere, avant = (8, 13) if pas == 1 else (13, 8)
        jambe(arriere, pant_o, arriere)
        jambe(avant, pantalon, avant)
    else:   # jambes serrées, l'une levée (temps de passage)
        jambe(10, pant_o, 10, 2 if pas == 3 else 0)
        jambe(11, pantalon, 11, 0 if pas == 3 else 2)
    t.dy = corps_dy

    # torse
    t.boite(x0, th, x1, tbs, haut_c)
    t.ombre_boite(x0, th, x1, tbs, haut_c)
    if p.get("chemise"):
        t.rect(x1 - 2, th + 1, x1 - 1, th + 4, p["chemise"])
    if p.get("cravate"):
        t.rect(x1 - 1, th + 2, x1 - 1, th + 7, p["cravate"])
    if p.get("lisere"):
        t.rect(x1 - 3, th + 1, x1 - 3, tbs - 1, p["lisere"])
    if p.get("ceinture"):
        t.rect(x0 + 1, tbs - 2, x1 - 1, tbs - 2, p["ceinture"])
        t.px(x1 - 1, tbs - 2, p.get("boucle", OR))
    if p.get("veste_ouverte"):
        t.rect(x1 - 2, th + 1, x1 - 1, tbs - 1, p["haut"])
    if p.get("pendentif"):
        t.rect(x1 - 1, th + 3, x1 - 1, th + 4, p["pendentif"])
    if p.get("manteau"):
        m = p["manteau"]
        bas_m = pieds - 4
        t.boite(x0, th, x1 + 1, bas_m, m)
        # le pan arrière du manteau suit le mouvement
        flot = -1 if pas in (1, 2) else 0
        t.rect(x0 - 1 + flot, tbs, x0 - 1 + flot, bas_m, CONTOUR)
        t.rect(x0 + flot, tbs, x0, bas_m - 1, m)
        t.rect(x0 + 1, th + 1, x0 + 1, bas_m - 1, assombrir(m, 0.82))
        t.rect(x0 + 3, tbs + 2, x0 + 3, bas_m - 2, assombrir(m, 0.88))
        if p.get("boutons"):
            for y in range(th + 3, tbs, 3):
                t.px(x1 - 1, y, p["boutons"])
        if p.get("chemise"):
            t.rect(x1 - 1, th + 1, x1, th + 5, p["chemise"])
        if p.get("manteau_bord"):
            t.rect(x1, th + 1, x1, bas_m - 1, p["manteau_bord"])
            t.rect(x0, bas_m - 1, x1, bas_m - 1, p["manteau_bord"])
        if p.get("col_haut"):
            t.boite(x0 + 1, th - 2, x0 + 4, th + 2, m)

    # bras (balancement pendant la marche)
    bx = 10 + pose.get("bras", 0)
    bras_bas = tbs + 1
    t.boite(bx, th + 1, bx + 3, bras_bas, manche)
    t.rect(bx + 2, th + 2, bx + 2, bras_bas - 1, assombrir(manche, 0.8))
    t.rect(bx + 1, bras_bas - 2, bx + 2, bras_bas - 2, assombrir(manche, 0.85))
    t.rect(bx + 1, bras_bas - 1, bx + 2, bras_bas + 1, peau)
    t.px(bx + 2, bras_bas + 1, peau_o)
    t.rect(bx + 1, bras_bas + 2, bx + 2, bras_bas + 2, CONTOUR)
    if p.get("bagues"):
        t.px(bx + 2, bras_bas, p["bagues"])
    if p.get("livre"):
        t.boite(bx + 2, bras_bas - 4, bx + 6, bras_bas + 1, BLANC)
        t.rect(bx + 3, bras_bas - 3, bx + 5, bras_bas - 3, OR)
        t.rect(bx + 5, bras_bas - 2, bx + 5, bras_bas, (200, 196, 210))

    # tête
    t.boite(7, haut + 1, 17, tb, peau)
    t.efface(7, haut + 1)
    t.efface(17, tb)
    t.rect(13, tb - 1, 16, tb - 1, peau_o)
    t.rect(11, tb, 13, tb + 1, peau_o)
    oy = haut + 6
    yeux = p["yeux"]
    t.rect(13, oy - 2, 16, oy - 2, peau_o)                    # ombre de la frange
    if pose.get("yeux_fermes"):
        t.rect(14, oy + 1, 15, oy + 1, CONTOUR)
        t.rect(14, oy + 2, 15, oy + 2, peau_o)
    else:
        t.rect(14, oy, 15, oy + 2, yeux)
        t.px(14, oy, eclaircir(yeux, 0.65))
        t.px(15, oy + 2, assombrir(yeux, 0.6))
        t.rect(14, oy - 1, 16, oy - 1, CONTOUR)
        if p.get("cils"):
            t.px(16, oy, CONTOUR)
    if p.get("joues"):
        t.px(15, oy + 4, p["joues"])
    t.px(18, oy + 3, CONTOUR)            # nez
    t.px(17, oy + 3, peau)
    if p.get("sourire_inquietant"):
        t.rect(14, oy + 5, 16, oy + 5, CONTOUR)
        t.px(13, oy + 4, CONTOUR)
    elif p.get("sourire"):
        t.px(15, oy + 5, CONTOUR); t.px(16, oy + 4, CONTOUR)
    else:
        t.px(16, oy + 5, assombrir(peau, 0.7))
    if p.get("lunettes"):
        mont = p.get("monture", (150, 140, 162))
        t.rect(13, oy - 2, 16, oy - 2, mont)
        t.rect(13, oy + 3, 16, oy + 3, mont)
        t.rect(13, oy - 1, 13, oy + 2, mont)
        t.rect(16, oy - 1, 16, oy + 2, mont)
        t.rect(9, oy, 12, oy, mont)      # branche
        if not pose.get("yeux_fermes"):
            t.px(15, oy + 2, (235, 240, 255))
    # cheveux : arrière et dessus de la tête
    t.rect(7, haut - 1, 15, haut - 1, CONTOUR)
    t.rect(6, haut, 17, haut + 4, CONTOUR)
    t.rect(7, haut, 16, haut + 4, cheveux)
    t.rect(6, haut + 4, 12, tb - 3, CONTOUR)
    t.rect(7, haut + 4, 12, tb - 3, cheveux)
    t.rect(13, haut + 5, 13, haut + 6, cheveux)   # mèche devant l'oreille
    t.rect(15, haut + 5, 17, haut + 5, cheveux)   # frange
    t.rect(8, haut + 1, 12, haut + 1, reflet)
    t.px(9, haut + 7, reflet)
    for (x, y) in ((8, haut + 5), (10, haut + 9), (11, haut + 3), (14, haut + 3)):
        t.px(x, y, assombrir(cheveux))                       # mèches
    if p.get("lunettes"):
        mont = p.get("monture", (150, 140, 162))
        t.rect(9, oy, 12, oy, mont)
    style = p.get("style", "court")
    if style == "decoiffe":
        for (x, y) in ((8, haut - 2), (12, haut - 2), (16, haut - 1), (5, haut + 2),
                       (5, haut + 6)):
            t.px(x, y, cheveux); t.px(x, y - 1, CONTOUR)
    elif style == "pointes":
        for x in (8, 11, 14):
            t.px(x, haut - 2, cheveux); t.px(x, haut - 1, cheveux)
            t.px(x, haut - 3, CONTOUR)
    elif style == "soigne":
        t.rect(13, haut + 1, 16, haut + 1, reflet)
    if p.get("meche"):
        t.rect(13, haut, 16, haut + 3, p["meche"])
    if p.get("boucles"):
        t.rect(12, oy + 3, 12, oy + 4, p["boucles"])
    if p.get("cornes_belier"):
        c, co = p["cornes_belier"], assombrir(p["cornes_belier"])
        for i, (x, y) in enumerate(((10, haut - 1), (9, haut - 2), (8, haut - 2),
                                    (7, haut - 1), (7, haut), (8, haut + 1),
                                    (9, haut + 1), (9, haut))):
            t.px(x, y, c if i % 2 == 0 else co)
    t.dy = 0
    return t.img


def marche(img, pas, pieds=H - 1):
    """Image de marche de face ou de dos : une jambe se lève d'un pixel."""
    if pas == 0:
        return img
    out = img.copy()
    xs = range(5, 12) if pas == 1 else range(12, 19)
    y0 = pieds - 5
    for x in xs:
        for y in range(y0, pieds + 1):
            out.putpixel((x, y - 1), img.getpixel((x, y)))
        out.putpixel((x, pieds), (0, 0, 0, 0))
    return out


# Images de chaque vue (7) : immobile, respire, cligne, marche 1 à 4.
POSES_FACE = [{}, {"corps": 1}, {"yeux_fermes": True},
              {"jg": 2, "corps": -1, "bg": -1, "bd": 1}, {"corps": 1},
              {"jd": 2, "corps": -1, "bg": 1, "bd": -1}, {"corps": 1}]
POSES_PROFIL = [{}, {"corps": 1}, {"yeux_fermes": True},
                {"jambes": 1, "bras": 2}, {"jambes": 3, "corps": -1, "cheveux": -1},
                {"jambes": 2, "bras": -2}, {"jambes": 4, "corps": -1, "cheveux": -1}]
IMAGES_PAR_VUE = 7


def images_personnage(p):
    """21 images : face (0-6), dos (7-13), profil droite (14-20)."""
    return ([personnage(p, po) for po in POSES_FACE]
            + [personnage_dos(p, po) for po in POSES_FACE]
            + [personnage_profil(p, po) for po in POSES_PROFIL])


def taille_px(metres):
    return max(30, min(48, round(metres / 2.15 * 48)))


TAILLE_ELEVES = 1.75  # PROPOSITION : non précisée dans les fiches

PERSOS = [
    dict(nom="Xavier", info="2,15 m · jouable", taille_px=taille_px(2.15), carrure=1,
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(206, 196, 164),
         reflet=ARGENT, style="attache", yeux=(244, 142, 36), haut=BLANC,
         chemise=BLANC, manteau=(234, 234, 238), manteau_bord=OR, manches=NOIR,
         pantalon=NOIR, livre=True, col_haut=True,
         boutons=OR, doublure=(226, 200, 120)),
    dict(nom="Kaël", info="1,75 m* · jouable", taille_px=taille_px(TAILLE_ELEVES),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(36, 54, 124),
         style="soigne", yeux=(70, 132, 236), haut=U_VESTE, lisere=OR,
         chemise=U_CHEMISE, cravate=(70, 132, 236), pantalon=U_PANTALON),
    dict(nom="Léo", info="1,75 m* · jouable", taille_px=taille_px(TAILLE_ELEVES), joues=(240, 180, 160),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(238, 122, 40),
         style="decoiffe", yeux=(232, 192, 48), haut=U_VESTE, lisere=OR,
         chemise=U_CHEMISE, cravate=(238, 122, 40), pantalon=U_PANTALON, sourire=True),
    dict(nom="Noam", info="1,75 m* · jouable", taille_px=taille_px(TAILLE_ELEVES),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(34, 32, 42),
         reflet=(78, 72, 104), longueur="long", yeux=(152, 82, 204), haut=U_VESTE,
         lisere=OR, chemise=U_CHEMISE, cravate=(34, 44, 96), pantalon=U_PANTALON),
    dict(nom="Élina", info="1,75 m* · jouable", taille_px=taille_px(TAILLE_ELEVES), cils=True, joues=(240, 170, 170),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(240, 152, 192),
         longueur="long", yeux=(72, 192, 92), haut=U_VESTE, lisere=OR,
         chemise=U_CHEMISE, cravate=(72, 192, 92), pantalon=U_PANTALON, sourire=True),
    dict(nom="Soren", info="1,75 m* · jouable", taille_px=taille_px(TAILLE_ELEVES),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(220, 224, 234),
         reflet=(255, 255, 255), style="pointes", yeux=(212, 40, 40), haut=U_VESTE,
         lisere=OR, chemise=U_CHEMISE, cravate=(182, 40, 60), pantalon=U_PANTALON),
    dict(nom="Angel (démon)", info="1,95 m", taille_px=taille_px(1.95), boutons=OR, doublure=(150, 40, 70),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(196, 36, 52),
         meche=(140, 62, 186), style="court", yeux=(224, 30, 30), lunettes=True,
         haut=(62, 20, 42), chemise=(32, 22, 34), manteau=(74, 20, 42),
         manteau_bord=OR, pantalon=NOIR, col_haut=True),
    dict(nom="Angel (ange)", info="1,64 m", taille_px=taille_px(1.64), cils=True, joues=(240, 176, 176),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(196, 36, 52),
         meche=(140, 62, 186), longueur="tres_long", yeux=(246, 140, 30),
         lunettes=True, haut=(238, 232, 242),
         ceinture=(140, 62, 186), pantalon=(152, 122, 192), chaussures=(92, 70, 112),
         sourire=True),
    dict(nom="Elior", info="1,88 m · humain", taille_px=taille_px(1.88),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(152, 162, 152),
         reflet=(126, 182, 126), longueur="epaules", yeux=(242, 212, 40),
         boucles=ARGENT, pendentif=(60, 192, 92), bagues=ARGENT, haut=(112, 112, 124),
         veste_ouverte=(48, 48, 60), pantalon=(82, 82, 94), sourire=True),
    dict(nom="Elior (démon)", info="1,88 m · démon", taille_px=taille_px(1.88),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(152, 162, 152),
         reflet=(126, 182, 126), longueur="epaules", yeux=(242, 212, 40),
         boucles=ARGENT, pendentif=(60, 192, 92), bagues=ARGENT, haut=(112, 112, 124),
         veste_ouverte=(48, 48, 60), pantalon=(82, 82, 94), sourire=True,
         cornes_belier=(140, 112, 84), queue=(64, 40, 56)),
    dict(nom="Nox", info="1,93 m", taille_px=taille_px(1.93), boutons=ARGENT, doublure=(70, 40, 96),
         peau=PEAU_TRES_PALE, peau_ombre=PEAU_TRES_PALE_OMBRE, cheveux=(228, 228, 238),
         reflet=(255, 255, 255), longueur="long", ondule=True, yeux=(62, 20, 74),
         haut=(30, 28, 38), chemise=(52, 42, 64), manteau=(20, 18, 26),
         manteau_bord=ARGENT, pantalon=(20, 18, 26), sourire_inquietant=True),
    dict(nom="Seth", info="1,87 m · tenue*", taille_px=taille_px(1.87),
         peau=PEAU_HALEE, peau_ombre=PEAU_HALEE_OMBRE, cheveux=(72, 42, 26),
         reflet=(184, 104, 52), style="decoiffe", yeux=(172, 20, 32),
         haut=(112, 40, 40), chemise=(62, 62, 72), pantalon=(52, 52, 72), sourire=True),
    # Personnages génériques de la prison des âmes (PROPOSITION, pas dans les fiches)
    dict(nom="Gardien", info="1,85 m · générique*", taille_px=taille_px(1.85), boucle=ARGENT,
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(40, 44, 70),
         reflet=(90, 96, 140), style="soigne", yeux=(110, 80, 60), haut=(54, 60, 84),
         lisere=ARGENT, ceinture=(30, 30, 40), pantalon=(36, 38, 52),
         manches=(54, 60, 84), pendentif=(150, 110, 230)),
    dict(nom="Détenu", info="1,80 m · générique*", taille_px=taille_px(1.80), boucle=(140, 136, 130),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(90, 80, 74),
         style="decoiffe", yeux=(140, 140, 150), haut=(150, 146, 140),
         ceinture=(100, 96, 92), pantalon=(130, 126, 120), chaussures=(80, 76, 72)),
    # Élève générique de l'École de Magie (PROPOSITION, pas dans les fiches)
    dict(nom="Élève", info="1,72 m · générique*", taille_px=taille_px(TAILLE_ELEVES),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(118, 76, 44),
         reflet=(176, 120, 72), style="soigne", yeux=(96, 132, 80), haut=U_VESTE, lisere=OR,
         chemise=U_CHEMISE, cravate=(150, 112, 40), pantalon=U_PANTALON),
    # Habitant générique de l'Archipel de Brumevent (monde 1, PROPOSITION)
    dict(nom="Habitant", info="1,74 m · générique*", taille_px=taille_px(1.74), boucle=(230, 220, 190),
         peau=PEAU_HALEE, peau_ombre=PEAU_HALEE_OMBRE, cheveux=(196, 170, 110),
         reflet=(236, 214, 160), style="decoiffe", yeux=(70, 130, 170), haut=(56, 120, 140),
         ceinture=(118, 76, 46), pantalon=(120, 100, 80), chaussures=(80, 56, 40)),
    # Chapitre 2 : Chaos, frère d'Angel (fiche personnages/11-chaos.md, 15/12/2026)
    dict(nom="Chaos", info="1,90 m", taille_px=taille_px(1.90), boutons=ARGENT, doublure=(110, 50, 170),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(26, 22, 32),
         reflet=(130, 70, 190), longueur="epaules", yeux=(22, 18, 26),
         boucles=ARGENT, bagues=ARGENT, haut=(24, 20, 30), chemise=(30, 26, 36),
         manteau=(20, 18, 26), manteau_bord=(140, 70, 210), pantalon=(20, 18, 26),
         chaussures=(30, 28, 36), sourire=True),
    # v0.43 : Léo, frère d'Angel et de Chaos (fiche personnages/12-leo.md) — distinct de l'élève Léo.
    # Sa tenue n'est pas dans la fiche : PROPOSITION (chemise claire, long gilet bleu nuit).
    dict(nom="Léo frère", info="1,87 m · tenue*", taille_px=taille_px(1.87), boutons=ARGENT,
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(222, 222, 232), reflet=(255, 255, 255),
         longueur="epaules", ondule=True, yeux=(88, 44, 140), haut=(46, 44, 76), chemise=(206, 202, 216),
         manteau=(38, 36, 64), manteau_bord=(110, 92, 160), pantalon=(34, 32, 46), chaussures=(28, 26, 36), sourire=True),
    # v0.43 : Elior après le sort interdit, avec l'œil électronique d'Angel
    dict(nom="Elior oeil", info="1,88 m · œil électronique", taille_px=taille_px(1.88),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(152, 162, 152),
         reflet=(126, 182, 126), longueur="epaules", yeux=(242, 212, 40), oeil_electronique=True,
         boucles=ARGENT, pendentif=(60, 192, 92), bagues=ARGENT, haut=(112, 112, 124),
         veste_ouverte=(48, 48, 60), pantalon=(82, 82, 94), sourire=True),
    # v0.42 : habitants variés (PROPOSITION) ; avant, ils avaient tous le même visage
    dict(nom="Habitante", info="1,68 m · générique*", taille_px=taille_px(1.68), cils=True, joues=(236, 170, 150),
         peau=PEAU_HALEE, peau_ombre=PEAU_HALEE_OMBRE, cheveux=(112, 62, 40), reflet=(176, 108, 70), longueur="long",
         yeux=(70, 120, 80), haut=(170, 84, 74), ceinture=(236, 206, 140), pantalon=(120, 60, 64), chaussures=(80, 50, 40), sourire=True),
    dict(nom="Homme", info="1,80 m · générique*", taille_px=taille_px(1.80), boucle=(200, 180, 120),
         peau=PEAU_HALEE, peau_ombre=PEAU_HALEE_OMBRE, cheveux=(58, 42, 34), reflet=(110, 82, 62), style="soigne", barbe=True,
         yeux=(96, 70, 44), haut=(76, 104, 70), ceinture=(96, 62, 38), pantalon=(84, 74, 66), chaussures=(56, 42, 34)),
    dict(nom="Ancien", info="1,70 m · générique*", taille_px=taille_px(1.70),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(214, 212, 210), reflet=(246, 246, 246), style="soigne", barbe=True,
         yeux=(90, 110, 140), haut=(104, 86, 120), ceinture=(200, 170, 110), pantalon=(80, 72, 90), chaussures=(60, 50, 50)),
    dict(nom="Ancienne", info="1,60 m · générique*", taille_px=taille_px(1.60), cils=True,
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(200, 198, 206), reflet=(240, 240, 246), longueur="epaules",
         yeux=(110, 90, 130), haut=(70, 110, 130), ceinture=(220, 200, 160), pantalon=(64, 80, 104), chaussures=(60, 50, 60), sourire=True),
    dict(nom="Enfant", info="1,30 m · générique*", taille_px=taille_px(1.30), joues=(240, 170, 150),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(196, 120, 56), reflet=(240, 176, 100), style="decoiffe",
         yeux=(80, 130, 180), haut=(224, 176, 70), ceinture=(130, 80, 50), pantalon=(90, 110, 150), chaussures=(90, 60, 44), sourire=True),
    # v0.43 : Elior juste après le sort interdit (portrait seulement)
    dict(nom="Elior blessé", info="1,88 m · œil gauche fermé", taille_px=taille_px(1.88),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(152, 162, 152),
         reflet=(126, 182, 126), longueur="epaules", yeux=(242, 212, 40), oeil_ferme=True,
         boucles=ARGENT, pendentif=(60, 192, 92), bagues=ARGENT, haut=(112, 112, 124),
         veste_ouverte=(48, 48, 60), pantalon=(82, 82, 94)),
    # v0.53 : Karia, l'aîné d'Angel, Chaos et Léo (fiche personnages/13-karia.md)
    dict(nom="Karia", info="1,98 m", taille_px=taille_px(1.98), carrure=1, boutons=ARGENT, doublure=(34, 52, 120),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(26, 30, 56), reflet=(70, 104, 210),
         longueur="epaules", ondule=True, yeux=(36, 150, 255), bagues=ARGENT, pendentif=(196, 204, 220), haut=(22, 22, 30), chemise=(26, 26, 36),
         manteau=(18, 18, 28), manteau_bord=(50, 78, 170), pantalon=(26, 26, 36), chaussures=(20, 20, 26)),
    # v0.56 : une ombre (PROPOSITION) : celles du Quartier des Ombres volées, et l'ombre jumelle
    dict(nom="Ombre", info="1,75 m · une ombre*", taille_px=taille_px(1.75),
         peau=(52, 38, 84), peau_ombre=(38, 26, 66), cheveux=(30, 20, 54), reflet=(84, 60, 134), style="decoiffe",
         yeux=(214, 176, 255), haut=(36, 24, 62), ceinture=(66, 46, 108), pantalon=(28, 18, 50), chaussures=(22, 14, 42)),
    # v0.58 : l'École de Magie, autrefois : Seth, Angel et Nox en uniforme (cinématique du prologue) ; Côme (validé ; son allure : PROPOSITION)
    dict(nom="Seth élève", info="1,87 m · uniforme", taille_px=taille_px(1.87),
         peau=PEAU_HALEE, peau_ombre=PEAU_HALEE_OMBRE, cheveux=(72, 42, 26), reflet=(184, 104, 52), style="decoiffe", yeux=(172, 20, 32),
         haut=U_VESTE, lisere=OR, chemise=U_CHEMISE, cravate=(172, 40, 44), pantalon=U_PANTALON, sourire=True),
    dict(nom="Angel élève", info="1,95 m · uniforme", taille_px=taille_px(1.95),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(196, 36, 52), meche=(140, 62, 186), style="court", yeux=(224, 30, 30), lunettes=True,
         haut=U_VESTE, lisere=OR, chemise=U_CHEMISE, cravate=(140, 62, 186), pantalon=U_PANTALON),
    dict(nom="Nox élève", info="1,93 m · uniforme", taille_px=taille_px(1.93),
         peau=PEAU_TRES_PALE, peau_ombre=PEAU_TRES_PALE_OMBRE, cheveux=(228, 228, 238), reflet=(255, 255, 255), longueur="long", ondule=True, yeux=(62, 20, 74),
         haut=U_VESTE, lisere=OR, chemise=U_CHEMISE, cravate=(62, 40, 86), pantalon=U_PANTALON),
    dict(nom="Côme", info="1,63 m* · délégué", taille_px=taille_px(1.63), joues=(240, 180, 160),
         peau=PEAU_CLAIRE, peau_ombre=PEAU_CLAIRE_OMBRE, cheveux=(176, 128, 74), reflet=(226, 184, 120), style="soigne", yeux=(96, 128, 86), lunettes=True,
         haut=U_VESTE, lisere=OR, chemise=U_CHEMISE, cravate=(70, 130, 110), pantalon=U_PANTALON),
]


def main():
    sprites = [personnage(p) for p in PERSOS]

    bande = Image.new("RGBA", (L * len(sprites), H), (0, 0, 0, 0))
    for i, s in enumerate(sprites):
        bande.paste(s, (i * L, 0), s)
    bande.save(os.path.join(RACINE, "graphismes", "personnages48.png"))

    Z = 4
    col = 150
    marge = 40
    case_h = marge + H * Z + 66
    rangs = (len(PERSOS) + 5) // 6
    planche = Image.new("RGB", (col * 6, case_h * rangs + 40), (34, 38, 56))
    d = ImageDraw.Draw(planche)
    police = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    gras = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    for i, (p, s) in enumerate(zip(PERSOS, sprites)):
        cx = (i % 6) * col
        cy = (i // 6) * case_h
        sol = cy + marge + H * Z
        d.rectangle([cx + 8, sol, cx + col - 8, sol + 3], fill=(90, 96, 120))
        grand = s.resize((L * Z, H * Z), Image.NEAREST)
        planche.paste(grand, (cx + (col - L * Z) // 2, cy + marge), grand)
        planche.paste(s, (cx + col - 30, cy + 4), s)  # taille réelle
        d.text((cx + col // 2, sol + 10), p["nom"], font=gras, fill=(250, 220, 90),
               anchor="ma")
        d.text((cx + col // 2, sol + 32), p["info"], font=police, fill=(200, 205, 225),
               anchor="ma")
    d.text((10, case_h * rangs + 10),
           "PROPOSITION à valider — * non précisé dans les fiches : "
           "taille des élèves, tenue de Seth, uniforme de l'école",
           font=police, fill=(230, 150, 140))
    os.makedirs(os.path.join(RACINE, "conception"), exist_ok=True)
    planche.save(os.path.join(RACINE, "conception", "planche_personnages.png"))

    # Toutes les vues (face, dos, profil, marche) : une ligne par personnage
    feuille = Image.new("RGBA", (L * 3 * IMAGES_PAR_VUE, H * len(PERSOS)), (0, 0, 0, 0))
    for i, p in enumerate(PERSOS):
        for k, im in enumerate(images_personnage(p)):
            feuille.paste(im, (k * L, i * H), im)
    feuille.save(os.path.join(RACINE, "graphismes", "personnages_vues.png"))
    # identifiants (un par ligne de la feuille) pour le code du jeu
    import unicodedata
    def ident(nom):
        n = unicodedata.normalize("NFD", nom)
        n = "".join(c for c in n if unicodedata.category(c) != "Mn")
        return "P_" + "".join(c if c.isalnum() else "_" for c in n.upper()).strip("_").replace("__", "_")
    # une ligne par personnage : identifiant puis couleurs à ne jamais modifier
    # (yeux, reflet et pupille des yeux, contour)
    with open(os.path.join(RACINE, "graphismes", "personnages_vues.txt"), "w") as f:
        for p in PERSOS:
            y = p["yeux"]
            prot = [y, eclaircir(y, 0.65), assombrir(y, 0.6), CONTOUR]
            f.write(ident(p["nom"]) + " " + " ".join("%d,%d,%d" % tuple(c) for c in prot)
                    + "\n")
    Z = 3
    LF = L * 3 * IMAGES_PAR_VUE
    apercu = Image.new("RGB", (LF * Z + 160, H * len(PERSOS) * Z), (60, 66, 90))
    apercu.paste(feuille.resize((LF * Z, H * len(PERSOS) * Z), Image.NEAREST),
                 (160, 0), feuille.resize((LF * Z, H * len(PERSOS) * Z), Image.NEAREST))
    d = ImageDraw.Draw(apercu)
    for i, p in enumerate(PERSOS):
        d.text((8, i * H * Z + H * Z // 2 - 8), p["nom"], font=gras, fill=(250, 220, 90))
    apercu.save(os.path.join(RACINE, "conception", "vues_personnages.png"))
    print("planche et vues générées")


if __name__ == "__main__":
    main()

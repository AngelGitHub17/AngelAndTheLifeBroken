#!/usr/bin/env python3
"""Portraits détaillés des personnages, affichés quand ils parlent.

D'après les fiches de DidiKaria (cheveux, yeux, peau, tenues, accessoires) et les
couleurs déjà validées pour les sprites (outils/personnages.py).

Pour chaque personnage : 5 expressions (neutre, sourire, surpris, colere, inquiet),
3 états des yeux (ouverts, mi-clos, fermés : clignement) et 3 états de la bouche
(fermée, entrouverte, ouverte : il parle). Le jeu n'enregistre que l'image de base
et les petits morceaux qui changent (yeux, bouche).

Produit :
  source/gen/portraits.c / .h            données pour le jeu
  conception/portraits_v0.10.png          planche de toutes les expressions
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dessin import (Toile, melange, assombrir, eclaircir, teinter, chemin, lisse,
                    lisse_ouvert, ellipse_pts, meche, bez, CONTOUR)
import personnages as PG

RACINE = PG.RACINE
GEN = os.path.join(RACINE, "source", "gen")
T = 96                # taille du portrait sur la DS (pixels)
K = 6                 # sur-échantillonnage : 100 unités = 600 px
CADRAGE = (13, 9, 87, 83)   # zone du dessin gardée pour le portrait (unités)
EXPRESSIONS = ["neutre", "sourire", "surpris", "colere", "inquiet"]
OMBRE_FROIDE = (70, 60, 120)
BLANC_OEIL = (250, 248, 252)

# --------------------------------------------------------------------------
# Réglages propres au portrait (tout le reste vient des fiches / des sprites)
# --------------------------------------------------------------------------
RETOUCHES = {
    "Xavier": dict(tenue="professeur", visage="mature", epaules=10, coiffure="attache"),
    "Kaël": dict(tenue="uniforme", visage="jeune", coiffure="soigne"),
    "Léo": dict(tenue="uniforme", visage="jeune", coiffure="decoiffe"),
    "Noam": dict(tenue="uniforme", visage="jeune", coiffure="long", regard="calme"),
    "Élina": dict(tenue="uniforme", visage="doux", coiffure="long", epaules=19),
    "Soren": dict(tenue="uniforme", visage="jeune", coiffure="pointes"),
    "Angel (démon)": dict(tenue="royal", visage="fin", coiffure="court", epaules=12),
    "Angel (ange)": dict(tenue="ange", visage="doux", coiffure="tres_long", epaules=20),
    "Elior": dict(tenue="elior", visage="fin", coiffure="epaules"),
    "Elior (démon)": dict(tenue="elior", visage="fin", coiffure="epaules", cornes="belier"),
    "Nox": dict(tenue="nox", visage="fin", coiffure="long_ondule", regard="froid",
                sourire_neutre=True),
    "Seth": dict(tenue="seth", visage="jeune", coiffure="decoiffe_court", sourire_neutre=True),
    "Gardien": dict(tenue="gardien", visage="mature", coiffure="soigne_court"),
    "Detenu": dict(tenue="detenu", visage="mature", coiffure="decoiffe_court"),
    "Eleve": dict(tenue="uniforme", visage="jeune", coiffure="soigne"),
    "Habitant": dict(tenue="detenu", visage="doux", coiffure="decoiffe_court"),
    "Leo_frere": dict(tenue="nox", visage="fin", coiffure="epaules", regard="calme", sourire_neutre=True),
    "Elior_oeil": dict(tenue="elior", visage="fin", coiffure="epaules"),
    "Elior_blesse": dict(tenue="elior", visage="fin", coiffure="epaules"),
    "Habitante": dict(tenue="detenu", visage="doux", coiffure="long", epaules=19),
    "Homme": dict(tenue="detenu", visage="mature", coiffure="soigne_court"),
    "Ancien": dict(tenue="detenu", visage="mature", coiffure="soigne_court"),
    "Ancienne": dict(tenue="detenu", visage="doux", coiffure="attache", epaules=20),
    "Enfant": dict(tenue="detenu", visage="doux", coiffure="decoiffe", epaules=24),
    "Karia": dict(tenue="nox", visage="mature", coiffure="milong", regard="froid"),
    "Ombre": dict(tenue="detenu", visage="doux", coiffure="decoiffe"),
    "Seth élève": dict(tenue="uniforme", visage="jeune", coiffure="decoiffe_court", sourire_neutre=True),      # v0.58
    "Angel élève": dict(tenue="uniforme", visage="fin", coiffure="court", epaules=14),
    "Nox élève": dict(tenue="uniforme", visage="fin", coiffure="long_ondule", regard="froid", sourire_neutre=True),
    "Côme": dict(tenue="uniforme", visage="doux", coiffure="soigne", epaules=20),
    "Chaos": dict(tenue="nox", visage="mature", coiffure="epaules", regard="froid", sourire_neutre=True),
}


def retouches(p):
    nom = {"Détenu": "Detenu", "Élève": "Eleve", "Léo frère": "Leo_frere", "Elior oeil": "Elior_oeil", "Elior blessé": "Elior_blesse"}.get(p["nom"], p["nom"])
    return RETOUCHES[nom]


# --------------------------------------------------------------------------
# Fond
# --------------------------------------------------------------------------
def fond(t, p):
    y = p["yeux"]
    c0 = melange(eclaircir(y, 0.25), (255, 250, 240), 0.35)
    c1 = melange(assombrir(y, 0.45), (20, 18, 40), 0.55)
    t.poser(t.couche_radiale(c0, c1, 38, 30, 88), Image.new("L", t.img.size, 255))
    # petites lumières floues (bokeh)
    import random as _r
    g = _r.Random(len(p["nom"]) * 7)
    for _ in range(9):
        x, y, rr = g.uniform(0, 100), g.uniform(0, 100), g.uniform(2.5, 6)
        t.flou_couche(ellipse_pts(x, y, rr, rr, 16), eclaircir(y_ := p["yeux"], 0.6), 1.2, 0.18)
    # rayons de lumière discrets
    for a in range(-3, 4):
        x = 30 + a * 14
        t.forme([(x, -2), (x + 6, -2), (x + 26, 102), (x + 16, 102)], (255, 255, 255),
                contour=None, opacite=0.05)


# --------------------------------------------------------------------------
# Corps et tenues
# --------------------------------------------------------------------------
def epaules_pts(e):
    """Silhouette des épaules ; e = distance du bord (plus petit = plus large)."""
    return lisse_ouvert([(41, 75), (30, 79), (e + 6, 85), (e, 93), (e - 2, 101)], 8) + \
        [(102 - e, 101)] + lisse_ouvert([(102 - e, 101), (100 - e, 93), (94 - e, 85),
                                          (70, 79), (59, 75)], 8)


def ombre_corps(t, m, base):
    """Ombre côté droit et lumière côté gauche (lumière venant d'en haut à gauche)."""
    t.poser(t.couche_degrade(eclaircir(base, 0.18), assombrir(base, 0.62), 0, 0, 20, 100),
            m)


def cou(t, p):
    peau, po = p["peau"], p.get("peau_ombre", assombrir(p["peau"], 0.86))
    pts = [(44.5, 58), (55.5, 58), (56.5, 80), (43.5, 80)]
    m = t.forme(pts, peau, ep=0.9)
    t.forme([(43, 58), (57, 58), (57, 67), (50, 70), (43, 67)], teinter(po, OMBRE_FROIDE, 0.15),
            contour=None, clip=m)
    return m


def tenue(t, p, r):
    e = r.get("epaules", 15)
    sil = epaules_pts(e)
    kind = r["tenue"]
    cou(t, p)
    if kind == "uniforme":
        veste = PG.U_VESTE
        m = t.forme(sil, veste, ep=1.1)
        ombre_corps(t, m, veste)
        # chemise et col
        t.forme([(43, 74), (57, 74), (50, 94)], PG.U_CHEMISE, ep=0.8)
        t.forme([(43.5, 73), (50, 78), (46, 81), (41.5, 76)], (255, 255, 255), ep=0.7)
        t.forme([(56.5, 73), (50, 78), (54, 81), (58.5, 76)], (236, 236, 244), ep=0.7)
        cr = p.get("cravate", (180, 40, 60))
        t.forme([(48, 77), (52, 77), (51.5, 81), (48.5, 81)], cr, ep=0.7)
        t.forme([(48.5, 81), (51.5, 81), (53.5, 101), (46.5, 101)], cr, ep=0.7)
        t.trait([(49.2, 83), (50.8, 99)], assombrir(cr, 0.75), 0.6)
        # revers de la veste avec liseré doré
        for s in (-1, 1):
            rev = [(50 - s * 7, 74), (50 - s * 0.5, 94), (50 - s * 4, 101), (50 - s * 16, 101),
                   (50 - s * 13, 80)]
            mr = t.forme(rev, eclaircir(veste, 0.08), ep=0.9)
            t.trait([(50 - s * 7, 74.5), (50 - s * 1, 93.5)], PG.OR, 1.0)
        t.trait(lisse_ouvert([(30, 86), (33, 95), (32, 101)]), assombrir(veste, 0.7), 0.7)
        t.trait(lisse_ouvert([(72, 86), (69, 96), (71, 101)]), assombrir(veste, 0.6), 0.7)
        # écusson de l'école (PROPOSITION, comme l'uniforme)
        t.ellipse(32, 92, 2.6, 3, PG.OR, ep=0.6)
        t.ellipse(32, 92, 1.2, 1.5, cr, contour=None)
    elif kind == "professeur":
        manteau = (238, 238, 242)
        m = t.forme(sil, manteau, ep=1.1)
        ombre_corps(t, m, manteau)
        t.forme([(42, 74), (58, 74), (55, 101), (45, 101)], PG.NOIR, ep=0.8)       # intérieur noir
        t.forme([(45, 74), (55, 74), (50, 86)], PG.BLANC, ep=0.7)                   # chemise
        for s in (-1, 1):
            col = [(50 - s * 5, 76), (50 - s * 12, 64), (50 - s * 16, 66), (50 - s * 14, 80),
                   (50 - s * 8, 101), (50 - s * 5, 101)]
            mc = t.forme(col, eclaircir(manteau, 0.1) if s < 0 else (214, 214, 222), ep=1.0)
            t.trait([(50 - s * 12.5, 65), (50 - s * 14.5, 80), (50 - s * 8.5, 100)], PG.OR, 1.1)
            t.trait([(50 - s * 5.4, 77), (50 - s * 5.4, 101)], PG.OR, 1.1)
            for k in range(3):
                t.ellipse(50 - s * 7.5, 86 + k * 6, 1.1, 1.1, PG.OR, ep=0.4)
        # épaulettes dorées discrètes
        for s in (-1, 1):
            t.trait(lisse_ouvert([(50 - s * 22, 80), (50 - s * 30, 82), (50 - s * 36, 86)]),
                    PG.OR, 1.0)
    elif kind == "royal":
        m_c = p.get("manteau", (74, 20, 42))
        m = t.forme(sil, m_c, ep=1.1)
        ombre_corps(t, m, m_c)
        t.forme([(43, 74), (57, 74), (53, 101), (47, 101)], p.get("chemise", (32, 22, 34)), ep=0.8)
        for s in (-1, 1):
            col = [(50 - s * 5, 77), (50 - s * 11, 62), (50 - s * 16, 63), (50 - s * 15, 80),
                   (50 - s * 7, 101), (50 - s * 3.5, 101)]
            t.forme(col, eclaircir(m_c, 0.1) if s < 0 else assombrir(m_c, 0.85), ep=1.0)
            t.trait([(50 - s * 11.5, 63), (50 - s * 15.3, 80), (50 - s * 7.5, 100)], PG.OR, 1.1)
            t.trait([(50 - s * 4, 78), (50 - s * 4, 101)], PG.OR, 1.0)
            for k in range(3):
                t.ellipse(50 - s * 6.5, 85 + k * 6, 1.2, 1.2, PG.OR, ep=0.4)
        # doublure visible et broche royale
        t.forme([(36, 78), (44, 101), (40, 101), (33, 82)], p.get("doublure", (150, 40, 70)),
                contour=None)
        t.ellipse(50, 76.5, 2.2, 2.2, PG.OR, ep=0.6)
        t.ellipse(50, 76.5, 1.0, 1.0, (200, 30, 40), contour=None)
    elif kind == "ange":
        haut = p.get("haut", (238, 232, 242))
        m = t.forme(epaules_pts(e), haut, ep=1.0)
        ombre_corps(t, m, haut)
        # encolure arrondie et ruban violet
        col = chemin(((40, 75), (42, 84), (58, 84), (60, 75)), n=12)
        t.forme(col + [(60, 74), (40, 74)], p["peau"], contour=None)
        t.trait(col, CONTOUR, 0.9)
        t.trait(chemin(((39.6, 76.5), (42, 86.5), (58, 86.5), (60.4, 76.5)), n=12),
                p.get("ceinture", (140, 62, 186)), 1.4)
        t.forme([(48, 85), (52, 85), (54, 90), (50, 88), (46, 90)], p.get("ceinture"), ep=0.6)
        for s in (-1, 1):
            t.trait(lisse_ouvert([(50 - s * 18, 82), (50 - s * 24, 92), (50 - s * 25, 101)]),
                    assombrir(haut, 0.82), 0.7)
    elif kind == "elior":
        dessous = p.get("haut", (112, 112, 124))
        veste = p.get("veste_ouverte", (48, 48, 60))
        m = t.forme(sil, dessous, ep=1.1)
        ombre_corps(t, m, dessous)
        t.forme([(43, 74), (57, 74), (55, 79), (45, 79)], (150, 150, 162), ep=0.7)   # col superposé
        for s in (-1, 1):
            v = [(50 - s * 10, 75), (50 - s * 30, 79), (50 - s * (35 - e), 101) if False else
                 (50 - s * (50 - e), 101), (50 - s * 12, 101), (50 - s * 9, 86)]
            mv = t.forme(v, veste if s < 0 else assombrir(veste, 0.8), ep=1.0)
            t.trait([(50 - s * 9.5, 76), (50 - s * 9.2, 86), (50 - s * 12, 100)],
                    eclaircir(veste, 0.25), 0.7)
        # collier à la pierre verte (fiche)
        t.trait(chemin(((44.5, 74), (45, 82), (55, 82), (55.5, 74)), n=12), PG.ARGENT, 0.6)
        pierre = p.get("pendentif", (60, 192, 92))
        t.forme([(50, 81), (52, 84), (50, 88), (48, 84)], pierre, ep=0.6)
        t.forme([(50, 81.6), (51, 83.5), (49.4, 84)], eclaircir(pierre, 0.6), contour=None)
    elif kind == "nox":
        man = p.get("manteau", (20, 18, 26))
        m = t.forme(sil, man, ep=1.1)
        ombre_corps(t, m, (46, 42, 58))
        ch = p.get("chemise", (52, 42, 64))
        t.forme([(41, 74), (59, 74), (54, 101), (46, 101)], ch, ep=0.8)
        t.forme([(45, 74), (55, 74), (50, 84)], p["peau"], ep=0.6)                  # col ouvert
        t.forme([(45, 74), (50, 84), (47, 86), (43, 76)], eclaircir(ch, 0.12), ep=0.6)
        t.forme([(55, 74), (50, 84), (53, 86), (57, 76)], assombrir(ch, 0.85), ep=0.6)
        for s in (-1, 1):
            col = [(50 - s * 8, 75), (50 - s * 14, 63), (50 - s * 19, 65), (50 - s * 17, 82),
                   (50 - s * 9, 101), (50 - s * 5, 101)]
            t.forme(col, (36, 32, 46) if s < 0 else (16, 14, 22), ep=1.0)
            t.trait([(50 - s * 14.5, 64), (50 - s * 17.4, 82), (50 - s * 9.5, 100)], PG.ARGENT, 0.6)
        # accessoires argentés : chaîne et broche
        t.trait(chemin(((36, 86), (40, 92), (44, 92), (46, 89)), n=10), PG.ARGENT, 0.6)
        t.forme([(36, 84), (38, 86), (36, 88), (34, 86)], PG.ARGENT, ep=0.5)
    elif kind == "seth":
        haut = p.get("haut", (112, 40, 40))
        m = t.forme(sil, haut, ep=1.1)
        ombre_corps(t, m, haut)
        t.forme([(42, 74), (58, 74), (50, 84)], p.get("chemise", (62, 62, 72)), ep=0.8)
        t.forme([(44, 74), (56, 74), (50, 80)], p["peau"], contour=None)
        t.trait([(44, 74), (50, 80.5), (56, 74)], CONTOUR, 0.8)
        for s in (-1, 1):
            t.trait(lisse_ouvert([(50 - s * 16, 82), (50 - s * 20, 92), (50 - s * 19, 101)]),
                    assombrir(haut, 0.72), 0.7)
        t.trait([(47, 90), (49, 101)], assombrir(haut, 0.8), 0.5)
    elif kind == "gardien":
        u = p.get("haut", (54, 60, 84))
        m = t.forme(sil, u, ep=1.1)
        ombre_corps(t, m, u)
        t.forme([(41, 70), (59, 70), (60, 79), (40, 79)], assombrir(u, 0.85), ep=0.9)  # col montant
        t.trait([(41.5, 78.5), (58.5, 78.5)], PG.ARGENT, 0.8)
        t.trait([(50, 79), (50, 101)], assombrir(u, 0.7), 0.8)
        for k in range(3):
            t.ellipse(52.5, 84 + k * 6, 1.0, 1.0, PG.ARGENT, ep=0.4)
        t.forme([(31, 86), (35, 86), (35, 92), (33, 94), (31, 92)], p.get("pendentif",
                (150, 110, 230)), ep=0.6)
    else:  # détenu
        u = p.get("haut", (150, 146, 140))
        m = t.forme(sil, u, ep=1.1)
        ombre_corps(t, m, u)
        t.forme([(43, 74), (57, 74), (50, 81)], p["peau"], contour=None)
        t.trait([(43, 74), (50, 81.5), (57, 74)], CONTOUR, 0.8)
        t.trait([(36, 90), (38, 101)], assombrir(u, 0.8), 0.6)
        t.trait([(62, 88), (64, 101)], assombrir(u, 0.75), 0.6)


# --------------------------------------------------------------------------
# Visage
# --------------------------------------------------------------------------
def forme_visage(r):
    v = r.get("visage", "jeune")
    menton = {"jeune": 67, "doux": 66.5, "fin": 68.5, "mature": 69.5}[v]
    joue = {"jeune": 30.5, "doux": 31, "fin": 32, "mature": 31}[v]
    pts = ellipse_pts(50, 40, 20, 21, 30, math.pi, 2 * math.pi)[:-1]
    pts += chemin(((70, 40), (70.5, 50), (100 - joue - 1, 58), (57, 63.5)),
                  ((57, 63.5), (54, 66.5), (52, menton), (50, menton)),
                  ((50, menton), (48, menton), (46, 66.5), (43, 63.5)),
                  ((43, 63.5), (joue + 1, 58), (29.5, 50), (30, 40)), n=10)
    return pts


def oreilles(t, p):
    peau, po = p["peau"], p.get("peau_ombre", assombrir(p["peau"], 0.86))
    for s in (-1, 1):
        cx = 50 + s * 19.5
        pts = lisse([(cx, 45), (cx + s * 3.6, 46.5), (cx + s * 3.4, 53), (cx + s * 1, 56.5),
                     (cx - s * 1, 54)], 6)
        t.forme(pts, peau, ep=0.9)
        t.trait(lisse_ouvert([(cx + s * 1.2, 47.5), (cx + s * 2.4, 50), (cx + s * 1.2, 53.5)]),
                po, 0.8)


def visage(t, p, r):
    peau, po = p["peau"], p.get("peau_ombre", assombrir(p["peau"], 0.86))
    pts = forme_visage(r)
    m = t.forme(pts, peau, ep=1.1)
    # ombre du côté droit (cel-shading) et léger dégradé
    t.poser(t.couche_degrade(eclaircir(peau, 0.12), peau, 30, 40, 50, 50), m, 0.6)
    ombre = teinter(po, OMBRE_FROIDE, 0.12)
    t.forme(lisse([(62, 34), (70.5, 40), (70, 52), (62, 61), (57.5, 64), (60, 56), (64, 46)], 6),
            ombre, contour=None, clip=m, opacite=0.85)
    return m


def joues(t, p, m, force=0.38):
    c = p.get("joues", melange(p["peau"], (240, 120, 130), 0.55))
    for s in (-1, 1):
        t.flou_couche(ellipse_pts(50 + s * 11, 57.5, 4.2, 2.2, 20), c, 1.5, force, clip=m)
    if p.get("joues"):
        for s in (-1, 1):
            for k in range(3):
                x = 50 + s * (9.5 + k * 1.3)
                t.trait([(x + 0.6, 56.6), (x - 0.4, 58.2)], assombrir(c, 0.85), 0.35, clip=m,
                        opacite=0.7)


def nez(t, p, r):
    po = p.get("peau_ombre", assombrir(p["peau"], 0.86))
    t.trait(lisse_ouvert([(51.5, 54.5), (51.4, 57), (50.2, 58.8)]), assombrir(po, 0.85), 0.55,
            opacite=0.9)
    t.trait([(49, 59.2), (50.6, 59.4)], assombrir(po, 0.8), 0.5, opacite=0.8)
    t.ellipse(49.4, 56.3, 0.6, 1.2, eclaircir(p["peau"], 0.5), contour=None, opacite=0.6)


# --------------------------------------------------------------------------
# Yeux
# --------------------------------------------------------------------------
def parametres_yeux(p, r, expr):
    q = dict(haut=45.2, bas=55.8, coin_int=52.6, coin_ext=50.0, iris_rx=3.9, iris_ry=4.7,
             largeur=6.0, sourcil=41.5, sourcil_int=0.0, sourcil_ext=0.0, paupiere=0.0,
             bas_monte=0.0, larme=False)
    v = r.get("visage", "jeune")
    if v == "mature":
        q.update(haut=46.6, bas=55.0, iris_ry=4.1, iris_rx=3.6, largeur=6.0)
    if v == "fin":
        q.update(haut=46.0, iris_ry=4.4)
    if v == "doux":
        q.update(haut=44.6, bas=56.0, iris_ry=4.9, iris_rx=4.1)
    if r.get("regard") == "froid":
        q["paupiere"] = 1.8
    if r.get("regard") == "calme":
        q["paupiere"] = 1.0
    if expr == "sourire":
        q["bas_monte"] = 1.4
        q["sourcil"] -= 0.6
        q["paupiere"] += 0.4
    elif expr == "surpris":
        q.update(haut=q["haut"] - 1.3, bas=q["bas"] + 0.4, iris_rx=q["iris_rx"] * 0.86,
                 iris_ry=q["iris_ry"] * 0.86, sourcil=q["sourcil"] - 3.2, paupiere=0)
    elif expr == "colere":
        q.update(sourcil_int=2.6, sourcil_ext=-1.2, paupiere=q["paupiere"] + 1.0)
        q["haut_int"] = 1.6
    elif expr == "inquiet":
        q.update(sourcil_int=-2.4, sourcil_ext=1.0, larme=True)
    return q


def oeil(t, p, r, q, cx, s, etat, couleur_sort=None):
    """Un œil. s = -1 (œil gauche à l'écran) ou 1 (droit). etat 0 ouvert, 1 mi-clos, 2 fermé."""
    w = q["largeur"]
    xi, xe = cx - s * w * 0.82, cx + s * w      # coin intérieur / extérieur
    yi, ye = q["coin_int"], q["coin_ext"]
    haut = q["haut"] + q["paupiere"]
    hint = q.get("haut_int", 0)
    bas = q["bas"] - q["bas_monte"]
    cil = CONTOUR if p["nom"] not in ("Nox",) else (20, 14, 26)
    if etat == 2:
        # paupière fermée : un arc vers le bas, avec le trait de cils
        pts = chemin(((xi, yi + 0.6), (xi + s * w * 0.5, 54.8), (xe - s * w * 0.5, 54.0),
                      (xe, ye + 1.2)), n=14)
        t.trait_effile(pts, cil, 0.7, 1.5)
        if p.get("cils"):
            t.trait([(xe, ye + 1.2), (xe + s * 1.6, ye + 0.2)], cil, 0.7)
        return
    if etat == 1:
        haut = (haut + bas) / 2 + 0.3
        hint = 0
    up = chemin(((xi, yi), (xi + s * w * 0.35, haut + hint), (xe - s * w * 0.45, haut - 0.4),
                 (xe, ye)), n=16)
    lo = chemin(((xe, ye), (xe - s * w * 0.2, bas - 0.6), (xi + s * w * 0.55, bas + 0.3),
                 (xi, yi)), n=16)
    blanc = up + lo[1:]
    mb = t.forme(blanc, BLANC_OEIL, contour=None)
    # ombre de la paupière sur le blanc
    t.forme([(x, y + 1.6) for (x, y) in up] + [(xe, ye - 4), (xi, yi - 4)],
            (200, 196, 222), contour=None, clip=mb)
    # iris : dégradé du sombre (haut) vers la couleur (bas), anneau et pupille
    yeux = couleur_sort or p["yeux"]
    icx = cx + s * 0.3
    icy = (q["haut"] + q["bas"]) / 2 + 0.6
    rx, ry = q["iris_rx"], q["iris_ry"]
    sombre = assombrir(yeux, 0.32)
    clair = eclaircir(yeux, 0.42)
    t.ellipse(icx, icy, rx, ry, couche=t.couche_degrade(sombre, clair, icy - ry, icy + ry * 0.9),
              contour=assombrir(yeux, 0.3), ep=0.55, clip=mb)
    t.ellipse(icx, icy + 0.3, rx * 0.46, ry * 0.52, assombrir(yeux, 0.18), contour=None, clip=mb)
    t.ellipse(icx, icy + ry * 0.45, rx * 0.7, ry * 0.32, eclaircir(yeux, 0.6), contour=None,
              clip=mb, opacite=0.5)
    # iris strié : fins rayons clairs et sombres autour de la pupille
    mi = t.inter(t.masque(ellipse_pts(icx, icy, rx * 0.95, ry * 0.95, 32)[:-1]), mb)
    for a in range(14):
        ang = a * math.pi / 7 + 0.2
        x0, y0 = icx + math.cos(ang) * rx * 0.42, icy + math.sin(ang) * ry * 0.45
        x1, y1 = icx + math.cos(ang) * rx * 0.92, icy + math.sin(ang) * ry * 0.92
        c = eclaircir(yeux, 0.55) if a % 2 else assombrir(yeux, 0.45)
        t.trait([(x0, y0), (x1, y1)], c, 0.28, clip=mi, opacite=0.45)
    # ombre de la paupière supérieure sur l'iris
    t.forme([(x, y + 2.2) for (x, y) in up] + [(xe, ye - 4), (xi, yi - 4)],
            assombrir(yeux, 0.25), contour=None, clip=mi, opacite=0.45)
    # reflets de lumière
    t.ellipse(icx - 1.3, icy - 1.6, 1.15, 1.25, (255, 255, 255), contour=None, clip=mb)
    t.ellipse(icx + 1.4, icy + 1.7, 0.55, 0.55, (255, 255, 255), contour=None, clip=mb)
    if q.get("larme"):
        t.forme(chemin(((xi + s * 1, bas - 0.8), (cx, bas + 0.4), (xe - s * 1.5, bas - 0.4),
                        (xe - s * 1, bas - 1.0)), n=8) + [(cx, bas - 1.2)], (210, 230, 255),
                contour=None, clip=mb, opacite=0.7)
    # cils du haut (épais, effilés vers le coin intérieur) et du bas
    t.trait_effile(up, cil, 0.6, 1.9 if p.get("cils") else 1.5)
    if p.get("cils"):
        t.trait_effile([(xe - s * 0.2, ye - 0.3), (xe + s * 1.3, ye - 1.4), (xe + s * 2.2, ye - 1.6)],
                       cil, 1.0, 0.3)
        t.trait_effile([(xe - s * 1.6, ye - 1.3), (xe - s * 0.6, ye - 2.8)], cil, 0.6, 0.2)
    t.trait_effile(lo[:9], assombrir(p.get("peau_ombre", p["peau"]), 0.7), 0.6, 0.2, opacite=0.8)
    # cils séparés au coin extérieur
    n_cils = 3 if p.get("cils") else 2
    for j in range(n_cils):
        f = 0.62 + j * 0.13
        bx, by = up[int(len(up) * f)]
        t.trait_effile([(bx, by), (bx + s * (0.7 + j * 0.3), by - 1.3 - j * 0.2)], cil, 0.55, 0.1)
    # pli de la paupière
    t.trait(chemin(((xi + s * 1, yi - 3.2), (cx - s * 1, haut - 2.4), (cx + s * 2, haut - 2.6),
                    (xe - s * 0.4, ye - 2.6)), n=10),
            assombrir(p.get("peau_ombre", p["peau"]), 0.9), 0.4, opacite=0.8)


def sourcils(t, p, r, q):
    c = assombrir(p["cheveux"], 0.62)
    if sum(p["cheveux"]) > 600:     # cheveux très clairs : sourcils un peu plus marqués
        c = assombrir(p["cheveux"], 0.5)
    for s in (-1, 1):
        cx = 50 + s * 9
        yi = q["sourcil"] + q["sourcil_int"] + 0.8
        ye = q["sourcil"] + q["sourcil_ext"] + 0.6
        pts = chemin(((cx - s * 4.6, yi), (cx - s * 1.6, q["sourcil"] - 1.3 + q["sourcil_int"] * 0.4),
                      (cx + s * 2.6, q["sourcil"] - 1.2), (cx + s * 6, ye)), n=12)
        t.trait_effile(pts, c, 1.5, 0.4, opacite=0.92)


def yeux(t, p, r, expr, etat, couleur_sort=None):
    q = parametres_yeux(p, r, expr)
    for s in (-1, 1):
        if s == 1 and p.get("oeil_electronique"):
            oeil(t, dict(p, yeux=p.get("couleur_oeil", (70, 200, 240))), r, q, 50 + s * 9.6, s, etat, couleur_sort)
            if etat < 2:                       # l'œil électronique d'Angel : un anneau et un point de lumière
                cx, cy = 50 + 9.9, (q["haut"] + q["bas"]) / 2 + 0.6
                t.trait(ellipse_pts(cx, cy, 2.5, 2.9, 20), (200, 250, 255), 0.45)
                t.ellipse(cx, cy, 0.9, 0.9, (240, 255, 255), contour=None)
            t.trait([(67.5, 49), (70, 47.6)], (150, 170, 190), 0.6)
            t.trait([(67.5, 52.4), (70.4, 53.4)], (150, 170, 190), 0.6)
        else:
            oeil(t, p, r, q, 50 + s * 9.6, s, 2 if s == 1 and p.get("oeil_ferme") else etat, couleur_sort)
    return q


def barbe(t, p):
    """v0.42 : barbe courte (habitants adultes et anciens)."""
    c = p["cheveux"]
    pts = lisse([(33.5, 53), (36, 62), (42, 70), (50, 73.5), (58, 70), (64, 62), (66.5, 53), (62.5, 57.5), (57, 59.3), (50, 58.6), (43, 59.3), (37.5, 57.5)], 6)
    m = t.forme(pts, assombrir(c, 0.9), contour=assombrir(c, 0.55), ep=0.6)
    for k in range(9):
        x = 37 + k * 3.2
        t.trait([(x, 61), (50 + (x - 50) * 0.8, 69)], eclaircir(c, 0.25) if k % 2 else assombrir(c, 0.7), 0.4, clip=m, opacite=0.6)
    t.forme(lisse([(45, 60.6), (55, 60.6), (54, 65.4), (46, 65.4)], 6), p["peau"], contour=None, opacite=0.9)


def lunettes(t, p):
    for s in (-1, 1):
        cx = 50 + s * 9.2
        pts = lisse([(cx - 6.4, 46.2), (cx + 6.4, 46.2), (cx + 6.0, 54.6), (cx - 6.0, 54.6)], 6,
                    0.35)
        t.forme(pts, (255, 255, 255), contour=None, opacite=0.08)
        t.trait(pts + [pts[0]], (60, 40, 70), 0.75)
        t.trait([(cx - s * 3.5, 47.4), (cx - s * 1.5, 49.6)], (255, 255, 255), 0.5, opacite=0.55)
    t.trait(lisse_ouvert([(46.6, 49), (50, 48.2), (53.4, 49)]), (60, 40, 70), 0.75)


# --------------------------------------------------------------------------
# Bouche
# --------------------------------------------------------------------------
def bouche(t, p, r, expr, etat):
    lev = assombrir(p.get("peau_ombre", p["peau"]), 0.62)
    interieur = (110, 36, 50)
    langue = (214, 96, 104)
    cy = 62.6
    sour = expr == "sourire" or (r.get("sourire_neutre") and expr == "neutre")
    nox = r.get("regard") == "froid"
    if etat == 0:
        if expr == "surpris":
            t.ellipse(50, cy + 0.2, 1.4, 1.5, interieur, contour=lev, ep=0.6)
        elif expr == "colere":
            t.trait(chemin(((46.6, cy + 0.6), (48.5, cy - 0.5), (51.5, cy - 0.5), (53.4, cy + 0.6)),
                           n=10), lev, 0.75)
        elif expr == "inquiet":
            t.trait(lisse_ouvert([(47, cy + 0.3), (48.6, cy - 0.3), (50.3, cy + 0.1), (52, cy - 0.3),
                                  (53.2, cy + 0.2)]), lev, 0.65)
        elif sour and nox:
            # sourire élégant mais inquiétant (fiche de Nox) : asymétrique
            t.trait(chemin(((46.4, cy - 0.2), (48.5, cy + 0.9), (51.5, cy + 0.4), (54.2, cy - 1.6)),
                           n=12), lev, 0.7)
            t.trait([(54.0, cy - 1.5), (54.6, cy - 2.1)], lev, 0.45)
        elif sour:
            t.trait(chemin(((45.8, cy - 0.7), (48, cy + 1.3), (52, cy + 1.3), (54.2, cy - 0.7)),
                           n=12), lev, 0.75)
        else:
            t.trait(chemin(((47.2, cy), (48.8, cy + 0.5), (51.2, cy + 0.5), (52.8, cy)), n=10),
                    lev, 0.7)
        return
    ouv = 1.6 if etat == 1 else 3.0
    if expr == "surpris":
        ouv += 0.8
        pts = ellipse_pts(50, cy + ouv * 0.4, 1.8 + ouv * 0.3, 1.2 + ouv * 0.55, 24)[:-1]
    elif sour and not nox:
        pts = chemin(((45.6, cy - 0.6), (48, cy - 0.1), (52, cy - 0.1), (54.4, cy - 0.6)),
                     ((54.4, cy - 0.6), (53.5, cy + ouv + 0.6), (46.5, cy + ouv + 0.6), (45.6, cy - 0.6)),
                     n=10)
    elif expr == "colere":
        pts = chemin(((46, cy), (48, cy - 0.5), (52, cy - 0.5), (54, cy)),
                     ((54, cy), (53.4, cy + ouv), (46.6, cy + ouv), (46, cy)), n=10)
    elif sour and nox:
        pts = chemin(((46.4, cy - 0.2), (48.5, cy + 0.2), (51.5, cy), (54.2, cy - 1.4)),
                     ((54.2, cy - 1.4), (53, cy + ouv * 0.8), (48, cy + ouv), (46.4, cy - 0.2)),
                     n=10)
    else:
        pts = chemin(((47, cy), (48.5, cy - 0.3), (51.5, cy - 0.3), (53, cy)),
                     ((53, cy), (52.4, cy + ouv), (47.6, cy + ouv), (47, cy)), n=10)
    m = t.forme(pts, interieur, contour=lev, ep=0.6)
    if etat == 2:
        t.ellipse(50, cy + ouv + 0.4, 2.6, 1.4, langue, contour=None, clip=m)
    if expr in ("sourire", "colere") or sour:
        t.forme([(44, cy - 3), (56, cy - 3), (56, cy + 0.6), (44, cy + 0.6)], (250, 248, 250),
                contour=None, clip=m)


# --------------------------------------------------------------------------
# Cheveux
# --------------------------------------------------------------------------
def couleurs_cheveux(p):
    c = p["cheveux"]
    return dict(base=c, clair=p.get("reflet", eclaircir(c, 0.4)), ombre=teinter(assombrir(c, 0.62),
                OMBRE_FROIDE, 0.2), trait=teinter(assombrir(c, 0.45), (30, 20, 40), 0.3),
                meche=p.get("meche"))


def remplir_cheveux(t, polys, p, haut=18, bas=70, clip_tete=None):
    """Dessine un ensemble de mèches comme une seule masse : dégradé, ombres, reflet."""
    cc = couleurs_cheveux(p)
    m = t.union(*[t.masque(pl) for pl in polys])
    t.poser(t.couche_degrade(eclaircir(cc["base"], 0.12), assombrir(cc["base"], 0.78), haut, bas), m)
    if p.get("reflet") and p["nom"].startswith("Elior"):
        t.poser(t.couche_degrade(cc["base"], cc["clair"], 40, 90), m, 0.55)   # nuances vertes
    return m


def contourner(t, polys, couleur=CONTOUR, ep=1.0):
    for pl in polys:
        t.trait(pl + [pl[0]], couleur, ep)


def reflet_anneau(t, m, p, cy=30, rx=16, ry=7):
    """Bande de reflet brillant sur le haut de la tête : un croissant au bord dentelé."""
    cc = couleurs_cheveux(p)
    clair = eclaircir(cc["clair"], 0.45)
    haut, bas = [], []
    n = 14
    for i in range(n + 1):
        a = math.pi * (1.12 + 0.76 * i / n)
        haut.append((50 + rx * math.cos(a), cy + ry * math.sin(a) * 0.55 - 1.2))
        r2 = 0.62 if i % 2 else 0.86
        bas.append((50 + rx * math.cos(a) * (0.98 if i % 2 else 1.0),
                    cy + ry * math.sin(a) * 0.55 + 1.6 + (1.8 if i % 2 == 0 else -0.2)))
    t.forme(haut + bas[::-1], clair, contour=None, clip=m, opacite=0.55)
    t.forme(lisse_ouvert(haut[3:12], 4) + [(50, cy - 1.0)], (255, 255, 255), contour=None,
            clip=m, opacite=0.25)


def volume_dessus():
    """Contour doucement ondulé pour les cheveux longs et lisses (peu de lobes, larges)."""
    # v0.42 : l'ellipse bouche le petit trou qui restait au sommet, entre les deux mèches du milieu
    return touffes(long=1.4, angles=range(-158, -20, 27), largeur=15) + [ellipse_pts(50, 17.4, 8, 3.8, 24)[:-1]]


def touffes(t_y=37, r=23.5, angles=range(-168, -10, 14), long=4.5, largeur=9, graine=0):
    """Mèches couchées tout autour du haut du crâne : silhouette naturelle, sans casque."""
    polys = []
    for k, a in enumerate(angles):
        ang = math.radians(a)
        bx, by = 50 + (r - 4) * math.cos(ang), t_y + (r - 4) * math.sin(ang)
        # la pointe part vers l'extérieur et retombe légèrement
        tx = 50 + (r + long) * math.cos(ang + 0.16 * (1 if math.cos(ang) > 0 else -1))
        ty = t_y + (r + long * 0.6) * math.sin(ang) + long * 0.55
        polys.append(meche(bx, by, tx, ty, largeur, 1.2 * (1 if k % 2 else -1)))
    return polys


def stries(t, m, p, lignes):
    cc = couleurs_cheveux(p)
    for pts in lignes:
        t.trait_effile(lisse_ouvert(pts, 6), cc["trait"], 0.6, 0.15, clip=m, opacite=0.6)


def cheveux_arriere(t, p, r):
    """Masse de cheveux derrière la tête et le corps (cheveux longs)."""
    st = r["coiffure"]
    polys = []
    if st == "long":
        polys.append(lisse([(28, 34), (50, 15), (72, 34), (76, 64), (80, 101), (20, 101), (24, 64)], 8))
    elif st == "long_ondule":
        g = [(27, 36), (24, 50), (27, 60), (22, 72), (25, 84), (19, 101)]
        polys.append(lisse_ouvert([(50, 16), (31, 22)] + g, 8) + [(81, 101)] +
                     lisse_ouvert([(75, 84), (78, 72), (73, 60), (76, 50), (73, 36), (69, 22), (50, 16)][::-1][::-1], 8))
    elif st == "tres_long":
        polys.append(lisse([(27, 34), (50, 14), (73, 34), (80, 62), (88, 101), (12, 101), (20, 62)], 8))
    elif st == "epaules":
        polys.append(lisse([(28, 36), (50, 16), (72, 36), (75, 60), (76, 80), (62, 84), (38, 84),
                            (24, 80), (25, 60)], 8))
    elif st == "milong":                            # v0.53 : Karia
        polys.append(lisse([(28, 36), (50, 15), (72, 36), (75, 56), (72, 72), (60, 74), (40, 74), (28, 72), (25, 56)], 8))
    elif st == "attache":
        # cheveux attachés : la queue retombe sur l'épaule (dessinée devant, plus loin)
        polys.append(lisse([(29, 36), (50, 16), (71, 36), (68, 58), (32, 58)], 8))
    else:
        return
    m = remplir_cheveux(t, polys, p, 20, 100)
    cc = couleurs_cheveux(p)
    t.poser(t.couche_unie(cc["ombre"]), m, 0.45)    # l'arrière est dans l'ombre
    t.contour_masque(m, CONTOUR, 1.1)
    if st in ("long", "tres_long", "long_ondule"):
        stries(t, m, p, [[(30, 70), (28, 85), (27, 100)], [(70, 70), (73, 86), (74, 100)],
                         [(26, 60), (22, 80), (20, 100)], [(74, 62), (78, 82), (80, 100)]])
    if cc["meche"]:
        t.forme(lisse([(70, 50), (78, 70), (84, 100), (74, 100), (70, 70)], 6), cc["meche"],
                contour=None, clip=m, opacite=0.75)


def frange(roots_x, tips, inclin, largeurs, y_racine=26, courbes=None):
    polys = []
    for i, x in enumerate(roots_x):
        tx, ty = tips[i]
        c = courbes[i] if courbes else 0
        yr = y_racine + abs(x - 50) * 0.18
        polys.append(meche(x, yr, tx, ty, largeurs[i], c))
    return polys


def calotte():
    return ellipse_pts(50, 37.5, 23.8, 22.8, 40, math.pi * 0.97, math.pi * 2.03)[:-1] + \
        [(73, 44), (27, 44)]


def polys_avant(p, r):
    """Formes des cheveux de devant : (mèches, lignes de détail, mèches colorées)."""
    st = r["coiffure"]
    polys = [calotte()]
    lignes = []
    meches_coul = []
    if st in ("soigne", "soigne_court"):
        lg = 0 if st == "soigne" else -3
        # frange élégante balayée sur le côté (Kaël) ; plus courte pour le gardien
        polys += touffes(long=3.5)
        polys += [meche(36, 20, 30, 46 + lg, 10, -2), meche(42, 19, 38, 49 + lg, 10, -2),
                  meche(48, 19, 47, 46 + lg, 10, 1), meche(54, 19, 56, 50 + lg, 10, 2),
                  meche(59, 20, 64, 45 + lg, 10, 2), meche(64, 22, 69, 50 + lg, 9, 2),
                  meche(30, 30, 28, 57 + lg, 7, -1.5), meche(70, 30, 72, 58 + lg, 7, 1.5)]
        lignes = [[(44, 24), (44, 34), (42, 44)], [(56, 24), (58, 34), (61, 44)]]
    elif st in ("decoiffe", "decoiffe_court"):
        court = st == "decoiffe_court"
        d = 3 if court else 0
        polys += touffes(long=6 - d, angles=range(-172, -5, 12), largeur=9)
        polys += [meche(34, 22, 27, 47 - d, 10, -2), meche(39, 20, 35, 44 - d, 10, 2),
                  meche(44, 19, 41, 49 - d, 10, -1.5), meche(49, 19, 49, 43 - d, 10, 2),
                  meche(54, 19, 55, 49 - d, 10, -2), meche(59, 20, 62, 44 - d, 10, 1.5),
                  meche(64, 22, 68, 48 - d, 9, -1.5), meche(68, 26, 74, 51 - d, 8, 1)]
        # quelques mèches rebelles sur le dessus
        for (rx, ry, tx, ty, w) in ((40, 20, 33, 9 + d, 8), (50, 18, 50, 6 + d, 8),
                                    (60, 20, 67, 10 + d, 8)):
            polys.append(meche(rx, ry, tx, ty, w, 1.5))
        lignes = [[(40, 24), (42, 34), (41, 44)], [(55, 23), (56, 33), (58, 42)]]
    elif st == "pointes":
        xs = [33, 39, 45, 51, 57, 63, 67]
        tips = [(30, 42), (37, 45), (44, 41), (51, 45), (57, 41), (64, 45), (70, 46)]
        polys += frange(xs, tips, 0, [7, 7, 7, 7, 7, 6, 5])
        for a in range(-5, 6):
            ang = math.radians(-90 + a * 17)
            bx, by = 50 + 19 * math.cos(ang), 36 + 19 * math.sin(ang)
            tx, ty = 50 + 32 * math.cos(ang), 36 + 31 * math.sin(ang)
            polys.append(meche(bx, by, tx, ty, 8.5, (a % 2) * 1.5 - 0.7))
        lignes = [[(44, 22), (45, 32)], [(56, 22), (56, 32)]]
    elif st == "attache":
        # raie au milieu, mèches qui encadrent le visage, queue sur l'épaule
        polys += volume_dessus()
        polys += [meche(49, 21, 34, 45, 11, -3), meche(51, 21, 66, 45, 11, 3),
                  meche(44, 24, 30, 50, 8, -2), meche(56, 24, 70, 50, 8, 2),
                  meche(32, 34, 28, 68, 6.5, -1.5), meche(68, 34, 72, 68, 6.5, 1.5)]
        lignes = [[(47, 24), (40, 34), (34, 42)], [(53, 24), (60, 34), (66, 42)],
                  [(30, 44), (29, 56), (29, 66)], [(70, 44), (71, 56), (71, 66)]]
    elif st == "court":
        polys += touffes(long=4.5, angles=range(-170, -8, 13))
        polys += [meche(35, 21, 29, 47, 10, -2), meche(41, 19, 38, 50, 10, 2),
                  meche(47, 19, 46, 45, 10, -1.5), meche(53, 19, 55, 50, 10, 2),
                  meche(58, 20, 63, 46, 10, -1.5), meche(64, 22, 70, 50, 9, 1.5),
                  meche(29, 32, 26, 55, 7, -1), meche(71, 32, 74, 55, 7, 1)]
        meches_coul = [len(polys) - 7, len(polys) - 4, len(polys) - 1]
    elif st in ("long", "tres_long"):
        polys += volume_dessus()
        polys += [meche(35, 20, 31, 48, 10, -1), meche(40, 19, 37, 50, 10, 1),
                  meche(45, 19, 43, 47, 10, -1), meche(50, 19, 50, 51, 10, 1),
                  meche(55, 19, 57, 47, 10, -1), meche(60, 19, 63, 50, 10, 1),
                  meche(65, 21, 69, 48, 9, 1)]
        bas = 92 if st == "long" else 101
        polys += [meche(31, 30, 26, bas, 10, -2), meche(69, 30, 74, bas, 10, 2),
                  meche(34, 40, 33, bas - 14, 7, -1), meche(66, 40, 67, bas - 14, 7, 1)]
        lignes = [[(29, 50), (28, 70), (27, 88)], [(71, 50), (72, 70), (73, 88)],
                  [(44, 26), (45, 36), (46, 46)], [(56, 26), (57, 36), (58, 46)]]
        if p.get("meche"):
            meches_coul = [len(polys) - 9, len(polys) - 6, len(polys) - 3]
    elif st == "long_ondule":
        # raie sur le côté, longues mèches ondulées argentées
        polys += volume_dessus()
        polys += [meche(44, 19, 30, 47, 12, -3), meche(47, 20, 40, 50, 9, -2),
                  meche(52, 19, 62, 47, 11, 3), meche(58, 21, 70, 51, 8, 2)]
        for s in (-1, 1):
            pts = [(50 + s * 19, 32), (50 + s * 22, 46), (50 + s * 19, 58), (50 + s * 23, 70),
                   (50 + s * 20, 82), (50 + s * 24, 96)]
            g = lisse_ouvert([(x - s * 3.2, y) for (x, y) in pts], 6)
            d = lisse_ouvert([(x + s * 3.2, y) for (x, y) in pts], 6)
            polys.append(g + d[::-1])
        lignes = [[(46, 24), (38, 34), (33, 44)], [(54, 24), (60, 34), (66, 46)],
                  [(30, 40), (28, 56), (31, 70), (28, 86)], [(70, 40), (72, 56), (69, 70), (72, 86)]]
    elif st == "milong":                            # mi-longs, un peu en désordre (Karia)
        polys += volume_dessus()
        polys += [meche(41, 19, 29, 46, 11, -3), meche(46, 19, 38, 52, 9, -2), meche(51, 19, 53, 47, 8, 1.5), meche(56, 20, 65, 52, 11, 3), meche(62, 22, 72, 48, 9, 2),
                  meche(31, 33, 25, 68, 8, -2.5), meche(34, 38, 31, 62, 6, -1), meche(69, 33, 75, 68, 8, 2.5), meche(66, 38, 69, 62, 6, 1),
                  meche(40, 20, 31, 10, 7, 2), meche(56, 18, 62, 8, 7, 1.5)]
        lignes = [[(44, 23), (38, 33), (33, 43)], [(56, 24), (61, 34), (65, 46)], [(29, 44), (27, 56), (27, 66)], [(71, 44), (73, 56), (73, 66)]]
    elif st == "epaules":
        polys += volume_dessus()
        polys += [meche(44, 19, 32, 47, 11, -3), meche(50, 19, 46, 50, 9, -1),
                  meche(55, 20, 64, 47, 10, 3), meche(61, 22, 71, 51, 8, 2),
                  meche(31, 33, 27, 74, 7.5, -2), meche(69, 33, 73, 74, 7.5, 2)]
        lignes = [[(46, 24), (40, 34), (35, 44)], [(56, 25), (62, 35), (66, 44)],
                  [(29, 46), (28, 60), (28, 72)], [(71, 46), (72, 60), (72, 72)]]
    return polys, lignes, meches_coul


def cheveux_avant(t, p, r):
    st = r["coiffure"]
    cc = couleurs_cheveux(p)
    polys, lignes, meches_coul = polys_avant(p, r)
    m = remplir_cheveux(t, polys, p, 15, 60)
    # ombre sous la frange et vers le bas (volume)
    t.poser(t.couche_degrade(cc["base"], cc["ombre"], 36, 50), m, 0.55)
    if cc["meche"] and meches_coul:
        # mèches violettes (fiche d'Angel) : la couleur apparaît vers les pointes
        fondu = t.couche_degrade((0, 0, 0), (255, 255, 255), 28, 44).convert("L")
        for i in meches_coul:
            if i < len(polys):
                mm = t.inter(t.masque(polys[i]), fondu)
                t.poser(t.couche_degrade(eclaircir(cc["meche"], 0.15), assombrir(cc["meche"], 0.7),
                                         34, 60), mm, 0.85)
    reflet_anneau(t, m, p)
    stries(t, m, p, lignes)
    # séparation des mèches : un trait fin du milieu de chaque mèche jusqu'à sa pointe
    cc2 = couleurs_cheveux(p)
    for pl in polys[1:]:
        n = len(pl)
        g = pl[n // 4: n // 2]          # bord gauche, de la moitié jusqu'à la pointe
        if len(g) > 2:
            t.trait_effile(g, cc2["trait"], 0.15, 0.7, clip=m, opacite=0.85)
    # reflets : un fin trait clair le long de chaque mèche, dans sa partie haute
    clair = eclaircir(cc["clair"], 0.5)
    for pl in polys[1:]:
        n = len(pl)
        racine = ((pl[0][0] + pl[-1][0]) / 2, (pl[0][1] + pl[-1][1]) / 2)
        pointe = pl[n // 2]
        a = [(racine[0] + (pointe[0] - racine[0]) * f - 0.6, racine[1] + (pointe[1] - racine[1]) * f)
             for f in (0.22, 0.36, 0.5)]
        t.trait_effile(a, clair, 0.25, 0.7, clip=m, opacite=0.45)
    # lumière de contour (haut à gauche) : la lumière du fond accroche le bord
    rim = t.moins(m, m.transform(m.size, Image.AFFINE, (1, 0, -0.9 * t.k, 0, 1, -0.9 * t.k)))
    t.poser(t.couche_unie(eclaircir(cc["clair"], 0.7)), rim.filter(ImageFilter.GaussianBlur(t.k * 0.3)), 0.55)
    # ombre portée de la frange sur les cheveux du dessous (profondeur)
    t.contour_masque(m, CONTOUR, 1.15)
    if st == "attache":
        # queue de cheval sur l'épaule gauche, attachée par un anneau doré
        q = lisse([(64, 66), (72, 70), (76, 84), (73, 101), (62, 101), (63, 84)], 8)
        mq = remplir_cheveux(t, [q], p, 66, 100)
        stries(t, mq, p, [[(66, 72), (68, 86), (67, 100)], [(71, 74), (72, 90), (70, 100)]])
        t.contour_masque(mq, CONTOUR, 1.1)
        t.forme([(63, 68), (71, 68), (72, 72), (64, 72)], PG.OR, ep=0.6)
    return m


def ombre_frange(t, p, r, m_visage):
    """La frange projette une ombre douce sur le front (lumière venant d'en haut)."""
    polys, _, _ = polys_avant(p, r)
    m = t.union(*[t.masque([(x + 0.6, y + 1.5) for (x, y) in pl]) for pl in polys])
    m = t.inter(m.filter(ImageFilter.GaussianBlur(t.k * 0.7)), m_visage)
    # l'ombre reste sur le front : elle s'efface avant les yeux
    m = t.inter(m, t.couche_degrade((255, 255, 255), (0, 0, 0), 42, 47).convert("L"))
    po = p.get("peau_ombre", assombrir(p["peau"], 0.86))
    t.poser(t.couche_unie(teinter(assombrir(po, 0.92), OMBRE_FROIDE, 0.25)), m, 0.5)


def finitions_peau(t, p, m_visage, expr):
    """Modelé du visage : reflet sur la joue, arête du nez, ombre sous la mâchoire."""
    peau = p["peau"]
    po = p.get("peau_ombre", assombrir(peau, 0.86))
    t.flou_couche(ellipse_pts(38.5, 54.5, 2.2, 1.2, 12), (255, 255, 255), 0.8, 0.28, clip=m_visage)
    t.flou_couche(ellipse_pts(61.5, 54.5, 1.6, 0.9, 12), (255, 255, 255), 0.7, 0.14, clip=m_visage)
    t.flou_couche([(49, 50), (50.5, 50), (50.6, 56), (49.3, 56)], eclaircir(peau, 0.6), 0.5, 0.35,
                  clip=m_visage)
    t.flou_couche(ellipse_pts(50, 66.5, 6, 1.6, 16), eclaircir(peau, 0.3), 0.8, 0.3, clip=m_visage)
    # lèvre inférieure légèrement rosée
    levre = melange(peau, (230, 120, 130), 0.45 if p.get("cils") else 0.25)
    t.flou_couche(ellipse_pts(50, 64.2, 2.2, 0.7, 12), levre, 0.4, 0.55, clip=m_visage)


def finitions_tenue(t, p, r):
    """Texture du tissu, plis et lumière de contour sur les épaules."""
    e = r.get("epaules", 15)
    sil = t.masque(epaules_pts(e))
    t.grain(5, graine=len(p["nom"]), masque=sil)
    for s in (-1, 1):
        t.trait_effile(lisse_ouvert([(50 + s * 26, 84), (50 + s * 22, 90), (50 + s * 21, 97)], 6),
                       (0, 0, 0), 0.9, 0.1, clip=sil, opacite=0.18)
    bord = t.moins(sil, sil.transform(sil.size, Image.AFFINE, (1, 0, -1.0 * t.k, 0, 1, -1.0 * t.k)))
    t.poser(t.couche_unie(eclaircir(p["yeux"], 0.75)), bord.filter(ImageFilter.GaussianBlur(t.k * 0.4)),
            0.45)


def lumiere_generale(t):
    """Lumière chaude en haut à gauche, ombre froide en bas à droite (unité de l'image)."""
    W, H = t.img.size
    chaud = t.couche_degrade((255, 236, 200), (0, 0, 0), 0, 0, 70, 70).convert("RGB")
    froid = t.couche_degrade((255, 255, 255), (150, 150, 200), 40, 40, 100, 100).convert("RGB")
    a = t.img.getchannel("A")
    rgb = t.img.convert("RGB")
    rgb = Image.blend(rgb, ImageChops.screen(rgb, chaud), 0.08)
    rgb = Image.blend(rgb, ImageChops.multiply(rgb, froid), 0.35)
    t.img = rgb.convert("RGBA")
    t.img.putalpha(a)


def accessoires(t, p, r):
    if p.get("boucles"):
        for s in (-1, 1):
            t.ellipse(50 + s * 21, 57.5, 0.9, 0.9, p["boucles"], ep=0.4)
            t.trait([(50 + s * 21, 58.4), (50 + s * 21, 61)], p["boucles"], 0.4)
            t.ellipse(50 + s * 21, 61.6, 0.8, 1.0, p["boucles"], ep=0.4)
    if r.get("cornes") == "belier":
        c = p.get("cornes_belier", (140, 112, 84))
        for s in (-1, 1):
            pts = [(50 + s * 16, 24), (50 + s * 24, 16), (50 + s * 32, 20), (50 + s * 32, 32),
                   (50 + s * 26, 38), (50 + s * 22, 34), (50 + s * 26, 28), (50 + s * 22, 25)]
            g = lisse_ouvert(pts, 6)
            mc = t.forme(g + [(50 + s * 18, 30)], c, ep=0.9)
            t.poser(t.couche_degrade(eclaircir(c, 0.3), assombrir(c, 0.6), 14, 38), mc, 0.6)
            for k in range(4):
                t.trait([(50 + s * (22 + k * 2.6), 17 + k * 0.6), (50 + s * (21 + k * 2.6), 22)],
                        assombrir(c, 0.6), 0.45, clip=mc)


# --------------------------------------------------------------------------
# Assemblage
# --------------------------------------------------------------------------
def portrait(p, expr="neutre", oeil_etat=0, bouche_etat=0, k=K, couleur_sort=None,
             cadrage=None, taille=None, fond_fn=None, avant_fn=None, tenue_force=None):
    """Portrait d'un personnage. Pour les cinématiques : cadrage (unités), taille finale,
    fond_fn(toile) remplace le fond, avant_fn(toile) dessine par-dessus (effets)."""
    goutte = expr == "inquiet"
    if expr == "triste":       # cinématiques : regard inquiet, sans goutte de sueur
        expr = "inquiet"
    r = dict(retouches(p))
    if tenue_force:            # ex. l'uniforme de l'école pour un souvenir d'enfance
        r["tenue"] = tenue_force
    t = Toile(100, 100, k)
    (fond_fn or (lambda tt: fond(tt, p)))(t)
    cheveux_arriere(t, p, r)
    tenue(t, p, r)
    finitions_tenue(t, p, r)
    oreilles(t, p)
    m = visage(t, p, r)
    joues(t, p, m, (0.45 if p.get("joues") else 0.22) + (0.15 if expr == "sourire" else 0))
    finitions_peau(t, p, m, expr)
    nez(t, p, r)
    if p.get("barbe"):
        barbe(t, p)
    bouche(t, p, r, expr, bouche_etat)
    q = yeux(t, p, r, expr, oeil_etat, couleur_sort)
    ombre_frange(t, p, r, m)
    accessoires(t, p, r) if not r.get("cornes") else None
    cheveux_avant(t, p, r)
    if r.get("cornes"):
        accessoires(t, p, r)
    sourcils(t, p, r, q)
    if p.get("lunettes"):
        lunettes(t, p)
    if goutte:
        goutte = lisse([(73, 34), (75.2, 39.5), (73, 41.5), (70.8, 39.5)], 6)
        t.forme(goutte, (190, 225, 255), contour=(70, 110, 170), ep=0.6)
        t.ellipse(72.4, 39, 0.6, 0.9, (255, 255, 255), contour=None)
    if couleur_sort is not None:
        # règle validée : yeux de la couleur du sort ; ils brillent si c'est leur couleur
        for s in (-1, 1):
            t.lueur(ellipse_pts(50 + s * 9, 51, 3, 3, 20), couleur_sort, 2.2, 1.3)
    if fond_fn is None:
        lumiere_generale(t)
    if avant_fn:
        avant_fn(t)
    c = cadrage or CADRAGE
    if taille == "rgba":       # pour incruster le personnage dans un décor
        return t.img.crop((int(c[0] * k), int(c[1] * k), int(c[2] * k), int(c[3] * k)))
    img = t.img.convert("RGB").crop((int(c[0] * k), int(c[1] * k), int(c[2] * k),
                                     int(c[3] * k))).resize(taille or (T, T), Image.LANCZOS)
    # netteté après réduction : les petits détails restent lisibles sur la DS
    return img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=45, threshold=2))


def boite_diff(a, b):
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 0 else 0)
    return d.getbbox()


def union_boites(boites):
    boites = [b for b in boites if b]
    if not boites:
        return (0, 0, 1, 1)
    return (min(b[0] for b in boites), min(b[1] for b in boites),
            max(b[2] for b in boites), max(b[3] for b in boites))


def rgb15(c):
    r, g, b = c
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10) | 0x8000


def generer():
    persos = PG.PERSOS
    tout = []          # par personnage : liste d'expressions (base, yeux[3], bouches[3])
    for p in persos:
        par_expr = []
        for e in EXPRESSIONS:
            base = portrait(p, e, 0, 0)
            ye = [base, portrait(p, e, 1, 0), portrait(p, e, 2, 0)]
            bo = [base, portrait(p, e, 0, 1), portrait(p, e, 0, 2)]
            par_expr.append((base, ye, bo))
        tout.append(par_expr)
        print("  portrait :", p["nom"], file=sys.stderr)

    c = ["// Généré automatiquement par outils/portraits.py — ne pas modifier",
         '#include "portraits.h"', ""]
    pal_lignes, rect_lignes, patch_lignes = [], [], []
    base_octets = bytearray()
    for i, (p, par_expr) in enumerate(zip(persos, tout)):
        # une palette de 256 couleurs commune à toutes les images du personnage
        bande = Image.new("RGB", (T * 15, T))
        for j, (base, ye, bo) in enumerate(par_expr):
            for k, im in enumerate([base, ye[1], ye[2]]):
                bande.paste(im, ((j * 3 + k) * T, 0))
        pal_img = bande.quantize(colors=256, method=Image.Quantize.MEDIANCUT,
                                 dither=Image.Dither.NONE)
        pal = pal_img.getpalette()[:768]
        pal += [0] * (768 - len(pal))
        couleurs = [tuple(pal[k * 3:k * 3 + 3]) for k in range(256)]
        pal_lignes.append("    { " + ", ".join("0x%04X" % rgb15(cc) for cc in couleurs) + " },")

        def indexer(im):
            return im.quantize(palette=pal_img, dither=Image.Dither.NONE)

        for j, (base, ye, bo) in enumerate(par_expr):
            qb = indexer(base)
            qy = [indexer(im) for im in ye]
            qm = [indexer(im) for im in bo]
            by = union_boites([boite_diff(qy[0].convert("RGB"), x.convert("RGB")) for x in qy[1:]])
            bm = union_boites([boite_diff(qm[0].convert("RGB"), x.convert("RGB")) for x in qm[1:]])
            if not (by[3] <= bm[1] or bm[3] <= by[1] or by[2] <= bm[0] or bm[2] <= by[0]):
                raise SystemExit("%s/%s : yeux et bouche se chevauchent" % (p["nom"], EXPRESSIONS[j]))
            base_octets.extend(bytes(qb.getdata()))   # v0.20 : dans NitroFS
            rect_lignes.append("    { {%d,%d,%d,%d}, {%d,%d,%d,%d} }," % (
                by[0], by[1], by[2] - by[0], by[3] - by[1], bm[0], bm[1], bm[2] - bm[0], bm[3] - bm[1]))
            for nom, qs, bb in (("y", qy, by), ("m", qm, bm)):
                for e in range(3):
                    morceau = list(qs[e].crop(bb).getdata())
                    patch_lignes.append("static const unsigned char pt_%d_%d_%s%d[] = { %s };" % (
                        i, j, nom, e, ",".join(str(v) for v in morceau)))
    nb = len(persos)
    ne = len(EXPRESSIONS)
    c.append("const unsigned short portraits_pal[%d][256] = {" % nb)
    c += pal_lignes + ["};", ""]
    # v0.20 : les images de base sont dans nitrofs/portraits.bin, dans l'ordre
    # [personnage][expression], PORTRAIT_T x PORTRAIT_T octets chacune
    import assets
    assets.ecrire_si_change(os.path.join(RACINE, "nitrofs", "portraits.bin"), bytes(base_octets))
    c.append("const PortraitRects portraits_rects[%d][%d] = {" % (nb, ne))
    for i in range(nb):
        c.append("  {")
        c += rect_lignes[i * ne:(i + 1) * ne]
        c.append("  },")
    c += ["};", ""]
    c += patch_lignes + [""]
    for nom in ("y", "m"):
        c.append("const unsigned char *const portraits_%s[%d][%d][3] = {" % (
            "yeux" if nom == "y" else "bouche", nb, ne))
        for i in range(nb):
            c.append("  { " + ", ".join("{ pt_%d_%d_%s0, pt_%d_%d_%s1, pt_%d_%d_%s2 }" % (
                i, j, nom, i, j, nom, i, j, nom) for j in range(ne)) + " },")
        c += ["};", ""]
    h = ["// Généré automatiquement par outils/portraits.py — ne pas modifier",
         "#pragma once", '#include "gfx_personnages.h"', "",
         "#define PORTRAIT_T %d" % T,
         "#define PORTRAIT_EXPR %d" % ne]
    for j, e in enumerate(EXPRESSIONS):
        h.append("#define EXPR_%s %d" % (e.upper(), j))
    h += ["", "typedef struct { unsigned char x, y, w, h; } PortraitRect;",
          "typedef struct { PortraitRect yeux, bouche; } PortraitRects;",
          "extern const unsigned short portraits_pal[PERSO_NB][256];",
          "// v0.20 : images de base dans nitro:/portraits.bin ([perso][expression], T*T octets)",
          "extern const PortraitRects portraits_rects[PERSO_NB][PORTRAIT_EXPR];",
          "// [personnage][expression][état] : 0 ouvert / fermée, 1 mi-clos / entrouverte, 2 fermé / ouverte",
          "extern const unsigned char *const portraits_yeux[PERSO_NB][PORTRAIT_EXPR][3];",
          "extern const unsigned char *const portraits_bouche[PERSO_NB][PORTRAIT_EXPR][3];"]
    import assets
    assets.ecrire_si_change(os.path.join(GEN, "portraits.c"), "\n".join(c) + "\n")
    assets.ecrire_si_change(os.path.join(GEN, "portraits.h"), "\n".join(h) + "\n")
    planche(tout)


def planche(tout):
    Z = 2
    persos = PG.PERSOS
    marge = 130
    W = marge + len(EXPRESSIONS) * (T * Z + 8) + 2 * (T * Z + 8) + 8
    H = len(persos) * (T * Z + 8) + 40
    im = Image.new("RGB", (W, H), (30, 32, 48))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    for j, e in enumerate(EXPRESSIONS + ["clignement", "parle"]):
        d.text((marge + j * (T * Z + 8) + T * Z // 2, 12), e, font=f, fill=(250, 220, 90), anchor="ma")
    for i, (p, par_expr) in enumerate(zip(persos, tout)):
        y = 36 + i * (T * Z + 8)
        d.text((8, y + T * Z // 2 - 8), p["nom"], font=f, fill=(230, 230, 240))
        imgs = [b for (b, _, _) in par_expr] + [par_expr[0][1][2], par_expr[0][2][2]]
        for j, x in enumerate(imgs):
            im.paste(x.resize((T * Z, T * Z), Image.NEAREST), (marge + j * (T * Z + 8), y))
    im.save(os.path.join(RACINE, "conception", "portraits_v0.10.png"))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "essai":
        noms = sys.argv[2:] or ["Xavier"]
        rang = []
        for p in PG.PERSOS:
            if p["nom"] in noms:
                rang.append(Image.new("RGB", (1, 1)))
                imgs = [portrait(p, e) for e in EXPRESSIONS] + [portrait(p, "neutre", 2, 0),
                                                               portrait(p, "neutre", 0, 2)]
                ligne = Image.new("RGB", (len(imgs) * (T * 3 + 6), T * 3), (30, 30, 40))
                for j, x in enumerate(imgs):
                    ligne.paste(x.resize((T * 3, T * 3), Image.NEAREST), (j * (T * 3 + 6), 0))
                rang[-1] = ligne
        tot = Image.new("RGB", (rang[0].width, sum(r.height + 6 for r in rang)), (30, 30, 40))
        y = 0
        for r in rang:
            tot.paste(r, (0, y))
            y += r.height + 6
        tot.save("/tmp/essai_portraits.png")
    else:
        # ne régénère que si les dessins ont changé (la génération prend une minute)
        import hashlib
        h = hashlib.sha1()
        for f in ("portraits.py", "dessin.py", "personnages.py"):
            h.update(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), "rb").read())
        empreinte = h.hexdigest()
        marque = os.path.join(GEN, "portraits.empreinte")
        if (os.path.exists(marque) and open(marque).read() == empreinte
                and os.path.exists(os.path.join(GEN, "portraits.c"))
                and os.path.exists(os.path.join(RACINE, "nitrofs", "portraits.bin"))):
            sys.exit(0)
        generer()
        open(marque, "w").write(empreinte)

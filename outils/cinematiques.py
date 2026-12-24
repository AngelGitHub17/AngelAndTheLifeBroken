#!/usr/bin/env python3
"""Cinématiques : images détaillées plein écran (écran du haut) des grands moments.

Chaque image illustre un événement qui est DÉJÀ dans l'histoire (chapitre 1) ;
rien n'est ajouté au scénario. Les éléments visuels non décrits dans les fiches
(décor de la prison, aspect de la Carte de Téléportation...) sont des PROPOSITIONS.

Dans le jeu, l'image est animée : panoramique, lueurs qui pulsent (couleurs 224 à
255 de la palette), particules (âmes, ombres, étincelles), secousses et fondus.

Produit :
  source/gen/cinematiques.c / .h
  conception/cinematiques_v0.10.png      planche de toutes les cinématiques
"""
import hashlib
import math
import os
import random
import numpy as np
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from dessin import (Toile, melange, assombrir, eclaircir, teinter, chemin, lisse,
                    lisse_ouvert, ellipse_pts, meche, CONTOUR)
import personnages as PG
import portraits as PO

RACINE = PG.RACINE
GEN = os.path.join(RACINE, "source", "gen")
H = 192
PERSO = {p["nom"]: p for p in PG.PERSOS}

# Types d'animation reconnus par le jeu (source/cinematique.c)
PART_AUCUNE, PART_AMES, PART_OMBRES, PART_RUNES, PART_POUSSIERE, PART_ETINCELLES, PART_PLUIE = range(7)


# --------------------------------------------------------------------------
# Outils communs
# --------------------------------------------------------------------------
class Scene:
    """Une toile + un masque de « lueur » : les pixels lumineux magiques qui
    pulseront dans le jeu."""

    def __init__(self, w, k=3):
        self.t = Toile(w, H, k)
        self.lueur = Image.new("L", self.t.img.size, 0)

    def marquer_lueur(self, m, force=255):
        if force < 255:
            m = m.point(lambda v: v * force // 255)
        self.lueur = ImageChops.lighter(self.lueur, m)


def etoiles(t, n, y_max, graine=3, couleur=(255, 255, 255)):
    rnd = random.Random(graine)
    for _ in range(n):
        x, y = rnd.uniform(0, t.w), rnd.uniform(0, y_max) ** 1.15 / y_max ** 0.15
        r = rnd.choice((0.35, 0.45, 0.6, 0.9))
        t.ellipse(x, y, r, r, couleur, contour=None, opacite=rnd.uniform(0.4, 1))


def vignette(t, force=0.55):
    W, Hh = t.img.size
    m = Image.new("L", (W, Hh), 0)
    ImageDraw.Draw(m).ellipse((-W * 0.15, -Hh * 0.2, W * 1.15, Hh * 1.2), fill=255)
    m = ImageChops.invert(m.filter(ImageFilter.GaussianBlur(W * 0.08)))
    t.poser(t.couche_unie((6, 4, 14)), m, force)


def silhouette_dos(t, x, sol, haut, p, style, rim=(120, 220, 255), large=1.0):
    """Personnage vu de dos, en contre-jour (lumière devant lui) : forme sombre teintée
    de ses couleurs, liseré de lumière sur les bords."""
    k = haut / 100.0            # 100 unités = hauteur totale
    def P(px, py):
        return (x + px * k * large, sol - (100 - py) * k)
    sombre = (16, 18, 34)
    ch = melange(assombrir(p["cheveux"], 0.45), sombre, 0.35)
    vet = melange(p.get("manteau", p["haut"]), sombre, 0.72)
    pan = melange(p["pantalon"], sombre, 0.6)
    polys = []
    # jambes
    for s in (-1, 1):
        polys.append((lisse_ouvert([P(s * 2.5, 58), P(s * 8, 58), P(s * 7.5, 80), P(s * 7, 99)], 6)
                      + [P(s * 2.8, 99), P(s * 3, 80)], pan))
    epaule = 12.5 if style != "fille" else 11
    taille_ = 9.5 if style != "fille" else 8
    if style == "manteau":
        tronc = lisse_ouvert([P(-5, 17.5), P(-epaule, 21), P(-epaule - 1.5, 30), P(-14, 55), P(-18, 88)], 6) + \
            [P(18, 88)] + lisse_ouvert([P(14, 55), P(epaule + 1.5, 30), P(epaule, 21), P(5, 17.5)], 6)
    else:
        tronc = lisse_ouvert([P(-5, 17.5), P(-epaule, 21.5), P(-epaule, 30), P(-taille_, 50), P(-12, 62)], 6) + \
            [P(12, 62)] + lisse_ouvert([P(taille_, 50), P(epaule, 30), P(epaule, 21.5), P(5, 17.5)], 6)
    polys.append((tronc, vet))
    # bras le long du corps
    for s in (-1, 1):
        polys.append((lisse_ouvert([P(s * (epaule - 2), 22), P(s * (epaule + 2.5), 28),
                                    P(s * (epaule + 2), 46), P(s * (epaule + 1), 58)], 6)
                      + lisse_ouvert([P(s * (epaule - 2.5), 58), P(s * (epaule - 2), 44),
                                      P(s * (epaule - 3), 30)], 6), vet))
    # cou
    polys.append(([P(-3.5, 14), P(3.5, 14), P(4, 19), P(-4, 19)], melange(p["peau"], sombre, 0.6)))
    # tête et cheveux (vus de dos : la chevelure entière)
    tete = ellipse_pts(*P(0, 11), 8 * k * large, 9 * k, 24)[:-1]
    polys.append((tete, ch))
    coif = p.get("_coiffure")
    if coif == "pointes":
        for a in range(-4, 5):
            ang = math.radians(-90 + a * 22)
            bx, by = P(7 * math.cos(ang), 11 + 7 * math.sin(ang))
            tx, ty = P(14 * math.cos(ang), 11 + 13 * math.sin(ang))
            polys.append((meche(bx, by, tx, ty, 5 * k), ch))
    elif coif == "decoiffe":
        for a in range(-4, 5):
            ang = math.radians(-90 + a * 25)
            bx, by = P(6 * math.cos(ang), 11 + 6 * math.sin(ang))
            tx, ty = P(11 * math.cos(ang + 0.2), 11 + 11 * math.sin(ang + 0.2))
            polys.append((meche(bx, by, tx, ty, 5 * k), ch))
    elif coif == "long":
        polys.append(([P(-9, 8), P(9, 8), P(10, 45), P(-10, 45)], ch))
    elif coif == "attache":
        polys.append((meche(*P(0, 16), *P(1, 48), 6 * k, 1), ch))
        polys.append(([P(-2.5, 17), P(2.5, 17), P(2.5, 19.5), P(-2.5, 19.5)], PG.OR))
    elif coif == "soigne":
        polys.append(([P(-8.5, 9), P(8.5, 9), P(8, 19), P(-8, 19)], ch))
    elif coif == "court":
        for a in range(-5, 6):
            ang = math.radians(-90 + a * 20)
            bx, by = P(6.5 * math.cos(ang), 11 + 7 * math.sin(ang))
            tx, ty = P(10 * math.cos(ang + 0.25), 12 + 9.5 * math.sin(ang + 0.25))
            polys.append((meche(bx, by, tx, ty, 4.5 * k), ch))
        polys.append(([P(-8, 10), P(8, 10), P(7.5, 18), P(-7.5, 18)], ch))
    masques = []
    for pts, c in polys:
        masques.append(t.forme(pts, c, contour=None))
    m = t.union(*masques)
    # liseré de lumière (contre-jour) : bord du haut et des côtés
    bord = ImageChops.subtract(m, m.transform(m.size, Image.AFFINE, (1, 0, 0, 0, 1, -3 * t.k)))
    bord = bord.filter(ImageFilter.GaussianBlur(t.k * 0.6))
    t.poser(t.couche_unie(rim), bord, 0.75)
    return m


# --------------------------------------------------------------------------
# 1. Arrivée devant la prison des âmes
# --------------------------------------------------------------------------
def prison_arrivee():
    W = 320
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    # ciel du crépuscule
    t.poser(t.couche_degrade((22, 18, 58), (238, 132, 108), 0, 120), plein)
    t.poser(t.couche_degrade((22, 18, 58), (120, 70, 140), 0, 70), plein, 0.5)
    etoiles(t, 90, 60)
    t.ellipse(262, 26, 11, 11, (255, 244, 214), contour=None)
    t.lueur(ellipse_pts(262, 26, 11, 11), (90, 70, 50), 8)
    rnd = random.Random(7)
    for i in range(7):   # nuages étirés
        y = 40 + i * 9
        x = rnd.uniform(-40, W)
        t.flou_couche(ellipse_pts(x, y, rnd.uniform(40, 80), rnd.uniform(2.5, 5)),
                      melange((250, 170, 150), (90, 60, 120), i / 7), 3, 0.45)
    # montagnes lointaines
    pts = [(0, 118)]
    for x in range(0, W + 20, 20):
        pts.append((x, 104 + 10 * math.sin(x * 0.04) + rnd.uniform(-4, 4)))
    pts += [(W, 130), (0, 130)]
    t.forme(pts, (70, 52, 96), contour=None)
    t.poser(t.couche_degrade((96, 62, 110), (54, 40, 80), 100, 130), t.masque(pts), 0.7)

    # forteresse (silhouette sombre, détails discrets)
    mur = (34, 30, 56)
    mur_clair = (58, 50, 86)
    cx = 160
    formes = []
    formes.append([(cx - 112, 140), (cx - 112, 84), (cx + 112, 84), (cx + 112, 140)])       # rempart
    for dx, w, h in ((-108, 22, 58), (108, 22, 58), (-62, 26, 80), (62, 26, 80), (0, 46, 102)):
        x0, x1, y0 = cx + dx - w / 2, cx + dx + w / 2, 140 - h
        formes.append([(x0, 140), (x0, y0), (x1, y0), (x1, 140)])
        formes.append([(x0 - 3, y0), (cx + dx, y0 - w * 1.15), (x1 + 3, y0)])          # toit pointu
    ms = [t.forme(f, mur, contour=None) for f in formes]
    mf = t.union(*ms)
    t.poser(t.couche_degrade(mur_clair, (20, 18, 36), 30, 140), mf, 0.6)
    # créneaux du rempart
    for x in range(cx - 112, cx + 112, 8):
        t.forme([(x, 84), (x, 80), (x + 4.5, 80), (x + 4.5, 84)], mur, contour=None)
    # pierres : assises et joints décalés, texture
    for y in range(88, 140, 6):
        t.trait([(cx - 112, y), (cx + 112, y)], (28, 24, 46), 0.4, clip=mf, opacite=0.6)
        dec = 0 if (y // 6) % 2 else 5
        for x in range(cx - 112 + dec, cx + 112, 10):
            t.trait([(x, y), (x, y + 6)], (28, 24, 46), 0.3, clip=mf, opacite=0.45)
    t.grain(7, 21, masque=mf)
    # lierre sombre qui grimpe sur le rempart
    rnd2 = random.Random(3)
    for x0 in (cx - 100, cx - 40, cx + 30, cx + 92):
        y = 140
        x = x0
        for _ in range(9):
            nx, ny = x + rnd2.uniform(-3, 3), y - rnd2.uniform(3, 6)
            t.trait([(x, y), (nx, ny)], (30, 52, 40), 0.6, clip=mf)
            t.ellipse(nx, ny, 1.3, 0.9, (40, 70, 52), contour=None, clip=mf, opacite=0.9)
            x, y = nx, ny
    # fenêtres : lumière bleutée des âmes (lueur animée)
    lum = (130, 220, 255)
    for (x, y) in ((cx - 62, 78), (cx + 62, 78), (cx - 62, 98), (cx + 62, 98), (cx, 56),
                   (cx - 10, 74), (cx + 10, 74), (cx - 108, 100), (cx + 108, 100), (cx - 85, 104),
                   (cx + 85, 104), (cx - 35, 104), (cx + 35, 104)):
        f = [(x - 2, y + 6), (x - 2, y), (x, y - 2.5), (x + 2, y), (x + 2, y + 6)]
        m = t.forme(f, lum, contour=None)
        sc.marquer_lueur(m)
        t.lueur(f, (40, 90, 130), 3)
    # grand portail scellé (validé : « parvis et grand portail scellé »)
    port = chemin(((cx - 20, 140), (cx - 20, 112), (cx - 20, 98), (cx, 96)),
                  ((cx, 96), (cx + 20, 98), (cx + 20, 112), (cx + 20, 140)), n=16)
    mp = t.forme(port, (24, 20, 40), contour=(14, 12, 24), ep=1.2)
    t.poser(t.couche_degrade((60, 70, 130), (24, 20, 40), 96, 140), mp, 0.6)
    t.trait([(cx, 97), (cx, 140)], (14, 12, 24), 0.8)
    # cercle de runes du sceau
    cercle = Image.new("L", t.img.size, 0)
    d = ImageDraw.Draw(cercle)
    k = t.k
    for r_, ep in ((15, 1.0), (11.5, 0.6)):
        d.ellipse(((cx - r_) * k, (120 - r_) * k, (cx + r_) * k, (120 + r_) * k), outline=255,
                  width=int(ep * k))
    for i in range(12):
        a = i * math.pi / 6
        x0, y0 = cx + 12.2 * math.cos(a), 120 + 12.2 * math.sin(a)
        d.line([(x0 * k, y0 * k), ((x0 + 2 * math.cos(a + 1.3)) * k, (y0 + 2 * math.sin(a + 1.3)) * k)],
               fill=255, width=int(0.7 * k))
    for a in range(5):    # étoile intérieure
        a0, a1 = math.radians(-90 + a * 144), math.radians(-90 + (a + 1) * 144)
        d.line([((cx + 10 * math.cos(a0)) * k, (120 + 10 * math.sin(a0)) * k),
                ((cx + 10 * math.cos(a1)) * k, (120 + 10 * math.sin(a1)) * k)], fill=255,
               width=int(0.6 * k))
    t.poser(t.couche_unie((170, 240, 255)), cercle)
    sc.marquer_lueur(cercle.filter(ImageFilter.MaxFilter(5)))
    t.lueur(cercle, (60, 160, 220), 4, 1.4)

    # parvis en perspective
    sol = [(0, 140), (W, 140), (W, H), (0, H)]
    ms = t.forme(sol, (64, 58, 84), contour=None)
    t.poser(t.couche_degrade((92, 98, 140), (40, 34, 56), 140, H), ms)
    for i in range(-14, 15):
        x0 = cx + i * 8
        t.trait([(x0, 140), (cx + i * 40, H)], (40, 36, 58), 0.6, opacite=0.8)
    y = 142.0
    e = 2.0
    while y < H:
        t.trait([(0, y), (W, y)], (40, 36, 58), 0.6, opacite=0.8)
        y += e
        e *= 1.35
    # lumière du portail sur le parvis
    t.flou_couche(ellipse_pts(cx, 150, 70, 14), (110, 180, 230), 10, 0.5, clip=ms)
    # brume basse qui s'étire devant la forteresse
    for i in range(5):
        t.flou_couche(ellipse_pts(40 + i * 60, 141 + (i % 2) * 3, 50, 4), (150, 150, 190), 3, 0.25)
    t.grain(5, 22, masque=ms)
    # statues de chaque côté du chemin
    for s in (-1, 1):
        x = cx + s * 58
        t.forme([(x - 6, 152), (x + 6, 152), (x + 5, 145), (x - 5, 145)], (44, 40, 62), contour=None)
        t.forme(lisse([(x - 3, 145), (x - 4, 128), (x, 121), (x + 4, 128), (x + 3, 145)], 6),
                (52, 48, 74), contour=None)
        t.ellipse(x, 119, 2.6, 2.8, (52, 48, 74), contour=None)
    # la classe, vue de dos, en contre-jour
    rim = (150, 225, 255)
    sol_y = 200
    for nom, x, hh, style, coif in (("Léo", 104, 76, "eleve", "decoiffe"),
                                     ("Kaël", 128, 78, "eleve", "soigne"),
                                     ("Xavier", 160, 98, "manteau", "attache"),
                                     ("Élina", 193, 75, "fille", "long"),
                                     ("Noam", 218, 78, "eleve", "long"),
                                     ("Soren", 242, 76, "eleve", "pointes")):
        p = dict(PERSO[nom])
        p["_coiffure"] = coif
        silhouette_dos(t, x, sol_y + (6 if nom != "Xavier" else 2), hh, p, style, rim)
    vignette(t, 0.45)
    return sc, dict(pan=1, particules=PART_AMES, pulse=1)


# --------------------------------------------------------------------------
# 2. Évasion de Nox : la barrière de la cellule se brise
# --------------------------------------------------------------------------
def nox_evasion():
    W = 256
    sc = Scene(W)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_radiale((46, 38, 70), (8, 6, 16), 128, 90, 160), plein)
    # murs de pierre de la cellule
    rnd = random.Random(11)
    for row in range(0, 150, 14):
        off = (row // 14) % 2 * 18
        for x in range(-36 + off, W, 36):
            pierre = [(x + 1, row + 1), (x + 35, row + 1), (x + 35, row + 13), (x + 1, row + 13)]
            c = melange((44, 38, 64), (26, 22, 40), rnd.random())
            t.forme(pierre, c, contour=(16, 14, 26), ep=0.8)
    t.grain(5, 2)
    # sol
    sol = [(0, 150), (W, 150), (W, H), (0, H)]
    ms = t.forme(sol, (30, 26, 44), contour=None)
    t.poser(t.couche_degrade((54, 46, 76), (14, 12, 22), 150, H), ms)
    # Nox derrière la barrière : son portrait détaillé, éclairé en violet par en dessous
    nox = PERSO["Nox"]
    cx = 128
    lueur_yeux = []

    def sans_fond(tt):
        pass

    def yeux_luisants(tt):
        tt.poser(tt.couche_degrade((20, 10, 40), (170, 110, 220), 30, 100),
                 tt.img.getchannel("A"), 0.35)
        for s_ in (-1, 1):
            e = ellipse_pts(50 + s_ * 9.6, 51.5, 2.2, 2.6, 16)
            tt.lueur(e, (110, 40, 150), 1.4, 1.3)
            lueur_yeux.append(tt.masque(e))

    # ombres qui s'échappent autour de lui (magie des ombres, reflets violet sombre)
    for i in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        r0, r1 = rnd.uniform(20, 30), rnd.uniform(50, 95)
        r0 += 30
        r1 += 30
        bx, by = cx + r0 * math.cos(a), 110 + r0 * math.sin(a) * 0.9
        tx, ty = cx + r1 * math.cos(a), 110 + r1 * math.sin(a) * 0.7
        pts = meche(bx, by, tx, ty, rnd.uniform(5, 10), rnd.uniform(-6, 6))
        t.forme(pts, (20, 8, 30), contour=None, opacite=0.85)
        t.trait_effile(lisse_ouvert([(bx, by), ((bx + tx) / 2, (by + ty) / 2 + 2), (tx, ty)]),
                       (120, 60, 170), 1.2, 0.1, opacite=0.6)
    buste = PO.portrait(nox, "sourire", 0, 0, k=6, cadrage=(0, 0, 100, 100), taille="rgba",
                        fond_fn=sans_fond, avant_fn=yeux_luisants)
    taille_buste = 118
    b2 = buste.resize((taille_buste * t.k, taille_buste * t.k), Image.LANCZOS)
    ox, oy = cx - taille_buste / 2, 24
    # long manteau noir sous le buste
    corps = lisse_ouvert([(cx - 20, oy + 88), (cx - 44, oy + 98), (cx - 56, 150), (cx - 64, 175)], 6) + \
        lisse_ouvert([(cx + 64, 175), (cx + 56, 150), (cx + 44, oy + 98), (cx + 20, oy + 88)], 6)
    t.forme(corps, (14, 12, 20), contour=None)
    # le bas du buste se fond dans l'ombre du manteau
    a_ = b2.getchannel("A")
    fondu = Image.new("L", b2.size, 0)
    hb = b2.size[1]
    fondu.putdata([255 if y < hb * 0.8 else int(255 * (1 - (y - hb * 0.8) / (hb * 0.2)))
                   for y in range(hb) for _ in range(b2.size[0])]) if False else None
    col = Image.new("L", (1, hb))
    col.putdata([255 if y < hb * 0.78 else max(0, int(255 * (1 - (y - hb * 0.78) / (hb * 0.2))))
                 for y in range(hb)])
    b2.putalpha(ImageChops.multiply(a_, col.resize(b2.size)))
    t.img.paste(b2, (int(ox * t.k), int(oy * t.k)), b2)
    for m in lueur_yeux:
        mm = Image.new("L", t.img.size, 0)
        mm.paste(m.resize((taille_buste * t.k, taille_buste * t.k)), (int(ox * t.k), int(oy * t.k)))
        sc.marquer_lueur(mm.point(lambda v: 255 if v > 120 else 0))
    # la barrière magique : grille lumineuse fissurée
    bar = Image.new("L", t.img.size, 0)
    d = ImageDraw.Draw(bar)
    k = t.k
    for x in range(14, W, 22):
        d.line([(x * k, 20 * k), (x * k, 160 * k)], fill=200, width=int(1.2 * k))
    for y in range(26, 160, 26):
        d.line([(10 * k, y * k), ((W - 10) * k, y * k)], fill=120, width=int(0.6 * k))
    # trou au centre là où il traverse
    trou = t.masque(lisse([(cx - 50, 40), (cx, 18), (cx + 52, 44), (cx + 58, 110), (cx + 40, 160),
                           (cx - 40, 160), (cx - 58, 110)], 10))
    bar = ImageChops.subtract(bar, trou)
    t.poser(t.couche_unie((160, 230, 255)), bar)
    sc.marquer_lueur(bar.filter(ImageFilter.MaxFilter(3)))
    t.lueur(bar, (40, 110, 170), 3, 1.2)
    # fissures et éclats sur le bord du trou
    for i in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        x0, y0 = cx + 55 * math.cos(a), 92 + 68 * math.sin(a)
        pts = [(x0, y0)]
        for _ in range(4):
            x0 += 6 * math.cos(a) + rnd.uniform(-3, 3)
            y0 += 6 * math.sin(a) + rnd.uniform(-3, 3)
            pts.append((x0, y0))
        m = Image.new("L", t.img.size, 0)
        ImageDraw.Draw(m).line([(x * k, y * k) for x, y in pts], fill=255, width=int(0.8 * k))
        t.poser(t.couche_unie((220, 250, 255)), m)
        sc.marquer_lueur(m)
    for i in range(18):   # éclats de barrière projetés
        x, y = rnd.uniform(20, W - 20), rnd.uniform(20, 170)
        if abs(x - cx) < 56 and 22 < y < 160:
            continue
        s = rnd.uniform(1.5, 3.5)
        e = [(x, y - s), (x + s * 0.6, y), (x, y + s * 1.3), (x - s * 0.7, y + 0.2)]
        m = t.forme(e, (190, 240, 255), contour=None)
        sc.marquer_lueur(m)
    vignette(t, 0.6)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=2)


# --------------------------------------------------------------------------
# 3 et 4. Gros plans réalisés avec le moteur des portraits
# --------------------------------------------------------------------------
CADRE_GROS_PLAN = (9, 21, 91, 82.5)     # 82 x 61.5 unités = 4/3


def gros_plan(nom, expr, fond_fn, avant_fn, yeux=0):
    img = PO.portrait(PERSO[nom], expr, yeux, 0, k=10, cadrage=CADRE_GROS_PLAN, taille=(256, H),
                      fond_fn=fond_fn, avant_fn=avant_fn)
    return img


def nox_menace():
    rnd = random.Random(5)
    lueurs = []

    def fond(t):
        plein = Image.new("L", t.img.size, 255)
        t.poser(t.couche_radiale((60, 30, 80), (4, 2, 10), 50, 50, 70), plein)
        for i in range(26):    # volutes d'ombre derrière lui
            a = rnd.uniform(0, 2 * math.pi)
            bx, by = 50 + 20 * math.cos(a), 50 + 20 * math.sin(a)
            tx, ty = 50 + 70 * math.cos(a), 50 + 60 * math.sin(a)
            t.forme(meche(bx, by, tx, ty, rnd.uniform(6, 14), rnd.uniform(-10, 10)), (8, 2, 14),
                    contour=None, opacite=0.8)
            t.trait_effile(lisse_ouvert([(bx, by), ((bx + tx) / 2 + 3, (by + ty) / 2), (tx, ty)]),
                           (110, 50, 150), 0.6, 0.05, opacite=0.6)

    def avant(t):
        # lumière violette par en dessous et regard qui luit (yeux violet très foncé)
        t.flou_couche(ellipse_pts(50, 95, 50, 18), (120, 50, 160), 10, 0.35)
        for s in (-1, 1):
            m = t.masque(ellipse_pts(50 + s * 9.6, 51, 2.0, 2.4, 16))
            t.lueur(m, (90, 30, 120), 1.6, 1.2)
            lueurs.append(m)

    img = gros_plan("Nox", "sourire", fond, avant)
    sc = Scene(256, 1)
    sc.t.img = img.convert("RGBA")
    for m in lueurs:   # yeux qui luisent : passent dans la plage animée
        r = m.crop((int(CADRE_GROS_PLAN[0] * 10), int(CADRE_GROS_PLAN[1] * 10),
                    int(CADRE_GROS_PLAN[2] * 10), int(CADRE_GROS_PLAN[3] * 10))).resize((256, H))
        sc.marquer_lueur(r.point(lambda v: 255 if v > 90 else 0))
    vignette(sc.t, 0.5)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def seth_cellule():
    def fond(t):
        plein = Image.new("L", t.img.size, 255)
        t.poser(t.couche_radiale((96, 70, 60), (16, 12, 20), 30, 30, 90), plein)
        rnd = random.Random(4)
        for row in range(0, 100, 9):
            off = (row // 9) % 2 * 10
            for x in range(-20 + off, 100, 20):
                c = melange((70, 56, 60), (36, 30, 40), rnd.random())
                t.forme([(x + 0.5, row + 0.5), (x + 19.5, row + 0.5), (x + 19.5, row + 8.5),
                         (x + 0.5, row + 8.5)], c, contour=(22, 18, 26), ep=0.4, opacite=0.7)
        # fenêtre étroite : rai de lumière chaude
        t.forme([(14, 0), (22, 0), (52, 100), (36, 100)], (255, 210, 150), contour=None, opacite=0.12)

    barreaux = []

    def avant(t):
        # barrière magique de la cellule (barreaux de lumière) devant lui
        for x in (14, 31, 69, 86):
            m = t.masque([(x - 1.1, 0), (x + 1.1, 0), (x + 1.1, 100), (x - 1.1, 100)])
            t.lueur(m, (60, 140, 200), 2.2, 1.0)
            t.poser(t.couche_unie((190, 240, 255)), m)
            barreaux.append(m)

    img = gros_plan("Seth", "sourire", fond, avant)
    sc = Scene(256, 1)
    sc.t.img = img.convert("RGBA")
    for m in barreaux:
        r = m.crop((int(CADRE_GROS_PLAN[0] * 10), int(CADRE_GROS_PLAN[1] * 10),
                    int(CADRE_GROS_PLAN[2] * 10), int(CADRE_GROS_PLAN[3] * 10))).resize((256, H))
        sc.marquer_lueur(r.point(lambda v: 255 if v > 60 else 0))
    vignette(sc.t, 0.45)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


# --------------------------------------------------------------------------
# 5. Le scellement : Noam scelle les pouvoirs de Seth
# --------------------------------------------------------------------------
def figure_face(t, cx, sol, hauteur, p, lumiere=(255, 210, 120)):
    """Personnage debout de face, éclairé par en dessous (cercle de runes).
    La tête est son portrait détaillé (yeux fermés : il accepte le sceau)."""
    k = hauteur / 100.0
    def P(x, y):
        return (cx + x * k, sol - (100 - y) * k)
    peau = p["peau"]
    haut = p["haut"]
    pan = p["pantalon"]
    ms = []
    for s_ in (-1, 1):
        jambe = lisse_ouvert([P(s_ * 1.5, 55), P(s_ * 8.5, 55), P(s_ * 8, 76), P(s_ * 7.5, 96)], 6) + \
            lisse_ouvert([P(s_ * 3, 96), P(s_ * 3, 76), P(s_ * 1, 60)], 6)
        ms.append(t.forme(jambe, pan, ep=0.6))
        ms.append(t.forme(lisse([P(s_ * 2.5, 95), P(s_ * 8.5, 95), P(s_ * 10, 99.5), P(s_ * 2, 99.5)], 4),
                          (34, 28, 36), ep=0.6))
    tronc = lisse_ouvert([P(-4, 18), P(-12, 21), P(-13, 30), P(-10.5, 45), P(-11.5, 58)], 6) + \
        [P(11.5, 58)] + lisse_ouvert([P(10.5, 45), P(13, 30), P(12, 21), P(4, 18)], 6)
    mt = t.forme(tronc, haut, ep=0.7)
    t.poser(t.couche_degrade(eclaircir(haut, 0.2), assombrir(haut, 0.6), cx - 12 * k, 0, cx + 12 * k, 0), mt, 0.7)
    ms.append(mt)
    t.forme([P(-4.5, 18.5), P(4.5, 18.5), P(0, 27)], p.get("chemise", (62, 62, 72)), ep=0.5)
    t.forme([P(-3, 18.5), P(3, 18.5), P(0, 23.5)], peau, contour=None)
    for s_ in (-1, 1):
        bras = lisse_ouvert([P(s_ * 11, 21), P(s_ * 15.5, 27), P(s_ * 16, 42), P(s_ * 15.5, 53)], 6) + \
            lisse_ouvert([P(s_ * 12, 53), P(s_ * 12.5, 42), P(s_ * 11, 30)], 6)
        ms.append(t.forme(bras, haut, ep=0.6))
        ms.append(t.forme(ellipse_pts(*P(s_ * 14, 56), 2.3 * k, 3 * k, 14)[:-1], peau, ep=0.5))
    ms.append(t.forme([P(-2.8, 13), P(2.8, 13), P(3.2, 19), P(-3.2, 19)], peau, ep=0.5))
    # tête : portrait détaillé réduit (cadrage sur la tête seule)
    tete = PO.portrait(p, "sourire", 2, 0, k=6, cadrage=(20, 8, 80, 72), taille="rgba",
                       fond_fn=lambda tt: None)
    # on retire le buste du portrait (sous le menton) : la tête seule
    hb = tete.size[1]
    col = Image.new("L", (1, hb))
    col.putdata([255 if y < hb * 0.86 else 0 for y in range(hb)])
    tete.putalpha(ImageChops.multiply(tete.getchannel("A"), col.resize(tete.size)))
    larg = 30 * k
    th = larg * 64 / 60
    tete = tete.resize((int(larg * t.k), int(th * t.k)), Image.LANCZOS)
    hx, hy = P(0, 0)
    corps = t.union(*ms)
    # éclairage par en dessous : le bas du corps est doré, le haut plus sombre
    t.poser(t.couche_degrade((40, 30, 50), lumiere, sol - 100 * k, sol), corps, 0.35)
    pos = (int((hx - larg / 2) * t.k), int((hy - th * 0.30) * t.k))
    t.img.paste(tete, pos, tete)
    mh = Image.new("L", t.img.size, 0)
    mh.paste(tete.getchannel("A"), pos)
    t.poser(t.couche_degrade((255, 200, 120), (255, 200, 120), 0, 1), mh, 0.12)
    return t.union(corps, mh)


def scellement():
    W = 256
    sc = Scene(W)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((14, 12, 30), (40, 30, 54), 0, 120), plein)
    # piliers de la salle des sceaux
    for x in (24, 74, 182, 232):
        w = 22 if x in (24, 232) else 14
        m = t.forme([(x - w / 2, 0), (x + w / 2, 0), (x + w / 2, 132), (x - w / 2, 132)], (46, 40, 66),
                    contour=(20, 18, 30), ep=0.8)
        t.poser(t.couche_degrade((70, 62, 96), (22, 20, 34), x - w / 2, 0, x + w / 2, 0), m, 0.7)
        t.forme([(x - w / 2 - 3, 0), (x + w / 2 + 3, 0), (x + w / 2 + 3, 8), (x - w / 2 - 3, 8)],
                (60, 54, 84), contour=(20, 18, 30), ep=0.6)
    # sol en perspective
    sol = [(0, 128), (W, 128), (W, H), (0, H)]
    msol = t.forme(sol, (40, 34, 56), contour=None)
    t.poser(t.couche_degrade((58, 50, 80), (18, 14, 28), 128, H), msol)
    cx, cy = 128, 160
    # cercle de runes au sol (ellipse vue en perspective)
    cercle = Image.new("L", t.img.size, 0)
    d = ImageDraw.Draw(cercle)
    k = t.k
    for rx, ep in ((86, 1.4), (76, 0.8), (50, 1.0)):
        ry = rx * 0.28
        d.ellipse(((cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k), outline=255,
                  width=int(ep * k))
    rnd = random.Random(9)
    for i in range(28):            # petites runes entre les deux cercles extérieurs
        a = i * 2 * math.pi / 28
        x, y = cx + 81 * math.cos(a), cy + 81 * 0.28 * math.sin(a)
        for _ in range(2):
            dx, dy = rnd.uniform(-2.2, 2.2), rnd.uniform(-1, 1)
            d.line([(x * k, y * k), ((x + dx) * k, (y + dy) * k)], fill=255, width=int(0.6 * k))
    for a in range(6):             # hexagramme intérieur
        a0, a1 = math.radians(a * 60), math.radians(a * 60 + 120)
        d.line([((cx + 50 * math.cos(a0)) * k, (cy + 14 * math.sin(a0)) * k),
                ((cx + 50 * math.cos(a1)) * k, (cy + 14 * math.sin(a1)) * k)], fill=255,
               width=int(0.7 * k))
    or_ = (255, 220, 130)
    t.flou_couche(ellipse_pts(cx, cy, 90, 26), (200, 150, 60), 6, 0.5)
    t.poser(t.couche_unie(or_), cercle)
    sc.marquer_lueur(cercle.filter(ImageFilter.MaxFilter(5)))
    t.lueur(cercle, (180, 120, 40), 3, 1.3)
    # colonne de lumière qui monte du cercle
    col = [(cx - 50, cy), (cx + 50, cy), (cx + 40, 0), (cx - 40, 0)]
    mcol = t.masque(col).filter(ImageFilter.GaussianBlur(10 * k))
    grad = t.couche_degrade((0, 0, 0), (255, 255, 255), 0, cy).convert("L")
    t.poser(t.couche_unie((255, 220, 150)), ImageChops.multiply(mcol, grad), 0.5)
    # Seth au centre du cercle, yeux fermés : il accepte le sceau
    seth = PERSO["Seth"]
    ms = figure_face(t, cx, cy + 2, 128, seth)
    t.lueur(ms, (120, 80, 20), 2, 0.5)
    # Noam au premier plan, de dos, la main tendue vers le cercle
    noam = dict(PERSO["Noam"])
    noam["_coiffure"] = "long"
    mn = silhouette_dos(t, 210, 214, 120, noam, "eleve", rim=(255, 210, 140), large=1.05)
    bras = [(196, 132), (204, 128), (176, 106), (168, 104), (164, 108), (172, 112)]
    t.forme(bras, (24, 26, 50), contour=None)
    t.ellipse(166, 106, 3.5, 3, (40, 30, 30), contour=None)
    main = ellipse_pts(166, 106, 6, 6, 20)[:-1]
    t.lueur(main, (200, 150, 60), 4, 1.2)
    sc.marquer_lueur(t.masque(ellipse_pts(166, 106, 3, 3, 12)[:-1]))
    vignette(t, 0.5)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=3)


# --------------------------------------------------------------------------
# 6. La Carte de Téléportation vers Angel (aspect : PROPOSITION)
# --------------------------------------------------------------------------
def carte_teleportation():
    def fond(t):
        plein = Image.new("L", t.img.size, 255)
        t.poser(t.couche_radiale((90, 74, 110), (14, 10, 24), 60, 40, 90), plein)

    carte_m = []

    def avant(t):
        # la main de Seth tient la carte en bas à droite, devant son visage
        peau = PERSO["Seth"]["peau"]
        cx, cy = 79, 66
        carte = [(cx - 9, cy - 13), (cx + 9, cy - 15), (cx + 11, cy + 12), (cx - 7, cy + 14)]
        t.lueur(carte, (120, 90, 170), 3, 1.0)
        mc = t.forme(carte, (40, 30, 92), contour=(250, 210, 120), ep=0.9)
        t.poser(t.couche_degrade((70, 56, 150), (24, 18, 60), cx - 9, cy - 15, cx + 11, cy + 14), mc)
        # emblème : cercle et étoile (PROPOSITION)
        em = t.masque_vide()
        dd = ImageDraw.Draw(em)
        k = t.k
        ex, ey = cx + 1.5, cy - 0.5
        dd.ellipse(((ex - 6) * k, (ey - 6) * k, (ex + 6) * k, (ey + 6) * k), outline=255,
                   width=int(0.6 * k))
        etoile = []
        for a in range(16):    # étoile à huit branches
            ang = math.radians(a * 22.5 - 90)
            r_ = 5 if a % 2 == 0 else 2
            etoile.append(((ex + r_ * math.cos(ang)) * k, (ey + r_ * math.sin(ang)) * k))
        dd.polygon(etoile, fill=255)
        for yy in (cy - 11, cy + 10):   # frises
            dd.line([((cx - 5) * k, yy * k), ((cx + 7) * k, (yy - 0.6) * k)], fill=255, width=int(0.5 * k))
        t.poser(t.couche_unie((255, 230, 150)), em)
        carte_m.append(em.filter(ImageFilter.MaxFilter(5)))
        # doigts (pouce devant, autres derrière)
        t.forme(lisse([(cx - 13, cy + 18), (cx - 9, cy + 6), (cx - 4, cy + 4), (cx - 2, cy + 8),
                       (cx - 6, cy + 14), (cx - 6, cy + 24), (cx - 15, cy + 26)], 6), peau, ep=0.8)
        t.forme(lisse([(cx - 6.5, cy + 4.5), (cx - 2, cy + 1), (cx + 1, cy + 3), (cx - 3.5, cy + 8)], 6),
                peau, ep=0.7)

    img = gros_plan("Seth", "sourire", fond, avant)
    sc = Scene(256, 1)
    sc.t.img = img.convert("RGBA")
    for m in carte_m:
        r = m.crop((int(CADRE_GROS_PLAN[0] * 10), int(CADRE_GROS_PLAN[1] * 10),
                    int(CADRE_GROS_PLAN[2] * 10), int(CADRE_GROS_PLAN[3] * 10))).resize((256, H))
        sc.marquer_lueur(r.point(lambda v: 255 if v > 60 else 0))
    vignette(sc.t, 0.4)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=2)


# ==========================================================================
# PROLOGUE (avant l'écran titre) — d'après les fiches de DidiKaria.
# Décors et mise en images : PROPOSITIONS.
# ==========================================================================
def ecole(t, cx, base, e=1.0, nuit=False):
    """L'École de Magie (aspect inventé) : grand bâtiment clair, tours aux toits
    bleus, fenêtres en arc, bannières."""
    mur = (70, 72, 104) if nuit else (226, 214, 190)
    mur_o = (40, 40, 64) if nuit else (170, 156, 140)
    toit = (40, 46, 90) if nuit else (70, 100, 170)
    fen = (255, 210, 120)
    def R(x0, y0, x1, y1):
        return [(cx + x0 * e, base - y0 * e), (cx + x1 * e, base - y0 * e),
                (cx + x1 * e, base - y1 * e), (cx + x0 * e, base - y1 * e)]
    corps = []
    corps.append(R(-70, 0, 70, 44))
    for dx, w, h in ((-62, 18, 70), (62, 18, 70), (-30, 16, 58), (30, 16, 58), (0, 34, 84)):
        corps.append(R(dx - w / 2, 0, dx + w / 2, h))
    ms = [t.forme(f, mur, contour=(40, 34, 50), ep=0.7) for f in corps]
    mm = t.union(*ms)
    t.poser(t.couche_degrade(eclaircir(mur, 0.15), mur_o, cx - 70 * e, 0, cx + 70 * e, 0), mm, 0.5)
    t.grain(6, 31, masque=mm)
    for dx, w, h in ((-62, 18, 70), (62, 18, 70), (-30, 16, 58), (30, 16, 58), (0, 34, 84)):
        x0, x1, y = cx + (dx - w / 2 - 3) * e, cx + (dx + w / 2 + 3) * e, base - h * e
        mt = t.forme([(x0, y), (cx + dx * e, y - w * 1.25 * e), (x1, y)], toit, contour=(30, 30, 50), ep=0.7)
        t.poser(t.couche_degrade(eclaircir(toit, 0.35), assombrir(toit, 0.6), x0, 0, x1, 0), mt, 0.7)
        t.trait([(cx + dx * e, y - w * 1.25 * e), (cx + dx * e, y - w * 1.25 * e - 5 * e)], PG.OR, 0.6)
    # fenêtres en arc, éclairées
    for dx in range(-64, 66, 12):
        for hy in (14, 30):
            x, y = cx + dx * e, base - hy * e
            f = [(x - 2.2 * e, y + 5 * e), (x - 2.2 * e, y), (x, y - 2.6 * e), (x + 2.2 * e, y),
                 (x + 2.2 * e, y + 5 * e)]
            t.forme(f, fen if nuit or (dx // 12) % 3 else (120, 150, 200), contour=(40, 34, 50), ep=0.4)
    # grande porte et bannières
    porte = chemin(((cx - 9 * e, base), (cx - 9 * e, base - 16 * e), (cx - 4 * e, base - 22 * e),
                    (cx, base - 22 * e)), ((cx, base - 22 * e), (cx + 4 * e, base - 22 * e),
                    (cx + 9 * e, base - 16 * e), (cx + 9 * e, base)), n=10)
    t.forme(porte, (90, 60, 50), contour=(40, 30, 30), ep=0.6)
    for dx in (-22, 22):
        x = cx + dx * e
        b = [(x - 4 * e, base - 40 * e), (x + 4 * e, base - 40 * e), (x + 4 * e, base - 22 * e),
             (x, base - 25 * e), (x - 4 * e, base - 22 * e)]
        t.forme(b, (120, 40, 60), contour=(40, 20, 30), ep=0.5)
        t.ellipse(x, base - 34 * e, 2 * e, 2 * e, PG.OR, contour=None)
    return mm


def arbre(t, x, base, h, c=(60, 120, 70)):
    t.forme([(x - 1.2, base), (x + 1.2, base), (x + 0.8, base - h * 0.4), (x - 0.8, base - h * 0.4)],
            (80, 56, 40), contour=None)
    for k, (dx, dy, r) in enumerate(((0, 0.62, 0.32), (-0.18, 0.5, 0.24), (0.18, 0.5, 0.24), (0, 0.8, 0.22))):
        t.ellipse(x + dx * h, base - dy * h, r * h, r * h * 0.85, melange(c, (255, 255, 200), 0.08 * k),
                  contour=None)


def intro_ecole():
    W = 320
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((96, 150, 220), (250, 224, 190), 0, 130), plein)
    rnd = random.Random(12)
    for i in range(9):
        x, y = rnd.uniform(0, W), rnd.uniform(15, 70)
        for j in range(4):
            t.flou_couche(ellipse_pts(x + j * 9, y - (j % 2) * 3, 14, 6), (255, 255, 255), 2.5, 0.55)
    # collines
    for (y0, c, gr) in ((112, (130, 170, 150), 4), (128, (96, 150, 96), 6), (146, (76, 130, 72), 8)):
        pts = [(0, H)] + [(x, y0 + gr * math.sin(x * 0.03 + y0)) for x in range(0, W + 10, 10)] + [(W, H)]
        mh = t.forme(pts, c, contour=None)
        t.grain(4, y0, masque=mh)
    ecole(t, 170, 132, 1.15)
    for x in (24, 46, 70, 262, 290, 308):
        arbre(t, x, 150 + (x % 3) * 4, 34 + (x % 5) * 3)
    # chemin vers l'école
    t.forme([(150, 132), (190, 132), (230, H), (110, H)], (200, 180, 140), contour=None)
    t.grain(6, 9, masque=t.masque([(150, 132), (190, 132), (230, H), (110, H)]))
    for i in range(20):    # petites lumières magiques autour de l'école
        x, y = rnd.uniform(90, 250), rnd.uniform(30, 130)
        m = t.masque(ellipse_pts(x, y, 0.9, 0.9, 10))
        t.lueur(m, (255, 230, 140), 1.6, 1.2)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(9)))
    vignette(t, 0.3)
    return sc, dict(pan=1, particules=PART_POUSSIERE, pulse=1)


def intro_trois():
    """Angel, Seth et Nox, élèves de Xavier (uniforme de l'école : PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((250, 226, 180), (200, 150, 140), 0, H), plein)
    # couloir de l'école : fenêtres hautes en arc
    for x in range(-10, W, 52):
        f = chemin(((x, 150), (x, 40), (x + 10, 20), (x + 20, 20)), ((x + 20, 20), (x + 30, 20),
                   (x + 40, 40), (x + 40, 150)), n=12)
        t.forme(f, (255, 246, 220), contour=(150, 110, 100), ep=0.8, opacite=0.9)
        t.trait([(x + 20, 22), (x + 20, 150)], (150, 110, 100), 0.6)
        t.trait([(x, 85), (x + 40, 85)], (150, 110, 100), 0.6)
    t.flou_couche([(0, 0), (W, 0), (W, H), (0, H)], (255, 220, 170), 1, 0.18)
    eleves = (("Seth", "sourire", 46, 0), ("Nox", "neutre", 210, 0), ("Angel (démon)", "sourire", 128, 0))
    for nom, expr, cx, y0 in eleves:
        b = PO.portrait(PERSO[nom], expr, 0, 0, k=8, cadrage=(6, 6, 94, 100), taille="rgba",
                        fond_fn=lambda tt: None, tenue_force="uniforme")
        larg = 112 if nom.startswith("Angel") else 104
        haut_b = larg * 94 / 88
        y0 = H - haut_b + 2           # le buste touche le bas de l'image
        b = b.resize((int(larg * t.k), int(haut_b * t.k)), Image.LANCZOS)
        t.img.paste(b, (int((cx - larg / 2) * t.k), int(y0 * t.k)), b)
    vignette(t, 0.35)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def intro_depart():
    """Un jour, Angel quitta l'école sans jamais y revenir."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((70, 60, 120), (250, 150, 90), 0, 118), plein)
    t.ellipse(200, 108, 16, 16, (255, 220, 150), contour=None)
    t.lueur(ellipse_pts(200, 108, 16, 16), (120, 70, 30), 14, 1.2)
    pts = [(0, 118)] + [(x, 114 + 4 * math.sin(x * 0.05)) for x in range(0, W + 8, 8)] + [(W, H), (0, H)]
    mh = t.forme(pts, (80, 60, 70), contour=None)
    t.poser(t.couche_degrade((150, 100, 90), (40, 30, 44), 110, H), mh)
    t.grain(5, 4, masque=mh)
    # l'école au loin, à gauche, dans l'ombre du soir
    ecole(t, 52, 118, 0.62, nuit=True)
    # le chemin qui s'éloigne vers le soleil couchant
    ch = [(120, H), (190, H), (204, 118), (198, 118)]
    mc = t.forme(ch, (190, 140, 110), contour=None)
    t.poser(t.couche_degrade((120, 90, 90), (250, 190, 140), 0, H, 0, 118), mc, 0.8)
    # Angel, de dos, qui s'en va (silhouette)
    angel = dict(PERSO["Angel (démon)"])
    angel["_coiffure"] = "court"
    silhouette_dos(t, 168, 168, 74, angel, "manteau", rim=(255, 190, 120))
    t.flou_couche(ellipse_pts(168, 168, 14, 2.5, 16), (20, 10, 20), 1.2, 0.5)
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def intro_exclusion():
    """Seth prit la défense de Nox ; l'école les renvoya tous les deux."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((14, 12, 30), (60, 50, 90), 0, 130), plein)
    rnd = random.Random(8)
    for i in range(8):    # nuages d'orage
        t.flou_couche(ellipse_pts(rnd.uniform(0, W), rnd.uniform(5, 60), rnd.uniform(40, 70), rnd.uniform(8, 14)),
                      (36, 30, 56), 4, 0.8)
    ecole(t, 128, 126, 0.9, nuit=True)
    # grille de l'école, refermée
    for x in range(40, 218, 7):
        t.trait([(x, 70), (x, 150)], (26, 24, 34), 1.0)
        t.forme([(x - 1.6, 70), (x, 65), (x + 1.6, 70)], (26, 24, 34), contour=None)
    t.trait([(38, 80), (220, 80)], (26, 24, 34), 1.2)
    t.trait([(38, 140), (220, 140)], (26, 24, 34), 1.2)
    sol = [(0, 150), (W, 150), (W, H), (0, H)]
    ms = t.forme(sol, (30, 26, 40), contour=None)
    t.poser(t.couche_degrade((50, 44, 66), (10, 8, 16), 150, H), ms)
    t.grain(5, 3, masque=ms)
    # Seth et Nox s'éloignent, de dos
    nox = dict(PERSO["Nox"]); nox["_coiffure"] = "long"
    seth = dict(PERSO["Seth"]); seth["_coiffure"] = "decoiffe"
    silhouette_dos(t, 104, 205, 100, seth, "eleve", rim=(150, 130, 200))
    silhouette_dos(t, 156, 205, 112, nox, "manteau", rim=(190, 160, 230))
    # ombres qui traînent derrière Nox
    for i in range(10):
        a = rnd.uniform(-0.5, 0.5)
        t.forme(meche(156, 190, 156 + 60 * math.sin(a), 190 + 18, rnd.uniform(4, 8), rnd.uniform(-4, 4)),
                (8, 4, 14), contour=None, opacite=0.7)
    vignette(t, 0.55)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=0)


def intro_nox_enferme():
    """Angel enferma Nox dans la prison des âmes (construite pour les êtres surnaturels
    les plus puissants). Angel est vu de dos : aucune couleur de sort n'est inventée."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_radiale((46, 40, 74), (8, 6, 16), 128, 80, 160), plein)
    rnd = random.Random(11)
    for row in range(0, 150, 14):
        off = (row // 14) % 2 * 18
        for x in range(-36 + off, W, 36):
            c = melange((44, 38, 64), (26, 22, 40), rnd.random())
            t.forme([(x + 1, row + 1), (x + 35, row + 1), (x + 35, row + 13), (x + 1, row + 13)], c,
                    contour=(16, 14, 26), ep=0.8)
    t.grain(5, 2)
    sol = [(0, 150), (W, 150), (W, H), (0, H)]
    ms = t.forme(sol, (30, 26, 44), contour=None)
    t.poser(t.couche_degrade((54, 46, 76), (14, 12, 22), 150, H), ms)
    # Nox, déjà derrière la barrière
    b = PO.portrait(PERSO["Nox"], "neutre", 0, 0, k=6, cadrage=(0, 0, 100, 100), taille="rgba",
                    fond_fn=lambda tt: None)
    tb = 104
    b = b.resize((tb * t.k, tb * t.k), Image.LANCZOS)
    a_ = b.getchannel("A")
    col = Image.new("L", (1, b.size[1]))
    col.putdata([255 if y < b.size[1] * 0.78 else max(0, int(255 * (1 - (y - b.size[1] * 0.78) / (b.size[1] * 0.2))))
                 for y in range(b.size[1])])
    b.putalpha(ImageChops.multiply(a_, col.resize(b.size)))
    t.forme(lisse_ouvert([(150, 110), (128, 118), (118, 150), (114, 175)], 6) +
            lisse_ouvert([(206, 175), (202, 150), (192, 118), (170, 110)], 6), (14, 12, 20), contour=None)
    t.img.paste(b, (int((160 - tb / 2) * t.k), int(30 * t.k)), b)
    # barrière intacte
    bar = Image.new("L", t.img.size, 0)
    d = ImageDraw.Draw(bar)
    k = t.k
    for x in range(100, 226, 14):
        d.line([(x * k, 22 * k), (x * k, 160 * k)], fill=220, width=int(1.1 * k))
    for y in range(30, 160, 22):
        d.line([(96 * k, y * k), (230 * k, y * k)], fill=140, width=int(0.6 * k))
    t.poser(t.couche_unie((160, 230, 255)), bar)
    sc.marquer_lueur(bar.filter(ImageFilter.MaxFilter(3)))
    t.lueur(bar, (40, 110, 170), 3, 1.1)
    # Angel au premier plan, de dos, la main levée vers la barrière
    angel = dict(PERSO["Angel (démon)"]); angel["_coiffure"] = "court"
    silhouette_dos(t, 58, 214, 150, angel, "manteau", rim=(150, 220, 255))
    t.forme([(70, 110), (78, 104), (100, 84), (104, 88), (82, 110), (74, 116)], (20, 16, 30), contour=None)
    main = ellipse_pts(102, 85, 4, 4, 16)[:-1]
    t.lueur(main, (90, 170, 220), 5, 1.3)
    sc.marquer_lueur(t.masque(ellipse_pts(102, 85, 2.2, 2.2, 12)[:-1]))
    vignette(t, 0.55)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def intro_seth_enferme():
    """Seth, envoyé en prison par Angel, commence à regretter ses choix."""
    def fond(t):
        plein = Image.new("L", t.img.size, 255)
        t.poser(t.couche_radiale((60, 70, 110), (8, 8, 18), 70, 20, 90), plein)
        rnd = random.Random(14)
        for row in range(0, 100, 9):
            off = (row // 9) % 2 * 10
            for x in range(-20 + off, 100, 20):
                c = melange((50, 52, 76), (24, 24, 40), rnd.random())
                t.forme([(x + 0.5, row + 0.5), (x + 19.5, row + 0.5), (x + 19.5, row + 8.5),
                         (x + 0.5, row + 8.5)], c, contour=(14, 14, 24), ep=0.4, opacite=0.8)
        t.forme([(78, 0), (90, 0), (60, 100), (40, 100)], (190, 210, 255), contour=None, opacite=0.12)

    bar = []

    def avant(t):
        t.flou_couche(ellipse_pts(70, 40, 40, 50), (140, 160, 230), 12, 0.18)
        for x in (12, 30, 70, 88):
            m = t.masque([(x - 1.0, 0), (x + 1.0, 0), (x + 1.0, 100), (x - 1.0, 100)])
            t.lueur(m, (50, 110, 180), 2.0, 0.9)
            t.poser(t.couche_unie((180, 230, 255)), m)
            bar.append(m)

    img = PO.portrait(PERSO["Seth"], "triste", 0, 0, k=10, cadrage=CADRE_GROS_PLAN, taille=(256, H),
                      fond_fn=fond, avant_fn=avant)
    sc = Scene(256, 1)
    sc.t.img = img.convert("RGBA")
    for m in bar:
        r = m.crop((int(CADRE_GROS_PLAN[0] * 10), int(CADRE_GROS_PLAN[1] * 10),
                    int(CADRE_GROS_PLAN[2] * 10), int(CADRE_GROS_PLAN[3] * 10))).resize((256, H))
        sc.marquer_lueur(r.point(lambda v: 255 if v > 60 else 0))
    vignette(sc.t, 0.5)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def intro_aujourdhui():
    """Aujourd'hui : le professeur Xavier enseigne toujours (grand livre ancien : fiche)."""
    def fond(t):
        plein = Image.new("L", t.img.size, 255)
        t.poser(t.couche_degrade((250, 230, 190), (150, 110, 90), 0, 100), plein)
        for x in (4, 70):   # hautes fenêtres de la salle de classe
            f = chemin(((x, 100), (x, 20), (x + 6, 8), (x + 13, 8)), ((x + 13, 8), (x + 20, 8),
                       (x + 26, 20), (x + 26, 100)), n=10)
            t.forme(f, (255, 250, 230), contour=(140, 100, 80), ep=0.5)
            t.trait([(x + 13, 9), (x + 13, 100)], (140, 100, 80), 0.5)
        t.forme([(32, 14), (66, 14), (66, 40), (32, 40)], (50, 70, 60), contour=(90, 60, 40), ep=1.2)

    def avant(t):
        # son grimoire (fiche §7) : grand livre ancien, couverture blanche et dorée,
        # symboles angéliques gravés
        cx, cy = 74, 74
        livre = [(cx - 12, cy - 7), (cx + 10, cy - 10), (cx + 14, cy + 12), (cx - 9, cy + 15)]
        ml = t.forme(livre, (236, 232, 224), contour=(90, 70, 30), ep=0.8)
        t.poser(t.couche_degrade((255, 252, 244), (190, 182, 168), cx - 12, cy - 10, cx + 14, cy + 15), ml, 0.8)
        t.forme([(cx - 10, cy - 5), (cx + 8, cy - 8), (cx + 9, cy - 6), (cx - 9, cy - 3)], PG.OR, contour=None)
        t.forme([(cx - 7, cy + 10), (cx + 11, cy + 7), (cx + 12, cy + 9), (cx - 6, cy + 12)], PG.OR, contour=None)
        t.ellipse(cx + 1.5, cy + 2, 3.4, 3.4, None, contour=PG.OR, ep=0.6)
        for a in range(8):            # symbole angélique : soleil à huit rayons
            ang = math.radians(a * 45)
            t.trait([(cx + 1.5 + 1.2 * math.cos(ang), cy + 2 + 1.2 * math.sin(ang)),
                     (cx + 1.5 + 4.6 * math.cos(ang), cy + 2 + 4.6 * math.sin(ang))], PG.OR, 0.45)
        t.lueur(livre, (90, 80, 40), 2, 0.5)

    img = PO.portrait(PERSO["Xavier"], "sourire", 0, 0, k=10, cadrage=CADRE_GROS_PLAN, taille=(256, H),
                      fond_fn=fond, avant_fn=avant)
    sc = Scene(256, 1)
    sc.t.img = img.convert("RGBA")
    vignette(sc.t, 0.3)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def intro_classe():
    """Aujourd'hui : le professeur Xavier et sa nouvelle classe de cinq élèves
    (devant l'École de Magie, aspect : PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((110, 160, 226), (250, 228, 196), 0, 120), plein)
    rnd = random.Random(21)
    for i in range(6):
        x, y = rnd.uniform(0, W), rnd.uniform(10, 50)
        for j in range(3):
            t.flou_couche(ellipse_pts(x + j * 9, y, 13, 5), (255, 255, 255), 2.5, 0.5)
    ecole(t, 128, 118, 1.0)
    pts = [(0, 118)] + [(x, 116 + 3 * math.sin(x * 0.04)) for x in range(0, W + 8, 8)] + [(W, H), (0, H)]
    t.forme(pts, (96, 150, 90), contour=None)
    t.flou_couche([(0, 0), (W, 0), (W, H), (0, H)], (255, 236, 200), 1, 0.12)
    # Xavier au centre, plus grand, derrière ses élèves
    def buste(nom, expr, cx, larg, bas):
        b = PO.portrait(PERSO[nom], expr, 0, 0, k=6, cadrage=(6, 6, 94, 100), taille="rgba",
                        fond_fn=lambda tt: None)
        haut = larg * 94 / 88
        b = b.resize((int(larg * t.k), int(haut * t.k)), Image.LANCZOS)
        t.img.paste(b, (int((cx - larg / 2) * t.k), int((bas - haut) * t.k)), b)
    buste("Xavier", "sourire", 128, 104, H - 40)
    eleves = (("Soren", "neutre", 26), ("Noam", "neutre", 77), ("Élina", "sourire", 179),
              ("Kaël", "neutre", 230))
    for nom, expr, cx in eleves:
        buste(nom, expr, cx, 74, H + 2)
    buste("Léo", "sourire", 128, 78, H + 2)
    vignette(t, 0.3)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


CINEMATIQUES = [
    ("intro_ecole", intro_ecole, "Introduction — L'École de Magie"),
    ("intro_trois", intro_trois, "Introduction — Seth, Angel et Nox, élèves de Xavier"),
    # intro_depart et intro_exclusion : dessins gardés pour un chapitre ultérieur
    ("intro_nox_enferme", intro_nox_enferme, "Introduction — Angel enferme Nox"),
    ("intro_seth_enferme", intro_seth_enferme, "Introduction — Seth en prison"),
    ("intro_classe", intro_classe, "Introduction — Xavier et sa nouvelle classe"),
    ("prison_arrivee", prison_arrivee, "La classe arrive devant la prison des âmes"),
    ("nox_evasion", nox_evasion, "Nox brise la barrière de sa cellule"),
    ("nox_menace", nox_menace, "« Vous, professeur, vous êtes désormais dans ma ligne de mire. »"),
    ("seth_cellule", seth_cellule, "Seth, dans le quartier d'isolement"),
    ("scellement", scellement, "Noam scelle les pouvoirs de Seth"),
    ("carte_teleportation", carte_teleportation, "La Carte de Téléportation vers Angel"),
]


# --------------------------------------------------------------------------
# v0.19 : monde 3, la Cité des Reflets (aspect : PROPOSITION)
# --------------------------------------------------------------------------
def miroval(t, sc, W, horizon, rnd, nuit=0.0):
    """La ville blanche aux toits violets, au pied de la colline du palais."""
    mur, mur_o, toit = (236, 232, 240), (176, 168, 196), (110, 70, 150)
    if nuit:
        mur, mur_o = melange(mur, (120, 110, 160), nuit), melange(mur_o, (70, 60, 110), nuit)
    # colline et palais
    colline = lisse_ouvert([(W * 0.22, horizon), (W * 0.34, horizon - 30), (W * 0.40, horizon - 46),
                            (W * 0.60, horizon - 46), (W * 0.66, horizon - 30), (W * 0.78, horizon)], 8)
    mh = t.forme(colline, melange((150, 150, 190), mur_o, 0.3), contour=None)
    t.poser(t.couche_degrade((180, 176, 210), (120, 116, 160), horizon - 46, horizon), mh, 0.7)
    for i in range(14):                         # jardins suspendus : touffes de verdure
        x = rnd.uniform(W * 0.32, W * 0.68)
        y = rnd.uniform(horizon - 40, horizon - 8)
        t.ellipse(x, y, 3.2, 2.2, (90, 140, 110), contour=None, opacite=0.8)
    cx, base = W * 0.5, horizon - 46
    for dx, w, h in ((-26, 14, 30), (26, 14, 30), (-12, 12, 40), (12, 12, 40), (0, 30, 34)):
        m = t.forme([(cx + dx - w / 2, base), (cx + dx + w / 2, base), (cx + dx + w / 2, base - h),
                     (cx + dx - w / 2, base - h)], mur, contour=(60, 50, 90), ep=0.5)
        t.poser(t.couche_degrade(eclaircir(mur, 0.1), mur_o, 0, 0, cx + dx - w / 2, cx + dx + w / 2), m, 0.5)
        for k in range(int(h // 9)):
            t.forme([(cx + dx - 1.5, base - 6 - k * 9), (cx + dx + 1.5, base - 6 - k * 9),
                     (cx + dx + 1.5, base - 10 - k * 9), (cx + dx - 1.5, base - 10 - k * 9)], (150, 200, 240), contour=None)
    # la coupole de verre
    dome = ellipse_pts(cx, base - 34, 17, 16, 32)
    dome = [p for p in dome if p[1] <= base - 33] + [(cx - 17, base - 34)]
    md = t.forme(dome, (170, 210, 240), contour=(60, 50, 90), ep=0.6)
    t.poser(t.couche_degrade((236, 250, 255), (120, 160, 210), base - 50, base - 34), md, 0.8)
    sc.marquer_lueur(md.filter(ImageFilter.MaxFilter(3)), 120)
    # les maisons de la ville, en rangs
    for rang, (y0, e) in enumerate(((horizon - 4, 0.8), (horizon + 2, 1.0))):
        x = -6
        while x < W + 6:
            w, h = rnd.uniform(10, 18) * e, rnd.uniform(10, 18) * e
            if not (W * 0.36 < x < W * 0.62 and rang == 0):
                m = t.forme([(x, y0), (x + w, y0), (x + w, y0 - h), (x, y0 - h)], mur, contour=(80, 70, 110), ep=0.4)
                t.forme([(x - 1, y0 - h), (x + w + 1, y0 - h), (x + w / 2, y0 - h - w * 0.55)], toit,
                        contour=(50, 30, 70), ep=0.4)
                # un miroir sur chaque toit : il scintille
                mx, my = x + w / 2, y0 - h - w * 0.3
                mm = t.masque(ellipse_pts(mx, my, 1.1, 1.1, 8))
                t.poser(t.couche_unie((255, 250, 220)), mm)
                sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(5)))
                for k in range(int(w // 6)):
                    t.forme([(x + 2 + k * 6, y0 - h * 0.6), (x + 4 + k * 6, y0 - h * 0.6),
                             (x + 4 + k * 6, y0 - h * 0.35), (x + 2 + k * 6, y0 - h * 0.35)],
                            (255, 214, 140) if nuit else (130, 170, 220), contour=None)
            x += w + rnd.uniform(1, 4)
    return cx, base


def reflet_lac(t, horizon, teinte=(60, 90, 150), force=0.55):
    """Le lac reflète tout ce qui est déjà dessiné au-dessus de l'horizon."""
    k = t.k
    hz = int(horizon * k)
    haut = t.img.crop((0, max(0, 2 * hz - t.img.height), t.img.width, hz)).transpose(Image.FLIP_TOP_BOTTOM)
    eau = Image.new("RGBA", haut.size, teinte + (255,))
    haut = Image.blend(haut.convert("RGBA"), eau, force)
    # rides horizontales
    d = ImageDraw.Draw(haut)
    for y in range(0, haut.height, int(3 * k)):
        d.line((0, y, haut.width, y), fill=teinte + (255,), width=max(1, int(0.4 * k)))
    t.img.paste(haut, (0, hz))


def reflets_cite():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(31)
    horizon = 118
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((70, 60, 130), (250, 190, 170), 0, horizon), plein)
    etoiles(t, 40, 50, graine=9)
    cx, base = miroval(t, sc, W, horizon, rnd)
    # le lac montre la ville… avant que l'ancre ne soit là
    reflet_lac(t, horizon)
    # le cristal noir sur la coupole (absent du reflet)
    tc = base - 50
    cristal = [(cx, tc - 18), (cx + 6, tc - 6), (cx + 3, tc + 2), (cx - 3, tc + 2), (cx - 6, tc - 6)]
    mc = t.forme(cristal, (24, 14, 40), contour=(120, 70, 180), ep=0.5)
    t.lueur(cristal, (110, 50, 170), 4, 0.9)
    sc.marquer_lueur(mc.filter(ImageFilter.MaxFilter(7)))
    # des rubans d'ombre montent de la ville vers le palais
    for i in range(9):
        x0 = rnd.uniform(10, W - 10)
        y0 = horizon + rnd.uniform(-6, 4)
        pts = []
        for j in range(12):
            u = j / 11
            x = x0 + (cx - x0) * u ** 1.4 + 6 * math.sin(u * 7 + i)
            y = y0 + (tc - y0) * u
            pts.append((x, y))
        t.trait_effile(pts, (18, 16, 40), 2.4, 0.3, opacite=0.55)
        t.trait_effile(pts[:6], (40, 36, 90), 3.4, 1.6, opacite=0.35)
    vignette(t, 0.35)
    return sc, dict(pan=1, particules=PART_OMBRES, pulse=1)


def reflets_retour():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(44)
    horizon = 132
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((150, 190, 240), (255, 226, 170), 0, horizon), plein)
    # le soleil se lève derrière le palais
    soleil = ellipse_pts(W * 0.5, 72, 20, 20, 32)
    ms = t.forme(soleil, (255, 240, 190), contour=None)
    t.lueur(soleil, (255, 200, 120), 10, 0.8)
    cx, base = miroval(t, sc, W, horizon, rnd)
    reflet_lac(t, horizon, teinte=(110, 150, 200), force=0.45)
    # le cristal brisé : des éclats noirs qui s'envolent
    tc = base - 50
    for k in range(10):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(6, 22)
        x, y = cx + r * math.cos(a), tc - 8 + r * math.sin(a) * 0.7
        t.forme([(x, y - 2), (x + 1.5, y), (x, y + 2), (x - 1.5, y)], (30, 20, 50), contour=None)
    # les ombres redescendent sur la ville comme une nuée d'oiseaux
    for i in range(46):
        u = rnd.uniform(0, 1)
        x = cx + (rnd.uniform(-W * 0.5, W * 0.5)) * u
        y = tc + (horizon - 6 - tc) * u + rnd.uniform(-6, 6)
        s = 2.2 - u
        t.forme([(x - 3 * s, y - 1.2 * s), (x, y + 0.6 * s), (x + 3 * s, y - 1.2 * s), (x, y - 0.2 * s)],
                (22, 24, 56), contour=None, opacite=0.85)
    # rayons de soleil sur les miroirs
    for k in range(6):
        a = -0.9 + k * 0.36
        ray = [(W * 0.5, 72), (W * 0.5 + 200 * math.sin(a) - 6, 72 + 200 * math.cos(a)),
               (W * 0.5 + 200 * math.sin(a) + 6, 72 + 200 * math.cos(a))]
        mr = t.masque(ray)
        t.poser(t.couche_unie((255, 236, 180)), mr, 0.12)
    sc.marquer_lueur(ms.filter(ImageFilter.MaxFilter(5)))
    vignette(t, 0.25)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("reflets_cite", reflets_cite, "Monde 3 : Miroval, la Cité des Reflets (PROPOSITION)"),
    ("reflets_retour", reflets_retour, "Monde 3 : les ombres rentrent chez elles (PROPOSITION)"),
]


# --------------------------------------------------------------------------
# v0.20 : histoire des mondes 1 et 2 (aspect : PROPOSITION)
# --------------------------------------------------------------------------
def ilot_flottant(t, sc, x, y, w, h, rnd, herbe=(110, 170, 110), roche=(120, 110, 130), maisons=0, moulin=False):
    """Une île qui flotte : herbe sur le dessus, roche en pointe dessous."""
    dessous = [(x - w / 2, y)] + [(x - w / 2 + w * k / 6, y + h * (0.4 + 0.6 * math.sin(k / 6 * math.pi)) + rnd.uniform(-2, 2))
                                  for k in range(1, 6)] + [(x + w / 2, y)]
    m = t.forme(dessous + [(x, y + h * 1.4)], roche, contour=(50, 40, 60), ep=0.5)
    t.poser(t.couche_degrade(eclaircir(roche, 0.2), assombrir(roche, 0.6), y, y + h * 1.4), m, 0.7)
    t.forme(lisse([(x - w / 2 - 1, y + 1), (x - w / 3, y - 3), (x + w / 3, y - 3), (x + w / 2 + 1, y + 1),
                   (x, y + 3)], 6), herbe, contour=(40, 70, 40), ep=0.4)
    for k in range(maisons):
        hx = x - w / 3 + k * (w / 1.5) / max(1, maisons - 1 or 1)
        t.forme([(hx - 4, y - 2), (hx + 4, y - 2), (hx + 4, y - 9), (hx - 4, y - 9)], (230, 220, 200),
                contour=(70, 60, 60), ep=0.4)
        t.forme([(hx - 5, y - 9), (hx + 5, y - 9), (hx, y - 14)], (90, 120, 180), contour=(40, 50, 80), ep=0.4)
    if moulin:
        mx = x + w / 4
        t.forme([(mx - 3, y - 2), (mx + 3, y - 2), (mx + 2, y - 16), (mx - 2, y - 16)], (220, 210, 190),
                contour=(70, 60, 60), ep=0.4)
        for a in range(4):
            ang = a * math.pi / 2 + 0.3
            t.trait([(mx, y - 15), (mx + 11 * math.cos(ang), y - 15 + 11 * math.sin(ang))], (200, 180, 150), 1.4)


def mer_de_nuages(t, y0, W, rnd, teinte=(236, 236, 246), ombre=(170, 176, 210)):
    for rang in range(4):
        y = y0 + rang * 14
        x = -20
        while x < W + 20:
            r = rnd.uniform(12, 24)
            t.ellipse(x, y + rnd.uniform(-3, 3), r * 1.4, r * 0.7, melange(teinte, ombre, rang / 4), contour=None)
            x += r * 1.6


def brumevent_archipel():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(7)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((120, 170, 230), (230, 236, 246), 0, 192), plein)
    mer_de_nuages(t, 128, W, rnd)
    # au loin : le temple sur la plus haute île, une tache noire à son sommet
    ilot_flottant(t, sc, W * 0.72, 66, 60, 26, rnd, roche=(150, 145, 170))
    tx, ty = W * 0.72, 64
    t.forme([(tx - 14, ty), (tx + 14, ty), (tx + 12, ty - 22), (tx - 12, ty - 22)], (244, 244, 250),
            contour=(80, 80, 110), ep=0.5)
    for k in range(4):
        t.forme([(tx - 11 + k * 7, ty - 2), (tx - 9 + k * 7, ty - 2), (tx - 9 + k * 7, ty - 20),
                 (tx - 11 + k * 7, ty - 20)], (210, 214, 230), contour=None)
    t.forme([(tx - 16, ty - 22), (tx + 16, ty - 22), (tx, ty - 34)], (230, 230, 240), contour=(80, 80, 110), ep=0.5)
    tache = ellipse_pts(tx, ty - 40, 5, 6, 16)
    mt = t.forme(tache, (26, 14, 40), contour=(120, 70, 180), ep=0.4)
    t.lueur(tache, (110, 50, 170), 4, 0.9)
    sc.marquer_lueur(mt.filter(ImageFilter.MaxFilter(7)))
    # les îles de l'archipel, immobiles
    ilot_flottant(t, sc, W * 0.18, 110, 70, 30, rnd, maisons=3, moulin=True)
    ilot_flottant(t, sc, W * 0.45, 96, 44, 22, rnd, maisons=1)
    ilot_flottant(t, sc, W * 0.92, 118, 40, 20, rnd, moulin=True)
    ilot_flottant(t, sc, W * 0.32, 150, 54, 24, rnd)
    # le cercle de runes, au premier plan, qui s'éteint
    for k in range(8):
        a = k * math.pi / 4
        x, y = W * 0.32 + 14 * math.cos(a), 146 + 4 * math.sin(a)
        m = t.masque(ellipse_pts(x, y, 1.6, 1.0, 8))
        t.poser(t.couche_unie((150, 230, 255)), m)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(5)))
    vignette(t, 0.3)
    return sc, dict(pan=1, particules=PART_POUSSIERE, pulse=1)


def brumevent_vent():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(12)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((90, 160, 240), (220, 236, 250), 0, 192), plein)
    mer_de_nuages(t, 138, W, rnd)
    ilot_flottant(t, sc, W * 0.5, 120, 150, 40, rnd, maisons=4, moulin=True)
    ilot_flottant(t, sc, W * 0.12, 80, 40, 18, rnd, moulin=True)
    ilot_flottant(t, sc, W * 0.88, 70, 44, 20, rnd, maisons=1)
    # le vent revient : de longues traînées blanches
    for k in range(9):
        y = 30 + k * 13
        pts = [(x, y + 5 * math.sin(x / 26 + k)) for x in range(-10, W + 10, 16)]
        t.trait_effile(pts, (255, 255, 255), 1.6, 0.2, opacite=0.6)
    # des cerfs-volants de toutes les couleurs
    for k, coul in enumerate(((240, 90, 90), (250, 200, 70), (90, 170, 240), (140, 220, 120), (220, 120, 230))):
        x, y = 30 + k * 48 + rnd.uniform(-8, 8), 26 + (k % 3) * 18
        t.forme([(x, y - 7), (x + 5, y), (x, y + 8), (x - 5, y)], coul, contour=(60, 50, 60), ep=0.4)
        t.trait([(x, y + 8), (x - 6, y + 20), (x + 2, y + 32), (x - 10, y + 60)], (90, 80, 90), 0.5)
    vignette(t, 0.2)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def sapin_noir(t, x, base, h, c=(14, 18, 26)):
    t.forme([(x - h * 0.28, base), (x + h * 0.28, base), (x, base - h)], c, contour=None)


def cendrelune_nuit():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(21)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((10, 10, 30), (40, 36, 80), 0, 192), plein)
    etoiles(t, 70, 110, graine=4)
    lune = ellipse_pts(W * 0.18, 34, 14, 14, 32)
    ml = t.forme(lune, (230, 230, 210), contour=None)
    t.lueur(lune, (180, 180, 220), 8, 0.6)
    sc.marquer_lueur(ml.filter(ImageFilter.MaxFilter(5)), 140)
    # l'Arbre-Cendre, immense, au loin, avec le cristal noir dans sa couronne
    ax, base = W * 0.66, 170
    t.forme([(ax - 16, base), (ax + 16, base), (ax + 8, base - 70), (ax - 8, base - 70)], (40, 34, 40), contour=None)
    for k in range(7):
        a = -math.pi + k * math.pi / 6
        t.trait([(ax, base - 66), (ax + 48 * math.cos(a), base - 70 + 30 * math.sin(a))], (40, 34, 40), 3)
    for k in range(11):                          # couronne bosselée
        ang = k / 11 * 2 * math.pi
        t.ellipse(ax + 40 * math.cos(ang), base - 92 + 18 * math.sin(ang), 22, 16, (54, 50, 60), contour=None)
    t.ellipse(ax, base - 92, 40, 22, (54, 50, 60), contour=None)
    for k in range(40):                          # feuilles de cendre grise
        x, y = ax + rnd.uniform(-50, 50), base - 92 + rnd.uniform(-24, 24)
        t.ellipse(x, y, 3, 2, (90, 86, 96), contour=None, opacite=0.6)
    cristal = [(ax, base - 120), (ax + 6, base - 108), (ax + 3, base - 100), (ax - 3, base - 100), (ax - 6, base - 108)]
    mc = t.forme(cristal, (20, 10, 30), contour=(130, 70, 190), ep=0.5)
    t.lueur(cristal, (110, 50, 170), 5, 0.9)
    sc.marquer_lueur(mc.filter(ImageFilter.MaxFilter(7)))
    # la forêt au premier plan et des lanternes éteintes
    for k in range(34):
        x = k * 13 + rnd.uniform(-4, 4)
        sapin_noir(t, x, 192, rnd.uniform(40, 90))
    for x in (40, 130, 250):
        t.trait([(x, 192), (x, 150)], (30, 26, 30), 1.2)
        t.forme([(x - 4, 150), (x + 4, 150), (x + 4, 140), (x - 4, 140)], (60, 56, 50), contour=(20, 18, 20), ep=0.4)
    # une seule petite flamme : celle de Léo
    fl = [(96, 168), (99, 160), (100, 152), (102, 160), (105, 168), (100, 172)]
    mf = t.forme(fl, (255, 170, 60), contour=None)
    t.lueur(fl, (255, 140, 40), 9, 0.9)
    sc.marquer_lueur(mf.filter(ImageFilter.MaxFilter(9)))
    vignette(t, 0.45)
    return sc, dict(pan=1, particules=PART_ETINCELLES, pulse=2)


def cendrelune_aube():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(33)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((120, 150, 220), (255, 200, 150), 0, 150), plein)
    soleil = ellipse_pts(W * 0.5, 120, 26, 26, 32)
    ms = t.forme(soleil, (255, 236, 170), contour=None)
    t.lueur(soleil, (255, 190, 110), 12, 0.8)
    sc.marquer_lueur(ms.filter(ImageFilter.MaxFilter(5)))
    for k in range(7):                           # rayons entre les arbres
        a = -1.2 + k * 0.4
        ray = [(W * 0.5, 120), (W * 0.5 + 220 * math.sin(a) - 8, 120 + 220 * math.cos(a) * 0.4),
               (W * 0.5 + 220 * math.sin(a) + 8, 120 + 220 * math.cos(a) * 0.4)]
        t.poser(t.couche_unie((255, 230, 170)), t.masque(ray), 0.15)
    # l'Arbre-Cendre reverdit : sa couronne se couvre de feuilles lumineuses
    ax, base = W * 0.5, 192
    t.forme([(ax - 14, base), (ax + 14, base), (ax + 7, base - 60), (ax - 7, base - 60)], (80, 60, 50), contour=None)
    for k in range(11):
        ang = k / 11 * 2 * math.pi
        t.ellipse(ax + 42 * math.cos(ang), base - 82 + 18 * math.sin(ang), 24, 16, (60, 120, 70), contour=None)
    t.ellipse(ax, base - 82, 44, 22, (66, 130, 76), contour=None)
    for k in range(50):
        x, y = ax + rnd.uniform(-56, 56), base - 82 + rnd.uniform(-24, 24)
        m = t.masque(ellipse_pts(x, y, 2.4, 1.6, 8))
        t.poser(t.couche_unie((200, 255, 160) if k % 3 else (255, 240, 150)), m, 0.9)
        if k % 4 == 0:
            sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(3)))
    for k in range(22):
        x = k * 12 + rnd.uniform(-4, 4)
        if abs(x - ax) > 40:
            sapin_noir(t, x, 192, rnd.uniform(40, 80), c=(30, 60, 50))
    for x in (30, 220):                          # les lanternes rallumées
        t.trait([(x, 192), (x, 154)], (50, 40, 30), 1.2)
        lt = [(x - 4, 154), (x + 4, 154), (x + 4, 144), (x - 4, 144)]
        m = t.forme(lt, (255, 210, 120), contour=(60, 40, 20), ep=0.4)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(7)))
    vignette(t, 0.25)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


CINEMATIQUES += [
    ("brumevent_archipel", brumevent_archipel, "Monde 1 : l'archipel sans vent (PROPOSITION)"),
    ("brumevent_vent", brumevent_vent, "Monde 1 : le vent revient (PROPOSITION)"),
    ("cendrelune_nuit", cendrelune_nuit, "Monde 2 : la nuit qui ne finit pas (PROPOSITION)"),
    ("cendrelune_aube", cendrelune_aube, "Monde 2 : le soleil se lève sur Cendrelune (PROPOSITION)"),
]


# --------------------------------------------------------------------------
# v0.20 : monde 4, la Vallée des Sources (aspect : PROPOSITION)
# --------------------------------------------------------------------------
def vallee(t, sc, W, rnd, vive):
    """Deux montagnes, une falaise entre elles, un temple au bord de la falaise et sa
    grande cascade ; au fond de la vallée, Clairefont. vive : eau bleue, sinon grise."""
    eau = (120, 190, 240) if vive else (130, 136, 130)
    eau_c = (230, 250, 255) if vive else (170, 174, 166)
    herbe = (90, 170, 90) if vive else (120, 136, 110)
    roche, roche_o = (120, 126, 146), (78, 84, 104)
    # les deux montagnes (crêtes irrégulières, ombrées)
    for (x0, x1, h, g) in ((-30, W * 0.48, 118, 3), (W * 0.52, W + 30, 128, 4)):
        r = random.Random(g)
        n = 9
        crete = [(x0 + (x1 - x0) * k / n, 150 - h * math.sin(k / n * math.pi) ** 0.8 + r.uniform(-6, 6))
                 for k in range(n + 1)]
        m = t.forme([(x0, 150)] + crete + [(x1, 150)], roche, contour=None)
        t.poser(t.couche_degrade(eclaircir(roche, 0.2), roche_o, 150 - h, 150), m, 0.8)
        haut = min(crete, key=lambda p: p[1])
        t.forme([(haut[0] - 10, haut[1] + 9), haut, (haut[0] + 10, haut[1] + 9)], (236, 240, 246), contour=None)
    # la falaise du fond, entre les montagnes, et le temple posé dessus
    cx = W * 0.5
    fal = t.forme([(cx - 50, 150), (cx - 44, 92), (cx + 44, 92), (cx + 50, 150)], (104, 110, 128), contour=None)
    t.poser(t.couche_degrade((136, 142, 160), (84, 90, 108), 92, 150), fal, 0.8)
    t.forme([(cx - 20, 92), (cx + 20, 92), (cx + 20, 72), (cx - 20, 72)], (206, 210, 200), contour=(70, 80, 70), ep=0.5)
    for k in range(4):
        t.forme([(cx - 16 + k * 10, 90), (cx - 13 + k * 10, 90), (cx - 13 + k * 10, 74), (cx - 16 + k * 10, 74)],
                (180, 186, 176), contour=None)
    t.forme([(cx - 24, 72), (cx + 24, 72), (cx, 58)], (120, 160, 110) if vive else (130, 140, 120),
            contour=(60, 70, 60), ep=0.5)
    m = t.forme([(cx - 10, 92), (cx + 10, 92), (cx + 13, 150), (cx - 13, 150)], eau, contour=None, opacite=0.9)
    t.poser(t.couche_degrade(eau_c, eau, 92, 150), m, 0.6)
    for k in range(5):                           # filets d'eau dans la cascade
        x = cx - 8 + k * 4
        t.trait([(x, 94), (x + (k % 2), 148)], eau_c, 0.6, opacite=0.6)
    if not vive:
        cristal = [(cx, 76), (cx + 5, 83), (cx + 3, 90), (cx - 3, 90), (cx - 5, 83)]
        mc = t.forme(cristal, (24, 14, 36), contour=(130, 70, 190), ep=0.5)
        t.lueur(cristal, (110, 50, 170), 4, 0.9)
        sc.marquer_lueur(mc.filter(ImageFilter.MaxFilter(7)))
    # d'autres cascades sur les flancs des montagnes
    for (x, y0) in ((W * 0.18, 96), (W * 0.32, 108), (W * 0.70, 104), (W * 0.84, 92)):
        t.forme([(x - 2.5, y0), (x + 2.5, y0), (x + 3.5, 150), (x - 3.5, 150)], eau, contour=None, opacite=0.85)
    # le fond de la vallée : prés, rivière, Clairefont
    t.forme([(-10, 150), (W + 10, 150), (W + 10, 192), (-10, 192)], herbe, contour=None)
    for k in range(30):                          # bosquets
        x, y = rnd.uniform(0, W), rnd.uniform(152, 162)
        t.ellipse(x, y, rnd.uniform(4, 8), 3.5, assombrir(herbe, 0.75), contour=None)
    riv = lisse_ouvert([(cx, 150), (cx - 24, 164), (cx + 12, 178), (cx - 16, 192)], 8)
    t.trait(riv, eau, 7)
    for k in range(18):
        x, y = rnd.uniform(0, W), rnd.uniform(160, 190)
        c = (250, 220, 120) if (vive and k % 2) else (240, 160, 190) if vive else (150, 150, 130)
        t.ellipse(x, y, 1.6, 1.2, c, contour=None)
    for k in range(10):                          # les toits de mousse de Clairefont
        x = W * 0.08 + k * 11 + (W * 0.5 if k > 4 else 0)
        y = 172 + (k % 3) * 3
        t.forme([(x - 5, y), (x + 5, y), (x + 5, y - 7), (x - 5, y - 7)], (220, 210, 190), contour=(70, 60, 50), ep=0.4)
        t.forme([(x - 6, y - 7), (x + 6, y - 7), (x, y - 13)], (90, 140, 80) if vive else (110, 120, 100),
                contour=(40, 60, 40), ep=0.4)


def sources_vallee():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(51)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((150, 160, 170), (210, 214, 206), 0, 150), plein)
    vallee(t, sc, W, rnd, vive=False)
    vignette(t, 0.4)
    return sc, dict(pan=1, particules=PART_POUSSIERE, pulse=1)


def sources_cerf():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(52)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((40, 70, 60), (90, 130, 100), 0, 192), plein)
    for k in range(14):                          # le bois, en arrière-plan
        x = k * 20 + rnd.uniform(-6, 6)
        t.forme([(x - 6, 192), (x + 6, 192), (x + 3, 40), (x - 3, 40)], (30, 50, 40), contour=None)
    # le cerf blanc, debout de profil, ses bois dorés qui brillent
    blanc, ombre_c, trait_c = (242, 242, 234), (206, 206, 198), (110, 110, 100)
    cx, base = 116, 176
    for (dx, k) in ((-30, 0), (-20, 1), (22, 0), (32, 1)):     # pattes fines
        c = ombre_c if k else blanc
        t.forme([(cx + dx - 3, base - 40), (cx + dx + 3, base - 40), (cx + dx + 2, base - 18),
                 (cx + dx + 1.5, base), (cx + dx - 1.5, base), (cx + dx - 2, base - 18)], c, contour=trait_c, ep=0.5)
    corps = lisse([(cx - 40, base - 52), (cx - 10, base - 60), (cx + 26, base - 58), (cx + 42, base - 46),
                   (cx + 36, base - 34), (cx, base - 32), (cx - 36, base - 36)], 8)
    m = t.forme(corps, blanc, contour=trait_c, ep=0.6)
    t.poser(t.couche_degrade(blanc, ombre_c, base - 60, base - 32), m, 0.6)
    t.forme([(cx - 42, base - 52), (cx - 48, base - 58), (cx - 44, base - 46)], blanc, contour=trait_c, ep=0.4)   # queue
    cou = lisse([(cx + 26, base - 56), (cx + 40, base - 96), (cx + 52, base - 94), (cx + 44, base - 48)], 8)
    t.forme(cou, blanc, contour=trait_c, ep=0.6)
    tete = lisse([(cx + 40, base - 100), (cx + 52, base - 106), (cx + 70, base - 96), (cx + 72, base - 90),
                  (cx + 54, base - 88)], 8)
    t.forme(tete, blanc, contour=trait_c, ep=0.6)
    t.forme([(cx + 44, base - 104), (cx + 38, base - 112), (cx + 48, base - 106)], ombre_c, contour=trait_c, ep=0.4)
    t.ellipse(cx + 56, base - 98, 1.8, 1.6, (30, 30, 30), contour=None)
    t.ellipse(cx + 71, base - 92, 1.2, 1.0, (60, 50, 50), contour=None)
    bois = []
    for side in (-1, 1):                         # les bois, ramifiés
        x0, y0 = cx + 50 + side * 2, base - 106
        tronc = [(x0, y0), (x0 + side * 4 - 2, y0 - 14), (x0 + side * 10 - 4, y0 - 28), (x0 + side * 12 - 6, y0 - 40)]
        t.trait(tronc, (250, 210, 90), 2.2)
        for (i, l) in ((1, 9), (2, 8), (3, 6)):
            px, py = tronc[i]
            t.trait([(px, py), (px + side * l, py - 6)], (250, 210, 90), 1.6)
        bois += tronc
    t.lueur(bois, (255, 220, 120), 6, 0.7)
    sc.marquer_lueur(t.masque(ellipse_pts(cx + 50, base - 130, 26, 20, 20)))
    for k in range(20):
        x, y = rnd.uniform(70, 190), rnd.uniform(90, 180)
        m = t.masque(ellipse_pts(x, y, 1.4, 1.4, 8))
        t.poser(t.couche_unie((170, 255, 190)), m, 0.9)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(3)))
    vignette(t, 0.35)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def sources_renouveau():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(53)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((110, 180, 250), (230, 246, 255), 0, 150), plein)
    vallee(t, sc, W, rnd, vive=True)
    # un arc-en-ciel au-dessus de la grande cascade
    for k, c in enumerate(((240, 90, 90), (250, 170, 70), (250, 230, 90), (110, 210, 110), (90, 160, 240), (150, 110, 220))):
        arc = ellipse_pts(W * 0.5, 120, 96 - k * 3, 76 - k * 3, 40, a0=math.pi, a1=2 * math.pi)
        t.trait(arc, c, 2.2, opacite=0.45)
    for k in range(24):                          # des gouttes qui scintillent
        x, y = rnd.uniform(W * 0.35, W * 0.65), rnd.uniform(90, 150)
        m = t.masque(ellipse_pts(x, y, 1.2, 1.2, 8))
        t.poser(t.couche_unie((255, 255, 255)), m)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(3)))
    vignette(t, 0.2)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("sources_vallee", sources_vallee, "Monde 4 : la vallée grise (PROPOSITION)"),
    ("sources_cerf", sources_cerf, "Monde 4 : le Cerf des sources (PROPOSITION)"),
    ("sources_renouveau", sources_renouveau, "Monde 4 : la Source-Mère jaillit (PROPOSITION)"),
]


# --------------------------------------------------------------------------
# v0.21 : monde 5, les Forges de Basalte (aspect : PROPOSITION)
# --------------------------------------------------------------------------
def volcan(t, sc, W, rnd, chaud):
    cx = W * 0.55
    roche, roche_o = (70, 70, 88), (40, 40, 54)
    pente = [(cx - 150, 160), (cx - 60, 70), (cx - 22, 44), (cx + 22, 44), (cx + 60, 70), (cx + 160, 160)]
    m = t.forme(pente, roche, contour=None)
    t.poser(t.couche_degrade((96, 96, 116), roche_o, 44, 160), m, 0.8)
    if chaud:                                        # coulées de lave sur les flancs
        for (x0, d) in ((cx - 12, -1), (cx + 8, 1), (cx - 2, -0.3)):
            pts = [(x0 + d * k * 6 + 3 * math.sin(k), 46 + k * 11) for k in range(10)]
            t.trait(pts, (255, 120, 40), 2.6)
            t.lueur(pts, (255, 110, 30), 5, 0.7)
            sc.marquer_lueur(t.masque(lisse_ouvert(pts, 4) + [(x0 + 4, 150), (x0 - 4, 150)]))
        lave = ellipse_pts(cx, 45, 22, 5, 24)
        t.forme(lave, (255, 170, 60), contour=None)
        t.lueur(lave, (255, 120, 40), 10, 0.9)
        for k in range(5):                           # fumée
            t.ellipse(cx - 6 + k * 4, 34 - k * 8, 10 + k * 3, 6 + k * 2, (120, 110, 110), contour=None, opacite=0.5)
    else:
        givre = ellipse_pts(cx, 45, 22, 5, 24)
        t.forme(givre, (200, 220, 240), contour=None)
        cristal = [(cx, 22), (cx + 6, 34), (cx + 3, 42), (cx - 3, 42), (cx - 6, 34)]
        mc = t.forme(cristal, (24, 14, 36), contour=(150, 200, 255), ep=0.5)
        t.lueur(cristal, (110, 50, 170), 4, 0.9)
        sc.marquer_lueur(mc.filter(ImageFilter.MaxFilter(7)))
    # orgues de basalte au premier plan
    x = -4
    while x < W + 4:
        w = rnd.uniform(5, 9)
        h = rnd.uniform(24, 60)
        m = t.forme([(x, 192), (x + w, 192), (x + w, 192 - h), (x + w / 2, 192 - h - 3), (x, 192 - h)],
                    (54, 54, 70), contour=(24, 24, 32), ep=0.5)
        t.poser(t.couche_degrade((90, 90, 110), (36, 36, 48), 192 - h, 192), m, 0.7)
        x += w
    # la ville de Hautefonte, accrochée au flanc
    for k in range(12):
        hx = cx - 90 + k * 13 + rnd.uniform(-3, 3)
        hy = 140 - abs(k - 6) * 3
        t.forme([(hx - 5, hy), (hx + 5, hy), (hx + 5, hy - 8), (hx - 5, hy - 8)], (90, 84, 92), contour=(30, 28, 34), ep=0.4)
        t.forme([(hx - 6, hy - 8), (hx + 6, hy - 8), (hx, hy - 13)], (50, 50, 64), contour=(30, 28, 34), ep=0.4)
        t.forme([(hx + 2, hy - 12), (hx + 4, hy - 12), (hx + 4, hy - 17), (hx + 2, hy - 17)], (70, 66, 74), contour=None)
        if chaud:
            t.ellipse(hx + 3, hy - 21, 3, 2.5, (150, 140, 140), contour=None, opacite=0.6)
            t.forme([(hx - 2, hy - 2), (hx + 1, hy - 2), (hx + 1, hy - 5), (hx - 2, hy - 5)], (255, 200, 110), contour=None)


def basalte_montagne():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(61)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((70, 80, 120), (170, 180, 210), 0, 160), plein)
    etoiles(t, 30, 60, graine=12)
    volcan(t, sc, W, rnd, chaud=False)
    for k in range(40):                              # des flocons de givre
        t.ellipse(rnd.uniform(0, W), rnd.uniform(0, 190), 0.8, 0.8, (240, 245, 255), contour=None, opacite=0.8)
    vignette(t, 0.4)
    return sc, dict(pan=1, particules=PART_POUSSIERE, pulse=1)


def basalte_forge():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(62)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((30, 22, 22), (70, 44, 30), 0, 192), plein)
    # le foyer de charbon, au fond
    foyer = ellipse_pts(60, 120, 34, 16, 24)
    t.forme(foyer, (255, 130, 40), contour=None)
    t.lueur(foyer, (255, 110, 30), 16, 0.9)
    sc.marquer_lueur(t.masque(foyer))
    # l'enclume
    enclume = [(96, 150), (190, 150), (176, 136), (206, 128), (196, 120), (110, 120), (100, 128), (112, 136)]
    m = t.forme(enclume, (80, 84, 96), contour=(20, 20, 26), ep=0.8)
    t.poser(t.couche_degrade((150, 150, 170), (50, 52, 60), 120, 150), m, 0.7)
    t.forme([(132, 150), (164, 150), (170, 192), (126, 192)], (60, 62, 70), contour=(20, 20, 26), ep=0.8)
    # le clou rouge sur l'enclume, et le marteau qui tombe juste
    clou = [(140, 119), (176, 119), (180, 116), (176, 113), (140, 113)]
    mc = t.forme(clou, (255, 150, 60), contour=None)
    t.lueur(clou, (255, 120, 40), 6, 0.8)
    sc.marquer_lueur(t.masque(clou))
    t.forme([(150, 66), (160, 66), (170, 108), (160, 108)], (120, 84, 50), contour=(40, 26, 16), ep=0.6)
    t.forme([(144, 92), (184, 82), (188, 98), (148, 108)], (150, 156, 170), contour=(30, 30, 36), ep=0.6)
    # des étincelles
    for k in range(40):
        a = rnd.uniform(-math.pi, 0)
        r = rnd.uniform(6, 60)
        x, y = 166 + r * math.cos(a), 112 + r * math.sin(a) * 0.8
        mm = t.masque(ellipse_pts(x, y, 1.0, 1.0, 6))
        t.poser(t.couche_unie((255, 220, 140)), mm)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=2)


def basalte_feu():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(63)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((60, 40, 70), (250, 150, 90), 0, 160), plein)
    volcan(t, sc, W, rnd, chaud=True)
    vignette(t, 0.3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=2)


CINEMATIQUES += [
    ("basalte_montagne", basalte_montagne, "Monde 5 : la montagne qui a froid (PROPOSITION)"),
    ("basalte_forge", basalte_forge, "Monde 5 : la leçon de Tobias (PROPOSITION)"),
    ("basalte_feu", basalte_feu, "Monde 5 : le cœur de la montagne se rallume (PROPOSITION)"),
]


# --------------------------------------------------------------------------
# v0.22 : Monde 6, le Plateau des Orages (PROPOSITION)
# --------------------------------------------------------------------------
def plateau_gres(t, sc, W, rnd, pluie):
    """Mesas de grès rouge, le village de Haut-Tonnerre et la Tour des Pluies."""
    # mesas au loin
    for (x0, x1, h, c) in ((-10, 70, 70, (150, 84, 64)), (90, 150, 54, (160, 92, 70)),
                           (210, 300, 80, (140, 78, 60)), (W - 60, W + 10, 60, (150, 86, 66))):
        m = t.forme([(x0, 150), (x0 + 8, 150 - h), (x1 - 8, 150 - h), (x1, 150)], c, contour=None)
        t.poser(t.couche_degrade(melange(c, (230, 170, 120), 0.3), melange(c, (60, 30, 30), 0.4), 150 - h, 150), m, 0.7)
    # le plateau
    sol = (186, 112, 76) if not pluie else (120, 110, 80)
    m = t.forme([(-4, 150), (W + 4, 150), (W + 4, 192), (-4, 192)], sol, contour=None)
    t.poser(t.couche_degrade(sol, melange(sol, (40, 20, 20), 0.5), 150, 192), m, 0.8)
    for k in range(18):                                   # craquelures (ou flaques)
        x, y = rnd.uniform(0, W), rnd.uniform(156, 190)
        if pluie:
            t.ellipse(x, y, rnd.uniform(5, 12), 1.4, (150, 170, 200), contour=None, opacite=0.7)
        else:
            t.trait([(x, y), (x + rnd.uniform(-8, 8), y + 3), (x + rnd.uniform(-8, 8), y + 5)], (110, 56, 40), 0.8)
    # la Tour des Pluies, à droite
    tx = W * 0.74
    t.forme([(tx - 12, 152), (tx + 12, 152), (tx + 8, 56), (tx - 8, 56)], (150, 96, 70), contour=(50, 26, 20), ep=0.6)
    t.forme([(tx - 14, 58), (tx + 14, 58), (tx + 10, 48), (tx - 10, 48)], (190, 120, 70), contour=(50, 26, 20), ep=0.6)
    t.forme([(tx - 1.5, 48), (tx + 1.5, 48), (tx + 1, 30), (tx - 1, 30)], (200, 130, 70), contour=None)
    if not pluie:
        cristal = [(tx, 18), (tx + 5, 26), (tx + 2, 32), (tx - 2, 32), (tx - 5, 26)]
        mc = t.forme(cristal, (24, 14, 36), contour=(170, 120, 255), ep=0.5)
        t.lueur(cristal, (110, 50, 170), 4, 0.9)
        sc.marquer_lueur(mc.filter(ImageFilter.MaxFilter(7)))
    # trois petites tours, une par côté du plateau
    for (x, h) in ((W * 0.12, 30), (W * 0.36, 24), (W * 0.55, 28)):
        t.forme([(x - 4, 150), (x + 4, 150), (x + 3, 150 - h), (x - 3, 150 - h)], (140, 90, 66), contour=(50, 26, 20), ep=0.4)
        lum = ellipse_pts(x, 148 - h, 2.4, 2.4, 10)
        ml = t.forme(lum, (255, 230, 140) if pluie else (90, 70, 60), contour=None)
        if pluie:
            sc.marquer_lueur(ml.filter(ImageFilter.MaxFilter(5)))
    # Haut-Tonnerre, au pied de la tour
    for k in range(9):
        hx = W * 0.40 + k * 12 + rnd.uniform(-2, 2)
        hy = 160 + (k % 2) * 3
        t.forme([(hx - 5, hy), (hx + 5, hy), (hx + 5, hy - 8), (hx - 5, hy - 8)], (170, 120, 90), contour=(50, 30, 26), ep=0.4)
        t.forme([(hx - 6, hy - 8), (hx + 6, hy - 8), (hx, hy - 13)], (120, 70, 44), contour=(50, 30, 26), ep=0.4)
        t.forme([(hx - 0.6, hy - 13), (hx + 0.6, hy - 13), (hx + 0.6, hy - 19), (hx - 0.6, hy - 19)], (200, 140, 80), contour=None)


def eclair(t, sc, x, y0, y1, rnd, epais=1.6):
    pts, y = [(x, y0)], y0
    while y < y1:
        y += rnd.uniform(6, 12)
        x += rnd.uniform(-8, 8)
        pts.append((x, min(y, y1)))
    t.trait(pts, (255, 250, 210), epais)
    t.lueur(pts, (200, 190, 255), 6, 0.9)
    sc.marquer_lueur(t.masque(lisse_ouvert(pts, 3) + [(pts[-1][0] + 2, y1), (pts[0][0] + 2, y0)]))


def orages_plateau():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(71)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((40, 30, 60), (130, 90, 110), 0, 150), plein)
    for k in range(14):                                   # nuages d'orage, lourds et secs
        t.ellipse(rnd.uniform(-20, W + 20), rnd.uniform(4, 46), rnd.uniform(30, 60), rnd.uniform(10, 18),
                  melange((50, 40, 70), (90, 76, 110), rnd.random()), contour=None, opacite=0.9)
    plateau_gres(t, sc, W, rnd, pluie=False)
    for x in (W * 0.2, W * 0.48, W * 0.9):
        eclair(t, sc, x, 30, 150, rnd)
    vignette(t, 0.35)
    return sc, dict(pan=1, particules=PART_POUSSIERE, pulse=2)


def orages_pluie():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(72)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((90, 100, 130), (170, 180, 200), 0, 150), plein)
    for k in range(12):                                   # nuages gris, chargés de pluie
        t.ellipse(rnd.uniform(-20, W + 20), rnd.uniform(4, 50), rnd.uniform(30, 60), rnd.uniform(10, 18),
                  melange((110, 116, 140), (150, 156, 176), rnd.random()), contour=None, opacite=0.9)
    plateau_gres(t, sc, W, rnd, pluie=True)
    vignette(t, 0.3)
    return sc, dict(pan=0, particules=PART_PLUIE, pulse=1)


CINEMATIQUES += [
    ("orages_plateau", orages_plateau, "Monde 6 : l'orage sans pluie (PROPOSITION)"),
    ("orages_pluie", orages_pluie, "Monde 6 : la pluie revient (PROPOSITION)"),
]


# --------------------------------------------------------------------------
# v0.23 : souvenirs (sépia) — mondes 7 et 8 (PROPOSITION)
# --------------------------------------------------------------------------
def sepia(fn):
    """Un souvenir : l'image d'origine, en sépia, bords assombris."""
    def f():
        sc, opts = fn()
        im = sc.t.img
        r, g, b, a = im.split()
        lum = Image.merge("RGB", (r, g, b)).convert("L")
        sr = lum.point(lambda v: min(255, int(v * 1.05 + 28)))
        sg = lum.point(lambda v: min(255, int(v * 0.86 + 14)))
        sb = lum.point(lambda v: min(255, int(v * 0.62 + 4)))
        sep = Image.merge("RGBA", (sr, sg, sb, a))
        sc.t.img = Image.blend(im, sep, 0.82)
        vignette(sc.t, 0.6)
        opts = dict(opts)
        opts["particules"] = PART_POUSSIERE
        return sc, opts
    return f


def buste(t, nom, expr, cx, larg, tenue=None):
    b = PO.portrait(PERSO[nom], expr, 0, 0, k=8, cadrage=(6, 6, 94, 100), taille="rgba",
                    fond_fn=lambda tt: None, tenue_force=tenue)
    haut_b = larg * 94 / 88
    y0 = H - haut_b + 2
    b = b.resize((int(larg * t.k), int(haut_b * t.k)), Image.LANCZOS)
    t.img.paste(b, (int((cx - larg / 2) * t.k), int(y0 * t.k)), b)


def flash_bar():
    """Le défi de boisson : la rencontre d'Angel et d'Elior, dans un bar (fiche d'Elior §10).
    Le décor du bar est une PROPOSITION ; Angel a ici sa forme masculine."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((70, 40, 30), (140, 86, 50), 0, H), plein)
    # étagères et bouteilles
    rnd = random.Random(81)
    for y in (30, 62):
        t.forme([(0, y), (W, y), (W, y + 4), (0, y + 4)], (60, 36, 24), contour=None)
        x = 4
        while x < W - 6:
            hb = rnd.uniform(14, 24)
            c = rnd.choice(((90, 140, 80), (140, 60, 40), (200, 170, 90), (80, 90, 150)))
            t.forme([(x, y), (x + 6, y), (x + 6, y - hb + 6), (x + 4, y - hb), (x + 2, y - hb), (x, y - hb + 6)],
                    c, contour=(30, 20, 16), ep=0.4, opacite=0.9)
            x += rnd.uniform(9, 14)
    # lampes
    for x in (60, 196):
        lamp = ellipse_pts(x, 14, 10, 6, 16)
        t.forme(lamp, (255, 210, 130), contour=None)
        t.lueur(lamp, (255, 170, 80), 18, 0.8)
    # les deux (bustes)
    buste(t, "Angel (démon)", "sourire", 76, 126)
    buste(t, "Elior", "sourire", 184, 120)
    # le comptoir et la rangée de verres vides
    t.forme([(0, 178), (W, 178), (W, H), (0, H)], (96, 56, 32), contour=(40, 24, 16), ep=0.8)
    t.forme([(0, 175), (W, 175), (W, 180), (0, 180)], (130, 80, 46), contour=None)
    for k in range(16):
        x = 8 + k * 15.5
        verre = [(x, 175), (x + 6, 175), (x + 7, 163), (x - 1, 163)]
        t.forme(verre, (230, 240, 250), contour=(160, 170, 180), ep=0.4, opacite=0.45)
        if k % 5 == 0:
            t.forme([(x + 0.5, 175), (x + 5.5, 175), (x + 6, 171), (x, 171)], (230, 170, 60), contour=None, opacite=0.8)
    vignette(t, 0.4)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def flash_mere():
    """La mère d'Elior, paralysée et hospitalisée (fiche d'Elior §9). Elior est vu de dos ;
    le visage de sa mère n'est pas montré (aucun détail inventé)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((214, 220, 226), (170, 180, 190), 0, H), plein)
    # la fenêtre et sa lumière
    fen = [(150, 20), (230, 20), (230, 100), (150, 100)]
    t.forme(fen, (250, 246, 230), contour=(120, 120, 130), ep=1.0)
    t.trait([(190, 20), (190, 100)], (120, 120, 130), 1.0)
    t.trait([(150, 60), (230, 60)], (120, 120, 130), 1.0)
    t.flou_couche([(130, 20), (240, 20), (200, 192), (60, 192)], (255, 246, 210), 6, 0.35)
    # le lit
    t.forme([(40, 120), (210, 120), (214, 160), (36, 160)], (236, 238, 244), contour=(140, 144, 160), ep=0.8)
    t.forme([(36, 160), (214, 160), (214, 176), (36, 176)], (150, 156, 170), contour=(100, 104, 120), ep=0.6)
    t.forme(ellipse_pts(70, 118, 26, 10, 20), (250, 250, 255), contour=(170, 170, 190), ep=0.6)
    # la mère, endormie (cheveux, couverture)
    t.forme(ellipse_pts(70, 112, 12, 9, 20), (150, 146, 150), contour=None)
    t.forme([(84, 118), (200, 116), (206, 150), (84, 148)], (180, 200, 214), contour=(120, 140, 160), ep=0.6)
    # une main posée sur la couverture
    t.forme(ellipse_pts(132, 128, 6, 3, 12), (236, 206, 190), contour=None)
    # Elior, debout près du lit, de dos
    elior = dict(PERSO["Elior"]); elior["_coiffure"] = "long"
    silhouette_dos(t, 168, 200, 92, elior, "eleve", rim=(255, 240, 210))
    vignette(t, 0.35)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


# --------------------------------------------------------------------------
# v0.23 : Monde 7, le Bastion des Remparts (PROPOSITION)
# --------------------------------------------------------------------------
def haute_garde(t, sc, W, rnd, egide):
    """La ville fortifiée sur sa colline : trois enceintes, la citadelle au sommet."""
    colline = [(-4, 192), (-4, 150), (60, 130), (W / 2, 110), (W - 60, 130), (W + 4, 150), (W + 4, 192)]
    m = t.forme(lisse_ouvert(colline, 8) + [(W + 4, 192)], (70, 80, 66), contour=None)
    t.poser(t.couche_degrade((90, 100, 80), (30, 34, 30), 110, 192), m, 0.8)
    pierre, pierre_o = (150, 150, 164), (90, 90, 106)
    for (r, y, h) in ((118, 150, 16), (84, 128, 18), (50, 106, 20)):
        cx = W / 2
        mur = [(cx - r, y), (cx + r, y), (cx + r, y - h), (cx - r, y - h)]
        mm = t.forme(mur, pierre, contour=(40, 40, 50), ep=0.6)
        t.poser(t.couche_degrade(pierre, pierre_o, y - h, y), mm, 0.6)
        for x in range(int(cx - r), int(cx + r), 6):                 # créneaux
            t.forme([(x, y - h), (x + 3, y - h), (x + 3, y - h - 3), (x, y - h - 3)], pierre, contour=None)
        for s in (-1, 1):                                            # tours
            tx = cx + s * r
            t.forme([(tx - 6, y + 2), (tx + 6, y + 2), (tx + 6, y - h - 10), (tx - 6, y - h - 10)], pierre_o,
                    contour=(40, 40, 50), ep=0.6)
            t.forme([(tx - 8, y - h - 10), (tx + 8, y - h - 10), (tx, y - h - 22)], (70, 74, 90), contour=None)
    # la citadelle
    t.forme([(W / 2 - 16, 86), (W / 2 + 16, 86), (W / 2 + 16, 46), (W / 2 - 16, 46)], pierre,
            contour=(40, 40, 50), ep=0.6)
    t.forme([(W / 2 - 20, 46), (W / 2 + 20, 46), (W / 2, 26)], (70, 74, 90), contour=None)
    # étendards rouges
    for x in (W / 2 - 84, W / 2 + 84, W / 2):
        y0 = 104 if x != W / 2 else 26
        t.trait([(x, y0), (x, y0 - 18)], (60, 40, 30), 0.8)
        t.forme([(x, y0 - 18), (x + 10, y0 - 15), (x, y0 - 11)], (190, 40, 50), contour=None)
    # la Grande Égide (dôme)
    pts = [(W / 2 + 130 * math.cos(a), 150 - 130 * math.sin(a)) for a in [i * math.pi / 40 for i in range(41)]]
    if egide:
        t.trait(pts, (150, 240, 190), 2.2)
        t.trait(pts, (220, 255, 230), 0.8)
        for k in range(18):                                          # runes
            a = rnd.uniform(0.2, math.pi - 0.2)
            x, y = W / 2 + 128 * math.cos(a), 150 - 128 * math.sin(a)
            mm = t.masque(ellipse_pts(x, y, 1.6, 1.6, 8))
            t.poser(t.couche_unie((250, 230, 140)), mm)
            sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    else:
        for i in range(0, 40, 2):                                    # l'égide en lambeaux
            if rnd.random() < 0.45:
                t.trait(pts[i:i + 2], (150, 120, 220), 0.6)


def remparts_siege():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(91)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((40, 30, 70), (150, 100, 130), 0, 150), plein)
    haute_garde(t, sc, W, rnd, egide=False)
    # l'armée d'ombres, au premier plan
    for k in range(60):
        x, y = rnd.uniform(0, W), rnd.uniform(166, 190)
        h = rnd.uniform(10, 16)
        t.forme([(x - 3, y), (x + 3, y), (x + 2, y - h), (x - 2, y - h)], (20, 12, 30), contour=None)
        t.forme(ellipse_pts(x, y - h - 2, 2.6, 2.6, 10), (20, 12, 30), contour=None)
        for e in (-1, 1):
            mm = t.masque(ellipse_pts(x + e, y - h - 2.4, 0.6, 0.5, 6))
            t.poser(t.couche_unie((200, 130, 255)), mm)
            sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    vignette(t, 0.4)
    return sc, dict(pan=1, particules=PART_OMBRES, pulse=2)


def remparts_egide():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(92)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((110, 150, 210), (255, 210, 160), 0, 150), plein)
    haute_garde(t, sc, W, rnd, egide=True)
    vignette(t, 0.3)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=2)


# --------------------------------------------------------------------------
# v0.23 : Monde 8, les Ruines du Sablier (PROPOSITION)
# --------------------------------------------------------------------------
def ammare(t, sc, W, rnd, temps_arrete, ancre=True):
    """Ammaré : ruines de grès pâle, le palais au grand sablier."""
    m = t.forme([(-4, 150), (W + 4, 150), (W + 4, 192), (-4, 192)], (230, 200, 140), contour=None)
    t.poser(t.couche_degrade((240, 214, 160), (170, 130, 80), 150, 192), m, 0.8)
    gres, gres_o = (226, 204, 160), (170, 140, 100)
    for k in range(10):                                               # maisons en ruine
        x = rnd.uniform(0, W)
        h = rnd.uniform(14, 34)
        w = rnd.uniform(16, 30)
        haut = [(x, 152), (x + w, 152), (x + w, 152 - h + rnd.uniform(0, 8)), (x + w * 0.6, 152 - h),
                (x + w * 0.3, 152 - h + rnd.uniform(2, 10)), (x, 152 - h + 4)]
        mm = t.forme(haut, gres, contour=(110, 86, 60), ep=0.5)
        t.poser(t.couche_degrade(gres, gres_o, 152 - h, 152), mm, 0.6)
    # le palais et sa tour au sablier
    px = W * 0.5
    t.forme([(px - 50, 152), (px + 50, 152), (px + 46, 100), (px - 46, 100)], gres, contour=(110, 86, 60), ep=0.6)
    t.forme([(px - 14, 100), (px + 14, 100), (px + 12, 40), (px - 12, 40)], gres, contour=(110, 86, 60), ep=0.6)
    hg = [(px - 10, 22), (px + 10, 22), (px + 1.5, 32), (px + 10, 42), (px - 10, 42), (px - 1.5, 32)]
    t.forme(hg, (200, 230, 240), contour=(120, 100, 60), ep=0.6, opacite=0.85)
    t.forme([(px - 7, 40), (px + 7, 40), (px, 33)], (240, 200, 90), contour=None)
    if not temps_arrete:
        t.trait([(px, 30), (px, 39)], (240, 200, 90), 0.6)
    if ancre:
        cristal = [(px, 6), (px + 5, 13), (px + 2, 19), (px - 2, 19), (px - 5, 13)]
        t.forme(cristal, (24, 14, 36), contour=(170, 120, 255), ep=0.5)
        t.lueur(cristal, (110, 50, 170), 4, 0.9)
        sc.marquer_lueur(t.masque(cristal).filter(ImageFilter.MaxFilter(7)))
    # le sable suspendu (le temps arrêté) ou qui retombe
    for k in range(160 if temps_arrete else 80):
        x, y = rnd.uniform(0, W), rnd.uniform(40, 150)
        if temps_arrete:
            t.ellipse(x, y, 0.7, 0.7, (240, 210, 140), contour=None, opacite=0.9)
        else:
            t.trait([(x, y), (x - 1, y + 4)], (240, 210, 140), 0.4)


def sablier_ruines():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(101)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((150, 180, 220), (250, 220, 170), 0, 150), plein)
    t.ellipse(260, 50, 14, 14, (255, 240, 200), contour=None)
    ammare(t, sc, W, rnd, temps_arrete=True)
    vignette(t, 0.3)
    return sc, dict(pan=1, particules=PART_AUCUNE, pulse=1)


def sablier_temps():
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(102)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((120, 90, 150), (255, 170, 100), 0, 150), plein)
    t.ellipse(60, 120, 18, 18, (255, 220, 150), contour=None)
    t.lueur(ellipse_pts(60, 120, 18, 18), (255, 160, 80), 14, 1.0)
    ammare(t, sc, W, rnd, temps_arrete=False, ancre=False)
    vignette(t, 0.35)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def sablier_barriere():
    """Au loin, la barrière d'ombre de Nox se déchire : un château apparaît (silhouette)."""
    W = 256
    sc = Scene(W, 3)
    t = sc.t
    rnd = random.Random(103)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((30, 24, 50), (120, 80, 110), 0, 150), plein)
    etoiles(t, 40, 80, graine=12)
    m = t.forme([(-4, 150), (W + 4, 150), (W + 4, 192), (-4, 192)], (60, 50, 60), contour=None)
    t.poser(t.couche_degrade((90, 70, 80), (20, 16, 24), 150, 192), m, 0.8)
    # le château (silhouette seulement)
    cx = W / 2
    sil = [(cx - 40, 150), (cx - 40, 110), (cx - 30, 110), (cx - 30, 80), (cx - 22, 70), (cx - 14, 80),
           (cx - 14, 100), (cx - 4, 100), (cx - 4, 60), (cx, 44), (cx + 4, 60), (cx + 4, 100), (cx + 14, 100),
           (cx + 14, 84), (cx + 22, 74), (cx + 30, 84), (cx + 30, 110), (cx + 40, 110), (cx + 40, 150)]
    t.forme(sil, (14, 10, 20), contour=None)
    # la barrière qui se brise : un dôme d'ombre fendu
    pts = [(cx + 100 * math.cos(a), 150 - 100 * math.sin(a)) for a in [i * math.pi / 30 for i in range(31)]]
    for i in range(0, 30):
        if rnd.random() < 0.6:
            t.trait(pts[i:i + 2], (120, 60, 180), 1.2)
    for k in range(24):
        a = rnd.uniform(0.1, math.pi - 0.1)
        r = rnd.uniform(70, 110)
        x, y = cx + r * math.cos(a), 150 - r * math.sin(a)
        t.forme([(x, y), (x + 4, y + 1), (x + 1, y + 5)], (90, 40, 140), contour=None, opacite=0.8)
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


# --------------------------------------------------------------------------
# v0.24 : la carte des mondes (menu « Mondes ») — PROPOSITION
# --------------------------------------------------------------------------
MONDES_CARTE = [  # (numéro, x, y, nom) : autour du château de Nox
    (1, 46, 44, "Archipel de Brumevent"), (2, 34, 104, "Forêt de Cendrelune"),
    (3, 58, 160, "Cité des Reflets"), (4, 128, 168, "Vallée des Sources"),
    (5, 198, 160, "Forges de Basalte"), (6, 222, 104, "Plateau des Orages"),
    (7, 208, 44, "Bastion des Remparts"), (8, 128, 30, "Ruines du Sablier"),
]


def carte_mondes_dessin(t, sc, W):
    rnd = random.Random(140)
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((236, 220, 180), (206, 180, 136), 0, H), plein)      # parchemin
    t.grain(6, 3, masque=plein)
    for k in range(30):                                                         # taches
        t.ellipse(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(6, 20), rnd.uniform(4, 12),
                  (190, 160, 116), contour=None, opacite=0.18)
    # la route des cercles, en pointillés : 1 -> 8, puis le château
    pts = [(x, y) for (_, x, y, _) in MONDES_CARTE] + [(128, 92)]
    for (a, b) in zip(pts, pts[1:]):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 6)
        for i in range(1, n, 2):
            x0, y0 = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            x1, y1 = a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n
            t.trait([(x0, y0), (x1, y1)], (130, 70, 50), 0.8)
    # le château de Nox, sous sa barrière d'ombre
    cx, cy = 128, 98
    dome = [(cx + 34 * math.cos(a), cy - 30 * math.sin(a)) for a in [i * math.pi / 24 for i in range(25)]]
    t.forme(dome + [(cx - 34, cy + 6), (cx + 34, cy + 6)], (60, 30, 80), contour=None, opacite=0.35)
    t.trait(dome, (90, 40, 120), 1.0)
    sil = [(cx - 18, cy + 4), (cx - 18, cy - 8), (cx - 12, cy - 8), (cx - 12, cy - 20), (cx - 8, cy - 26),
           (cx - 4, cy - 20), (cx - 4, cy - 12), (cx - 2, cy - 12), (cx - 2, cy - 30), (cx, cy - 36),
           (cx + 2, cy - 30), (cx + 2, cy - 12), (cx + 4, cy - 12), (cx + 4, cy - 20), (cx + 8, cy - 26),
           (cx + 12, cy - 20), (cx + 12, cy - 8), (cx + 18, cy - 8), (cx + 18, cy + 4)]
    t.forme(sil, (30, 20, 36), contour=None)
    # les huit mondes, chacun avec sa petite vignette
    for (num, x, y, nom) in MONDES_CARTE:
        if num == 1:   # îles flottantes
            for (dx, dy) in ((-8, 2), (6, -3), (2, 8)):
                t.forme(ellipse_pts(x + dx, y + dy, 7, 3, 12), (110, 170, 110), contour=(70, 90, 70), ep=0.4)
                t.forme([(x + dx - 6, y + dy + 1), (x + dx + 6, y + dy + 1), (x + dx, y + dy + 7)], (120, 110, 130),
                        contour=None)
        elif num == 2:  # forêt sous la lune
            t.ellipse(x + 10, y - 12, 4, 4, (250, 246, 210), contour=None)
            for dx in (-10, -4, 2, 8):
                t.forme([(x + dx - 4, y + 6), (x + dx + 4, y + 6), (x + dx, y - 8)], (40, 60, 56), contour=None)
        elif num == 3:  # ville blanche au bord d'un lac
            t.forme(ellipse_pts(x, y + 6, 16, 4, 16), (120, 160, 210), contour=None)
            for dx in (-8, -2, 4):
                t.forme([(x + dx, y + 3), (x + dx + 5, y + 3), (x + dx + 5, y - 5), (x + dx, y - 5)], (240, 236, 244),
                        contour=(140, 130, 160), ep=0.3)
                t.forme([(x + dx - 1, y - 5), (x + dx + 6, y - 5), (x + dx + 2.5, y - 9)], (110, 70, 150), contour=None)
        elif num == 4:  # vallée verte et cascade
            t.forme([(x - 16, y + 6), (x - 6, y - 8), (x, y), (x + 6, y - 9), (x + 16, y + 6)], (90, 150, 90),
                    contour=(60, 100, 60), ep=0.4)
            t.trait([(x - 1, y - 3), (x - 1, y + 6)], (150, 200, 240), 1.0)
        elif num == 5:  # volcan
            t.forme([(x - 16, y + 6), (x - 4, y - 10), (x + 4, y - 10), (x + 16, y + 6)], (70, 66, 76),
                    contour=(40, 36, 44), ep=0.4)
            t.forme([(x - 4, y - 10), (x + 4, y - 10), (x, y - 6)], (240, 110, 40), contour=None)
        elif num == 6:  # plateau rouge et éclair
            t.forme([(x - 16, y + 6), (x - 12, y - 4), (x + 12, y - 4), (x + 16, y + 6)], (180, 100, 70),
                    contour=(110, 60, 40), ep=0.4)
            t.trait([(x + 2, y - 16), (x - 2, y - 10), (x + 2, y - 9), (x - 1, y - 4)], (240, 200, 60), 0.9)
        elif num == 7:  # ville fortifiée
            for r in (14, 9):
                t.forme([(x - r, y + 5), (x + r, y + 5), (x + r, y - 10 + r * 0.6), (x - r, y - 10 + r * 0.6)],
                        (160, 160, 172), contour=(80, 80, 90), ep=0.3)
            t.forme([(x - 3, y - 8), (x + 3, y - 8), (x + 3, y - 15), (x - 3, y - 15)], (150, 150, 164), contour=None)
            t.forme([(x, y - 15), (x + 5, y - 13), (x, y - 11)], (190, 40, 50), contour=None)
        elif num == 8:  # désert et sablier
            t.forme(ellipse_pts(x, y + 6, 18, 4, 16), (230, 200, 140), contour=None)
            t.forme([(x - 5, y - 10), (x + 5, y - 10), (x + 1, y - 3), (x + 5, y + 4), (x - 5, y + 4), (x - 1, y - 3)],
                    (230, 200, 120), contour=(120, 90, 50), ep=0.4)
        # le numéro, dans un cercle
        t.forme(ellipse_pts(x + 13, y + 9, 5, 5, 14), (250, 240, 210), contour=(120, 70, 50), ep=0.6)
    # rose des vents
    t.trait([(240, 160), (240, 180)], (120, 70, 50), 0.6)
    t.trait([(230, 170), (250, 170)], (120, 70, 50), 0.6)
    vignette(t, 0.35)


def carte_mondes():
    W = 256
    sc = Scene(W, 3)
    carte_mondes_dessin(sc.t, sc, W)
    # les numéros (dessinés après la toile, en pixels de la DS)
    d = ImageDraw.Draw(sc.t.img)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(7 * sc.t.k))
    except OSError:
        f = ImageFont.load_default()
    for (num, x, y, nom) in MONDES_CARTE:
        d.text(((x + 13) * sc.t.k, (y + 9) * sc.t.k), str(num), fill=(110, 50, 30), font=f, anchor="mm")
    return sc, dict(pan=0, particules=PART_AUCUNE, pulse=0)


def carte_mondes_grande(chemin):
    """La même carte, en grand, avec le nom de chaque monde (pour la documentation)."""
    from dessin import Toile as _T
    k = 5
    t = _T(256, H, k)
    sc = type("S", (), {"marquer_lueur": lambda self, *a, **b: None})()
    carte_mondes_dessin(t, sc, 256)
    im = t.img.convert("RGB")
    d = ImageDraw.Draw(im)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    persos = {1: "Kaël", 2: "Léo", 3: "Noam", 4: "Élina", 5: "Soren", 6: "Seth", 7: "Elior", 8: "Angel"}
    for (num, x, y, nom) in MONDES_CARTE:
        d.text(((x + 13) * k, (y + 9) * k), str(num), fill=(110, 50, 30), font=fb, anchor="mm")
        d.text((x * k, (y + 18) * k), "%s (%s)" % (nom, persos[num]), fill=(60, 30, 20), font=fs, anchor="mm",
               stroke_width=3, stroke_fill=(240, 226, 190))
    d.text((128 * k, 112 * k), "Château de Nox", fill=(50, 20, 60), font=fb, anchor="mm",
           stroke_width=3, stroke_fill=(240, 226, 190))
    d.text((128 * k, 8 * k), "Carte des huit mondes (PROPOSITION)", fill=(80, 40, 20), font=fb, anchor="mm",
           stroke_width=3, stroke_fill=(240, 226, 190))
    im.save(chemin)


CINEMATIQUES += [("carte_mondes", carte_mondes, "Menu : la carte des huit mondes (PROPOSITION)")]


# --------------------------------------------------------------------------
# v0.25 : le château de Nox, et la fin du chapitre 1 (PROPOSITION de mise en scène)
# --------------------------------------------------------------------------
def silhouette_chateau(t, cx, base, h, couleur):
    sil = [(cx - 0.55 * h, base), (cx - 0.55 * h, base - 0.35 * h), (cx - 0.4 * h, base - 0.35 * h),
           (cx - 0.4 * h, base - 0.6 * h), (cx - 0.33 * h, base - 0.72 * h), (cx - 0.26 * h, base - 0.6 * h),
           (cx - 0.26 * h, base - 0.48 * h), (cx - 0.08 * h, base - 0.48 * h), (cx - 0.08 * h, base - 0.86 * h),
           (cx, base - h), (cx + 0.08 * h, base - 0.86 * h), (cx + 0.08 * h, base - 0.48 * h),
           (cx + 0.26 * h, base - 0.48 * h), (cx + 0.26 * h, base - 0.62 * h), (cx + 0.33 * h, base - 0.74 * h),
           (cx + 0.4 * h, base - 0.62 * h), (cx + 0.4 * h, base - 0.35 * h), (cx + 0.55 * h, base - 0.35 * h),
           (cx + 0.55 * h, base)]
    return t.forme(sil, couleur, contour=None)


def chateau_nox():
    W = 320
    sc = Scene(W, 3)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((14, 8, 26), (70, 40, 90), 0, H), plein)
    etoiles(t, 70, 100, graine=21)
    # le rocher au-dessus du vide
    roc = [(W / 2 - 90, 150), (W / 2 + 90, 150), (W / 2 + 60, 178), (W / 2 + 20, 192), (W / 2 - 30, 190),
           (W / 2 - 70, 172)]
    t.forme(roc, (30, 22, 36), contour=(60, 40, 80), ep=0.6)
    silhouette_chateau(t, W / 2, 152, 110, (18, 12, 24))
    fen = ellipse_pts(W / 2, 64, 2.2, 3, 10)
    m = t.forme(fen, (190, 140, 255), contour=None)
    t.lueur(fen, (150, 90, 230), 8, 0.9)
    sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(5)))
    # les restes de la barrière, au premier plan
    rnd = random.Random(31)
    for k in range(30):
        x, y = rnd.uniform(0, W), rnd.uniform(110, 192)
        t.forme([(x, y), (x + 5, y + 1), (x + 1, y + 6)], (80, 40, 120), contour=None, opacite=0.7)
    vignette(t, 0.45)
    return sc, dict(pan=1, particules=PART_OMBRES, pulse=2)


def nox_trone():
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((24, 12, 34), (60, 20, 40), 0, H), plein)
    # rideaux rouges et trône
    for x0 in (0, W - 40):
        t.forme([(x0, 0), (x0 + 40, 0), (x0 + 40, H), (x0, H)], (90, 20, 36), contour=None)
        for k in range(5):
            t.trait([(x0 + 4 + k * 8, 0), (x0 + 4 + k * 8, H)], (60, 12, 26), 1.2)
    t.forme([(W / 2 - 60, H), (W / 2 - 60, 30), (W / 2 - 40, 10), (W / 2 + 40, 10), (W / 2 + 60, 30), (W / 2 + 60, H)],
            (30, 14, 30), contour=(120, 60, 140), ep=1.0)
    t.forme([(W / 2 - 46, H), (W / 2 - 46, 36), (W / 2 + 46, 36), (W / 2 + 46, H)], (110, 24, 44), contour=None)
    for x in (60, 196):                               # flammes violettes
        f = ellipse_pts(x, 26, 4, 7, 12)
        mm = t.forme(f, (200, 150, 255), contour=None)
        t.lueur(f, (150, 80, 230), 10, 0.9)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(5)))
    buste(t, "Nox", "neutre", W / 2, 140)
    vignette(t, 0.5)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=2)


def angel_sacrifice():
    """Angel se jette devant Elior. Vu de loin, en silhouettes, dans une grande lumière :
    pas de blessure montrée."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((20, 10, 30), (50, 24, 60), 0, H), plein)
    # la lance d'ombre, venue de la gauche
    lance = [(0, 96), (150, 100), (0, 104)]
    t.forme(lance, (10, 4, 16), contour=(140, 80, 220), ep=1.0)
    t.lueur(lance, (110, 50, 180), 8, 0.8)
    # la lumière, au point d'impact
    lum = ellipse_pts(150, 100, 26, 26, 24)
    m = t.forme(lum, (255, 236, 200), contour=None, opacite=0.85)
    t.lueur(lum, (255, 200, 140), 30, 1.0)
    sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(9)), 120)
    # Angel (bras ouverts) et Elior derrière : de simples silhouettes à contre-jour
    angel = dict(PERSO["Angel (ange)"]) if "Angel (ange)" in PERSO else dict(PERSO["Angel (démon)"])
    silhouette_dos(t, 160, 176, 96, angel, "eleve", rim=(255, 230, 190))
    elior = dict(PERSO["Elior"]); elior["_coiffure"] = "long"
    silhouette_dos(t, 214, 186, 84, elior, "eleve", rim=(200, 170, 255))
    vignette(t, 0.55)
    return sc, dict(pan=0, particules=PART_AMES, pulse=1)


def fin_chapitre_1():
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    t.poser(t.couche_unie((4, 2, 6)), Image.new("L", t.img.size, 255))
    d = ImageDraw.Draw(t.img)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", int(16 * t.k))
    except OSError:
        f = ImageFont.load_default()
    d.text((128 * t.k, 92 * t.k), "Fin du chapitre 1", fill=(200, 190, 215), font=f, anchor="mm")
    return sc, dict(pan=0, particules=PART_AUCUNE, pulse=0)


def chaos_apparition():
    """Chapitre 2 : Chaos attend dans le grand hall de la maison d'Angel (PROPOSITION).
    Marques violettes de sa magie, aucune forme démoniaque montrée."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((30, 24, 36), (70, 50, 60), 0, H), plein)
    # le hall : hautes fenêtres sombres, grand escalier
    for x0 in (18, 72, 156, 210):
        t.forme([(x0, 18), (x0 + 28, 18), (x0 + 28, 96), (x0, 96)], (40, 46, 70), contour=(110, 90, 70), ep=1.0)
        t.trait([(x0 + 14, 18), (x0 + 14, 96)], (110, 90, 70), 1.0)
    t.forme([(70, H), (100, 120), (156, 120), (186, H)], (80, 40, 40), contour=None)
    rnd = random.Random(26)
    for _ in range(14):                                  # éclats de magie du Chaos
        x, y = rnd.randint(20, W - 20), rnd.randint(20, 150)
        f = ellipse_pts(x, y, 2, 2, 8)
        mm = t.forme(f, (200, 140, 255), contour=None)
        t.lueur(f, (140, 70, 220), 6, 0.8)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    buste(t, "Chaos", "sourire", W / 2, 140)
    vignette(t, 0.5)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=2)


def machine_dimensions():
    """Chapitre 2, fin du laboratoire n° 5 : la machine d'Angel se réveille (PROPOSITION).
    Un grand anneau de cuivre ; dedans, cinq lueurs, une par porte."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((20, 18, 30), (60, 46, 40), 0, H), plein)
    cx, cy = W / 2, 92
    for r, c in ((78, (120, 74, 40)), (70, (186, 112, 60)), (64, (60, 40, 30))):
        t.forme(ellipse_pts(cx, cy, r, r, 64), c, contour=None)
    fond_anneau = t.forme(ellipse_pts(cx, cy, 58, 58, 64), (30, 26, 50), contour=None)
    t.lueur(ellipse_pts(cx, cy, 58, 58, 64), (150, 120, 255), 10, 0.9)
    sc.marquer_lueur(fond_anneau.filter(ImageFilter.MaxFilter(3)))
    couleurs = [(255, 120, 90), (120, 200, 255), (255, 210, 110), (150, 255, 170), (210, 140, 255)]
    import math
    for k, col in enumerate(couleurs):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        x, y = cx + 34 * math.cos(a), cy + 34 * math.sin(a)
        f = ellipse_pts(x, y, 7, 7, 16)
        mm = t.forme(f, col, contour=None)
        t.lueur(f, col, 8, 0.9)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    for x0 in (20, 214):                          # sabliers de chaque côté
        t.forme([(x0, 110), (x0 + 22, 110), (x0 + 11, 140)], (230, 200, 130), contour=(190, 150, 70), ep=1.0)
        t.forme([(x0 + 11, 140), (x0, 170), (x0 + 22, 170)], (230, 200, 130), contour=(190, 150, 70), ep=1.0)
    t.forme([(0, 172), (W, 172), (W, H), (0, H)], (40, 34, 36), contour=None)
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=2)


YEUX_CHAOS = [(118, 115), (147, 115)]     # position des yeux du buste de Chaos (centré en 128, 140)


def chaos_controle():
    """Dimension 1 : Nox contrôle Chaos avec ses propres pouvoirs (DidiKaria). La magie de Nox est
    violette : les yeux de Chaos prennent cette couleur (règle des yeux)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((24, 10, 40), (70, 30, 100), 0, H), plein)
    rnd = random.Random(31)
    for _ in range(18):                                   # volutes de magie violette
        x, y = rnd.randint(10, W - 10), rnd.randint(10, 170)
        f = ellipse_pts(x, y, rnd.randint(2, 5), rnd.randint(2, 4), 10)
        mm = t.forme(f, (170, 90, 245), contour=None)
        t.lueur(f, (120, 50, 210), 8, 0.8)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    buste(t, "Chaos", "neutre", W / 2, 140)
    for (x, y) in YEUX_CHAOS:                             # les yeux deviennent violets
        f = ellipse_pts(x, y, 4, 2.6, 12)
        mm = t.forme(f, (175, 80, 250), contour=None)
        t.lueur(f, (160, 70, 235), 6, 1.0)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    vignette(t, 0.55)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=2)


def archipel_vue():
    """Dimension 1 : l'arrivée dans l'Archipel Suspendu (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((120, 170, 235), (220, 235, 250), 0, H), plein)
    rnd = random.Random(7)
    for _ in range(9):                                    # nuages
        x, y = rnd.randint(0, W), rnd.randint(20, 170)
        for k in range(4):
            t.forme(ellipse_pts(x + k * 9, y + (k % 2) * 3, 12, 6, 16), (250, 250, 255), contour=None)
    for (cx, cy, rx) in ((60, 110, 40), (180, 80, 32), (225, 150, 20), (110, 170, 18), (20, 60, 14)):
        t.forme([(cx - rx, cy), (cx + rx, cy), (cx + rx * 0.4, cy + rx * 0.9), (cx - rx * 0.3, cy + rx * 1.1)],
                (110, 96, 90), contour=(80, 70, 66), ep=1.0)
        t.forme(ellipse_pts(cx, cy, rx, rx * 0.28, 24), (80, 160, 70), contour=None)
        t.forme([(cx - 4, cy - 2), (cx + 4, cy - 2), (cx, cy - rx * 0.5)], (60, 120, 60), contour=None)
    for k in range(4):                                    # un pont de nuages
        t.forme(ellipse_pts(100 + k * 18, 104 - k * 6, 10, 4, 12), (255, 255, 255), contour=None)
    vignette(t, 0.3)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def foret_vue():
    """Dimension 2 : la Forêt de Verre, fendue de violet (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((40, 70, 90), (120, 170, 170), 0, H), plein)
    rnd = random.Random(12)
    arbres = sorted(((rnd.randint(0, W), rnd.randint(20, 90), rnd.uniform(0.6, 1.3)) for _ in range(11)),
                    key=lambda a: a[2])
    for k, (x, cy, e) in enumerate(arbres):               # troncs de verre, du plus loin au plus proche
        w = 3 + 5 * e
        clair = int(150 + 70 * e)
        t.forme([(x, cy + 10), (x + w, cy + 10), (x + w + 3, 190), (x - 3, 190)],
                (clair - 40, clair, min(255, clair + 15)), contour=(100, 160, 180), ep=1.0)
        for (dx, dy, r) in ((0, 0, 1.0), (-12 * e, 10, 0.7), (12 * e, 8, 0.75)):
            t.forme(ellipse_pts(x + w / 2 + dx, cy + dy, 18 * e * r, 14 * e * r, 18),
                    (clair - 20, min(255, clair + 25), min(255, clair + 35)), contour=(110, 170, 195), ep=1.0)
        if k % 3 == 1:                                    # une fissure violette en zigzag
            pts = [(x + w / 2 + (6 if j % 2 else -4), cy + 20 + j * 22) for j in range(7)]
            t.trait(pts, (175, 85, 245), 1.8)
            t.lueur(ellipse_pts(x + w / 2, cy + 80, 6, 50, 12), (150, 60, 220), 7, 0.6)
    for _ in range(25):
        x, y = rnd.randint(0, W), rnd.randint(30, 180)
        mm = t.forme(ellipse_pts(x, y, 1.5, 1.5, 6), (255, 250, 200), contour=None)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    t.forme([(0, 180), (W, 180), (W, H), (0, H)], (60, 100, 80), contour=None)
    vignette(t, 0.4)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def desert_vue():
    """Dimension 3 : le Désert des Étoiles, ciel vide et étoiles tombées dans le sable (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((8, 6, 24), (40, 30, 70), 0, H), plein)
    rnd = random.Random(33)
    for _ in range(6):                                    # les rares étoiles restées dans le ciel
        x, y = rnd.randint(10, W - 10), rnd.randint(8, 70)
        mm = t.forme(ellipse_pts(x, y, 1.2, 1.2, 6), (240, 240, 255), contour=None)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    for k, (y0, col) in enumerate(((120, (70, 50, 70)), (140, (95, 66, 74)), (165, (120, 82, 80)))):
        pts = [(0, H)] + [(x, y0 + 12 * math.sin(x / (28 + 9 * k) + k)) for x in range(0, W + 8, 8)] + [(W, H)]
        t.forme(pts, col, contour=None)
    for _ in range(14):                                   # les étoiles tombées, dans le sable
        x, y = rnd.randint(10, W - 10), rnd.randint(130, 185)
        f = ellipse_pts(x, y, 2.5, 2.5, 8)
        mm = t.forme(f, (255, 230, 150), contour=None)
        t.lueur(f, (255, 200, 110), 7, 0.9)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def geant_vue():
    """Dimension 4 : le Pays Géant, vu du sol de la cuisine (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((70, 60, 70), (150, 120, 100), 0, H), plein)
    for y in range(120, H, 18):                           # le carrelage, en perspective
        t.trait([(0, y), (W, y)], (110, 100, 96), 1.0)
    for x in range(-200, W + 200, 40):
        t.trait([(W / 2 + (x - W / 2) * 0.3, 120), (x, H)], (110, 100, 96), 1.0)
    t.forme([(20, 0), (44, 0), (44, 150), (20, 150)], (120, 80, 50), contour=(80, 50, 30), ep=1.5)   # pied de table
    t.forme([(200, 0), (226, 0), (226, 140), (200, 140)], (120, 80, 50), contour=(80, 50, 30), ep=1.5)
    t.forme([(0, 0), (W, 0), (W, 22), (0, 22)], (140, 96, 60), contour=None)                         # le plateau
    t.forme(ellipse_pts(150, 160, 14, 8, 16), (245, 245, 240), contour=(200, 200, 200), ep=1.0)     # un morceau de sucre
    t.forme([(90, 150), (108, 140), (112, 158), (94, 166)], (250, 250, 245), contour=(200, 200, 200), ep=1.0)
    rnd = random.Random(44)
    for _ in range(5):                                    # des ombres violettes au loin
        x, y = rnd.randint(60, 200), rnd.randint(60, 110)
        f = ellipse_pts(x, y, 10, 5, 12)
        t.forme(f, (60, 30, 90), contour=None)
        t.lueur(f, (140, 60, 220), 6, 0.6)
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def seuil_vue():
    """Dimension 5 : le Seuil Blanc ; au loin, la porte du Royaume ancien (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((250, 250, 255), (220, 225, 240), 0, H), plein)
    porte = t.forme([(112, 40), (144, 40), (144, 110), (112, 110)], (220, 180, 90), contour=(170, 130, 60), ep=1.5)
    t.forme([(117, 46), (139, 46), (139, 110), (117, 110)], (70, 40, 90), contour=None)
    t.lueur([(112, 40), (144, 40), (144, 110), (112, 110)], (255, 220, 140), 10, 0.7)
    sc.marquer_lueur(porte.filter(ImageFilter.MaxFilter(3)))
    rnd = random.Random(55)
    for _ in range(9):                                    # îlots de pierre blanche
        x, y, r = rnd.randint(10, W - 10), rnd.randint(120, 185), rnd.randint(10, 26)
        t.forme(ellipse_pts(x, y, r, r * 0.3, 18), (235, 235, 240), contour=(190, 190, 205), ep=1.0)
    vignette(t, 0.2)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def chaos_libere():
    """Fin du chapitre 2 : Chaos est libéré ; ses yeux sont de nouveau les siens (noirs)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((235, 235, 250), (190, 200, 230), 0, H), plein)
    rnd = random.Random(8)
    for _ in range(16):
        x, y = rnd.randint(10, W - 10), rnd.randint(10, 170)
        mm = t.forme(ellipse_pts(x, y, 1.5, 1.5, 6), (255, 245, 210), contour=None)
        sc.marquer_lueur(mm.filter(ImageFilter.MaxFilter(3)))
    buste(t, "Chaos", "sourire", W / 2, 140)
    vignette(t, 0.3)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def fin_chapitre_2():
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    t.poser(t.couche_unie((4, 2, 6)), Image.new("L", t.img.size, 255))
    d = ImageDraw.Draw(t.img)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", int(16 * t.k))
    except OSError:
        f = ImageFont.load_default()
    d.text((128 * t.k, 92 * t.k), "Fin du chapitre 2", fill=(200, 190, 215), font=f, anchor="mm")
    return sc, dict(pan=0, particules=PART_AUCUNE, pulse=0)


def abysses_vue():
    """Chapitre 3, monde 1 : Nacrelle, la cité sous la Grande Bulle (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((10, 30, 70), (40, 110, 160), 0, H), plein)
    dome = ellipse_pts(128, 200, 150, 170, 48)                 # la Grande Bulle
    t.forme(dome, (30, 92, 140), contour=(200, 240, 255), ep=1.2)
    t.lueur(dome, (150, 220, 255), 8, 0.35)
    t.forme([(0, 186), (W, 186), (W, H), (0, H)], (220, 200, 170), contour=None)   # le sable
    rnd = random.Random(36)
    for _ in range(9):                                    # maisons-coquillages
        x, h = rnd.randint(30, 226), rnd.randint(28, 60)
        t.forme(ellipse_pts(x, 188 - h / 2, 14, h / 2, 14), (235, 220, 205), contour=(220, 120, 130), ep=1.0)
    for _ in range(10):                                   # coraux
        x = rnd.randint(0, W)
        t.forme([(x, 192), (x + 3, 150 + rnd.randint(0, 20)), (x + 6, 192)], (230, 100, 110), contour=None)
    for _ in range(14):                                   # méduses lumineuses
        x, y = rnd.randint(20, 236), rnd.randint(30, 140)
        m = t.forme(ellipse_pts(x, y, 3, 2, 8), (190, 240, 255), contour=None)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(3)))
    for k in range(4):                                    # poissons, au-dessus de la Bulle
        x, y = 30 + k * 60, 14 + (k % 2) * 10
        t.forme([(x, y), (x + 10, y - 3), (x + 14, y), (x + 10, y + 3)], (20, 50, 90), contour=None)
    vignette(t, 0.35)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def lien_mental():
    """Chapitre 3 : Chaos ferme les yeux et appelle son frère Léo par le lien mental (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((8, 8, 16), (30, 30, 48), 0, H), plein)
    rnd = random.Random(12)
    for k in range(7):                                    # des fils de lumière argentée
        y0 = rnd.randint(20, 120)
        pts = [(x, y0 + 8 * math.sin(x / 22 + k)) for x in range(0, W + 1, 16)]
        t.trait(pts, (200, 205, 225), 1.0)
    buste(t, "Chaos", "neutre", W / 2, 140)
    vignette(t, 0.5)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def cle_obsidienne():
    """Chapitre 3 : la première clé de la Geôle d'Obsidienne, retirée de la Perle (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((20, 30, 50), (60, 80, 110), 0, H), plein)
    perle = ellipse_pts(128, 100, 58, 58, 40)
    t.forme(perle, (225, 225, 230), contour=(180, 180, 190), ep=1.2)
    t.lueur(perle, (255, 255, 255), 12, 0.6)
    sc.marquer_lueur(t.forme(ellipse_pts(110, 80, 10, 8, 12), (255, 255, 255), contour=None))
    cle = [(122, 40), (134, 40), (134, 120), (146, 120), (146, 130), (134, 130), (134, 140), (146, 140),
           (146, 150), (122, 150)]
    t.forme(cle, (14, 10, 20), contour=(80, 60, 110), ep=1.2)
    t.forme(ellipse_pts(128, 34, 16, 16, 20), (14, 10, 20), contour=(80, 60, 110), ep=1.2)
    t.forme(ellipse_pts(128, 34, 6, 6, 12), (60, 80, 110), contour=None)
    vignette(t, 0.4)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def glacebrume_vue():
    """Chapitre 3, monde 2 : Glacebrume, un village de chalets dans la brume de glace (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((200, 212, 230), (236, 242, 250), 0, H), plein)
    t.forme([(0, 120), (60, 60), (110, 100), (170, 40), (230, 95), (W, 70), (W, 192), (0, 192)], (214, 224, 240),
            contour=None)                                  # montagnes et glacier, à peine visibles
    t.forme([(110, 150), (140, 80), (165, 50), (178, 44), (196, 60), (220, 100), (245, 150)], (180, 206, 236), contour=(150, 180, 220), ep=1)
    t.forme([(0, 160), (W, 150), (W, H), (0, H)], (246, 250, 255), contour=None)
    rnd = random.Random(21)
    for k in range(6):                                    # chalets
        x = 20 + k * 40 + rnd.randint(-6, 6)
        t.forme([(x, 170), (x, 150), (x + 14, 138), (x + 28, 150), (x + 28, 170)], (120, 80, 50), contour=(70, 45, 30), ep=1)
        t.forme([(x - 3, 151), (x + 14, 135), (x + 31, 151), (x + 28, 154), (x + 14, 141), (x, 154)], (250, 252, 255),
                contour=None)
        f = t.forme([(x + 18, 156), (x + 24, 156), (x + 24, 162), (x + 18, 162)], (255, 200, 110), contour=None)
        sc.marquer_lueur(f.filter(ImageFilter.MaxFilter(3)))
    for _ in range(8):                                    # sapins
        x = rnd.randint(0, W)
        t.forme([(x, 175), (x + 7, 150), (x + 14, 175)], (60, 90, 80), contour=None)
    vignette(t, 0.25)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def aurore():
    """Chapitre 3, monde 2 : l'aurore revient au-dessus de Glacebrume (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((8, 14, 40), (30, 40, 80), 0, H), plein)
    rnd = random.Random(5)
    for _ in range(40):
        x, y = rnd.randint(0, W), rnd.randint(0, 110)
        m = t.forme(ellipse_pts(x, y, 0.8, 0.8, 6), (255, 255, 255), contour=None)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(3)))
    for k, coul in enumerate(((80, 230, 150), (90, 170, 255), (170, 110, 240), (240, 130, 190))):
        pts = [(x, 30 + k * 14 + 12 * math.sin(x / 30 + k)) for x in range(0, W + 1, 8)]
        bande = pts + [(x, y + 10) for (x, y) in reversed(pts)]
        a = t.forme(bande, coul, contour=None)
        sc.marquer_lueur(a.filter(ImageFilter.MaxFilter(5)))
    t.forme([(0, 150), (70, 120), (140, 145), (200, 115), (W, 140), (W, H), (0, H)], (230, 236, 248), contour=None)
    vignette(t, 0.3)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


def rouages_vue():
    """Chapitre 3, monde 3 : Engrenville et la Grande Horloge arrêtée à midi moins une (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((70, 50, 40), (190, 140, 90), 0, H), plein)
    rnd = random.Random(9)
    for k in range(9):                                    # toits et cheminées
        x, h = k * 30 - 6 + rnd.randint(-4, 4), rnd.randint(40, 80)
        t.forme([(x, 192), (x, 192 - h), (x + 26, 192 - h), (x + 26, 192)], (60, 44, 38), contour=(30, 22, 20), ep=1)
        t.forme([(x + 18, 192 - h), (x + 18, 180 - h - 14), (x + 23, 180 - h - 14), (x + 23, 192 - h)], (40, 30, 26), contour=None)
        t.forme(ellipse_pts(x + 20, 180 - h - 22, 7, 5, 10), (220, 210, 200), contour=None)
    t.forme([(108, 192), (108, 40), (148, 40), (148, 192)], (110, 80, 50), contour=(60, 40, 26), ep=1.5)   # la tour
    t.forme([(104, 40), (128, 14), (152, 40)], (90, 60, 40), contour=(60, 40, 26), ep=1.5)
    t.forme(ellipse_pts(128, 70, 17, 17, 32), (240, 230, 200), contour=(200, 150, 60), ep=2)
    t.trait([(128, 70), (128, 56)], (30, 20, 16), 2.2)      # midi moins une
    t.trait([(128, 70), (126, 57)], (30, 20, 16), 1.4)
    for a in range(12):
        x = 128 + 14 * math.cos(a * math.pi / 6); y = 70 + 14 * math.sin(a * math.pi / 6)
        t.forme(ellipse_pts(x, y, 1, 1, 6), (60, 40, 26), contour=None)
    vignette(t, 0.35)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def lucioles_vue():
    """Chapitre 3, monde 4 : le marais éteint, cabanes sur pilotis et cages vides (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((8, 16, 20), (24, 44, 46), 0, H), plein)
    t.forme([(0, 140), (W, 140), (W, H), (0, H)], (10, 26, 28), contour=None)            # l'eau noire
    t.forme([(150, 140), (160, 30), (175, 10), (190, 30), (200, 140)], (30, 40, 30), contour=(16, 22, 16), ep=1.5)  # l'Arbre
    t.forme(ellipse_pts(175, 40, 60, 34, 30), (24, 44, 30), contour=None)
    rnd = random.Random(14)
    for k in range(4):                                    # cabanes sur pilotis
        x = 10 + k * 34
        for px in (x + 4, x + 22):
            t.forme([(px, 150), (px, 124), (px + 2, 124), (px + 2, 150)], (40, 30, 20), contour=None)
        t.forme([(x, 124), (x, 108), (x + 13, 96), (x + 26, 108), (x + 26, 124)], (70, 50, 30), contour=(30, 20, 12), ep=1)
    for _ in range(18):                                   # cages vides, éteintes
        x, y = rnd.randint(130, 230), rnd.randint(20, 90)
        t.forme([(x, y), (x + 3, y), (x + 3, y + 4), (x, y + 4)], (60, 70, 60), contour=None)
    m = t.forme(ellipse_pts(172, 60, 1.2, 1.2, 6), (220, 255, 150), contour=None)     # une seule luciole
    sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(5)))
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def jungle_vue():
    """Chapitre 3, monde 5 : la jungle qui se fane, et les statues des Titans (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((150, 190, 170), (230, 220, 170), 0, H), plein)
    PIERRE, BORD = (128, 126, 108), (80, 80, 66)
    t.forme([(104, 192), (108, 120), (100, 66), (90, 60), (166, 60), (156, 66), (148, 120), (152, 192)], PIERRE,
            contour=BORD, ep=1.5)                                                         # le Grand Titan : corps
    t.forme([(90, 60), (74, 70), (70, 130), (80, 132), (86, 78), (100, 72)], PIERRE, contour=BORD, ep=1.2)   # bras
    t.forme([(166, 60), (182, 70), (186, 130), (176, 132), (170, 78), (156, 72)], PIERRE, contour=BORD, ep=1.2)
    t.forme([(112, 60), (112, 30), (118, 20), (138, 20), (144, 30), (144, 60)], PIERRE, contour=BORD, ep=1.5)  # tête
    t.forme([(116, 34), (124, 34), (124, 38), (116, 38)], (50, 50, 40), contour=None)    # yeux fermés
    t.forme([(132, 34), (140, 34), (140, 38), (132, 38)], (50, 50, 40), contour=None)
    t.trait([(120, 50), (136, 50)], (70, 70, 58), 1.2)
    t.trait([(128, 80), (128, 120)], (95, 95, 80), 1.0)                                  # sillons gravés
    t.trait([(112, 96), (144, 96)], (95, 95, 80), 1.0)
    for (x, y, w, h) in ((100, 66, 14, 8), (150, 110, 10, 16), (118, 22, 10, 5), (72, 100, 8, 14)):   # mousse
        t.forme(ellipse_pts(x, y, w / 2, h / 2, 10), (80, 120, 60), contour=None)
    t.trait([(98, 70), (102, 100), (96, 130), (100, 160)], (60, 110, 50), 1.5)          # lianes
    t.trait([(158, 70), (160, 110), (155, 150)], (60, 110, 50), 1.5)
    rnd = random.Random(31)
    for k in range(7):                                    # arbres, verts et jaunis
        x = rnd.randint(0, W)
        t.forme([(x - 4, 192), (x - 3, 100), (x + 3, 100), (x + 4, 192)], (70, 50, 30), contour=None)
        coul = (60, 120, 50) if k % 2 else (190, 170, 60)
        t.forme(ellipse_pts(x, 95, 26, 20, 20), coul, contour=None)
    for _ in range(25):                                   # feuilles qui tombent
        x, y = rnd.randint(0, W), rnd.randint(40, 180)
        t.forme(ellipse_pts(x, y, 2, 1, 6), (220, 180, 60), contour=None)
    t.forme([(0, 175), (W, 175), (W, H), (0, H)], (60, 90, 50), contour=None)
    vignette(t, 0.3)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def canyons_vue():
    """Chapitre 3, monde 6 : les Canyons Rouges, les ponts de corde et la Flûte de pierre (PROPOSITION)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((96, 150, 196), (252, 206, 150), 0, 130), plein)
    rnd = random.Random(66)
    t.forme(ellipse_pts(196, 38, 13, 13, 28), (255, 244, 206), contour=None)

    def falaise(pts, haut, strates, pas):
        """Une falaise en strates : on dessine la silhouette, puis des bandes plus sombres."""
        t.forme(pts, haut, contour=strates, ep=1.0)
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        def bords(y):
            c = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    c.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
            return (min(c), max(c)) if len(c) >= 2 else None
        y = min(ys) + pas
        while y < min(max(ys), 192):
            b = bords(y)
            if b and b[1] - b[0] > 6:
                n = max(3, int((b[1] - b[0]) // 12))
                t.trait([(b[0] + 1 + (b[1] - b[0] - 2) * k / n, y + rnd.uniform(-0.8, 0.8)) for k in range(n + 1)], strates, 1.1)
            y += pas * rnd.uniform(0.7, 1.3)

    # au loin : des mesas pâles, puis la Flûte de pierre, percée de trous
    for (x, w, h) in ((-6, 50, 84), (58, 30, 96), (222, 44, 80)):
        falaise([(x, 140), (x + 5, h), (x + w - 5, h), (x + w, 140)], (226, 156, 122), (208, 132, 102), 9)
    falaise([(108, 150), (114, 96), (112, 60), (120, 34), (134, 26), (146, 36), (152, 62), (150, 98), (158, 150)],
            (206, 112, 80), (172, 84, 62), 10)
    for (x, y, r) in ((130, 44, 4), (122, 60, 3.5), (139, 62, 4.5), (128, 80, 4), (143, 84, 3), (120, 98, 3), (136, 104, 4.5)):
        t.forme(ellipse_pts(x, y, r, r * 1.2, 16), (74, 28, 30), contour=(240, 150, 104), ep=0.8)
    # le ravin, puis les deux falaises du premier plan
    t.forme([(0, 140), (W, 140), (W, H), (0, H)], (112, 44, 38), contour=None)
    t.poser(t.couche_degrade((150, 66, 50), (48, 16, 20), 140, H), t.masque([(0, 140), (W, 140), (W, H), (0, H)])
            if hasattr(t, "masque") else Image.new("L", t.img.size, 0))
    falaise([(0, 192), (0, 112), (40, 108), (74, 116), (82, 132), (76, 160), (84, 192)], (196, 84, 56), (150, 54, 42), 8)
    falaise([(W, 192), (W, 104), (214, 106), (184, 118), (176, 136), (184, 164), (174, 192)], (196, 84, 56), (150, 54, 42), 8)
    t.trait([(0, 112), (40, 108), (74, 116)], (250, 172, 118), 1.6)
    t.trait([(W, 104), (214, 106), (184, 118)], (250, 172, 118), 1.6)
    # le pont de corde
    def corde(y0, creux):
        return [(74 + 110 * k / 22, y0 + 2 * k / 22 + creux * 4 * (k / 22) * (1 - k / 22)) for k in range(23)]
    bas, haut = corde(117, 13), corde(108, 13)
    for a, b in zip(bas, haut):
        t.trait([a, b], (120, 90, 60), 0.6)
    for (x, y) in bas:
        t.trait([(x - 2.2, y), (x + 2.2, y + 0.2)], (150, 104, 62), 2.4)
    t.trait(haut, (226, 200, 160), 0.9)
    # tentes et cerfs-volants
    for (x, y, k) in ((14, 111, 1.0), (40, 109, 1.2)):
        t.forme([(x - 9 * k, y), (x, y - 15 * k), (x + 9 * k, y)], (240, 226, 200), contour=(110, 50, 40), ep=0.9)
        t.forme([(x - 4.5 * k, y), (x, y - 15 * k), (x + 1 * k, y)], (200, 60, 56), contour=None)
    for (x, y, c1, c2, px) in ((60, 34, (214, 60, 60), (246, 200, 84), 40), (90, 20, (70, 130, 210), (240, 240, 250), 42),
                               (30, 52, (90, 170, 90), (246, 200, 84), 14)):
        t.trait([(px, 94), ((x + px) / 2 + 5, (y + 94) / 2 + 8), (x, y + 8)], (250, 240, 220), 0.4)
        t.forme([(x, y - 9), (x + 6, y), (x, y + 9), (x - 6, y)], c1, contour=(90, 40, 40), ep=0.6)
        t.forme([(x, y - 9), (x + 6, y), (x, y)], c2, contour=None)
        t.forme([(x, y + 9), (x - 6, y), (x, y)], c2, contour=None)
        t.trait([(x, y + 9), (x + 3, y + 13), (x - 1, y + 17), (x + 3, y + 21)], c1, 0.9)
    # le vent qui tourne en rond
    for (cx, cy, r) in ((178, 74, 17), (178, 74, 11), (74, 74, 9)):
        t.trait([(cx + r * math.cos(a / 10), cy + 0.42 * r * math.sin(a / 10)) for a in range(4, 56)], (255, 250, 240), 0.9)
    vignette(t, 0.22)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def geole_vue():
    """Chapitre 3 : les six clés tournent devant la Geôle d'Obsidienne, dans le vide (nom validé ;
    aspect de la forteresse : PROPOSITION, noire et violette)."""
    W = 256
    sc = Scene(W, 4)
    t = sc.t
    plein = Image.new("L", t.img.size, 255)
    t.poser(t.couche_degrade((6, 4, 14), (44, 20, 70), 0, H), plein)
    rnd = random.Random(6)
    for _ in range(46):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        t.forme(ellipse_pts(x, y, 0.6, 0.6, 6), (150, 130, 190), contour=None)
    NOIR, ARETE = (18, 14, 28), (108, 78, 156)
    # le rocher d'obsidienne qui flotte
    t.forme([(40, 128), (216, 128), (196, 146), (170, 154), (150, 176), (130, 190), (112, 172), (84, 156), (58, 146)],
            (26, 20, 40), contour=ARETE, ep=1.0)
    for a, b in (((84, 130), (112, 170)), ((150, 130), (132, 186)), ((186, 130), (152, 172))):
        t.trait([a, b], (60, 44, 92), 0.8)
    # tours, du fond vers l'avant
    def tour(x, w, h, base=130):
        t.forme([(x, base), (x, h + 8), (x + w / 2, h - 12), (x + w, h + 8), (x + w, base)], NOIR, contour=ARETE, ep=1.0)
        t.forme([(x + w * 0.62, base), (x + w * 0.62, h + 2), (x + w, h + 8), (x + w, base)], (30, 24, 46), contour=None)
        for y in range(int(h + 16), base - 8, 15):
            f = t.forme([(x + w / 2 - 1.6, y + 6), (x + w / 2 - 1.6, y + 1), (x + w / 2, y - 1.5), (x + w / 2 + 1.6, y + 1),
                         (x + w / 2 + 1.6, y + 6)], (196, 110, 255), contour=None)
            sc.marquer_lueur(f.filter(ImageFilter.MaxFilter(3)))
    for a in ((66, 20, 74), (170, 20, 70), (92, 22, 48), (142, 22, 52), (114, 28, 22)):
        tour(*a)
    for x in (48, 188):
        tour(x, 16, 96)
    t.forme([(52, 130), (52, 112), (204, 112), (204, 130)], NOIR, contour=ARETE, ep=1.0)
    for x in range(54, 202, 10):
        t.forme([(x, 112), (x, 107), (x + 5, 107), (x + 5, 112)], NOIR, contour=ARETE, ep=0.6)
    porte = t.forme([(118, 130), (118, 118), (128, 110), (138, 118), (138, 130)], (120, 50, 180), contour=(214, 150, 255), ep=1.0)
    sc.marquer_lueur(porte)
    # les six clés, en cercle
    for k in range(6):
        a = -math.pi / 2 + k * math.pi / 3
        x, y = 128 + 104 * math.cos(a), 92 + 76 * math.sin(a)
        m = t.forme(ellipse_pts(x, y - 6, 4, 4, 14), (12, 8, 20), contour=(206, 160, 255), ep=1.2)
        t.forme(ellipse_pts(x, y - 6, 1.6, 1.6, 8), (70, 40, 110), contour=None)
        t.trait([(x, y - 2), (x, y + 9)], (206, 160, 255), 2.6)
        t.trait([(x, y - 2), (x, y + 9)], (12, 8, 20), 1.2)
        t.trait([(x, y + 5), (x + 3.5, y + 5)], (206, 160, 255), 1.2)
        t.trait([(x, y + 8.5), (x + 3.5, y + 8.5)], (206, 160, 255), 1.2)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(5)))
    vignette(t, 0.35)
    return sc, dict(pan=0, particules=PART_RUNES, pulse=1)


# ---------------------------------------------------------------------------
# v0.43 : la fin du chapitre 3 (événements : DidiKaria ; mise en scène : PROPOSITION)
# ---------------------------------------------------------------------------
def buste_p(t, p, expr, cx, larg, couleur_sort=None, dy=2):
    b = PO.portrait(p, expr, 0, 0, k=8, cadrage=(6, 6, 94, 100), taille="rgba", fond_fn=lambda tt: None, couleur_sort=couleur_sort)
    haut_b = larg * 94 / 88
    y0 = H - haut_b + dy
    b = b.resize((int(larg * t.k), int(haut_b * t.k)), Image.LANCZOS)
    t.img.paste(b, (int((cx - larg / 2) * t.k), int(y0 * t.k)), b)
    return lambda u, v: (cx - larg / 2 + (u - 6) / 88 * larg, y0 + (v - 6) / 94 * haut_b)     # unités du portrait -> écran


def degrade(sc, haut, bas):
    t = sc.t
    t.poser(t.couche_degrade(haut, bas, 0, H), Image.new("L", t.img.size, 255))


def craie(t, sc, cx, cy, rx, ry, c=(225, 220, 240)):
    """Le cercle du rituel, à la craie."""
    for k, e in ((1.0, 1.6), (0.86, 0.9), (0.52, 0.9)):
        pts = ellipse_pts(cx, cy, rx * k, ry * k, 60)
        t.trait(pts, c, e)
    for k in range(12):
        a = k * math.pi / 6
        t.trait([(cx + rx * .86 * math.cos(a), cy + ry * .86 * math.sin(a)), (cx + rx * .52 * math.cos(a + .5), cy + ry * .52 * math.sin(a + .5))], c, 0.7)


def leo_cellule():
    """Léo, assis au bord de son lit, dans la chambre ronde de la Geôle."""
    sc = Scene(256, 4); t = sc.t
    degrade(sc, (16, 12, 28), (44, 34, 70))
    for x in range(-10, 270, 26):                         # blocs d'obsidienne
        for k, y in enumerate(range(0, 150, 22)):
            dx = 13 if k % 2 else 0
            t.forme([(x + dx, y), (x + dx + 25, y), (x + dx + 25, y + 21), (x + dx, y + 21)], (30, 24, 48), contour=(14, 10, 24), ep=0.7)
            t.trait([(x + dx + 2, y + 2), (x + dx + 20, y + 2)], (58, 46, 88), 0.6)
    fen = [(184, 78), (184, 42), (200, 24), (216, 42), (216, 78)]
    m = t.forme(fen, (120, 70, 190), contour=(12, 8, 20), ep=2.0)
    t.lueur(fen, (150, 90, 230), 14, 0.8); sc.marquer_lueur(m)
    for x in (192, 200, 208): t.trait([(x, 26), (x, 78)], (12, 8, 20), 2.0)
    t.forme([(20, 118), (112, 118), (112, 140), (20, 140)], (70, 64, 96), contour=(16, 12, 26), ep=1.0)       # le lit, au carré
    t.forme([(20, 112), (112, 112), (112, 124), (20, 124)], (190, 186, 210), contour=(60, 54, 84), ep=0.8)
    t.forme([(24, 104), (50, 104), (50, 114), (24, 114)], (226, 224, 238), contour=(90, 84, 116), ep=0.8)
    buste_p(t, PERSO["Léo frère"], "sourire", 142, 132)
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def sort_interdit():
    """Elior lance le sort interdit : ses yeux deviennent noirs (règle des yeux des fiches)."""
    sc = Scene(256, 4); t = sc.t
    degrade(sc, (6, 4, 12), (30, 22, 46))
    craie(t, sc, 128, 150, 118, 40)
    rnd = random.Random(33)
    for _ in range(26):                                   # des éclats qui montent
        x, y = rnd.uniform(10, 246), rnd.uniform(10, 150)
        m = t.forme([(x, y - 4), (x + 1.4, y), (x, y + 4), (x - 1.4, y)], (214, 200, 245), contour=None)
        sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(3)))
    buste_p(t, PERSO["Elior"], "neutre", 128, 138, couleur_sort=(20, 14, 26))
    vignette(t, 0.6)
    return sc, dict(pan=0, particules=PART_AMES, pulse=2)


def angel_retour():
    """Angel, de retour, dans la lumière du cercle."""
    sc = Scene(256, 4); t = sc.t
    degrade(sc, (255, 246, 226), (246, 206, 160))
    for k in range(18):
        a = k * math.pi / 9
        r = [(128, 104), (128 + 200 * math.cos(a), 104 + 200 * math.sin(a)), (128 + 200 * math.cos(a + .14), 104 + 200 * math.sin(a + .14))]
        t.forme(r, (255, 255, 246), contour=None, opacite=0.55)
    craie(t, sc, 128, 164, 116, 34, (255, 255, 255))
    rnd = random.Random(7)
    for _ in range(22):
        x, y = rnd.uniform(8, 248), rnd.uniform(8, 170)
        m = t.forme(ellipse_pts(x, y, 1.6, 1.6, 8), (255, 255, 240), contour=None); sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(3)))
    buste_p(t, PERSO["Angel (ange)"], "surpris", 128, 140)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def labo_fond(sc):
    t = sc.t
    degrade(sc, (40, 44, 58), (92, 88, 96))
    for y in (26, 62):                                    # étagères et fioles
        t.forme([(0, y), (256, y), (256, y + 4), (0, y + 4)], (60, 44, 40), contour=None)
    rnd = random.Random(5)
    for y in (26, 62):
        x = 6
        while x < 250:
            c = rnd.choice(((120, 200, 170), (200, 150, 90), (150, 120, 210), (110, 160, 220)))
            h = rnd.uniform(9, 17)
            t.forme([(x, y), (x + 7, y), (x + 7, y - h + 4), (x + 5, y - h), (x + 2, y - h), (x, y - h + 4)], c, contour=(30, 28, 40), ep=0.5, opacite=0.85)
            x += rnd.uniform(11, 20)


def oeil_don():
    """Angel tend à Elior son œil électronique (une petite lumière bleue dans sa main)."""
    sc = Scene(256, 4); t = sc.t
    labo_fond(sc)
    buste_p(t, dict(PERSO["Elior"], oeil_ferme=True), "triste", 70, 128)
    buste_p(t, dict(PERSO["Angel (ange)"], oeil_ferme=True, lunettes=False), "sourire", 192, 122)
    main = lisse([(112, 184), (118, 172), (130, 168), (144, 170), (152, 178), (150, 192), (112, 192)], 8)
    t.forme(main, (246, 214, 190), contour=(90, 50, 50), ep=0.9)
    for x in (122, 130, 138): t.trait([(x, 171), (x - 1, 180)], (206, 160, 140), 0.7)
    o = ellipse_pts(131, 160, 9, 9, 28)
    m = t.forme(o, (232, 246, 255), contour=(60, 90, 120), ep=1.0)
    t.lueur(o, (90, 200, 255), 16, 1.0)
    m2 = t.forme(ellipse_pts(131, 160, 5, 5, 20), (70, 190, 240), contour=(30, 80, 120), ep=0.8)
    t.forme(ellipse_pts(131, 160, 1.8, 1.8, 10), (240, 255, 255), contour=None)
    sc.marquer_lueur(m.filter(ImageFilter.MaxFilter(3))); sc.marquer_lueur(m2)
    vignette(t, 0.35)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def nouvel_oeil():
    """La nouvelle version de l'œil d'Angel : il prend la couleur du sort, comme l'autre œil (validé)."""
    sc = Scene(256, 4); t = sc.t
    degrade(sc, (24, 20, 34), (90, 56, 40))
    p = dict(PERSO["Angel (ange)"], oeil_electronique=True, couleur_oeil=(246, 140, 30))
    ou = buste_p(t, p, "sourire", 128, 216, dy=62)
    for u in (40.4, 59.6):
        x, y = ou(u, 51)
        m = t.masque(ellipse_pts(x, y, 7, 8, 24)); t.lueur(ellipse_pts(x, y, 6, 6, 20), (255, 170, 60), 10, 0.9); sc.marquer_lueur(m)
    x, y = ou(59.9, 51)
    for r, e in ((15, 1.0), (20, 0.7)):                   # l'affichage de l'œil : des arcs de lumière
        for a0 in (0.2, 2.3, 4.4):
            pts = [(x + r * math.cos(a0 + k * .12), y + r * math.sin(a0 + k * .12)) for k in range(12)]
            t.trait(pts, (255, 214, 140), e); sc.marquer_lueur(t.masque(ellipse_pts(*pts[5], 1.4, 1.4, 8)))
    vignette(t, 0.45)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=2)


def fin_chapitre_3():
    sc = Scene(256, 4); t = sc.t
    t.poser(t.couche_unie((4, 2, 6)), Image.new("L", t.img.size, 255))
    d = ImageDraw.Draw(t.img)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", int(16 * t.k))
    d.text((128 * t.k, 84 * t.k), "Fin du chapitre 3", fill=(200, 190, 215), font=f, anchor="mm")
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", int(10 * t.k))
    d.text((128 * t.k, 108 * t.k), "Le sort interdit", fill=(150, 130, 180), font=f, anchor="mm")
    return sc, dict(pan=0, particules=PART_AUCUNE, pulse=0)


CINEMATIQUES += [
    ("leo_cellule", leo_cellule, "Chapitre 3 : Léo dans la Geôle (PROPOSITION)"),
    ("sort_interdit", sort_interdit, "Chapitre 3 : Elior lance le sort interdit, yeux noirs (DidiKaria)"),
    ("angel_retour", angel_retour, "Chapitre 3 : Angel revient (DidiKaria)"),
    ("oeil_don", oeil_don, "Chapitre 3 : Angel donne son œil électronique à Elior (DidiKaria)"),
    ("nouvel_oeil", nouvel_oeil, "Chapitre 3 : la nouvelle version de l'œil d'Angel (DidiKaria)"),
    ("fin_chapitre_3", fin_chapitre_3, "Fin du chapitre 3"),
]

CINEMATIQUES += [
    ("canyons_vue", canyons_vue, "Chapitre 3, monde 6 : les Canyons Rouges (PROPOSITION)"),
    ("geole_vue", geole_vue, "Chapitre 3 : la Geôle d'Obsidienne et ses six clés (aspect : PROPOSITION)"),
]

CINEMATIQUES += [
    ("jungle_vue", jungle_vue, "Chapitre 3, monde 5 : la jungle qui se fane (PROPOSITION)"),
]

CINEMATIQUES += [
    ("lucioles_vue", lucioles_vue, "Chapitre 3, monde 4 : le marais éteint (PROPOSITION)"),
]

CINEMATIQUES += [
    ("rouages_vue", rouages_vue, "Chapitre 3, monde 3 : Engrenville à midi moins une (PROPOSITION)"),
]

CINEMATIQUES += [
    ("glacebrume_vue", glacebrume_vue, "Chapitre 3, monde 2 : Glacebrume dans la brume (PROPOSITION)"),
    ("aurore", aurore, "Chapitre 3, monde 2 : le retour de l'aurore (PROPOSITION)"),
]

CINEMATIQUES += [
    ("abysses_vue", abysses_vue, "Chapitre 3, monde 1 : Nacrelle, sous la Grande Bulle (PROPOSITION)"),
    ("lien_mental", lien_mental, "Chapitre 3 : Chaos appelle Léo par le lien mental (fiche de Léo)"),
    ("cle_obsidienne", cle_obsidienne, "Chapitre 3 : une clé de la Geôle d'Obsidienne (PROPOSITION)"),
]

CINEMATIQUES += [
    ("seuil_vue", seuil_vue, "Dimension 5 : le Seuil Blanc (PROPOSITION)"),
    ("chaos_libere", chaos_libere, "Fin du chapitre 2 : Chaos libéré (DidiKaria : on récupère Chaos)"),
    ("fin_chapitre_2", fin_chapitre_2, "Fin du chapitre 2"),
]

CINEMATIQUES += [
    ("geant_vue", geant_vue, "Dimension 4 : le Pays Géant (PROPOSITION)"),
]

CINEMATIQUES += [
    ("desert_vue", desert_vue, "Dimension 3 : le Désert des Étoiles (PROPOSITION)"),
]

CINEMATIQUES += [
    ("foret_vue", foret_vue, "Dimension 2 : la Forêt de Verre (PROPOSITION)"),
]

CINEMATIQUES += [
    ("chaos_controle", chaos_controle, "Dimension 1 : Nox contrôle Chaos, yeux violets (DidiKaria : violet)"),
    ("archipel_vue", archipel_vue, "Dimension 1 : l'Archipel Suspendu (PROPOSITION)"),
]

CINEMATIQUES += [
    ("machine_dimensions", machine_dimensions, "Chapitre 2 : la machine d'Angel se réveille (PROPOSITION)"),
]

CINEMATIQUES += [
    ("chaos_apparition", chaos_apparition, "Chapitre 2 : Chaos dans le hall de la maison d'Angel (PROPOSITION)"),
]

CINEMATIQUES += [
    ("fin_chapitre_1", fin_chapitre_1, "Fin du chapitre 1 (écran noir)"),
    ("chateau_nox", chateau_nox, "Le château de Nox (PROPOSITION)"),
    ("nox_trone", nox_trone, "Nox sur son trône (PROPOSITION)"),
    ("angel_sacrifice", angel_sacrifice, "Fin du chapitre 1 : Angel se jette devant Elior (PROPOSITION de mise en scène)"),
]

CINEMATIQUES += [
    ("remparts_siege", remparts_siege, "Monde 7 : Haute-Garde assiégée (PROPOSITION)"),
    ("remparts_egide", remparts_egide, "Monde 7 : la Grande Égide se referme (PROPOSITION)"),
    ("flash_bar", sepia(flash_bar), "Souvenir : la rencontre d'Angel et d'Elior, le défi de boisson"),
    ("flash_mere", sepia(flash_mere), "Souvenir : Elior au chevet de sa mère"),
    ("sablier_ruines", sablier_ruines, "Monde 8 : Ammaré, le temps arrêté (PROPOSITION)"),
    ("sablier_temps", sablier_temps, "Monde 8 : le temps repart (PROPOSITION)"),
    ("sablier_barriere", sablier_barriere, "Monde 8 : la barrière de Nox se déchire (PROPOSITION)"),
    ("flash_trois", sepia(intro_trois), "Souvenir : Seth, Angel et Nox à l'École de Magie"),
    ("flash_depart", sepia(intro_depart), "Souvenir : Angel quitte l'école"),
    ("flash_exclusion", sepia(intro_exclusion), "Souvenir : Nox et Seth renvoyés"),
    ("flash_nox_enferme", sepia(intro_nox_enferme), "Souvenir : Angel enferme Nox"),
    ("flash_seth_enferme", sepia(intro_seth_enferme), "Souvenir : Seth en prison"),
]


# --------------------------------------------------------------------------
# Conversion pour la DS : 224 couleurs pour l'image, 32 couleurs (224-255) pour
# les lueurs qui pulseront dans le jeu
# --------------------------------------------------------------------------
def convertir(sc):
    img = sc.t.img.convert("RGB")
    W = img.width // sc.t.k if sc.t.k > 1 else img.width
    if sc.t.k > 1:
        img = img.resize((W, H), Image.LANCZOS)
        lueur = sc.lueur.resize((W, H), Image.BILINEAR)
    else:
        lueur = sc.lueur
    lueur = lueur.point(lambda v: 255 if v > 100 else 0)
    noir = Image.new("RGB", img.size, (0, 0, 0))
    base = Image.composite(noir, img, lueur)
    pal_base = base.quantize(colors=223, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q_base = img.quantize(palette=pal_base, dither=Image.Dither.FLOYDSTEINBERG)
    lum = Image.composite(img, noir, lueur)
    if lueur.getbbox():
        pal_l = lum.quantize(colors=32, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        q_l = img.quantize(palette=pal_l, dither=Image.Dither.NONE)
        pl = pal_l.getpalette()[:96]
    else:
        q_l, pl = None, [0] * 96
    pb = pal_base.getpalette()[:223 * 3]
    pb += [0] * (224 * 3 - len(pb))
    pl += [0] * (96 - len(pl))
    pal = [tuple(pb[i * 3:i * 3 + 3]) for i in range(224)] + [tuple(pl[i * 3:i * 3 + 3]) for i in range(32)]
    d_base = list(q_base.getdata())
    d_l = list(q_l.getdata()) if q_l else None
    m = list(lueur.getdata())
    data = bytes((224 + d_l[i]) if (m[i] and d_l) else min(d_base[i], 223) for i in range(len(m)))
    apercu = Image.frombytes("P", (W, H), data)
    flat = []
    for c in pal:
        flat += list(c)
    apercu.putpalette(flat)
    return W, data, pal, apercu.convert("RGB")


def rgb15(c):
    return (c[0] >> 3) | ((c[1] >> 3) << 5) | ((c[2] >> 3) << 10)


# ---------------------------------------------------------------------------
# v0.44 : chapitre 4
# ---------------------------------------------------------------------------
def epee_livre():
    """Chapitre 4 : l'Épée de l'Aube, dessinée dans le livre de Xavier (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t
    degrade(sc, (58, 36, 30), (30, 18, 18))
    t.forme([(18, 30), (128, 22), (238, 30), (242, 180), (128, 172), (14, 180)], (110, 62, 40), contour=(50, 26, 20), ep=1.4)
    for (g, d, s) in ((24, 127, 1), (129, 232, -1)):
        a, b = (24, 122) if s == 1 else (134, 232)
        t.forme([(g, 34), (d, 27), (d, 168), (g, 175)], (238, 222, 184), contour=(170, 140, 96), ep=0.8)
    t.poser(t.couche_degrade((180, 150, 110), (238, 222, 184), 0, H, 118, 138), t.masque([(120, 27), (136, 27), (136, 168), (120, 168)]), 0.5)
    rnd = random.Random(44)
    for k in range(13):                                    # page de gauche : un texte ancien
        y = 52 + k * 8.6
        if k in (0, 6): continue
        x = 34
        while x < 112:
            l = rnd.uniform(5, 15)
            t.trait([(x, y), (min(x + l, 114), y - .3)], (120, 92, 66), 1.0); x += l + 3.5
    t.forme(ellipse_pts(74, 48, 9, 7, 20), (196, 150, 70), contour=(120, 84, 40), ep=.7)
    for k in range(12):
        a = k * math.pi / 6
        t.trait([(74 + 11 * math.cos(a), 48 + 9 * math.sin(a)), (74 + 15 * math.cos(a), 48 + 12 * math.sin(a))], (196, 150, 70), .8)
    halo = ellipse_pts(181, 100, 40, 58, 40)               # page de droite : l'épée dans la lumière
    t.lueur(halo, (90, 60, 20), 10, .6)
    for k in range(20):
        a = k * math.pi / 10 + .15
        t.trait([(181 + 16 * math.cos(a), 88 + 18 * math.sin(a)), (181 + (38 + 5 * (k % 2)) * math.cos(a), 88 + (48 + 8 * (k % 2)) * math.sin(a))], (222, 170, 80), .9)
    lame = [(181, 40), (186, 50), (185, 116), (177, 116), (176, 50)]
    t.forme(lame, (250, 240, 206), contour=(130, 100, 60), ep=1.0)
    t.forme([(181, 42), (185, 51), (184, 115), (181, 115)], (222, 204, 160), contour=None)
    t.trait([(181, 52), (181, 108)], (150, 120, 76), .6)
    sc.marquer_lueur(t.masque(lame).filter(ImageFilter.MaxFilter(3)))
    t.forme([(164, 116), (198, 116), (201, 121), (181, 125), (161, 121)], (206, 150, 60), contour=(110, 70, 30), ep=.9)
    t.forme([(178, 124), (184, 124), (184, 140), (178, 140)], (126, 60, 50), contour=(70, 30, 26), ep=.8)
    t.forme(ellipse_pts(181, 144, 5, 5, 16), (240, 190, 90), contour=(110, 70, 30), ep=.8)
    for k in range(8):                                     # huit éclats autour
        a = k * math.pi / 4 - math.pi / 2
        x, y = 181 + 43 * math.cos(a), 98 + 62 * math.sin(a)
        e = [(x, y - 5), (x + 3, y), (x, y + 5), (x - 3, y)]
        t.forme(e, (252, 206, 104), contour=(150, 100, 40), ep=.7); sc.marquer_lueur(t.masque(e))
    vignette(t, .5)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def moisson_vue():
    """Chapitre 4, monde 1 : la mer de blé et le Grand Moulin (PROPOSITION)."""
    W = 256; sc = Scene(W, 4); t = sc.t
    degrade(sc, (236, 150, 92), (255, 224, 158))
    soleil = ellipse_pts(52, 84, 19, 19, 40)
    t.lueur(soleil, (120, 70, 20), 16, 1.0)
    sc.marquer_lueur(t.forme(soleil, (255, 246, 206), contour=None))
    rnd = random.Random(441)
    for k in range(9):
        x, y = rnd.uniform(0, W), rnd.uniform(16, 60)
        for j in range(4): t.forme(ellipse_pts(x + j * 9, y + (j % 2) * 1.5, 11, 2.6, 16), (255, 204, 146) if k % 2 else (246, 176, 122), contour=None)
    t.forme([(0, 104), (40, 96), (100, 103), (160, 94), (W, 102), (W, 130), (0, 130)], (214, 142, 74), contour=None)
    # le Grand Moulin
    t.forme([(158, 122), (165, 52), (191, 52), (199, 122)], (206, 176, 138), contour=(96, 60, 44), ep=1.1)
    t.forme([(182, 52), (191, 52), (199, 122), (186, 122)], (158, 122, 96), contour=None)
    for y in (70, 88, 106): t.trait([(163 - (y - 70) * .08, y), (194 + (y - 70) * .1, y)], (140, 104, 82), .7)
    t.forme([(161, 54), (178, 30), (195, 54)], (142, 62, 46), contour=(80, 34, 30), ep=1.1)
    fen = [(174, 60), (182, 60), (182, 68), (174, 68)]
    sc.marquer_lueur(t.forme(fen, (190, 120, 255), contour=(60, 30, 60), ep=.8)); t.lueur(fen, (90, 30, 130), 5, 1.2)
    t.forme([(172, 122), (172, 108), (178, 103), (184, 108), (184, 122)], (70, 40, 34), contour=None)
    for k in range(4):
        a = k * math.pi / 2 + .5; c, s = math.cos(a), math.sin(a)
        t.trait([(178, 50), (178 + 54 * c, 50 + 54 * s)], (84, 52, 38), 1.8)
        p = [(178 + r * c - n * s, 50 + r * s + n * c) for r, n in ((13, 1), (53, 1), (53, 11), (13, 9))]
        t.forme(p, (242, 224, 190), contour=(110, 74, 52), ep=.8)
        for r in range(20, 53, 7): t.trait([(178 + r * c - s, 50 + r * s + c), (178 + r * c - 10 * s, 50 + r * s + 10 * c)], (150, 112, 84), .6)
        t.trait([(178 + 13 * c - 5 * s, 50 + 13 * s + 5 * c), (178 + 53 * c - 6 * s, 50 + 53 * s + 6 * c)], (150, 112, 84), .6)
    t.forme(ellipse_pts(178, 50, 3.5, 3.5, 16), (84, 52, 38), contour=None)
    for (x, h) in ((96, 12), (110, 15), (124, 11), (222, 13), (236, 10)):      # le bourg
        t.forme([(x - 7, 118), (x - 7, 118 - h * .55), (x + 7, 118 - h * .55), (x + 7, 118)], (236, 214, 176), contour=(110, 70, 50), ep=.7)
        t.forme([(x - 9, 118 - h * .5), (x, 118 - h * 1.3), (x + 9, 118 - h * .5)], (196, 136, 60), contour=(110, 70, 40), ep=.7)
        sc.marquer_lueur(t.forme([(x - 2, 113), (x + 2, 113), (x + 2, 117), (x - 2, 117)], (255, 220, 130), contour=None))
    # les vagues de blé, de plus en plus proches
    for k, (y, c) in enumerate(((116, (222, 156, 70)), (128, (232, 172, 78)), (143, (240, 190, 90)), (160, (226, 168, 70)))):
        pts = [(x, y + 3 * math.sin(x * .035 + k * 1.7) + 1.5 * math.sin(x * .11 + k)) for x in range(-4, W + 8, 4)]
        t.forme(pts + [(W + 4, H), (-4, H)], c, contour=None)
        for x, yy in pts[::1]:
            for j in range(2):
                xx = x + rnd.uniform(-2, 2); h = 3 + k * 1.8
                t.trait([(xx, yy + 3), (xx + rnd.uniform(-1, 1.6), yy - h * rnd.uniform(.5, 1))], (255, 222, 130) if rnd.random() < .5 else (188, 124, 44), .6 + k * .2)
    for _ in range(46):                                    # les épis du premier plan
        x = rnd.uniform(-4, W + 4); h = rnd.uniform(26, 50); p = rnd.uniform(-5, 7)
        t.trait([(x, H), (x + p * .5, H - h * .6), (x + p, H - h)], (170, 110, 38), 1.2)
        for j in range(6):
            q = j / 6; yy = H - h + j * 2.3; xx = x + p - p * q * .25
            for s in (-1, 1): t.forme(ellipse_pts(xx + s * 1.5, yy, 1.5, 1.7, 8), (255, 218, 116) if s < 0 else (214, 156, 58), contour=None)
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def eclat_aube():
    """Chapitre 4 : le premier éclat du Cœur d'Aube, dans le comble du Grand Moulin (PROPOSITION)."""
    W = 256; sc = Scene(W, 4); t = sc.t
    degrade(sc, (40, 26, 30), (74, 46, 38))
    for k in range(6):                                     # la charpente
        x = k * 51
        t.forme([(x - 5, H), (x - 5, 60), (x + 5, 60), (x + 5, H)], (92, 58, 40), contour=(44, 26, 24), ep=1)
    for (a, b) in (((-10, 76), (128, -30)), ((266, 76), (128, -30)), ((-10, 110), (128, 6)), ((266, 110), (128, 6))):
        t.trait([a, b], (44, 26, 24), 9); t.trait([a, b], (112, 72, 48), 6.5)
    centre = (128, 88)
    for k in range(16):                                    # les rayons du premier matin
        a = k * math.pi / 8 + .1
        t.forme([centre, (128 + 190 * math.cos(a - .07), 88 + 190 * math.sin(a - .07)), (128 + 190 * math.cos(a + .07), 88 + 190 * math.sin(a + .07))],
                (255, 206, 120), contour=None, opacite=.2)
    t.lueur(ellipse_pts(128, 88, 34, 34, 32), (130, 80, 30), 18, 1.2)
    e = [(128, 46), (143, 74), (138, 112), (126, 130), (115, 106), (112, 72)]
    t.forme(e, (255, 236, 176), contour=(170, 104, 40), ep=1.3)
    t.forme([(128, 46), (143, 74), (138, 112), (126, 130), (129, 84)], (246, 190, 96), contour=None)
    t.forme([(128, 46), (129, 84), (112, 72)], (255, 252, 226), contour=None)
    t.trait([(112, 72), (129, 84), (143, 74)], (200, 130, 56), .8); t.trait([(129, 84), (126, 130)], (200, 130, 56), .8)
    sc.marquer_lueur(t.masque(e).filter(ImageFilter.MaxFilter(3)))
    clip = t.masque(e)                                     # dedans, un tout petit lever de soleil
    t.forme([(110, 104), (146, 100), (146, 134), (110, 134)], (196, 108, 60), contour=None, clip=clip)
    t.forme(ellipse_pts(127, 103, 7, 7, 20), (255, 255, 236), contour=None, clip=clip)
    for (x, y, s) in ((60, 150, 1), (200, 146, -1), (40, 60, 1), (222, 66, -1)):   # les fils violets, rompus
        t.trait([(x - s * 60, y + 10), (x - s * 20, y - 4), (x, y)], (120, 60, 170), 1.4)
        t.trait([(x, y), (x + s * 8, y + 8), (x + s * 6, y + 16)], (170, 110, 220), 1)
    t.forme([(92, H), (98, 152), (158, 152), (164, H)], (96, 86, 92), contour=(40, 32, 40), ep=1.2)
    t.forme([(94, 156), (96, 149), (160, 149), (162, 156)], (150, 138, 136), contour=(40, 32, 40), ep=1)
    vignette(t, .45)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("epee_livre", epee_livre, "Chapitre 4 : l'Épée de l'Aube dans le livre de Xavier (PROPOSITION)"),
    ("moisson_vue", moisson_vue, "Chapitre 4, monde 1 : les Moissons d'Or (PROPOSITION)"),
    ("eclat_aube", eclat_aube, "Chapitre 4 : un éclat du Cœur d'Aube (PROPOSITION)"),
]


def petit_masque(t, x, y, k, c, plumes=None, rot=0.0):
    """Un masque de carnaval ; k : taille."""
    co, si = math.cos(rot), math.sin(rot)
    P = lambda l: [(x + (a * co - b * si) * k, y + (a * si + b * co) * k) for a, b in l]      # noqa: E731
    if plumes:
        for j in range(5): t.forme(P([(-6 + j * 3, -4), (-9 + j * 4.6, -14 - (j % 2) * 3), (-4 + j * 3, -4)]), plumes[j % len(plumes)], contour=(40, 24, 50), ep=.5)
    m = t.forme(P([(-11, -5), (-5, -6.5), (0, -4.5), (5, -6.5), (11, -5), (10.5, 1), (6, 5), (2, 3), (0, 1.5), (-2, 3), (-6, 5), (-10.5, 1)]), c, contour=(40, 24, 50), ep=.7)
    for s in (-1, 1): t.forme(P([(s * 2.6, -1.2), (s * 5.4, -3.2), (s * 8.4, -1.6), (s * 5.4, 1.2)]), (24, 12, 34), contour=None)
    return m


def masques_vue():
    """Chapitre 4, monde 2 : Mirevelle, une nuit de carnaval qui ne finit pas (PROPOSITION)."""
    W = 256; sc = Scene(W, 4); t = sc.t
    degrade(sc, (22, 16, 52), (92, 52, 112))
    rnd = random.Random(451)
    for _ in range(60): t.forme(ellipse_pts(rnd.uniform(0, W), rnd.uniform(0, 80), .5, .5, 6), (220, 214, 250), contour=None)
    lune = ellipse_pts(206, 28, 13, 13, 30); t.lueur(lune, (70, 60, 90), 9, 1); t.forme(lune, (246, 238, 214), contour=None)
    # le palais, au fond du canal
    t.forme([(96, 124), (96, 62), (160, 62), (160, 124)], (92, 70, 128), contour=(40, 26, 66), ep=1)
    for (x, h) in ((96, 40), (128, 24), (160, 40)):
        t.forme([(x - 8, 124), (x - 8, h + 14), (x + 8, h + 14), (x + 8, 124)], (108, 84, 146), contour=(40, 26, 66), ep=1)
        t.forme([(x - 10, h + 15)] + [(x + 10 * math.cos(a), h + 15 - 15 * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + [(x, h + 15)], (150, 60, 96), contour=(60, 24, 50), ep=1)
        t.trait([(x, h), (x, h - 8)], (246, 206, 110), 1.2)
    for y in (76, 94, 110):
        for x in range(104, 156, 9):
            f = [(x, y), (x, y - 7), (x + 2.5, y - 10), (x + 5, y - 7), (x + 5, y)]
            m = t.forme(f, (214, 130, 255) if (x + y) % 2 else (255, 214, 130), contour=None); sc.marquer_lueur(m)
    # les maisons des deux rives
    cs = ((168, 84, 74), (196, 126, 78), (118, 84, 140), (92, 110, 150), (180, 100, 110))
    for cote in (0, 1):
        for k in range(4):
            x0 = k * 25 - 6; h = 60 + (k * 17 + cote * 23) % 26 - (3 - k) * 5
            q = lambda x: x if not cote else W - x                                           # noqa: E731
            t.forme([(q(x0), 150), (q(x0), h), (q(x0 + 25), h + 2), (q(x0 + 25), 146)], cs[(k + cote * 2) % 5], contour=(40, 24, 50), ep=.9)
            t.forme([(q(x0 - 2), h + 1), (q(x0 + 12), h - 11), (q(x0 + 27), h + 3)], (70, 40, 84), contour=(40, 24, 50), ep=.9)
            for j in range(3):
                for i in range(2):
                    x, y = x0 + 5 + i * 11, h + 14 + j * 19
                    if y < 138: sc.marquer_lueur(t.forme([(q(x), y + 8), (q(x), y), (q(x + 6), y), (q(x + 6), y + 8)], (255, 210, 120), contour=(60, 30, 40), ep=.6))
    # le canal et ses reflets
    t.forme([(0, 150), (96, 124), (160, 124), (W, 150), (W, H), (0, H)], (18, 22, 60), contour=None)
    for _ in range(150):
        y = rnd.uniform(126, 191); l = (y - 118) * .16 + 1; x = rnd.uniform(128 - (y - 110) * 2.2, 128 + (y - 110) * 2.2)
        t.trait([(x - l, y), (x + l, y)], rnd.choice(((255, 200, 110), (190, 110, 220), (90, 110, 190), (230, 100, 100))), .8, opacite=.6)
    # les guirlandes de lampions
    for (x0, y0, x1, y1, cr) in ((-4, 40, 130, 58, 16), (126, 58, 262, 36, 16), (-4, 84, 100, 92, 10), (156, 92, 260, 80, 10)):
        pts = [(x0 + (x1 - x0) * k / 16, y0 + (y1 - y0) * k / 16 + cr * 4 * (k / 16) * (1 - k / 16)) for k in range(17)]
        t.trait(pts, (30, 18, 40), .7)
        for k in range(1, 16, 2):
            x, y = pts[k]; b = ellipse_pts(x, y + 4, 3, 3.6, 14); c = ((255, 120, 90), (255, 214, 110), (140, 190, 255))[k // 2 % 3]
            t.lueur(b, tuple(v // 3 for v in c), 4, 1); sc.marquer_lueur(t.forme(b, c, contour=None))
    # deux gondoles, et un masque au premier plan
    for (x, y, k) in ((104, 146, .8), (168, 160, 1.15)):
        t.forme([(x - 24 * k, y - 7 * k), (x - 20 * k, y), (x - 10 * k, y + 5 * k), (x + 12 * k, y + 5 * k), (x + 21 * k, y), (x + 25 * k, y - 9 * k), (x + 18 * k, y - 1 * k), (x - 17 * k, y - 1 * k)], (16, 10, 24), contour=(120, 80, 130), ep=.8)
        for d in (-5, 4):
            t.forme([(x + (d - 4) * k, y), (x + (d - 2.4) * k, y - 9 * k), (x + (d + 2.4) * k, y - 9 * k), (x + (d + 4) * k, y)], (150, 50, 80) if d < 0 else (60, 70, 140), contour=(20, 10, 30), ep=.6)
            t.forme(ellipse_pts(x + d * k, y - 12 * k, 3 * k, 3.4 * k, 14), (236, 206, 180), contour=(20, 10, 30), ep=.6); t.forme([(x + (d - 3) * k, y - 13.6 * k), (x + (d + 3) * k, y - 13.6 * k), (x + (d + 3) * k, y - 11.4 * k), (x + (d - 3) * k, y - 11.4 * k)], (250, 210, 100) if d < 0 else (240, 240, 250), contour=None)
    petit_masque(t, 34, 170, 2.0, (214, 56, 74), ((250, 206, 96), (120, 70, 170), (236, 236, 250)), -.12)
    vignette(t, .4)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def masques_tombent():
    """Chapitre 4, monde 2 : les masques tombent, et le deuxième éclat (PROPOSITION)."""
    W = 256; sc = Scene(W, 4); t = sc.t
    degrade(sc, (92, 74, 140), (255, 196, 150))
    for k in range(18):
        a = k * math.pi / 9 + .06
        t.forme([(128, 74), (128 + 200 * math.cos(a - .06), 74 + 200 * math.sin(a - .06)), (128 + 200 * math.cos(a + .06), 74 + 200 * math.sin(a + .06))], (255, 224, 170), contour=None, opacite=.3)
    # les toits de la ville, à contre-jour
    pts = [(0, H)]; rnd = random.Random(77); x = 0
    while x < W:
        w = rnd.uniform(14, 26); h = rnd.uniform(140, 160); pts += [(x, h), (x + w / 2, h - 9), (x + w, h)]; x += w
    t.forme(pts + [(W, 150), (W, H)], (96, 58, 104), contour=None)
    t.forme([(0, 172), (W, 168), (W, H), (0, H)], (68, 40, 84), contour=None)
    t.lueur(ellipse_pts(128, 74, 26, 26, 30), (140, 90, 40), 16, 1.1)
    e = [(128, 38), (141, 62), (137, 95), (126, 110), (116, 90), (114, 60)]
    t.forme(e, (255, 236, 176), contour=(180, 110, 50), ep=1.2); t.forme([(128, 38), (141, 62), (137, 95), (126, 110), (129, 70)], (248, 192, 98), contour=None)
    t.forme([(128, 38), (129, 70), (114, 60)], (255, 252, 228), contour=None); t.trait([(114, 60), (129, 70), (141, 62)], (206, 136, 60), .8); t.trait([(129, 70), (126, 110)], (206, 136, 60), .8)
    sc.marquer_lueur(t.masque(e).filter(ImageFilter.MaxFilter(3)))
    G = ((214, 56, 74), (72, 110, 220), (246, 200, 84), (240, 236, 246), (120, 70, 170), (90, 170, 130))
    for k, (x, y, s, r) in enumerate(((36, 40, 1.5, -.5), (214, 34, 1.4, .6), (66, 92, 1.8, .3), (196, 98, 1.9, -.35), (28, 134, 1.5, .8), (232, 140, 1.5, -.8), (96, 150, 1.3, -1.1), (164, 156, 1.35, 1.0))):
        petit_masque(t, x, y, s, G[k % 6], (G[(k + 2) % 6], G[(k + 3) % 6]) if k % 2 == 0 else None, r)
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("masques_vue", masques_vue, "Chapitre 4, monde 2 : Mirevelle, la Cité des Masques (PROPOSITION)"),
    ("masques_tombent", masques_tombent, "Chapitre 4, monde 2 : les masques tombent (PROPOSITION)"),
]


def page_volante(t, x, y, k, rot, c=(250, 242, 220), lignes=True):
    """Une feuille de papier qui vole, un peu courbée."""
    co, si = math.cos(rot), math.sin(rot)
    P = lambda l: [(x + (a * co - b * si) * k, y + (a * si + b * co) * k) for a, b in l]      # noqa: E731
    t.forme(P([(-6, -8), (0, -9.4), (6, -7.6), (6.6, 7.6), (0, 9), (-5.6, 7.4)]), c, contour=(96, 70, 60), ep=.5)
    t.forme(P([(0, -9.4), (6, -7.6), (6.6, 7.6), (0, 9)]), tuple(int(v * .9) for v in c), contour=None)
    if lignes:
        for j in range(4): t.trait(P([(-4, -5 + j * 3.2), (4 - j % 2 * 2, -5.4 + j * 3.2)]), (120, 92, 84), .4 * k)


def rayonnage(t, x0, y0, x1, y1, etages, rnd, sombre=1.0):
    """Un mur de livres vu de face."""
    t.forme([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], tuple(int(v * sombre) for v in (74, 46, 34)), contour=None)
    C = ((170, 60, 58), (62, 92, 150), (72, 122, 84), (190, 146, 66), (116, 76, 140), (206, 190, 158), (150, 92, 60))
    h = (y1 - y0) / etages
    for e in range(etages):
        x = x0 + 1.2
        while x < x1 - 1.5:
            w = rnd.uniform(1.6, 3.6) * h / 14; hh = h * rnd.uniform(.62, .84)
            if rnd.random() < .93: t.forme([(x, y0 + (e + 1) * h - 1.2), (x, y0 + (e + 1) * h - 1.2 - hh), (min(x + w, x1 - 1), y0 + (e + 1) * h - 1.2 - hh), (min(x + w, x1 - 1), y0 + (e + 1) * h - 1.2)], tuple(int(v * sombre * rnd.uniform(.85, 1.1)) for v in rnd.choice(C)), contour=None)
            x += w + .25
        t.trait([(x0, y0 + (e + 1) * h - .6), (x1, y0 + (e + 1) * h - .6)], tuple(int(v * sombre) for v in (142, 96, 60)), 1.3)


def livres_vue():
    """Chapitre 4, monde 3 : la Grande Bibliothèque, qui n'a ni sol ni plafond (PROPOSITION)."""
    W = 256; sc = Scene(W, 4); t = sc.t
    degrade(sc, (236, 190, 116), (44, 26, 66)); rnd = random.Random(463)
    # au fond, des tours de livres dans la brume
    for (x, w, s) in ((70, 20, .95), (100, 15, 1.1), (142, 15, 1.12), (166, 20, .98)): rayonnage(t, x, -6, x + w, H + 6, 26, rnd, s)
    for k in range(14): t.forme([(58, k * 5), (200, k * 5), (200, k * 5 + 5), (58, k * 5 + 5)], (250, 214, 150), contour=None, opacite=max(0, .62 - k * .045))
    for k in range(14): t.forme([(58, H - k * 5), (200, H - k * 5), (200, H - k * 5 - 5), (58, H - k * 5 - 5)], (52, 28, 78), contour=None, opacite=max(0, .72 - k * .05))
    # la lumière de la coupole, devenue violette
    for k in range(5): t.forme([(122 - k, -4), (136 + k, -4), (150 + k * 7, H), (108 - k * 7, H)], (196, 130, 255), contour=None, opacite=.1)
    # les deux grands murs, au premier plan
    rayonnage(t, -4, -8, 58, H + 8, 9, rnd, .8); rayonnage(t, 200, -8, 262, H + 8, 9, rnd, .8)
    t.trait([(58, 0), (58, H)], (40, 22, 26), 2.4); t.trait([(200, 0), (200, H)], (40, 22, 26), 2.4)
    # une échelle, une passerelle, et des lecteurs minuscules
    for d in (0, 7): t.trait([(30 + d, H), (44 + d, 34)], (222, 176, 104), 1.4)
    for k in range(18): t.trait([(30 + k * .8 + .4, H - 4 - k * 8.6), (37 + k * .8 + .4, H - 4 - k * 8.6)], (222, 176, 104), 1)
    t.forme([(56, 128), (202, 122), (202, 127), (56, 133)], (112, 70, 46), contour=(40, 22, 26), ep=.8)
    for x in range(60, 202, 10): t.trait([(x, 128 - (x - 56) * .04), (x, 118 - (x - 56) * .04)], (226, 178, 90), .8)
    t.trait([(56, 118), (202, 112)], (226, 178, 90), 1.1)
    C = ((226, 206, 170), (70, 90, 170), (230, 130, 60), (40, 40, 60), (236, 140, 180), (200, 200, 214), (60, 160, 180))
    for k in range(7):
        x = 92 + k * 9; y = 127 - (x - 56) * .04; h = 13 if k else 16
        t.forme([(x - 2.4, y), (x - 1.8, y - h * .66), (x + 1.8, y - h * .66), (x + 2.4, y)], (34, 30, 58) if k else (226, 220, 206), contour=(20, 12, 26), ep=.5)
        t.forme(ellipse_pts(x, y - h * .8, 2.1, 2.3, 12), (240, 206, 180), contour=(20, 12, 26), ep=.4); t.forme(ellipse_pts(x, y - h * .9, 2.2, 1.5, 10), C[k], contour=None)
    for (x, y) in ((22, 58), (232, 84), (240, 26)):
        b = ellipse_pts(x, y, 3.4, 4.2, 14); t.lueur(b, (120, 80, 30), 9, 1); sc.marquer_lueur(t.forme(b, (255, 226, 140), contour=(110, 70, 30), ep=.7))
    for k in range(34):
        x, y = rnd.uniform(64, 194), rnd.uniform(6, 186); page_volante(t, x, y, rnd.uniform(.25, .55), rnd.uniform(-1.2, 1.2), lignes=False)
    for (x, y, k, r) in ((76, 34, 1.3, -.4), (184, 60, 1.5, .5), (70, 164, 1.9, .7), (176, 168, 2.3, -.5)): page_volante(t, x, y, k, r)
    vignette(t, .4)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def livres_mots():
    """Chapitre 4, monde 3 : les mots retournent dans leurs livres, et le troisième éclat (PROPOSITION)."""
    W = 256; sc = Scene(W, 4); t = sc.t
    degrade(sc, (112, 74, 60), (246, 204, 130)); rnd = random.Random(99)
    rayonnage(t, -4, 30, 74, H + 4, 6, rnd, .78); rayonnage(t, 182, 30, 262, H + 4, 6, rnd, .78)
    # la coupole, avec ses nervures
    t.forme([(-10, 60)] + [(128 - 150 * math.cos(a), 74 - 96 * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [(266, 60), (266, -10), (-10, -10)], (74, 44, 48), contour=(236, 184, 96), ep=1.8)
    for k in range(20):
        a = k * math.pi / 10 + .1
        t.forme([(128, 82), (128 + 210 * math.cos(a - .05), 82 + 210 * math.sin(a - .05)), (128 + 210 * math.cos(a + .05), 82 + 210 * math.sin(a + .05))], (255, 236, 184), contour=None, opacite=.28)
    # deux spirales de lettres d'or
    TR = {"A": [[(0, 8), (4, 0), (8, 8)], [(2, 5), (6, 5)]], "E": [[(7, 0), (1, 0), (1, 8), (7, 8)], [(1, 4), (6, 4)]], "L": [[(1, 0), (1, 8), (6, 8)]], "T": [[(0, 0), (8, 0)], [(4, 0), (4, 8)]],
          "O": [[(4 + 4 * math.cos(q), 4 + 4 * math.sin(q)) for q in np.linspace(0, 6.3, 14)]], "N": [[(1, 8), (1, 0), (7, 8), (7, 0)]], "V": [[(0, 0), (4, 8), (8, 0)]], "M": [[(0, 8), (1, 0), (4, 6), (7, 0), (8, 8)]],
          "I": [[(4, 0), (4, 8)]], "Z": [[(0, 0), (8, 0), (0, 8), (8, 8)]]}
    N = list(TR)
    for k in range(76):
        a = k * .36; r = 24 + k * 1.45; x = 128 + r * math.cos(a) * 1.12; y = 86 + r * math.sin(a) * .72
        if y < 4 or y > 188 or x < 2 or x > 252: continue
        z = .45 + k * .009; ro = rnd.uniform(-.6, .6); c = ((255, 240, 180), (255, 214, 116), (255, 255, 236))[k % 3]
        for l in TR[N[k * 7 % 10]]: t.trait([(x + ((u - 4) * math.cos(ro) - (v - 4) * math.sin(ro)) * z, y + ((u - 4) * math.sin(ro) + (v - 4) * math.cos(ro)) * z) for u, v in l], c, 1.1 + z * .5)
    # l'éclat
    t.lueur(ellipse_pts(128, 84, 24, 24, 30), (150, 100, 40), 16, 1.1)
    e = [(126, 52), (140, 72), (138, 102), (129, 118), (118, 100), (115, 70)]
    t.forme(e, (255, 236, 176), contour=(180, 110, 50), ep=1.2); t.forme([(126, 52), (140, 72), (138, 102), (129, 118), (129, 80)], (248, 192, 98), contour=None)
    t.forme([(126, 52), (129, 80), (115, 70)], (255, 252, 228), contour=None); t.trait([(115, 70), (129, 80), (140, 72)], (206, 136, 60), .8); t.trait([(129, 80), (129, 118)], (206, 136, 60), .8)
    sc.marquer_lueur(t.masque(e).filter(ImageFilter.MaxFilter(3)))
    # le livre ouvert, en bas, qui les attend
    t.forme([(58, 178), (62, 158), (94, 151), (128, 160), (162, 151), (194, 158), (198, 178), (128, 189)], (130, 46, 52), contour=(60, 20, 30), ep=1.2)
    for s in (-1, 1):
        t.forme([(128, 183), (128, 161), (128 + s * 34, 152), (128 + s * 63, 159), (128 + s * 66, 174), (128 + s * 34, 171)], (252, 244, 222) if s < 0 else (240, 228, 200), contour=(120, 90, 70), ep=.8)
        for j in range(3): t.trait([(128 + s * 10, 165 + j * 5), (128 + s * 32, 159 + j * 5), (128 + s * 56, 163 + j * 4.4)], (150, 112, 90), .8)
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("livres_vue", livres_vue, "Chapitre 4, monde 3 : la Grande Bibliothèque (PROPOSITION)"),
    ("livres_mots", livres_mots, "Chapitre 4, monde 3 : les mots reviennent (PROPOSITION)"),
]


def roche_bloc(t, x, y, r, rnd, c=(84, 88, 112), contour=(26, 26, 40)):
    """Un gros rocher à facettes."""
    n = 9; P = [(x + r * rnd.uniform(.82, 1.08) * math.cos(k * 2 * math.pi / n), y + r * rnd.uniform(.72, .95) * math.sin(k * 2 * math.pi / n)) for k in range(n)]
    t.forme(P, c, contour=contour, ep=max(.6, r * .05))
    q = (x + r * rnd.uniform(-.15, .2), y + r * rnd.uniform(-.2, .1))
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]; m = (a[1] + b[1]) / 2 - y
        t.forme([a, b, q], tuple(int(max(0, min(255, v * (1.24 if m < -r * .3 else .72 if m > r * .3 else 1)))) for v in c), contour=None, opacite=.75)


def ville_mine(sc, allumees):
    """Profonde-Veine dans sa grande caverne ; allumees : la ville entière éclairée, le soir de la veillée."""
    t = sc.t; rnd = random.Random(471)
    degrade(sc, (20, 22, 44) if not allumees else (44, 34, 54), (52, 56, 92) if not allumees else (120, 78, 66))
    if allumees: t.lueur(ellipse_pts(128, 150, 90, 60, 30), (120, 70, 24), 40, .8)
    # les parois
    for s in (-1, 1):
        bord = [(128 + s * v, y) for v, y in ((62, -6), (70, 20), (58, 44), (76, 70), (68, 100), (84, 128), (74, 160), (88, 198))]
        t.forme(bord + [(128 + s * 150, 198), (128 + s * 150, -6)], (46, 48, 72) if not allumees else (70, 56, 66), contour=(18, 18, 32), ep=1.2)
        for k in range(34):
            x, y = 128 + s * rnd.uniform(86, 134), rnd.uniform(4, 188); w = rnd.uniform(6, 16)
            t.forme([(x - w, y), (x - w * .3, y - 4), (x + w, y - 1), (x + w * .4, y + 4)], (62, 66, 94) if not allumees else (94, 72, 76), contour=None, opacite=.6)
    t.forme([(-6, -6), (262, -6), (262, 12), (206, 24), (176, 14), (150, 30), (128, 18), (104, 32), (78, 16), (46, 26), (-6, 12)], (32, 32, 52) if not allumees else (52, 40, 52), contour=(16, 16, 28), ep=1)
    # la veine d'or
    t.trait([(204, 30), (212, 52), (204, 74), (218, 96), (210, 120)], (236, 190, 90), 1.8); t.trait([(212, 52), (224, 60)], (236, 190, 90), 1)
    lum = []

    def maison(x, y, w, h, toit):
        t.forme([(x, y), (x, y - h), (x + w, y - h), (x + w, y)], (112, 82, 62), contour=(34, 22, 26), ep=.8)
        t.forme([(x - 2, y - h), (x + w / 2, y - h - h * .5), (x + w + 2, y - h)], toit, contour=(34, 22, 26), ep=.8)
        for j in range(int(h // 9)):
            for i in range(int(w // 8)):
                on = allumees or rnd.random() < .55
                b = [(x + 3 + i * 8, y - h + 3 + j * 9), (x + 7 + i * 8, y - h + 3 + j * 9), (x + 7 + i * 8, y - h + 8 + j * 9), (x + 3 + i * 8, y - h + 8 + j * 9)]
                t.forme(b, (255, 214, 120) if on else (50, 44, 60), contour=(34, 22, 26), ep=.4)
                if on: lum.append(((x + 5 + i * 8), y - h + 5.5 + j * 9))
        t.forme([(x - 3, y), (x + w + 3, y), (x + w, y + 3), (x, y + 3)], (84, 58, 42), contour=(34, 22, 26), ep=.6)
        for q in (x + 2, x + w - 2): t.trait([(q, y + 3), (q, y + 12)], (84, 58, 42), 1.4)
    T = ((150, 62, 58), (70, 96, 140), (86, 122, 90), (170, 120, 64))
    for k, (x, y, w, h) in enumerate(((8, 66, 26, 20), (36, 92, 24, 28), (4, 122, 30, 26), (30, 158, 34, 30), (222, 62, 24, 22), (196, 96, 26, 26), (218, 132, 30, 28), (192, 170, 34, 30))): maison(x, y, w, h, T[k % 4])
    # les ponts
    for (x0, y0, x1, y1) in ((62, 94, 196, 98), (66, 132, 218, 136), (36, 68, 222, 64)):
        P = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 10 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 24)]
        t.trait(P, (52, 34, 30), 3.4); t.trait([(x, y - 1) for x, y in P], (142, 98, 62), 1.8); t.trait([(x, y - 7) for x, y in P], (112, 78, 54), .8)
        for q in P[1:-1:2]: t.trait([q, (q[0], q[1] - 7)], (112, 78, 54), .7)
        for q in P[2:-2:4]: lum.append((q[0], q[1] - 9))
    for _ in range(26 if not allumees else 80): lum.append((128 + rnd.choice((-1, 1)) * rnd.uniform(64, 126), rnd.uniform(14, 186)))
    if allumees:
        for _ in range(40): lum.append((rnd.uniform(70, 186), rnd.uniform(30, 190)))
    for (x, y) in lum:
        r = rnd.uniform(.9, 1.5); b = ellipse_pts(x, y, r, r, 10); t.lueur(b, (150, 92, 30), 5 if allumees else 4, 1); sc.marquer_lueur(t.forme(b, (255, 236, 170), contour=None))
    return rnd


def mine_vue():
    """Chapitre 4, monde 4 : Profonde-Veine, vue de l'ascenseur (idée de DidiKaria ; dessin : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t
    ville_mine(sc, False)
    for x in (118, 138): t.trait([(x, -4), (x, 150)], (36, 30, 40), 1.2)
    t.forme([(110, 150), (146, 150), (146, 186), (110, 186)], (70, 50, 42), contour=(24, 16, 22), ep=1.2)                      # l'ascenseur, et ses dix passagers
    t.forme([(106, 144), (150, 144), (146, 150), (110, 150)], (150, 104, 62), contour=(24, 16, 22), ep=1)
    C = ((226, 206, 170), (70, 90, 170), (230, 130, 60), (40, 40, 60), (236, 140, 180), (200, 200, 214), (60, 160, 180), (200, 60, 80), (120, 80, 50), (150, 110, 200))
    for k in range(10):
        x = 112.5 + k * 3.5; h = 15 if k == 4 else 11 + k % 3
        c = C[0] if k == 4 else C[k if k else 4]
        t.forme([(x - 1.8, 184), (x - 1.4, 184 - h), (x + 1.4, 184 - h), (x + 1.8, 184)], (30, 32, 60) if k != 4 else (226, 220, 206), contour=(16, 12, 24), ep=.4)
        t.forme(ellipse_pts(x, 184 - h - 1.6, 1.7, 2, 12), c, contour=(16, 12, 24), ep=.4)
    for x in (110, 146): t.trait([(x, 150), (x, 186)], (180, 130, 76), 1.4)
    t.trait([(110, 174), (146, 174)], (180, 130, 76), 1)
    vignette(t, .45)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def capsule(t, a, b, r, c, contour=(40, 30, 50), ep=.9):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); P = [(b[0] + r * math.cos(ang + v), b[1] + r * math.sin(ang + v)) for v in np.linspace(-math.pi / 2, math.pi / 2, 10)]
    P += [(a[0] + r * math.cos(ang + v), a[1] + r * math.sin(ang + v)) for v in np.linspace(math.pi / 2, 3 * math.pi / 2, 10)]
    t.forme(P, c, contour=contour, ep=ep)


def mine_nox():
    """Nox referme la main sur le poignet de Xavier : le fil du pacte s'éteint (événement : DidiKaria)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(12)
    degrade(sc, (10, 6, 20), (34, 18, 52))
    for _ in range(30):
        x, y = rnd.uniform(-10, 266), rnd.uniform(-10, 200); t.forme(meche(x, y, x + rnd.uniform(-60, 60), y + rnd.uniform(-50, 50), rnd.uniform(5, 12), rnd.uniform(-9, 9)), (6, 2, 12), contour=None, opacite=.6)
    buste(t, "Nox", "neutre", 62, 128)
    t.forme([(0, 0), (256, 0), (256, H), (0, H)], (12, 6, 24), contour=None, opacite=.34)
    # l'avant-bras de Xavier, qui vient de la droite
    t.forme([(262, 84), (212, 94), (212, 145), (262, 158)], (238, 232, 220), contour=(60, 50, 60), ep=1.2)
    t.forme([(262, 128), (212, 128), (212, 145), (262, 158)], (204, 196, 192), contour=None)
    t.forme([(222, 92), (208, 94), (208, 144), (222, 148)], (224, 178, 84), contour=(96, 62, 30), ep=1)
    t.forme([(209, 100), (160, 106), (146, 110), (146, 130), (160, 134), (209, 139)], (244, 212, 188), contour=(92, 56, 52), ep=1.1)
    t.forme([(209, 127), (160, 125), (146, 124), (146, 130), (160, 134), (209, 139)], (222, 178, 156), contour=None)
    for k, y in enumerate((106, 113, 120, 127)): capsule(t, (146, y + 1), (116 + (k == 3) * 6 + (k == 0) * 3, y + 2 + k), 4.1, (244, 212, 188), (92, 56, 52))
    capsule(t, (152, 108), (134, 96), 4.4, (244, 212, 188), (92, 56, 52))
    # le fil du pacte : doré, il s'éteint là où la main le touche
    for k in range(3):
        P = [(191 + k * 6 + 2.4 * math.cos(a), 119.5 + 20 * math.sin(a)) for a in np.linspace(-1.5, 1.5, 24)]
        t.lueur(ellipse_pts(192 + k * 6, 119, 2, 18, 16), (120, 78, 16), 5, .5); t.trait(P, (196, 130, 40), 2.6); t.trait(P, (255, 226, 130), 1.3)
    for (x, y) in ((192, 86), (198, 76), (204, 82), (211, 66), (194, 60)): sc.marquer_lueur(t.forme(ellipse_pts(x, y, 1.3, 1.3, 8), (255, 226, 150), contour=None))
    t.lueur(ellipse_pts(168, 128, 30, 34, 30), (92, 36, 150), 14, .8)
    # la main de Nox, très pâle
    t.forme([(150, 200), (142, 168), (150, 148), (184, 144), (192, 164), (190, 200)], (20, 14, 30), contour=(110, 60, 170), ep=1.2)
    t.forme([(150, 152), (148, 132), (184, 130), (186, 150)], (226, 220, 236), contour=(70, 50, 96), ep=1.1)
    for k, x in enumerate((152, 161, 170, 179)): capsule(t, (x, 136), (x + 1.5, 103 + abs(k - 1.4) * 2.2), 4.5, (234, 228, 244), (70, 50, 96))
    for k, x in enumerate((152, 161, 170, 179)): t.forme(ellipse_pts(x + 1.4, 101 + abs(k - 1.4) * 2.2, 2.3, 2.8, 12), (196, 180, 222), contour=(70, 50, 96), ep=.6)
    vignette(t, .55)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def aile_ange(t, sx, bx, by, k=1.0):
    """Une grande aile blanche, ouverte ; sx = -1 à gauche, 1 à droite."""
    P = lambda x, y: (bx + sx * x * k, by + y * k)      # noqa: E731
    for j in range(11):                                 # les grandes plumes, de l'extérieur vers le dos
        u = j / 10; a0 = P(96 - 78 * u, -46 + 20 * u * u); a1 = P(116 - 84 * u, 26 + 34 * u - 26 * u * u)
        t.forme(meche(*a0, *a1, 15 * k, sx * 5), (232, 234, 246) if j % 2 else (246, 246, 252), contour=(120, 122, 156), ep=.7)
    for j in range(9):
        u = j / 8; a0 = P(90 - 74 * u, -48 + 18 * u * u); a1 = P(98 - 72 * u, -6 + 22 * u)
        t.forme(meche(*a0, *a1, 12 * k, sx * 3), (255, 255, 255) if j % 2 else (242, 242, 250), contour=(140, 142, 174), ep=.6)
    t.forme(lisse_ouvert([P(0, 4), P(20, -34), P(60, -58), P(100, -52)], 8) + lisse_ouvert([P(104, -42), P(62, -44), P(28, -20), P(8, 14)], 8), (255, 255, 255), contour=(120, 122, 156), ep=1)


def mine_ailes():
    """Xavier porte la montagne, le temps que tous sortent (événement : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(5)
    degrade(sc, (28, 26, 44), (150, 104, 76))
    t.lueur(ellipse_pts(128, 170, 90, 50, 30), (150, 96, 40), 40, .9)
    for s in (-1, 1): aile_ange(t, s, 128 + s * 14, 104, 1.08)
    # le plafond, posé sur ses ailes et ses épaules
    for k in range(60): roche_bloc(t, rnd.uniform(-8, 264), rnd.uniform(-10, 24), rnd.uniform(10, 20), rnd, (70, 72, 96))
    for k in range(15): roche_bloc(t, k * 18.5 - 2, 36 + 7 * math.sin(k * 1.9) - 9 * math.exp(-((k - 7) / 2.4) ** 2), rnd.uniform(11, 15), rnd, (90, 92, 118))
    buste(t, "Xavier", "sourire", 128, 136)
    for (x, y, r) in ((22, 178, 17), (4, 186, 14), (46, 190, 10), (236, 176, 18), (252, 190, 13), (212, 190, 11)): roche_bloc(t, x, y, r, rnd, (84, 80, 100))
    for _ in range(18):
        x, y = rnd.uniform(8, 248), rnd.uniform(50, 150); t.forme(ellipse_pts(x, y, rnd.uniform(.6, 1.6), rnd.uniform(.6, 1.4), 7), (150, 146, 164), contour=None, opacite=.8)
    b = ellipse_pts(128, 60, 30, 5, 30); t.lueur(b, (150, 110, 50), 10, .7)
    vignette(t, .35)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def mine_silence():
    """La roche, et une plume. Rien d'autre."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(8)
    degrade(sc, (12, 12, 22), (26, 26, 42))
    for k in range(90): roche_bloc(t, rnd.uniform(-10, 266), rnd.uniform(-6, 150), rnd.uniform(14, 26), rnd, (34, 36, 52), (12, 12, 22))
    for k in range(14): roche_bloc(t, k * 20 - 2, 158 + rnd.uniform(-8, 6), rnd.uniform(14, 22), rnd, (46, 48, 68), (14, 14, 26))
    t.forme([(-4, 170), (260, 170), (260, 200), (-4, 200)], (30, 28, 42), contour=None)
    t.lueur(ellipse_pts(128, 176, 46, 12, 30), (90, 84, 110), 22, .8)
    A = lisse_ouvert([(98, 183), (112, 170), (136, 164), (160, 168)], 8); B = lisse_ouvert([(160, 168), (140, 178), (118, 184), (98, 183)], 8)
    t.forme(A + B, (250, 250, 255), contour=(130, 132, 164), ep=.8); t.trait_effile(lisse_ouvert([(90, 186), (120, 177), (158, 168)], 8), (170, 172, 200), 1.3, .4)
    for (x, y) in ((116, 177), (128, 173.5), (140, 171)): t.trait([(x, y), (x + 7, y - 5)], (196, 198, 220), .5); t.trait([(x, y), (x + 8, y + 3)], (196, 198, 220), .5)
    vignette(t, .7)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def mine_veillee():
    """Toute la ville allume sa lampe, pour qu'il voie que c'est par ici (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t
    ville_mine(sc, True)
    # au premier plan, une lampe, sur son crochet
    t.trait([(128, 70), (128, 84)], (40, 28, 32), 2)
    t.forme([(112, 98), (144, 98), (148, 150), (108, 150)], (70, 44, 34), contour=(30, 18, 22), ep=1.4)
    v = [(115, 102), (141, 102), (144, 146), (112, 146)]; t.forme(v, (255, 220, 140), contour=(120, 74, 30), ep=1)
    t.lueur(v, (170, 106, 30), 26, 1.2)
    f = lisse_ouvert([(128, 108), (137, 126), (128, 142)], 8) + lisse_ouvert([(128, 142), (119, 126), (128, 108)], 8); sc.marquer_lueur(t.forme(f, (255, 252, 226), contour=(255, 180, 70), ep=1.4))
    t.forme([(108, 98), (118, 84), (138, 84), (148, 98)], (214, 158, 74), contour=(90, 54, 26), ep=1.2); t.forme([(104, 150), (152, 150), (148, 162), (108, 162)], (214, 158, 74), contour=(90, 54, 26), ep=1.2)
    for x in (112, 144): t.trait([(x + (2 if x < 128 else -2), 98), (x - (3 if x < 128 else -3), 150)], (150, 100, 48), 1.6)
    t.trait(ellipse_pts(128, 78, 7, 7, 20), (214, 158, 74), 1.6)
    d = ImageDraw.Draw(t.img); d.text((128 * t.k, 156 * t.k), "XAVIER", fill=(84, 46, 22), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", int(8 * t.k)), anchor="mm")
    vignette(t, .35)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("mine_vue", mine_vue, "Chapitre 4, monde 4 : Profonde-Veine (PROPOSITION)"),
    ("mine_nox", mine_nox, "Chapitre 4, monde 4 : le pacte s'éteint (événement : DidiKaria)"),
    ("mine_ailes", mine_ailes, "Chapitre 4, monde 4 : Xavier porte la montagne (événement : DidiKaria)"),
    ("mine_silence", mine_silence, "Chapitre 4, monde 4 : la plume (PROPOSITION)"),
    ("mine_veillee", mine_veillee, "Chapitre 4, monde 4 : la veillée des lampes (PROPOSITION)"),
]


def crete(t, y0, amp, c, graine, haut=False):
    """Une ligne de montagnes rondes, dont le pied se perd dans la brume."""
    r = random.Random(graine); a, b, d = r.uniform(0, 6), r.uniform(0, 6), r.uniform(.018, .03)
    P = [(x, y0 - amp * (abs(math.sin(x * d + a)) ** (.8 if haut else 1.3)) - amp * .22 * math.sin(x * .09 + b)) for x in range(-6, 264, 3)]
    t.forme(P + [(264, H + 6), (-6, H + 6)], c, contour=None)
    return P


def nappe_brume(t, y, h, c=(236, 240, 244), o=.5, graine=0):
    for k in range(6):
        yy = y + k * h / 6; P = [(x, yy + 2.6 * math.sin(x * .045 + k * 1.7 + graine)) for x in range(-6, 264, 6)]
        t.forme(P + [(264, yy + h), (-6, yy + h)], c, contour=None, opacite=o / 3)


def tige_bambou(t, x, y0, y1, w, c, rnd, feuilles=True, pente=0):
    clair, sombre = tuple(min(255, int(v * 1.35 + 14)) for v in c), tuple(int(v * .6) for v in c)
    f = lambda y: x + pente * (y0 - y)                                                                       # noqa: E731
    t.forme([(f(y0) - w, y0), (f(y1) - w * .8, y1), (f(y1) + w * .8, y1), (f(y0) + w, y0)], c, contour=sombre, ep=max(.5, w * .16))
    t.forme([(f(y0) - w * .6, y0), (f(y1) - w * .5, y1), (f(y1) - w * .1, y1), (f(y0) - w * .1, y0)], clair, contour=None, opacite=.7)
    y = y0 - rnd.uniform(4, 16)
    while y > y1:
        t.trait([(f(y) - w * 1.15, y), (f(y) + w * 1.15, y)], sombre, max(.7, w * .3)); t.trait([(f(y) - w, y - w * .3), (f(y) + w, y - w * .3)], clair, max(.5, w * .16))
        if feuilles and rnd.random() < .7:
            s = rnd.choice((-1, 1))
            for k in range(rnd.randint(2, 4)):
                a = rnd.uniform(-.5, .7); l = w * rnd.uniform(4, 7); X, Y = f(y) + s * (w + l * math.cos(a)), y + l * math.sin(a)
                t.forme(meche(f(y) + s * w, y, X, Y, w * .8, rnd.uniform(-2, 2)), rnd.choice((clair, c, sombre)), contour=None)
        y -= w * rnd.uniform(5, 7.5) + 5


def lanterne_volante(sc, x, y, r, nom=None):
    t = sc.t
    t.lueur(ellipse_pts(x, y, r * 1.3, r * 1.5, 20), (160, 92, 34), r * 1.6, 1)
    P = [(x - r * .62, y + r), (x - r * .95, y - r * .3), (x - r * .7, y - r * 1.05), (x + r * .7, y - r * 1.05), (x + r * .95, y - r * .3), (x + r * .62, y + r)]
    sc.marquer_lueur(t.forme(P, (255, 214, 130), contour=(170, 90, 40), ep=max(.4, r * .07)))
    t.forme([(x - r * .4, y + r), (x - r * .5, y - r * .1), (x + r * .5, y - r * .1), (x + r * .4, y + r)], (255, 246, 208), contour=None)
    t.trait([(x - r * .62, y + r), (x + r * .62, y + r)], (150, 60, 44), max(.6, r * .16))
    if nom:
        for u in (-.32, .32): t.trait([(x + r * u, y - r), (x + r * u * .9, y + r * .9)], (236, 170, 90), max(.4, r * .04))
        ImageDraw.Draw(t.img).text((x * t.k, (y - r * .12) * t.k), nom, fill=(92, 44, 30), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", int(r * .4 * t.k)), anchor="mm")


def pagode_dessin(t, x, y, k, etages, c=(150, 50, 52), toit=(46, 78, 104), lum=True):
    for e in range(etages):
        w, h = k * (18 - e * 2.6), k * 11; yy = y - e * k * 14
        t.forme([(x - w * .62, yy), (x - w * .62, yy - h), (x + w * .62, yy - h), (x + w * .62, yy)], c, contour=(50, 22, 34), ep=.7 * k)
        for u in (-.36, 0, .36): t.forme([(x + w * u - k * 1.6, yy - k * 2), (x + w * u - k * 1.6, yy - h + k * 3), (x + w * u + k * 1.6, yy - h + k * 3), (x + w * u + k * 1.6, yy - k * 2)], (255, 214, 128) if lum else (70, 52, 70), contour=(50, 22, 34), ep=.4 * k)
        P = lisse_ouvert([(x - w * 1.18, yy - h - k * 1.5), (x - w * .8, yy - h - k * .2), (x, yy - h + k * .3), (x + w * .8, yy - h - k * .2), (x + w * 1.18, yy - h - k * 1.5)], 6)
        t.forme(P + [(x + w * .5, yy - h - k * 5), (x - w * .5, yy - h - k * 5)], toit, contour=(20, 30, 50), ep=.7 * k)
    t.trait([(x, y - etages * k * 14 - k * 1), (x, y - etages * k * 14 - k * 9)], (224, 178, 84), 1.2 * k)


def bambou_vue():
    """Chapitre 4, monde 5 : les Monts des Bambous sous la pluie (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(481)
    degrade(sc, (150, 172, 184), (222, 230, 226))
    for (y, a, c, g) in ((92, 52, (150, 176, 182), 1), (116, 48, (112, 148, 150), 5), (142, 40, (74, 116, 112), 9)):
        crete(t, y, a, c, g); nappe_brume(t, y - 12, 26, o=.8, graine=g)
        if g == 5: pagode_dessin(t, 176, 84, .9, 5)
    crete(t, 172, 30, (48, 86, 78), 14); nappe_brume(t, 158, 22, o=.6, graine=3)
    # le sentier, le village, et les neuf
    for (x, y, k) in ((38, 160, .9), (62, 166, 1), (22, 172, 1.05)):
        t.forme([(x - 9 * k, y), (x - 9 * k, y - 9 * k), (x + 9 * k, y - 9 * k), (x + 9 * k, y)], (204, 186, 156), contour=(60, 44, 44), ep=.7)
        t.forme([(x - 13 * k, y - 8 * k), (x - 6 * k, y - 15 * k), (x + 6 * k, y - 15 * k), (x + 13 * k, y - 8 * k)], (54, 88, 114), contour=(26, 38, 56), ep=.8)
        b = ellipse_pts(x + 11 * k, y - 4 * k, 1.7, 2.2, 12); t.lueur(b, (150, 80, 30), 6, 1); sc.marquer_lueur(t.forme(b, (255, 206, 120), contour=(150, 50, 40), ep=.5))
    t.forme(lisse_ouvert([(96, 200), (112, 186), (150, 180), (176, 168), (168, 156)], 8) + lisse_ouvert([(174, 156), (186, 170), (166, 184), (150, 192), (150, 200)], 8), (190, 180, 152), contour=(90, 96, 80), ep=.8)
    C = ((70, 90, 170), (230, 130, 60), (236, 140, 180), (40, 40, 60), (206, 206, 220), (60, 130, 80), (150, 40, 70), (90, 60, 40), (90, 60, 130))
    P = ((166, 66, 66), (74, 104, 160), (196, 146, 70))
    for k in range(9):
        x, y = 110 + k * 7.4, 189 - k * 1.9 + (k % 2) * 1.6; h = 13 - k * .25
        t.forme([(x - 2, y), (x - 1.6, y - h * .62), (x + 1.6, y - h * .62), (x + 2, y)], (30, 34, 58), contour=(16, 16, 30), ep=.4); t.forme(ellipse_pts(x, y - h * .76, 1.8, 2, 10), C[k], contour=(16, 16, 30), ep=.4)
        if k % 2 == 0: t.forme([(x - 6, y - h * .95), (x - 3, y - h * 1.25), (x, y - h * 1.36), (x + 3, y - h * 1.25), (x + 6, y - h * .95)], P[k // 2 % 3], contour=(40, 20, 30), ep=.5)
    for (x, w, p) in ((10, 5.4, .02), (-2, 4, .05), (30, 3.4, -.03), (246, 6, -.02), (228, 4, .03), (258, 4.6, -.05)): tige_bambou(t, x, 204, -8, w, (70, 120, 76), rnd, True, p)
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_PLUIE, pulse=1)


def bambou_voix():
    """La brume prend une voix, et presque une forme (PROPOSITION) : ce n'est pas lui."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(482)
    degrade(sc, (112, 124, 136), (196, 204, 210))
    for _ in range(16): tige_bambou(t, rnd.uniform(0, 256), 200, -8, rnd.uniform(1.6, 2.8), (112, 134, 130), rnd, False, rnd.uniform(-.03, .03))
    nappe_brume(t, 10, 180, o=.9)
    # une silhouette très grande, qui se défait par le bas
    S = lisse_ouvert([(96, 192), (102, 130), (88, 100), (104, 84), (116, 78), (113, 60), (120, 44), (128, 40), (136, 44), (143, 60), (140, 78), (152, 84), (168, 100), (154, 130), (160, 192)], 8)
    for k, o in ((7, .16), (4, .22), (0, .5)):
        t.forme([(128 + (x - 128) * (1 + k * .035), y - k * .6) for x, y in S], (116, 122, 146), contour=None, opacite=o)
    for s in (-1, 1): t.forme(lisse_ouvert([(128 + s * 22, 92), (128 + s * 62, 40), (128 + s * 92, 34), (128 + s * 84, 74), (128 + s * 60, 108), (128 + s * 28, 118)], 8), (146, 152, 172), contour=None, opacite=.34)
    for x in (122.5, 133.5):
        b = ellipse_pts(x, 60, 2.1, 1.3, 12); t.lueur(b, (110, 40, 170), 9, 1); sc.marquer_lueur(t.forme(b, (214, 160, 255), contour=None))
    for k in range(9): nappe_brume(t, 84 + k * 7, 60, o=.12 + k * .02, graine=2 + k)
    # au premier plan, une main tient un col
    buste(t, "Léo", "surpris", 60, 92); buste(t, "Noam", "neutre", 206, 98)
    for (x, w) in ((4, 5), (252, 5.6), (128, 0)):
        if w: tige_bambou(t, x, 204, -8, w, (44, 74, 62), rnd, True)
    vignette(t, .4)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def bambou_rubans():
    """Neuf rubans blancs et or (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(483)
    degrade(sc, (52, 38, 54), (128, 78, 58))
    for k in range(9): t.forme([(-4, 118 + k * 10), (260, 118 + k * 10), (260, 128 + k * 10), (-4, 128 + k * 10)], (120 + k % 3 * 8, 74 + k % 3 * 5, 50), contour=(70, 40, 34), ep=.7)
    for (x0, x1) in ((8, 76), (94, 162), (180, 248)):                                                        # la fenêtre de papier, la pluie derrière
        t.forme([(x0, 14), (x1, 14), (x1, 106), (x0, 106)], (176, 176, 176), contour=(64, 36, 36), ep=2.4); t.forme([(x0 + 2, 16), (x1 - 2, 16), (x1 - 2, 104), (x0 + 2, 104)], (214, 204, 184), contour=None)
        for u in (.33, .66): t.trait([(x0 + (x1 - x0) * u, 14), (x0 + (x1 - x0) * u, 106)], (92, 56, 46), 1.3)
        for v in (44, 74): t.trait([(x0, v), (x1, v)], (92, 56, 46), 1.3)
        for _ in range(7):
            x, y = rnd.uniform(x0 + 6, x1 - 6), rnd.uniform(20, 90); t.forme(meche(x, y, x + rnd.uniform(-9, 9), y + 12, 3, rnd.uniform(-3, 3)), (150, 160, 140), contour=None, opacite=.5)
    b = ellipse_pts(214, 132, 9, 12, 24); t.lueur(b, (170, 96, 40), 40, 1.1); sc.marquer_lueur(t.forme(b, (255, 222, 146), contour=(150, 60, 40), ep=1))
    for k in range(-2, 3): t.trait([(214 + k * 3.6, 121), (214 + k * 4.4, 132), (214 + k * 3.6, 143)], (236, 160, 84), .7)
    t.trait([(207, 120), (221, 120)], (150, 40, 44), 2); t.trait([(207, 144), (221, 144)], (150, 40, 44), 2)
    # huit rubans rangés, et le neuvième, sur un poignet
    def ruban(P, w):
        t.trait(P, (70, 52, 62), w + 1.6); t.trait(P, (226, 178, 84), w + .4); t.trait(P, (250, 248, 240), w - 1.6)
    for k in range(8): ruban(lisse_ouvert([(14 + k * 9.5, 188 - k % 2 * 3), (20 + k * 9.5, 172), (17 + k * 9.5, 158), (24 + k * 9.5, 148 - k % 3 * 2)], 8), 5.4)
    capsule(t, (264, 192), (176, 176), 13, (44, 58, 108), (22, 26, 52), 1.2); t.forme([(182, 160), (170, 162), (168, 190), (180, 194)], (226, 226, 236), contour=(60, 60, 90), ep=1)
    capsule(t, (170, 176), (140, 172), 9.4, (246, 212, 186), (120, 72, 66), 1.1)
    for k in range(4): capsule(t, (138, 166 + k * 4.4), (120 - (k in (1, 2)) * 3, 165 + k * 4.8), 2.7, (246, 212, 186), (120, 72, 66), .8)
    t.trait([(158, 162), (155, 176), (158, 187)], (70, 52, 62), 9); t.trait([(158, 163), (155, 176), (158, 186)], (226, 178, 84), 7.4); t.trait([(158, 163), (155, 176), (158, 186)], (250, 248, 240), 4.6)
    ruban(lisse_ouvert([(156, 164), (148, 150), (152, 136), (146, 126)], 8), 5.6); ruban(lisse_ouvert([(158, 164), (166, 150), (176, 146), (182, 134)], 8), 5.6)
    for (a, b_) in (((74, -24), (122, 104)), ((252, -24), (205, 104))):                                      # les manches de sa veste
        capsule(t, a, b_, 17, (52, 62, 60), (22, 26, 30), 1.4); capsule(t, (b_[0] - (b_[0] - a[0]) * .05, b_[1] - 5), b_, 14.5, (92, 128, 104), (30, 44, 40), 1)
    for (a, b_, w) in (((123, 106), (143, 130), 5), ((204, 106), (184, 130), 5)):                             # les mains du couturier, ses deux bagues
        capsule(t, a, b_, w + 3, (232, 200, 178), (110, 70, 66), 1.1)
    for (x, y, s) in ((143, 128, 1), (184, 128, -1)):
        for k in range(3): capsule(t, (x + s * (k * 3 - 3), y), (x + s * (k * 3 + 1), y + 11), 2.5, (232, 200, 178), (110, 70, 66), .8)
    for (x, y) in ((139, 124), (188, 124)): t.trait([(x - 4, y + 2), (x + 4, y - 2)], (206, 212, 228), 1.8)
    vignette(t, .35)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def bambou_lanternes():
    """La nuit des lanternes : la sienne monte la première (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(484)
    degrade(sc, (16, 20, 56), (92, 74, 122))
    for _ in range(110):
        x, y = rnd.uniform(0, 256), rnd.uniform(0, 120); r = rnd.choice((.35, .5, .8)); t.forme(ellipse_pts(x, y, r, r, 7), (236, 236, 255), contour=None, opacite=rnd.uniform(.5, 1))
    crete(t, 140, 40, (52, 52, 98), 21); crete(t, 156, 30, (38, 42, 80), 25); nappe_brume(t, 142, 34, (196, 190, 224), .8, 1)
    pagode_dessin(t, 214, 146, .8, 5, (92, 36, 62), (30, 40, 78))
    L = sorted((rnd.uniform(1.4, 7.5), rnd.uniform(6, 250), 0) for _ in range(64))
    for r, x, _ in L:
        y = 150 - (r ** .5) * 22 - rnd.uniform(-34, 74)
        if abs(x - 128) < 30 and 34 < y < 104: continue
        lanterne_volante(sc, x, max(5, y), r)
    lanterne_volante(sc, 128, 70, 25, "Xavier")
    # sur le belvédère, neuf dos
    t.forme(lisse_ouvert([(-6, 184), (60, 176), (128, 173), (196, 176), (262, 184)], 8) + [(262, 200), (-6, 200)], (24, 24, 48), contour=(14, 14, 32), ep=1)
    C = ((52, 66, 130), (214, 118, 52), (58, 48, 78), (222, 130, 170), (196, 198, 214), (96, 66, 46), (66, 50, 98), (112, 126, 112), (150, 44, 86))
    for k, h in enumerate((24, 21, 23, 20, 24, 26, 26, 26, 22)):
        x = 66 + k * 15.5; y = 178 + abs(k - 4) * .5
        t.forme([(x - 5.4, y + 2), (x - 5, y - h * .56), (x - 2.4, y - h * .7), (x + 2.4, y - h * .7), (x + 5, y - h * .56), (x + 5.4, y + 2)], (30, 30, 58), contour=(196, 132, 92), ep=.6)
        t.forme(ellipse_pts(x, y - h * .84, 3.7, 4.2, 16), C[k], contour=(24, 18, 40), ep=.6); t.trait([(x - 2.6, y - h * .84 - 2.6), (x + .5, y - h * .84 - 3.6)], tuple(min(255, v + 70) for v in C[k]), .9)
        if k in (3, 2, 8): t.forme([(x - 3.6, y - h * .84), (x - 4.2, y - h * .3), (x + 4.2, y - h * .3), (x + 3.6, y - h * .84)], C[k], contour=(24, 18, 40), ep=.5)
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("bambou_vue", bambou_vue, "Chapitre 4, monde 5 : les Monts des Bambous (PROPOSITION)"),
    ("bambou_voix", bambou_voix, "Chapitre 4, monde 5 : la brume prend une voix (PROPOSITION)"),
    ("bambou_rubans", bambou_rubans, "Chapitre 4, monde 5 : les rubans d'Elior (PROPOSITION)"),
    ("bambou_lanternes", bambou_lanternes, "Chapitre 4, monde 5 : la nuit des lanternes (PROPOSITION)"),
]


def alpage(t, y0, amp, c, graine):
    """Un pré en pente, avec ses touffes d'herbe et ses fleurs."""
    P = crete(t, y0, amp, c, graine); r = random.Random(graine + 7)
    for _ in range(46):
        x, y = r.choice(P); y += r.uniform(5, 60)
        if y > H: continue
        t.trait([(x, y), (x + r.uniform(-1.5, 1.5), y - r.uniform(2, 4))], tuple(int(v * .8) for v in c), .8)
        if r.random() < .5: t.forme(ellipse_pts(x + 3, y - 2, 1, 1, 7), r.choice(((255, 255, 255), (255, 214, 90), (240, 130, 180), (130, 150, 240))), contour=None)


def orgues_dessin(t, x0, x1, base, haut, rnd, c=(112, 104, 158), contour=(44, 36, 76)):
    """Une falaise de tuyaux de pierre."""
    x = x0
    while x < x1:
        w = rnd.uniform(5, 9); h = haut * rnd.uniform(.66, 1.08); y = base - h
        t.forme([(x, base), (x, y), (x + w, y), (x + w, base)], c, contour=contour, ep=.8)
        t.forme([(x + w * .1, base), (x + w * .1, y + 1), (x + w * .34, y + 1), (x + w * .34, base)], tuple(min(255, v + 46) for v in c), contour=None, opacite=.8)
        t.forme([(x + w * .72, base), (x + w * .72, y + 1), (x + w * .98, y + 1), (x + w * .98, base)], tuple(int(v * .66) for v in c), contour=None, opacite=.8)
        t.forme(ellipse_pts(x + w / 2, y, w / 2, 1.8, 14), tuple(int(v * .4) for v in c), contour=contour, ep=.6)
        m = y + h * .3; t.forme([(x + w * .24, m), (x + w * .76, m), (x + w * .66, m + 6), (x + w * .34, m + 6)], tuple(int(v * .3) for v in c), contour=None)
        x += w


def corne_dessin(t, x, y, r, a=0.0):
    """Une grande corne de cuivre, vue de trois quarts."""
    ca, sa = math.cos(a), math.sin(a); f = lambda u, v: (x + r * (u * ca - v * sa), y + r * (u * sa + v * ca))                      # noqa: E731
    P = [f(u, v) for u, v in lisse_ouvert([(3.4, 1.0), (2.2, .55), (1.1, .5), (.1, .98)], 8)] + [f(u, v) for u, v in lisse_ouvert([(.1, -.98), (1.1, -.36), (2.2, -.1), (3.4, .62)], 8)]
    t.forme(P, (206, 140, 62), contour=(92, 50, 26), ep=max(.7, r * .06)); t.trait([f(u, v) for u, v in lisse_ouvert([(.3, -.7), (1.1, -.2), (2.2, .05), (3.3, .7)], 8)], (250, 212, 130), max(.7, r * .1))
    for k, c in ((1, (244, 196, 104)), (.86, (196, 126, 54)), (.66, (120, 66, 40)), (.42, (54, 26, 36))): t.forme([f(.62 * k * math.cos(q), k * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 30)], c, contour=(92, 50, 26) if k == 1 else None, ep=max(.6, r * .05))


def echo_vue():
    """Chapitre 4, monde 6 : le Vallon des Échos, dans une aube qui n'avance pas (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(491)
    degrade(sc, (112, 130, 214), (255, 200, 190))
    for k in range(5): t.lueur(ellipse_pts(150, 92, 60 - k * 8, 22, 30), (60, 30, 30), 22, .5)
    for (y, a, c, g) in ((100, 60, (150, 138, 196), 31), (118, 48, (122, 120, 186), 37)): crete(t, y, a, c, g); nappe_brume(t, y - 6, 20, (255, 214, 214), .7, g)
    orgues_dessin(t, -4, 74, 150, 118, rnd); orgues_dessin(t, 190, 262, 150, 96, rnd, (126, 112, 166))
    corne_dessin(t, 60, 46, 11, math.pi + .1); corne_dessin(t, 200, 66, 9, .1)
    alpage(t, 150, 20, (96, 160, 86), 41)
    for (x, y, k) in ((116, 138, .8), (132, 142, .95), (150, 137, .8), (100, 146, 1)):                     # le village
        t.forme([(x - 7 * k, y), (x - 7 * k, y - 7 * k), (x + 7 * k, y - 7 * k), (x + 7 * k, y)], (150, 104, 66), contour=(60, 36, 36), ep=.6)
        t.forme([(x - 10 * k, y - 6 * k), (x, y - 15 * k), (x + 10 * k, y - 6 * k)], (134, 92, 170), contour=(54, 32, 76), ep=.7); t.forme([(x - 3 * k, y - 2.4 * k), (x - 3 * k, y - 5 * k), (x - .6 * k, y - 5 * k), (x - .6 * k, y - 2.4 * k)], (255, 220, 130), contour=None)
    for k in range(6):                                                                                       # le « bon… jour » qui revient
        q = np.linspace(-.7, .7, 14); r = 20 + k * 17
        t.trait([(74 + r * math.cos(v) * 1.1, 160 - 18 - r * .55 + r * math.sin(v) * .62) for v in q], (255, 246, 214), 1.5 - k * .16)
    alpage(t, 178, 14, (70, 134, 74), 45)
    C = ((70, 90, 170), (230, 130, 60), (236, 140, 180), (40, 40, 60), (206, 206, 220), (60, 130, 80), (150, 40, 70), (90, 60, 40), (90, 60, 130))
    for k in range(9):
        x, y = 34 + k * 8.6, 184 - k % 3 * 2.4; h = 17 if k != 1 else 16
        t.forme([(x - 2.6, y), (x - 2.1, y - h * .62), (x + 2.1, y - h * .62), (x + 2.6, y)], (30, 34, 62), contour=(16, 16, 32), ep=.5); t.forme(ellipse_pts(x, y - h * .78, 2.3, 2.6, 12), C[k], contour=(16, 16, 32), ep=.5)
        if k == 1: t.trait([(x + 1.6, y - h * .55), (x + 3.6, y - h * .78)], (240, 206, 180), 1.2)
    vignette(t, .28)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def echo_petite():
    """Écho dit son premier mot à elle (PROPOSITION). On ne la voit que dans l'air qui tremble."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(492)
    degrade(sc, (22, 18, 52), (96, 62, 124))
    for k in range(13):                                                                                      # l'intérieur de la coquille
        a = k * math.pi / 12; t.forme([(128, 214), (128 + 260 * math.cos(math.pi + a - .06), 214 + 240 * math.sin(math.pi + a - .06)), (128 + 260 * math.cos(math.pi + a + .06), 214 + 240 * math.sin(math.pi + a + .06))], (150, 110, 170), contour=None, opacite=.26)
    # le Vacarme, qui recule dans le noir
    t.forme(ellipse_pts(214, 84, 62, 66, 40), (36, 22, 44), contour=(20, 10, 28), ep=1)
    for (x, y, r) in ((196, 70, 21), (232, 100, 17), (226, 46, 13), (190, 112, 12)):
        t.forme(ellipse_pts(x, y, r, r, 30), (150, 100, 52), contour=(50, 26, 30), ep=1); t.forme(ellipse_pts(x, y, r * .78, r * .78, 30), (52, 20, 60), contour=None); t.forme(ellipse_pts(x, y, r * .4, r * .4, 24), (120, 50, 170), contour=None)
    # des ondes dorées, et au milieu, une petite silhouette qu'elles dessinent
    for k in range(9):
        r = 26 + k * 15; q = np.linspace(-1.15, 1.15, 40); t.trait([(74 + r * math.cos(v), 118 + r * math.sin(v)) for v in q], (255, 224, 140) if k % 2 else (255, 250, 220), 2.4 - k * .2)
    clair, or_ = (255, 246, 208), (255, 214, 126)
    for k in range(6):                                                                                       # ses cheveux, faits d'air
        P = lisse_ouvert([(70 - k * 1.2, 92 + k * 2), (54 - k * 3, 98 + k * 5), (46 - k * 2.4, 114 + k * 7), (30 - k * 2, 122 + k * 9)], 8)
        t.trait(P, (190, 130, 90), 5.4 - k * .4); t.trait(P, or_ if k % 2 else clair, 4 - k * .4)
    robe = lisse_ouvert([(68, 126), (62, 146), (50, 172), (40, 194)], 8) + lisse_ouvert([(112, 194), (100, 172), (90, 146), (84, 126)], 8)
    t.lueur(robe, (150, 110, 50), 24, 1); sc.marquer_lueur(t.forme(robe, or_, contour=(255, 252, 232), ep=1.3, opacite=.8))
    for k in range(4): t.trait(lisse_ouvert([(72 + k * 3, 142), (62 + k * 9, 168), (52 + k * 15, 192)], 8), clair, 1)
    capsule(t, (71, 132), (56, 152), 3.6, clair, (190, 130, 90), .8); capsule(t, (82, 131), (106, 122), 3.6, clair, (190, 130, 90), .8)
    tete = ellipse_pts(77, 106, 16.5, 17.5, 40); t.lueur(tete, (150, 110, 50), 16, .9); sc.marquer_lueur(t.forme(tete, clair, contour=(190, 130, 90), ep=1))
    t.forme(lisse_ouvert([(60, 108), (62, 92), (76, 86), (92, 92), (94, 106)], 8) + lisse_ouvert([(94, 106), (86, 98), (74, 102), (66, 99), (60, 108)], 8), or_, contour=(190, 130, 90), ep=.9)
    for x in (72.5, 86): t.forme(ellipse_pts(x, 108, 2.3, 3.4, 16), (116, 62, 46), contour=None); t.forme(ellipse_pts(x + .8, 106.8, .8, 1.1, 8), (255, 255, 255), contour=None)
    t.trait([(69, 102.6), (75.4, 104.4)], (150, 92, 56), 1.2); t.trait([(89.6, 102.4), (83.4, 104.4)], (150, 92, 56), 1.2)
    t.forme(ellipse_pts(80, 116.6, 3.2, 2.7, 16), (170, 70, 62), contour=(116, 50, 46), ep=.6)
    vignette(t, .45)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def echo_matin():
    """La première note du matin, et cette fois, elle finit (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(493)
    degrade(sc, (92, 164, 236), (255, 232, 176))
    t.lueur(ellipse_pts(116, 76, 34, 34, 30), (120, 90, 40), 46, 1.2)
    for k in range(22):
        a = math.pi + k * math.pi / 21; t.forme([(128, 96), (128 + 240 * math.cos(a - .035), 96 + 240 * math.sin(a - .035)), (128 + 240 * math.cos(a + .035), 96 + 240 * math.sin(a + .035))], (255, 250, 214), contour=None, opacite=.3)
    s = ellipse_pts(116, 76, 21, 21, 40); sc.marquer_lueur(t.forme(s, (255, 250, 214), contour=(255, 226, 130), ep=1.4))
    crete(t, 118, 44, (132, 156, 206), 51); crete(t, 130, 34, (104, 150, 166), 55)
    orgues_dessin(t, -4, 60, 158, 122, rnd, (146, 128, 176)); orgues_dessin(t, 204, 262, 158, 108, rnd, (152, 132, 178))
    for (x, y, r, a) in ((50, 48, 12, math.pi + .1), (206, 56, 11, .1), (40, 96, 9, math.pi - .1), (216, 100, 9, -.05)): corne_dessin(t, x, y, r, a)
    # la note traverse la vallée
    B = [(64 + k * 2.2, 74 + 13 * math.sin(k * .11) - k * .16) for k in range(60)]
    for d in range(5): t.trait([(x, y + d * 4.4) for x, y in B], (255, 255, 246), .9)
    for (k, d) in ((6, 3), (14, 1), (22, 2.5), (30, .5), (38, 2), (46, 0), (54, 1.5)):
        x, y = B[k][0], B[k][1] + d * 4.4; b = ellipse_pts(x, y, 3, 2.3, 14); t.lueur(b, (160, 110, 40), 7, 1); sc.marquer_lueur(t.forme(b, (255, 214, 96), contour=(170, 100, 40), ep=.6)); t.trait([(x + 2.7, y), (x + 2.7, y - 12)], (170, 100, 40), 1)
    alpage(t, 158, 18, (122, 190, 92), 61)
    for (x, y, k) in ((110, 152, 1), (130, 156, 1.15), (152, 151, 1), (92, 158, 1.1), (170, 157, 1.05)):
        t.forme([(x - 7 * k, y), (x - 7 * k, y - 7 * k), (x + 7 * k, y - 7 * k), (x + 7 * k, y)], (190, 136, 84), contour=(80, 48, 40), ep=.6); t.forme([(x - 10 * k, y - 6 * k), (x, y - 15 * k), (x + 10 * k, y - 6 * k)], (166, 116, 200), contour=(70, 42, 92), ep=.7)
        t.forme([(x - 1.6 * k, y), (x - 1.6 * k, y - 4.6 * k), (x + 1.6 * k, y - 4.6 * k), (x + 1.6 * k, y)], (110, 66, 46), contour=None)
    for _ in range(26):                                                                                      # tout le village est dehors
        x, y = rnd.uniform(74, 190), rnd.uniform(163, 176); c = rnd.choice(((200, 80, 70), (80, 110, 190), (230, 180, 70), (90, 150, 90), (170, 100, 170)))
        t.forme([(x - 1.7, y), (x - 1.3, y - 5), (x + 1.3, y - 5), (x + 1.7, y)], c, contour=(50, 34, 44), ep=.35); t.forme(ellipse_pts(x, y - 6.4, 1.5, 1.6, 10), (240, 206, 180), contour=(50, 34, 44), ep=.35)
        if rnd.random() < .5: t.trait([(x - 1.4, y - 4.4), (x - 2.8, y - 7.6)], c, .8); t.trait([(x + 1.4, y - 4.4), (x + 2.8, y - 7.6)], c, .8)
    alpage(t, 186, 8, (90, 160, 78), 65)
    vignette(t, .2)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("echo_vue", echo_vue, "Chapitre 4, monde 6 : le Vallon des Échos (PROPOSITION)"),
    ("echo_petite", echo_petite, "Chapitre 4, monde 6 : le premier mot d'Écho (PROPOSITION)"),
    ("echo_matin", echo_matin, "Chapitre 4, monde 6 : la première note du matin (PROPOSITION)"),
]


def palais_rose(sc, x, y, k, lum):
    """Le palais de la reine Églantine : marbre rose, toits bleus."""
    t = sc.t; M_, O_ = (238, 178, 172) if lum else (196, 140, 156), (92, 40, 62)
    def tour(tx, w, h, fl=True):
        X = x + tx * k; t.forme([(X - w * k, y), (X - w * k, y - h * k), (X + w * k, y - h * k), (X + w * k, y)], M_, contour=O_, ep=.7 * k)
        t.forme([(X + w * .35 * k, y), (X + w * .35 * k, y - h * k), (X + w * k, y - h * k), (X + w * k, y)], tuple(int(v * .82) for v in M_), contour=None)
        t.forme([(X - w * 1.3 * k, y - h * k), (X, y - (h + w * 3.4) * k), (X + w * 1.3 * k, y - h * k)], (92, 110, 176), contour=(40, 40, 86), ep=.7 * k)
        t.forme([(X, y - (h + w * 3.4) * k), (X + w * 1.3 * k, y - h * k), (X + w * .3 * k, y - h * k)], (68, 82, 144), contour=None)
        for j in range(int(h // 15)):
            f = [(X - 1.7 * k, y - (h - 7 - j * 14) * k), (X - 1.7 * k, y - (h - 2 - j * 14) * k), (X + 1.7 * k, y - (h - 2 - j * 14) * k), (X + 1.7 * k, y - (h - 7 - j * 14) * k)]
            m = t.forme(f, (255, 226, 140) if lum else (72, 40, 84), contour=O_, ep=.35 * k)
            if lum: sc.marquer_lueur(m)
        if fl: t.trait([(X, y - (h + w * 3.4) * k), (X, y - (h + w * 3.4 + 8) * k)], (230, 190, 90), .8 * k); t.forme([(X, y - (h + w * 3.4 + 8) * k), (X + 7 * k, y - (h + w * 3.4 + 6) * k), (X, y - (h + w * 3.4 + 3.4) * k)], (214, 60, 90), contour=None)
    tour(-34, 6, 46); tour(34, 6, 46); tour(-20, 7, 64); tour(21, 7, 60); tour(0, 9, 84)
    t.forme([(x - 42 * k, y), (x - 42 * k, y - 26 * k), (x + 42 * k, y - 26 * k), (x + 42 * k, y)], M_, contour=O_, ep=.8 * k)
    for u in range(-40, 42, 8): t.forme([(x + u * k, y - 26 * k), (x + u * k, y - 30 * k), (x + (u + 4) * k, y - 30 * k), (x + (u + 4) * k, y - 26 * k)], M_, contour=O_, ep=.5 * k)
    t.forme(lisse_ouvert([(x - 7 * k, y), (x - 7 * k, y - 11 * k), (x, y - 17 * k), (x + 7 * k, y - 11 * k), (x + 7 * k, y)], 8), (92, 56, 60), contour=O_, ep=.7 * k)
    for u in (-30, -18, 18, 30):
        m = t.forme(lisse_ouvert([(x + (u - 2.4) * k, y - 9 * k), (x + (u - 2.4) * k, y - 17 * k), (x + u * k, y - 20 * k), (x + (u + 2.4) * k, y - 17 * k), (x + (u + 2.4) * k, y - 9 * k)], 6), (255, 226, 140) if lum else (72, 40, 84), contour=O_, ep=.45 * k)
        if lum: sc.marquer_lueur(m)


def rose_dessin(t, x, y, r, c=(210, 48, 76)):
    clair, sombre = tuple(min(255, v + 60) for v in c), tuple(int(v * .5) for v in c)
    t.forme(ellipse_pts(x, y, r, r * .92, 22), c, contour=sombre, ep=max(.5, r * .1))
    for k in range(5):
        a = k * 1.257 + .4; t.trait([(x + r * .82 * math.cos(a + u * .3) * (1 - u * .1), y + r * .74 * math.sin(a + u * .3) * (1 - u * .1)) for u in range(4)], clair if k % 2 else sombre, max(.5, r * .13))
    t.trait([(x + r * .42 * math.cos(u * .8) * (1 - u * .1), y + r * .38 * math.sin(u * .8) * (1 - u * .1)) for u in range(9)], sombre, max(.5, r * .12)); t.forme(ellipse_pts(x, y, r * .16, r * .15, 8), clair, contour=None)


def ronce_dessin(t, P, w, rnd, c=(64, 104, 66), fleurs=.5, rouge=(210, 48, 76)):
    """Une longue ronce, ses épines, ses feuilles et ses roses."""
    Q = lisse_ouvert(P, 10); s, l = tuple(int(v * .45) for v in c), tuple(min(255, int(v * 1.5)) for v in c)
    t.trait(Q, s, w + 1.4); t.trait(Q, c, w); t.trait([(x - w * .2, y - w * .24) for x, y in Q], l, max(.5, w * .24))
    for i in range(3, len(Q) - 3, max(3, int(9 - w))):
        (x, y), (a, b) = Q[i], Q[i + 1]; n = math.hypot(a - x, b - y) or 1; u, v = -(b - y) / n, (a - x) / n; q = rnd.choice((-1, 1))
        t.forme([(x - (a - x) / n * w * .4, y - (b - y) / n * w * .4), (x + u * q * w * 1.5, y + v * q * w * 1.5), (x + (a - x) / n * w * .4, y + (b - y) / n * w * .4)], (236, 222, 186), contour=s, ep=.4)
    for i in range(5, len(Q) - 4, 11):
        x, y = Q[i]; q = rnd.choice((-1, 1))
        t.forme(meche(x, y, x + q * w * 2.6, y - w * 1.6, w * .9, q * 1.6), l, contour=s, ep=.4)
        if rnd.random() < fleurs: rose_dessin(t, x + rnd.uniform(-w, w), y + rnd.uniform(-w, w), w * rnd.uniform(1, 1.5), rouge)


def ronce_vue():
    """Chapitre 4, monde 7 : le palais sous les ronces (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(501)
    degrade(sc, (118, 84, 156), (246, 186, 176)); t.lueur(ellipse_pts(186, 54, 20, 20, 24), (110, 70, 50), 36, 1); t.forme(ellipse_pts(186, 54, 13, 13, 30), (255, 228, 190), contour=None)
    crete(t, 126, 34, (150, 108, 160), 71); crete(t, 140, 24, (118, 82, 132), 75)
    palais_rose(sc, 128, 150, 1.05, False)
    for k in range(9): ronce_dessin(t, [(30 + k * 25 + rnd.uniform(-9, 9), 196), (46 + k * 21 + rnd.uniform(-16, 16), 150), (60 + k * 17 + rnd.uniform(-18, 18), 116 - rnd.uniform(0, 30)), (84 + k * 11 + rnd.uniform(-22, 22), 84 - rnd.uniform(0, 34))], rnd.uniform(2.2, 3.8), rnd, (70, 88, 82), .45, (190, 50, 92))
    for (P, w) in (([(-8, 190), (24, 120), (4, 64), (38, 8)], 7), ([(264, 186), (228, 130), (250, 76), (220, 14)], 7.4), ([(-6, 174), (60, 170), (120, 186), (190, 172), (262, 182)], 6.6), ([(-6, 196), (70, 186), (150, 194), (262, 192)], 7)): ronce_dessin(t, P, w, rnd, (52, 92, 58), .7)
    for _ in range(26): x, y = rnd.uniform(0, 256), rnd.uniform(10, 180); t.forme(ellipse_pts(x, y, 1.7, 1, 8), (255, 176, 196), contour=None, opacite=.9)
    vignette(t, .35)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def reine_eglantine(t, yeux_ouverts=False):
    """La reine, couchée ; de profil, les poings serrés."""
    t.forme([(26, 196), (26, 146), (232, 146), (232, 196)], (122, 70, 60), contour=(58, 28, 34), ep=1.4)
    t.forme(lisse_ouvert([(30, 150), (34, 128), (70, 124), (94, 134), (98, 150)], 8), (250, 240, 230), contour=(150, 116, 120), ep=1)
    t.forme(lisse_ouvert([(84, 152), (104, 128), (150, 118), (206, 130), (228, 152)], 10) + [(228, 176), (84, 176)], (150, 92, 176), contour=(70, 36, 92), ep=1.2)
    for k in range(6): t.trait(lisse_ouvert([(108 + k * 19, 130 - (k in (1, 2)) * 5), (104 + k * 20, 152), (110 + k * 19, 175)], 6), (116, 64, 142), 1)
    H1 = (226, 146, 84)
    for k in range(7): t.trait(lisse_ouvert([(70 - k, 112 + k * 2), (50 - k * 3, 118 + k * 4), (38 - k * 3, 134 + k * 4), (30 - k * 2, 150 + k * 5)], 8), H1 if k % 2 else (200, 116, 64), 5)
    t.forme(ellipse_pts(74, 122, 17, 15.5, 36), (250, 218, 198), contour=(130, 76, 72), ep=1)
    t.forme(lisse_ouvert([(56, 124), (56, 108), (72, 102), (88, 108), (92, 116)], 8) + lisse_ouvert([(92, 116), (80, 112), (68, 112), (62, 118), (56, 124)], 8), H1, contour=(130, 66, 44), ep=1)
    for x in (71, 83): t.trait(lisse_ouvert([(x - 4, 122), (x, 124.6), (x + 4, 122)], 6), (96, 50, 54), 1.4)
    for x in (71, 83): t.trait([(x - 3.6, 116.6), (x + 3.4, 117.6 - (x > 75))], (170, 96, 60), 1)
    t.trait([(76, 131.4), (81, 131)], (180, 84, 90), 1.3)
    for (x, y) in ((66, 128), (87, 127)): t.forme(ellipse_pts(x, y, 2.6, 1.5, 10), (246, 170, 164), contour=None, opacite=.8)
    c = [(60, 106), (57, 94), (65, 100), (71, 89), (77, 99), (86, 92), (86, 105)]; t.forme(c, (244, 200, 92), contour=(130, 84, 30), ep=1)
    for (x, y) in ((57, 94), (71, 89), (86, 92)): t.forme(ellipse_pts(x, y, 1.7, 1.7, 10), (214, 60, 90), contour=(110, 24, 44), ep=.4)
    capsule(t, (106, 146), (126, 134), 5, (250, 218, 198), (130, 76, 72), .9)
    for (x, y) in ((130, 131), (142, 134)):
        t.forme(ellipse_pts(x, y, 6.4, 5.8, 18), (250, 218, 198), contour=(130, 76, 72), ep=1)
        for k in range(3): t.trait([(x - 3 + k * 3, y - 4.4), (x - 2.6 + k * 3, y + .6)], (190, 130, 120), .7)


def ronce_reine():
    """La reine Églantine, dans la cage qu'elle a fait pousser elle-même (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(502)
    degrade(sc, (24, 12, 40), (86, 44, 92))
    for x in (40, 128, 216): t.forme(lisse_ouvert([(x - 22, 128), (x - 22, 46), (x, 20), (x + 22, 46), (x + 22, 128)], 8), (40, 22, 58), contour=(92, 56, 104), ep=1.2)
    e = [(128, 34), (139, 50), (136, 72), (129, 82), (120, 70), (118, 50)]; t.lueur(ellipse_pts(128, 58, 20, 26, 24), (110, 40, 170), 30, 1.3)
    sc.marquer_lueur(t.forme(e, (206, 140, 255), contour=(110, 40, 170), ep=1.2)); t.forme([(128, 34), (129, 58), (118, 50)], (244, 220, 255), contour=None); t.trait([(118, 50), (129, 58), (139, 50)], (140, 70, 200), .8); t.trait([(129, 58), (129, 82)], (140, 70, 200), .8)
    reine_eglantine(t)
    for k in range(6):
        x = 8 + k * 48; h = 24 + 26 * abs(k - 2.5) / 2.5
        ronce_dessin(t, [(x, 200), (x + rnd.uniform(-9, 9), 150), (x + (128 - x) * .3 + rnd.uniform(-8, 8), 86), (128 + (x - 128) * .3, h * .5 + 4)], 4.6 if k not in (1, 2) else 3.6, rnd, (58, 76, 74), .5, (150, 60, 170))
    ronce_dessin(t, [(-6, 170), (60, 184), (140, 176), (262, 188)], 5.6, rnd, (52, 70, 66), .8, (150, 60, 170))
    vignette(t, .5)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=2)


def ronce_reveil():
    """Midi moins quatre : le palais ouvre toutes ses fenêtres (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(503)
    degrade(sc, (96, 172, 236), (252, 236, 208)); t.lueur(ellipse_pts(46, 40, 24, 24, 24), (120, 90, 40), 40, 1); sc.marquer_lueur(t.forme(ellipse_pts(46, 40, 15, 15, 30), (255, 250, 214), contour=None))
    for (x, y, r) in ((200, 34, 12), (216, 38, 9), (186, 39, 8), (92, 24, 7), (102, 27, 9)): t.forme(ellipse_pts(x, y, r * 1.6, r * .7, 20), (255, 255, 255), contour=None, opacite=.85)
    crete(t, 128, 34, (150, 190, 200), 71); crete(t, 144, 22, (122, 178, 140), 75)
    palais_rose(sc, 132, 158, 1.2, True)
    for (x0, x1) in ((84, 98), (166, 180)): ronce_dessin(t, [(x0, 160), ((x0 + x1) / 2, 138), (x1, 126)], 1.8, rnd, (84, 142, 76), .8, (232, 84, 116))
    t.forme(lisse_ouvert([(-6, 166), (70, 156), (128, 158), (190, 155), (262, 168)], 8) + [(262, 200), (-6, 200)], (120, 186, 92), contour=None); t.forme(lisse_ouvert([(116, 158), (104, 176), (84, 200)], 8) + lisse_ouvert([(172, 200), (156, 176), (142, 158)], 8), (240, 222, 186), contour=(190, 160, 130), ep=.8)
    for k in range(15):                                                                                      # les rosiers taillés, le long de l'allée
        s = -1 if k % 2 else 1; u = k // 2 / 7.5; x, y = 128 + s * (24 + u * 66), 166 + u * 26; r = 4 + u * 6
        t.forme(ellipse_pts(x, y - r, r * 1.25, r, 20), (74, 146, 76), contour=(34, 82, 50), ep=.7)
        for q in range(4): rose_dessin(t, x + rnd.uniform(-r, r) * .9, y - r + rnd.uniform(-r, r) * .6, r * .3, rnd.choice(((226, 60, 90), (250, 170, 190), (250, 214, 100))))
    for _ in range(34):
        x, y = rnd.uniform(70, 194), rnd.uniform(160, 192); k = .7 + (y - 160) / 40; c = rnd.choice(((200, 80, 96), (90, 110, 190), (236, 190, 90), (150, 100, 180), (240, 236, 226)))
        t.forme([(x - 2.2 * k, y), (x - 1.4 * k, y - 6 * k), (x + 1.4 * k, y - 6 * k), (x + 2.2 * k, y)], c, contour=(56, 34, 50), ep=.4); t.forme(ellipse_pts(x, y - 7.6 * k, 1.6 * k, 1.8 * k, 10), (246, 212, 188), contour=(56, 34, 50), ep=.4)
        if rnd.random() < .5: t.trait([(x - 1.4 * k, y - 5.4 * k), (x - 3.2 * k, y - 9.4 * k)], c, .9 * k); t.trait([(x + 1.4 * k, y - 5.4 * k), (x + 3.2 * k, y - 9.4 * k)], c, .9 * k)      # ils s'étirent
    for _ in range(50): x, y = rnd.uniform(0, 256), rnd.uniform(4, 170); t.forme(ellipse_pts(x, y, 2, 1.1, 8), rnd.choice(((255, 160, 184), (255, 210, 220), (240, 90, 120))), contour=None, opacite=.95)
    vignette(t, .18)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("ronce_vue", ronce_vue, "Chapitre 4, monde 7 : le Royaume des Ronces (PROPOSITION)"),
    ("ronce_reine", ronce_reine, "Chapitre 4, monde 7 : la reine Églantine (PROPOSITION)"),
    ("ronce_reveil", ronce_reveil, "Chapitre 4, monde 7 : midi moins quatre (PROPOSITION)"),
]


def epee_plantee(t, x, y, h, c=(150, 156, 180), inc=0.0, garde=(196, 158, 84), fil=True, etat=0):
    """Une épée plantée en terre : (x, y) est le pied, h la hauteur ; etat : 1 rouillée, 2 brisée."""
    if etat == 1: c = (158, 92, 60)
    u = (math.sin(inc), -math.cos(inc)); v = (-u[1], u[0]); w = h * .042; q = tuple(int(k * .4) for k in c); cl = tuple(min(255, int(k * 1.45)) for k in c)
    P = lambda a, b: (x + u[0] * a * h + v[0] * b, y + u[1] * a * h + v[1] * b)                                        # noqa: E731
    H1 = .7
    t.forme([P(0, -w * .7), P(H1, -w), P(H1, w), P(0, w * .7)], c, contour=q, ep=max(.4, h * .008))
    if fil: t.forme([P(0, -w * .5), P(H1, -w * .75), P(H1, -w * .1), P(0, 0)], cl, contour=None)
    t.forme([P(H1, -w * 4.2), P(H1 + .035, -w * 4.6), P(H1 + .035, w * 4.6), P(H1, w * 4.2)], garde, contour=q, ep=max(.4, h * .008))
    t.forme([P(H1 + .035, -w * .7), P(.94, -w * .6), P(.94, w * .6), P(H1 + .035, w * .7)], (96, 62, 58), contour=q, ep=max(.4, h * .006))
    t.forme(ellipse_pts(*P(.965, 0), w * 1.15, w * 1.15, 12), garde, contour=q, ep=max(.4, h * .006))


def champ_epees(t, rnd, y0, y1, n, c0, c1, creux=0):
    """Des épées plantées jusqu'à l'horizon : petites et pâles au loin, grandes et nettes devant."""
    L = sorted(rnd.random() ** 1.7 for _ in range(n))
    for u in L:
        x, y = rnd.uniform(-8, 264), y0 + (y1 - y0) * u
        if creux and abs(x - 128) < creux * (.35 + u): continue
        epee_plantee(t, x, y, 7 + 54 * u, tuple(int(a + (b - a) * u) for a, b in zip(c0, c1)), rnd.uniform(-.2, .2), tuple(int(a + (b - a) * u) for a, b in zip(c0, (206, 164, 84))), u > .12, 1 if rnd.random() < .16 else 0)


def lame_vue():
    """Chapitre 4, monde 8 : des milliers d'épées plantées (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(601)
    degrade(sc, (86, 92, 118), (214, 208, 206)); t.lueur(ellipse_pts(172, 82, 22, 16, 24), (120, 104, 80), 40, 1); t.forme(ellipse_pts(172, 80, 9, 9, 24), (250, 244, 226), contour=None)
    for (x, y, l) in ((40, 34, 60), (120, 22, 74), (214, 40, 56), (84, 54, 44), (180, 60, 50)): t.forme(lisse_ouvert([(x - l, y), (x - l * .3, y - 7), (x + l * .4, y - 4), (x + l, y + 1)], 8) + lisse_ouvert([(x + l, y + 1), (x + l * .2, y + 5), (x - l * .5, y + 4), (x - l, y)], 8), (150, 152, 172), contour=None, opacite=.5)
    crete(t, 98, 18, (142, 146, 164), 31); crete(t, 106, 10, (120, 126, 140), 33)
    for k in range(30): u = k / 29; t.forme([(-6, 100 + 100 * u), (262, 100 + 100 * u), (262, 206), (-6, 206)], tuple(int(a + (b - a) * u) for a, b in zip((132, 138, 142), (66, 78, 74))), contour=None)
    for _ in range(260): u = rnd.random(); x, y = rnd.uniform(0, 256), 102 + 92 * u; t.trait([(x, y), (x + 1 + 2.6 * u, y - 1.5 - 5 * u)], rnd.choice(((96, 108, 100), (120, 130, 120), (72, 84, 80))), .4 + .5 * u)
    champ_epees(t, rnd, 102, 176, 150, (150, 154, 170), (150, 158, 186), 22)
    epee_plantee(t, 60, 190, 104, (166, 174, 202), -.12); epee_plantee(t, 206, 194, 126, (166, 174, 202), .1); epee_plantee(t, 158, 186, 58, inc=-.2, etat=1)
    for (x, y, r) in ((74, 186, 3), (82, 190, 2.4), (190, 190, 2.8)):
        t.trait([(x, y + r), (x + 1, y + r + 7)], (70, 104, 66), .9); t.forme(ellipse_pts(x, y, r * 1.3, r, 14), (206, 52, 48), contour=(110, 22, 30), ep=.5); t.forme(ellipse_pts(x, y, r * .35, r * .35, 8), (40, 16, 26), contour=None)
    nappe_brume(t, 104, 14, (214, 212, 216), .28, 4); vignette(t, .4)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def lame_nox():
    """Une ombre a pris la forme de Nox, au milieu des épées (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(602)
    degrade(sc, (20, 16, 40), (104, 78, 128)); t.lueur(ellipse_pts(128, 104, 70, 60, 30), (70, 36, 120), 34, .9)
    for k in range(16): u = k / 15; t.forme([(-6, 128 + 72 * u), (262, 128 + 72 * u), (262, 206), (-6, 206)], tuple(int(a + (b - a) * u) for a, b in zip((74, 62, 98), (28, 26, 44))), contour=None)
    champ_epees(t, rnd, 130, 150, 60, (92, 84, 122), (104, 100, 140), 0)
    for k in range(34):
        x = 128 + rnd.uniform(-58, 58); t.forme(meche(x, 206, 128 + (x - 128) * rnd.uniform(.4, 1.5), rnd.uniform(50, 150), rnd.uniform(6, 14), rnd.uniform(-12, 12)), (14, 6, 26), contour=None, opacite=.6)
    buste(t, "Nox", "sourire", 128, 122)
    t.forme([(0, 0), (256, 0), (256, H), (0, H)], (34, 14, 62), contour=None, opacite=.5)
    for k in range(18):
        x = 128 + rnd.uniform(-74, 74); t.forme(meche(x, 210, x + rnd.uniform(-26, 26), rnd.uniform(128, 172), rnd.uniform(6, 12), rnd.uniform(-9, 9)), (20, 8, 38), contour=None, opacite=.85)
    for (x, y, h, i, e) in ((26, 196, 128, -.1, 0), (232, 198, 142, .12, 0), (62, 200, 84, .14, 1), (196, 202, 78, -.16, 0)): epee_plantee(t, x, y, h, (150, 146, 190), i, (150, 122, 116), etat=e)
    for (x0, y0) in ((22, 130), (238, 120)): sc.marquer_lueur(t.forme([(x0, y0), (x0 + .8, y0 - 22), (x0 + 1.6, y0)], (206, 160, 255), contour=None))
    vignette(t, .55)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def lame_eclats():
    """Les huit éclats se rejoignent, et un escalier monte vers les étoiles (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(603)
    degrade(sc, (20, 22, 66), (240, 160, 132)); etoiles(t, 130, 90, 41)
    crete(t, 158, 12, (116, 84, 120), 35)
    t.lueur(ellipse_pts(128, 52, 40, 36, 30), (140, 96, 44), 40, 1.1)
    for k in range(17):                                                          # l'escalier, de la plaine jusqu'au ciel
        u = (16 - k) / 16; x = 128 + 46 * math.sin(k * .42 + .5) * (.25 + u * .75); y = 74 + 96 * u ** 1.15; w = 7 + 27 * u; h = 1.6 + 4.6 * u
        f = t.forme([(x - w, y), (x - w * .84, y - h * .9), (x + w * .84, y - h * .9), (x + w, y)], (255, 240, 190), contour=(214, 150, 84), ep=.6); sc.marquer_lueur(f)
        t.forme([(x - w, y), (x + w, y), (x + w * .96, y + h * .5), (x - w * .96, y + h * .5)], (226, 162, 96), contour=None)
    for k in range(12): u = k / 11; t.forme([(-6, 162 + 34 * u), (262, 162 + 34 * u), (262, 206), (-6, 206)], tuple(int(a + (b - a) * u) for a, b in zip((112, 112, 96), (52, 74, 58))), contour=None)
    champ_epees(t, rnd, 164, 188, 46, (128, 116, 142), (164, 166, 196), 26)
    for _ in range(150):
        u = rnd.random(); x, y = rnd.uniform(0, 256), 164 + 28 * u; r = .9 + 1.7 * u
        t.forme(ellipse_pts(x, y, r * 1.3, r, 10), rnd.choice(((222, 56, 50), (240, 84, 66), (190, 40, 46))), contour=None)
        if u > .5: t.forme(ellipse_pts(x, y, r * .35, r * .35, 6), (40, 14, 24), contour=None)
    for k in range(16):
        a = k * math.pi / 8 + .12; t.forme([(128, 46), (128 + 120 * math.cos(a - .05), 46 + 120 * math.sin(a - .05)), (128 + 120 * math.cos(a + .05), 46 + 120 * math.sin(a + .05))], (255, 226, 160), contour=None, opacite=.13)
    for k in range(8):                                                           # les huit éclats, presque réunis
        a = k * math.pi / 4 - math.pi / 2; d, dx, dy = 9, math.cos(a), math.sin(a); X, Y = 128 + d * dx, 46 + d * dy
        P = [(X, Y), (X + 9 * dx - 5.6 * dy, Y + 9 * dy + 5.6 * dx), (X + 24 * dx, Y + 24 * dy), (X + 9 * dx + 5.6 * dy, Y + 9 * dy - 5.6 * dx)]
        sc.marquer_lueur(t.forme(P, (255, 238, 184), contour=(180, 112, 44), ep=1)); t.forme([P[0], P[1], P[2]], (246, 194, 100), contour=None); t.trait([P[0], P[2]], (200, 134, 60), .6)
    sc.marquer_lueur(t.forme(ellipse_pts(128, 46, 5, 5, 20), (255, 255, 240), contour=None))
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("lame_vue", lame_vue, "Chapitre 4, monde 8 : le Champ des Lames (PROPOSITION)"),
    ("lame_nox", lame_nox, "Chapitre 4, monde 8 : l'ombre de Nox (PROPOSITION)"),
    ("lame_eclats", lame_eclats, "Chapitre 4, monde 8 : les huit éclats (PROPOSITION)"),
]


def nuages_bande(t, y, amp, c, cl, rnd, pas=22):
    """Une nappe de nuages ronds, éclairés par le haut."""
    for k in range(-1, 256 // pas + 2):
        x, r = k * pas + rnd.uniform(-5, 5), amp * rnd.uniform(.75, 1.25)
        t.forme(ellipse_pts(x, y, r * 1.35, r, 24), cl, contour=None); t.forme(ellipse_pts(x, y + r * .28, r * 1.35, r, 24), c, contour=None)
    t.forme([(-6, y + amp * .3), (262, y + amp * .3), (262, 206), (-6, 206)], c, contour=None)


def etoile_belle(sc, x, y, r, c=(255, 246, 210)):
    t = sc.t; P = []
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2; q = r if k % 2 == 0 else r * .26; P.append((x + q * math.cos(a), y + q * math.sin(a)))
    sc.marquer_lueur(t.forme(P, c, contour=None)); t.forme(ellipse_pts(x, y, r * .3, r * .3, 10), (255, 255, 255), contour=None)


def figure_ciel(sc, x, y, k, pts, traits, c=(255, 226, 150), r=4):
    """Une constellation du jeu (source/constel.c), dessinée dans le ciel."""
    P = [(x + (a - 128) * k, y + (b - 94) * k) for a, b in pts]
    for tr in traits.split(): sc.t.trait([P[ord(tr[0]) - 65], P[ord(tr[1]) - 65]], tuple(int(v * .72) for v in c), .9)
    for (a, b) in P: etoile_belle(sc, a, b, r, c)


FIG_CIEL = dict(
    lanterne=([(128, 40), (92, 68), (164, 68), (92, 120), (164, 120), (128, 150), (128, 94)], "AB AC BC BD CE DE DF EF GB GC GD GE"),
    cerfvolant=([(120, 38), (78, 74), (162, 74), (120, 74), (120, 116), (142, 134), (182, 126), (176, 152)], "AB AC BE CE AD DE EF FG GH HF"),
    cle=([(58, 58), (88, 58), (104, 88), (88, 118), (58, 118), (42, 88), (140, 88), (172, 88), (212, 88), (140, 122), (172, 122), (192, 122)], "AB BC CD DE EF FA CG GH GJ JK KH HI IL LH BD DF FB"),
    livre=([(128, 62), (128, 146), (54, 46), (54, 88), (54, 130), (202, 46), (202, 88), (202, 130), (128, 104)], "AC CD DE EB AF FG GH HB AI IB DI IG DA GA"),
    epee=([(40, 80), (40, 104), (62, 92), (86, 56), (86, 128), (104, 92), (140, 76), (140, 108), (172, 92), (222, 92), (196, 70)], "AB AC BC CD CE DF EF FG FH GI HI GK KJ HJ"))


def forge_loin(sc, x, y, k, feu=1.0):
    """La Forge des Étoiles : une haute cheminée de métal noir sur un îlot de nuages, et le feu dedans."""
    t = sc.t; P = lambda a, b: (x + a * k, y + b * k)                                                    # noqa: E731
    t.lueur(ellipse_pts(x, y - 10 * k, 42 * k, 38 * k, 30), (int(170 * feu), int(84 * feu), int(36 * feu)), 26 * k, 1.1)
    F, B = (44, 34, 62), (16, 10, 28)
    t.forme([P(-30, 20), P(-26, -8), P(26, -8), P(30, 20)], F, contour=B, ep=.8 * k)
    t.forme([P(-34, -8), P(0, -34), P(34, -8)], (64, 48, 84), contour=B, ep=.8 * k)
    t.forme([P(8, -22), P(11, -66), P(21, -66), P(24, -14)], F, contour=B, ep=.8 * k); t.forme([P(9, -66), P(9, -71), P(23, -71), P(23, -66)], (196, 150, 74), contour=B, ep=.7 * k)
    sc.marquer_lueur(t.forme(lisse_ouvert([P(-10, 20), P(-10, 4), P(0, -5), P(10, 4), P(10, 20)], 8), (255, 176, 74), contour=B, ep=.8 * k)); t.forme(lisse_ouvert([P(-6, 20), P(-6, 8), P(0, 1), P(6, 8), P(6, 20)], 8), (255, 236, 160), contour=None)
    for a in (-20, 20): sc.marquer_lueur(t.forme(ellipse_pts(*P(a, 4), 3.4 * k, 3.4 * k, 14), (255, 160, 70), contour=B, ep=.6 * k))
    for (a, b, r) in ((-28, 24, 12), (-10, 27, 13), (10, 26, 13), (28, 24, 12)): t.forme(ellipse_pts(*P(a, b), r * 1.4 * k, r * .8 * k, 22), (132, 112, 176), contour=None); t.forme(ellipse_pts(*P(a, b - 2), r * 1.3 * k, r * .6 * k, 22), (190, 166, 220), contour=None)


def astre_vue():
    """La montée : la Forge, tout en haut, au-dessus d'une mer de nuages (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(701)
    degrade(sc, (12, 12, 40), (104, 82, 154)); etoiles(t, 150, 150, 61)
    t.lueur([(20, 120), (90, 70), (190, 40), (250, 10), (250, 40), (190, 74), (96, 106), (30, 140)], (52, 40, 96), 20, 1)
    forge_loin(sc, 178, 50, .62)
    for (x, y, r) in ((36, 34, 5), (78, 58, 4), (54, 92, 3.4), (112, 26, 4.4), (232, 96, 4), (132, 78, 3)): etoile_belle(sc, x, y, r)
    for k in range(12):                                     # des îlots, et le chemin de lumière qui monte
        u = k / 11; x = 40 + 138 * u + 26 * math.sin(u * 7); y = 150 - 78 * u; w = 12 * (1 - u) + 3
        sc.marquer_lueur(t.forme([(x - w, y), (x - w * .7, y - w * .24), (x + w * .7, y - w * .24), (x + w, y)], (255, 236, 184), contour=(190, 130, 90), ep=.4))
    nuages_bande(t, 158, 10, (120, 98, 168), (166, 142, 208), rnd); nuages_bande(t, 172, 13, (150, 126, 194), (204, 184, 232), rnd, 27); nuages_bande(t, 190, 15, (184, 162, 218), (238, 226, 250), rnd, 31)
    vignette(t, .35)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def astre_nuit():
    """L'éclipse : un disque noir posé devant toutes les lumières (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(702)
    degrade(sc, (8, 4, 20), (44, 22, 74))
    for k in range(40):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(64, 150); t.forme(meche(128 + 58 * math.cos(a), 84 + 58 * math.sin(a), 128 + r * math.cos(a + .3), 84 + r * math.sin(a + .3), rnd.uniform(3, 8), rnd.uniform(-10, 10)), (22, 8, 42), contour=None, opacite=.7)
    t.lueur(ellipse_pts(128, 84, 74, 74, 40), (96, 34, 160), 22, 1.4)
    for k in range(36):
        a = k * math.pi / 18; l = 66 + 16 * abs(math.sin(k * 2.3)); sc.marquer_lueur(t.forme([(128 + 56 * math.cos(a - .07), 84 + 56 * math.sin(a - .07)), (128 + l * math.cos(a), 84 + l * math.sin(a)), (128 + 56 * math.cos(a + .07), 84 + 56 * math.sin(a + .07))], (206, 130, 255), contour=None))
    sc.marquer_lueur(t.forme(ellipse_pts(128, 84, 60, 60, 60), (250, 230, 255), contour=None)); t.forme(ellipse_pts(129, 85, 57.5, 57.5, 60), (10, 4, 22), contour=None)
    t.forme(lisse_ouvert([(92, 86), (108, 77), (128, 74), (148, 77), (164, 86)], 8) + lisse_ouvert([(164, 86), (148, 91), (128, 93), (108, 91), (92, 86)], 8), (54, 22, 96), contour=None)          # l'œil, presque fermé
    sc.marquer_lueur(t.trait([(94, 86), (110, 89), (128, 90), (146, 89), (162, 86)], (204, 120, 255), 1.6) or t.forme(ellipse_pts(128, 89.6, 5, 1.6, 14), (226, 170, 255), contour=None))
    nuages_bande(t, 186, 12, (30, 18, 52), (62, 38, 96), rnd, 26)
    P = [("Kaël", 84), ("Soren", 97), ("Élina", 109), ("Noam", 120), ("Angel", 131), ("Elior", 143), ("Seth", 155), ("Chaos", 167), ("Léo", 176)]
    for k, (n, x) in enumerate(P):                            # neuf silhouettes, toutes petites
        x += (k - 4) * 3; h = 25 + (k * 7 % 5) - (4 if k in (2, 8) else 0); f = (7, 3, 16)
        for (d, c) in ((1.1, (150, 90, 210)), (0, f)):         # le liseré violet, puis la silhouette
            t.forme(lisse_ouvert([(x - 5.4 - d, 188), (x - 4.6 - d, 194 - h), (x - 1.6, 189 - h - d), (x + 1.6, 189 - h - d), (x + 4.6 + d, 194 - h), (x + 5.4 + d, 188)], 6), c, contour=None); t.forme(ellipse_pts(x, 186.5 - h, 3.9 + d, 4.2 + d, 16), c, contour=None)
    vignette(t, .5)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=2)


def astre_lever():
    """Le Grand Lever : toutes les constellations retracées (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(703)
    degrade(sc, (24, 30, 92), (246, 170, 150)); etoiles(t, 190, 130, 63); t.lueur(ellipse_pts(128, 172, 120, 30, 30), (120, 70, 50), 30, 1)
    for (n, x, y, k) in (("lanterne", 32, 46, .42), ("cerfvolant", 222, 50, .42), ("cle", 74, 100, .4), ("livre", 184, 108, .38), ("epee", 128, 40, .5)): figure_ciel(sc, x, y, k, *FIG_CIEL[n], r=3.4 if n != "epee" else 4.4, c=(255, 226, 150) if n != "epee" else (255, 246, 214))
    etoile_belle(sc, 222, 100, 3.2, (255, 255, 255))          # la petite étoile blanche, à côté du Livre
    for (x, y) in ((140, 82), (24, 116)): t.trait([(x, y), (x + 26, y - 9)], (255, 240, 200), 1.1); etoile_belle(sc, x, y, 3)
    nuages_bande(t, 160, 10, (196, 130, 160), (250, 196, 190), rnd); nuages_bande(t, 176, 13, (226, 164, 176), (255, 222, 208), rnd, 27); nuages_bande(t, 192, 13, (248, 206, 196), (255, 244, 230), rnd, 31)
    vignette(t, .2)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def astre_portes():
    """Les portes de la Forge s'entrouvrent (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(704)
    degrade(sc, (14, 12, 40), (70, 44, 96)); etoiles(t, 90, 110, 67)
    t.lueur(ellipse_pts(128, 100, 34, 90, 30), (190, 100, 40), 30, 1.2)
    N, B, O = (46, 36, 62), (14, 8, 24), (206, 156, 78)
    t.forme([(34, 200), (34, 34), (128, -10), (222, 34), (222, 200)], (32, 24, 48), contour=B, ep=1.4)
    sc.marquer_lueur(t.forme([(118, 200), (118, 16), (138, 16), (138, 200)], (255, 214, 120), contour=None)); t.forme([(123, 200), (123, 16), (133, 16), (133, 200)], (255, 250, 220), contour=None)
    for s in (-1, 1):
        Q = lambda a, b: (128 + s * a, b)                                                               # noqa: E731
        t.forme([Q(10, 200), Q(10, 16), Q(80, 36), Q(80, 200)], N, contour=B, ep=1.4); t.forme([Q(10, 200), Q(10, 16), Q(15, 17.4), Q(15, 200)], (236, 156, 84), contour=None)
        for y in (58, 108, 158): t.forme([Q(15, y), Q(78, y + 5), Q(78, y + 11), Q(15, y + 7)], O, contour=B, ep=.8)
        for (a, b) in ((30, 86), (60, 90), (30, 136), (60, 140), (45, 40), (44, 182)):
            X, Y = Q(a, b); p = [(X + (9 if k % 2 == 0 else 3) * math.cos(k * math.pi / 4 - math.pi / 2), Y + (9 if k % 2 == 0 else 3) * math.sin(k * math.pi / 4 - math.pi / 2)) for k in range(8)]; t.forme(p, (120, 92, 84), contour=B, ep=.6); t.forme(ellipse_pts(X, Y, 1.8, 1.8, 8), O, contour=None)
    t.forme([(118, 200), (138, 200), (190, 206), (66, 206)], (255, 226, 150), contour=None, opacite=.6)
    for _ in range(46):
        y = rnd.uniform(20, 196); x = 128 + rnd.uniform(-1, 1) * (8 + 34 * rnd.random()); sc.marquer_lueur(t.forme(ellipse_pts(x, y, .9, .9, 6), (255, 196, 96), contour=None))
    nuages_bande(t, 194, 9, (110, 78, 128), (214, 150, 130), rnd, 24)
    vignette(t, .45)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=2)


CINEMATIQUES += [
    ("astre_vue", astre_vue, "Chapitre 4, la montée : la Forge au loin (PROPOSITION)"),
    ("astre_nuit", astre_nuit, "Chapitre 4, la montée : l'éclipse (PROPOSITION)"),
    ("astre_lever", astre_lever, "Chapitre 4, la montée : le Grand Lever (PROPOSITION)"),
    ("astre_portes", astre_portes, "Chapitre 4, la montée : les portes de la Forge (PROPOSITION)"),
]


def interieur_forge(sc, feu=(255, 170, 70), chaud=1.0):
    """Le Cœur de la Forge : des arches de métal, des chaînes, une lueur au sol."""
    t = sc.t; rnd = random.Random(801)
    degrade(sc, tuple(int(v * chaud) for v in (44, 20, 34)), tuple(int(v * (.5 + .5 * chaud)) for v in (120, 52, 44)))
    for (x, w) in ((-6, 46), (216, 46)):
        t.forme([(x, 200), (x, -4), (x + w, -4), (x + w, 200)], (40, 34, 52), contour=(14, 8, 20), ep=1.2)
        for y in range(8, 200, 26): t.forme([(x, y), (x + w, y), (x + w, y + 4), (x, y + 4)], (96, 66, 52), contour=(14, 8, 20), ep=.6)
    t.forme(lisse_ouvert([(40, -4), (62, 26), (128, 40), (194, 26), (216, -4)], 10), (40, 34, 52), contour=(14, 8, 20), ep=1.2)
    for x in (66, 188):
        for k in range(9): t.trait(ellipse_pts(x, 26 + k * 7, 2.2, 3.8, 12), (110, 100, 122), 1.1)
        t.trait([(x, 88), (x, 96), (x - 5, 101), (x - 2, 105)], (130, 120, 140), 2)
    t.lueur(ellipse_pts(128, 190, 110, 40, 30), tuple(int(v * .4 * chaud) for v in feu), 40, 1.1)
    return rnd


def braises(sc, rnd, n, c=(255, 190, 90)):
    for _ in range(n):
        x, y, r = rnd.uniform(0, 256), rnd.uniform(4, 188), rnd.uniform(.5, 1.3); sc.marquer_lueur(sc.t.forme(ellipse_pts(x, y, r, r, 8), c, contour=None))


def premier_feu(sc, x, y, k, gris=False):
    """Le premier feu, blanc ; ou gris, quand il s'arrête."""
    t = sc.t; C = ((96, 92, 116), (138, 134, 156), (182, 178, 196)) if gris else ((255, 176, 90), (255, 230, 170), (255, 255, 246))
    if not gris: t.lueur(ellipse_pts(x, y - 26 * k, 30 * k, 36 * k, 30), (170, 110, 60), 26 * k, 1.3)
    for (w, h, c) in ((24, 62, C[0]), (17, 48, C[1]), (10, 32, C[2])):
        f = t.forme(lisse([(x - w * k, y), (x - w * .9 * k, y - h * .34 * k), (x - w * .4 * k, y - h * .62 * k), (x - w * .1 * k, y - h * k), (x + w * .34 * k, y - h * .6 * k), (x + w * .86 * k, y - h * .4 * k), (x + w * k, y)], 8), c, contour=(70, 64, 88) if gris and w == 24 else None, ep=.8)
        if not gris: sc.marquer_lueur(f)
    t.forme([(x - 34 * k, y + 14 * k), (x - 28 * k, y - 2 * k), (x + 28 * k, y - 2 * k), (x + 34 * k, y + 14 * k)], (58, 50, 72), contour=(14, 8, 20), ep=1); t.forme([(x - 28 * k, y - 2 * k), (x + 28 * k, y - 2 * k), (x + 26 * k, y + 2 * k), (x - 26 * k, y + 2 * k)], (118, 84, 62), contour=None)


def enclume_dessin(t, x, y, k):
    P = lambda a, b: (x + a * k, y + b * k)                                                              # noqa: E731
    t.forme([P(-34, 0), P(-22, -4), P(26, -4), P(26, 10), P(10, 14), P(12, 28), P(22, 34), P(-18, 34), P(-8, 28), P(-6, 14), P(-22, 10)], (78, 76, 102), contour=(16, 12, 26), ep=1.1)
    t.forme([P(-34, 0), P(-22, -4), P(26, -4), P(26, -.5), P(-24, 1)], (156, 156, 186), contour=None)


def epee_aube(sc, a, b, w, chaud=(255, 240, 200), lueur=(180, 120, 60), eclair=False):
    """L'Épée de l'Aube, de la garde (a) à la pointe (b)."""
    t = sc.t; n = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / n, (b[1] - a[1]) / n); v = (-u[1], u[0]); P = lambda k, q: (a[0] + u[0] * k + v[0] * q, a[1] + u[1] * k + v[1] * q)  # noqa: E731
    if lueur: t.lueur([P(0, -w * 1.6), P(n, -w), P(n, w), P(0, w * 1.6)], lueur, w * 2.6, 1.2)
    sc.marquer_lueur(t.forme([P(0, -w), P(n * .88, -w * .84), P(n, 0), P(n * .88, w * .84), P(0, w)], chaud, contour=(110, 70, 60), ep=.9)); t.forme([P(0, -w * .7), P(n * .87, -w * .6), P(n * .96, 0), P(0, 0)], (255, 255, 250), contour=None, opacite=.7)
    if eclair:
        Z = [P(n * k / 9, w * .42 * (-1) ** k) for k in range(1, 9)]; t.trait(Z, (232, 60, 60), max(.8, w * .24))
    t.forme([P(0, -w * 3.4), P(w * .9, -w * 3.8), P(w * 1.1, 0), P(w * .9, w * 3.8), P(0, w * 3.4), P(-w * .6, 0)], (226, 182, 92), contour=(90, 52, 30), ep=.9)
    t.forme([P(-w * .4, -w * .6), P(-w * 5, -w * .5), P(-w * 5, w * .5), P(-w * .4, w * .6)], (110, 48, 52), contour=(50, 20, 26), ep=.8)
    for k in range(4): t.trait([P(-w * (1.2 + k), -w * .55), P(-w * (.8 + k), w * .55)], (170, 90, 80), .7)
    t.forme(ellipse_pts(*P(-w * 5.7, 0), w, w, 16), (236, 196, 110), contour=(90, 52, 30), ep=.8)


def foudre_trait(sc, a, b, rnd, w=2.2, c=(255, 96, 96), branches=2):
    """Un éclair rouge et blanc, de a vers b."""
    n = max(4, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 9)); P = [a] + [(a[0] + (b[0] - a[0]) * k / n + rnd.uniform(-6, 6), a[1] + (b[1] - a[1]) * k / n + rnd.uniform(-5, 5)) for k in range(1, n)] + [b]
    t = sc.t; t.lueur(P + P[::-1], (150, 30, 40), w * 3, .9)
    for (e, q) in ((w * 1.7, c), (w * .7, (255, 250, 240))): t.trait(P, q, e)
    for (x, y) in P[1:-1:2]: sc.marquer_lueur(t.forme(ellipse_pts(x, y, w * .5, w * .5, 6), (255, 250, 240), contour=None))
    for _ in range(branches):
        i = rnd.randrange(1, len(P) - 1); x, y = P[i]; Q = [(x, y)]
        for k in range(4): Q.append((Q[-1][0] + rnd.uniform(-9, 9), Q[-1][1] + rnd.uniform(-1, 9)))
        t.trait(Q, c, w * .7); t.trait(Q, (255, 230, 220), w * .28)


def cheveux_dos(t, cx, haut, w, h, c, clair, meche_c=None):
    """Une chevelure longue, vue de dos : arrondie en haut, en pointes en bas."""
    G = lisse_ouvert([(cx - w, haut + h * .8), (cx - w * 1.04, haut + h * .42), (cx - w * .74, haut + h * .1), (cx, haut), (cx + w * .74, haut + h * .1), (cx + w * 1.04, haut + h * .42), (cx + w, haut + h * .8)], 8)
    n = 7; B = []
    for k in range(n): x = cx + w - 2 * w * k / n; B += [(x - w / n * .7, haut + h * (1 + .07 * ((k * 3) % 4 - 1))), (x - 2 * w / n, haut + h * .84)]
    m = t.forme(G + B[:-1], c, contour=(10, 6, 16), ep=1.2)
    for k in range(6): x = cx - w * .72 + k * w * .29; t.trait(lisse_ouvert([(cx + (x - cx) * .5, haut + h * .1), (x, haut + h * .45), (x + (1 if k > 2 else -1), haut + h * .88)], 6), meche_c if meche_c and k in (1, 4) else clair, 2 if meche_c and k in (1, 4) else .9)
    t.forme(lisse_ouvert([(cx - w * .7, haut + h * .27), (cx, haut + h * .2), (cx + w * .7, haut + h * .27)], 8) + lisse_ouvert([(cx + w * .7, haut + h * .32), (cx, haut + h * .26), (cx - w * .7, haut + h * .32)], 8), clair, contour=None, opacite=.6)
    return m


def forge_vue():
    """La Grande Halle, et la Forgeronne devant son enclume (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = interieur_forge(sc)
    premier_feu(sc, 196, 128, .8)
    for (x, y, r) in ((46, 118, 15), (78, 126, 12)):
        t.forme([(x - r, y - r * .6), (x + r, y - r * .6), (x + r * .7, y + r), (x - r * .7, y + r)], (62, 56, 78), contour=(16, 10, 22), ep=1); sc.marquer_lueur(t.forme(ellipse_pts(x, y - r * .6, r, r * .32, 24), (255, 206, 120), contour=(150, 80, 40), ep=.8))
    t.forme([(-6, 144), (262, 144), (262, 206), (-6, 206)], (52, 42, 60), contour=(20, 12, 26), ep=1)
    for k in range(9): t.trait([(128 + (k - 4) * 20, 144), (128 + (k - 4) * 44, 200)], (34, 26, 42), .8)
    for y in (156, 174): t.trait([(-4, y), (260, y)], (34, 26, 42), .8)
    N, B = (74, 46, 44), (24, 12, 20)                       # la Forgeronne : de dos, immense, le marteau levé
    t.forme(lisse_ouvert([(96, 172), (92, 132), (100, 100), (118, 92), (138, 92), (156, 100), (164, 132), (160, 172)], 8), (120, 62, 50), contour=B, ep=1.3)
    t.forme([(104, 172), (106, 122), (150, 122), (152, 172)], (64, 44, 46), contour=B, ep=1); t.trait([(106, 122), (128, 128), (150, 122)], (196, 150, 90), 1.6)
    capsule(t, (102, 106), (82, 134), 9, N, B, 1.2); capsule(t, (82, 134), (104, 148), 8, N, B, 1.2)
    capsule(t, (154, 104), (176, 82), 9.5, N, B, 1.2); capsule(t, (176, 82), (170, 54), 8.5, N, B, 1.2)
    t.trait([(170, 62), (176, 18)], (60, 36, 26), 6); t.trait([(170, 62), (176, 18)], (136, 90, 56), 3.6)
    t.forme([(156, 6), (198, 10), (195, 34), (153, 30)], (120, 122, 152), contour=B, ep=1.3); t.forme([(156, 6), (198, 10), (197.4, 15), (155.4, 11)], (206, 210, 232), contour=None)
    t.forme(ellipse_pts(128, 78, 15, 17, 30), (150, 92, 76), contour=B, ep=1.2)
    t.forme(lisse([(111, 82), (109, 64), (120, 56), (136, 56), (147, 64), (145, 82), (128, 90)], 8), (206, 198, 208), contour=B, ep=1.1); t.forme(ellipse_pts(128, 54, 8, 7, 20), (222, 216, 226), contour=B, ep=1)
    for k in range(3): t.trait([(116 + k * 9, 62), (118 + k * 8, 82)], (150, 140, 158), .7)
    enclume_dessin(t, 128, 168, 1.0); epee = [(112, 163), (146, 161), (146, 165), (112, 167)]; sc.marquer_lueur(t.forme(epee, (255, 210, 120), contour=(180, 80, 40), ep=.6))
    for k in range(14): a = -math.pi * (k + .5) / 14; r = rnd.uniform(14, 34); sc.marquer_lueur(t.trait([(130 + 5 * math.cos(a), 162 + 5 * math.sin(a)), (130 + r * math.cos(a), 162 + r * math.sin(a))], (255, 206, 110), .9) or t.forme(ellipse_pts(130 + r * math.cos(a), 162 + r * math.sin(a), 1, 1, 6), (255, 240, 190), contour=None))
    for (x, y) in ((40, 176), (62, 184), (206, 178), (226, 186)):   # les petites étincelles, en tablier
        t.lueur(ellipse_pts(x, y - 6, 5, 6, 12), (110, 60, 20), 5, .8); sc.marquer_lueur(t.forme(lisse([(x - 5, y), (x - 4, y - 8), (x, y - 15), (x + 4, y - 8), (x + 5, y)], 6), (255, 190, 80), contour=(180, 80, 30), ep=.7)); t.forme([(x - 3.4, y), (x - 3, y - 5), (x + 3, y - 5), (x + 3.4, y)], (110, 74, 54), contour=None)
        for q in (-1.6, 1.6): t.forme(ellipse_pts(x + q, y - 7.4, .7, 1, 8), (60, 24, 20), contour=None)
    braises(sc, rnd, 40); vignette(t, .4)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def forge_main():
    """Nox pose la main sur le premier feu, et il s'arrête (événement : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = interieur_forge(sc, (120, 80, 170), .42)
    for _ in range(22): x, y = rnd.uniform(-10, 266), rnd.uniform(-10, 200); t.forme(meche(x, y, x + rnd.uniform(-60, 60), y + rnd.uniform(-50, 50), rnd.uniform(5, 12), rnd.uniform(-9, 9)), (10, 4, 18), contour=None, opacite=.5)
    buste(t, "Nox", "sourire", 70, 132)
    t.forme([(0, 0), (256, 0), (256, H), (0, H)], (18, 8, 34), contour=None, opacite=.26)
    premier_feu(sc, 186, 180, 1.35, True)
    for (x, h, q) in ((150, 62, -8), (163, 84, 6), (178, 104, -7), (194, 112, 8), (208, 88, -6), (221, 60, 7)): t.forme(meche(x, 182, x + q * .5, 182 - h, 13, q), (120, 116, 140), contour=(70, 64, 88), ep=.7); t.forme(meche(x, 182, x + q * .5, 182 - h * .72, 7, q), (170, 166, 186), contour=None)
    for k in range(3): t.trait(ellipse_pts(186, 112, 40 + k * 7, 13 + k * 2, 40), (128, 70, 200), 1.1 - k * .25)
    t.forme([(88, 206), (112, 152), (138, 134), (152, 148), (138, 172), (128, 206)], (18, 14, 26), contour=(110, 60, 170), ep=1.2); t.forme([(136, 136), (147, 128), (160, 140), (150, 149)], (206, 206, 222), contour=(70, 60, 90), ep=.9)
    t.forme(lisse([(148, 130), (162, 116), (182, 110), (196, 114), (194, 124), (178, 130), (162, 144), (152, 142)], 8), (230, 224, 238), contour=(70, 50, 96), ep=1.1)
    for k, (x, y) in enumerate(((206, 104), (211, 112), (209, 120), (201, 127))): capsule(t, (186, 114 + k * 3), (x, y), 4.2, (236, 230, 244), (70, 50, 96)); t.forme(ellipse_pts(x + 1.4, y, 2.4, 2.1, 10), (196, 180, 222), contour=None)
    capsule(t, (170, 120), (184, 100), 4.4, (236, 230, 244), (70, 50, 96)); t.lueur(ellipse_pts(192, 116, 26, 18, 24), (80, 30, 140), 12, .8)
    vignette(t, .55)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def forge_mot():
    """Le sceau de Seth se brise (événement et mot : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = interieur_forge(sc, (255, 90, 80), .5)
    t.lueur(ellipse_pts(150, 110, 74, 84, 30), (150, 34, 40), 36, 1.1)
    for (a, b) in (((236, -4), (206, 78)), ((78, -4), (104, 70)), ((256, 60), (210, 120)), ((40, 40), (96, 108))): foudre_trait(sc, a, b, rnd, 1.7)
    buste_p(t, PERSO["Seth"], "sourire", 150, 150, couleur_sort=(255, 40, 50))
    for k in range(3): t.trait(ellipse_pts(150, 170, 74 - k * 4, 17 - k * 2, 60), (226, 170, 70) if k != 1 else (255, 236, 160), 1.6 - k * .3)
    for k in range(26):                                      # le cercle doré, en morceaux
        a = rnd.uniform(0, 6.28); r = rnd.uniform(1.02, 1.36); x, y = 150 + 74 * r * math.cos(a), 170 + 17 * r * math.sin(a) - rnd.uniform(0, 26); q = rnd.uniform(1.4, 3.4); sc.marquer_lueur(t.forme([(x - q, y), (x, y - q * 1.3), (x + q * .8, y + q * .5)], (255, 224, 130), contour=(170, 110, 40), ep=.4))
    # Noam, de dos, tout petit devant lui
    K = (22, 18, 32); t.forme(lisse_ouvert([(20, 206), (24, 168), (40, 154), (62, 154), (78, 168), (84, 206)], 8), (38, 40, 72), contour=(12, 8, 20), ep=1.2); cheveux_dos(t, 51, 110, 23, 74, K, (62, 56, 88))
    for (a, b) in (((92, 150), (74, 134)), ((214, 158), (242, 176))): foudre_trait(sc, a, b, rnd, 1.1, branches=1)
    braises(sc, rnd, 26, (255, 130, 110)); vignette(t, .4)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=3)


def forge_foudre():
    """Toute la foudre du ciel passe par Seth et va dans l'épée (événement : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = interieur_forge(sc, (255, 110, 90), .5)
    t.forme(lisse([(84, -6), (100, 22), (128, 30), (156, 22), (172, -6)], 8), (255, 214, 200), contour=(120, 40, 50), ep=1); t.lueur(ellipse_pts(128, 60, 60, 90, 30), (170, 50, 50), 40, 1.2)
    t.forme([(-6, 160), (262, 160), (262, 206), (-6, 206)], (44, 32, 50), contour=(18, 8, 22), ep=1)
    D, L = (26, 14, 28), (255, 120, 110)
    for s in (-1, 1):                                        # les ailes de démon, grandes ouvertes
        W = [(118, 88), (118 + s * 30, 52), (118 + s * 66, 34), (118 + s * 92, 44), (118 + s * 84, 66), (118 + s * 88, 92), (118 + s * 66, 88), (118 + s * 58, 112), (118 + s * 40, 100), (118 + s * 22, 116), (118 + s * 6, 108)]
        t.forme(W, (58, 22, 40), contour=L, ep=1.3)
        for q in (3, 5, 7, 9): t.trait([(118 + s * 34, 56), W[q]], (128, 48, 66), 1.1)
    t.trait(lisse_ouvert([(120, 140), (96, 158), (74, 150), (62, 162)], 8), D, 3.4); t.forme([(62, 156), (52, 170), (70, 166)], D, contour=L, ep=.8)
    t.forme(lisse_ouvert([(104, 172), (106, 130), (104, 100), (112, 88), (126, 88), (134, 100), (132, 130), (134, 172)], 8), D, contour=L, ep=1.4)
    t.forme(ellipse_pts(119, 74, 11, 12.5, 26), D, contour=L, ep=1.2)
    for (x, y) in ((109, 64), (113, 59), (120, 57), (126, 60), (130, 66)): t.forme([(x - 3, y + 6), (x + (x - 119) * .4, y - 6), (x + 3, y + 5)], D, contour=L, ep=.6)
    for s in (-1, 1): t.forme(lisse_ouvert([(119 + s * 7, 64), (119 + s * 15, 56), (119 + s * 15, 44)], 6) + lisse_ouvert([(119 + s * 12, 54), (119 + s * 9, 60), (119 + s * 4, 63)], 6), (70, 40, 52), contour=L, ep=.8)
    for x in (115, 123): sc.marquer_lueur(t.forme(ellipse_pts(x, 75, 1.9, 1.4, 10), (255, 70, 70), contour=None))
    capsule(t, (108, 98), (82, 78), 4.6, D, L, 1); capsule(t, (131, 98), (160, 128), 4.8, D, L, 1)
    enclume_dessin(t, 190, 156, 1.0); epee_aube(sc, (170, 149), (240, 144), 3.4, (255, 250, 226), (200, 110, 80))
    for (a, b, w) in (((106, -4), (82, 74), 3), ((146, -4), (119, 60), 2.6), ((128, 0), (112, 96), 2.2), ((160, 128), (180, 146), 3.4), ((158, 126), (214, 145), 2.6), ((36, -4), (56, 60), 1.8), ((226, -4), (206, 70), 1.8)): foudre_trait(sc, a, b, rnd, w, branches=3)
    for k in range(18): a = rnd.uniform(-math.pi, 0); r = rnd.uniform(12, 44); t.trait([(196 + r * .4 * math.cos(a), 144 + r * .4 * math.sin(a)), (196 + r * math.cos(a), 144 + r * math.sin(a))], (255, 236, 190), .9)
    # Angel, le marteau levé
    t.forme(lisse_ouvert([(214, 206), (216, 172), (226, 160), (240, 160), (250, 172), (254, 206)], 8), (60, 28, 44), contour=(16, 8, 18), ep=1.1); cheveux_dos(t, 232, 130, 15, 62, (186, 42, 58), (232, 100, 104), (150, 74, 190))
    capsule(t, (244, 162), (252, 132), 4, (60, 28, 44), (16, 8, 18), 1); t.trait([(252, 134), (244, 100)], (120, 78, 50), 3); t.forme([(230, 90), (254, 84), (258, 98), (234, 104)], (134, 134, 164), contour=(16, 12, 26), ep=1)
    braises(sc, rnd, 40, (255, 170, 150)); vignette(t, .3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=3)


def forge_adieu():
    """Seth, contre l'enclume, et Noam qui lui tient la main (événement : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = interieur_forge(sc, (255, 170, 90), .62)
    premier_feu(sc, 34, 150, .8)
    enclume_dessin(t, 196, 104, 1.9)
    buste(t, "Seth", "sourire", 158, 136)
    t.forme([(0, 0), (256, 0), (256, H), (0, H)], (60, 26, 34), contour=None, opacite=.16)
    # Noam, de dos, à gauche ; leurs deux mains au milieu
    t.forme(lisse_ouvert([(-4, 206), (2, 158), (22, 140), (52, 138), (78, 156), (90, 206)], 8), (38, 40, 72), contour=(12, 8, 20), ep=1.3); cheveux_dos(t, 42, 78, 33, 100, (24, 20, 34), (66, 60, 94))
    capsule(t, (72, 172), (108, 180), 8, (38, 40, 72), (12, 8, 20), 1.1); capsule(t, (176, 192), (146, 184), 8.5, (112, 40, 40), (40, 14, 18), 1.1)
    capsule(t, (112, 180), (128, 180), 6.4, (246, 216, 196), (92, 56, 52), 1); capsule(t, (142, 183), (124, 184), 6.4, (222, 176, 140), (92, 56, 42), 1)
    for k in range(3): capsule(t, (118 + k * 5, 186), (117 + k * 5, 178), 2.4, (222, 176, 140), (92, 56, 42), .7)
    for (a, b) in (((134, 176), (141, 166)), ((126, 175), (122, 163))): foudre_trait(sc, a, b, rnd, .6, branches=0)       # la dernière étincelle
    braises(sc, rnd, 22, (255, 200, 130)); vignette(t, .5)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def forge_fourchette():
    """La Fourchette, enfin dans le ciel (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(806)
    degrade(sc, (16, 18, 58), (150, 108, 168)); etoiles(t, 170, 150, 71)
    for (n, x, y, k) in (("lanterne", 26, 34, .26), ("cle", 226, 84, .24), ("livre", 34, 112, .26)): figure_ciel(sc, x, y, k, *FIG_CIEL[n], r=2, c=(170, 170, 220))
    t.lueur([(60, 128), (196, 30), (204, 44), (68, 140)], (90, 60, 60), 20, 1)
    P = [(60, 132), (98, 105), (134, 80), (150, 60), (190, 32), (158, 70), (200, 44), (166, 82), (210, 56), (170, 94), (216, 72)]
    for (a, b) in ((0, 1), (1, 2), (2, 3), (2, 9), (3, 9), (3, 4), (5, 6), (7, 8), (9, 10)): t.trait([P[a], P[b]], (255, 214, 150), 1.5)
    for k, (x, y) in enumerate(P): etoile_belle(sc, x, y, 6.4 if k in (0, 4, 6, 8, 10) else 4.4, (255, 236, 200) if k % 2 else (255, 214, 190))
    for x in (8, 0): etoile_belle(sc, 232 + x, 22 + x // 4, 1.8, (180, 240, 180))                             # les yeux du Chat
    nuages_bande(t, 168, 10, (110, 88, 150), (158, 132, 190), rnd); nuages_bande(t, 188, 13, (138, 112, 172), (190, 164, 212), rnd, 28)
    for k in range(8):                                                                                       # huit, vus de dos, sur le bord du nuage
        x, h = 86 + k * 12, 17 + (k * 5 % 4); f = (22, 16, 40)
        t.forme(lisse_ouvert([(x - 5, 186), (x - 4.4, 189 - h), (x - 1.6, 185 - h), (x + 1.6, 185 - h), (x + 4.4, 189 - h), (x + 5, 186)], 6), f, contour=(150, 120, 190), ep=.5); t.forme(ellipse_pts(x, 183 - h, 3.8, 4.2, 14), f, contour=(150, 120, 190), ep=.5)
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def hall_nuit(sc):
    """Le grand hall de la maison d'Angel, la nuit : une fenêtre, une lampe."""
    t = sc.t; degrade(sc, (14, 12, 30), (52, 34, 48))
    for x in (22, 204):
        t.forme(lisse_ouvert([(x - 16, 110), (x - 16, 38), (x, 22), (x + 16, 38), (x + 16, 110)], 8), (40, 52, 96), contour=(92, 62, 48), ep=1.6); t.trait([(x, 24), (x, 110)], (92, 62, 48), 1.4); t.trait([(x - 16, 66), (x + 16, 66)], (92, 62, 48), 1.4)
        for (a, b) in ((-8, 44), (7, 54), (-6, 84), (9, 92)): t.forme(ellipse_pts(x + a, b, .8, .8, 6), (236, 236, 255), contour=None)
    for k in range(6): t.trait([(0, 128 + k * 14), (256, 128 + k * 14)], (34, 20, 32), .8)


def maison_nox():
    """Nox tend la main vers Angel, dans le hall (scène validée par DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(807); hall_nuit(sc)
    for _ in range(26): x, y = rnd.uniform(120, 270), rnd.uniform(-10, 200); t.forme(meche(x, y, x + rnd.uniform(-80, 30), y + rnd.uniform(-50, 50), rnd.uniform(6, 14), rnd.uniform(-9, 9)), (6, 2, 14), contour=None, opacite=.6)
    buste(t, "Nox", "neutre", 196, 130); t.forme([(0, 0), (256, 0), (256, H), (0, H)], (16, 8, 34), contour=None, opacite=.3)
    buste(t, "Angel (ange)", "inquiet", 44, 104)
    t.forme([(206, 206), (184, 168), (150, 150), (142, 164), (166, 186), (176, 206)], (18, 14, 26), contour=(110, 60, 170), ep=1.2); t.forme([(152, 149), (143, 146), (136, 160), (146, 166)], (206, 206, 222), contour=(70, 60, 90), ep=.9)
    t.forme(lisse([(145, 148), (130, 142), (116, 144), (112, 152), (122, 160), (138, 164)], 8), (230, 224, 238), contour=(70, 50, 96), ep=1.1)
    for k, (x, y) in enumerate(((94, 142), (91, 149), (93, 156), (100, 162))): capsule(t, (120, 146 + k * 4), (x, y), 4, (236, 230, 244), (70, 50, 96)); t.forme(ellipse_pts(x - 1.4, y, 2.3, 2, 10), (196, 180, 222), contour=None)
    capsule(t, (128, 144), (114, 132), 4.2, (236, 230, 244), (70, 50, 96)); t.lueur(ellipse_pts(106, 150, 22, 16, 24), (80, 30, 140), 12, .8)
    vignette(t, .5)
    return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def karia_objection():
    """« Objection. » Karia arrête la main de Nox (arrivée validée par DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(808); degrade(sc, (8, 12, 34), (30, 54, 116))
    for k in range(26):                                      # des lignes de vitesse, bleu nuit et argent
        a = rnd.uniform(0, 6.28); c = rnd.choice(((56, 96, 190), (90, 140, 230), (28, 44, 96))); t.forme([(128 + 70 * math.cos(a), 84 + 60 * math.sin(a)), (128 + 260 * math.cos(a - .03), 84 + 240 * math.sin(a - .03)), (128 + 260 * math.cos(a + .03), 84 + 240 * math.sin(a + .03))], c, contour=None, opacite=.6)
    t.lueur(ellipse_pts(116, 90, 64, 74, 30), (30, 70, 160), 30, 1)
    f = buste_p(t, PERSO["Karia"], "neutre", 112, 156, couleur_sort=(60, 170, 255))
    for (P, w) in (([(62, 70), (60, 78), (63, 86), (59, 96)], 1.5), ([(39, 72), (41, 80), (38, 88)], 1.3)): Q = [f(*p) for p in P]; t.trait(Q, (40, 120, 230), w * 1.6); t.trait(Q, (190, 236, 255), w * .6)
    # au premier plan : la main gantée, refermée sur le poignet pâle
    t.forme([(262, 118), (222, 132), (206, 150), (214, 176), (262, 186)], (18, 14, 26), contour=(110, 60, 170), ep=1.2); t.forme([(222, 131), (207, 148), (214, 172), (224, 178), (232, 134)], (206, 206, 222), contour=(70, 60, 90), ep=.9)
    t.forme([(212, 144), (170, 142), (160, 148), (160, 166), (172, 172), (214, 170)], (230, 224, 238), contour=(70, 50, 96), ep=1.1)
    for k, (x, y) in enumerate(((132, 138), (126, 148), (127, 158), (134, 167))): capsule(t, (160, 149 + k * 5), (x, y), 4.2, (236, 230, 244), (70, 50, 96))
    N, C = (24, 24, 36), (8, 8, 16)
    t.forme([(196, 208), (190, 186), (182, 176), (160, 180), (164, 208)], (18, 18, 28), contour=(60, 96, 200), ep=1.2); t.forme([(160, 181), (183, 175), (186, 183), (163, 189)], (196, 204, 220), contour=(60, 64, 84), ep=.8)
    t.forme(lisse([(160, 184), (156, 166), (168, 156), (188, 158), (196, 170), (186, 184)], 8), N, contour=C, ep=1.1)
    for k, x in enumerate((168, 177, 186, 195)): capsule(t, (x, 164), (x + 1, 140 + abs(k - 1.4) * 1.6), 5, N, C, 1); t.trait([(x - 1.6, 158), (x - 1.2, 146)], (72, 82, 116), 1)
    capsule(t, (162, 172), (156, 150), 5.2, N, C, 1); t.lueur(ellipse_pts(178, 154, 24, 20, 24), (30, 60, 140), 10, .6)
    vignette(t, .35)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def fin_chapitre_4():
    sc = Scene(256, 4); t = sc.t
    t.poser(t.couche_unie((4, 2, 8)), Image.new("L", t.img.size, 255))
    P = [(98, 58), (112, 50), (124, 42), (130, 35), (144, 26), (133, 39), (147, 31), (136, 43), (150, 36), (138, 48), (152, 42)]
    for (a, b) in ((0, 1), (1, 2), (2, 3), (2, 9), (3, 9), (3, 4), (5, 6), (7, 8), (9, 10)): t.trait([P[a], P[b]], (120, 100, 130), .7)
    for (x, y) in P: etoile_belle(sc, x, y, 2.4, (240, 224, 200))
    d = ImageDraw.Draw(t.img); T = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    d.text((128 * t.k, 92 * t.k), "Fin du chapitre 4", fill=(200, 190, 215), font=ImageFont.truetype(T, int(16 * t.k)), anchor="mm")
    d.text((128 * t.k, 116 * t.k), "L'Épée de l'Aube", fill=(214, 170, 130), font=ImageFont.truetype(T, int(10 * t.k)), anchor="mm")
    return sc, dict(pan=0, particules=PART_AUCUNE, pulse=0)


CINEMATIQUES += [
    ("forge_vue", forge_vue, "Chapitre 4 : la Forgeronne (PROPOSITION)"),
    ("forge_main", forge_main, "Chapitre 4 : Nox arrête le premier feu (DidiKaria)"),
    ("forge_mot", forge_mot, "Chapitre 4 : le sceau de Seth se brise (DidiKaria)"),
    ("forge_foudre", forge_foudre, "Chapitre 4 : la foudre de la forge (DidiKaria)"),
    ("forge_adieu", forge_adieu, "Chapitre 4 : l'adieu de Seth (DidiKaria)"),
    ("forge_fourchette", forge_fourchette, "Chapitre 4 : la Fourchette (PROPOSITION)"),
    ("maison_nox", maison_nox, "Chapitre 4 : Nox dans la maison d'Angel (DidiKaria)"),
    ("karia_objection", karia_objection, "Chapitre 4 : l'arrivée de Karia (DidiKaria)"),
    ("fin_chapitre_4", fin_chapitre_4, "Fin du chapitre 4"),
]


def cite_plateau(sc, x, y, w, rnd, penche=0.0, nuit=False):
    """Un plateau de la Cité des Balances : des maisons, des tours, des drapeaux, sur un grand disque de laiton."""
    t = sc.t; P = lambda a, b: (x + a, y + b + a * penche)                                              # noqa: E731
    t.forme(lisse_ouvert([P(-w, 0), P(-w * .6, 11), P(0, 15), P(w * .6, 11), P(w, 0)], 10), (196, 146, 70), contour=(96, 60, 30), ep=1.2)
    t.forme([P(-w, 0), P(w, 0), P(w, -3), P(-w, -3)], (244, 208, 120), contour=(96, 60, 30), ep=.8)
    for k in range(int(w / 3.4)):
        a = -w * .9 + k * 6.6 + rnd.uniform(-1, 1); u = 1 - abs(a) / w; h = 7 + 28 * u * rnd.uniform(.5, 1); q = rnd.uniform(3, 4.6); c = rnd.choice(((236, 232, 224), (220, 216, 226), (242, 226, 200)))
        t.forme([P(a - q, -3), P(a - q, -3 - h), P(a + q, -3 - h), P(a + q, -3)], c, contour=(96, 84, 110), ep=.6)
        r = rnd.choice(((60, 100, 150), (84, 124, 170), (120, 74, 84))); t.forme([P(a - q - 1, -3 - h), P(a, -3 - h - rnd.uniform(5, 11)), P(a + q + 1, -3 - h)], r, contour=(50, 44, 76), ep=.6)
        for j in range(int(h / 7)):
            if rnd.random() < .75: t.forme([P(a - 1.1, -6 - j * 7), P(a - 1.1, -8.6 - j * 7), P(a + 1.1, -8.6 - j * 7), P(a + 1.1, -6 - j * 7)], (255, 220, 130) if nuit else (110, 140, 190), contour=None)


def chaines(t, a, b, c=(232, 190, 104)):
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 4.6)
    for k in range(n): u = (k + .5) / n; t.trait(ellipse_pts(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 1.3, 2.3, 10), c, .9)


def grande_balance(sc, rnd, ty, penche, nuit=False):
    """La colonne et le fléau ; les deux plateaux de la ville."""
    t = sc.t; O, B = (226, 178, 92), (96, 60, 30)
    t.forme([(121, 200), (123, ty), (133, ty), (135, 200)], O, contour=B, ep=1.2); t.forme([(123, 200), (124.4, ty), (126.6, ty), (126, 200)], (255, 232, 160), contour=None)
    G, D = (52, ty + penche * -76), (204, ty + penche * 76)
    t.forme(lisse_ouvert([(G[0], G[1] - 2), (90, ty - 8 - penche * 38), (128, ty - 9), (166, ty - 8 + penche * 38), (D[0], D[1] - 2)], 10) + lisse_ouvert([(D[0], D[1] + 2), (166, ty + penche * 38), (128, ty + 5), (90, ty - penche * 38), (G[0], G[1] + 2)], 10), O, contour=B, ep=1.2)
    t.forme(ellipse_pts(128, ty - 2, 9, 9, 26), (255, 224, 140), contour=B, ep=1.1); t.forme(ellipse_pts(128, ty - 2, 4, 4, 18), (60, 96, 180), contour=B, ep=.8)
    for (X, Y) in (G, D):
        for s in (-1, 0, 1): chaines(t, (X, Y), (X + s * 40, Y + 62))
        cite_plateau(sc, X, Y + 64, 46, rnd, 0, nuit); t.forme(ellipse_pts(X, Y, 3.4, 3.4, 16), (255, 224, 140), contour=B, ep=.8)


def loi_vue():
    """Chapitre 5, monde 1 : une ville posée sur les deux plateaux d'une balance (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(901)
    degrade(sc, (92, 150, 220), (250, 232, 206)); t.lueur(ellipse_pts(206, 30, 22, 22, 24), (80, 70, 40), 40, 1); t.forme(ellipse_pts(206, 30, 11, 11, 26), (255, 252, 228), contour=None)
    for (x, y, r) in ((40, 26, 13), (58, 30, 10), (24, 31, 9), (150, 20, 8), (162, 23, 10), (238, 66, 11)): t.forme(ellipse_pts(x, y, r * 1.7, r * .6, 22), (255, 255, 255), contour=None, opacite=.85)
    crete(t, 160, 18, (170, 190, 214), 91)
    grande_balance(sc, rnd, 50, .09)
    nuages_bande(t, 176, 10, (214, 214, 232), (252, 250, 252), rnd); nuages_bande(t, 192, 12, (238, 236, 246), (255, 255, 255), rnd, 28)
    for _ in range(16): x, y = rnd.uniform(0, 256), rnd.uniform(20, 160); a = rnd.uniform(-.5, .5); t.forme([(x - 2, y - 1.4 + a), (x + 2, y - 1.4 - a), (x + 2, y + 1.4 - a), (x - 2, y + 1.4 + a)], (255, 252, 240), contour=(150, 146, 170), ep=.35)
    vignette(t, .22)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def loi_objection():
    """Karia plaide, et le fil violet se voit enfin (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(902)
    degrade(sc, (40, 24, 30), (118, 74, 52))
    for x in (30, 92, 164, 226): t.forme([(x - 7, 140), (x - 6, 18), (x + 6, 18), (x + 7, 140)], (210, 204, 212), contour=(80, 60, 70), ep=1); t.forme([(x - 10, 18), (x - 10, 11), (x + 10, 11), (x + 10, 18)], (238, 198, 110), contour=(96, 60, 30), ep=.9)
    for (x, h) in ((62, 64), (128, 74), (195, 64)): t.forme(lisse_ouvert([(x - 15, 110), (x - 15, 110 - h * .7), (x, 110 - h), (x + 15, 110 - h * .7), (x + 15, 110)], 8), (90, 130, 196), contour=(60, 40, 40), ep=1.2); t.forme([(x - 15, 110), (x - 40, 200), (x + 50, 200), (x + 15, 110)], (255, 236, 190), contour=None, opacite=.12)
    buste_p(t, PERSO["Karia"], "neutre", 92, 146)
    N = (18, 18, 30)                                         # le bras, tendu ; la robe
    t.forme([(110, 206), (128, 166), (164, 144), (176, 158), (152, 184), (144, 206)], N, contour=(60, 90, 180), ep=1.2); t.forme([(164, 145), (172, 140), (183, 154), (175, 160)], (244, 242, 236), contour=(90, 90, 110), ep=.8)
    t.forme(lisse([(172, 142), (188, 132), (198, 136), (198, 147), (184, 156)], 8), (246, 220, 204), contour=(100, 60, 58), ep=1); capsule(t, (192, 136), (216, 126), 3.6, (246, 220, 204), (100, 60, 58), 1)
    for k in range(3): capsule(t, (194, 141 + k * 4), (201 - k, 142 + k * 4), 3.2, (246, 220, 204), (100, 60, 58), .8)
    P = lisse_ouvert([(262, 92), (246, 104), (252, 118), (234, 122), (240, 136), (224, 142), (232, 156), (214, 166), (226, 182), (212, 204)], 8)     # le fil
    t.lueur(P + P[::-1], (90, 30, 150), 7, 1); t.trait(P, (110, 40, 180), 2.6); t.trait(P, (226, 170, 255), 1)
    for (x, y) in P[::9]: sc.marquer_lueur(t.forme(ellipse_pts(x, y, 1.5, 1.5, 8), (240, 206, 255), contour=None))
    vignette(t, .4)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def loi_balance():
    """Les trois Poids, et le dossier de Nox : la Grande Balance penche (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(903)
    degrade(sc, (60, 72, 140), (252, 206, 160)); etoiles(t, 50, 60, 93); t.lueur(ellipse_pts(128, 70, 90, 70, 30), (90, 64, 40), 40, 1)
    for k in range(16): a = k * math.pi / 8; t.forme([(128, 62), (128 + 220 * math.cos(a - .05), 62 + 220 * math.sin(a - .05)), (128 + 220 * math.cos(a + .05), 62 + 220 * math.sin(a + .05))], (255, 236, 190), contour=None, opacite=.12)
    O, B, L = (232, 184, 96), (96, 60, 30), (255, 234, 164)
    t.forme([(119, 200), (123, 40), (133, 40), (137, 200)], O, contour=B, ep=1.4); t.forme([(121, 200), (124.4, 40), (127, 40), (126, 200)], L, contour=None)
    G, D = (46, 74), (210, 30)
    t.forme(lisse_ouvert([(46, 71), (90, 52), (128, 42), (168, 33), (210, 27)], 10) + lisse_ouvert([(210, 33), (170, 45), (128, 58), (90, 64), (46, 77)], 10), O, contour=B, ep=1.4)
    t.forme(ellipse_pts(128, 49, 13, 13, 30), L, contour=B, ep=1.3); sc.marquer_lueur(t.forme(ellipse_pts(128, 49, 6, 6, 20), (90, 150, 240), contour=B, ep=1))
    for ((X, Y), w) in ((G, 40), (D, 38)):
        for s in (-1, 1): chaines(t, (X, Y), (X + s * w, Y + 60), L)
        t.forme(lisse_ouvert([(X - w - 2, Y + 61), (X - w * .6, Y + 74), (X, Y + 78), (X + w * .6, Y + 74), (X + w + 2, Y + 61)], 10), O, contour=B, ep=1.3); t.forme([(X - w - 2, Y + 61), (X + w + 2, Y + 61), (X + w + 2, Y + 57), (X - w - 2, Y + 57)], L, contour=B, ep=1)
    for (x, r, c) in ((24, 10, (92, 140, 214)), (46, 12, (232, 190, 100)), (69, 10, (206, 110, 120))):     # Parole, Preuve, Doute
        y = 130 - r * .9; t.forme(ellipse_pts(x, y, r, r, 28), c, contour=(50, 36, 50), ep=1.2); t.forme(ellipse_pts(x - r * .3, y - r * .35, r * .4, r * .3, 16), eclaircir(c, .55), contour=None); t.trait(ellipse_pts(x, y - r - 2.4, 3.4, 3, 16), (60, 46, 60), 1.8)
    t.forme([(184, 87), (190, 64), (232, 62), (238, 86)], (72, 38, 104), contour=(30, 12, 50), ep=1.3); t.forme([(190, 64), (194, 59), (208, 59), (211, 63)], (96, 56, 132), contour=(30, 12, 50), ep=1); t.forme([(196, 70), (226, 69), (228, 79), (195, 80)], (240, 234, 222), contour=(90, 70, 100), ep=.7)
    d = ImageDraw.Draw(t.img); d.text((211 * t.k, 74.6 * t.k), "NOX", fill=(60, 26, 92), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", int(8 * t.k)), anchor="mm")
    for k in range(34):                                      # la foule
        x = 4 + k * 7.6 + rnd.uniform(-2, 2); y = 190 + rnd.uniform(-4, 5); c = rnd.choice(((44, 40, 70), (60, 44, 66), (50, 60, 96), (84, 56, 66))); t.forme(lisse_ouvert([(x - 6, 206), (x - 5, y + 4), (x, y), (x + 5, y + 4), (x + 6, 206)], 6), c, contour=(24, 16, 34), ep=.6); t.forme(ellipse_pts(x, y - 3, 3.6, 4, 14), c, contour=(24, 16, 34), ep=.6)
        if rnd.random() < .3: t.trait([(x + 4, y + 5), (x + 7, y - 9)], c, 2)
    vignette(t, .28)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("loi_vue", loi_vue, "Chapitre 5, monde 1 : la Cité des Balances (PROPOSITION)"),
    ("loi_objection", loi_objection, "Chapitre 5, monde 1 : Karia plaide (PROPOSITION)"),
    ("loi_balance", loi_balance, "Chapitre 5, monde 1 : la Grande Balance penche (PROPOSITION)"),
]


def lueur_ame(sc, x, y, r, rnd=None):
    """Une petite âme bleue : un halo, un cœur clair, une traîne."""
    t = sc.t; t.lueur(ellipse_pts(x, y, r * 2.2, r * 2.2, 16), (30, 70, 120), 8, .9)
    t.forme(lisse_ouvert([(x - r * .6, y), (x, y - r * 3.2), (x + r * .6, y)], 6), (90, 170, 235), contour=None, opacite=.55); sc.marquer_lueur(t.forme(ellipse_pts(x, y, r, r, 14), (214, 242, 255), contour=None))


def ame_vue():
    """Chapitre 5, monde 2 : une forteresse au-dessus de rien, et des âmes en dessous (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(911)
    degrade(sc, (16, 16, 44), (52, 74, 134)); etoiles(t, 70, 90, 95); t.lueur(ellipse_pts(196, 34, 22, 22, 24), (70, 80, 110), 30, 1); t.forme(ellipse_pts(196, 34, 10, 10, 26), (232, 238, 255), contour=None)
    for k in range(9): x = 14 + k * 30 + rnd.uniform(-8, 8); lueur_ame(sc, x, rnd.uniform(160, 188), rnd.uniform(1.2, 2.6))
    R1, R2, L = (44, 40, 78), (62, 56, 104), (126, 118, 176)                              # le rocher
    t.forme(lisse_ouvert([(44, 116), (60, 140), (86, 150), (104, 178), (124, 190), (136, 172), (164, 158), (180, 138), (212, 118)], 8) + [(212, 112), (44, 112)], R1, contour=(18, 16, 38), ep=1.4)
    for (a, b, c) in ((70, 118, 146), (104, 118, 172), (140, 118, 168), (172, 118, 148)): t.forme([(a, b), (a + 12, b), (a + 14, c - 12), (a + 7, c)], R2, contour=None, opacite=.8)
    P, O = (92, 86, 140), (20, 18, 42)                                                   # la muraille et ses tours
    t.forme([(48, 114), (48, 84), (208, 84), (208, 114)], P, contour=O, ep=1.3)
    for x in range(50, 206, 9): t.forme([(x, 84), (x, 79), (x + 5, 79), (x + 5, 84)], P, contour=O, ep=.7)
    for (x, w, h) in ((48, 10, 62), (84, 8, 74), (128, 15, 96), (172, 8, 74), (208, 10, 62)):
        t.forme([(x - w, 114), (x - w, 114 - h), (x + w, 114 - h), (x + w, 114)], (104, 98, 154), contour=O, ep=1.3); t.forme([(x - w, 114), (x - w, 114 - h), (x - w * .5, 114 - h), (x - w * .5, 114)], L, contour=None, opacite=.7)
        t.forme([(x - w - 3, 114 - h), (x, 114 - h - w * 2.1), (x + w + 3, 114 - h)], (40, 60, 110), contour=O, ep=1.2)
        for j in range(int(h / 17)):
            v = [(x - 2.4, 106 - j * 16), (x - 2.4, 100 - j * 16), (x + 2.4, 100 - j * 16), (x + 2.4, 106 - j * 16)]; t.lueur(v, (30, 80, 130), 5, .8); sc.marquer_lueur(t.forme(v, (150, 216, 255), contour=None))
    for k in range(7): x = 60 + k * 21; t.forme([(x, 110), (x, 96), (x + 8, 96), (x + 8, 110)], (24, 16, 52), contour=O, ep=.7); [t.trait([(x + 2 + q * 2, 97), (x + 2 + q * 2, 109)], (170, 130, 250), .8) for q in range(3)]
    t.forme([(120, 114), (120, 98), (128, 91), (136, 98), (136, 114)], (250, 206, 120), contour=O, ep=1.1)
    t.trait(lisse_ouvert([(136, 116), (190, 128), (262, 120)], 10), (150, 146, 190), 2.2)    # la passerelle
    for k in range(8): x = 148 + k * 15; t.trait([(x, 118 + 6 * math.sin(k * .4)), (x, 126)], (110, 106, 150), .8)
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def ame_xavier():
    """Ce que les murs avaient gardé : Xavier compte ses élèves (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(912)
    degrade(sc, (14, 26, 62), (62, 112, 172))
    for x in (26, 230): t.forme([(x - 13, 200), (x - 11, -4), (x + 11, -4), (x + 13, 200)], (50, 84, 140), contour=(18, 34, 74), ep=1.2); t.forme([(x - 9, 200), (x - 7, -4), (x - 3, -4), (x - 4, 200)], (92, 138, 194), contour=None, opacite=.7)
    for k in range(6): x = 58 + k * 28; t.trait([(x, 0), (x, 130)], (130, 170, 240), 1.6)
    t.lueur(ellipse_pts(128, 84, 74, 74, 30), (50, 90, 130), 40, 1)
    buste(t, "Xavier", "sourire", 128, 150)
    t.forme([(-4, -4), (260, -4), (260, 200), (-4, 200)], (80, 150, 230), contour=None, opacite=.3)               # tout est bleu, comme un vieux rêve
    for (x, h) in ((22, 34), (72, 42), (128, 30), (184, 40), (234, 36)):                                          # cinq élèves, de dos
        c = (18, 30, 66); t.forme(lisse_ouvert([(x - 21, 206), (x - 18, 198 - h * .32), (x, 194 - h * .45), (x + 18, 198 - h * .32), (x + 21, 206)], 8), c, contour=(120, 190, 250), ep=1); t.forme(ellipse_pts(x, 188 - h * .55, 11, 12, 22), c, contour=(120, 190, 250), ep=1)
    for _ in range(16): lueur_ame(sc, rnd.uniform(6, 250), rnd.uniform(12, 150), rnd.uniform(.7, 1.5))
    vignette(t, .4)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def ame_registre():
    """Une colonne toute neuve, dans un registre qui a cent ans (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t
    degrade(sc, (44, 28, 40), (150, 96, 62)); t.lueur(ellipse_pts(128, 90, 110, 70, 30), (90, 66, 36), 40, 1)
    t.forme([(6, 184), (22, 34), (234, 34), (250, 184)], (84, 30, 40), contour=(34, 12, 20), ep=1.6)
    for s in (-1, 1):
        X = lambda u: 128 + s * u                                                                                 # noqa: E731
        t.forme([(X(0), 40)] + lisse_ouvert([(X(4), 34), (X(50), 30), (X(98), 38)], 8) + lisse_ouvert([(X(112), 178), (X(56), 170), (X(3), 176)], 8), (250, 242, 220) if s < 0 else (244, 234, 208), contour=(120, 90, 60), ep=1.2)
        t.forme([(X(0), 40), (X(9), 34), (X(10), 173), (X(0), 178)], (206, 188, 156), contour=None, opacite=.8)
    F = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf" % ("-Bold" if n > 8 else ""), int(n * t.k)); d = ImageDraw.Draw(t.img)       # noqa: E731
    E, Bl = (52, 40, 60), (40, 80, 170)
    for k in range(9): y = 62 + k * 13; t.trait([(30 - k * .7, y), (120, y + 1)], (196, 178, 150), .5); t.trait([(136, y + 1), (226 + k * .7, y)], (196, 178, 150), .5)
    t.trait([(184, 40), (190, 172)], (180, 60, 60), 1)
    d.text((76 * t.k, 50 * t.k), "Entrée", fill=E, font=F(10), anchor="mm"); d.text((206 * t.k, 50 * t.k), "Sortie", fill=Bl, font=F(10), anchor="mm")
    for k in range(9):
        if k in (3, 6): continue
        r = random.Random(k); t.trait(lisse_ouvert([(38 + j * 6, 59 + k * 13 - r.uniform(0, 4)) for j in range(9 + r.randrange(4))], 5), (110, 96, 110), .8)
    d.text((62 * t.k, 96 * t.k), "Nox", fill=E, font=F(11), anchor="mm"); d.text((62 * t.k, 135 * t.k), "Seth", fill=E, font=F(11), anchor="mm")
    for y in (96, 135): sc.marquer_lueur(t.trait(lisse_ouvert([(196, y + 1), (201, y + 5), (212, y - 6)], 6), Bl, 2.2) or t.forme(ellipse_pts(212, y - 6, .8, .8, 8), Bl, contour=None))
    A = lisse_ouvert([(214, 128), (222, 100), (238, 66), (252, 44)], 10); B = lisse_ouvert([(252, 44), (246, 78), (230, 110), (216, 129)], 10)                          # la plume
    t.forme(A + B, (250, 250, 255), contour=(120, 126, 160), ep=1); t.trait(lisse_ouvert([(211, 133), (226, 104), (250, 48)], 10), (170, 176, 204), 1.2); t.trait([(210, 135), (216, 126)], (40, 40, 60), 2)
    vignette(t, .3)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("ame_vue", ame_vue, "Chapitre 5, monde 2 : la Prison des âmes (PROPOSITION)"),
    ("ame_xavier", ame_xavier, "Chapitre 5, monde 2 : ce que les murs avaient gardé (PROPOSITION)"),
    ("ame_registre", ame_registre, "Chapitre 5, monde 2 : une colonne toute neuve (PROPOSITION)"),
]


def ville_blanche(sc, rnd, y0, soir=False):
    """Des maisons de chaux, sur la pente, au bord de la mer."""
    t = sc.t; O = (120, 84, 70) if not soir else (70, 44, 84)
    B = [(255, 252, 242), (250, 240, 222), (244, 232, 214)] if not soir else [(232, 178, 158), (214, 156, 156), (196, 138, 152)]
    for rang in range(4):
        for k in range(9):
            x = -8 + k * 32 + (rang % 2) * 15 + rnd.uniform(-4, 4); y = y0 + rang * 17; w, h = rnd.uniform(11, 16), rnd.uniform(18, 28); c = rnd.choice(B)
            t.forme([(x - w, y + 14), (x - w, y - h), (x + w, y - h), (x + w, y + 14)], c, contour=O, ep=.8); t.forme([(x - w - 1.5, y - h), (x - w - 1.5, y - h - 3), (x + w + 1.5, y - h - 3), (x + w + 1.5, y - h)], (214, 128, 90) if not soir else (150, 78, 92), contour=O, ep=.7)
            if soir: t.forme([(x + w * .35, y + 14), (x + w * .35, y - h), (x + w, y - h), (x + w, y + 14)], (112, 74, 128), contour=None, opacite=.55)
            for q in (-.5, .45):
                v = [(x + w * q - 2.4, y - h + 13), (x + w * q - 2.4, y - h + 6), (x + w * q + 2.4, y - h + 6), (x + w * q + 2.4, y - h + 13)]
                if soir and rnd.random() < .6: sc.marquer_lueur(t.forme(v, (255, 214, 120), contour=O, ep=.5))
                else: t.forme(v, (86, 150, 178) if not soir else (70, 74, 120), contour=O, ep=.5)
            t.forme([(x - 2.6, y + 14), (x - 2.6, y + 3), (x + 2.6, y + 3), (x + 2.6, y + 14)], (70, 120, 150) if not soir else (60, 50, 96), contour=O, ep=.5)


def omb_vue():
    """Chapitre 5, monde 3 : un quartier où il est toujours midi (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(921)
    degrade(sc, (120, 200, 236), (255, 250, 224)); t.lueur(ellipse_pts(128, 42, 60, 60, 30), (90, 80, 50), 50, 1.2)
    for k in range(24): a = k * math.pi / 12; t.forme([(128, 42), (128 + 240 * math.cos(a - .045), 42 + 240 * math.sin(a - .045)), (128 + 240 * math.cos(a + .045), 42 + 240 * math.sin(a + .045))], (255, 255, 240), contour=None, opacite=.28)
    ville_blanche(sc, rnd, 108)
    T, O = (92, 140, 160), (40, 70, 90)                                                 # la lampe, sur son beffroi
    t.forme([(114, 112), (117, 66), (139, 66), (142, 112)], (250, 240, 222), contour=(120, 84, 70), ep=1.1); t.forme([(106, 68), (108, 62), (148, 62), (150, 68)], T, contour=O, ep=1.1)
    v = lisse([(110, 62), (106, 42), (116, 24), (128, 20), (140, 24), (150, 42), (146, 62)], 8); t.lueur(v, (120, 100, 50), 26, 1.4); sc.marquer_lueur(t.forme(v, (255, 246, 190), contour=O, ep=1.3)); sc.marquer_lueur(t.forme(ellipse_pts(128, 44, 11, 14, 26), (255, 255, 250), contour=None))
    for x in (117, 128, 139): t.trait([(x + (x - 128) * -.1, 23), (x, 62)], O, 1)
    t.forme([(116, 24), (128, 12), (140, 24)], T, contour=O, ep=1.1)
    t.forme([(-4, 176), (260, 176), (260, 206), (-4, 206)], (120, 208, 226), contour=None)
    for _ in range(40): x, y = rnd.uniform(0, 256), rnd.uniform(178, 194); t.trait([(x, y), (x + rnd.uniform(4, 13), y)], (226, 250, 250), .9)
    vignette(t, .1)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def omb_elina():
    """Élina se met devant l'enfant (événement : DidiKaria ; mise en scène : PROPOSITION). On ne montre pas la blessure."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(922)
    degrade(sc, (20, 8, 40), (70, 30, 96))
    for k in range(3): t.forme(ellipse_pts(128, 62, 138 - k * 24, 86 - k * 18, 50), ((34, 14, 60), (18, 6, 34), (6, 2, 14))[k], contour=(130, 70, 200), ep=1.2)
    for k in range(13):                                                                  # les dents
        x = 30 + k * 16.4; u = (x - 128) / 100; y = -4 + 26 * u * u; h = 34 - 12 * abs(u); t.forme([(x - 7, y), (x + 1, y + h), (x + 8, y)], (226, 214, 240), contour=(90, 60, 130), ep=1)
    for s in (-1, 1):
        for k in range(3): a = lisse_ouvert([(128 + s * (124 - k * 22), 40 + k * 5), (128 + s * (92 - k * 17), 66 + k * 7), (128 + s * (72 - k * 12), 102 + k * 2)], 8); t.trait_effile(a, (150, 90, 220), 8, 1); t.trait_effile(a, (28, 10, 50), 5.5, .5)
    sol = ellipse_pts(128, 190, 110, 26, 40); t.lueur(sol, (40, 90, 70), 30, 1); t.forme(sol, (62, 44, 92), contour=None)
    L = ellipse_pts(124, 124, 56, 62, 36); t.lueur(L, (60, 130, 90), 34, 1.1)                                                    # sa lumière verte
    buste_p(t, PERSO["Élina"], "inquiet", 128, 134)                                     # le dos à la Gueule, les bras autour de lui
    VE, VO, PE = (42, 46, 84), (20, 20, 44), (250, 220, 204)
    t.forme(lisse_ouvert([(98, 206), (101, 178), (128, 168), (155, 178), (158, 206)], 8), (226, 176, 70), contour=(90, 50, 30), ep=1.2)                  # l'enfant, de dos, contre elle
    for q in (-1, 1): t.forme(ellipse_pts(128 + q * 19, 164, 4, 5.4, 14), PE, contour=(120, 70, 70), ep=.9)
    t.forme([(109, 168), (106, 160), (110, 157), (105, 149), (112, 148), (110, 139), (118, 142), (120, 133), (127, 139), (134, 131), (136, 140), (146, 137), (144, 146), (152, 149), (146, 156), (150, 162), (146, 168), (142, 178), (136, 174), (131, 181), (126, 175), (119, 180), (116, 173), (111, 176)], (140, 84, 46), contour=(66, 36, 26), ep=1.3)
    for (a, b) in (((116, 146), (121, 156)), ((127, 143), (128, 154)), ((139, 144), (135, 155)), ((114, 160), (120, 168)), ((142, 160), (137, 168))): t.trait([a, b], (196, 132, 78), 1.6)
    for s in (-1, 1): capsule(t, (128 + s * 66, 204), (128 + s * 34, 184), 11, VE, VO, 1.2); capsule(t, (128 + s * 34, 184), (128 + s * 12, 186), 8, VE, VO, 1.2)
    for s in (-1, 1):
        for k in range(3): capsule(t, (128 + s * 9, 181 + k * 4.4), (128 - s * 3, 180 + k * 4.4 + (s > 0) * 1.6), 2.6, PE, (120, 70, 70), .8)
    for _ in range(22): x, y = rnd.uniform(70, 186), rnd.uniform(90, 190); sc.marquer_lueur(t.forme(ellipse_pts(x, y, .9, .9, 8), (180, 255, 206), contour=None))
    vignette(t, .45)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def omb_soir():
    """Le premier soir, et deux lapins sur un mur (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(923)
    degrade(sc, (92, 62, 130), (255, 190, 130)); t.lueur(ellipse_pts(38, 92, 40, 40, 30), (120, 70, 30), 40, 1.2); sc.marquer_lueur(t.forme(ellipse_pts(38, 96, 17, 17, 30), (255, 236, 180), contour=None)); etoiles(t, 26, 46, 97)
    ville_blanche(sc, rnd, 112, True)
    t.forme([(-4, 158), (260, 158), (260, 206), (-4, 206)], (226, 164, 140), contour=(110, 64, 84), ep=1)
    M = [(92, 160), (92, 40), (246, 34), (246, 160)]; t.forme(M, (255, 226, 194), contour=(130, 80, 86), ep=1.4); t.forme([(88, 41), (88, 35), (250, 28), (250, 35)], (190, 104, 92), contour=(110, 60, 70), ep=1.1)       # le grand mur
    N = (74, 46, 96)
    def lapin(x, y, k, s, oreille):
        X = lambda a: x + s * a * k                                                                                                # noqa: E731
        t.forme(lisse([(X(-20), y + 24 * k), (X(-17), y + 4 * k), (X(-4), y - 6 * k), (X(4), y - 14 * k), (X(14), y - 17 * k), (X(24), y - 9 * k), (X(22), y), (X(12), y + 4 * k), (X(12), y + 24 * k)], 8), N, contour=None)
        t.forme(lisse([(X(5), y - 13 * k), (X(-2), y - 28 * k), (X(-2), y - (36 + oreille) * k), (X(4), y - 34 * k), (X(12), y - 15 * k)], 8), N, contour=None); t.forme(lisse([(X(11), y - 15 * k), (X(9), y - 30 * k), (X(13), y - 37 * k), (X(18), y - 28 * k), (X(18), y - 14 * k)], 8), N, contour=None)
        t.forme(ellipse_pts(X(17), y - 10 * k, 1.5 * k, 1.8 * k, 12), (255, 226, 194), contour=None); t.forme(ellipse_pts(X(-20), y + 14 * k, 5 * k, 5 * k, 16), N, contour=None)
    lapin(136, 104, 1.25, 1, 0); lapin(208, 104, 1.25, -1, 15)
    def petit(x, h, c, ch, bras=0):                                                                                                 # les gens, et leurs ombres longues
        t.forme([(x - 4, 192), (x + 5, 192), (x + 5 + h * 1.5, 200), (x - 2 + h * 1.5, 203)], (120, 70, 108), contour=None, opacite=.75)
        t.forme(lisse_ouvert([(x - 6, 193), (x - 5, 193 - h * .62), (x, 193 - h * .7), (x + 5, 193 - h * .62), (x + 6, 193)], 7), c, contour=(56, 32, 60), ep=1); t.forme(ellipse_pts(x, 193 - h * .84, h * .15 + 1.6, h * .16 + 1.6, 18), ch, contour=(56, 32, 60), ep=1)
        if bras: capsule(t, (x + 3, 193 - h * .55), (x + 11, 193 - h * .9), 2, c, (56, 32, 60), .8)
    petit(112, 24, (232, 184, 76), (206, 128, 62), 1); petit(60, 36, (46, 48, 88), (240, 128, 168)); petit(74, 38, (46, 48, 88), (232, 232, 240)); petit(26, 37, (40, 40, 66), (34, 28, 44)); petit(92, 33, (46, 48, 88), (238, 130, 50))
    vignette(t, .22)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("omb_vue", omb_vue, "Chapitre 5, monde 3 : le Quartier de Midi (PROPOSITION)"),
    ("omb_elina", omb_elina, "Chapitre 5, monde 3 : Élina protège l'enfant (événement : DidiKaria)"),
    ("omb_soir", omb_soir, "Chapitre 5, monde 3 : le premier soir (PROPOSITION)"),
]


def sng_vue():
    """Chapitre 5, monde 4 : une maison sur un nuage, toutes fenêtres allumées (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(931)
    degrade(sc, (28, 22, 66), (122, 92, 160)); etoiles(t, 90, 120, 98); L = ellipse_pts(206, 40, 22, 22, 34); t.lueur(L, (90, 84, 60), 34, 1.1); t.forme(L, (255, 244, 206), contour=None); t.forme(ellipse_pts(214, 35, 19, 19, 34), (52, 42, 96), contour=None)
    nuages_bande(t, 150, 15, (150, 128, 190), (190, 168, 222), rnd)
    O, M, M2, TO = (54, 36, 70), (240, 222, 196), (208, 184, 172), (74, 88, 160)
    def corps(x0, x1, y0, y1): t.forme([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], M, contour=O, ep=1.2); t.forme([(x1 - (x1 - x0) * .2, y1), (x1 - (x1 - x0) * .2, y0), (x1, y0), (x1, y1)], M2, contour=None); t.trait([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], O, 1.2)
    def toit(x0, x1, y, h):
        t.forme(lisse_ouvert([(x0 - 6, y + 2), ((x0 * 3 + x1) / 4, y - h * .55), ((x0 + x1) / 2 + 3, y - h)], 8) + lisse_ouvert([((x0 + x1) / 2 + 3, y - h), ((x0 + x1 * 3) / 4, y - h * .5), (x1 + 6, y + 2)], 8), TO, contour=O, ep=1.3)
        for k in range(1, 4): t.trait([(x0 + (x1 - x0) * k * .11, y - h * k * .2), (x1 - (x1 - x0) * k * .11, y - h * k * .2)], (110, 126, 200), .8)
        t.forme(ellipse_pts((x0 + x1) / 2 + 4, y - h - 2, 4.4, 4.4, 16), (250, 248, 255), contour=O, ep=.9)
    for a in ((36, 78, 104, 160, 30), (178, 220, 104, 160, 30), (78, 178, 82, 164, 44), (106, 150, 54, 84, 30)): corps(a[0], a[1], a[2], a[3]); toit(a[0], a[1], a[2], a[4])
    F = [(x, y) for x in (46, 62) for y in (116, 136)] + [(x, y) for x in (188, 206) for y in (116, 136)] + [(x, y) for x in (92, 110, 146, 164) for y in (96, 118, 140)] + [(120, 66), (136, 66)]
    for (x, y) in F: v = [(x - 4.6, y + 7), (x - 4.6, y), (x, y - 4), (x + 4.6, y), (x + 4.6, y + 7)]; t.lueur(v, (110, 70, 20), 8, .8); sc.marquer_lueur(t.forme(v, (255, 222, 130), contour=O, ep=.8)); t.trait([(x, y - 3), (x, y + 7)], (170, 110, 60), .7)
    t.forme([(120, 164), (120, 142), (128, 134), (136, 142), (136, 164)], (150, 92, 60), contour=O, ep=1.1); t.forme(ellipse_pts(133, 153, 1.2, 1.2, 8), (255, 220, 120), contour=None)
    nuages_bande(t, 170, 13, (196, 176, 226), (232, 218, 244), rnd, 30); nuages_bande(t, 190, 14, (224, 208, 240), (250, 242, 252), rnd, 34)
    for (x, y, r) in ((30, 60, 4), (22, 48, 3), (16, 38, 2.2)): t.trait([(x - r, y - r), (x + r, y - r), (x - r, y + r), (x + r, y + r)], (214, 200, 244), 1.2)
    vignette(t, .25)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def sng_porte():
    """Kaël tient la porte (événement : DidiKaria ; mise en scène : PROPOSITION). On ne montre pas la blessure."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(932)
    degrade(sc, (24, 10, 46), (74, 34, 108))
    for k in range(15): x = k * 19 - 6; t.forme(lisse_ouvert([(x, -4), (x + rnd.uniform(-8, 8), 50), (x + rnd.uniform(-4, 14), 110), (x + 6, 200)], 8) + [(x + 12, 200), (x + 14, -4)], (50, 22, 80) if k % 2 else (94, 46, 134), contour=None, opacite=.55)          # le rêve qui se replie
    A = ellipse_pts(128, 86, 92, 84, 60); t.lueur(A, (40, 90, 190), 30, 1.4); t.forme(A, (18, 34, 92), contour=(150, 210, 255), ep=3)
    for k in range(4): t.trait(ellipse_pts(128, 86, 82 - k * 13, 75 - k * 12, 50), (60 + k * 20, 120 + k * 22, 220), 1)
    for a in (.5, 1.1, 2.1, 2.7, 3.7, 5.4):                                                                       # il se fend
        p = [(128 + 92 * math.cos(a), 86 + 84 * math.sin(a))]
        for q in range(4): p.append((p[-1][0] - 11 * math.cos(a + rnd.uniform(-.8, .8)), p[-1][1] - 11 * math.sin(a + rnd.uniform(-.8, .8))))
        t.trait(p, (240, 250, 255), 1.6)
    buste_p(t, PERSO["Kaël"], "colere", 128, 128)
    VE, VO, PE = (42, 46, 84), (18, 18, 42), (244, 214, 200)
    for s in (-1, 1):
        capsule(t, (128 + s * 46, 184), (128 + s * 74, 150), 10, VE, VO, 1.3); capsule(t, (128 + s * 74, 150), (128 + s * 88, 112), 8, VE, VO, 1.3); t.forme(ellipse_pts(128 + s * 90, 103, 6.4, 7, 18), PE, contour=(110, 66, 66), ep=1)
        for k in range(4): capsule(t, (128 + s * (86 + k * 3), 99), (128 + s * (84 + k * 4.4), 89 + abs(k - 1.5)), 1.9, PE, (110, 66, 66), .8)
        H_ = ellipse_pts(128 + s * 91, 94, 13, 13, 24); t.lueur(H_, (60, 130, 220), 12, 1.3)
    for _ in range(30): x, y = rnd.uniform(10, 246), rnd.uniform(6, 150); sc.marquer_lueur(t.forme(ellipse_pts(x, y, .9, .9, 8), (190, 230, 255), contour=None))
    vignette(t, .4)
    return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def sng_matin():
    """Une fenêtre ouverte, et le douzième cerf-volant (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(933)
    degrade(sc, (250, 214, 178), (232, 180, 160)); O = (110, 64, 60)
    C = [(52, 164), (52, 16), (204, 16), (204, 164)]
    for y in range(16, 164, 2): u = (y - 16) / 148; t.forme([(52, y), (204, y), (204, y + 2.4), (52, y + 2.4)], tuple(int(a + (b - a) * u) for a, b in zip((112, 182, 240), (255, 232, 196))), contour=None)
    S = ellipse_pts(78, 128, 15, 15, 30); t.lueur(S, (120, 90, 40), 34, 1.2); sc.marquer_lueur(t.forme(S, (255, 246, 206), contour=None))
    for (x, y, r) in ((92, 58, 11), (108, 62, 8), (80, 63, 8), (176, 112, 10), (190, 116, 8), (162, 117, 8)): t.forme(ellipse_pts(x, y, r * 1.7, r * .62, 22), (255, 252, 246), contour=None, opacite=.9)
    t.forme(lisse_ouvert([(52, 150), (96, 140), (150, 148), (204, 138)], 8) + [(204, 164), (52, 164)], (126, 176, 120), contour=None)
    K = [(150, 30), (174, 52), (154, 90), (132, 54)]; t.forme(K, (226, 50, 62), contour=(110, 20, 40), ep=1.4); t.forme([(150, 30), (153, 52), (132, 54)], (248, 110, 104), contour=None); t.forme([(153, 52), (174, 52), (154, 90)], (190, 34, 54), contour=None); t.trait([(150, 30), (154, 90)], (110, 20, 40), 1); t.trait([(132, 54), (174, 52)], (110, 20, 40), 1)
    Q = lisse_ouvert([(154, 90), (164, 104), (150, 116), (162, 130)], 8); t.trait(Q, (120, 60, 60), .9)
    for (x, y) in ((161, 100), (154, 112), (157, 124)): t.forme([(x - 5, y - 3), (x, y), (x - 5, y + 3)], (250, 210, 90), contour=(130, 80, 40), ep=.6); t.forme([(x + 5, y - 3), (x, y), (x + 5, y + 3)], (250, 210, 90), contour=(130, 80, 40), ep=.6)
    t.trait(lisse_ouvert([(153, 53), (130, 92), (112, 140), (108, 164)], 10), (130, 90, 90), .7)
    B = (176, 112, 74)
    for (a, b, c, d) in ((44, 8, 212, 17), (44, 8, 54, 172), (202, 8, 212, 172), (125, 16, 131, 164), (36, 162, 220, 174)): t.forme([(a, b), (c, b), (c, d), (a, d)], B, contour=O, ep=1.1)
    for s in (0, 1):                                                                                              # les rideaux, soulevés par le vent
        X = (lambda u: 40 + u) if not s else (lambda u: 216 - u)                                                    # noqa: E731
        t.forme(lisse_ouvert([(X(-26), 4), (X(30), 4), (X(20), 50), (X(34 + 8 * s), 104), (X(16), 158), (X(-24), 168)], 8), (252, 244, 236), contour=(196, 160, 150), ep=1)
        for u in (-12, 2, 14): t.trait_effile(lisse_ouvert([(X(u), 6), (X(u - 4), 60), (X(u + 5), 110), (X(u - 6), 158)], 8), (222, 196, 190), 1.6, .6)
    t.forme([(-4, 174), (260, 174), (260, 206), (-4, 206)], (150, 92, 64), contour=O, ep=1)
    t.forme(lisse_ouvert([(166, 160), (168, 178), (178, 183), (190, 178), (192, 160)], 7), (250, 250, 255), contour=(90, 80, 110), ep=1.1); t.trait(ellipse_pts(195, 168, 4.6, 5, 16), (90, 80, 110), 1.6); t.forme(ellipse_pts(179, 160, 13, 3.2, 24), (246, 226, 190), contour=(90, 80, 110), ep=1)
    for (x, d) in ((174, 0), (184, 3)): t.trait(lisse_ouvert([(x, 156), (x + 4, 146 - d), (x - 3, 137 - d), (x + 2, 126 - d)], 8), (255, 255, 255), 1.6)
    vignette(t, .15)
    return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


CINEMATIQUES += [
    ("sng_vue", sng_vue, "Chapitre 5, monde 4 : la Maison des Songes (PROPOSITION)"),
    ("sng_porte", sng_porte, "Chapitre 5, monde 4 : Kaël tient la porte (événement : DidiKaria)"),
    ("sng_matin", sng_matin, "Chapitre 5, monde 4 : le douzième cerf-volant (PROPOSITION)"),
]


def pt(t, x, sol, h, veste, chev, long=0, peau=None, assis=False):
    """Un petit personnage, de dos (ou de face si « peau »)."""
    O = (34, 24, 44); w = h * .16
    if not assis:
        for s in (-1, 1): t.forme([(x + s * w * .15, sol), (x + s * w * .15, sol - h * .4), (x + s * w * .8, sol - h * .4), (x + s * w * .75, sol)], (52, 52, 72), contour=O, ep=.7)
    b = sol if assis else sol - h * .36
    t.forme(lisse_ouvert([(x - w, b), (x - w * 1.05, sol - h * .66), (x - w * .5, sol - h * .75), (x + w * .5, sol - h * .75), (x + w * 1.05, sol - h * .66), (x + w, b)], 7), veste, contour=O, ep=.9)
    if peau: t.forme(ellipse_pts(x, sol - h * .87, h * .1, h * .11, 22), peau, contour=O, ep=.8)
    r = h * .115
    if long and peau:
        t.forme(lisse_ouvert([(x - r * 1.2, sol - h * (.86 - long * .42)), (x - r * 1.35, sol - h * .88), (x, sol - h * 1.02), (x + r * 1.35, sol - h * .88), (x + r * 1.2, sol - h * (.86 - long * .42))], 8), chev, contour=O, ep=.9)
        t.forme(ellipse_pts(x, sol - h * .87, h * .085, h * .1, 22), peau, contour=O, ep=.6); t.forme(lisse_ouvert([(x - r, sol - h * .87), (x - r * .9, sol - h * .96), (x, sol - h), (x + r * .9, sol - h * .96), (x + r, sol - h * .87), (x + r * .3, sol - h * .93)], 6), chev, contour=None)
    elif long: t.forme(lisse_ouvert([(x - r * 1.1, sol - h * (.86 - long * .42)), (x - r * 1.25, sol - h * .88), (x, sol - h * 1.01), (x + r * 1.25, sol - h * .88), (x + r * 1.1, sol - h * (.86 - long * .42))], 8), chev, contour=O, ep=.9)
    elif peau: t.forme(lisse_ouvert([(x - r * 1.05, sol - h * .86), (x - r * 1.1, sol - h * .95), (x, sol - h * 1.01), (x + r * 1.1, sol - h * .95), (x + r * 1.05, sol - h * .86), (x + r * .4, sol - h * .93), (x - r * .4, sol - h * .92)], 7), chev, contour=O, ep=.8)
    else: t.forme(ellipse_pts(x, sol - h * .88, r * 1.08, r * 1.15, 24), chev, contour=O, ep=.9)


JA_V, JA_S, JA_A, JA_N, JA_C = (46, 52, 104), (86, 52, 32), (204, 40, 56), (232, 232, 242), (190, 140, 84)


def marronnier(t, x, base, h, rnd, C=((86, 128, 62), (120, 156, 70), (196, 140, 60))):
    t.forme(lisse_ouvert([(x - h * .09, base), (x - h * .05, base - h * .3), (x - h * .07, base - h * .55), (x + h * .07, base - h * .55), (x + h * .05, base - h * .3), (x + h * .1, base)], 8), (104, 70, 50), contour=(50, 32, 32), ep=1.1)
    for k in range(34):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0, 1) ** .6; r = h * rnd.uniform(.11, .17)
        r *= .45 if k >= 19 else 1; t.forme(ellipse_pts(x + math.cos(a) * d * h * .36, base - h * .72 + math.sin(a) * d * h * .24, r, r * .82, 20), C[0] if k < 9 else C[1] if k < 19 else C[2], contour=(56, 70, 44) if k < 9 else None, ep=.8)


def banc_trois(t, x, y, w, lettres="SAN", fleurs=0, rnd=None):
    B, O = (156, 104, 64), (62, 38, 34)
    for s in (-1, 1): t.forme([(x + s * w * .42 - 2, y + 15), (x + s * w * .42 - 2, y), (x + s * w * .42 + 2, y), (x + s * w * .42 + 2, y + 15)], (90, 60, 48), contour=O, ep=.8)
    t.forme([(x - w / 2, y - 15), (x + w / 2, y - 15), (x + w / 2, y - 4), (x - w / 2, y - 4)], B, contour=O, ep=1); t.forme([(x - w / 2 - 2, y), (x + w / 2 + 2, y), (x + w / 2 + 2, y + 5), (x - w / 2 - 2, y + 5)], (180, 124, 78), contour=O, ep=1)
    d = ImageDraw.Draw(t.img); F = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", int(n * t.k))                          # noqa: E731
    for k, l in enumerate(lettres[:3]): d.text(((x - w * .28 + k * w * .28) * t.k, (y - 9.5) * t.k), l, fill=(72, 42, 34), font=F(w * .11), anchor="mm")
    if len(lettres) > 3: d.text((x * t.k, (y + 2.6) * t.k), lettres[3], fill=(72, 42, 34), font=F(w * .07), anchor="mm")
    for k in range(fleurs):
        a, b = x + rnd.uniform(-w / 2, w / 2), y - rnd.uniform(-1, 5); t.trait([(a, b), (a + rnd.uniform(-3, 3), b + 6)], (80, 130, 80), .7)
        for q in range(5): t.forme(ellipse_pts(a + 1.7 * math.cos(q * 1.257), b + 1.7 * math.sin(q * 1.257), 1.2, 1.2, 8), rnd.choice([(255, 255, 255), (255, 226, 236), (250, 240, 200)]), contour=None)
        t.forme(ellipse_pts(a, b, .9, .9, 8), (240, 190, 70), contour=None)


def barreaux(t, x0, x1, y0, y1, c=(30, 28, 44), pas=14, ep=2.4):
    for k in range(int((x1 - x0) / pas) + 1): x = x0 + k * pas; t.trait([(x, y0), (x, y1)], c, ep); t.forme([(x - ep * 1.4, y0), (x, y0 - 9), (x + ep * 1.4, y0)], (200, 160, 80), contour=c, ep=.7)
    for y in (y0 + 10, y1 - 14): t.trait([(x0 - 4, y), (x1 + 4, y)], c, ep)


def jad_carnet():
    """Un petit carnet vert, sur un lit fait au carré (carnet de Côme : validé ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(941)
    degrade(sc, (34, 40, 74), (70, 66, 96)); t.forme([(150, -4), (232, -4), (232, 74), (150, 74)], (120, 150, 210), contour=(40, 34, 60), ep=3); t.lueur(ellipse_pts(206, 26, 12, 12, 24), (120, 120, 90), 16, 1.2); t.forme(ellipse_pts(206, 26, 9, 9, 24), (250, 250, 230), contour=None)
    for a, b in (((191, -4), (191, 74)), ((150, 36), (232, 36))): t.trait([a, b], (40, 34, 60), 2.6)
    t.forme([(150, 74), (232, 74), (176, 204), (20, 204)], (150, 176, 226), contour=None, opacite=.2)
    t.forme([(-4, 112), (260, 96), (260, 204), (-4, 204)], (96, 60, 66), contour=(44, 26, 44), ep=1.3); t.forme([(-4, 104), (260, 88), (260, 116), (-4, 134)], (214, 214, 232), contour=(80, 76, 110), ep=1.2)
    for k in range(3): t.trait([(-4, 150 + k * 20), (260, 132 + k * 21)], (176, 140, 84), 1.4)
    C = [(74, 122), (170, 110), (190, 170), (88, 186)]; t.forme([(78, 128), (176, 116), (196, 177), (92, 194)], (30, 20, 36), contour=None, opacite=.5); t.forme([(88, 186), (190, 170), (191, 176), (90, 192)], (240, 234, 216), contour=(60, 60, 60), ep=.8)
    t.forme(C, (58, 122, 88), contour=(20, 52, 42), ep=1.6); t.forme([(74, 122), (86, 120.5), (101, 184), (88, 186)], (40, 92, 68), contour=None); E_ = [(108, 132), (156, 126), (161, 142), (112, 148)]; t.forme(E_, (250, 244, 224), contour=(20, 52, 42), ep=.9)
    im = Image.new("RGBA", (60 * t.k, 20 * t.k), (0, 0, 0, 0)); ImageDraw.Draw(im).text((30 * t.k, 10 * t.k), "Côme", fill=(50, 50, 90, 255), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", int(12 * t.k)), anchor="mm")
    im = im.rotate(7, resample=Image.BICUBIC); t.img.paste(im, (int(104 * t.k), int(127 * t.k)), im)
    t.trait(lisse_ouvert([(150, 172), (156, 184), (152, 198)], 6), (200, 60, 70), 2.4); t.trait([(196, 128), (222, 150)], (230, 180, 70), 3.4); t.trait([(222, 150), (226, 154)], (50, 40, 50), 2)
    for _ in range(26): x, y = rnd.uniform(110, 230), rnd.uniform(20, 150); t.forme(ellipse_pts(x, y, .8, .8, 8), (220, 226, 255), contour=None, opacite=.7)
    vignette(t, .4); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def jad_vue():
    """L'École de Magie, à la fin d'un été (aspect de l'école : celui de l'introduction ; le banc : PROPOSITION)."""
    sc = Scene(320, 4); t = sc.t; rnd = random.Random(942)
    degrade(sc, (104, 172, 236), (255, 236, 196))
    for (x, y) in ((40, 30), (130, 18), (250, 38), (300, 22)):
        for j in range(5): t.flou_couche(ellipse_pts(x + j * 9, y - (j % 2) * 4, 13, 6), (255, 255, 255), 2.2, .7)
    t.forme(lisse_ouvert([(-4, 128), (80, 112), (170, 120), (250, 108), (324, 122)], 10) + [(324, 204), (-4, 204)], (150, 196, 130), contour=None)
    ecole(t, 190, 136, 1.32); t.forme(lisse_ouvert([(-4, 146), (100, 138), (200, 142), (324, 134)], 10) + [(324, 204), (-4, 204)], (110, 168, 88), contour=None); t.forme([(176, 138), (204, 138), (250, 204), (130, 204)], (226, 200, 158), contour=None)
    marronnier(t, 52, 176, 128, rnd); banc_trois(t, 62, 176, 66)
    pt(t, 44, 178, 40, JA_V, JA_S, assis=True); pt(t, 63, 178, 42, JA_V, JA_A, assis=True); pt(t, 82, 178, 41, JA_V, JA_N, long=1, assis=True)
    for (x, s, h, c) in ((150, 160, 20, (60, 50, 60)), (160, 162, 20, (220, 170, 90)), (222, 158, 18, (40, 40, 60)), (270, 172, 24, (180, 90, 60)), (120, 184, 28, JA_C)): pt(t, x, s, h, JA_V, c, peau=(250, 220, 200))
    for _ in range(34): x, y = rnd.uniform(0, 320), rnd.uniform(60, 190); t.forme(ellipse_pts(x, y, 1.7, .9, 8), rnd.choice([(236, 160, 60), (220, 110, 50), (250, 210, 110)]), contour=None)
    vignette(t, .15); return sc, dict(pan=1, particules=PART_POUSSIERE, pulse=0)


def jad_soupe():
    """Il pleut de la soupe pendant onze secondes (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(943)
    degrade(sc, (250, 180, 90), (214, 110, 60)); c0 = (128, 58)
    for k in range(18): a = k * .349 + .1; t.forme([(c0[0], c0[1]), (c0[0] + 260 * math.cos(a - .08), c0[1] + 260 * math.sin(a - .08)), (c0[0] + 260 * math.cos(a + .08), c0[1] + 260 * math.sin(a + .08))], (255, 226, 130), contour=None, opacite=.6)
    P_ = [(c0[0] + (62 if k % 2 else 34) * math.cos(k * .2618) * rnd.uniform(.85, 1.25), c0[1] + (46 if k % 2 else 25) * math.sin(k * .2618) * rnd.uniform(.85, 1.25)) for k in range(24)]; t.forme(P_, (255, 246, 200), contour=(230, 90, 40), ep=3)
    t.forme(ellipse_pts(128, 62, 26, 15, 30), (92, 96, 120), contour=(40, 36, 60), ep=1.6); t.forme(ellipse_pts(128, 54, 26, 6, 30), (250, 150, 60), contour=(40, 36, 60), ep=1.3); t.forme([(170, 22), (188, 14), (196, 30), (178, 36)], (120, 124, 150), contour=(40, 36, 60), ep=1.3)
    buste_p(t, PERSO["Seth élève"], "sourire", 58, 104); buste_p(t, PERSO["Angel élève"], "surpris", 134, 104); buste_p(t, PERSO["Nox élève"], "neutre", 212, 100)
    t.trait([(238, 178), (222, 66)], (60, 44, 60), 3); t.forme(lisse_ouvert([(166, 88), (176, 58), (214, 44), (250, 56), (262, 84)], 9) + [(246, 80), (230, 86), (214, 78), (198, 87), (182, 81)], (74, 48, 110), contour=(30, 20, 50), ep=1.6); [t.trait([(216, 46), (x, y)], (110, 78, 150), 1) for x, y in ((182, 81), (214, 78), (246, 80))]
    for _ in range(60):
        x, y = rnd.uniform(2, 254), rnd.uniform(0, 186)
        if 172 < x and 84 < y: continue
        r = rnd.uniform(1.4, 4); t.forme(lisse([(x, y - r * 2), (x + r, y), (x, y + r), (x - r, y)], 6), rnd.choice([(255, 150, 50), (250, 120, 40), (120, 180, 80)]), contour=(180, 70, 30), ep=.6)
    vignette(t, .12); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def jad_serment():
    """Trois dos, sur un toit encore chaud (amitié : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(944)
    degrade(sc, (16, 22, 66), (84, 88, 156)); etoiles(t, 150, 132, 99); L = ellipse_pts(128, 78, 50, 50, 50); t.lueur(L, (80, 84, 90), 60, 1.2); t.forme(L, (250, 246, 222), contour=None); [t.forme(ellipse_pts(x, y, r, r * .9, 18), (232, 226, 200), contour=None) for x, y, r in ((108, 62, 9), (148, 90, 12), (124, 104, 6), (150, 58, 5))]
    for k in range(12): x = 10 + k * 22; h = 8 + (k * 37) % 17; t.forme([(x - 9, 168), (x - 9, 158 - h), (x, 150 - h), (x + 9, 158 - h), (x + 9, 168)], (40, 44, 92), contour=None); sc.marquer_lueur(t.forme([(x - 2, 162), (x - 2, 158), (x + 2, 158), (x + 2, 162)], (255, 214, 120), contour=None)) if k % 3 else None
    t.forme([(-4, 206), (-4, 172), (128, 152), (260, 172), (260, 206)], (58, 64, 118), contour=(24, 24, 56), ep=1.6)
    for j in range(5):
        for k in range(17): x = -4 + k * 17 + (j % 2) * 8; y = 156 + j * 10 + abs(x - 128) * .15; t.trait(lisse_ouvert([(x - 7, y), (x, y + 6), (x + 7, y)], 5), (92, 98, 160), .9)
    pt(t, 88, 164, 78, JA_V, JA_S, assis=True); pt(t, 128, 160, 82, JA_V, JA_A, assis=True); pt(t, 170, 164, 80, JA_V, JA_N, long=1, assis=True)
    capsule(t, (99, 122), (110, 92), 3.4, JA_V, (34, 24, 44), .9); capsule(t, (128, 116), (119, 93), 3.4, JA_V, (34, 24, 44), .9); capsule(t, (158, 122), (128, 94), 3.4, JA_V, (34, 24, 44), .9)
    for (x, y) in ((110, 87), (119, 85), (128, 88)): t.forme(ellipse_pts(x, y, 6, 4.4, 18), (236, 170, 84), contour=(130, 74, 40), ep=1); t.forme(ellipse_pts(x - 1, y - 2, 3, 1.4, 12), (255, 222, 150), contour=None)
    vignette(t, .28); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def jad_loin():
    """Sur le toit d'en face, quelqu'un, trop loin (demande : DidiKaria, « l'apercevoir de loin »)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(945)
    degrade(sc, (18, 24, 70), (104, 100, 160)); etoiles(t, 110, 100, 100)
    for k in range(4): t.flou_couche(ellipse_pts(40 + k * 60, 96 + k * 5, 60, 6), (130, 130, 190), 5, .5)
    t.forme([(150, 206), (150, 118), (196, 88), (246, 118), (246, 206)], (44, 48, 98), contour=(20, 22, 54), ep=1.5); t.forme([(142, 121), (196, 84), (254, 121), (246, 124), (196, 92), (150, 124)], (74, 82, 146), contour=(20, 22, 54), ep=1.2)
    for (x, y) in ((168, 140), (196, 140), (224, 140), (168, 168), (224, 168)): t.forme([(x - 5, y + 9), (x - 5, y - 3), (x, y - 8), (x + 5, y - 3), (x + 5, y + 9)], (30, 32, 72), contour=(90, 96, 160), ep=.8)
    N = (14, 14, 34); X, Y = 196, 88                                                                                       # rien qu'une silhouette
    t.forme(lisse_ouvert([(X - 5, Y + 2), (X - 5, Y - 14), (X - 2, Y - 18), (X + 2, Y - 18), (X + 5, Y - 14), (X + 5, Y + 2)], 6), N, contour=None); t.forme(ellipse_pts(X, Y - 22, 4.2, 4.6, 18), N, contour=None)
    t.forme([(X + 6, Y - 20), (X + 16, Y - 12), (X + 9, Y + 1), (X + 2, Y - 9)], (120, 40, 60), contour=N, ep=.9); t.trait([(X + 6, Y - 20), (X + 9, Y + 1)], N, .9); t.trait(lisse_ouvert([(X + 9, Y + 1), (X + 17, Y + 5), (X + 13, Y + 13)], 6), (150, 90, 110), .8); t.trait([(X + 8, Y - 14), (X + 14, Y - 7)], (30, 20, 40), 1)
    t.forme([(-4, 206), (-4, 158), (58, 142), (112, 206)], (58, 64, 118), contour=(24, 24, 56), ep=1.6)                    # notre toit, et une main levée
    capsule(t, (20, 206), (40, 158), 9, JA_V, (24, 20, 40), 1.4); capsule(t, (40, 158), (47, 128), 7, JA_V, (24, 20, 40), 1.4); t.forme(ellipse_pts(49, 118, 6.4, 7, 18), (206, 156, 122), contour=(70, 40, 40), ep=1.1)
    for k in range(4): capsule(t, (45 + k * 2.8, 113), (42 + k * 5, 102 + abs(k - 1.5) * 1.6), 1.8, (206, 156, 122), (70, 40, 40), .9)
    vignette(t, .35); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def jad_miroir():
    """Son reflet sourit. Pas lui (Vitae : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(946)
    degrade(sc, (18, 16, 38), (44, 34, 62)); A = ellipse_pts(178, 88, 68, 96, 60); t.forme(ellipse_pts(178, 88, 76, 104, 60), (150, 112, 60), contour=(50, 34, 30), ep=2); t.forme(ellipse_pts(178, 88, 71, 99, 60), (220, 180, 100), contour=(80, 54, 40), ep=1.2); t.forme(A, (64, 20, 40), contour=(40, 20, 30), ep=1.6)
    t.lueur(ellipse_pts(178, 96, 44, 56, 40), (120, 20, 30), 34, 1.2); f = buste_p(t, PERSO["Angel élève"], "sourire", 178, 132, couleur_sort=(255, 30, 40), dy=-2)
    m = Image.new("L", t.img.size, 0); d = ImageDraw.Draw(m); d.ellipse([(178 - 68) * t.k, (88 - 96) * t.k, (178 + 68) * t.k, (88 + 96) * t.k], fill=255)
    for k in range(11):                                                                                                        # des racines, tout au bord du verre
        a = .5 + k * .57; x, y = 178 + 68 * math.cos(a), 88 + 96 * math.sin(a); p = [(x, y)]
        for q in range(4): p.append((p[-1][0] - 7 * math.cos(a + rnd.uniform(-.9, .9)), p[-1][1] - 8 * math.sin(a + rnd.uniform(-.9, .9))))
        t.trait_effile(lisse_ouvert(p, 6), (190, 30, 48), 3.4, .6)
    for s in ((132, 40, 150, 14), (138, 60, 162, 24)): t.trait([(s[0], s[1]), (s[2], s[3])], (255, 220, 220), 1.6)
    t.forme([(-4, 206), (-4, -4), (100, -4), (96, 206)], (14, 12, 30), contour=None, opacite=.4); buste_p(t, PERSO["Angel élève"], "neutre", 50, 118)
    vignette(t, .45); return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def jad_vitae():
    """Vitae, le démon « légendaire » (DidiKaria). Son allure (porcelaine, racines, un cœur qui n'est pas le sien, pas de bouche) : PROPOSITION."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(947)
    degrade(sc, (26, 4, 16), (92, 16, 36)); t.lueur(ellipse_pts(128, 92, 74, 80, 40), (120, 34, 36), 60, 1.2)
    for k in range(20):
        s = -1 if k % 2 else 1; x = 128 + s * rnd.uniform(60, 132); p = [(x, -6)]
        for q in range(7): p.append((p[-1][0] + rnd.uniform(-13, 13), p[-1][1] + 31))
        t.trait_effile(lisse_ouvert(p, 6), (120, 18, 36) if k % 3 else (170, 30, 46), rnd.uniform(4, 9), 1.5)
    PO_, OM, O = (248, 242, 240), (206, 190, 200), (70, 40, 60)
    t.forme(lisse([(128, 60), (156, 78), (180, 98), (188, 140), (196, 206), (60, 206), (68, 140), (76, 98), (100, 78)], 10), PO_, contour=O, ep=1.6); t.forme(lisse_ouvert([(156, 80), (180, 98), (188, 140), (196, 206), (168, 206), (164, 140)], 9), OM, contour=None, opacite=.7)
    for s in (-1, 1): t.trait_effile(lisse_ouvert([(128 + s * 12, 84), (128 + s * 30, 104), (128 + s * 34, 150), (128 + s * 24, 206)], 9), (186, 166, 180), 2.6, 1)
    t.forme([(120, 78), (121, 58), (135, 58), (136, 78)], PO_, contour=O, ep=1.2)
    F = lisse([(128, 8), (146, 16), (151, 36), (142, 58), (128, 70), (114, 58), (105, 36), (110, 16)], 10); t.forme(F, PO_, contour=O, ep=1.6); t.forme(lisse_ouvert([(140, 14), (151, 36), (142, 58), (130, 69), (138, 40)], 8), OM, contour=None, opacite=.7)
    for s in (-1, 1):
        e = ellipse_pts(128 + s * 9, 37, 6, 2.6, 18); t.lueur(e, (255, 120, 60), 9, 1.8); sc.marquer_lueur(t.forme(e, (255, 244, 206), contour=(170, 60, 50), ep=.8)); t.trait_effile(lisse_ouvert([(128 + s * 3, 29), (128 + s * 10, 27), (128 + s * 18, 31)], 6), (150, 110, 124), 1.4, .5)
    t.trait([(127, 40), (125.6, 48), (128, 49.6)], (180, 150, 164), .9)                                                       # et pas de bouche
    for k in range(9):                                                                                                       # la couronne
        a = math.pi * (1.06 + k * .11); x, y = 128 + 20 * math.cos(a), 26 + 17 * math.sin(a); p = [(x, y)]
        for q in range(4): p.append((p[-1][0] + 10 * math.cos(a) + rnd.uniform(-4, 4), p[-1][1] + 8 * math.sin(a) - 3))
        t.trait_effile(lisse_ouvert(p, 6), (70, 10, 26), 4.4, .8); t.trait_effile(lisse_ouvert(p, 6), (200, 40, 52), 2.4, .4)
    H_ = lisse([(125, 143), (112, 130), (110, 116), (117, 107), (127, 111), (134, 104), (143, 110), (144, 126), (135, 138)], 9); t.forme(ellipse_pts(128, 122, 24, 27, 30), (60, 8, 22), contour=O, ep=1.4); t.lueur(H_, (255, 90, 50), 20, 1.8); sc.marquer_lueur(t.forme(H_, (206, 26, 44), contour=(90, 6, 24), ep=1.4)); sc.marquer_lueur(t.forme(ellipse_pts(128, 122, 6, 8, 18), (255, 120, 70), contour=None)); [t.trait_effile(lisse_ouvert([(128 + a, 110), (128 + a * 1.6, 98), (128 + a * 3, 90)], 6), (190, 30, 46), 4, 1.4) for a in (-5, 2, 7)]
    for k in range(12):                                                                                                      # la porcelaine est fendue
        a = k * .5236 + .2; p = [(128 + 24 * math.cos(a), 122 + 27 * math.sin(a))]
        for q in range(3): p.append((p[-1][0] + 8 * math.cos(a + rnd.uniform(-.8, .8)), p[-1][1] + 8 * math.sin(a + rnd.uniform(-.8, .8))))
        t.trait_effile(p, (196, 40, 52), 1.8, .5)
    for s in (-1, 1):                                                                                                        # ses mains, et ceux qui parlent pour lui
        t.forme(lisse([(128 + s * 44, 96), (128 + s * 66, 118), (128 + s * 92, 140), (128 + s * 90, 154), (128 + s * 78, 176), (128 + s * 66, 160), (128 + s * 50, 140)], 9), (226, 212, 218), contour=O, ep=1.4); capsule(t, (128 + s * 82, 148), (128 + s * 91, 130), 4.6, PO_, O, 1.2)
        for q in range(4):
            x, y = 128 + s * (84 + q * 5), 126 - q * 1.2; capsule(t, (x, y), (x + s * 2, y - 12 + q), 1.7, PO_, O, .8); X, Y = 128 + s * (80 + q * 13), 164 + (q * 17) % 22
            t.trait(lisse_ouvert([(x + s * 2, y - 12 + q), (x + s * 8, y + 8), (X, Y - 8)], 6), (220, 50, 60), .9)
            if q % 2: t.forme(ellipse_pts(X, Y, 7, 8.4, 20), (232, 214, 196), contour=O, ep=1); [t.forme(ellipse_pts(X + z * 2.6, Y - 1.6, 1.3, 1.6, 8), (30, 10, 20), contour=None) for z in (-1, 1)]; t.forme(ellipse_pts(X, Y + 3.6, 2.8, 1.8, 12), (120, 20, 34), contour=None)
    pt(t, 128, 208, 46, JA_V, JA_A)
    vignette(t, .5); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def jad_depart():
    """Un soir, Angel quitte l'École de Magie (DidiKaria ; mise en scène : PROPOSITION, comme au chapitre 3)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(948)
    degrade(sc, (92, 62, 120), (255, 176, 106)); S_ = ellipse_pts(196, 112, 21, 21, 36); t.lueur(S_, (140, 90, 40), 50, 1.4); sc.marquer_lueur(t.forme(S_, (255, 240, 190), contour=None))
    for k in range(5): t.flou_couche(ellipse_pts(30 + k * 52, 46 + (k * 23) % 34, 34, 4), (255, 206, 170), 3, .7)
    t.forme(lisse_ouvert([(-4, 126), (60, 116), (140, 124), (200, 116), (260, 122)], 10) + [(260, 204), (-4, 204)], (120, 84, 104), contour=None); ecole(t, 56, 126, .72, nuit=True); t.forme(lisse_ouvert([(-4, 134), (90, 130), (180, 128), (260, 132)], 10) + [(260, 204), (-4, 204)], (92, 66, 88), contour=None)
    t.forme([(186, 129), (198, 129), (190, 204), (96, 204)], (236, 186, 132), contour=None)
    for x in (78, 226): t.forme([(x - 9, 206), (x - 9, 88), (x + 9, 88), (x + 9, 206)], (120, 92, 104), contour=(50, 34, 54), ep=1.6); t.forme([(x - 12, 89), (x - 12, 82), (x + 12, 82), (x + 12, 89)], (150, 118, 124), contour=(50, 34, 54), ep=1.2); t.forme(ellipse_pts(x, 74, 7, 7, 20), (150, 118, 124), contour=(50, 34, 54), ep=1.2)
    for k in range(6): t.trait([(88 + k * 5, 206 - k * 3), (88 + k * 5, 98 + k * 2)], (44, 32, 54), 2)                         # la grille, ouverte
    M = (74, 26, 50); t.forme([(150, 200), (170, 204), (116, 214), (100, 208)], (70, 40, 60), contour=None, opacite=.5)
    t.forme(lisse_ouvert([(136, 202), (140, 150), (148, 132), (158, 127), (168, 132), (176, 150), (182, 202)], 8), M, contour=(34, 14, 34), ep=1.4); t.forme(lisse_ouvert([(168, 134), (176, 150), (182, 202), (172, 202), (166, 150)], 7), (170, 74, 74), contour=None, opacite=.7); t.forme(ellipse_pts(158, 116, 10.5, 11.5, 26), JA_A, contour=(34, 14, 34), ep=1.3); [t.trait_effile(lisse_ouvert([(158 + q, 105), (156 + q * 1.3, 114), (158 + q, 126)], 5), (150, 70, 190), 2, .5) for q in (-5, 4)]
    t.forme(lisse([(174, 146), (190, 148), (193, 170), (177, 171)], 6), (150, 100, 60), contour=(60, 36, 34), ep=1.2); t.trait([(150, 134), (176, 150)], (100, 64, 44), 2)
    for _ in range(24): x, y = rnd.uniform(0, 256), rnd.uniform(60, 196); t.forme(ellipse_pts(x, y, 1.7, .9, 8), rnd.choice([(236, 140, 60), (220, 90, 60)]), contour=None)
    vignette(t, .3); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def jad_non():
    """« Non. » (Côme, son « Non » : validés ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(949)
    degrade(sc, (60, 44, 70), (150, 100, 84))
    for k in range(5): x = 22 + k * 53; t.forme([(x - 14, 96), (x - 14, 28), (x, 10), (x + 14, 28), (x + 14, 96)], (236, 170, 110), contour=(70, 44, 60), ep=1.8); t.trait([(x, 12), (x, 96)], (70, 44, 60), 1.4)
    for j in range(3):
        for k in range(15): x = 6 + k * 18 + (j % 2) * 9; y = 108 + j * 13; t.forme(ellipse_pts(x, y, 6, 6.6, 16), (70, 52, 78), contour=None); t.forme(lisse_ouvert([(x - 9, y + 16), (x - 6, y + 7), (x + 6, y + 7), (x + 9, y + 16)], 5), (60, 46, 72), contour=None)
    L = ellipse_pts(128, 116, 52, 74, 40); t.lueur(L, (110, 90, 50), 36, 1.1); t.forme([(-4, 178), (260, 178), (260, 206), (-4, 206)], (150, 96, 62), contour=(60, 36, 40), ep=1.5)
    pt(t, 128, 180, 56, (90, 96, 150), (140, 90, 50), peau=(250, 220, 200)); f = buste_p(t, PERSO["Côme"], "colere", 128, 122)
    for s in (-1, 1): capsule(t, (128 + s * 40, 176), (128 + s * 76, 148), 8.4, JA_V, (24, 20, 48), 1.3); t.forme(ellipse_pts(128 + s * 85, 141, 6, 6.6, 18), (250, 220, 200), contour=(110, 70, 70), ep=1.1); [capsule(t, (128 + s * (86 + q * 1.6), 137), (128 + s * (89 + q * 4), 127 + q * 2.4), 1.7, (250, 220, 200), (110, 70, 70), .8) for q in range(4)]
    t.forme(lisse_ouvert([(188, 208), (196, 168), (206, 150), (204, 128), (216, 112), (234, 110), (246, 124), (244, 150), (258, 166), (264, 208)], 9), (30, 26, 44), contour=(12, 10, 24), ep=1.6); t.forme(lisse_ouvert([(200, 176), (202, 128), (216, 110), (234, 108), (248, 126), (252, 178), (240, 168), (226, 180), (212, 168)], 9), (206, 204, 222), contour=(60, 50, 80), ep=1.5)
    for k in range(4): t.trait_effile(lisse_ouvert([(206 + k * 11, 132), (204 + k * 12, 152), (208 + k * 10, 172)], 6), (166, 162, 190), 1.6, .6)
    t.trait(lisse_ouvert([(206, 190), (180, 176), (154, 186), (136, 170)], 9), (176, 90, 240), 1.3)
    vignette(t, .4); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def jad_lampe():
    """Une petite lampe, et quelqu'un qui attend dans le noir (événement : DidiKaria ; mise en scène : PROPOSITION). On ne montre rien d'autre."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(950)
    degrade(sc, (8, 10, 28), (26, 28, 58)); t.forme(ellipse_pts(214, 30, 9, 9, 24), (214, 220, 240), contour=None); etoiles(t, 26, 60, 101)
    t.forme([(-4, 164), (260, 164), (260, 206), (-4, 206)], (22, 22, 44), contour=None)
    for k in range(9): t.trait([(128 + (k - 4) * 20, 164), (128 + (k - 4) * 46, 206)], (34, 34, 62), 1)
    LU = ellipse_pts(92, 170, 66, 20, 40); t.lueur(LU, (130, 84, 30), 30, 1.2); t.forme(LU, (110, 74, 48), contour=None, opacite=.55); t.lueur(ellipse_pts(92, 130, 34, 44, 34), (110, 70, 26), 34, 1)
    pt(t, 96, 176, 72, JA_V, JA_C, peau=(252, 222, 196))
    for s in (-1, 1): t.forme(ellipse_pts(96 + s * 3.4, 113.6, 3, 3, 16), (230, 240, 250), contour=(70, 60, 70), ep=.9)
    t.trait([(95, 113.6), (97, 113.6)], (70, 60, 70), .9); capsule(t, (86, 132), (74, 146), 3, JA_V, (34, 24, 44), .9)
    B = [(66, 158), (68, 149), (80, 149), (82, 158)]; t.trait(ellipse_pts(74, 146, 5, 5, 16), (190, 130, 70), 1.2); v = ellipse_pts(74, 153, 4.4, 5, 16); t.lueur(v, (255, 170, 60), 14, 1.8); sc.marquer_lueur(t.forme(v, (255, 236, 160), contour=(140, 80, 40), ep=1)); t.forme([(68, 160), (69, 157), (79, 157), (80, 160)], (190, 120, 60), contour=(90, 50, 30), ep=.9)
    for x in (22, 150, 246):                                                                                                   # les colonnes
        t.forme([(x - 11, 178), (x - 9, 22), (x + 9, 22), (x + 11, 178)], (44, 46, 82), contour=(16, 16, 36), ep=1.4); t.forme([(x - 11, 178), (x - 9, 22), (x - 4, 22), (x - 5, 178)], (70, 74, 118), contour=None, opacite=.6); t.forme([(x - 15, 24), (x - 13, 14), (x + 13, 14), (x + 15, 24)], (54, 56, 96), contour=(16, 16, 36), ep=1.2); t.forme([(x - 15, 184), (x - 13, 176), (x + 13, 176), (x + 15, 184)], (54, 56, 96), contour=(16, 16, 36), ep=1.2)
    t.forme([(-4, -4), (260, -4), (260, 16), (-4, 16)], (30, 32, 62), contour=(16, 16, 36), ep=1.2)
    N = (8, 6, 18); t.forme(lisse_ouvert([(176, 184), (178, 110), (186, 92), (188, 72), (202, 62), (216, 72), (218, 92), (228, 110), (232, 184)], 9), N, contour=(44, 30, 70), ep=1.2)            # Nox, depuis le début
    for s in (-1, 1): e = ellipse_pts(202 + s * 5, 82, 2.6, 1.3, 14); t.lueur(e, (120, 60, 200), 6, 1.6); sc.marquer_lueur(t.forme(e, (206, 160, 255), contour=None))
    vignette(t, .5); return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def jad_exclus():
    """La grille se ferme (renvoi : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(951)
    degrade(sc, (120, 128, 156), (198, 196, 204)); t.forme(lisse_ouvert([(-4, 128), (120, 120), (260, 126)], 9) + [(260, 206), (-4, 206)], (126, 140, 126), contour=None); ecole(t, 128, 126, 1.1)
    t.forme([(-4, -4), (260, -4), (260, 206), (-4, 206)], (150, 154, 176), contour=None, opacite=.3); marronnier(t, 62, 172, 118, rnd, ((92, 104, 84), (116, 124, 92), (166, 128, 84))); banc_trois(t, 78, 166, 84, "SANC", 34, rnd)
    for k in range(18): x = rnd.uniform(40, 120); t.forme(ellipse_pts(x, rnd.uniform(182, 188), 1.8, 1.4, 10), rnd.choice([(255, 255, 255), (255, 222, 232), (250, 240, 200)]), contour=None)
    pt(t, 180, 176, 74, (232, 232, 240), (206, 196, 164), long=.35, peau=(250, 222, 200))
    barreaux(t, 6, 252, 22, 200, pas=20.5, ep=3.6); t.forme(ellipse_pts(129, 116, 10, 10, 24), (200, 160, 80), contour=(30, 28, 44), ep=2.4); t.forme(ellipse_pts(129, 116, 4, 4, 16), (30, 28, 44), contour=None)
    vignette(t, .4); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def jad_fin():
    """Quatre assiettes, une bougie, et du retard (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(952)
    degrade(sc, (74, 66, 130), (250, 178, 128)); etoiles(t, 30, 50, 102); ecole(t, 196, 116, .8, nuit=True); t.forme(lisse_ouvert([(-4, 122), (120, 112), (260, 118)], 9) + [(260, 206), (-4, 206)], (76, 92, 86), contour=None); marronnier(t, 36, 160, 176, rnd, ((62, 92, 66), (92, 116, 70), (190, 120, 66)))
    G = ((116, 30, JA_V, (40, 60, 130), 0), (136, 32, JA_V, (238, 126, 48), 0), (156, 31, JA_V, (36, 34, 46), .5), (176, 30, JA_V, (240, 152, 192), .8), (196, 31, JA_V, (222, 226, 236), 0), (216, 40, (36, 34, 48), (24, 24, 34), 0), (238, 42, (24, 26, 44), (28, 32, 58), .4))
    for (x, h, v, c, l) in G: pt(t, x, 146, h * 1.45, v, c, long=l, peau=(250, 220, 200))
    pt(t, 84, 148, 62, (90, 90, 110), (152, 164, 152), long=.4, peau=(250, 220, 200)); pt(t, 62, 150, 54, (240, 234, 244), (204, 40, 56), long=1, peau=(250, 220, 200))
    banc_trois(t, 136, 172, 190, "SANC"); LU = ellipse_pts(140, 160, 40, 26, 30); t.lueur(LU, (130, 90, 30), 34, 1.2)
    for k in range(4): x = 66 + k * 46; t.forme(ellipse_pts(x, 170, 14, 3.4, 26), (250, 250, 255), contour=(90, 80, 110), ep=1.1); t.forme(ellipse_pts(x, 169.4, 9, 2, 22), (226, 226, 240), contour=None)
    t.forme(lisse([(100, 168), (101, 156), (112, 153), (123, 156), (124, 168)], 6), (236, 196, 140), contour=(110, 70, 50), ep=1.1); t.forme(lisse_ouvert([(100, 160), (106, 164), (112, 159), (118, 164), (124, 159), (123, 154), (112, 151), (101, 154)], 6), (255, 250, 246), contour=(110, 70, 50), ep=.9)
    t.forme([(110.6, 152), (110.6, 143), (113.4, 143), (113.4, 152)], (240, 120, 140), contour=(110, 50, 60), ep=.7); fl = lisse([(112, 131), (115, 138), (112, 142), (109, 138)], 7); t.lueur(fl, (255, 180, 70), 16, 1.8); sc.marquer_lueur(t.forme(fl, (255, 244, 180), contour=None))
    vignette(t, .28); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("jad_carnet", jad_carnet, "Chapitre 5, monde 5 : le carnet de Côme (validé ; dessin : PROPOSITION)"),
    ("jad_vue", jad_vue, "Chapitre 5, monde 5 : l'École de Magie, autrefois (PROPOSITION)"),
    ("jad_soupe", jad_soupe, "Chapitre 5, monde 5 : la soupe (PROPOSITION)"),
    ("jad_serment", jad_serment, "Chapitre 5, monde 5 : trois amis sur un toit (PROPOSITION)"),
    ("jad_loin", jad_loin, "Chapitre 5, monde 5 : quelqu'un, de loin (demande : DidiKaria)"),
    ("jad_miroir", jad_miroir, "Chapitre 5, monde 5 : le reflet d'Angel (PROPOSITION)"),
    ("jad_vitae", jad_vitae, "Chapitre 5, monde 5 : Vitae (personnage : DidiKaria ; allure : PROPOSITION)"),
    ("jad_depart", jad_depart, "Chapitre 5, monde 5 : Angel s'en va (événement : DidiKaria)"),
    ("jad_non", jad_non, "Chapitre 5, monde 5 : « Non. » (validé)"),
    ("jad_lampe", jad_lampe, "Chapitre 5, monde 5 : vingt-deux heures (événement : DidiKaria)"),
    ("jad_exclus", jad_exclus, "Chapitre 5, monde 5 : la grille se ferme (événement : DidiKaria)"),
    ("jad_fin", jad_fin, "Chapitre 5, monde 5 : quatre assiettes (PROPOSITION)"),
]


def montagne_lampes(sc, rnd, x, y0, base, larg, n, aube=False):
    """La montagne, et ses lampes : elles suivent les sentiers."""
    t = sc.t; O = (30, 30, 62) if not aube else (110, 80, 110); R = (54, 62, 104) if not aube else (150, 124, 150); N_ = (150, 168, 214) if not aube else (255, 226, 214)
    G = [(x - larg, base), (x - larg * .62, base - (base - y0) * .42), (x - larg * .4, base - (base - y0) * .5), (x - larg * .16, y0 + 18), (x, y0), (x + larg * .14, y0 + 14), (x + larg * .34, base - (base - y0) * .56), (x + larg * .6, base - (base - y0) * .36), (x + larg, base)]
    t.forme(G, R, contour=O, ep=1.6); t.forme([G[4], G[5], (x + larg * .2, base - (base - y0) * .4), (x + larg * .5, base), G[8], G[7], G[6]], tuple(int(v * .78) for v in R), contour=None, opacite=.7)
    t.forme([G[3], G[4], G[5], (x + larg * .2, y0 + 40), (x + larg * .08, y0 + 30), (x, y0 + 46), (x - larg * .08, y0 + 32), (x - larg * .22, y0 + 44)], N_, contour=O, ep=1)
    for k in range(n):
        u = k / n; y = base - 4 - u * (base - y0 - 10); w = larg * (1 - u) * .8; X = x + w * math.sin(u * 23) + rnd.uniform(-5, 5); r = 1.5 - u * .7
        v = ellipse_pts(X, y + rnd.uniform(-2, 2), r, r, 10); t.lueur(v, (150, 96, 34), 3.4, .9); sc.marquer_lueur(t.forme(v, (255, 224, 140), contour=None))


def mtl_vue():
    """La Montagne des Lampes, la nuit (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(961)
    degrade(sc, (12, 16, 48), (58, 62, 116)); etoiles(t, 130, 120, 111); t.forme([(-4, 150), (40, 104), (76, 138), (110, 112), (150, 150)], (36, 42, 82), contour=None); t.forme([(120, 156), (186, 100), (222, 132), (260, 110), (260, 160)], (36, 42, 82), contour=None)
    montagne_lampes(sc, rnd, 128, 24, 172, 112, 150); t.forme(lisse_ouvert([(-4, 172), (60, 162), (140, 170), (260, 160)], 9) + [(260, 206), (-4, 206)], (186, 200, 232), contour=(60, 70, 120), ep=1.2)
    for (x, h) in ((16, 30), (36, 22), (232, 34), (214, 20)):
        for j in range(3): t.forme([(x - h * (.18 + j * .09), 178 - h * (.62 - j * .26)), (x, 178 - h * (1.1 - j * .3)), (x + h * (.18 + j * .09), 178 - h * (.62 - j * .26))], (30, 48, 70), contour=(18, 26, 48), ep=.7)
    G = ((96, 30, JA_V, (222, 226, 236), 0), (108, 29, JA_V, (238, 126, 48), 0), (120, 29, JA_V, (36, 34, 46), .5), (131, 29, JA_V, (240, 152, 192), .9), (142, 30, JA_V, (40, 60, 130), 0), (156, 35, (30, 30, 42), (24, 24, 34), 0), (169, 34, (90, 90, 110), (152, 164, 152), .4), (181, 31, (240, 234, 244), (204, 40, 56), 1), (194, 37, (22, 24, 40), (28, 32, 58), .4))
    for (x, h, v, c, l) in G: pt(t, x, 194, h, v, c, long=l); L_ = ellipse_pts(x + 5, 184, 1.4, 1.8, 10); t.lueur(L_, (150, 100, 40), 4, 1); sc.marquer_lueur(t.forme(L_, (255, 230, 150), contour=None))
    vignette(t, .28); return sc, dict(pan=0, particules=PART_NEIGE if "PART_NEIGE" in globals() else PART_POUSSIERE, pulse=1)


def mtl_flamme():
    """Léo passe devant (événement : DidiKaria ; mise en scène : PROPOSITION). On ne montre pas de blessure."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(962)
    degrade(sc, (10, 6, 20), (52, 24, 60)); t.lueur(ellipse_pts(96, 112, 74, 74, 36), (170, 74, 20), 46, 1.4)
    for k in range(5):                                                                                   # les doigts, qui viennent de la droite
        y = 14 + k * 37; p = lisse_ouvert([(276, y + (k - 2) * 8), (214, y - 6 + (2 - k) * 5), (176, 30 + k * 32), (152 - 10 * math.sin(k * .8), 52 + k * 25)], 10); t.trait_effile(p, (110, 60, 180), 25, 5); t.trait_effile(p, (14, 8, 28), 21, 3.4)
    for k in range(22):
        a = k * .2856; r = rnd.uniform(58, 84); x, y = 96 + math.cos(a) * r * .8, 108 + math.sin(a) * r * .9; t.forme(lisse([(96 + math.cos(a - .16) * 40, 112 + math.sin(a - .16) * 48), (x, y - 8), (96 + math.cos(a + .16) * 40, 112 + math.sin(a + .16) * 48)], 7), rnd.choice([(255, 150, 40), (252, 110, 30), (255, 200, 80)]), contour=None, opacite=.85)
    buste_p(t, PERSO["Léo"], "colere", 96, 128); VE, VO, PE = JA_V, (18, 18, 42), (250, 222, 204)
    capsule(t, (128, 186), (160, 142), 9, VE, VO, 1.3); t.forme(ellipse_pts(166, 134, 6.4, 7, 18), PE, contour=(110, 66, 66), ep=1); [capsule(t, (166 + q * 1.4, 131), (171 + q * 3.6, 121 + q * 2.6), 1.9, PE, (110, 66, 66), .8) for q in range(4)]
    F = lisse([(96, 150), (104, 164), (100, 176), (92, 176), (88, 164)], 8); t.lueur(F, (255, 170, 60), 14, 1.8); sc.marquer_lueur(t.forme(F, (255, 246, 190), contour=None))
    t.forme(lisse_ouvert([(-6, 206), (-4, 150), (8, 138), (22, 146), (32, 170), (36, 206)], 8), (20, 22, 50), contour=(60, 66, 120), ep=1); t.forme(ellipse_pts(6, 124, 15, 17, 28), (30, 44, 104), contour=(60, 66, 120), ep=1)                          # Kaël, derrière lui
    for _ in range(40): x, y = rnd.uniform(20, 210), rnd.uniform(6, 186); sc.marquer_lueur(t.forme(ellipse_pts(x, y, 1, 1, 8), (255, 210, 110), contour=None))
    vignette(t, .42); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def mtl_coeur():
    """L'appel (l'idée vient du chapitre 4) : Karia bat, Élina tient, les autres appellent (sauvetage : validé ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(963)
    degrade(sc, (18, 18, 40), (44, 42, 74)); V = ellipse_pts(128, 134, 72, 50, 40); t.lueur(V, (40, 150, 80), 46, 1.3)
    for k in range(13): roche_bloc(t, k * 22 - 4, 6 + 6 * math.sin(k * 1.7), rnd.uniform(12, 18), rnd, (66, 70, 98))
    buste_p(t, PERSO["Karia"], "inquiet", 46, 122, couleur_sort=(230, 40, 60)); buste_p(t, PERSO["Élina"], "neutre", 208, 114, couleur_sort=(80, 240, 130))
    t.forme([(-4, 164), (260, 164), (260, 206), (-4, 206)], (52, 54, 84), contour=(26, 26, 50), ep=1.3); O, PE = (34, 24, 44), (238, 214, 206)
    t.forme(lisse([(74, 178), (96, 164), (150, 160), (196, 166), (204, 182), (150, 192), (96, 192)], 9), JA_V, contour=O, ep=1.4); t.trait([(110, 166), (128, 178), (146, 164)], (226, 186, 90), 1.6)          # Léo, allongé
    t.forme(ellipse_pts(82, 166, 15, 14, 28), PE, contour=(110, 70, 70), ep=1.2); t.forme(lisse([(66, 170), (62, 158), (70, 150), (76, 142), (82, 149), (92, 143), (92, 152), (100, 156), (92, 158), (82, 156), (74, 160), (71, 172)], 6), (238, 122, 40), contour=(110, 50, 20), ep=1.2)
    for x in (84, 93): t.trait(lisse_ouvert([(x - 3, 167), (x, 169), (x + 3, 167)], 5), (90, 50, 50), 1.2)
    capsule(t, (70, 196), (108, 184), 6, (22, 22, 34), O, 1.1); t.forme(ellipse_pts(113, 182, 5, 4.6, 16), (250, 224, 208), contour=(110, 70, 70), ep=1)
    for s in (0, 1): capsule(t, (196 - s * 8, 196 - s * 8), (150 - s * 6, 172 - s * 3), 5.4, JA_V, O, 1.1); t.forme(ellipse_pts(145 - s * 7, 169 - s * 2, 5, 4.4, 16), (250, 224, 208), contour=(110, 70, 70), ep=1)
    F = lisse([(140, 132), (149, 148), (145, 162), (135, 162), (131, 148)], 8); t.lueur(F, (255, 160, 60), 18, 1.8); sc.marquer_lueur(t.forme(F, (255, 210, 110), contour=(240, 120, 40), ep=1)); sc.marquer_lueur(t.forme(lisse([(140, 144), (144, 153), (142, 160), (137, 160), (136, 153)], 7), (255, 252, 220), contour=None))
    p = [(84, 120), (92, 120), (100, 112), (106, 132), (114, 94), (122, 136), (128, 120), (172, 120)]; t.trait(p, (230, 60, 70), 1.3)
    for _ in range(26): x, y = rnd.uniform(80, 200), rnd.uniform(96, 164); sc.marquer_lueur(t.forme(ellipse_pts(x, y, .9, .9, 8), (170, 255, 200), contour=None))
    vignette(t, .38); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def mtl_sommet():
    """Toutes les lampes, et le jour qui vient (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(964)
    degrade(sc, (70, 74, 150), (255, 196, 150)); etoiles(t, 50, 60, 112); S_ = ellipse_pts(214, 128, 18, 18, 34); t.lueur(S_, (140, 90, 40), 46, 1.3); sc.marquer_lueur(t.forme(S_, (255, 244, 206), contour=None))
    nuages_bande(t, 142, 12, (226, 180, 190), (255, 224, 210), rnd); t.forme(lisse_ouvert([(-4, 168), (60, 150), (128, 140), (200, 152), (260, 170)], 10) + [(260, 206), (-4, 206)], (240, 236, 250), contour=(130, 110, 160), ep=1.4)
    for k in range(90):
        x = rnd.uniform(-2, 258); y = 158 + abs(x - 128) * .1 + rnd.uniform(0, 34); v = ellipse_pts(x, y, 1.3, 1.6, 10); t.lueur(v, (150, 90, 30), 3.6, .9); sc.marquer_lueur(t.forme(v, (255, 226, 130), contour=(180, 110, 50), ep=.4))
    t.forme([(122, 144), (124, 74), (132, 74), (134, 144)], (120, 84, 60), contour=(56, 36, 44), ep=1.2); t.forme([(108, 40), (113, 32), (143, 32), (148, 40)], (170, 104, 60), contour=(56, 36, 44), ep=1.2); t.forme([(112, 74), (110, 40), (146, 40), (144, 74)], (130, 78, 48), contour=(56, 36, 44), ep=1.2)
    v = [(116, 70), (114, 44), (142, 44), (140, 70)]; t.lueur(v, (170, 120, 50), 34, 1.6); sc.marquer_lueur(t.forme(v, (255, 240, 170), contour=(120, 70, 40), ep=1)); sc.marquer_lueur(t.forme(lisse([(128, 46), (134, 58), (131, 67), (125, 67), (122, 58)], 7), (255, 255, 240), contour=None)); t.trait(ellipse_pts(128, 27, 6, 6, 18), (120, 84, 60), 2)
    G = ((56, 40, (30, 30, 42), (24, 24, 34), 0), (70, 36, (240, 234, 244), (204, 40, 56), 1), (83, 39, (90, 90, 110), (152, 164, 152), .4), (96, 34, JA_V, (40, 60, 130), 0), (158, 34, JA_V, (222, 226, 236), 0), (171, 33, JA_V, (36, 34, 46), .5), (184, 33, JA_V, (240, 152, 192), .9), (198, 43, (22, 24, 40), (28, 32, 58), .4))
    for (x, h, c, ch, l) in G: pt(t, x, 176 + abs(x - 128) * .06, h * 1.2, c, ch, long=l)
    pt(t, 157, 160, 26, JA_V, (238, 126, 48), assis=True)                                                 # Léo, sur le dos de Soren
    vignette(t, .18); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("mtl_vue", mtl_vue, "Chapitre 5, monde 6 : la Montagne des Lampes (PROPOSITION)"),
    ("mtl_flamme", mtl_flamme, "Chapitre 5, monde 6 : Léo passe devant (événement : DidiKaria)"),
    ("mtl_coeur", mtl_coeur, "Chapitre 5, monde 6 : l'appel (sauvetage : validé)"),
    ("mtl_sommet", mtl_sommet, "Chapitre 5, monde 6 : toutes les lampes (PROPOSITION)"),
]


def baraque_ts(t, sc, x, base, k, rnd, lum=True):
    """Une baraque de planches volées."""
    O = (54, 24, 30); w, h = 20 * k, 17 * k
    for q in range(6): c = rnd.choice([(150, 98, 60), (176, 116, 66), (124, 78, 54), (168, 78, 60), (112, 120, 140)]); t.forme([(x - w + q * w / 3, base), (x - w + q * w / 3, base - h), (x - w + (q + 1) * w / 3, base - h), (x - w + (q + 1) * w / 3, base)], c, contour=O, ep=.7)
    t.forme([(x - w * 1.2, base - h * .92), (x - w * .3, base - h * 1.7), (x + w * .2, base - h * 1.45), (x + w * 1.2, base - h * .98), (x + w * 1.1, base - h * .8), (x - w * 1.1, base - h * .76)], rnd.choice([(140, 52, 54), (74, 96, 124), (160, 100, 52)]), contour=O, ep=1)
    if lum: v = [(x + w * .2, base - h * .2), (x + w * .2, base - h * .62), (x + w * .62, base - h * .62), (x + w * .62, base - h * .2)]; t.lueur(v, (150, 80, 30), 6, 1); sc.marquer_lueur(t.forme(v, (255, 206, 110), contour=O, ep=.8))
    t.forme([(x - w * .6, base), (x - w * .6, base - h * .6), (x - w * .16, base - h * .6), (x - w * .16, base)], (60, 34, 36), contour=O, ep=.7)


def drapeau_ts(t, x, base, h, rnd, k=1.0):
    """Un drapeau par personne. Jamais deux pareils."""
    O = (54, 24, 30); t.trait([(x, base), (x, base - h)], (88, 58, 50), 1.6 * k); L, H_ = rnd.uniform(14, 20) * k, rnd.uniform(9, 12) * k; y = base - h; C = [(206, 58, 54), (62, 112, 176), (236, 190, 74), (92, 158, 92), (238, 228, 206), (232, 132, 60), (92, 72, 128), (220, 132, 160)]; a, b = rnd.sample(C, 2)
    H1 = lisse_ouvert([(x, y), (x + L * .35, y - 2 * k), (x + L * .7, y + 1.6 * k), (x + L, y - .6 * k)], 6); B1 = [(u, v + H_) for u, v in H1]; t.forme(H1 + B1[::-1], a, contour=O, ep=.8)
    g = rnd.randrange(5); cx, cy = x + L * .5, y + H_ * .5
    if g == 0: t.forme(ellipse_pts(cx, cy, H_ * .28, H_ * .28, 16), b, contour=None)
    elif g == 1: M = [(u, v + H_ * .34) for u, v in H1]; t.forme(M + [(u, v + H_ * .32) for u, v in M[::-1]], b, contour=None)
    elif g == 2: t.forme([(x + 1, y + 1), (x + L * .5, cy), (x + 1, y + H_ - 1)], b, contour=None)
    elif g == 3: t.trait([(x + 2, y + 2), (x + L - 2, y + H_ - 2)], b, 2 * k); t.trait([(x + 2, y + H_ - 2), (x + L - 2, y + 2)], b, 2 * k)
    else: [t.forme(ellipse_pts(x + L * u, cy + (u - .5) * 4, 1.4 * k, 1.4 * k, 10), b, contour=None) for u in (.25, .5, .75)]


def tsl_vue():
    """Les Terres sans Loi : Fin-des-Lois, vue de la frontière (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(971)
    degrade(sc, (92, 78, 112), (244, 178, 128)); [nuages_bande(t, y, 9, a, b, rnd) for y, a, b in ((22, (110, 92, 128), (142, 118, 146)), (44, (150, 116, 138), (188, 146, 152)), (66, (204, 150, 144), (232, 182, 160)))]
    for (x, y, w, c) in ((30, 84, 34, (168, 92, 84)), (206, 78, 42, (168, 92, 84)), (120, 96, 28, (186, 104, 88))):                 # des buttes rouges
        t.forme([(x - w * 1.3, 142), (x - w * .8, y + 10), (x - w * .7, y), (x + w * .6, y - 3), (x + w * .8, y + 12), (x + w * 1.4, 142)], c, contour=(110, 54, 60), ep=1.1); t.forme([(x + w * .1, y), (x + w * .6, y - 3), (x + w * .8, y + 12), (x + w * 1.4, 142), (x + w * .3, 142)], tuple(int(v * .82) for v in c), contour=None)
        for q in (18, 30): t.trait([(x - w * .8 - q * .3, y + q), (x + w * .8 + q * .3, y + q)], (206, 126, 104), 1)
    t.forme(lisse_ouvert([(-4, 132), (60, 124), (140, 130), (200, 122), (260, 130)], 9) + [(260, 206), (-4, 206)], (190, 96, 70), contour=(110, 48, 52), ep=1.2)
    t.forme([(214, 122), (216, 84), (222, 78), (224, 66), (227, 78), (233, 84), (235, 122)], (222, 172, 74), contour=(110, 60, 44), ep=1.1); t.lueur(ellipse_pts(224, 68, 4, 4, 14), (170, 120, 40), 9, 1)                       # le palais, au loin, trop doré
    for (x, y, k) in ((40, 134, .7), (74, 131, .62), (104, 136, .74), (140, 134, .66), (170, 137, .78), (22, 148, .95), (62, 150, 1), (128, 152, 1.05), (186, 153, 1.0), (92, 158, .9)): baraque_ts(t, sc, x, y, k, rnd)
    for (x, y, h, k) in ((30, 132, 30, .8), (88, 134, 34, .8), (122, 134, 28, .8), (154, 134, 36, .8), (186, 140, 30, .85), (8, 152, 40, 1.05), (44, 152, 38, 1), (80, 156, 44, 1.05), (110, 158, 34, 1), (150, 156, 46, 1.1), (206, 158, 40, 1.1), (232, 154, 38, 1)): drapeau_ts(t, x, y, h, rnd, k)
    t.forme(lisse_ouvert([(-4, 172), (70, 164), (150, 170), (260, 162)], 9) + [(260, 206), (-4, 206)], (134, 60, 56), contour=(84, 34, 44), ep=1.3)
    G = ((92, 36, (30, 30, 42), (24, 24, 34), 0), (106, 33, JA_V, (222, 226, 236), 0), (118, 32, JA_V, (238, 126, 48), 0), (130, 32, JA_V, (36, 34, 46), .5), (142, 32, JA_V, (240, 152, 192), .9), (154, 33, JA_V, (40, 60, 130), 0), (167, 38, (90, 90, 110), (152, 164, 152), .4), (180, 34, (240, 234, 244), (204, 40, 56), 1), (194, 41, (22, 24, 40), (28, 32, 58), .4))
    for (x, h, v, c, l) in G: pt(t, x, 189, h, v, c, long=l)
    for (x, inc) in ((28, -.1), (52, .12)):                                                                             # deux panneaux, qui se contredisent
        t.trait([(x, 192), (x + inc * 60, 162)], (90, 58, 48), 3); X = x + inc * 66; s = 1 if inc > 0 else -1; t.forme([(X - 13, 153), (X + 13, 151), (X + 13 + (s > 0) * 7, 158), (X + 13, 165), (X - 13, 165), (X - 13 - (s < 0) * 7, 159)], (214, 170, 112), contour=(84, 48, 40), ep=1.1); t.trait([(X - 8, 156), (X + 8, 155)], (170, 44, 48), 1.6); t.trait([(X - 8, 161), (X + 4, 160)], (110, 70, 56), 1.2)
    vignette(t, .24); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def tsl_carnet():
    """Soren rend le carnet (événement : validé par DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(972); O = (50, 30, 44)
    degrade(sc, (74, 48, 54), (120, 78, 66))
    for q in range(9): x = q * 32 - 6; t.forme([(x, -4), (x + 32, -4), (x + 32, 150), (x, 150)], [(118, 76, 62), (132, 88, 66), (108, 68, 60), (126, 72, 66)][q % 4], contour=(78, 46, 48), ep=.9)
    F = [(100, 14), (156, 14), (156, 70), (100, 70)]; t.lueur(F, (190, 120, 60), 40, 1.3); sc.marquer_lueur(t.forme(F, (255, 214, 150), contour=(78, 46, 48), ep=2)); t.trait([(128, 14), (128, 70)], (90, 54, 50), 2.4); t.trait([(100, 42), (156, 42)], (90, 54, 50), 2.4)
    buste_p(t, PERSO["Soren"], "neutre", 44, 118); buste_p(t, PERSO["Kaël"], "sourire" if "sourire" in getattr(PG, "EXPRESSIONS", ()) else "neutre", 212, 118)
    t.forme([(-4, 176), (260, 176), (260, 206), (-4, 206)], (92, 54, 50), contour=O, ep=1.3)
    PE = (250, 222, 204); K = [(98, 122), (128, 128), (128, 166), (98, 158)]; K2 = [(128, 128), (158, 122), (158, 158), (128, 166)]
    t.lueur(ellipse_pts(128, 144, 36, 24, 30), (150, 96, 50), 18, .9); t.forme([(95, 120), (128, 127), (161, 120), (161, 162), (128, 170), (95, 162)], (70, 44, 92), contour=O, ep=1.4); t.forme(K, (250, 242, 220), contour=(130, 100, 90), ep=.9); t.forme(K2, (246, 236, 212), contour=(130, 100, 90), ep=.9)
    for q in range(8): y = 127 + q * 4; t.trait([(102, y), (102 + 21 - q % 3 * 2, y + 4)], (60, 60, 96), .9)              # à gauche : l'écriture carrée ; à droite : quelques lignes, et des trous
    for q in (0, 1, 4, 6): y = 132 + q * 4; t.trait([(133, y), (152 - q, y - 4)], (90, 66, 90), .8)
    t.forme(ellipse_pts(150, 150, 5, 4, 18), (214, 178, 132), contour=None, opacite=.6); t.forme([(158, 158), (150, 159.6), (158, 150)], (214, 200, 176), contour=(130, 100, 90), ep=.7)
    for s, x0, c in ((1, 40, tuple(PERSO["Soren"].get("veste", JA_V)) if isinstance(PERSO["Soren"].get("veste"), (tuple, list)) else JA_V), (-1, 216, JA_V)):
        X = 98 if s > 0 else 158; capsule(t, (x0, 196), (X - s * 12, 158), 9, c, O, 1.3); t.forme(ellipse_pts(X - s * 4, 151, 7, 6.4, 20), PE, contour=(110, 66, 66), ep=1); [capsule(t, (X - s * 2, 146 + q * 4), (X + s * 7, 146.5 + q * 3.8), 1.9, PE, (110, 66, 66), .7) for q in range(3)]
    vignette(t, .34); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def tsl_non():
    """Un très vieil homme, une caisse, un trône trop grand, et un mot (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(973); O = (46, 22, 30); OR, OS, OC = (218, 164, 62), (158, 104, 44), (252, 214, 116)
    degrade(sc, (36, 18, 34), (112, 52, 50)); X = 172
    t.lueur(ellipse_pts(X, 78, 66, 76, 40), (130, 74, 24), 44, 1.1)
    for s in (-1, 1): t.forme(lisse_ouvert([(128 + s * 140, -6), (128 + s * 96, -6), (128 + s * 104, 60), (128 + s * 114, 120), (128 + s * 106, 172), (128 + s * 140, 176)], 9), (122, 26, 40), contour=O, ep=1.3); [t.trait(lisse_ouvert([(128 + s * (104 + q * 9), -4), (128 + s * (110 + q * 8), 80), (128 + s * (112 + q * 8), 170)], 8), (84, 14, 32), 2) for q in range(3)]
    t.forme([(X - 58, 176), (X - 52, 20), (X - 34, 34), (X - 20, 4), (X, 24), (X + 20, 4), (X + 34, 34), (X + 52, 20), (X + 58, 176)], OR, contour=O, ep=1.8); t.forme([(X + 20, 4), (X + 34, 34), (X + 52, 20), (X + 58, 176), (X + 36, 176), (X + 34, 44)], OS, contour=None)
    t.forme(lisse([(X - 34, 146), (X - 36, 54), (X, 38), (X + 36, 54), (X + 34, 146)], 8), (150, 30, 46), contour=O, ep=1.4); [t.forme(ellipse_pts(X + a, b, 1.8, 1.8, 10), OC, contour=O, ep=.5) for a in (-20, 0, 20) for b in (112, 128)]
    for s in (-1, 1): t.trait_effile(lisse_ouvert([(X + s * 7, 77), (X + s * 16, 73), (X + s * 27, 67)], 6), O, 7, 2); sc.marquer_lueur(t.forme(ellipse_pts(X + s * 16, 82, 6.4, 5, 20), (255, 226, 130), contour=O, ep=1.1)); t.forme(ellipse_pts(X + s * 16 - 3, 83, 2, 3, 12), O, contour=None)
    t.forme(lisse([(X - 26, 96), (X, 102), (X + 26, 96), (X + 20, 110), (X, 114), (X - 20, 110)], 8), (42, 10, 22), contour=O, ep=1.2); [t.forme([(X - 20 + q * 8, 98.6), (X - 14 + q * 8, 99.6), (X - 17 + q * 8, 105)], OC, contour=None) for q in range(5)]
    t.forme([(X - 40, 146), (X + 40, 146), (X + 46, 166), (X - 46, 166)], (176, 40, 54), contour=O, ep=1.4)
    for s in (-1, 1): t.forme(lisse([(X + s * 40, 112), (X + s * 62, 106), (X + s * 74, 118), (X + s * 70, 134), (X + s * 58, 132), (X + s * 62, 176), (X + s * 44, 176)], 8), OR if s < 0 else OS, contour=O, ep=1.5)
    t.forme([(-4, 170), (260, 170), (260, 206), (-4, 206)], (92, 44, 42), contour=O, ep=1.4); [t.trait([(q * 40 - 10, 206), (60 + q * 24, 171)], (66, 28, 34), 1) for q in range(8)]
    t.forme([(-4, 206), (-4, 60), (30, -4), (96, -4), (104, 206)], (255, 232, 176), contour=None, opacite=.14); t.lueur(ellipse_pts(56, 186, 40, 8, 30), (150, 110, 60), 12, .9)              # la lumière d'une lucarne
    t.forme([(32, 194), (32, 164), (82, 164), (82, 194)], (166, 110, 64), contour=O, ep=1.4); [t.trait([(32, y), (82, y)], (112, 66, 46), 1.2) for y in (174, 184)]; [t.trait([(a, 164), (a, 194)], (112, 66, 46), 2) for a in (38, 76)]           # la caisse
    M, MO = (112, 100, 92), (74, 62, 64); PE = (240, 206, 184)                                                           # lui, de trois quarts, tourné vers le trône
    for a in (50, 61): capsule(t, (a, 142), (a, 160), 3.6, (70, 60, 74), O, 1); t.forme(lisse([(a - 4, 164), (a - 4, 159), (a + 2, 158), (a + 8, 162), (a + 8, 165)], 6), (54, 34, 38), contour=O, ep=1)
    t.forme(lisse_ouvert([(42, 148), (42, 122), (46, 108), (56, 104), (66, 108), (70, 124), (70, 148)], 8), M, contour=O, ep=1.4); t.forme(lisse_ouvert([(42, 148), (42, 122), (46, 108), (52, 106), (50, 124), (51, 148)], 7), MO, contour=None); t.trait([(60, 107), (62, 146)], O, .9); t.forme([(52, 120), (57, 120), (57, 126), (52, 126)], (92, 122, 160), contour=O, ep=.7)
    capsule(t, (65, 113), (78, 128), 4.2, M, O, 1.1); t.trait([(81, 128), (84, 164)], (120, 78, 50), 2.6); t.trait(lisse_ouvert([(76, 126), (78, 122), (83, 123), (82, 130)], 5), (120, 78, 50), 2.6); t.forme(ellipse_pts(80, 128, 3.8, 3.6, 14), PE, contour=(120, 70, 64), ep=.9)
    t.forme(ellipse_pts(57, 91, 12.5, 13.5, 28), PE, contour=(110, 64, 60), ep=1.3); t.forme(lisse([(46, 98), (42, 90), (45, 80), (54, 75), (64, 77), (58, 81), (51, 83), (50, 91), (50, 99)], 7), (240, 238, 240), contour=(130, 120, 134), ep=1); t.forme(ellipse_pts(49, 93, 2.8, 4, 14), PE, contour=(120, 70, 64), ep=.9)
    t.trait([(58, 86), (62, 84.6)], (200, 196, 204), 1.8); t.trait([(65, 84.6), (68, 86)], (200, 196, 204), 1.8); [t.forme(ellipse_pts(a, 90, 1.3, 1.8, 10), (50, 34, 44), contour=None) for a in (60.6, 66.6)]; t.trait(lisse_ouvert([(64, 91), (67, 94), (64, 95)], 4), (180, 120, 108), 1)
    t.forme(lisse([(51, 94), (55, 97), (60, 94.6), (66, 95), (69, 96), (68, 103), (62, 108), (54, 105)], 7), (226, 224, 230), contour=(130, 120, 134), ep=.9)      # sa barbe, comme sur son portrait
    t.forme(ellipse_pts(62.6, 99, 2.4, 2.9, 14), (104, 36, 44), contour=(110, 60, 56), ep=.8)                             # la bouche ouverte
    for k, r in enumerate((14, 23, 33)): t.trait([(66 + math.cos(a) * r, 98 + math.sin(a) * r) for a in [-.62 + .124 * q for q in range(11)]], (255, 244, 200), 1.9 - k * .4)
    t.trait([(X - 6, 6), (X - 12, 34), (X - 2, 52), (X - 9, 72)], O, 2.2)                                                 # la première fente
    vignette(t, .36); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def tsl_porte():
    """La porte du Grand Tribunal (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(974); O = (40, 40, 66); P1, P2 = (204, 204, 216), (164, 166, 188); BR, BC, BS = (150, 104, 58), (206, 158, 88), (98, 64, 48)
    degrade(sc, (64, 82, 138), (246, 212, 176)); nuages_bande(t, 40, 9, (130, 140, 182), (164, 170, 204), rnd); X = 128
    for s in (-1, 1):
        for q, (x, w) in enumerate(((94, 13), (70, 11), (50, 9))): t.forme([(X + s * x - w, 170), (X + s * x - w * .84, 26 + q * 20), (X + s * x + w * .84, 26 + q * 20), (X + s * x + w, 170)], P1 if q % 2 == 0 else P2, contour=O, ep=1.3); [t.trait([(X + s * x + a * w * .4, 168), (X + s * x + a * w * .34, 30 + q * 20)], (140, 142, 170), 1) for a in (-1, 0, 1)]
    t.forme([(X - 58, 174), (X - 58, -4), (X + 58, -4), (X + 58, 174)], P1, contour=O, ep=1.7); t.lueur([(X - 44, 172), (X - 44, 4), (X + 44, 4), (X + 44, 172)], (120, 90, 50), 16, .6)
    A = [(X - 46, 174), (X - 46, 36)] + [(X + math.cos(math.pi - a * math.pi / 14) * 46, 36 - math.sin(a * math.pi / 14) * 44) for a in range(15)] + [(X + 46, 174)]; t.forme(A, BR, contour=O, ep=1.8); t.forme([(X, 174), (X, -8)] + A[9:], (132, 88, 52), contour=None); t.trait([(X, 174), (X, -6)], O, 2)
    for y in (30, 126, 160): t.trait([(X - 44, y), (X + 44, y)], BS, 4); t.trait([(X - 44, y - 1.4), (X + 44, y - 1.4)], BC, 1); [t.forme(ellipse_pts(X + a, y, 2, 2, 12), BC, contour=O, ep=.5) for a in (-38, -20, -6, 6, 20, 38)]
    t.trait([(X, 44), (X, 104)], BC, 4); t.trait([(X - 33, 54), (X + 33, 54)], BC, 3.4); t.forme(ellipse_pts(X, 47, 5, 5, 20), BC, contour=O, ep=1); t.forme([(X - 12, 108), (X - 5, 101), (X + 5, 101), (X + 12, 108)], BC, contour=O, ep=1)          # la balance : les deux plateaux à la même hauteur
    for s in (-1, 1): t.trait([(X + s * 33, 54), (X + s * 43, 82)], BC, 1.2); t.trait([(X + s * 33, 54), (X + s * 23, 82)], BC, 1.2); t.forme(lisse_ouvert([(X + s * 21, 82), (X + s * 26, 90), (X + s * 33, 92), (X + s * 40, 90), (X + s * 45, 82)], 7), BC, contour=O, ep=1.1)
    for s in (-1, 1): R_ = ellipse_pts(X + s * 9, 141, 5, 6, 22); t.trait(R_ + R_[:1], BC, 2.2)
    for (x, y, k) in ((14, 22, 1.2), (62, 12, 1.1), (112, 8, .9), (160, 12, 1), (206, 20, 1.2), (250, 14, 1.1)):
        t.forme(lisse([(x - 30 * k, y + 5 * k), (x - 24 * k, y - 4 * k), (x - 12 * k, y - 9 * k), (x + 2 * k, y - 11 * k), (x + 16 * k, y - 7 * k), (x + 27 * k, y - 1 * k), (x + 30 * k, y + 5 * k), (x, y + 8 * k)], 7), (244, 236, 242), contour=(150, 146, 180), ep=1, opacite=.93)
    for q in range(4): t.forme([(X - 74 - q * 16, 176 + q * 6), (X + 74 + q * 16, 176 + q * 6), (X + 80 + q * 16, 182 + q * 6), (X - 80 - q * 16, 182 + q * 6)], (214 - q * 10, 212 - q * 10, 222 - q * 8), contour=O, ep=1)
    G = ((90, 21, (30, 30, 42), (24, 24, 34), 0), (99, 19, JA_V, (222, 226, 236), 0), (108, 18, JA_V, (238, 126, 48), 0), (117, 18, JA_V, (36, 34, 46), .5), (126, 18, JA_V, (240, 152, 192), .9), (135, 19, JA_V, (40, 60, 130), 0), (144, 22, (90, 90, 110), (152, 164, 152), .4), (153, 20, (240, 234, 244), (204, 40, 56), 1), (163, 24, (22, 24, 40), (28, 32, 58), .4))
    for (x, h, v, c, l) in G: pt(t, x, 193, h, v, c, long=l)
    for s in (-1, 1): F = ellipse_pts(X + s * 72, 164, 3.4, 5, 14); t.trait([(X + s * 72, 178), (X + s * 72, 168)], O, 3); t.lueur(F, (190, 120, 50), 12, 1.4); sc.marquer_lueur(t.forme(F, (255, 226, 140), contour=None))
    vignette(t, .24); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


CINEMATIQUES += [
    ("tsl_vue", tsl_vue, "Chapitre 5, monde 7 : les Terres sans Loi (PROPOSITION)"),
    ("tsl_carnet", tsl_carnet, "Chapitre 5, monde 7 : le carnet rendu (événement : validé)"),
    ("tsl_non", tsl_non, "Chapitre 5, monde 7 : « Non. » (PROPOSITION)"),
    ("tsl_porte", tsl_porte, "Chapitre 5, monde 7 : la porte du Grand Tribunal (PROPOSITION)"),
]


GT_G = ((JA_V, (40, 60, 130), 0, 1), (JA_V, (222, 226, 236), 0, 1.02), (JA_V, (238, 126, 48), 0, .95), (JA_V, (36, 34, 46), .5, .95), (JA_V, (240, 152, 192), .9, .95), ((30, 30, 42), (24, 24, 34), 0, 1.12), ((90, 90, 110), (152, 164, 152), .4, 1.1), ((240, 234, 244), (204, 40, 56), 1, 1.02), ((22, 24, 40), (28, 32, 58), .4, 1.18))


def gt_groupe(t, x0, sol, h, pas):
    for k, (v, c, l, e) in enumerate(GT_G): pt(t, x0 + k * pas, sol, h * e, v, c, long=l)


def gt_lampe_cuivre(sc, x, y, k=1.0, feu=True):
    t = sc.t; O = (80, 44, 30); CU, CL = (196, 116, 62), (240, 176, 112)
    t.trait(ellipse_pts(x, y - 27 * k, 9 * k, 9 * k, 26), CU, 2.2 * k)
    if feu: F = ellipse_pts(x, y - 9 * k, 9 * k, 11 * k, 28); t.lueur(F, (220, 140, 60), 30 * k, 1.7)
    t.forme(lisse([(x - 11 * k, y - 2 * k), (x - 12 * k, y - 11 * k), (x - 7 * k, y - 20 * k), (x + 7 * k, y - 20 * k), (x + 12 * k, y - 11 * k), (x + 11 * k, y - 2 * k)], 8), (255, 214, 140) if feu else (96, 100, 120), contour=O, ep=1.4 * k)
    if feu: sc.marquer_lueur(t.forme(lisse([(x, y - 19 * k), (x + 4.6 * k, y - 10 * k), (x + 3 * k, y - 4 * k), (x - 3 * k, y - 4 * k), (x - 4.6 * k, y - 10 * k)], 8), (255, 250, 224), contour=(255, 170, 70), ep=1 * k))
    t.forme([(x - 9 * k, y - 20 * k), (x - 5 * k, y - 25 * k), (x + 5 * k, y - 25 * k), (x + 9 * k, y - 20 * k)], CU, contour=O, ep=1.2 * k); t.forme([(x - 14 * k, y + 5 * k), (x - 11 * k, y - 2 * k), (x + 11 * k, y - 2 * k), (x + 14 * k, y + 5 * k)], CU, contour=O, ep=1.3 * k); t.trait([(x - 10 * k, y), (x + 4 * k, y)], CL, 1.4 * k)


def gt_salle(t, haut=(92, 62, 60), bas=(150, 104, 78), fen=(255, 224, 160)):
    """La Grande Chambre, vue du fond : lambris, hautes fenêtres."""
    O = (54, 34, 42); t.forme([(-4, -4), (260, -4), (260, 206), (-4, 206)], haut, contour=None)
    for k in range(6):
        x = 21 + k * 43; t.forme([(x - 12, 88), (x - 12, 22), (x, 6), (x + 12, 22), (x + 12, 88)], fen, contour=O, ep=1.6); t.trait([(x, 7), (x, 88)], O, 1.2); t.trait([(x - 12, 48), (x + 12, 48)], O, 1.2)
    for k in range(9): t.forme([(k * 32 - 6, 92), (k * 32 + 24, 92), (k * 32 + 24, 134), (k * 32 - 6, 134)], tuple(int(v * 1.12) for v in haut), contour=O, ep=1)
    t.trait([(-4, 90), (260, 90)], (206, 158, 88), 2.4); t.forme([(-4, 138), (260, 138), (260, 206), (-4, 206)], bas, contour=O, ep=1.4)


def gtr_vue():
    """Le Grand Tribunal, dedans : il monte jusqu'au ciel (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(981); O = (62, 56, 84)
    degrade(sc, (74, 84, 140), (244, 216, 186)); X = 128
    for s in (-1, 1): t.forme([(X + s * 44, 12), (X + s * 140, 6), (X + s * 140, 206), (X + s * 100, 206), (X + s * 112, 150)], (158, 152, 184), contour=O, ep=1)
    for j in range(5):                                                                                                  # des galeries, l'une au-dessus de l'autre, vers le fond
        y = 14 + j * 27; w = 44 + j * 17; h = 27; c = tuple(int(v * (.98 - j * .05)) for v in (214, 212, 226))
        for s in (-1, 1):
            t.forme([(X + s * w, y), (X + s * 140, y - 5), (X + s * 140, y + h - 3), (X + s * w, y + h)], c, contour=O, ep=1.1)
            for q in range(5): x = X + s * (w + 9 + q * (118 - w) / 5); t.forme([(x - 5, y + h - 3), (x - 5, y + 11), (x, y + 6), (x + 5, y + 11), (x + 5, y + h - 3)], (255, 214, 140) if (q + j) % 3 else (110, 104, 146), contour=O, ep=.8)
            t.trait([(X + s * w, y + 1), (X + s * 140, y - 4)], (214, 168, 92), 1.6)
    L = ellipse_pts(X, 6, 40, 30, 36); t.lueur(L, (170, 130, 80), 40, 1.1)
    t.forme([(X - 46, 206), (X - 20, 96), (X + 20, 96), (X + 46, 206)], (158, 40, 58), contour=O, ep=1.2)                  # l'escalier et son tapis
    for s in (-1, 1): t.forme([(X + s * 46, 206), (X + s * 20, 96), (X + s * 30, 96), (X + s * 92, 206)], (226, 222, 234), contour=O, ep=1.2)
    for k in range(13): u = k / 13; y = 97 + 108 * u ** 1.5; w = 30 + 61 * u ** 1.5; t.trait([(X - w, y), (X + w, y)], (122, 92, 116), .8)
    t.trait([(X, 26), (X, 78)], (222, 176, 96), 3); t.trait([(X - 26, 38), (X + 26, 38)], (222, 176, 96), 2.6); t.forme(ellipse_pts(X, 28, 4.4, 4.4, 18), (240, 200, 120), contour=O, ep=1)          # la grande balance suspendue
    for s in (-1, 1): t.trait([(X + s * 26, 38), (X + s * 34, 60)], (222, 176, 96), 1); t.trait([(X + s * 26, 38), (X + s * 18, 60)], (222, 176, 96), 1); t.forme(lisse_ouvert([(X + s * 16, 60), (X + s * 21, 67), (X + s * 31, 67), (X + s * 36, 60)], 6), (240, 200, 120), contour=O, ep=1)
    gt_groupe(t, 92, 192, 34, 9)
    pt(t, 192, 190, 24, (120, 30, 48), (214, 210, 220), peau=(250, 222, 200)); t.trait([(203, 190), (203, 142)], (206, 158, 88), 2); t.forme(ellipse_pts(203, 140, 3, 3, 14), (255, 222, 130), contour=O, ep=.8)
    vignette(t, .22); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def gt_nox(t, x, sol, h, demon=False):
    """Nox, debout, de face : le même visage, toujours."""
    k = h / 100; O = (16, 12, 24); y = lambda v: sol - v * k                                                              # noqa: E731
    if demon:
        for s in (-1, 1):
            A = lisse([(x + s * 8 * k, y(70)), (x + s * 40 * k, y(112)), (x + s * 74 * k, y(118)), (x + s * 92 * k, y(96)), (x + s * 84 * k, y(78)), (x + s * 78 * k, y(56)), (x + s * 64 * k, y(66)), (x + s * 54 * k, y(42)), (x + s * 40 * k, y(56)), (x + s * 26 * k, y(36)), (x + s * 10 * k, y(52))], 8)
            t.forme(A, (36, 20, 58), contour=(120, 74, 190), ep=1.4 * k); [t.trait(lisse_ouvert([(x + s * 40 * k, y(110)), (x + s * a * k, y(b))], 5), (90, 56, 144), 1.4 * k) for a, b in ((78, 58), (54, 44), (27, 38))]
        t.trait_effile(lisse_ouvert([(x + 6 * k, y(20)), (x + 34 * k, y(14)), (x + 48 * k, y(30)), (x + 60 * k, y(22))], 9), (44, 26, 70), 5 * k, 1.4)
    t.forme(lisse_ouvert([(x - 19 * k, y(0)), (x - 15 * k, y(40)), (x - 15 * k, y(72)), (x - 7 * k, y(80)), (x + 7 * k, y(80)), (x + 15 * k, y(72)), (x + 15 * k, y(40)), (x + 19 * k, y(0))], 8), (24, 20, 34), contour=O, ep=1.4 * k)
    t.forme([(x - 5 * k, y(80)), (x + 5 * k, y(80)), (x + 1 * k, y(58)), (x - 1 * k, y(58))], (62, 52, 82), contour=None); t.trait([(x, y(58)), (x, y(2))], (58, 50, 76), 1 * k); [t.trait([(x + s * 6 * k, y(79)), (x + s * 2 * k, y(52))], (150, 154, 180), .9 * k) for s in (-1, 1)]
    for s in (-1, 1): capsule(t, (x + s * 14 * k, y(72)), (x + s * 17 * k, y(42)), 4.6 * k, (24, 20, 34), O, 1.1 * k); t.forme(ellipse_pts(x + s * 17.4 * k, y(37), 3.2 * k, 3.8 * k, 14), (240, 226, 232), contour=O, ep=.9 * k)
    t.forme(lisse([(x - 11 * k, y(48)), (x - 14 * k, y(78)), (x - 11 * k, y(98)), (x, y(105)), (x + 11 * k, y(98)), (x + 14 * k, y(78)), (x + 11 * k, y(48)), (x + 6 * k, y(66)), (x, y(82)), (x - 6 * k, y(66))], 9), (224, 226, 240), contour=O, ep=1.3 * k)
    t.forme(ellipse_pts(x, y(89), 8 * k, 9.6 * k, 26), (242, 228, 234), contour=O, ep=1 * k)
    t.forme(lisse([(x - 10 * k, y(88)), (x - 9 * k, y(100)), (x, y(105)), (x + 9 * k, y(100)), (x + 10 * k, y(88)), (x + 5 * k, y(96)), (x + 1 * k, y(94)), (x - 4 * k, y(97))], 7), (232, 234, 246), contour=O, ep=.8 * k)
    for s in (-1, 1):
        t.forme(ellipse_pts(x + s * 3.5 * k, y(88), 1.7 * k, 1.5 * k, 12), (62, 24, 100), contour=O, ep=.6 * k); t.trait([(x + s * 1.6 * k, y(91)), (x + s * 5.6 * k, y(92))], (110, 100, 130), .8 * k)
        if demon: t.trait_effile(lisse_ouvert([(x + s * 6 * k, y(101)), (x + s * 10 * k, y(112)), (x + s * 6 * k, y(122))], 7), (52, 38, 74), 5 * k, 1)
    t.trait(lisse_ouvert([(x - 2.6 * k, y(83.4)), (x + 1 * k, y(82.4)), (x + 3.4 * k, y(84.2))], 5), (130, 60, 90), .9 * k)


def gtr_entree():
    """Il est venu seul, à pied, par le milieu (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(982); O = (50, 40, 62); X = 128
    degrade(sc, (150, 130, 140), (214, 190, 176)); P = [(X - 40, 142), (X - 40, 30), (X - 26, 8), (X, -2), (X + 26, 8), (X + 40, 30), (X + 40, 142)]
    t.lueur(P, (150, 120, 80), 40, 1); sc.marquer_lueur(t.forme(P, (255, 240, 212), contour=O, ep=2.4))
    for s in (-1, 1): t.forme([(X + s * 40, 142), (X + s * 40, 30), (X + s * 74, 16), (X + s * 74, 152)], (124, 78, 56), contour=O, ep=1.6); t.trait([(X + s * 47, 40), (X + s * 67, 32)], (206, 158, 88), 2); t.trait([(X + s * 47, 110), (X + s * 67, 116)], (206, 158, 88), 2)
    t.forme([(-4, 142), (260, 142), (260, 206), (-4, 206)], (188, 172, 176), contour=O, ep=1.2); t.forme([(X - 34, 142), (X + 34, 142), (X + 92, 206), (X - 92, 206)], (150, 38, 56), contour=O, ep=1.2)
    t.forme([(X - 9, 172), (X + 9, 172), (X + 40, 206), (X - 30, 206)], (60, 20, 40), contour=None, opacite=.5)
    gt_nox(t, X, 174, 126)
    C = [(120, 60, 60), (70, 90, 120), (120, 100, 70), (70, 110, 90), (110, 80, 120), (150, 120, 90), (60, 60, 80)]; H_ = [(60, 40, 30), (30, 30, 40), (190, 160, 110), (150, 80, 50), (180, 180, 190), (90, 60, 40)]
    for s in (-1, 1):                                                                                                    # la foule s'écarte
        for q in range(3):
            for k in range(5 - q): x = X + s * (52 + q * 14 + k * 21); pt(t, x, 158 + q * 21, 46 + q * 9, rnd.choice(C), rnd.choice(H_), long=rnd.choice((0, 0, .5)))
    vignette(t, .34); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def gtr_chaos():
    """Un éclat de rire, dans la Grande Chambre (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(983); O = (50, 34, 42)
    gt_salle(t); t.lueur(ellipse_pts(126, 110, 60, 70, 40), (120, 86, 46), 40, 1); P = PERSO["Chaos"]
    gt_nox(t, 36, 158, 74)
    buste_p(t, P, "rire" if "rire" in getattr(PG, "EXPRESSIONS", {}) else "sourire", 136, 128)
    for k in range(9): a = -2.7 + k * .28; t.trait([(136 + math.cos(a) * 74, 92 + math.sin(a) * 74), (136 + math.cos(a) * 84, 92 + math.sin(a) * 84)], (255, 236, 170), 2)
    t.forme([(70, 206), (70, 176), (204, 176), (204, 206)], (140, 88, 58), contour=O, ep=1.6); t.trait([(68, 176), (206, 176)], (224, 180, 104), 4); [t.trait([(x, 180), (x, 206)], (92, 54, 44), 2) for x in range(82, 204, 16)]
    for s, x in ((-1, 106), (1, 168)): t.forme(ellipse_pts(x, 173, 9, 6.4, 20), (244, 222, 212), contour=O, ep=1.2); [t.trait([(x - 5 + q * 3.4, 171), (x - 5 + q * 3.4, 177)], (180, 130, 126), .9) for q in range(4)]
    x = 232; pt(t, x, 206, 66, JA_V, (238, 126, 48), peau=(252, 222, 200)); t.forme(ellipse_pts(x, 152, 3, 3.6, 14), (150, 40, 56), contour=O, ep=.8); t.forme(ellipse_pts(x, 156.6, 2, 3.4, 12), (232, 110, 120), contour=O, ep=.7); [t.trait([(x + s * 2, 146), (x + s * 5, 143 + (s > 0) * 5)], O, 1.2) for s in (-1, 1)]; [capsule(t, (x + s * 9, 166), (x + s * 10, 150), 2.6, JA_V, O, .8) for s in (-1, 1)]
    vignette(t, .28); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=0)


def gtr_lampe():
    """La boîte de Seth (la lampe froide : monde 5 ; la lettre : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(984); O = (64, 44, 44)
    degrade(sc, (40, 34, 58), (84, 62, 66)); t.lueur(ellipse_pts(150, 104, 90, 70, 40), (120, 76, 34), 46, 1.1); t.forme([(-4, 128), (260, 128), (260, 206), (-4, 206)], (112, 78, 62), contour=O, ep=1.4); [t.trait([(-4, y), (260, y)], (88, 58, 52), 1.2) for y in (146, 168, 190)]
    t.forme([(18, 176), (24, 98), (136, 92), (142, 172)], (176, 134, 92), contour=O, ep=1.8); t.forme([(24, 98), (10, 84), (118, 76), (136, 92)], (206, 164, 116), contour=O, ep=1.5); t.forme([(136, 92), (142, 172), (156, 160), (150, 84)], (138, 100, 70), contour=O, ep=1.4)
    t.forme([(46, 124), (110, 120), (112, 150), (48, 154)], (248, 240, 220), contour=O, ep=1.1); [t.trait([(54, y), (54 + w, y - 1)], (74, 60, 80), 1.6) for y, w in ((132, 34), (140, 26))]
    S_ = ellipse_pts(98, 139, 6, 6, 22); t.forme(S_, (255, 206, 90), contour=(170, 110, 40), ep=1); [t.trait([(98 + math.cos(a * .785) * 8, 139 + math.sin(a * .785) * 8), (98 + math.cos(a * .785) * 11, 139 + math.sin(a * .785) * 11)], (230, 170, 60), 1.3) for a in range(8)]; [t.forme(ellipse_pts(98 + s * 2.6, 138, 2.1, 2.1, 12), (60, 50, 70), contour=None) for s in (-1, 1)]; t.trait([(95, 138), (101, 138)], (60, 50, 70), 1)
    for k, (x, y, r, c) in enumerate(((30, 188, -.2, (150, 186, 214)), (60, 192, .15, (214, 170, 130)), (96, 190, -.08, (160, 200, 150)))): c_, s_ = math.cos(r), math.sin(r); t.forme([(x + a * c_ - b * s_, y + a * s_ + b * c_) for a, b in ((-15, -9), (15, -9), (15, 9), (-15, 9))], c, contour=(250, 246, 236), ep=2)
    gt_lampe_cuivre(sc, 186, 152, 2.1, True)
    t.forme([(206, 188), (214, 160), (250, 168), (242, 198)], (252, 246, 228), contour=O, ep=1.1); [t.trait([(217 - q * .9, 168 + q * 5), (240 - q * .9 - (q % 2) * 6, 173 + q * 5)], (70, 60, 92), 1) for q in range(4)]
    for s in (-1, 1): t.trait(ellipse_pts(150 + s * 8, 190, 6.6, 6.6, 24) + ellipse_pts(150 + s * 8, 190, 6.6, 6.6, 24)[:1], (60, 50, 60), 1.8)
    t.trait([(148.6, 189), (151.4, 189)], (60, 50, 60), 1.6); t.trait([(155, 186), (159, 190), (157, 194)], (220, 230, 245), 1)
    vignette(t, .4); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def gtr_verdict():
    """Six personnes debout, qui disent ce qu'elles pensent (verdict : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(985); O = (50, 34, 42); PE = (248, 218, 196)
    gt_salle(t); t.forme([(-4, 170), (260, 170), (260, 206), (-4, 206)], (118, 74, 54), contour=O, ep=1.6); t.trait([(-4, 170), (260, 170)], (224, 180, 104), 4); [t.forme([(k * 36 - 2, 178), (k * 36 + 26, 178), (k * 36 + 26, 206), (k * 36 - 2, 206)], (140, 90, 62), contour=O, ep=1) for k in range(8)]
    for x, h, v, c, l in ((30, 92, (110, 140, 84), (150, 84, 50), .5), (72, 98, (226, 226, 234), (92, 60, 50), .7), (114, 102, (130, 84, 60), (50, 40, 44), 0), (156, 94, (160, 50, 60), (90, 62, 44), 0), (196, 90, (92, 100, 150), (170, 120, 70), 0)): pt(t, x, 196, h, v, c, long=l, peau=PE); [t.forme(ellipse_pts(x + s * h * .036, 196 - h * .87, 1.5, 1.9, 10), (50, 34, 44), contour=None) for s in (-1, 1)]; t.trait([(x - 2.4, 196 - h * .815), (x + 2.4, 196 - h * .815)], (150, 80, 76), 1.2)
    t.forme([(-4, 178), (212, 178), (212, 206), (-4, 206)], (118, 74, 54), contour=O, ep=1.4); t.trait([(-4, 178), (212, 178)], (224, 180, 104), 4)
    LU = [(218, -4), (252, -4), (264, 206), (206, 206)]; t.forme(LU, (255, 236, 186), contour=None, opacite=.25)
    x = 236; pt(t, x, 200, 76, (112, 100, 92), (240, 238, 240), peau=PE); t.forme(lisse([(x - 7, 136), (x + 7, 136), (x + 6, 143), (x, 149), (x - 6, 143)], 7), (232, 230, 236), contour=(130, 120, 134), ep=.9); [t.forme(ellipse_pts(x + s * 2.8, 132, 1.3, 1.7, 10), (50, 34, 44), contour=None) for s in (-1, 1)]; t.trait([(x + 15, 200), (x + 14, 160)], (120, 78, 50), 2.6)
    vignette(t, .28); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def gtr_noir():
    """Il souffle la lumière (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(986)
    degrade(sc, (10, 6, 20), (30, 18, 46)); X = 78
    for k in range(120):                                                                                                  # quatre mille lampes : à gauche elles sont déjà mortes
        x, y = rnd.uniform(4, 252), rnd.uniform(10, 150)
        if abs(x - X) < 30 and y > 30: continue
        v = ellipse_pts(x, y, 1.6, 2, 10)
        if x > 150 + (y - 80) * .3: t.lueur(v, (190, 120, 40), 6, 1.2); sc.marquer_lueur(t.forme(v, (255, 226, 140), contour=None))
        else: t.forme(v, (66, 56, 84), contour=None); t.trait(lisse_ouvert([(x, y - 3), (x + 2, y - 8), (x - 1, y - 13)], 5), (84, 74, 104), .8)
    buste_p(t, PERSO["Nox"], "neutre", X, 136)
    for k in range(5): t.trait_effile(lisse_ouvert([(X + 32, 128 + k * 3), (X + 66, 116 + k * 7), (X + 104, 120 + k * 10 - 14), (X + 140 + k * 6, 96 + k * 17)], 9), (150, 110, 214) if k % 2 else (86, 52, 140), 5 - k * .5, .6)
    vignette(t, .46); return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def gtr_coupole():
    """Le Dévoreur des Ombres, tout en haut (forme démoniaque : fiche de Nox ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(987); X = 128
    degrade(sc, (18, 12, 40), (150, 82, 110)); etoiles(t, 70, 70, 113)
    for j in range(5):                                                                                                    # le noir tourne autour de lui
        for s in range(4): a0 = s * 1.571 + j * .5; P = [(X + math.cos(a0 + q * .16) * (138 - j * 18 - q * 5), 86 + math.sin(a0 + q * .16) * (92 - j * 12 - q * 3)) for q in range(12)]; t.trait_effile(P, [(24, 14, 44), (52, 30, 88), (36, 20, 64), (76, 44, 124), (28, 16, 50)][j], 17 - j * 2, 1.5)
    t.lueur(ellipse_pts(X, 92, 54, 62, 36), (100, 50, 170), 40, 1.1)
    gt_nox(t, X, 168, 122, demon=True)
    for s in (-1, 1): e = ellipse_pts(X + s * 4.3, 60.6, 2.4, 1.6, 12); t.lueur(e, (150, 80, 240), 7, 1.7); sc.marquer_lueur(t.forme(e, (220, 180, 255), contour=None))
    t.forme(lisse_ouvert([(-4, 190), (60, 176), (128, 172), (196, 176), (260, 190)], 9) + [(260, 208), (-4, 208)], (72, 62, 92), contour=(30, 24, 46), ep=1.6); [t.trait([(X + a, 174 + abs(a) * .09), (X + a * 1.7, 206)], (50, 42, 70), 1.2) for a in range(-110, 111, 22)]
    gt_groupe(t, 92, 206, 24, 9); vignette(t, .4); return sc, dict(pan=0, particules=PART_OMBRES, pulse=1)


def gtr_fin():
    """Un poignet, une main gantée, une épée (fin de Nox par Angel et Karia : DidiKaria ; mise en scène : PROPOSITION). On ne montre pas de blessure."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(988); O = (18, 12, 28)
    degrade(sc, (24, 14, 46), (92, 50, 96)); C_ = (128, 98)
    for k in range(26): a = k * .2417; t.forme([C_, (128 + math.cos(a) * 210, 98 + math.sin(a) * 210), (128 + math.cos(a + .1) * 210, 98 + math.sin(a + .1) * 210)], (255, 236, 190) if k % 2 else (190, 140, 230), contour=None, opacite=.13)
    buste_p(t, PERSO["Karia"], "colere", 38, 104, couleur_sort=(60, 150, 255)); buste_p(t, PERSO["Angel (démon)"], "colere", 214, 108)
    capsule(t, (128, -10), (128, 58), 15, (24, 20, 34), O, 1.6); t.forme(ellipse_pts(128, 70, 11, 13, 24), (242, 228, 234), contour=O, ep=1.4); [capsule(t, (120 + q * 5.2, 78), (120 + q * 5.2, 93 + (q in (1, 2)) * 4), 2.7, (242, 228, 234), O, .8) for q in range(4)]; t.trait([(117, 62), (139, 62)], (190, 196, 220), 3)       # la main de Nox
    capsule(t, (92, 204), (106, 74), 11.5, (22, 24, 40), O, 1.6); t.forme(ellipse_pts(108, 60, 13, 11, 26), (30, 30, 46), contour=O, ep=1.6); [capsule(t, (112, 51 + q * 6), (138, 49 + q * 6.4), 3.6, (30, 30, 46), O, 1.1) for q in range(4)]                                                # celle de Karia, qui la tient
    for d in (0, 5): p = lisse_ouvert([(90 + d, 196), (95 + d, 150), (99 + d, 108), (105 + d, 72)], 9); t.lueur(p, (30, 90, 220), 5, 1.2); t.trait(p, (110, 190, 255), 1.6)
    A, B = (206, 190), (112, 104); nx, ny = 5 * .675, -5 * .738
    t.lueur([A, B], (220, 170, 80), 16, 1.6); sc.marquer_lueur(t.forme([(A[0] + nx, A[1] + ny), (B[0] + 6 + nx * .8, B[1] + 6 + ny * .8), (B[0] - 6, B[1] - 6), (B[0] + 6 - nx * .8, B[1] + 6 - ny * .8), (A[0] - nx, A[1] - ny)], (255, 246, 216), contour=(236, 176, 80), ep=1.4)); t.trait([(192, 196), (216, 170)], (226, 176, 80), 5)
    E_ = ellipse_pts(112, 104, 8, 8, 22); t.lueur(E_, (255, 230, 170), 26, 2); sc.marquer_lueur(t.forme(E_, (255, 255, 246), contour=None))
    vignette(t, .4); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def gtr_cendre():
    """Il se défait, comme de l'encre dans l'eau (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(989); X = 118
    degrade(sc, (54, 52, 96), (250, 190, 160)); t.lueur(ellipse_pts(226, 146, 30, 26, 30), (210, 140, 80), 46, 1.4); t.forme(lisse_ouvert([(-4, 186), (128, 174), (260, 184)], 9) + [(260, 208), (-4, 208)], (92, 80, 112), contour=(50, 42, 70), ep=1.4)
    gt_nox(t, X, 178, 134)
    for k in range(190):
        u = rnd.random() ** .8; y = 178 - rnd.uniform(0, 1) * 138; x = X + 4 + u * 134 + rnd.uniform(-8, 8); yy = y - u * 40 + 10 * math.sin(u * 7 + k); r = (1 - u) * 5.4 + .7
        t.forme(ellipse_pts(x, yy, r, r * .8, 12), rnd.choice([(24, 20, 34), (46, 30, 70), (84, 56, 124), (224, 226, 240) if y < 90 else (30, 24, 44)]), contour=None, opacite=.95 - u * .5)
    vignette(t, .26); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def gtr_main():
    """Le matin, et une main (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(990); O = (112, 66, 70); PE, PO = (252, 224, 206), (232, 188, 172)
    degrade(sc, (150, 150, 196), (255, 222, 184)); t.lueur(ellipse_pts(40, 60, 26, 26, 30), (200, 150, 90), 50, 1.4); nuages_bande(t, 168, 9, (228, 196, 204), (255, 234, 222), rnd)
    capsule(t, (276, 178), (190, 132), 25, (34, 28, 40), (18, 14, 24), 2); capsule(t, (200, 138), (184, 129), 22, (150, 30, 44), (70, 14, 26), 1.6)
    F = [((128, 92), (66, 68), 9.4), ((120, 106), (48, 94), 10), ((122, 121), (50, 120), 9.6), ((130, 134), (68, 142), 8.4)]
    for a, b, r in F: capsule(t, a, b, r, PE, O, 1.7)
    t.forme(lisse([(182, 106), (150, 82), (124, 84), (110, 104), (114, 130), (132, 146), (162, 148), (184, 142)], 10), PE, contour=O, ep=1.8); capsule(t, (156, 90), (110, 52), 9.4, PE, O, 1.7); t.forme(ellipse_pts(152, 100, 17, 15, 24), PE, contour=None)
    for a, b, r in F: t.forme(ellipse_pts(a[0] + 6, a[1] + 2, 12, r - 1, 18), PE, contour=None); t.forme(ellipse_pts(b[0] - 2, b[1] - 1, 4.6, 4, 14), (250, 206, 200), contour=(200, 140, 140), ep=.8)
    for x, y in ((124, 96), (119, 109), (123, 122), (131, 134)): t.trait(lisse_ouvert([(x - 2, y - 4), (x + 2, y), (x - 1, y + 4)], 5), PO, 1.6)
    t.trait(lisse_ouvert([(146, 116), (152, 113.6), (159, 112.6)], 6), (176, 60, 74), 1.7)                                       # une toute petite coupure
    vignette(t, .2); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def gtr_banc():
    """Quatre places (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(991)
    degrade(sc, (164, 188, 226), (255, 226, 190)); t.forme(lisse_ouvert([(-4, 132), (120, 124), (260, 130)], 9) + [(260, 206), (-4, 206)], (150, 176, 118), contour=(80, 104, 70), ep=1.2); ecole(t, 196, 130, .8); marronnier(t, 70, 172, 134, rnd)
    banc_trois(t, 104, 168, 120, "SANC", 0, rnd); gt_lampe_cuivre(sc, 121, 164, .72, True)
    for s in (-1, 1): R_ = ellipse_pts(88 + s * 5, 165, 3.8, 3.4, 18); t.trait(R_ + R_[:1], (60, 50, 60), 1.4)
    t.trait([(87, 165), (89, 165)], (60, 50, 60), 1.2); t.forme(lisse([(76, 134), (83, 130), (90, 134), (84, 140)], 6), (214, 140, 60), contour=(130, 76, 36), ep=1)
    gt_groupe(t, 170, 200, 40, 9.4); pt(t, 158, 200, 30, (112, 100, 92), (240, 238, 240))
    vignette(t, .2); return sc, dict(pan=0, particules=PART_PETALES if "PART_PETALES" in globals() else PART_POUSSIERE, pulse=1)


def fin_chapitre_5():
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(992)
    t.poser(t.couche_unie((6, 5, 14)), Image.new("L", t.img.size, 255)); gt_lampe_cuivre(sc, 128, 66, .95, True)
    d = ImageDraw.Draw(t.img); T = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    d.text((128 * t.k, 100 * t.k), "Fin du chapitre 5", fill=(210, 206, 224), font=ImageFont.truetype(T, int(16 * t.k)), anchor="mm")
    d.text((128 * t.k, 124 * t.k), "Le Procès de Nox", fill=(226, 180, 120), font=ImageFont.truetype(T, int(10 * t.k)), anchor="mm")
    return sc, dict(pan=0, particules=PART_AUCUNE, pulse=1)


CINEMATIQUES += [
    ("gtr_vue", gtr_vue, "Chapitre 5, final : le Grand Tribunal (PROPOSITION)"), ("gtr_entree", gtr_entree, "Chapitre 5, final : Nox entre (PROPOSITION)"),
    ("gtr_chaos", gtr_chaos, "Chapitre 5, final : Chaos rit (PROPOSITION)"), ("gtr_lampe", gtr_lampe, "Chapitre 5, final : la boîte de Seth (PROPOSITION)"),
    ("gtr_verdict", gtr_verdict, "Chapitre 5, final : le verdict (DidiKaria)"), ("gtr_noir", gtr_noir, "Chapitre 5, final : il souffle la lumière (PROPOSITION)"),
    ("gtr_coupole", gtr_coupole, "Chapitre 5, final : le Dévoreur des Ombres (fiche de Nox)"), ("gtr_fin", gtr_fin, "Chapitre 5, final : Angel et Karia (DidiKaria)"),
    ("gtr_cendre", gtr_cendre, "Chapitre 5, final : la fin de Nox (DidiKaria)"), ("gtr_main", gtr_main, "Chapitre 5, final : le matin (PROPOSITION)"),
    ("gtr_banc", gtr_banc, "Chapitre 5, final : quatre places (PROPOSITION)"), ("fin_chapitre_5", fin_chapitre_5, "Fin du chapitre 5"),
]


FT_C = ((226, 70, 80), (246, 196, 70), (84, 156, 230), (110, 196, 120), (190, 120, 220), (250, 240, 226))


def ft_lampion(sc, x, y, r, c=(255, 150, 70)):
    t = sc.t; F = ellipse_pts(x, y, r, r * .86, 20); t.lueur(F, tuple(int(v * .62) for v in c), r * 1.6, 1.2); sc.marquer_lueur(t.forme(F, c, contour=(130, 60, 40), ep=max(.6, r * .11))); t.forme(ellipse_pts(x, y, r * .5, r * .5, 14), (255, 232, 170), contour=None); t.trait([(x - r * .5, y - r * .9), (x + r * .5, y - r * .9)], (120, 70, 40), max(1, r * .24))


def ft_guirlande(sc, a, b, creux, n, rnd, r=0):
    """Une guirlande de fanions ; ou de lampions, si r > 0."""
    t = sc.t; P = [(a[0] + (b[0] - a[0]) * q / 24, a[1] + (b[1] - a[1]) * q / 24 + creux * 4 * (q / 24) * (1 - q / 24)) for q in range(25)]; t.trait(P, (110, 80, 80), 1)
    for k in range(1, n):
        x, y = P[k * 24 // n]
        if r: ft_lampion(sc, x, y + r * 1.2, r, rnd.choice(((255, 150, 70), (255, 110, 90), (255, 196, 90))))
        else: t.forme([(x - 3.4, y), (x + 3.4, y), (x, y + 7.4)], FT_C[k % 6], contour=(90, 60, 70), ep=.6)


def ft_tente(t, x, y, k, c, rnd):
    O = (84, 44, 60)
    for q in range(6): t.forme([(x + (-18 + q * 6) * k, y), (x + (-16 + q * 5.4) * k, y - 17 * k), (x + (-16 + (q + 1) * 5.4) * k, y - 17 * k), (x + (-18 + (q + 1) * 6) * k, y)], c if q % 2 else (250, 238, 222), contour=O, ep=.6)
    for q in range(6): t.forme([(x + (-20 + q * 6.7) * k, y - 16 * k), (x, y - 33 * k), (x + (-20 + (q + 1) * 6.7) * k, y - 16 * k)], (250, 238, 222) if q % 2 else c, contour=O, ep=.6)
    t.trait([(x, y - 33 * k), (x, y - 40 * k)], O, 1); t.forme([(x, y - 40 * k), (x + 7 * k, y - 38 * k), (x, y - 35.6 * k)], FT_C[1], contour=O, ep=.6); t.forme([(x - 4 * k, y), (x, y - 13 * k), (x + 4 * k, y)], (110, 50, 50), contour=O, ep=.6)


def fet_vue():
    """Le Pays des Mille Fêtes, au bout du chemin (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1001)
    degrade(sc, (38, 36, 92), (240, 146, 122)); etoiles(t, 60, 70, 41)
    X, Y, R_ = 176, 74, 44; t.trait(ellipse_pts(X, Y, R_, R_, 60) + ellipse_pts(X, Y, R_, R_, 60)[:1], (250, 214, 140), 2.6); t.trait(ellipse_pts(X, Y, R_ - 7, R_ - 7, 60) + ellipse_pts(X, Y, R_ - 7, R_ - 7, 60)[:1], (214, 150, 110), 1.2)
    for k in range(12): a = k * math.pi / 6 + .1; t.trait([(X, Y), (X + math.cos(a) * R_, Y + math.sin(a) * R_)], (230, 170, 120), 1); ft_lampion(sc, X + math.cos(a) * R_, Y + math.sin(a) * R_ + 3, 4.2, [(255, 150, 70), (120, 200, 255), (255, 120, 150)][k % 3])
    for s in (-1, 1): t.trait([(X, Y), (X + s * 26, 134)], (120, 70, 90), 3)
    t.forme(lisse_ouvert([(24, 138), (70, 126), (150, 128), (232, 124), (262, 134)], 9) + [(262, 150), (24, 150)], (92, 60, 86), contour=(54, 32, 60), ep=1.2)
    for x, y, k, c in ((66, 132, .8, FT_C[2]), (104, 130, 1, FT_C[0]), (142, 131, .8, FT_C[3]), (214, 130, .95, FT_C[4]), (240, 133, .8, FT_C[0]), (84, 141, 1.05, FT_C[1]), (128, 143, 1.15, FT_C[0]), (170, 143, 1, FT_C[2]), (204, 143, 1.1, FT_C[1])): ft_tente(t, x, y, k, c, rnd)
    for a, b in (((40, 112), (112, 92)), ((112, 92), (186, 104)), ((186, 104), (256, 88))): ft_guirlande(sc, a, b, 9, 6, rnd, 3)
    t.forme([(-4, 146), (260, 146), (260, 206), (-4, 206)], (22, 26, 62), contour=None)
    for k in range(46): x, y = rnd.uniform(40, 252), rnd.uniform(149, 184); t.trait([(x, y), (x + rnd.uniform(3, 11), y)], rnd.choice(((236, 140, 80), (250, 200, 110), (120, 110, 190), (220, 100, 110))), 1.1)
    t.forme(lisse_ouvert([(-4, 172), (60, 166), (120, 180), (170, 206)], 9) + [(-4, 206)], (70, 48, 78), contour=(38, 24, 50), ep=1.4); t.forme(lisse_ouvert([(20, 206), (52, 184), (96, 164), (112, 148)], 8) + lisse_ouvert([(118, 148), (110, 170), (82, 190), (66, 206)], 8), (196, 138, 110), contour=(90, 56, 70), ep=1)
    gt_groupe(t, 14, 196, 36, 9.6)
    for k in range(3): x, y, c = ((58, 40, FT_C[1]), (100, 24, FT_C[0]), (28, 66, FT_C[2]))[k]; [t.trait([(x + math.cos(a * .524) * 4, y + math.sin(a * .524) * 4), (x + math.cos(a * .524) * 13, y + math.sin(a * .524) * 13)], c, 1.3) for a in range(12)]
    vignette(t, .22); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def fet_anniv():
    """Un gâteau de trop (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1002); O = (92, 52, 56)
    degrade(sc, (66, 36, 56), (150, 78, 70)); ft_guirlande(sc, (-6, 14), (130, 12), 14, 12, rnd); ft_guirlande(sc, (126, 12), (262, 14), 14, 12, rnd)
    for x, y, c in ((24, 58, FT_C[0]), (44, 46, FT_C[2]), (222, 50, FT_C[1]), (240, 64, FT_C[3])): t.trait(lisse_ouvert([(x, y + 16), (x + 3, y + 40), (x - 2, y + 66)], 5), (210, 180, 170), .9); t.forme(ellipse_pts(x, y, 12, 15, 26), c, contour=O, ep=1.1); t.forme(ellipse_pts(x - 4, y - 5, 3, 4, 12), (255, 250, 240), contour=None, opacite=.7)
    t.lueur(ellipse_pts(128, 140, 60, 30, 40), (200, 120, 60), 50, 1.3)
    buste_p(t, PERSO["Soren"], "surpris", 128, 104)
    for x, n in ((34, "Léo"), (222, "Élina")): buste_p(t, PERSO[n], "sourire", x, 74)
    t.forme([(-4, 164), (260, 164), (260, 206), (-4, 206)], (248, 240, 232), contour=O, ep=1.4); [t.forme([(k * 32 - 4, 176), (k * 32 + 12, 190), (k * 32 + 28, 176)], (232, 90, 96), contour=None) for k in range(9)]
    t.forme(lisse([(84, 178), (84, 150), (172, 150), (172, 178)], 3), (244, 206, 170), contour=O, ep=1.5); t.forme([(84, 160), (84, 146), (172, 146), (172, 160)] + [(172 - q * 11, 160 + (q % 2) * 7) for q in range(1, 8)], (252, 246, 240), contour=O, ep=1.2)
    for k in range(6): t.forme(ellipse_pts(94 + k * 14, 172, 3.4, 3.4, 14), (214, 50, 70), contour=O, ep=.7)
    for k in range(9): x = 92 + k * 9; t.trait([(x, 147), (x, 134)], FT_C[k % 5], 2.8); f = lisse([(x, 123), (x + 2.8, 129), (x, 133), (x - 2.8, 129)], 6); t.lueur(f, (240, 150, 60), 9, 1.5); sc.marquer_lueur(t.forme(f, (255, 232, 150), contour=None))
    vignette(t, .32); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def fet_vide():
    """La millième porte, ouverte sur rien (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1003); O = (96, 76, 84)
    degrade(sc, (120, 112, 138), (196, 190, 206)); X, Y = 134, 88
    for j in range(8):
        for i in range(11):
            x, y = -6 + i * 25, -4 + j * 25; d = math.hypot((x + 11 - X) / 1.1, y + 11 - Y)
            if d < 44: continue
            v = min(1, max(0, (d - 44) / 66)); c = tuple(int(232 + (a - 232) * v) for a in rnd.choice(FT_C)); t.forme([(x, y), (x + 22, y), (x + 22, y + 22), (x, y + 22)], c, contour=tuple(int(222 + (a - 222) * v) for a in O), ep=1.1)
            if v > .4: t.forme(ellipse_pts(x + 18, y + 12, 1.5, 1.5, 8), (250, 220, 140), contour=None)
    for r, o in ((66, .35), (54, .55), (44, 1)): t.forme(lisse([(X + math.cos(a * .449) * (r + (a % 3) * 4), Y + math.sin(a * .449) * (r + ((a + 1) % 3) * 4)) for a in range(14)], 6), (246, 247, 252), contour=None, opacite=o)
    for k in range(16): a = rnd.uniform(0, 6.28); r = rnd.uniform(38, 80); x, y = X + math.cos(a) * r, Y + math.sin(a) * r; t.forme([(x, y), (x + 5, y + 1), (x + 4, y + 5), (x - 1, y + 4)], rnd.choice(FT_C), contour=None, opacite=.85)
    for (dx, dy, c, r) in ((-20, -8, FT_C[0], 12), (22, -14, FT_C[2], 11), (2, 18, FT_C[1], 13)):
        x, y = X + dx, Y + dy; t.forme(ellipse_pts(x, y, r, r * 1.14, 24), c, contour=(110, 90, 100), ep=1.1, opacite=.9); [t.forme(ellipse_pts(x + s * r * .4, y - r * .15, r * .2, r * .28, 12), (246, 247, 252), contour=None) for s in (-1, 1)]; t.trait(lisse_ouvert([(x - r * .4, y + r * .4), (x, y + r * .6), (x + r * .4, y + r * .4)], 5), (246, 247, 252), 1.6)
    t.forme([(-4, 180), (260, 176), (260, 206), (-4, 206)], (150, 142, 160), contour=(110, 100, 120), ep=1.3); gt_groupe(t, 88, 198, 34, 11)
    vignette(t, .14); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def fet_bal():
    """Le Grand Bal (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1004)
    degrade(sc, (44, 34, 88), (170, 84, 104)); etoiles(t, 40, 40, 43)
    for a, b, c in (((-6, 20), (90, 12), 16), ((90, 12), (178, 14), 18), ((178, 14), (262, 24), 14)): ft_guirlande(sc, a, b, c, 5, rnd, 7)
    for x, k, c in ((28, 1.5, FT_C[0]), (76, 1.3, FT_C[2]), (184, 1.3, FT_C[3]), (232, 1.5, FT_C[1])): ft_tente(t, x, 114, k, c, rnd)
    for j in range(5):
        for i in range(6): t.forme([(107 + i * 7.4, 58 + j * 11), (113 + i * 7.4, 58 + j * 11), (113 + i * 7.4, 67 + j * 11), (107 + i * 7.4, 67 + j * 11)], FT_C[(i * 2 + j * 3) % 6], contour=(84, 44, 60), ep=.7)
    t.forme(ellipse_pts(128, 172, 150, 60, 60), (196, 130, 90), contour=(110, 60, 60), ep=1.4); [t.trait([(128 + a * .35, 114), (128 + a, 206)], (168, 104, 76), 1) for a in range(-160, 161, 32)]
    D = (((40, 146), 40, (JA_V, (238, 126, 48), 0), (JA_V, (36, 34, 46), .5)), ((206, 146), 42, ((22, 24, 40), (28, 32, 58), .4), ((36, 26, 44), (40, 28, 56), .7)), ((88, 134), 30, ((226, 190, 90), (90, 60, 40), 0), ((110, 160, 210), (60, 40, 40), .9)), ((168, 134), 30, ((150, 80, 110), (200, 190, 200), .5), ((90, 140, 90), (120, 70, 40), 0)))
    for (x, y), h, a, b in D:
        t.forme(ellipse_pts(x, y + 1, h * .42, h * .1, 20), (150, 92, 70), contour=None); pt(t, x - h * .2, y, h, a[0], a[1], long=a[2]); pt(t, x + h * .2, y, h, b[0], b[1], long=b[2]); t.trait([(x - h * .12, y - h * .56), (x, y - h * .62), (x + h * .12, y - h * .56)], (244, 220, 204), 2)
    x = 124; t.forme(ellipse_pts(x, 192, 30, 7, 26), (150, 92, 70), contour=None); pt(t, x - 11, 191, 60, (240, 234, 244), (204, 40, 56), long=1); pt(t, x + 12, 191, 62, JA_V, (222, 226, 236)); t.trait([(x - 4, 156), (x + 1, 150), (x + 6, 155)], (244, 220, 204), 2.6)       # Angel rit, Soren danse
    x = 178; pt(t, x, 196, 52, JA_V, (240, 152, 192), long=.9); [(t.forme(ellipse_pts(x + dx, 170 + dy, 4, 4.6, 14), (250, 246, 240), contour=(160, 130, 140), ep=.8), [t.forme(ellipse_pts(x + dx + s * 1.8, 162.6 + dy, 1.1, 3.6, 10), (250, 214, 220), contour=(160, 130, 140), ep=.6) for s in (-1, 1)]) for dx, dy in ((-13, 2), (13, 0), (0, 10), (-9, 16), (10, 17))]
    x = 72; pt(t, x, 194, 54, JA_V, (40, 60, 130)); t.forme([(x - 6, 141), (x + 6, 141), (x, 128)], FT_C[1], contour=(110, 70, 60), ep=.8)
    for k in range(70): a, b = rnd.uniform(0, 256), rnd.uniform(10, 200); t.forme([(a, b), (a + 2.6, b + .8), (a + 2, b + 2.8), (a - .6, b + 2)], rnd.choice(FT_C), contour=None)
    vignette(t, .24); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def fet_assis():
    """Deux chaises, au-dessus du bal (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1005); O = (36, 26, 54)
    degrade(sc, (32, 32, 84), (196, 110, 116)); etoiles(t, 90, 96, 47); [t.lueur(ellipse_pts(x, 134, 26, 10, 24), (190, 110, 60), 26, 1.1) for x in (40, 96, 160, 220)]
    for k in range(60): x, y = rnd.uniform(0, 256), rnd.uniform(122, 150); v = ellipse_pts(x, y, 1.5, 1.5, 8); sc.marquer_lueur(t.forme(v, rnd.choice(((255, 200, 110), (255, 150, 100), (255, 232, 170))), contour=None))
    for k in range(15): x = 6 + k * 17.6; pt(t, x, 156 + (k % 3) * 2, 15, rnd.choice(FT_C[:5]), rnd.choice([(60, 40, 40), (200, 160, 110), (40, 40, 60)]))
    t.forme([(-4, 160), (260, 160), (260, 206), (-4, 206)], (74, 50, 84), contour=O, ep=1.4)
    for x in range(-2, 262, 15): t.forme(lisse([(x, 166), (x - 2.6, 158), (x, 148), (x + 2.6, 158)], 6), (120, 92, 130), contour=O, ep=1)
    t.forme([(-4, 142), (260, 142), (260, 149), (-4, 149)], (150, 118, 154), contour=O, ep=1.4)
    for x in (100, 156):                                                                                                # deux chaises, de dos
        for s in (-1, 1): t.trait([(x + s * 15, 200), (x + s * 14, 128)], (92, 56, 60), 3.6)
        [t.trait([(x - 14, y), (x + 14, y)], (112, 70, 70), 3) for y in (134, 146, 158)]
    for x, m, c, l in ((100, (240, 234, 244), (204, 40, 56), 1), (156, (90, 90, 110), (152, 164, 152), .5)):
        t.forme(lisse_ouvert([(x - 14, 182), (x - 15, 138), (x - 8, 126), (x + 8, 126), (x + 15, 138), (x + 14, 182)], 8), m, contour=O, ep=1.4); t.forme(ellipse_pts(x, 110, 11, 13, 28), c, contour=O, ep=1.3)
        t.forme(lisse([(x - 12, 108), (x - 14, 124 + l * 36), (x - 5, 128 + l * 40), (x + 5, 128 + l * 40), (x + 14, 124 + l * 36), (x + 12, 108), (x, 98)], 8), c, contour=O, ep=1.2); [t.trait(lisse_ouvert([(x + d, 104), (x + d * 1.3, 116 + l * 18), (x + d, 126 + l * 36)], 5), tuple(int(v * .78) for v in c), 1) for d in (-6, 0, 6)]
    for x in (100, 156): [t.trait([(x - 14, y), (x + 14, y)], (112, 70, 70), 2.6) for y in (164, 176)]
    y = 188; [t.forme([(120 - q * .9 + q * .1, y - 16 + q * 2), (121 + q * .9, y - 16 + q * 2), (121.9 + q * .9, y - 14 + q * 2), (119 - q * .9, y - 14 + q * 2)], FT_C[q % 2 * 2], contour=None) for q in range(8)]; t.forme([(112.6, y), (128.4, y), (120.5, y - 17)], FT_C[5], contour=O, ep=1, opacite=.15); t.forme(ellipse_pts(120.5, y - 17.6, 2.4, 2.4, 12), FT_C[1], contour=O, ep=.7)
    vignette(t, .3); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [
    ("fet_vue", fet_vue, "Chapitre 6, monde 1 : le Pays des Mille Fêtes (PROPOSITION)"), ("fet_anniv", fet_anniv, "Chapitre 6, monde 1 : l'anniversaire (PROPOSITION)"),
    ("fet_vide", fet_vide, "Chapitre 6, monde 1 : la millième porte (PROPOSITION)"), ("fet_bal", fet_bal, "Chapitre 6, monde 1 : le Grand Bal (PROPOSITION)"),
    ("fet_assis", fet_assis, "Chapitre 6, monde 1 : deux chaises (PROPOSITION)"),
]


def gt_un(t, x, sol, h, g):
    v, c, l, e = g; pt(t, x, sol, h * e, v, c, long=l)


def pq_huit(t, x0, sol, h, pas):
    """Le groupe, sans lui (GT_G : Soren est le deuxième)."""
    for k, g in enumerate(q for i, q in enumerate(GT_G) if i != 1): gt_un(t, x0 + k * pas, sol, h, g)


def pq_nuage(t, x, y, r, c, rnd):
    for dx, dy, q in ((-1.3, .25, .62), (-.55, -.12, .86), (.35, -.3, 1), (1.15, .1, .74), (1.8, .35, .5)): t.forme(ellipse_pts(x + dx * r, y + dy * r, q * r, q * r * .8, 22), c, contour=None)
    t.forme([(x - 1.9 * r, y + .3 * r), (x + 2.3 * r, y + .3 * r), (x + 2 * r, y + .85 * r), (x - 1.6 * r, y + .85 * r)], c, contour=None)


def pq_mer(sc, y, tons, graine):
    t = sc.t; rnd = random.Random(graine)
    for k, c in enumerate(tons):
        Y = y + k * (200 - y) / len(tons)
        for x in range(-20, 290, 34): pq_nuage(t, x + rnd.uniform(-9, 9) + k * 13, Y + rnd.uniform(-3, 3), rnd.uniform(13, 18) + k * 2, c, rnd)
        t.forme([(-4, Y + 8), (260, Y + 8), (260, 206), (-4, 206)], c, contour=None)


def pq_bateau(sc, X, Y, k, coupe=False):
    """La Bonne Traversée, de profil ; X, Y : l'avant de la ligne de flottaison. coupe : il lui manque la poupe."""
    t = sc.t; O = (24, 28, 58); P = lambda *q: [(X + a * k, Y + b * k) for a, b in q]                                  # noqa: E731
    f = 150 if coupe else 190
    for q, a in enumerate((58, 86, 114) + (() if coupe else (142,))): t.forme(P((a, -52), (a + 13, -52), (a + 17, -82), (a + 4, -82)), (214, 74, 62), contour=O, ep=1); t.forme(P((a + 3, -76), (a + 16.4, -76), (a + 17, -84), (a + 4, -84)), (40, 40, 60), contour=O, ep=.8)
    for (a, b, y, h) in ((30, f - 6, -34, 12), (38, f - 12, -46, 12), (46, f - 18, -56, 10)): t.forme(P((a, y), (b, y), (b, y + h), (a - 4, y + h)), (250, 246, 236), contour=O, ep=.9)
    t.forme(lisse_ouvert(P((-14, -32), (2, 0), (12, 12)), 6) + P((f - 8, 12), (f, 0), (f + (0 if coupe else 6), -24)), (44, 62, 118), contour=O, ep=1.3); t.trait(P((-13, -30), (f + (0 if coupe else 5), -23)), (246, 206, 110), 1.6 * k); t.trait(P((6, 6), (f - 3, 6)), (190, 60, 56), 2 * k)
    for (a, b, y) in ((38, f - 10, -28), (46, f - 16, -40), (54, f - 22, -51), (12, f - 6, -14)):
        for x in range(a, b, 8): sc.marquer_lueur(t.forme(ellipse_pts(X + x * k, Y + y * k, 1.5 * k, 1.5 * k, 8), (255, 226, 140), contour=None))


def pqt_vue():
    """La Bonne Traversée (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1101)
    degrade(sc, (86, 150, 226), (252, 226, 196)); t.lueur(ellipse_pts(214, 118, 16, 16, 30), (255, 220, 150), 50, 1.3); t.forme(ellipse_pts(214, 118, 15, 15, 30), (255, 246, 214), contour=None)
    for x, y, r in ((40, 40, 9), (170, 30, 11), (232, 62, 8), (96, 66, 7)): pq_nuage(t, x, y, r, (246, 240, 240), rnd)
    pq_mer(sc, 128, [(250, 226, 214)], 1102); pq_bateau(sc, 34, 138, 1)
    for q, a in enumerate((104, 132, 160, 188)):
        for j in range(4): t.forme(ellipse_pts(a - 8 + j * 9, 48 - j * 6, 5 + j * 2, 4 + j * 1.6, 18), (250, 246, 244), contour=None, opacite=.75 - j * .13)
    pq_mer(sc, 152, [(255, 240, 230), (238, 226, 238), (214, 214, 238)], 1103)
    t.forme(lisse_ouvert([(-4, 176), (40, 172), (96, 182), (120, 206)], 9) + [(-4, 206)], (92, 60, 86), contour=(54, 32, 60), ep=1.2); gt_groupe(t, 9, 196, 30, 10)
    vignette(t, .14); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def pqt_gala():
    """Une valse, avec un billet de trop (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1104); O = (92, 52, 50)
    degrade(sc, (74, 40, 58), (190, 110, 80)); t.forme([(-4, 118), (260, 118), (260, 206), (-4, 206)], (176, 108, 72), contour=None)
    for x in (22, 78, 178, 234): t.forme([(x - 15, 24), (x + 15, 24), (x + 15, 112), (x - 15, 112)], (40, 50, 104), contour=O, ep=1.6); [t.forme(ellipse_pts(x + rnd.uniform(-12, 12), rnd.uniform(30, 90), .9, .9, 6), (250, 246, 230), contour=None) for _ in range(9)]; pq_nuage(t, x - 3, 104, 6, (150, 160, 210), rnd); [t.trait([(x + a, 24), (x + a, 112)], (214, 170, 100), 1.4) for a in (-15, 0, 15)]
    t.trait([(128, -4), (128, 18)], (214, 170, 90), 2)
    for r, y, n in ((40, 20, 11), (27, 32, 8), (13, 42, 5)):
        t.trait(lisse_ouvert([(128 - r, y), (128, y + r * .22), (128 + r, y)], 8), (230, 186, 100), 2)
        for k in range(n): x = 128 - r + 2 * r * k / (n - 1); v = lisse([(x, y - 7), (x + 1.8, y - 3), (x, y), (x - 1.8, y - 3)], 5); t.lueur(v, (230, 160, 80), 8, 1.4); sc.marquer_lueur(t.forme(v, (255, 240, 190), contour=None))
    for k in range(9): t.trait([(128 + (k - 4) * 14, 118), (128 + (k - 4) * 52, 206)], (150, 88, 60), 1)
    for k in range(17):
        x = 6 + k * 15.4
        if abs(x - 128) > 44: pt(t, x, 138 + (k % 3) * 3, 34, rnd.choice([(60, 60, 90), (150, 60, 80), (90, 120, 110), (196, 160, 110)]), rnd.choice([(70, 46, 40), (210, 180, 130), (150, 150, 160), (40, 36, 50)]), long=rnd.choice((0, .6)))
    t.forme(ellipse_pts(128, 178, 54, 12, 40), (206, 146, 96), contour=None)
    pt(t, 142, 178, 74, (54, 74, 136), (222, 226, 236))                                                                      # lui
    t.forme(lisse([(106, 122), (120, 122), (125, 144), (138, 182), (112, 188), (86, 182), (102, 144)], 7), (92, 140, 214), contour=O, ep=1.3); t.forme(ellipse_pts(113, 111, 8.4, 9, 24), (244, 218, 200), contour=O, ep=1.1); t.forme(lisse([(104, 112), (104, 101), (113, 97), (122, 101), (122, 108), (113, 105)], 7), (236, 236, 242), contour=O, ep=1.1); t.forme(ellipse_pts(108, 99, 5, 4.6, 16), (236, 236, 242), contour=O, ep=1)
    t.trait(lisse_ouvert([(104, 130), (88, 124), (76, 112)], 6), (244, 218, 200), 4.4); t.trait(lisse_ouvert([(134, 130), (100, 126), (77, 112)], 6), (54, 74, 136), 4.6); t.forme(ellipse_pts(76, 111, 3.4, 3.4, 12), (244, 218, 200), contour=O, ep=.8)
    for k in range(4): t.trait(lisse_ouvert([(92 + k * 9, 178), (100 + k * 7, 160), (109 + k * 4, 146)], 5), (70, 112, 186), 1)
    vignette(t, .3); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def pqt_nuit():
    """Deux garçons, un bastingage (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (20, 20, 44)
    degrade(sc, (18, 24, 66), (92, 104, 172)); etoiles(t, 110, 100, 51); t.lueur(ellipse_pts(182, 48, 20, 20, 36), (150, 160, 220), 46, 1.2); t.forme(ellipse_pts(182, 48, 19, 19, 36), (250, 246, 226), contour=None); [t.forme(ellipse_pts(182 + a, 48 + b, r, r, 14), (228, 222, 210), contour=None) for a, b, r in ((-6, -4, 4), (6, 5, 3), (3, -9, 2.4))]
    pq_mer(sc, 122, [(150, 160, 214), (176, 186, 230), (128, 140, 200)], 1105)
    t.forme([(-4, 172), (260, 172), (260, 206), (-4, 206)], (66, 48, 62), contour=O, ep=1.3); [t.trait([(-4, y), (260, y)], (50, 36, 50), 1) for y in (180, 188, 197)]
    for x, v, c in ((102, (44, 56, 112), (64, 98, 190)), (150, (44, 56, 112), (226, 230, 240))):
        t.forme(lisse_ouvert([(x - 18, 206), (x - 19, 152), (x - 12, 138), (x + 12, 138), (x + 19, 152), (x + 18, 206)], 8), v, contour=O, ep=1.5)
        t.forme(ellipse_pts(x, 119, 13, 14.5, 30), (240, 214, 200), contour=O, ep=1.3)
        pic = [(x - 16, 130), (x - 19, 118), (x - 15, 108), (x - 16, 99), (x - 8, 101), (x - 3, 94), (x + 3, 100), (x + 11, 95), (x + 12, 104), (x + 19, 108), (x + 16, 118), (x + 17, 130), (x + 9, 134), (x, 131), (x - 9, 134)]
        t.forme(pic if c[0] > 100 else lisse(pic, 5), c, contour=O, ep=1.4); [t.trait([(x + a, 106), (x + a * 1.2, 126)], tuple(int(q * .8) for q in c), 1) for a in (-8, 0, 8)]
        t.trait(lisse_ouvert([(x - 17, 152), (x - 23, 162), (x - 8, 165)], 6), v, 8); t.trait(lisse_ouvert([(x + 17, 152), (x + 23, 162), (x + 8, 165)], 6), v, 8)
    for x in range(-2, 262, 26): t.trait([(x, 164), (x, 206)], (232, 232, 240), 2.4)
    for y in (166, 184): t.trait([(-4, y), (260, y)], (240, 240, 246), 4 if y == 166 else 2)
    t.forme([(118, 156), (130, 154), (132, 163), (120, 165)], (226, 196, 140), contour=O, ep=1); t.trait([(121, 158), (129, 157)], (120, 90, 60), .8)                    # le carnet
    vignette(t, .3); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def pqt_tient():
    """Il tient (idée de DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1106); O = (40, 20, 44); X, Y = 128, 92
    degrade(sc, (86, 60, 92), (120, 84, 110))
    for r, c in ((112, (150, 140, 168)), (98, (196, 192, 212)), (84, (232, 234, 244)), (72, (250, 251, 255))): t.forme(lisse([(X + math.cos(a * .393) * (r + (a % 3) * 4), Y + math.sin(a * .393) * (r * .92 + ((a + 1) % 3) * 4)) for a in range(16)], 7), c, contour=None)
    for k in range(34): a = rnd.uniform(0, 6.28); r = rnd.uniform(60, 128); x, y = X + math.cos(a) * r, Y + math.sin(a) * r; w = rnd.uniform(4, 11); t.forme([(x, y), (x + math.cos(a) * w, y + math.sin(a) * w), (x + math.cos(a) * w - 3, y + math.sin(a) * w + 3), (x - 3, y + 3)], rnd.choice([(150, 100, 70), (112, 72, 60), (44, 62, 118), (246, 206, 110)]), contour=O, ep=.6)
    t.forme([(-4, 164), (260, 164), (260, 206), (-4, 206)], (122, 78, 66), contour=O, ep=1.4); [t.trait([(X + a * .5, 164), (X + a, 206)], (90, 54, 52), 1) for a in range(-160, 161, 26)]
    for s in (-1, 1):                                                                                                        # le rouge : ce que le trou n'aime pas
        for q in range(4): P = [(X + s * 32, 104), (X + s * (44 + q * 5), 84 - q * 11), (X + s * (36 + q * 11), 66 - q * 13), (X + s * (52 + q * 16), 46 - q * 12)]; f = lisse_ouvert(P, 6); t.trait(f, (255, 90, 80), 4.4 - q * .8); t.trait(f, (255, 226, 214), 1.6)
        t.lueur(ellipse_pts(X + s * 32, 103, 7, 7, 18), (255, 90, 80), 26, 1.7); sc.marquer_lueur(t.forme(ellipse_pts(X + s * 32, 103, 6, 6, 18), (255, 236, 226), contour=None))
    t.forme(ellipse_pts(X, 190, 34, 6, 30), (80, 46, 48), contour=None)
    for s in (-1, 1): t.forme(lisse([(X + s * 2, 154), (X + s * 13, 154), (X + s * 17, 186), (X + s * 23, 192), (X + s * 7, 192), (X + s * 6, 180)], 5), (36, 40, 78), contour=O, ep=1.4)
    for s in (-1, 1): t.trait(lisse_ouvert([(X + s * 13, 124), (X + s * 26, 118), (X + s * 32, 104)], 6), O, 10.6); t.trait(lisse_ouvert([(X + s * 13, 124), (X + s * 26, 118), (X + s * 32, 104)], 6), (50, 62, 124), 8)
    t.forme(lisse([(X - 16, 118), (X + 16, 118), (X + 13, 158), (X - 13, 158)], 6), (50, 62, 124), contour=O, ep=1.5); t.trait([(X, 120), (X, 156)], (36, 46, 96), 1.4)
    c = (232, 234, 244); t.forme([(X - 14, 112), (X - 19, 102), (X - 14, 96), (X - 17, 86), (X - 8, 89), (X - 4, 80), (X + 2, 87), (X + 10, 81), (X + 11, 90), (X + 19, 93), (X + 14, 101), (X + 17, 111), (X + 8, 115), (X, 112), (X - 8, 116)], c, contour=O, ep=1.5); [t.trait([(X + a, 92), (X + a * 1.2, 109)], (190, 194, 214), 1) for a in (-8, 0, 8)]
    vignette(t, .2); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def pqt_coupe():
    """Juste (idée de DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1107); O = (26, 22, 48)
    degrade(sc, (34, 38, 92), (170, 130, 170)); etoiles(t, 60, 70, 53); pq_mer(sc, 146, [(150, 140, 190), (190, 172, 206), (132, 124, 180)], 1108)
    for r, c in ((40, (206, 206, 226)), (33, (240, 242, 250)), (26, (255, 255, 255))): t.forme(lisse([(226 + math.cos(a * .524) * (r + (a % 3) * 3), 92 + math.sin(a * .524) * (r + ((a + 1) % 3) * 3)) for a in range(12)], 7), c, contour=None)
    def coque(x0, x1, dy):                                                                                                   # un morceau de bateau, vu de trois quarts
        t.forme([(x0, 122 + dy), (x1, 122 + dy), (x1, 170 + dy), (x0, 170 + dy)], (44, 62, 118), contour=O, ep=1.5); t.forme([(x0, 112 + dy), (x1, 112 + dy), (x1, 122 + dy), (x0, 122 + dy)], (176, 122, 84), contour=O, ep=1.3); t.trait([(x0, 128 + dy), (x1, 128 + dy)], (246, 206, 110), 1.8); t.trait([(x0, 160 + dy), (x1, 160 + dy)], (190, 60, 56), 3)
    coque(-6, 84, 0); [sc.marquer_lueur(t.forme(ellipse_pts(x, 143, 3.2, 3.2, 14), (255, 226, 140), contour=O, ep=.8)) for x in range(6, 80, 15)]
    coque(138, 212, 4); [t.forme(ellipse_pts(x, 147, 3.2, 3.2, 14), (60, 64, 90), contour=O, ep=.8) for x in range(150, 206, 15)]
    for x, dy in ((84, 0), (138, 4)): f = [(x, 110 + dy), (x, 172 + dy)]; t.lueur([(x - 1, 110 + dy), (x + 1, 110 + dy), (x + 1, 172 + dy), (x - 1, 172 + dy)], (255, 80, 70), 18, 1.6); t.trait(f, (255, 90, 80), 3.4); t.trait(f, (255, 236, 226), 1.2)
    G = [q for i, q in enumerate(GT_G) if i != 1]; [gt_un(t, 7 + k * 9.4, 113, 32, g) for k, g in enumerate(G[:6] + [G[7], G[6]])]; t.trait([(74, 92), (84, 89)], (244, 220, 204), 1.8); t.forme(ellipse_pts(90, 88, 2.6, 2.6, 12), (255, 130, 70), contour=None)      # un portail, grand comme une pièce
    x, y = 166, 117; pt(t, x, y, 46, (50, 62, 124), (232, 234, 244)); t.forme(ellipse_pts(x, y - 35, 5, 5.4, 18), (244, 220, 204), contour=O, ep=1); t.forme([(x - 6, y - 35), (x - 7, y - 42), (x - 3, y - 41), (x, y - 46), (x + 3, y - 41), (x + 7, y - 42), (x + 6, y - 35), (x + 3, y - 38), (x, y - 36), (x - 3, y - 38)], (232, 234, 244), contour=O, ep=1); [t.forme(ellipse_pts(x + s * 2, y - 33.6, .9, 1.2, 8), (214, 40, 50), contour=None) for s in (-1, 1)]
    for s in (-1, 1): t.trait([(x + s * 3, y), (x + s * 9, y + 1)], O, 2.6)                                                  # les pointes de pied ouvertes
    vignette(t, .24); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def pqt_lumiere():
    """Très loin (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; X, Y = 182, 74
    degrade(sc, (20, 22, 62), (110, 78, 124)); etoiles(t, 90, 100, 57)
    for r, c, o in ((74, (190, 50, 70), .22), (54, (230, 80, 80), .3), (36, (255, 140, 120), .45), (22, (255, 206, 190), .7)): t.forme(ellipse_pts(X, Y, r, r, 48), c, contour=None, opacite=o)
    t.lueur(ellipse_pts(X, Y, 14, 14, 30), (255, 130, 110), 60, 1.5)
    for k in range(16): a = k * math.pi / 8; l = 88 if k % 4 == 0 else 52 if k % 2 == 0 else 34; t.forme([(X + math.cos(a + 1.57) * 2, Y + math.sin(a + 1.57) * 2), (X + math.cos(a) * l, Y + math.sin(a) * l), (X - math.cos(a + 1.57) * 2, Y - math.sin(a + 1.57) * 2)], (255, 226, 214), contour=None, opacite=.8)
    sc.marquer_lueur(t.forme(ellipse_pts(X, Y, 11, 11, 30), (255, 255, 252), contour=None))
    pq_mer(sc, 140, [(150, 96, 130), (190, 124, 146), (112, 84, 134)], 1109)
    O = (20, 16, 36); t.forme([(-4, 176), (132, 176), (132, 206), (-4, 206)], (38, 30, 58), contour=O, ep=1.4); f = [(132, 172), (132, 206)]; t.trait(f, (255, 110, 96), 1.6)
    for k, g in enumerate(q for i, q in enumerate(GT_G) if i != 1): pt(t, 14 + k * 14, 177, 34, (34, 28, 54), tuple(int(v * .42 + 20) for v in g[1]), long=g[2])
    vignette(t, .2); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def pqt_lettre():
    """La partie est toujours en cours (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1110); O = (70, 46, 44)
    degrade(sc, (222, 196, 170), (170, 124, 100)); t.forme(ellipse_pts(206, 46, 30, 30, 44), (214, 160, 80), contour=O, ep=1.6); t.forme(ellipse_pts(206, 46, 25, 25, 44), (170, 214, 246), contour=O, ep=1.2); pq_nuage(t, 200, 56, 8, (252, 250, 250), rnd)
    t.forme([(182, 34), (228, 34), (150, 206), (-4, 206), (-4, 160)], (255, 240, 196), contour=None, opacite=.3)
    t.forme([(-4, 112), (260, 112), (260, 206), (-4, 206)], (150, 98, 70), contour=O, ep=1.5); [t.trait([(-4, y), (260, y)], (130, 82, 60), 1) for y in (128, 150, 176)]
    Q = lambda i, j: (24 + i * 13.4 + (8 - j) * 3.2, 122 + j * 9)                                                            # noqa: E731
    t.forme([Q(-.4, -.4), Q(8.4, -.4), Q(8.4, 8.4), Q(-.4, 8.4)], (96, 58, 44), contour=O, ep=1.5)
    for j in range(8):
        for i in range(8): t.forme([Q(i, j), Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1)], (240, 222, 190) if (i + j) % 2 else (150, 96, 70), contour=None)
    def piece(i, j, c, h, tete):
        x, y = Q(i + .5, j + .7); d = tuple(int(v * .7) for v in c); t.forme(ellipse_pts(x, y, 5, 2.4, 16), c, contour=O, ep=.8); t.forme([(x - 3.6, y - 1), (x + 3.6, y - 1), (x + 1.8, y - h * .7), (x - 1.8, y - h * .7)], c, contour=O, ep=.8); t.trait([(x + 1.4, y - 2), (x + .8, y - h * .66)], d, 1)
        if tete == "p": t.forme(ellipse_pts(x, y - h * .84, 2.8, 2.8, 14), c, contour=O, ep=.8)
        else: t.forme([(x - 3.6, y - h * .7), (x - 4.4, y - h), (x - 1.6, y - h * .88), (x, y - h * 1.08), (x + 1.6, y - h * .88), (x + 4.4, y - h), (x + 3.6, y - h * .7)] if tete == "d" else [(x - 3.4, y - h * .7), (x - 3.4, y - h), (x + 3.4, y - h), (x + 3.4, y - h * .7)], c, contour=O, ep=.8)
        if tete == "r": t.trait([(x, y - h * 1.24), (x, y - h)], O, 1.4); t.trait([(x - 2, y - h * 1.14), (x + 2, y - h * 1.14)], O, 1.4)
    B, N = (250, 244, 232), (64, 58, 84)
    for i, j, c, h, q in ((1, 0, N, 15, "t"), (4, 0, N, 21, "r"), (0, 1, N, 11, "p"), (3, 1, N, 11, "p"), (6, 1, N, 11, "p"), (5, 2, N, 14, "t"), (4, 3, B, 19, "d"), (2, 4, N, 11, "p"), (1, 5, B, 11, "p"), (6, 5, B, 11, "p"), (3, 6, B, 11, "p"), (7, 6, B, 11, "p"), (5, 7, B, 21, "r"), (0, 7, B, 15, "t")): piece(i, j, c, h, q)
    t.forme([(162, 134), (238, 128), (248, 184), (172, 192)], (254, 250, 240), contour=O, ep=1.4)                             # la lettre
    for k in range(8): y = 142 + k * 5.4; t.trait(lisse_ouvert([(171 + k * .9 + q * 6.4, y - q * .5 + rnd.uniform(-.8, .8)) for q in range(9 if k not in (0, 7) else 4)], 3), (84, 92, 140), 1)
    t.forme(lisse([(176, 104), (184, 96), (200, 95), (206, 102), (203, 110), (182, 112)], 5), (200, 160, 110), contour=O, ep=1.2); t.trait([(191, 95), (192, 111)], (214, 60, 80), 2.4); t.trait([(178, 104), (205, 102)], (214, 60, 80), 2.4)     # la boîte, son ruban
    vignette(t, .2); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def pqt_feux():
    """Mille fusées, tout en bas (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1111); O = (22, 20, 44)
    degrade(sc, (16, 20, 58), (62, 56, 118)); etoiles(t, 70, 90, 59); pq_mer(sc, 84, [(70, 74, 136), (92, 92, 156)], 1112)
    t.forme(lisse([(52, 124), (90, 98), (170, 96), (214, 122), (190, 158), (90, 162)], 9), (20, 24, 60), contour=None); t.forme(ellipse_pts(132, 144, 42, 7, 36), (92, 60, 86), contour=O, ep=1)
    for k in range(9): x = 98 + k * 8.6; t.forme([(x - 3.4, 143), (x, 136), (x + 3.4, 143)], FT_C[k % 5], contour=O, ep=.5)
    for x, y, r, c in ((132, 88, 34, FT_C[0]), (88, 104, 22, FT_C[1]), (178, 104, 23, (250, 244, 240)), (108, 66, 20, (250, 244, 240)), (164, 62, 22, FT_C[0]), (60, 86, 13, FT_C[4]), (206, 82, 14, FT_C[2]), (134, 40, 17, FT_C[1])):
        t.lueur(ellipse_pts(x, y, r * .4, r * .4, 20), c, r * .9, .9)
        for a in range(18):
            q = a * math.pi / 9; f = lisse_ouvert([(x + math.cos(q) * r * .25, y + math.sin(q) * r * .25), (x + math.cos(q) * r * .7, y + math.sin(q) * r * .7), (x + math.cos(q) * r, y + math.sin(q) * r + r * .14)], 4); t.trait(f, c, 1.2); sc.marquer_lueur(t.forme(ellipse_pts(f[-1][0], f[-1][1], 1.2, 1.2, 8), (255, 250, 236), contour=None))
    for x, y in ((118, 88), (146, 90), (132, 104)): t.trait([(132, 137), (x, y + 24)], (150, 120, 130), .7)
    t.forme([(-4, 182), (260, 182), (260, 206), (-4, 206)], (46, 34, 56), contour=O, ep=1.4)
    for k, g in enumerate(q for i, q in enumerate(GT_G) if i != 1): gt_un(t, 58 + k * 16 + (18 if k > 0 else 0), 198, 52, g)      # huit, et une place
    for x in range(-2, 262, 24): t.trait([(x, 168), (x, 206)], (190, 190, 214), 1.8)
    t.trait([(-4, 170), (260, 170)], (214, 214, 232), 3); vignette(t, .24); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [("pqt_" + n, globals()["pqt_" + n], "Chapitre 6, monde 2 : %s (PROPOSITION)" % d) for n, d in (("vue", "la Bonne Traversée"), ("gala", "une valse"), ("nuit", "le bastingage"), ("tient", "la poupe"), ("coupe", "juste"), ("lumiere", "très loin"), ("lettre", "la partie en cours"), ("feux", "les mille fusées"))]


TH_R, TH_O = (170, 30, 50), (240, 196, 96)


def th_rideaux(t, haut=30, bas=206, w=46):
    """Les deux pans de rideau, et la frise dorée."""
    O = (70, 12, 28)
    for s in (0, 1):
        for k in range(6):
            a, b = k * w / 6, (k + 1) * w / 6; X = (lambda v: v) if not s else (lambda v: 256 - v); c = TH_R if k % 2 else (200, 48, 66); t.forme([(X(a), -4), (X(b), -4), (X(b * (1 - .1 * (k > 3))), bas), (X(a), bas)], c, contour=O, ep=.7)
    for k in range(8): x = k * 32; t.forme(lisse_ouvert([(x, -4), (x, haut * .62), (x + 16, haut), (x + 32, haut * .62), (x + 32, -4)], 7), (190, 40, 58) if k % 2 else TH_R, contour=O, ep=1); t.trait(lisse_ouvert([(x, haut * .62), (x + 16, haut), (x + 32, haut * .62)], 7), TH_O, 2)


def th_public(t, y, n, rnd, bras=False, c=(26, 18, 38)):
    """Le public, de dos, dans le noir."""
    for r in range(n):
        for k in range(15):
            x, Y = 2 + k * 18.4 + (r % 2) * 9, y + r * 15 + rnd.uniform(-1.5, 1.5); q = tuple(min(255, v + r * 5) for v in c)
            if bras: [t.trait([(x + s * 5, Y + 7), (x + s * 7, Y - 4), (x + s * 2, Y - 11)], q, 3) for s in (-1, 1)]
            t.forme(ellipse_pts(x, Y, 5.4, 6.4, 18), q, contour=None); t.forme(lisse_ouvert([(x - 9, Y + 18), (x - 8, Y + 9), (x, Y + 6), (x + 8, Y + 9), (x + 9, Y + 18)], 5), q, contour=None)


def th_mer(t, x0, y0, x1, y1):
    """La toile de fond : du sable, du ciel, une grande ligne bleue."""
    O = (110, 80, 60); h = y1 - y0; t.forme([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (190, 224, 240), contour=O, ep=1.6); t.forme(ellipse_pts(x0 + (x1 - x0) * .74, y0 + h * .3, h * .11, h * .11, 26), (255, 236, 170), contour=None)
    t.forme([(x0, y0 + h * .5), (x1, y0 + h * .5), (x1, y0 + h * .78), (x0, y0 + h * .78)], (64, 130, 196), contour=None); [t.trait(lisse_ouvert([(x0 + (x1 - x0) * (k * .1 + .02 + (j % 2) * .04), y0 + h * (.56 + j * .07)), (x0 + (x1 - x0) * (k * .1 + .05 + (j % 2) * .04), y0 + h * (.545 + j * .07)), (x0 + (x1 - x0) * (k * .1 + .08 + (j % 2) * .04), y0 + h * (.56 + j * .07))], 4), (190, 226, 244), 1.2) for k in range(9) for j in range(3)]
    t.forme(lisse_ouvert([(x0, y0 + h * .76), (x0 + (x1 - x0) * .4, y0 + h * .8), (x1, y0 + h * .74)], 7) + [(x1, y1), (x0, y1)], (240, 216, 160), contour=None); t.trait([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], O, 1.6)


def th_roi(t, x, sol, k, long=False):
    """Angel, en roi, de face. long : sa forme féminine."""
    O = (54, 16, 30); C, CH, PE = (150, 26, 60), (204, 40, 56), (248, 224, 210); P = lambda *q: [(x + a * k, sol + b * k) for a, b in q]                                     # noqa: E731
    if long: t.forme(lisse(P((-13, -66), (-17, -44), (-15, -22), (-8, -18), (8, -18), (15, -22), (17, -44), (13, -66), (0, -76)), 8), CH, contour=O, ep=1.1); [t.trait(lisse_ouvert(P((a, -60), (a * 1.25, -40), (a * 1.1, -21)), 5), (130, 50, 150), 1.4 * k) for a in (-12, 12)]
    t.forme(lisse(P((-9, -50), (9, -50), (17, -20), (22, 0), (-22, 0), (-17, -20)), 6), C, contour=O, ep=1.3); t.forme(P((-22, 0), (-20, -7), (20, -7), (22, 0)), (250, 246, 238), contour=O, ep=1); [t.forme(ellipse_pts(x + a * k, sol - 3.4 * k, 1.1 * k, 1.6 * k, 8), (30, 20, 30), contour=None) for a in (-16, -8, 0, 8, 16)]
    t.forme(P((-4, -50), (4, -50), (5, -8), (-5, -8)), TH_O, contour=O, ep=.8); t.forme(lisse(P((-13, -52), (0, -46), (13, -52), (9, -41), (0, -38), (-9, -41)), 6), (250, 246, 238), contour=O, ep=1)
    t.forme(ellipse_pts(x, sol - 61 * k, 8.6 * k, 10 * k, 30), PE, contour=O, ep=1.1)
    t.forme(lisse(P((-9.6, -60), (-10, -69), (-4, -74), (5, -74), (10, -69), (9.6, -60), (7, -66), (1, -65), (-5, -67)), 6), CH, contour=O, ep=1); [t.trait(P((a, -72), (a + 1, -66)), (130, 50, 150), 1.2 * k) for a in (-4, 5)]
    for s in (-1, 1): t.trait(ellipse_pts(x + s * 3.7 * k, sol - 60 * k, 2.9 * k, 2.6 * k, 16) + ellipse_pts(x + s * 3.7 * k, sol - 60 * k, 2.9 * k, 2.6 * k, 16)[:1], (60, 50, 70), .8 * k); t.forme(ellipse_pts(x + s * 3.7 * k, sol - 59.6 * k, 1.1 * k, 1.6 * k, 10), (240, 150, 50) if long else (210, 40, 50), contour=None)
    t.forme(P((-8, -71), (-9.6, -83), (-4, -77), (0, -85), (4, -77), (9.6, -83), (8, -71)), TH_O, contour=O, ep=1.1); [t.forme(ellipse_pts(x + a * k, sol - b * k, 1.2 * k, 1.2 * k, 8), (220, 60, 80), contour=None) for a, b in ((-5, 74), (0, 74), (5, 74))]


def thc_vue():
    """Le Théâtre du Ciel (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1201); O = (92, 66, 92); M, D = (250, 242, 236), (214, 190, 200)
    degrade(sc, (88, 74, 158), (252, 184, 160)); etoiles(t, 46, 60, 61)
    for x, y, r, c in ((30, 70, 12, (214, 160, 190)), (226, 58, 13, (220, 166, 192)), (60, 104, 10, (244, 190, 190)), (214, 104, 11, (244, 190, 190))): pq_nuage(t, x, y, r, c, rnd)
    pq_mer(sc, 140, [(244, 192, 190)], 1202); X = 134
    t.forme([(X - 74, 150), (X - 70, 92), (X + 70, 92), (X + 74, 150)], M, contour=O, ep=1.4); t.forme(ellipse_pts(X, 72, 42, 32, 50)[:26] if False else lisse_ouvert([(X - 42, 74), (X - 38, 46), (X, 28), (X + 38, 46), (X + 42, 74)], 9), (236, 184, 84), contour=O, ep=1.4); [t.trait(lisse_ouvert([(X + a, 74), (X + a * .8, 48), (X, 29)], 6), (190, 132, 60), 1.2) for a in (-26, -9, 9, 26)]; t.trait([(X, 28), (X, 16)], (236, 184, 84), 2); t.forme(ellipse_pts(X, 14, 3.4, 3.4, 14), (255, 226, 140), contour=O, ep=.8)
    t.forme([(X - 50, 74), (X + 50, 74), (X + 50, 84), (X - 50, 84)], M, contour=O, ep=1.2); t.forme([(X - 46, 96), (X, 78), (X + 46, 96)], M, contour=O, ep=1.4); [t.forme(ellipse_pts(X + s * 6, 90, 4.4, 5, 16), c, contour=O, ep=.8) for s, c in ((-1, (255, 226, 150)), (1, (190, 210, 236)))]
    for k in range(8): x = X - 63 + k * 18; t.forme([(x - 4.4, 146), (x - 3.8, 100), (x + 3.8, 100), (x + 4.4, 146)], M, contour=O, ep=1); t.trait([(x + 2, 102), (x + 2.4, 145)], D, 1.6); t.forme([(x - 6, 100), (x + 6, 100), (x + 6, 96.6), (x - 6, 96.6)], (236, 196, 110), contour=O, ep=.7)
    for k in range(7): x = X - 54 + k * 18; c = (120, 26, 48) if k == 3 else (255, 214, 130); f = lisse_ouvert([(x - 4, 146), (x - 4, 116), (x, 110), (x + 4, 116), (x + 4, 146)], 5); t.forme(f, c, contour=O, ep=.7) if k == 3 else sc.marquer_lueur(t.forme(f, c, contour=None))
    for k in range(17): x = X - 66 + k * 8.25; v = ellipse_pts(x, 93.6, 1.7, 1.7, 10); (sc.marquer_lueur(t.forme(v, (255, 240, 180), contour=None)) if k % 3 else t.forme(v, (120, 100, 120), contour=None))
    for k in range(4): t.forme([(X - 40 - k * 9, 147 + k * 4), (X + 40 + k * 9, 147 + k * 4), (X + 43 + k * 9, 152 + k * 4), (X - 43 - k * 9, 152 + k * 4)], (M, D)[k % 2], contour=O, ep=.8)
    t.forme([(X - 9, 146), (X + 9, 146), (X + 22, 206), (X - 40, 206)], (190, 42, 60), contour=(110, 20, 40), ep=1)
    pq_mer(sc, 166, [(252, 214, 206), (232, 190, 210)], 1203); t.forme(lisse_ouvert([(X - 26, 164), (X - 34, 180), (X - 70, 206), (X + 6, 206), (X + 10, 182), (X + 24, 164)], 7), (190, 42, 60), contour=(110, 20, 40), ep=1); pq_huit(t, 70, 200, 34, 10.4)
    vignette(t, .16); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def th_scene_fond(sc, lum=True):
    t = sc.t; degrade(sc, (70, 40, 74), (120, 74, 92)); th_mer(t, 62, 26, 194, 116) if lum == "mer" else None
    t.forme([(-4, 122), (260, 122), (260, 206), (-4, 206)], (150, 96, 64), contour=(70, 36, 34), ep=1.4); [t.trait([(128 + a * .55, 122), (128 + a, 206)], (118, 70, 50), 1) for a in range(-190, 191, 26)]


def thc_scene():
    """Le roi, premier acte (idée de DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1204); th_scene_fond(sc)
    O = (84, 60, 74)                                                                                                          # un château de carton
    for x, w, y in ((74, 26, 52), (156, 28, 44), (102, 52, 66)): t.forme([(x, 122), (x, y)] + [(x + q * w / 6, y - (4 if q % 2 else 0) - (0 if (q // 1) % 2 else 0)) for q in range(7)] + [(x + w, 122)], (170, 160, 186), contour=O, ep=1.3); t.forme(lisse_ouvert([(x + w / 2 - 3, y + 24), (x + w / 2 - 3, y + 15), (x + w / 2, y + 11), (x + w / 2 + 3, y + 15), (x + w / 2 + 3, y + 24)], 4), (90, 70, 100), contour=None)
    t.forme([(102, 8), (152, 8), (196, 172), (60, 172)], (255, 240, 180), contour=None, opacite=.26); t.forme(ellipse_pts(128, 170, 66, 12, 46), (240, 196, 130), contour=None)
    th_roi(t, 128, 172, 1.12)
    t.trait(lisse_ouvert([(116, 122), (96, 112), (84, 92)], 6), (150, 26, 60), 8); t.forme(ellipse_pts(83, 90, 4, 4.4, 14), (248, 224, 210), contour=(54, 16, 30), ep=1); t.trait(lisse_ouvert([(140, 122), (158, 118), (170, 126)], 6), (150, 26, 60), 8); t.forme(ellipse_pts(172, 127, 4, 4.4, 14), (248, 224, 210), contour=(54, 16, 30), ep=1)
    pt(t, 70, 166, 52, (22, 24, 40), (28, 32, 58), long=.4, peau=(244, 222, 208)); pt(t, 190, 166, 48, (90, 60, 40), (238, 126, 48), peau=(248, 224, 206))
    th_rideaux(t); th_public(t, 184, 2, rnd); vignette(t, .28); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def thc_chute():
    """Il ne se relève pas, et on applaudit (idée de DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1205); O = (54, 16, 30)
    degrade(sc, (34, 22, 44), (58, 34, 54)); t.forme([(-4, 104), (260, 104), (260, 206), (-4, 206)], (84, 52, 46), contour=(34, 18, 26), ep=1.4); [t.trait([(128 + a * .55, 104), (128 + a, 206)], (62, 36, 36), 1) for a in range(-190, 191, 26)]
    t.forme([(112, -4), (144, -4), (206, 134), (50, 134)], (255, 240, 190), contour=None, opacite=.3); t.forme(ellipse_pts(128, 132, 78, 20, 54), (246, 208, 142), contour=None)
    t.forme(lisse([(92, 126), (66, 122), (62, 134), (78, 144), (106, 142), (112, 132)], 8), (204, 40, 56), contour=O, ep=1.2); [t.trait(lisse_ouvert([(104, 130 + a), (84, 130 + a * 1.4), (68, 131 + a * .7)], 5), (130, 50, 150), 1.5) for a in (-4, 3, 8)]
    t.forme(lisse([(108, 122), (138, 116), (176, 120), (192, 134), (176, 144), (130, 144), (108, 138)], 8), (150, 26, 60), contour=O, ep=1.4); t.forme(lisse_ouvert([(182, 124), (194, 128), (197, 138), (184, 144)], 6) + [(178, 143), (188, 134), (177, 124)], (250, 246, 238), contour=O, ep=1)
    t.forme(ellipse_pts(103, 129, 9.6, 8.6, 28), (248, 224, 210), contour=O, ep=1.2); t.forme(lisse([(94, 124), (98, 118), (108, 119), (112, 125), (104, 123)], 6), (204, 40, 56), contour=O, ep=1); [t.trait(lisse_ouvert([(a, 129), (a + 2, 130.6), (a + 4, 129)], 3), (90, 50, 60), 1) for a in (98, 105)]
    t.trait(lisse_ouvert([(126, 138), (112, 148), (98, 150)], 6), (150, 26, 60), 6.6); t.forme(ellipse_pts(96, 150, 3.8, 3.2, 14), (248, 224, 210), contour=O, ep=1)
    x, y = 188, 162; t.forme([(x - 11, y), (x - 13, y - 13), (x - 5, y - 7), (x, y - 15), (x + 5, y - 7), (x + 13, y - 13), (x + 11, y)], TH_O, contour=O, ep=1.2); t.forme(ellipse_pts(x, y, 11, 3, 24), (200, 150, 60), contour=O, ep=1)
    pt(t, 34, 128, 46, JA_V, (240, 152, 192), long=.9); t.trait([(38, 104), (48, 100)], (248, 224, 210), 3)                      # Élina court déjà
    th_public(t, 176, 2, rnd, True, (22, 14, 32)); [t.forme(lisse([(a, b), (a + 2, b - 2), (a + 4, b), (a + 2, b + 3)], 4), (226, 70, 90), contour=None) for a, b in ((60, 60), (92, 40), (150, 52), (178, 74), (206, 46), (40, 86), (132, 80), (222, 90), (110, 98), (168, 104))]
    vignette(t, .34); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def thc_soin():
    """Élina essaie (idée de DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (54, 26, 40); PE = (248, 226, 212)
    degrade(sc, (64, 38, 58), (128, 82, 84)); t.forme(ellipse_pts(206, 40, 12, 12, 26), (255, 226, 150), contour=None); t.lueur(ellipse_pts(206, 40, 13, 13, 26), (240, 170, 90), 50, 1.3)
    t.forme([(-4, 128), (260, 118), (260, 206), (-4, 206)], (236, 232, 238), contour=O, ep=1.6); [t.trait(lisse_ouvert([(a, 136 + b), (a + 40, 146 + b), (a + 90, 140 + b)], 6), (204, 198, 212), 1.6) for a, b in ((8, 40), (120, 46), (30, 58), (150, 14))]
    t.forme(lisse([(-6, 118), (40, 112), (104, 126), (150, 142), (150, 158), (98, 154), (34, 146), (-6, 146)], 8), (244, 238, 246), contour=O, ep=1.6)      # sa manche
    t.forme(lisse([(142, 140), (168, 142), (190, 140), (208, 146), (212, 152), (196, 156), (206, 162), (202, 167), (184, 164), (166, 166), (146, 160)], 8), PE, contour=O, ep=1.5)      # sa main
    [t.trait(lisse_ouvert(f, 5), (206, 168, 160), 1.2) for f in ([(188, 148), (198, 150), (208, 150)], [(184, 157), (194, 159), (203, 163)])]
    t.trait(lisse_ouvert([(172, 148), (177, 150), (182, 149)], 4), (190, 60, 70), 1.8); t.trait(lisse_ouvert([(176, 149.6), (164, 151), (154, 147), (142, 149), (128, 143), (116, 140)], 6), (36, 26, 44), 1.5)      # la coupure, et le fil
    for s, (x, y) in ((1, (170, 116)), (-1, (196, 176))): pass
    t.forme(lisse([(262, 74), (232, 84), (206, 108), (190, 122), (170, 128), (166, 134), (178, 137), (200, 133), (222, 124), (244, 112), (262, 108)], 8), PE, contour=O, ep=1.5); [t.trait(lisse_ouvert(f, 5), (206, 168, 160), 1.2) for f in ([(196, 122), (184, 128), (174, 131)], [(204, 126), (192, 132), (182, 134)])]; t.forme([(244, 70), (262, 62), (262, 118), (238, 116)], (44, 56, 112), contour=O, ep=1.4)
    F = ellipse_pts(170, 140, 34, 22, 40); t.lueur(F, (90, 220, 130), 56, 1.5); t.forme(ellipse_pts(172, 138, 30, 18, 40), (170, 255, 190), contour=None, opacite=.26); [sc.marquer_lueur(t.forme(ellipse_pts(x, y, r, r, 10), (214, 255, 220), contour=None)) for x, y, r in ((150, 118, 1.8), (166, 108, 1.4), (188, 112, 1.6), (146, 134, 1.3), (204, 126, 1.5), (176, 98, 1.2), (156, 100, 1), (134, 126, 1), (120, 134, .8))]
    b = buste_p(t, PERSO["Élina"], "triste" if False else "inquiet", 66, 104, dy=-74); vignette(t, .3); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def thc_sang():
    """Ce que Karia lit dans une goutte (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (30, 14, 26); PE = (244, 220, 206); X, Y = 128, 84
    degrade(sc, (26, 18, 34), (70, 34, 50)); t.lueur(ellipse_pts(X, Y, 26, 26, 40), (200, 40, 50), 70, 1.4)
    t.forme(ellipse_pts(X, Y, 27, 27, 50), (186, 26, 44), contour=(90, 8, 24), ep=1.4); t.forme(ellipse_pts(X - 3, Y - 3, 22, 22, 46), (214, 44, 58), contour=None); t.forme(ellipse_pts(X - 10, Y - 12, 7, 5, 22), (255, 190, 190), contour=None, opacite=.8)
    t.trait(lisse_ouvert([(X - 17, Y + 6), (X - 9, Y - 3), (X - 1, Y + 7), (X + 7, Y - 5), (X + 15, Y + 3), (X + 19, Y - 6)], 8), (18, 10, 20), 2.6)
    for k in range(3): a = 34 + k * 9; t.trait(ellipse_pts(X, Y, a, a * .32, 50), (226, 70, 80), .9)
    t.forme(lisse([(70, 206), (76, 176), (92, 160), (116, 154), (146, 154), (168, 160), (184, 178), (190, 206)], 8), PE, contour=O, ep=1.6)
    for a, b, h in ((84, -10, 34), (106, -4, 44), (130, 1, 46), (153, 5, 40)): t.forme(lisse([(a - 8, 172), (a - 7 + b, 172 - h * .7), (a + b, 172 - h), (a + 7 + b, 172 - h * .7), (a + 8, 172)], 6), PE, contour=O, ep=1.4)
    t.forme(lisse([(176, 190), (196, 172), (206, 156), (214, 160), (208, 178), (190, 200)], 6), PE, contour=O, ep=1.4); t.trait(lisse_ouvert([(92, 176), (126, 182), (166, 176)], 6), (200, 150, 144), 1.4)
    t.forme([(58, 200), (200, 200), (206, 212), (52, 212)], (24, 26, 44), contour=O, ep=1.4); t.trait([(60, 201), (198, 201)], (70, 110, 220), 1.6)
    for s in (-1, 1): t.forme(lisse([(X + s * 72, 34), (X + s * 86, 28), (X + s * 100, 33), (X + s * 86, 40)], 6), (250, 236, 236), contour=O, ep=1.4); sc.marquer_lueur(t.forme(ellipse_pts(X + s * 85, 34, 5.4, 5.6, 18), (255, 50, 60), contour=O, ep=1)); t.trait([(X + s * 68, 24), (X + s * 100, 20)], (28, 26, 44), 4)      # ses yeux, dans le noir
    vignette(t, .4); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def thc_toit():
    """Sur le toit (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1206); O = (30, 24, 50)
    degrade(sc, (22, 26, 74), (122, 100, 168)); etoiles(t, 120, 110, 67); t.lueur(ellipse_pts(66, 54, 26, 26, 40), (160, 160, 220), 54, 1.2); t.forme(ellipse_pts(66, 54, 25, 25, 44), (250, 246, 226), contour=None); [t.forme(ellipse_pts(66 + a, 54 + b, r, r, 14), (228, 222, 210), contour=None) for a, b, r in ((-8, -5, 5), (8, 7, 4), (4, -11, 3))]
    pq_mer(sc, 132, [(150, 140, 200), (120, 112, 180)], 1207)
    t.forme(lisse_ouvert([(150, 206), (160, 150), (206, 112), (262, 104)], 9) + [(262, 206)], (214, 160, 76), contour=O, ep=1.6); [t.trait(lisse_ouvert([(262, 104 + a), (212, 118 + a * 1.1), (176 + a * .5, 206)], 7), (170, 116, 54), 1.6) for a in (16, 40, 66)]
    t.forme([(-4, 172), (178, 172), (182, 206), (-4, 206)], (190, 178, 196), contour=O, ep=1.5); t.trait([(-4, 178), (180, 178)], (150, 136, 164), 1.6)
    t.forme(lisse_ouvert([(66, 190), (62, 150), (74, 134), (100, 130), (128, 134), (142, 152), (140, 190)], 8), (150, 80, 110), contour=O, ep=1.6); [t.trait(lisse_ouvert([(72, 150 + a), (102, 156 + a), (138, 151 + a)], 6), (190, 120, 140), 1.6) for a in (0, 12, 24)]      # la couverture, pour deux
    x = 84; t.forme(ellipse_pts(x, 116, 13, 14, 30), (204, 40, 56), contour=O, ep=1.4)                                       # lui : une tête ronde, et les cheveux jusqu'à la taille
    t.forme(lisse_ouvert([(x - 13, 112), (x - 15, 126), (x - 17, 150), (x - 14, 176), (x - 6, 184), (x, 180), (x + 6, 184), (x + 14, 176), (x + 17, 150), (x + 15, 126), (x + 13, 112)], 8), (204, 40, 56), contour=O, ep=1.4); t.forme(ellipse_pts(x, 114, 11.6, 11, 28), (204, 40, 56), contour=None); [t.trait(lisse_ouvert([(x + a * .7, 106), (x + a, 128), (x + a * 1.3, 152), (x + a, 176)], 6), c, 1.4) for a, c in ((-9, (130, 50, 150)), (-3, (166, 26, 44)), (4, (166, 26, 44)), (10, (130, 50, 150)))]
    x = 124; t.forme(ellipse_pts(x, 126, 11, 11, 28), (244, 220, 204), contour=O, ep=1.2); t.forme([(x - 13, 130), (x - 17, 120), (x - 12, 113), (x - 14, 104), (x - 6, 106), (x - 1, 98), (x + 4, 105), (x + 12, 101), (x + 12, 110), (x + 18, 116), (x + 14, 123), (x + 14, 131), (x + 7, 135), (x, 133), (x - 7, 136)], (238, 126, 48), contour=O, ep=1.4); [t.trait([(x + a, 110), (x + a * 1.2, 128)], (200, 96, 34), 1.2) for a in (-7, 0, 7)]
    t.trait(lisse_ouvert([(98, 146), (114, 142), (130, 144), (140, 152)], 6), O, 8.6); t.trait(lisse_ouvert([(98, 146), (114, 142), (130, 144), (140, 152)], 6), (238, 230, 240), 6.4); t.forme(ellipse_pts(141, 153, 3.8, 4, 14), (244, 220, 204), contour=O, ep=1)      # il l'a pris par l'épaule
    t.forme(lisse([(152, 164), (170, 162), (172, 171), (150, 172)], 4), (250, 246, 240), contour=O, ep=1); t.forme(ellipse_pts(160, 161, 6, 4, 16), (220, 170, 100), contour=O, ep=1)
    vignette(t, .28); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def th_assis(t, x, sol, k):
    """Le roi, assis sur une simple chaise."""
    O = (60, 34, 30)
    t.forme([(x - 17 * k, sol - 58 * k), (x + 17 * k, sol - 58 * k), (x + 16 * k, sol - 18 * k), (x - 16 * k, sol - 18 * k)], (150, 100, 64), contour=O, ep=1.4); [t.trait([(x + s * 17 * k, sol - 60 * k), (x + s * 17 * k, sol)], (130, 84, 54), 3.4 * k) for s in (-1, 1)]; th_roi(t, x, sol - 6 * k, .94 * k, True)


def thc_acte():
    """Cinquième acte (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1208); th_scene_fond(sc, "mer")
    t.forme([(104, 8), (152, 8), (190, 172), (66, 172)], (255, 240, 180), contour=None, opacite=.22); t.forme(ellipse_pts(128, 170, 62, 11, 46), (240, 196, 130), contour=None); th_assis(t, 128, 172, 1)
    for x, v, c, l, h in ((60, JA_V, (40, 60, 130), 0, 50), (78, JA_V, (238, 126, 48), 0, 46), (94, JA_V, (36, 34, 46), .5, 46), (164, JA_V, (240, 152, 192), .9, 46), (180, (90, 90, 110), (152, 164, 152), .4, 54), (197, (22, 24, 40), (28, 32, 58), .4, 58)): pt(t, x, 160, h, v, c, long=l, peau=(246, 222, 208))
    th_rideaux(t); th_public(t, 186, 2, rnd); vignette(t, .28); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def thc_couture():
    """Huit paires de mains (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (50, 26, 40); PE = (248, 226, 212); X, Y = 128, 100
    degrade(sc, (90, 48, 66), (170, 104, 90)); [t.trait([(-4, y), (260, y)], (130, 76, 72), 1.2) for y in range(14, 206, 24)]
    for r, c in ((40, (216, 214, 230)), (33, (240, 242, 250)), (26, (255, 255, 255))): t.forme(lisse([(X + math.cos(a * .524) * (r + (a % 3) * 3) * 1.25, Y + math.sin(a * .524) * (r + ((a + 1) % 3) * 3) * .8) for a in range(12)], 7), c, contour=None)
    P = [(X - 46 + k * 11.5, Y + (13 if k % 2 else -13)) for k in range(9)]
    for a, b in zip(P, P[1:]): t.lueur([a, (a[0] + .5, a[1]), (b[0] + .5, b[1]), b], (255, 130, 70), 9, 1.2)
    for k, (a, b) in enumerate(zip(P, P[1:])): t.trait([a, b], (255, 90, 80) if k % 2 else (255, 170, 80), 2.4)
    M = (((-6, 40), (40, 56), (44, 56, 112)), ((60, -6), (80, 42), (44, 56, 112)), ((128, -6), (126, 46), (24, 26, 44)), ((200, -6), (178, 42), (90, 90, 110)), ((262, 44), (216, 60), (30, 30, 42)), ((262, 170), (210, 146), (44, 56, 112)), ((150, 212), (146, 158), (240, 234, 244)), ((-6, 176), (52, 148), (44, 56, 112)))
    for k, ((a, b), (u, v), c) in enumerate(M):
        q = P[(k * 9) // 8]; d = math.hypot(u - a, v - b); e = ((u - a) / d, (v - b) / d); t.trait([(u, v), q], (255, 150, 90) if k % 2 else (255, 90, 80), 1.5)
        capsule(t, (a, b), (u - e[0] * 15, v - e[1] * 15), 11, c, contour=O, ep=1.5); capsule(t, (u - e[0] * 14, v - e[1] * 14), (u - e[0] * 2, v - e[1] * 2), 7.4, PE, contour=O, ep=1.4); capsule(t, (u - e[0] * 2, v - e[1] * 2), (u + e[0] * 6 + e[1] * 2, v + e[1] * 6 - e[0] * 2), 3, PE, contour=O, ep=1.1); capsule(t, (u - e[0] * 5 - e[1] * 5, v - e[1] * 5 + e[0] * 5), (u + e[0] * 4 - e[1] * 2, v + e[1] * 4 + e[0] * 2), 2.8, PE, contour=O, ep=1.1)
    vignette(t, .26); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def thc_salut():
    """Ils ont tenu la main de la place (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1209); O = (60, 26, 36)
    degrade(sc, (70, 24, 44), (190, 110, 90))
    for r in range(4):
        y = 30 + r * 23; t.forme(lisse_ouvert([(-4, y + 7), (60, y + 13), (128, y + 15), (196, y + 13), (260, y + 7)], 9) + [(260, y + 25), (-4, y + 25)], (150, 36, 56) if r % 2 else (128, 26, 46), contour=O, ep=1); t.trait(lisse_ouvert([(-4, y + 7), (60, y + 13), (128, y + 15), (196, y + 13), (260, y + 7)], 9), TH_O, 1.6)
        for k in range(17):
            x = 4 + k * 15.6 + (r % 2) * 7; Y = y + 12 - ((x - 128) / 128) ** 2 * 7; c = rnd.choice(((236, 200, 180), (214, 170, 140), (250, 222, 204), (190, 140, 110)));  t.forme(lisse_ouvert([(x - 5, Y + 9), (x - 4, Y + 1), (x + 4, Y + 1), (x + 5, Y + 9)], 4), rnd.choice(((60, 70, 120), (120, 60, 90), (80, 110, 100), (190, 160, 110))), contour=None); t.forme(ellipse_pts(x, Y - 3, 3.2, 3.6, 12), c, contour=None); [t.trait([(x + s * 4, Y + 2), (x + s * 5, Y - 5), (x + s * 1.4, Y - 9)], c, 1.4) for s in (-1, 1)]
    t.lueur(ellipse_pts(128, 8, 20, 8, 24), (250, 200, 110), 40, 1.3); [sc.marquer_lueur(t.forme(ellipse_pts(100 + k * 9.4, 10 + (k % 2) * 4, 2.2, 2.6, 10), (255, 244, 200), contour=None)) for k in range(7)]
    t.forme([(-4, 140), (260, 140), (260, 206), (-4, 206)], (176, 116, 76), contour=O, ep=1.6); [t.trait([(128 + a * .75, 140), (128 + a, 206)], (140, 88, 60), 1) for a in range(-190, 191, 24)]
    for k in range(13): x = 8 + k * 20; f = ellipse_pts(x, 142, 5, 3, 16); t.lueur(f, (250, 190, 100), 12, 1.1); sc.marquer_lueur(t.forme(f, (255, 236, 180), contour=O, ep=.8))
    G = [q for i, q in enumerate(GT_G) if i != 1]; xs = [30, 86, 110, 134, 158, 204, 228]; H_ = [(G[0], 30), (G[1], 84), (G[2], 108), (G[3], 132), (G[4], 208), (G[5], 184), (G[7], 232)]
    m = [30, 57, 84, 108, 132, 158, 184, 208, 232]; [t.trait(lisse_ouvert([(a + 6, 176), ((a + b) / 2, 172), (b - 6, 176)], 5), (246, 222, 208), 2.6) for a, b in zip(m, m[1:])]
    for g, x in H_: gt_un(t, x, 200, 58, g)
    t.forme(ellipse_pts(57, 200, 11, 3, 22), (240, 200, 140), contour=None); t.forme(ellipse_pts(57, 196, 2.4, 2.4, 10), (250, 246, 240), contour=O, ep=.8); t.forme([(54, 201), (60, 201), (58.4, 197), (55.6, 197)], (250, 246, 240), contour=O, ep=.8)      # la place, et un pion blanc
    x = 158; t.forme([(x - 11, 158), (x + 11, 158), (x + 11, 188), (x - 11, 188)], (150, 100, 64), contour=O, ep=1.2); [t.trait([(x + s * 11, 156), (x + s * 11, 202)], (130, 84, 54), 2.6) for s in (-1, 1)]; t.forme(lisse([(x - 7, 150), (x - 8.6, 164), (x - 6, 182), (x + 6, 182), (x + 8.6, 164), (x + 7, 150), (x, 143)], 7), (204, 40, 56), contour=O, ep=1.1); t.forme([(x - 6, 146), (x - 7, 137), (x - 3, 141), (x, 135), (x + 3, 141), (x + 7, 137), (x + 6, 146)], TH_O, contour=O, ep=1)
    vignette(t, .26); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [("thc_" + n, globals()["thc_" + n], "Chapitre 6, monde 3 : %s (PROPOSITION)" % d) for n, d in (("vue", "le théâtre"), ("scene", "le roi"), ("chute", "les applaudissements"), ("soin", "la lumière verte"), ("sang", "une goutte"), ("toit", "sur le toit"), ("acte", "cinquième acte"), ("couture", "huit paires de mains"), ("salut", "le salut"))]


BL_G = [q for i, q in enumerate(GT_G) if i != 1]            # Kaël, Léo, Noam, Élina, Karia, Elior, Angel, Chaos


def bl_bouleau_c(t, x, sol, h, w=9, fond=0):
    """Un bouleau. fond : 0 devant, 1 au loin (plus clair)."""
    c, o, m = ((250, 250, 252), (120, 126, 150), (52, 52, 70)) if not fond else ((232, 238, 248), None, (170, 180, 204)); rnd = random.Random(int(x * 7 + sol)); t.forme([(x - w / 2, sol), (x - w * .38, sol - h), (x + w * .38, sol - h), (x + w / 2, sol)], c, contour=o, ep=1)
    if not fond: t.forme([(x + w * .12, sol), (x + w * .1, sol - h), (x + w * .38, sol - h), (x + w / 2, sol)], (218, 224, 238), contour=None)
    for k in range(int(h / 13)): y = sol - 6 - k * 13 - rnd.uniform(0, 5); s = rnd.choice((-1, 1)); t.trait([(x + s * w * .4, y), (x + s * w * rnd.uniform(-.1, .15), y + 1)], m, 1.6 if not fond else 1)


def bl_neige_c(sc, y, tons=((240, 246, 254), (226, 236, 250), (250, 252, 255)), graine=1):
    t = sc.t; rnd = random.Random(graine)
    for k, c in enumerate(tons): Y = y + k * 22; t.forme(lisse_ouvert([(-6, Y + rnd.uniform(-4, 4)), (60, Y - rnd.uniform(0, 7)), (130, Y + rnd.uniform(-3, 5)), (200, Y - rnd.uniform(0, 6)), (262, Y + 2)], 9) + [(262, 210), (-6, 210)], c, contour=None)


def bl_noam(t, x, sol, h, face=True):
    pt(t, x, sol, h, JA_V, (36, 34, 46), long=.6, peau=(240, 222, 214) if face else None)


def bla_vue():
    """La Forêt Blanche (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1301); degrade(sc, (206, 224, 246), (250, 250, 252)); t.lueur(ellipse_pts(128, 60, 30, 30, 40), (255, 250, 230), 60, .8)
    for k in range(26): bl_bouleau_c(t, 4 + k * 10 + rnd.uniform(-3, 3), 126 + rnd.uniform(-4, 6), 140, 4.4, 1)
    bl_neige_c(sc, 124, graine=1302)
    for x, s, w in ((14, 168, 13), (44, 148, 9), (212, 150, 10), (240, 172, 14), (82, 136, 7), (182, 138, 7)): bl_bouleau_c(t, x, s, 190, w)
    for k, (x, g) in enumerate(((96, BL_G[0]), (110, BL_G[1]), (170, BL_G[3]), (184, BL_G[4]), (198, BL_G[5]))): gt_un(t, x, 178, 38, g)
    x = 146; pt(t, x, 184, 50, (22, 24, 40), (28, 32, 58), long=.4); t.forme(lisse([(x - 9, 146), (x + 9, 146), (x + 10, 166), (x - 10, 166)], 6), (240, 234, 244), contour=(60, 40, 60), ep=1); t.forme(lisse([(x - 6, 136), (x + 6, 136), (x + 8, 150), (x + 6, 172), (x, 175), (x - 6, 172), (x - 8, 150)], 7), (204, 40, 56), contour=(60, 20, 30), ep=1)      # Chaos porte Angel
    x = 66; bl_noam(t, x, 190, 40, True); t.trait([(x - 4, 194), (x + 6, 194)], (196, 210, 232), 1)                         # Noam regarde par terre
    for _ in range(60): a, b = rnd.uniform(0, 256), rnd.uniform(0, 190); t.forme(ellipse_pts(a, b, 1.2, 1.2, 6), (255, 255, 255), contour=None)
    vignette(t, .1); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def bla_veillee():
    """Deux chaussettes (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (50, 28, 34); degrade(sc, (64, 38, 40), (112, 64, 52)); X = 128
    [t.trait([(-4, y), (260, y)], (52, 30, 34), 1.4) for y in range(14, 140, 22)]; t.forme([(62, -4), (194, -4), (194, 128), (62, 128)], (146, 136, 142), contour=O, ep=1.6)
    rnd = random.Random(1303); [t.forme(lisse([(x - 9, y - 6), (x + 9, y - 6), (x + 10, y + 6), (x - 9, y + 6)], 4), rnd.choice(((166, 156, 162), (128, 118, 126), (154, 142, 148))), contour=(92, 80, 90), ep=.8) for y in range(4, 128, 15) for x in range(72 + (y // 15 % 2) * 8, 192, 21)]
    t.forme(lisse_ouvert([(84, 128), (84, 72), (128, 52), (172, 72), (172, 128)], 9), (34, 20, 26), contour=O, ep=1.6)
    F = lisse([(98, 128), (104, 98), (116, 106), (126, 72), (138, 102), (150, 92), (158, 128)], 8); t.lueur(F, (255, 150, 60), 70, 1.6); sc.marquer_lueur(t.forme(F, (246, 120, 40), contour=None)); t.forme(lisse([(108, 128), (114, 108), (126, 90), (138, 110), (148, 128)], 7), (255, 190, 70), contour=None); t.forme(lisse([(118, 128), (126, 106), (136, 128)], 6), (255, 240, 180), contour=None); capsule(t, (100, 130), (156, 126), 5, (110, 70, 48), contour=O)
    t.forme([(-4, 136), (260, 136), (260, 206), (-4, 206)], (134, 86, 62), contour=O, ep=1.6); [t.trait([(128 + a * .7, 136), (128 + a, 206)], (106, 66, 50), 1.2) for a in range(-190, 191, 30)]
    def jambe(a, b, etoile, c):
        capsule(t, a, b, 13, (44, 52, 92), contour=O, ep=1.6); d = math.hypot(b[0] - a[0], b[1] - a[1]); e = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); u = (b[0] + e[0] * 9, b[1] + e[1] * 9); capsule(t, b, (b[0] + e[0] * 24, b[1] + e[1] * 24), 11, c, contour=O, ep=1.6); q = (b[0] + e[0] * 24, b[1] + e[1] * 24); t.forme(ellipse_pts(q[0], q[1] - 7, 11, 16, 26), c, contour=O, ep=1.6)
        if etoile:
            for (x, y, r) in ((q[0], q[1] - 12, 5), (q[0] - 2, q[1] + 2, 3.6), (u[0] - 2, u[1] + 2, 3.4)): t.forme([(x + math.cos(k * .628 - 1.57) * (r if k % 2 == 0 else r * .45), y + math.sin(k * .628 - 1.57) * (r if k % 2 == 0 else r * .45)) for k in range(10)], (255, 220, 110), contour=None)
    V = (140, 90, 200); jambe((16, 212), (52, 182), 0, (236, 226, 214)); jambe((58, 214), (92, 178), 1, V); jambe((240, 212), (206, 182), 0, (90, 96, 116)); jambe((198, 214), (164, 178), 1, V)
    vignette(t, .34); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def bla_clairiere():
    """Un socle (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1304); O = (96, 100, 124); degrade(sc, (196, 212, 236), (240, 244, 252))
    for k in range(24): bl_bouleau_c(t, 6 + k * 11 + rnd.uniform(-3, 3), 100 + rnd.uniform(-3, 5), 120, 4.6, 1)
    bl_neige_c(sc, 100, graine=1305)
    for r, c in ((50, (232, 236, 246)), (43, (246, 248, 253)), (36, (255, 255, 255))): t.forme(lisse([(176 + math.cos(a * .524) * (r + (a % 3) * 4), 86 + math.sin(a * .524) * (r + ((a + 1) % 3) * 4)) for a in range(12)], 8), c, contour=(190, 200, 222) if r == 50 else None, ep=1)
    for x, s, w in ((12, 150, 13), (244, 156, 14), (38, 124, 8), (228, 124, 8)): bl_bouleau_c(t, x, s, 180, w)
    t.forme([(98, 138), (158, 138), (164, 166), (92, 166)], (176, 180, 196), contour=O, ep=1.5); t.forme(ellipse_pts(128, 137, 31, 8, 36), (200, 204, 218), contour=O, ep=1.4); t.forme(lisse([(106, 137), (116, 132), (130, 131), (146, 133), (151, 138), (134, 142), (114, 141)], 7), (104, 156, 104), contour=None); [t.trait(lisse_ouvert([(128, 137), (128 + a, 136 + b), (128 + a * 1.7, 136 + b * 1.6)], 5), (72, 92, 76), 1.4) for a, b in ((-8, 1), (-5, 3), (0, 3), (6, 2), (9, 0))]
    x = 84; t.forme(lisse([(x - 15, 196), (x - 14, 170), (x - 8, 156), (x + 8, 156), (x + 15, 172), (x + 18, 196)], 7), (44, 56, 112), contour=(30, 26, 50), ep=1.4); t.trait(lisse_ouvert([(x + 8, 164), (x + 22, 158), (x + 34, 146)], 6), (44, 56, 112), 6); t.forme(ellipse_pts(x + 36, 144, 3.6, 3.4, 12), (248, 226, 212), contour=(30, 26, 50), ep=1); t.forme(lisse([(x - 10, 150), (x - 13, 172), (x - 10, 188), (x, 191), (x + 9, 186), (x + 11, 168), (x + 10, 148), (x, 138)], 8), (240, 152, 192), contour=(120, 60, 96), ep=1.4)      # Élina, à genoux
    for k, (x, g) in enumerate(((196, BL_G[0]), (208, BL_G[1]), (220, BL_G[2]), (232, BL_G[5]))): gt_un(t, x, 188, 40, g)
    t.forme([(48, 190), (58, 190), (58, 178), (55, 174), (51, 174), (48, 178)], (190, 226, 236), contour=O, ep=1); t.forme([(48.8, 189), (57.2, 189), (57.2, 183), (48.8, 183)], (150, 206, 190), contour=None)      # le flacon, à moitié plein
    vignette(t, .16); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def bl_tapis(t, P, l, c=(66, 60, 110)):
    """Son ombre, déroulée devant lui comme un tapis."""
    L = lisse_ouvert(P, 9); n = len(L); a, b = [], []
    for k, (x, y) in enumerate(L):
        u, v = L[min(k + 1, n - 1)], L[max(k - 1, 0)]; d = math.hypot(u[0] - v[0], u[1] - v[1]) or 1; w = l[0] + (l[1] - l[0]) * k / (n - 1); e = (-(u[1] - v[1]) / d * w, (u[0] - v[0]) / d * w * .5); a.append((x + e[0], y + e[1])); b.append((x - e[0], y - e[1]))
    t.forme(a + b[::-1], c, contour=None)


def bla_bord():
    """Il n'aime pas partir avant la fin (idée de DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1306); O = (70, 76, 104); degrade(sc, (202, 216, 238), (238, 243, 251))
    for k in range(13): bl_bouleau_c(t, 2 + k * 9 + rnd.uniform(-3, 3), 118 + rnd.uniform(-3, 5), 130, 4.6, 1)
    t.forme([(-4, 116), (120, 118), (140, 206), (-4, 206)], (232, 240, 251), contour=None)
    t.forme(lisse_ouvert([(262, -6), (150, 4), (118, 60), (124, 120), (112, 160), (130, 210)], 9) + [(262, 210)], (255, 255, 255), contour=(196, 206, 228), ep=2); [t.trait(lisse_ouvert([(150 + k * 9, 6 + k), (124 + k * 7, 62), (130 + k * 7, 122), (120 + k * 8, 162), (136 + k * 8, 208)], 8), (240 - k * 0, 244, 252), 1.6) for k in range(1, 5)]
    bl_tapis(t, [(116, 166), (142, 160), (166, 146), (184, 120), (198, 92), (206, 70)], (11, 1.6))
    bl_noam(t, 144, 162, 58); x = 144
    for a, b, c in (((133, 128), (102, 136), (255, 100, 84)), ((102, 136), (74, 138), (255, 160, 80))): t.lueur([a, (a[0], a[1] + 1), (b[0], b[1] + 1), b], c, 8, 1.2); t.trait([a, b], c, 1.6)
    pt(t, 66, 180, 66, (22, 24, 40), (28, 32, 58), long=.4); t.trait(lisse_ouvert([(72, 140), (80, 136), (84, 140)], 4), (22, 24, 40), 6)
    for k, (x, g, h) in enumerate(((14, BL_G[0], 52), (32, BL_G[3], 50), (48, BL_G[4], 58))): gt_un(t, x, 176, h, g)
    gt_un(t, 92, 190, 50, BL_G[1]); t.forme(lisse([(98, 160), (103, 159), (104, 168), (109, 172), (107, 176), (98, 173)], 4), (140, 90, 200), contour=(60, 34, 90), ep=1); t.forme(ellipse_pts(101.5, 165, 1.3, 1.3, 8), (255, 220, 110), contour=None)      # la chaussette
    bl_neige_c(sc, 192, ((244, 248, 254),), 1307) if False else None
    vignette(t, .12); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def bl_assise(t, x, sol, k, c=(150, 156, 196)):
    t.forme(lisse([(x - 9 * k, sol), (x - 8 * k, sol - 12 * k), (x - 4 * k, sol - 18 * k), (x + 4 * k, sol - 18 * k), (x + 8 * k, sol - 12 * k), (x + 9 * k, sol)], 6), c, contour=None); t.forme(ellipse_pts(x, sol - 23 * k, 5 * k, 5.6 * k, 16), c, contour=None)


def bla_dedans():
    """Le fond (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1308); degrade(sc, (255, 255, 255), (236, 240, 250))
    for r in range(4):
        for k in range(9 - r): bl_assise(t, 14 + r * 14 + k * 31 + rnd.uniform(-4, 4), 78 + r * 20, .55 + r * .16, tuple(int(222 - r * 15 + d) for d in (0, 4, 20))) if abs(14 + r * 14 + k * 31 - 128) > 20 + r * 6 else None
    bl_tapis(t, [(40, 212), (70, 186), (112, 172), (128, 156)], (26, 9)); t.forme(ellipse_pts(128, 160, 34, 9, 36), (66, 60, 110), contour=None)
    t.forme([(112, 146), (168, 146), (172, 158), (108, 158)], (206, 210, 226), contour=(150, 156, 184), ep=1.4); t.forme(lisse([(122, 146), (132, 142), (150, 141), (160, 146)], 6), (150, 186, 156), contour=None); t.trait(lisse_ouvert([(143, 142), (142, 126), (146, 112), (144, 104)], 7), (150, 150, 164), 2); t.trait(lisse_ouvert([(142, 126), (134, 120), (130, 122)], 4), (150, 150, 164), 1.4)
    [t.forme(ellipse_pts(144 + rnd.uniform(-10, 14), 100 - k * 5 + rnd.uniform(-2, 2), 1.6 - k * .1, 1.6 - k * .1, 8), (190, 192, 206), contour=None) for k in range(9)]
    O = (30, 26, 50); x = 104; t.forme(lisse([(x - 16, 186), (x - 14, 164), (x - 8, 150), (x + 8, 150), (x + 16, 166), (x + 18, 186)], 7), (44, 56, 112), contour=O, ep=1.5); t.trait(lisse_ouvert([(x + 9, 158), (x + 24, 152), (x + 37, 142)], 6), (44, 56, 112), 6.6); t.forme(ellipse_pts(x + 39, 139, 4, 3.6, 14), (240, 222, 214), contour=O, ep=1); t.forme(lisse([(x - 11, 146), (x - 13, 164), (x - 9, 178), (x, 181), (x + 9, 176), (x + 12, 160), (x + 10, 144), (x, 133)], 8), (36, 34, 46), contour=O, ep=1.4)
    vignette(t, .06); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def bla_choix():
    """L'heure de rentrer (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1309); degrade(sc, (255, 255, 255), (238, 242, 251)); P = [(128 + math.sin(k * .5) * (54 - k * 2.6), 178 - k * 9.4) for k in range(19)]
    L = lisse_ouvert(P[2:], 6); t.lueur(L, (255, 150, 90), 7, 1); t.trait(L, (255, 110, 86), 1.6)
    for k in range(17, 1, -1): x, y = P[k]; s = 1.5 - k * .068; c = tuple(int(74 + k * 7 + d) for d in (0, 0, 44)); t.forme(lisse([(x - 7 * s, y + 14 * s), (x - 7 * s, y - 2 * s), (x, y - 7 * s), (x + 7 * s, y - 2 * s), (x + 7 * s, y + 14 * s)], 6), c, contour=None); t.forme(ellipse_pts(x, y - 12 * s, 5.4 * s, 6 * s, 16), c, contour=None); t.trait([(x + 6 * s, y), (P[k - 1][0] - 4, P[k - 1][1] - 2)], c, 2.2 * s)
    t.forme(ellipse_pts(P[18][0], P[18][1] + 4, 9, 6, 22), (206, 220, 244), contour=(170, 184, 214), ep=1); t.forme(ellipse_pts(60, 192, 40, 8, 36), (66, 60, 110), contour=None); bl_noam(t, 60, 190, 76); t.trait(lisse_ouvert([(70, 142), (84, 132), (96, 120)], 6), (50, 62, 124), 7); t.forme(ellipse_pts(98, 118, 3.8, 4, 14), (240, 222, 214), contour=(30, 26, 50), ep=1)
    vignette(t, .06); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def bla_ferme():
    """La poignée était de ce côté (idée de DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (30, 26, 50); degrade(sc, (255, 255, 255), (242, 245, 252)); X = 176
    t.forme(lisse([(X - 12, 24), (X + 26, 14), (X + 48, 60), (X + 50, 130), (X + 28, 176), (X - 8, 168), (X - 20, 100)], 9), (150, 178, 218), contour=(196, 206, 230), ep=2); t.forme([(X - 14, 118), (X + 48, 118), (X + 44, 142), (X + 26, 174), (X - 8, 166)], (232, 240, 252), contour=None); [bl_bouleau_c(t, X + a, 130, 100, 4) for a in (-6, 12, 30, 40)]
    for k, (g, x) in enumerate(zip([BL_G[0], BL_G[1], BL_G[3], BL_G[7]], (X, X + 10, X + 20, X + 33))): gt_un(t, x, 148, 24, g)
    x = X + 4; t.forme(lisse([(x - 7, 166), (x - 6, 146), (x, 141), (x + 6, 146), (x + 7, 166)], 6), (84, 78, 136), contour=None); t.forme(lisse([(x - 6, 128), (x - 8, 142), (x, 150), (x + 8, 142), (x + 6, 128), (x, 124)], 7), (84, 78, 136), contour=None)      # son ombre s'en va, à reculons
    t.forme(lisse([(X - 30, 4), (X - 2, 14), (X + 4, 62), (X - 2, 130), (X - 12, 182), (X - 46, 200), (X - 52, 100)], 9), (255, 255, 255), contour=(202, 210, 232), ep=1.8); [t.trait(lisse_ouvert([(X - 26 + k * 9, 12 + k * 2), (X - 18 + k * 7, 70), (X - 24 + k * 6, 140), (X - 38 + k * 8, 192 - k * 5)], 7), (228, 234, 246), 1.6) for k in range(3)]
    bl_noam(t, 92, 188, 108); capsule(t, (106, 120), (134, 108), 5.6, (50, 62, 124), contour=O, ep=1.3); capsule(t, (138, 106), (150, 102), 4, (240, 222, 214), contour=O, ep=1.1)
    [t.forme(ellipse_pts(92 + s * 4.4, 188 - 108 * .865, 1.3, 1.9, 10), (120, 70, 180), contour=None) for s in (-1, 1)]; t.trait(lisse_ouvert([(88.6, 188 - 108 * .825), (92, 188 - 108 * .81), (95.8, 188 - 108 * .828)], 4), (130, 70, 80), 1.2)
    vignette(t, .05); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def bla_papier():
    """Ce qu'il y avait au bout du fil (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; rnd = random.Random(1312); O = (60, 34, 90); degrade(sc, (232, 240, 252), (214, 226, 246)); [t.forme(lisse([(x, y), (x + 40, y - 6), (x + 80, y + 2), (x + 40, y + 5)], 6), (246, 249, 254), contour=None) for x, y in ((4, 40), (150, 26), (60, 90), (170, 170), (10, 176))]
    for a, b in (((40, 206), (196, 110)), ((92, 210), (244, 70))): bl_tapis(t, [a, ((a[0] + b[0]) / 2 + 6, (a[1] + b[1]) / 2), b], (7, 5), (184, 200, 230))      # les ombres sont revenues
    L = lisse_ouvert([(262, 40), (226, 58), (204, 44), (180, 66), (160, 62)], 8); t.lueur(L, (255, 150, 90), 7, 1); t.trait(L, (255, 110, 86), 2)
    V = (140, 90, 200); t.forme(lisse([(112, 34), (156, 46), (150, 84), (142, 108), (152, 122), (178, 136), (184, 152), (172, 166), (146, 162), (112, 142), (98, 118), (104, 78)], 9), V, contour=O, ep=2); t.forme(lisse([(110, 32), (158, 45), (154, 60), (106, 47)], 5), (170, 124, 224), contour=O, ep=1.8); [t.trait([(116 + k * 9, 36 + k * 2.6), (113 + k * 9, 47 + k * 2.6)], (124, 76, 184), 1.4) for k in range(5)]
    for x, y, r in ((124, 72, 8), (138, 92, 5.6), (118, 108, 7), (138, 130, 6), (164, 150, 7), (110, 90, 4)): t.forme([(x + math.cos(k * .628 - 1.4) * (r if k % 2 == 0 else r * .45), y + math.sin(k * .628 - 1.4) * (r if k % 2 == 0 else r * .45)) for k in range(10)], (255, 220, 110), contour=(200, 150, 60), ep=.8)
    t.forme([(36, 88), (92, 76), (102, 124), (46, 138)], (254, 252, 244), contour=(140, 140, 160), ep=1.4); t.trait([(64, 82), (74, 131)], (222, 220, 214), 1.4); [t.trait(lisse_ouvert([(45 + k * 1.6 + q * 6, 98 + k * 7.6 - q * 1.3 + rnd.uniform(-.7, .7)) for q in range(7 if k not in (2, 4) else 4)], 3), (70, 74, 120), 1.2) for k in range(5)]
    vignette(t, .12); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def bla_soir():
    """Huit ombres (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (40, 28, 50); degrade(sc, (60, 66, 130), (120, 104, 160)); etoiles(t, 60, 40, 71); X = 128
    t.forme([(-4, 34), (260, 34), (260, 146), (-4, 146)], (246, 214, 176), contour=None); [t.forme([(x - 5, 146), (x - 4, 30), (x + 4, 30), (x + 5, 146)], (255, 230, 196), contour=None) for x in range(6, 262, 17)]; [t.trait([(x + (y % 3) - 3, y), (x + 1, y)], (190, 150, 130), 1.2) for x in range(6, 262, 17) for y in range(40 + x % 11, 144, 19)]
    t.forme(lisse_ouvert([(-6, 36), (60, 30), (128, 35), (200, 29), (262, 36)], 8) + [(262, 20), (-6, 20)], (232, 238, 250), contour=None)
    G = [(BL_G[0], 40, 1), (BL_G[3], 66, .94), (BL_G[5], 160, 1.06), (BL_G[4], 186, 1.1), (BL_G[6], 210, 1), (BL_G[7], 234, 1.12)]; S = (120, 84, 116)
    def ombre_(x, h, long=0, c=S):                                                                                            # une ombre assise, sur le mur
        t.forme(lisse_ouvert([(x - 17 * h, 147), (x - 15 * h, 112), (x - 7 * h, 98), (x + 7 * h, 98), (x + 15 * h, 112), (x + 17 * h, 147)], 8), c, contour=None); t.forme(ellipse_pts(x, 86 - (h - 1) * 40, 9.6 * h, 11.4 * h, 26), c, contour=None)
        if long: t.forme(lisse([(x - 10.6 * h, 86), (x - 13 * h, 86 + 34 * long), (x - 5 * h, 92 + 36 * long), (x + 5 * h, 92 + 36 * long), (x + 13 * h, 86 + 34 * long), (x + 10.6 * h, 86), (x, 73)], 8), c, contour=None)
    for g, x, h in G: ombre_(x, h, g[2])
    ombre_(120, 1.1, .62, (104, 72, 112)); ombre_(92, .94); t.forme([(83, 80), (80, 70), (87, 72), (90, 64), (95, 71), (102, 66), (102, 78)], S, contour=None)      # la huitième, à côté de celle de Léo
    t.forme([(-4, 146), (260, 146), (260, 206), (-4, 206)], (214, 206, 232), contour=None); t.forme(ellipse_pts(X, 190, 96, 22, 50), (250, 216, 176), contour=None)
    for g, x, h in G + [(BL_G[1], 92, .94)]:
        v, c, l, e = g; t.forme(lisse_ouvert([(x - 11 * h, 180), (x - 9.6 * h, 160), (x - 4 * h, 152), (x + 4 * h, 152), (x + 9.6 * h, 160), (x + 11 * h, 180)], 8), v, contour=O, ep=1.2); t.forme(ellipse_pts(x, 145, 6.4 * h, 7.4 * h, 22), c, contour=O, ep=1.1)
        if l: t.forme(lisse([(x - 7 * h, 145), (x - 8.4 * h, 145 + 24 * l), (x, 150 + 25 * l), (x + 8.4 * h, 145 + 24 * l), (x + 7 * h, 145), (x, 137)], 8), c, contour=O, ep=1.1)
    F = lisse([(X - 15, 203), (X - 9, 186), (X - 3, 192), (X + 2, 172), (X + 8, 190), (X + 14, 184), (X + 17, 203)], 7); t.lueur(F, (255, 160, 70), 52, 1.4); sc.marquer_lueur(t.forme(F, (250, 140, 50), contour=None)); t.forme(lisse([(X - 6, 203), (X + 1, 185), (X + 9, 203)], 6), (255, 226, 140), contour=None); capsule(t, (X - 18, 203), (X + 18, 200), 3, (110, 70, 48), contour=O)
    vignette(t, .26); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [("bla_" + n, globals()["bla_" + n], "Chapitre 6, monde 4 : %s (PROPOSITION)" % d) for n, d in (("vue", "la forêt"), ("veillee", "deux chaussettes"), ("clairiere", "un socle"), ("bord", "le bord"), ("dedans", "le fond"), ("choix", "l'heure de rentrer"), ("ferme", "la poignée"), ("papier", "au bout du fil"), ("soir", "huit ombres"))]


RI_G = [BL_G[0], BL_G[1], BL_G[3], BL_G[4], BL_G[5], BL_G[7]]            # Kaël, Léo, Élina, Karia, Elior, Chaos (sans Angel)
RI_LF = ((90, 84, 130), (226, 230, 240), .45, 1.12)                       # Léo (frère)


def ri_ciel(sc, haut, bas, nuages=(), c=(255, 255, 255), graine=1):
    t = sc.t; degrade(sc, haut, bas); rnd = random.Random(graine)
    for x, y, r in nuages: [t.forme(ellipse_pts(x + d * r, y + rnd.uniform(-2, 2), r * .9, r * .42, 26), c, contour=None) for d in (-1.1, -.4, .3, 1)]


def ri_sable(sc, y, tons=((226, 208, 176), (236, 220, 190), (244, 230, 204)), graine=1, rides=True):
    t = sc.t; rnd = random.Random(graine)
    for k, c in enumerate(tons): Y = y + k * 20; t.forme(lisse_ouvert([(-6, Y + rnd.uniform(-3, 3)), (70, Y - rnd.uniform(0, 6)), (150, Y + rnd.uniform(-2, 5)), (262, Y)], 9) + [(262, 210), (-6, 210)], c, contour=None)
    if rides: [t.trait(lisse_ouvert([(x, a), (x + 9, a - 1.6), (x + 20, a), (x + 30, a - 1)], 5), (206, 186, 154), 1.1) for x, a in ((rnd.uniform(-10, 240), rnd.uniform(y + 10, 196)) for _ in range(26))]


def ri_mer_c(sc, y, bas=206, haut=(70, 140, 206), fonce=(44, 104, 176), eclats=(200, 232, 250), graine=1, n=60):
    t = sc.t; rnd = random.Random(graine); H = bas - y
    for k in range(12): u = k / 11; t.forme([(-4, y + H * u ** 1.4), (260, y + H * u ** 1.4), (260, bas), (-4, bas)], tuple(int(a + (b - a) * (1 - abs(2 * u - 1) * .8)) for a, b in zip(haut, fonce)), contour=None)
    for _ in range(n): u = rnd.random(); Y = y + 3 + (H - 6) * u ** 1.4; l = 3 + 16 * u; x = rnd.uniform(-10, 256); t.trait(lisse_ouvert([(x, Y), (x + l * .5, Y - 1 - u), (x + l, Y)], 4), eclats, .8 + u * .8)


def ri_ecume(t, P, r=4, c=(255, 255, 255)):
    for k, (x, y) in enumerate(lisse_ouvert(P, 9)): t.forme(ellipse_pts(x, y, r + (k * 7) % 3, r * .5 + (k * 5) % 2, 12), c, contour=None)


def ri_coque_c(t, x, sol, k, c=(150, 92, 66), s=1):
    O = (70, 44, 44); t.forme(lisse([(x - 24 * k, sol - 4 * k), (x - 14 * k, sol), (x + 16 * k, sol), (x + 27 * k, sol - 13 * k), (x + 8 * k, sol - 9 * k), (x - 20 * k, sol - 13 * k)], 7), c, contour=O, ep=1.1); t.trait([(x - 20 * k, sol - 12 * k), (x + 26 * k, sol - 12 * k)], (236, 226, 210), 1.6 * k); t.trait([(x, sol - 10 * k), (x + s * 15 * k, sol - 44 * k)], O, 1.6 * k)


def ri_chaise(t, x, sol, k, O=(70, 48, 50)):
    """La chaise longue, de dos."""
    for s in (-1, 1): t.trait([(x + s * 15 * k, sol), (x + s * 13 * k, sol - 42 * k)], (150, 104, 72), 3 * k)
    for q in range(8): t.forme([(x - 13 * k, sol - 40 * k + q * 4.2 * k), (x + 13 * k, sol - 40 * k + q * 4.2 * k), (x + 13.2 * k, sol - 35.8 * k + q * 4.2 * k), (x - 13.2 * k, sol - 35.8 * k + q * 4.2 * k)], (206, 76, 82) if q % 2 else (250, 246, 238), contour=None)
    t.trait([(x - 15 * k, sol - 42 * k), (x + 15 * k, sol - 42 * k)], (150, 104, 72), 3 * k)


def ri_angel_dos(t, x, sol, k):
    O = (70, 30, 40); t.forme(lisse([(x - 9 * k, sol - 48 * k), (x - 11 * k, sol - 34 * k), (x - 8 * k, sol - 18 * k), (x, sol - 14 * k), (x + 8 * k, sol - 18 * k), (x + 11 * k, sol - 34 * k), (x + 9 * k, sol - 48 * k), (x, sol - 57 * k)], 8), (204, 40, 56), contour=O, ep=1.2); [t.trait(lisse_ouvert([(x + d * k, sol - 52 * k), (x + d * 1.2 * k, sol - 34 * k), (x + d * k, sol - 19 * k)], 5), (164, 26, 44), 1) for d in (-5, 0, 5)]


def riv_greve():
    """Il n'y a pas de mer (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; ri_ciel(sc, (112, 176, 230), (238, 240, 240), ((60, 34, 16), (196, 22, 12)), graine=1401); t.lueur(ellipse_pts(190, 95, 14, 9, 30), (255, 255, 255), 30, 1.2)
    ri_sable(sc, 98, ((186, 182, 168), (204, 194, 172), (222, 206, 176), (238, 222, 192)), 1402)
    t.forme(lisse([(176, 98), (178, 88), (190, 84), (202, 88), (206, 98), (200, 103), (182, 104)], 7), (255, 255, 255), contour=(214, 222, 236), ep=1.4)      # la dent en moins
    for x, y in ((40, 116), (130, 111), (226, 120)): t.forme(ellipse_pts(x, y, 13, 2.4, 24), (150, 186, 214), contour=None)
    ri_coque_c(t, 62, 134, .7, (120, 140, 170)); ri_coque_c(t, 214, 146, 1, (170, 84, 76), -1); ri_coque_c(t, 118, 124, .42)
    t.trait([(24, 176), (24, 126)], (90, 70, 66), 2.4); t.forme([(25, 127), (46, 130), (25, 139)], (90, 170, 110), contour=(50, 90, 60), ep=1)            # le drapeau est vert
    for k, (g, x) in enumerate(zip(RI_G, (98, 112, 128, 146, 164, 184))): gt_un(t, x, 190 + (k % 2) * 3, 46 if g is not BL_G[1] else 44, g)
    ri_angel_dos(t, 186, 178, .62); vignette(t, .14); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def riv_gare():
    """Terminus (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (60, 34, 50); ri_ciel(sc, (92, 88, 156), (255, 178, 122), ((70, 44, 15), (206, 30, 12)), (250, 176, 150), 1403); t.lueur(ellipse_pts(206, 92, 15, 15, 30), (255, 220, 150), 50, 1.3); t.forme(ellipse_pts(206, 92, 14, 14, 30), (255, 236, 190), contour=None)
    ri_sable(sc, 108, ((206, 150, 130), (222, 170, 140)), 1404, False); t.forme([(-4, 152), (260, 152), (260, 206), (-4, 206)], (168, 120, 116), contour=O, ep=1.4); [t.trait([(x, 152), (x - 14, 206)], (140, 96, 98), 1.2) for x in range(0, 290, 26)]
    V = (120, 44, 62); t.forme([(-4, 62), (112, 62), (112, 146), (-4, 146)], V, contour=O, ep=1.8); t.forme(lisse_ouvert([(-6, 62), (50, 52), (118, 58)], 6) + [(116, 64), (-6, 64)], (90, 34, 50), contour=O, ep=1.4)
    for x in (4, 38): F = [(x, 76), (x + 26, 76), (x + 26, 104), (x, 104)]; t.lueur(F, (255, 200, 110), 16, 1); sc.marquer_lueur(t.forme(F, (255, 224, 150), contour=O, ep=1.4))
    t.forme([(76, 72), (102, 72), (102, 146), (76, 146)], (255, 214, 140), contour=O, ep=1.6); [t.forme(ellipse_pts(x, 148, 10, 10, 26), (54, 48, 66), contour=O, ep=1.4) for x in (16, 44)]; t.trait([(-4, 112), (76, 112)], (236, 186, 110), 2)
    rnd = random.Random(1405); [t.forme(ellipse_pts(x, y, r, r * .6, 22), (236, 214, 214), contour=None) for x, y, r in ((8, 44, 12), (24, 36, 15), (44, 26, 18), (68, 14, 20))]
    x = 112; gt_un(t, x, 186, 82, RI_LF); t.forme([(x + 9, 142), (x + 22, 139), (x + 25, 157), (x + 12, 160)], (92, 60, 50), contour=O, ep=1.3); t.trait([(x + 10, 150), (x + 24, 147)], (210, 180, 130), 1.4); t.forme(lisse([(x - 26, 168), (x - 13, 168), (x - 12, 186), (x - 27, 186)], 4), (120, 96, 70), contour=O, ep=1.2)      # le livre, sous le bras ; le sac
    gt_un(t, 170, 188, 78, RI_G[3]); gt_un(t, 196, 190, 78, RI_G[5]); [gt_un(t, a, 178, 56, g) for a, g in ((220, RI_G[0]), (234, RI_G[1]), (248, RI_G[2]))]
    for a in (112, 170, 196): bl_tapis(t, [(a, 188), (a - 16, 200), (a - 30, 212)], (8, 10), (134, 92, 100)) if False else None
    vignette(t, .24); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=1)


def ri_tete(t, x, y, r, c, long, rire=True, peau=(248, 224, 210), incl=0, O=(60, 34, 46), yeux=(60, 40, 60)):
    """Une tête de face, simple : cheveux derrière, visage, frange, yeux qui rient."""
    def p(a, b): ca, sa = math.cos(incl), math.sin(incl); return (x + (a * ca - b * sa) * r, y + (a * sa + b * ca) * r)
    if long: t.forme(lisse([p(-1.1, -.3), p(-1.32, .8), p(-1.15, 1 + long * 1.7), p(-.3, 1.1 + long * 1.7), p(.3, 1.1 + long * 1.7), p(1.15, 1 + long * 1.7), p(1.32, .8), p(1.1, -.3), p(0, -1.35)], 8), tuple(int(v * .82) for v in c), contour=O, ep=1.2)
    t.forme(lisse([p(-.86, -.3), p(-.84, .35), p(-.4, .92), p(0, 1.04), p(.4, .92), p(.84, .35), p(.86, -.3), p(0, -.9)], 8), peau, contour=O, ep=1.2)
    t.forme(lisse([p(-1.02, .3), p(-1.14, -.4), p(-.7, -1.12), p(0, -1.32), p(.7, -1.12), p(1.14, -.4), p(1.02, .3), p(.78, -.22), p(.3, -.36), p(-.1, -.2), p(-.5, -.34), p(-.8, -.14)], 8), c, contour=O, ep=1.2)
    for s in (-1, 1):
        if rire: t.trait(lisse_ouvert([p(s * .38 - .16, .26), p(s * .38, .12), p(s * .38 + .16, .26)], 5), yeux, 1.5)
        else: t.trait(lisse_ouvert([p(s * .38 - .16, .18), p(s * .38, .27), p(s * .38 + .16, .18)], 5), yeux, 1.5)
        t.forme(ellipse_pts(*p(s * .56, .46), r * .16, r * .1, 12), (244, 170, 160), contour=None)
    if rire: t.forme(lisse([p(-.22, .56), p(.22, .56), p(.1, .82), p(-.1, .82)], 6), (170, 60, 70), contour=O, ep=1)
    else: t.trait(lisse_ouvert([p(-.16, .62), p(0, .7), p(.16, .62)], 5), O, 1.2)


def ri_lunettes(t, x, y, r, O=(60, 40, 60)):
    for s in (-1, 1): t.trait(ellipse_pts(x + s * r * .4, y + r * .2, r * .27, r * .25, 22), O, 1.2)
    t.trait([(x - r * .13, y + r * .2), (x + r * .13, y + r * .2)], O, 1.2)


def riv_quatre():
    """Ils étaient quatre, au bout de la table (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (60, 34, 46); degrade(sc, (110, 72, 70), (156, 104, 84)); [t.trait([(-4, y), (260, y)], (96, 60, 62), 1.4) for y in range(14, 140, 18)]
    F = [(104, 12), (152, 12), (152, 58), (104, 58)]; t.forme(F, (34, 40, 86), contour=O, ep=2.4); etoiles(t, 0, 0, 1); [t.forme(ellipse_pts(a, b, 1, 1, 8), (240, 240, 255), contour=None) for a, b in ((112, 22), (122, 40), (138, 20), (146, 48), (130, 52))]; t.trait([(128, 12), (128, 58)], O, 2)
    t.trait([(200, -4), (200, 22)], O, 1.4); L = ellipse_pts(200, 32, 11, 10, 26); t.lueur(L, (255, 200, 120), 70, 1.5); sc.marquer_lueur(t.forme(L, (255, 232, 170), contour=O, ep=1.4))
    Q = ((44, 96, 20, BL_G[4], 0, True, 0), (100, 98, 19, BL_G[6], 1, True, .32), (154, 92, 20, RI_LF, .5, True, -.06), (212, 88, 21, BL_G[7], .4, True, .08))
    for x, y, r, g, l, rire, inc in Q: t.forme(lisse([(x - 30, 170), (x - 27, y + r * 1.7), (x - 12, y + r * 1.15), (x + 12, y + r * 1.15), (x + 27, y + r * 1.7), (x + 30, 170)], 8), g[0] if g is not BL_G[6] else (240, 234, 244), contour=O, ep=1.6)
    for x, y, r, g, l, rire, inc in (Q[0], Q[2], Q[3], Q[1]): ri_tete(t, x + (12 if g is BL_G[6] else 0), y, r, g[1] if g is not BL_G[4] else (48, 44, 60), l, rire, (248, 226, 214) if g is not BL_G[7] else (236, 208, 200), inc)
    t.forme([(-4, 158), (260, 158), (260, 206), (-4, 206)], (190, 130, 90), contour=O, ep=1.8); [t.trait([(-4, y), (260, y)], (160, 104, 74), 1.2) for y in (172, 188)]
    for k, x in enumerate((30, 78, 178, 226)): t.forme(ellipse_pts(x, 172, 15, 6, 28), (250, 246, 238), contour=O, ep=1.2); t.forme(ellipse_pts(x, 169, 11, 4, 24), (240, 190, 100), contour=(180, 120, 60), ep=1)
    for q in range(6): t.forme(ellipse_pts(128, 180 - q * 3.6, 19, 5.4, 30), (246, 200, 112) if q % 2 else (236, 180, 92), contour=(180, 120, 60), ep=1)
    vignette(t, .26); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def riv_refus():
    """C'est pour ça que c'est non (Angel refuse : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (40, 26, 46); degrade(sc, (54, 48, 92), (84, 66, 108)); F = [(168, 8), (244, 8), (244, 84), (168, 84)]; t.forme(F, (30, 38, 92), contour=(210, 210, 230), ep=4); t.forme(ellipse_pts(222, 30, 10, 10, 28), (246, 244, 226), contour=None); t.forme([(168, 60), (244, 60), (244, 84), (168, 84)], (150, 144, 150), contour=None); t.trait([(206, 8), (206, 84)], (210, 210, 230), 3)
    L = ellipse_pts(26, 70, 12, 13, 26); t.lueur(L, (255, 190, 110), 80, 1.5); sc.marquer_lueur(t.forme(L, (255, 230, 170), contour=O, ep=1.4)); t.forme([(18, 84), (34, 84), (30, 104), (22, 104)], (150, 100, 80), contour=O, ep=1.4)
    t.forme(lisse_ouvert([(-6, 128), (60, 112), (150, 108), (262, 122)], 9) + [(262, 210), (-6, 210)], (96, 128, 190), contour=O, ep=2); [t.trait(lisse_ouvert([(-6 + k * 9, 146 + k * 17), (70 + k * 4, 134 + k * 17), (150, 138 + k * 17), (262, 148 + k * 16)], 9), (214, 226, 244), 1.6) for k in range(4)]
    t.forme([(70, 124), (176, 112), (194, 172), (84, 188)], (92, 52, 46), contour=O, ep=2.4); t.forme([(84, 188), (194, 172), (195, 180), (85, 196)], (232, 218, 186), contour=O, ep=1.6); t.forme([(80, 131), (170, 121), (184, 166), (92, 179)], (120, 68, 56), contour=(176, 124, 70), ep=1.6); t.trait([(120, 118), (138, 190)], (214, 190, 140), 2.4); t.trait([(76, 156), (190, 142)], (214, 190, 140), 2.4)      # le grand livre, et sa ficelle
    P = (250, 226, 212)
    for k, (a, b) in enumerate(((112, 128), (124, 122), (137, 122), (149, 127))): capsule(t, (128 + k * 5 - 6, 158), (a + 4, b + 6), 5.4, P, contour=O, ep=1.4)
    capsule(t, (120, 166), (102, 152), 5.4, P, contour=O, ep=1.4); t.forme(lisse([(114, 150), (132, 144), (152, 150), (156, 170), (146, 186), (122, 184), (112, 168)], 8), P, contour=None); t.trait(lisse_ouvert([(112, 156), (113, 172), (124, 186)], 6), O, 1.4); t.trait(lisse_ouvert([(156, 152), (157, 170), (150, 184)], 6), O, 1.4)
    t.forme([(118, 182), (152, 180), (172, 214), (112, 214)], (240, 234, 244), contour=O, ep=1.8); t.forme([(117, 180), (153, 178), (155, 187), (117, 189)], (250, 248, 252), contour=O, ep=1.4)      # sa main, à plat
    x = 214; t.forme(lisse([(x - 18, 210), (x - 16, 140), (x - 7, 124), (x + 9, 124), (x + 20, 140), (x + 24, 210)], 7), (60, 62, 84), contour=O, ep=1.6) if False else None
    vignette(t, .34); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def riv_fermer():
    """On a les nôtres (le trou refermé sans Angel : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (50, 44, 80); degrade(sc, (150, 176, 220), (226, 232, 246)); ri_sable(sc, 146, ((196, 198, 206), (212, 212, 216), (226, 224, 224)), 1406)
    t.lueur(ellipse_pts(190, 74, 44, 58, 40), (255, 255, 255), 40, 1); t.forme(lisse([(190 + math.cos(a * .524) * (42 + (a % 3) * 5), 76 + math.sin(a * .524) * (58 + ((a + 1) % 3) * 5)) for a in range(12)], 8), (255, 255, 255), contour=(190, 200, 226), ep=2)
    for k in range(7): y = 34 + k * 14; t.trait([(158 + (k % 2) * 6, y), (222 - (k % 2) * 8, y + 7)], ((90, 130, 240), (255, 140, 60), (110, 200, 110), (214, 40, 60), (170, 130, 220))[k % 5], 2.4)      # les points
    C = [(80, 120, 240), (255, 130, 50), (100, 196, 104), (210, 34, 56), (190, 130, 230)]; X = 134
    for k, (x, y) in enumerate(((14, 150), (34, 156), (54, 150), (76, 156), (98, 150))): t.lueur([(x, y), (X, 112)], C[k], 5, .8); t.trait(lisse_ouvert([(x + 6, y - 14), ((x + X) / 2 + 6, 128 + k * 1.5), (X, 112)], 7), C[k], 2.4)
    for k in range(9): u = k / 9; t.trait([(X + u * 34, 112 - u * 14 + math.sin(k * 1.6) * 2.4), (X + (u + .13) * 34, 112 - (u + .13) * 14 - math.sin(k * 1.6) * 2.4)], C[k % 5], 3)      # la tresse
    for (x, g, h) in ((12, RI_G[0], 62), (32, RI_G[1], 58), (52, RI_G[2], 60), (74, RI_G[3], 68), (98, RI_G[5], 74)): gt_un(t, x, 190, h, g); t.trait([(x + 5, 190 - h * .62), (x + 11, 190 - h * .6)], g[0], 5)
    x = 158; gt_un(t, x, 184, 86, RI_G[4]); t.trait(lisse_ouvert([(x + 7, 128), (x + 16, 114), (x + 14, 102)], 6), RI_G[4][0], 6.4); t.forme(ellipse_pts(x + 14, 100, 3.6, 3.6, 14), (248, 226, 214), contour=O, ep=1); t.trait([(x + 4, 104), (x + 34, 90)], (244, 246, 252), 2.4); t.trait([(x + 4, 104), (x + 34, 90)], (150, 160, 184), .8)
    t.forme(lisse([(29, 191), (40, 191), (42, 196), (30, 196)], 4), (240, 214, 200), contour=O, ep=1)                                                       # une seule chaussette
    vignette(t, .14); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def riv_retour():
    """Sur le dos de la plus grande marée du monde (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (40, 36, 74); rnd = random.Random(1407); degrade(sc, (52, 56, 124), (250, 190, 150)); etoiles(t, 60, 54, 81)
    t.forme(lisse_ouvert([(-6, 126), (40, 118), (90, 126)], 8) + [(90, 150), (-6, 150)], (92, 84, 130), contour=None); t.forme([(40, 120), (43, 74), (53, 74), (56, 120)], (246, 240, 240), contour=O, ep=1.2); [t.forme([(42.6 - q * .2, 82 + q * 14), (53.4 + q * .2, 82 + q * 14), (54 + q * .2, 89 + q * 14), (42 - q * .2, 89 + q * 14)], (214, 66, 74), contour=None) for q in range(3)]
    F = [(43, 62), (53, 62), (53, 73), (43, 73)]; t.lueur([(48, 67), (260, 40), (260, 84)], (255, 236, 170), 10, .7); t.lueur(F, (255, 230, 150), 34, 1.8); sc.marquer_lueur(t.forme(F, (255, 246, 200), contour=O, ep=1.2)); t.forme([(41, 62), (55, 62), (48, 53)], (214, 66, 74), contour=O, ep=1.2)
    V = lisse_ouvert([(-6, 158), (40, 146), (96, 132), (150, 106), (196, 96), (232, 112), (262, 150)], 10); t.forme(V + [(262, 210), (-6, 210)], (50, 110, 186), contour=O, ep=1.6)
    for k in range(1, 5): t.trait(lisse_ouvert([(-6, 158 + k * 13), (50, 146 + k * 13), (110, 134 + k * 13), (170, 108 + k * 15), (214, 108 + k * 17), (262, 152 + k * 12)], 10), ((96, 164, 220), (130, 194, 236))[k % 2], 2)
    ri_ecume(t, [(120, 122), (160, 102), (196, 95), (230, 110), (258, 144)], 6); [t.forme(ellipse_pts(rnd.uniform(110, 256), rnd.uniform(66, 108), 1.6, 1.6, 8), (255, 255, 255), contour=None) for _ in range(34)]
    ca, sa = math.cos(-.24), math.sin(-.24); p = lambda a, b: (158 + a * ca - b * sa, 108 + a * sa + b * ca)                                  # noqa: E731
    t.trait([p(4, -4), p(4, -78)], (110, 74, 56), 3); t.forme(lisse_ouvert([p(2, -76), p(-24, -52), p(-36, -20)], 7) + [p(2, -14)], (250, 244, 236), contour=O, ep=1.4)
    for (a, b, c) in ((-6, -56, (214, 60, 70)), (-16, -40, (90, 130, 200)), (-6, -30, (110, 170, 110)), (-22, -26, (236, 190, 90))): t.forme([p(a - 6, b - 6), p(a + 6, b - 6), p(a + 6, b + 6), p(a - 6, b + 6)], c, contour=O, ep=.8)      # la voile d'Elior
    for k, (g, a) in enumerate(zip(RI_G, (-30, -19, 12, 22, 33, 42))): x, y = p(a, -6); t.forme(lisse([(x - 5, y + 6), (x - 5, y - 6), (x, y - 9), (x + 5, y - 6), (x + 5, y + 6)], 5), g[0], contour=O, ep=1); t.forme(ellipse_pts(x, y - 13, 4.6, 5, 16), g[1], contour=O, ep=1)
    t.forme(lisse([p(-46, -8), p(-30, 12), p(34, 12), p(56, -10), p(30, -6), p(-30, -4)], 8), (140, 84, 186), contour=O, ep=1.8); t.trait([p(-44, -7), p(54, -9)], (250, 240, 220), 2.2); t.forme([(p(20, 3)[0] + math.cos(k * .628 - 1.6) * (5 if k % 2 == 0 else 2.2), p(20, 3)[1] + math.sin(k * .628 - 1.6) * (5 if k % 2 == 0 else 2.2)) for k in range(10)], (255, 220, 110), contour=None)
    ri_ecume(t, [(96, 134), (128, 124), (160, 126), (196, 110)], 4); vignette(t, .2); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def riv_mer():
    """Elle était là (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (60, 50, 70); ri_ciel(sc, (96, 172, 236), (228, 242, 250), ((44, 26, 15), (214, 40, 17), (150, 14, 9)), graine=1408); t.lueur(ellipse_pts(128, 52, 18, 18, 30), (255, 250, 220), 56, 1.1)
    ri_mer_c(sc, 82, 176, (84, 160, 220), (40, 106, 184), graine=1409, n=110); [t.trait([(128 - w + k % 3, 86 + k * 6), (128 + w - k % 2, 86 + k * 6)], (246, 250, 255), 1.6) for k, w in enumerate((26, 9, 18, 6, 14, 5, 12, 20))]
    t.forme(lisse_ouvert([(-6, 166), (50, 172), (112, 164), (170, 172), (262, 164)], 9) + [(262, 210), (-6, 210)], (206, 226, 230), contour=None); ri_ecume(t, [(-4, 165), (50, 171), (112, 163), (170, 171), (260, 163)], 4); t.forme(lisse_ouvert([(-6, 174), (60, 180), (128, 173), (190, 180), (262, 173)], 9) + [(262, 210), (-6, 210)], (238, 220, 184), contour=None)
    for a, g, h in ((20, RI_G[0], 62), (48, RI_G[2], 60), (178, RI_G[3], 68), (204, RI_G[4], 66), (232, RI_LF, 62)): gt_un(t, a, 196, h, g)
    gt_un(t, 76, 194, 56, RI_G[1]); t.trait([(72, 162), (62, 142)], RI_G[1][0], 4.6); t.trait([(80, 162), (90, 142)], RI_G[1][0], 4.6)                       # Léo, les deux bras en l'air
    ri_chaise(t, 128, 204, 1.15); ri_angel_dos(t, 128, 204, 1.05); gt_un(t, 156, 198, 72, RI_G[5]); t.trait(lisse_ouvert([(151, 158), (142, 162), (138, 168)], 5), RI_G[5][0], 5.4)
    vignette(t, .08); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def riv_ombres():
    """C'est comme le ciel. Mais ça mouille (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (60, 36, 60); ri_ciel(sc, (88, 80, 156), (255, 170, 120), ((60, 34, 14), (190, 24, 12)), (236, 150, 150), 1410); t.lueur(ellipse_pts(128, 74, 17, 17, 34), (255, 220, 140), 60, 1.3); t.forme(ellipse_pts(128, 74, 16, 16, 34), (255, 240, 200), contour=None)
    ri_mer_c(sc, 76, 158, (220, 140, 140), (104, 84, 156), (255, 214, 170), 1411, 80); [t.trait([(128 - w, 80 + k * 6), (128 + w, 80 + k * 6)], (255, 236, 190), 1.8) for k, w in enumerate((22, 12, 18, 8, 15, 10, 20, 12, 24, 14))]
    t.forme(lisse_ouvert([(-6, 150), (70, 156), (150, 149), (262, 156)], 9) + [(262, 210), (-6, 210)], (214, 168, 150), contour=None); ri_ecume(t, [(-4, 150), (70, 156), (150, 149), (260, 156)], 3, (255, 236, 224))
    S = (120, 78, 110)
    def ombre_(x, long):                                                                          # les ombres viennent vers nous : le soleil est dans la mer
        t.forme(lisse([(x - 9, 172), (x - 14, 186), (x - 12, 210), (x + 14, 210), (x + 15, 186), (x + 9, 172)], 7), S, contour=None)
    ombre_(104, 0); t.forme(lisse([(148, 170), (142, 184), (140, 210), (168, 210), (166, 186), (158, 171)], 7), (92, 60, 104), contour=None)
    t.forme(lisse([(141, 172), (138, 154), (142, 138), (153, 134), (163, 138), (167, 154), (163, 173)], 8), (104, 72, 120), contour=None, opacite=.72); t.forme(lisse([(144, 124), (142, 138), (147, 150), (158, 150), (163, 138), (161, 122), (152, 114)], 8), (104, 72, 120), contour=None, opacite=.72); t.trait(lisse_ouvert([(158, 158), (172, 158), (182, 154)], 5), (104, 72, 120), 4.6)      # Noam : rien que l'ombre
    x = 104; t.forme(lisse([(x - 13, 176), (x - 12, 156), (x - 7, 144), (x + 7, 144), (x + 12, 156), (x + 13, 176)], 8), RI_G[1][0], contour=O, ep=1.5); t.forme(lisse([(x - 11, 134), (x - 14, 124), (x - 8, 122), (x - 7, 113), (x, 119), (x + 6, 112), (x + 9, 121), (x + 14, 123), (x + 11, 136), (x, 145)], 6), RI_G[1][1], contour=O, ep=1.4)
    for s in (-1, 1): capsule(t, (x + s * 7, 172), (x + s * 12, 156), 4.6, (60, 66, 100), contour=O, ep=1.1); t.forme(ellipse_pts(x + s * 13, 152, 4.6, 5.6, 18), (140, 90, 200), contour=O, ep=1.2); t.forme(ellipse_pts(x + s * 13, 151, 1.4, 1.4, 8), (255, 220, 110), contour=None)      # ses deux chaussettes
    vignette(t, .24); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def ri_chambre_fond(sc, X0=150, X1=246, lune=(214, 34)):
    """La chambre blanche, la nuit : la fenêtre ouverte, la lune sur la mer, le rideau."""
    t = sc.t; O = (44, 40, 80); degrade(sc, (74, 82, 140), (112, 112, 164)); [t.trait([(-4, y), (260, y)], (66, 72, 128), 1.2) for y in range(16, 150, 20)]
    t.forme([(X0, 6), (X1, 6), (X1, 104), (X0, 104)], (28, 38, 98), contour=(214, 220, 240), ep=5); rnd = random.Random(1412); [t.forme(ellipse_pts(rnd.uniform(X0 + 6, X1 - 6), rnd.uniform(10, 56), .8, .8, 6), (230, 236, 255), contour=None) for _ in range(26)]
    t.lueur(ellipse_pts(*lune, 10, 10, 30), (220, 228, 255), 34, 1.2); sc.marquer_lueur(t.forme(ellipse_pts(*lune, 10, 10, 30), (250, 248, 232), contour=None)); t.forme([(X0 + 3, 62), (X1 - 3, 62), (X1 - 3, 102), (X0 + 3, 102)], (40, 70, 146), contour=None)
    for k in range(9): w = 3 + (k * 5) % 7 + k * .8; t.trait([(lune[0] - w, 65 + k * 4.2), (lune[0] + w, 65 + k * 4.2)], (214, 226, 250), 1.5)
    C = (232, 236, 250); t.forme(lisse_ouvert([(X0 - 10, 2), (X0 + 12, 4), (X0 + 22, 50), (X0 + 8, 88), (X0 - 2, 122), (X0 - 22, 118), (X0 - 12, 60)], 9), C, contour=(160, 168, 206), ep=1.6); [t.trait(lisse_ouvert([(X0 - 4 + k * 6, 6), (X0 + 2 + k * 5, 56), (X0 - 14 + k * 5, 114)], 7), (196, 204, 232), 1.4) for k in range(3)]


def riv_chambre():
    """La chambre (le lieu, et qui est là : DidiKaria ; mise en scène : PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (44, 36, 66); ri_chambre_fond(sc, 158, 248, (222, 32)); L = ellipse_pts(22, 66, 10, 11, 26); t.lueur(L, (255, 190, 110), 74, 1.4); sc.marquer_lueur(t.forme(L, (255, 228, 164), contour=O, ep=1.3)); t.forme([(10, 80), (36, 80), (34, 130), (12, 130)], (146, 104, 92), contour=O, ep=1.4)
    t.forme([(44, 62), (150, 62), (150, 130), (44, 130)], (216, 204, 200), contour=O, ep=1.8)                                                                  # la tête du lit
    x = 92; t.forme(lisse([(x - 30, 160), (x - 28, 112), (x - 12, 94), (x + 14, 94), (x + 30, 112), (x + 32, 160)], 8), BL_G[7][0], contour=O, ep=1.6); ri_tete(t, x, 72, 16, BL_G[7][1], .5, False, (236, 208, 200))      # Chaos, derrière lui
    [t.forme(lisse(q, 6), (244, 246, 252), contour=O, ep=1.4) for q in ([(56, 112), (76, 108), (80, 136), (56, 140)], [(110, 108), (132, 112), (132, 140), (108, 136)])]
    t.forme(lisse([(74, 168), (76, 130), (86, 118), (104, 118), (114, 130), (116, 168)], 8), (244, 240, 248), contour=O, ep=1.5); ri_tete(t, 95, 104, 14.5, (204, 40, 56), 1, False, (250, 230, 220), .1); ri_lunettes(t, 95, 104, 14.5)      # Angel
    t.forme(lisse_ouvert([(34, 168), (60, 148), (128, 148), (176, 160), (190, 176)], 9) + [(190, 210), (34, 210)], (92, 128, 196), contour=O, ep=1.8); [t.trait(lisse_ouvert([(38 + k * 3, 172 + k * 12), (80, 160 + k * 14), (130, 164 + k * 13), (186, 178 + k * 12)], 9), (214, 226, 246), 1.5) for k in range(3)]
    x = 40; t.forme(lisse([(x - 24, 210), (x - 22, 158), (x - 10, 142), (x + 10, 142), (x + 20, 156), (x + 24, 210)], 8), BL_G[4][0], contour=O, ep=1.6); ri_tete(t, x, 124, 15, (48, 44, 60), 0, False, (246, 224, 212), .12); capsule(t, (x + 16, 166), (74, 160), 6, BL_G[4][0], contour=O, ep=1.3); t.forme(ellipse_pts(79, 158, 6, 5, 18), (248, 226, 212), contour=O, ep=1.2)      # Karia tient sa main
    x = 170; t.trait([(x + 22, 212), (x + 20, 128)], (120, 84, 80), 4); t.forme(lisse([(x - 24, 210), (x - 20, 156), (x - 8, 138), (x + 12, 138), (x + 24, 156), (x + 26, 210)], 8), BL_G[5][0], contour=O, ep=1.6); ri_tete(t, x - 2, 120, 15.5, BL_G[5][1], .5, False, (246, 224, 212), -.12)
    capsule(t, (x - 16, 168), (136, 162), 5.6, BL_G[5][0], contour=O, ep=1.3); t.forme(ellipse_pts(132, 160, 5.4, 4.8, 18), (246, 224, 212), contour=O, ep=1.2); capsule(t, (110, 140), (126, 158), 6.4, (244, 240, 248), contour=O, ep=1.3); t.trait(lisse_ouvert([(130, 156), (140, 144), (136, 134)], 5), (110, 170, 240), 1.4); t.trait([(136, 134), (142, 127)], (250, 250, 255), 1.8)      # Elior recoud sa manche
    vignette(t, .3); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def riv_pose():
    """Alors je te pose (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (44, 36, 66); degrade(sc, (84, 88, 148), (126, 116, 164)); t.lueur(ellipse_pts(226, 20, 30, 24, 30), (214, 224, 255), 70, .9); t.lueur(ellipse_pts(8, 40, 14, 14, 20), (255, 190, 110), 80, 1)
    t.forme(lisse([(20, 206), (26, 118), (70, 100), (170, 98), (230, 116), (240, 206)], 9), (242, 244, 252), contour=O, ep=1.8); [t.trait(lisse_ouvert(q, 6), (204, 210, 232), 1.6) for q in ([(40, 128), (66, 134), (80, 150)], [(214, 126), (190, 136), (180, 152)], [(36, 160), (60, 160)])]
    t.forme(lisse([(92, 122), (66, 140), (52, 176), (70, 200), (110, 196), (140, 200), (184, 198), (198, 170), (184, 138), (160, 118)], 9), (190, 34, 50), contour=O, ep=1.6); [t.trait(lisse_ouvert(q, 7), (150, 22, 40), 1.4) for q in ([(90, 134), (70, 156), (68, 188)], [(166, 132), (184, 154), (182, 186)], [(100, 128), (82, 158), (84, 194)])]
    ri_tete(t, 128, 140, 31, (204, 40, 56), 0, False, (250, 230, 220))                                                                                  # il a fermé les yeux ; il sourit
    t.forme(lisse_ouvert([(-6, 190), (60, 180), (128, 184), (200, 180), (262, 190)], 9) + [(262, 210), (-6, 210)], (92, 128, 196), contour=O, ep=1.8); t.trait(lisse_ouvert([(-6, 200), (60, 190), (128, 194), (200, 190), (262, 200)], 9), (214, 226, 246), 2)
    t.forme(lisse([(60, -10), (70, 34), (92, 58), (128, 66), (164, 58), (186, 34), (196, -10)], 9), BL_G[7][0], contour=O, ep=1.8); t.forme(lisse([(96, 52), (92, 76), (102, 104), (114, 116), (128, 112), (142, 116), (154, 104), (164, 76), (160, 50), (128, 34)], 9), BL_G[7][1], contour=O, ep=1.8)      # Chaos, penché, le front contre le sien
    [t.trait(lisse_ouvert(q, 6), (20, 22, 44), 1.4) for q in ([(112, 46), (105, 74), (110, 106)], [(144, 46), (151, 74), (146, 106)], [(128, 36), (128, 58)], [(126, 58), (117, 80), (119, 108)], [(130, 58), (139, 80), (137, 108)])]
    capsule(t, (78, 14), (40, 104), 14, BL_G[7][0], contour=O, ep=1.6); capsule(t, (40, 104), (78, 178), 11.5, BL_G[7][0], contour=O, ep=1.6); t.forme(ellipse_pts(84, 182, 10, 7.4, 20), (236, 208, 200), contour=O, ep=1.4)      # il remonte la couverture
    vignette(t, .32); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def riv_fenetre():
    """La mer. Lui. La mer. (PROPOSITION : on ne montre que la fenêtre.)"""
    sc = Scene(256, 4); t = sc.t; O = (44, 40, 80); degrade(sc, (58, 66, 124), (84, 88, 144)); F = [(62, 6), (194, 6), (194, 158), (62, 158)]; t.forme(F, (22, 32, 92), contour=None); rnd = random.Random(1413)
    [t.forme(ellipse_pts(rnd.uniform(66, 190), rnd.uniform(10, 84), s, s, 7), (230, 236, 255), contour=None) for s in [rnd.choice((.6, .8, 1.2)) for _ in range(70)]]
    t.lueur(ellipse_pts(136, 44, 14, 14, 32), (220, 228, 255), 60, 1.3); sc.marquer_lueur(t.forme(ellipse_pts(136, 44, 14, 14, 32), (252, 250, 236), contour=None)); t.forme([(62, 92), (194, 92), (194, 158), (62, 158)], (36, 66, 142), contour=None)
    for k in range(15): w = 4 + (k * 7) % 9 + k * 1.3; t.trait([(136 - w, 96 + k * 4.2), (136 + w, 96 + k * 4.2)], (220, 230, 252), 1.7)
    for a, b in (((62, 6), (194, 6)), ((62, 158), (194, 158)), ((62, 6), (62, 158)), ((194, 6), (194, 158))): t.trait([a, b], (222, 226, 242), 6)
    t.forme([(52, 158), (204, 158), (208, 168), (48, 168)], (222, 226, 242), contour=O, ep=1.4)
    for s in (-1, 1): X = 128 + s * 66; t.forme(lisse_ouvert([(X - s * 4, 0), (X + s * 20, 2), (X + s * 30, 70), (X + s * 24, 150), (X - s * (18 if s < 0 else 4), 176), (X - s * (30 if s < 0 else 8), 140), (X - s * (4 if s < 0 else -4), 70)], 9), (232, 236, 250), contour=(160, 168, 206), ep=1.8); [t.trait(lisse_ouvert([(X + s * (4 + k * 6), 4), (X + s * (8 + k * 6), 76), (X + s * (-6 + k * 9), 162)], 7), (196, 204, 232), 1.4) for k in range(3)]
    t.forme([(-4, 190), (260, 190), (260, 210), (-4, 210)], (100, 84, 110), contour=None); t.lueur([(210, 206), (260, 196), (260, 210)], (255, 200, 120), 30, 1.1); t.forme([(214, 206), (262, 194), (262, 210), (210, 210)], (255, 214, 146), contour=None)      # la porte est restée ouverte
    t.forme(lisse([(119, 160), (128, 151), (138, 160)], 6), (250, 200, 186), contour=O, ep=1.2); [t.trait([(128, 160), (128 + d, 153)], (214, 140, 130), 1) for d in (-5, 0, 5)]                                                                                  # son coquillage
    vignette(t, .3); return sc, dict(pan=0, particules=0, pulse=1)


def riv_aube():
    """« Vu. » (PROPOSITION)"""
    sc = Scene(256, 4); t = sc.t; O = (90, 70, 90); ri_ciel(sc, (150, 170, 224), (255, 220, 196), ((50, 24, 14), (200, 34, 13)), (255, 238, 232), 1414); t.lueur(ellipse_pts(196, 62, 14, 14, 30), (255, 236, 190), 54, 1.1); ri_mer_c(sc, 64, 108, (150, 184, 224), (104, 146, 206), (255, 240, 226), 1415, 60)
    t.forme(lisse_ouvert([(-6, 100), (70, 106), (150, 99), (262, 106)], 9) + [(262, 210), (-6, 210)], (240, 222, 202), contour=None); ri_ecume(t, [(-4, 100), (70, 106), (150, 99), (260, 106)], 3); ri_chaise(t, 48, 142, .95)
    t.trait(ellipse_pts(45, 126, 3, 2.6, 14), (60, 44, 60), 1.2); t.trait(ellipse_pts(53, 126, 3, 2.6, 14), (60, 44, 60), 1.2); t.trait([(48, 126), (50, 126)], (60, 44, 60), 1.2)                                                       # ses lunettes
    P = lambda a, b: (100 + a * 1.42 + b * .12, 66 + b * 1.13 - a * .08)                                                                                       # noqa: E731
    t.forme([P(0, 0), P(100, 0), P(100, 106), P(0, 106)], (250, 230, 176), contour=(150, 116, 80), ep=1.8); t.trait([P(50, 0), P(50, 106)], (228, 204, 150), 1.4); t.trait([P(0, 53), P(100, 53)], (228, 204, 150), 1.4); t.forme(ellipse_pts(*P(84, 88), 8, 6, 20), (214, 120, 120), contour=None, opacite=.6)      # la tache de confiture
    rnd = random.Random(1416)
    for k in range(5):
        y = 12 + k * 9; t.trait(lisse_ouvert([P(10 + q * 6, y + rnd.uniform(-1, 1)) for q in range(7 + k % 3)], 3), (96, 96, 150), 1.3); t.trait([P(8, y), P(54 + (k % 3) * 6, y)], (200, 60, 70), 1.4)                               # les cinq lignes, rayées
    t.trait(lisse_ouvert([P(6, 82), P(28, 79), P(50, 82), P(74, 79), P(95, 82)], 6), (80, 140, 210), 1.8)
    for k in range(9):
        a = 13 + k * 9.4; c = (130, 126, 150) if k == 3 else (70, 60, 90); h = P(a, 62); b = P(a, 73)
        if k == 4: b = P(a, 70); t.trait([P(a - 5, 77), P(a - 4, 68)], c, 1.2); t.trait([P(a - 5, 72), P(a + 4, 72)], c, 1.2)
        t.trait(ellipse_pts(h[0], h[1], 3.2, 3.4, 14), (204, 40, 56) if k == 4 else c, 1.4); t.trait([(h[0], h[1] + 3.4), b], c, 1.4); u = -6 if k == 4 else 3; t.trait([P(a - 4, 68 + u), P(a, 68), P(a + 4, 68 + u)], c, 1.3); t.trait([P(a - 3, 79), P(a, 73), P(a + 3, 79)], c, 1.3) if k != 4 else t.trait([P(a, 71), P(a + 4, 73), P(a + 4, 79)], c, 1.3)
    B = (40, 60, 150); t.trait([P(34, 90), P(38, 100), P(42, 90)], B, 2.2); t.trait(lisse_ouvert([P(46, 93), P(46, 99), P(50, 99.6), P(52, 98), P(52, 93), P(52.4, 100)], 4), B, 2.2); t.forme(ellipse_pts(*P(57, 99.4), 1.5, 1.5, 8), B, contour=None)      # « Vu. »
    vignette(t, .12); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


CINEMATIQUES += [("riv_" + n, globals()["riv_" + n], "Chapitre 6, monde 5 : %s (PROPOSITION)" % d) for n, d in (("greve", "il n'y a pas de mer"), ("gare", "terminus"), ("quatre", "quatre frères"), ("refus", "c'est non"), ("fermer", "cinq sur cinq"), ("retour", "la plus grande marée"), ("mer", "la mer"), ("ombres", "deux ombres"), ("chambre", "la chambre"), ("pose", "alors je te pose"), ("fenetre", "la fenêtre"), ("aube", "« Vu. »"))]


EP_MERE = ((132, 136, 152), (206, 206, 216), 0, 1.0)                      # la mère de Soren : une dame en gris
RI_K = {n: BL_G[i] for i, n in enumerate(("kael", "leo", "noam", "elina", "karia", "elior", "angel", "chaos"))}


def ep_maison(t, x, sol, k, ouverte=True, nuit=False):
    """La maison d'Angel, vue du jardin : grande, un peu de travers, avec une tour. La porte est ouverte."""
    O = (30, 24, 50) if nuit else (74, 58, 80); M, M2, TO, TO2 = ((70, 66, 108), (56, 52, 92), (44, 34, 74), (34, 26, 60)) if nuit else ((246, 236, 218), (226, 212, 198), (110, 84, 150), (90, 68, 128)); V = (255, 214, 132) if nuit else (150, 200, 232)
    P = lambda a, b: (x + a * k, sol - b * k)                                                                                                        # noqa: E731
    t.forme([P(38, 60), P(62, 60), P(62, 128), P(38, 128)], M2, contour=O, ep=1.3); t.forme(lisse_ouvert([P(33, 127), P(44, 146), P(50, 166), P(56, 146), P(67, 127)], 7), TO2, contour=O, ep=1.4)      # la tour de l'observatoire
    for s in (-1, 1): t.forme([P(s * 40, 0), P(s * 86, 0), P(s * 86, 50), P(s * 40, 50)], M2, contour=O, ep=1.4); t.forme([P(s * 34, 49), P(s * 92, 49), P(s * 82, 70), P(s * 40, 70)], TO2, contour=O, ep=1.4)
    t.forme([P(-44, 0), P(44, 0), P(44, 76), P(-44, 76)], M, contour=O, ep=1.6); t.forme([P(-51, 75), P(51, 75), P(34, 104), P(-34, 104)], TO, contour=O, ep=1.6); [t.trait([P(-46 + q * 3, 82 + q * 6), P(46 - q * 3, 82 + q * 6)], TO2, 1) for q in range(4)]
    F = [(s * a, b) for s in (-1, 1) for a in (32, 17) for b in (50,)] + [(s * 32, 22) for s in (-1, 1)] + [(s * a, 24) for s in (-1, 1) for a in (54, 72)] + [(0, 52)]
    for n, (a, b) in enumerate(F):
        q = [P(a - 5, b), P(a + 5, b), P(a + 5, b + 13), P(a, b + 17), P(a - 5, b + 13)]; al = not nuit or n % 4 != 2
        if nuit and al: t.lueur(q, V, 5 * k, .8)
        t.forme(q, V if al else (50, 50, 90), contour=O, ep=1); t.trait([P(a, b), P(a, b + 16)], O, .8)
    t.trait(ellipse_pts(*P(50, 112), 5 * k, 5 * k, 24), O, 1.4); t.forme(ellipse_pts(*P(50, 112), 4.4 * k, 4.4 * k, 24), V, contour=None)            # la fenêtre ronde, tout en haut
    q = [P(-9, 0), P(9, 0), P(9, 25), P(0, 33), P(-9, 25)]
    if nuit: t.lueur(q, (255, 206, 120), 26 * k, 1.5)
    t.forme(q, (255, 232, 168) if ouverte else (110, 70, 56), contour=O, ep=1.5)
    for s in (-1, 1): t.forme([P(s * 9, 0), P(s * 17, -3), P(s * 17, 24), P(s * 9, 26)], (150, 92, 68) if not nuit else (124, 76, 66), contour=O, ep=1.2)      # les deux battants, grands ouverts


def epi_danse():
    """Un, deux, trois (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (50, 44, 66); degrade(sc, (150, 150, 172), (196, 192, 204)); [t.trait([(x, 0), (x, 132)], (166, 164, 184), 1.2) for x in range(10, 256, 22)]
    t.forme([(8, 6), (62, 6), (62, 112), (8, 112)], (224, 236, 250), contour=(120, 116, 140), ep=3); t.trait([(35, 6), (35, 112)], (120, 116, 140), 2.4); t.trait([(8, 56), (62, 56)], (120, 116, 140), 2.4); t.lueur([(8, 6), (62, 6), (150, 200), (60, 200)], (255, 250, 230), 14, .5)
    t.forme([(-4, 132), (260, 132), (260, 206), (-4, 206)], (170, 132, 116), contour=O, ep=1.4); [t.trait([(x, 132), (x + (x - 128) * .5, 206)], (150, 114, 102), 1.2) for x in range(-40, 300, 22)]
    t.forme([(168, 74), (252, 74), (252, 134), (168, 134)], (206, 202, 212), contour=O, ep=1.6); t.forme([(186, 92), (234, 92), (234, 134), (186, 134)], (52, 44, 60), contour=O, ep=1.4); t.forme([(160, 68), (260, 68), (260, 76), (160, 76)], (232, 228, 236), contour=O, ep=1.4)
    for q in range(7):                                                                                                                              # les coupes, de la plus grande à la plus petite ; et la lettre, à la première place
        if q == 0: t.forme([(164, 47), (181, 45), (183, 67), (166, 68)], (255, 252, 240), contour=O, ep=1.1); [t.trait([(167, 52 + r * 4), (179, 51 + r * 4)], (120, 120, 160), .9) for r in range(3)]; continue
        x, h = 184 + q * 11, 22 - q * 2.2; t.forme(lisse([(x - 4.4, 68 - h), (x + 4.4, 68 - h), (x + 2.6, 68 - h * .5), (x, 68 - h * .38), (x - 2.6, 68 - h * .5)], 5), (232, 190, 92), contour=O, ep=.9); t.trait([(x, 68 - h * .4), (x, 66)], (200, 150, 60), 1.8); t.trait([(x - 3, 67), (x + 3, 67)], (150, 104, 50), 2.4)
    t.forme(ellipse_pts(116, 188, 46, 7, 36), (140, 104, 96), contour=None)
    V, C = EP_MERE[0], EP_MERE[1]; K = (34, 34, 46)
    t.forme(lisse([(126, 112), (118, 136), (108, 184), (130, 190), (156, 184), (150, 136), (144, 112)], 9), V, contour=O, ep=1.7); [t.trait(lisse_ouvert([(130 + q * 5, 134), (120 + q * 9, 182)], 4), (108, 112, 130), 1.2) for q in range(4)]      # sa robe
    t.forme(lisse([(124, 86), (120, 104), (126, 124), (146, 124), (150, 102), (144, 86)], 8), V, contour=O, ep=1.6)
    t.forme(lisse([(82, 84), (78, 108), (84, 140), (112, 140), (117, 108), (112, 84), (97, 77)], 8), K, contour=O, ep=1.7)                         # Karia, sans ses gants
    for a, b in ((90, 78), (106, 118)): t.forme([(a - 6, 138), (a + 7, 138), (b + 6, 184), (b - 6, 184)], (46, 46, 62), contour=O, ep=1.3)
    t.forme(lisse([(84, 184), (64, 187), (66, 192), (86, 191)], 5), (24, 22, 32), contour=O, ep=1.1); t.forme(lisse([(112, 184), (132, 188), (130, 193), (110, 191)], 5), (24, 22, 32), contour=O, ep=1.1)      # les pieds, trop en dehors
    capsule(t, (112, 96), (142, 104), 5.6, K, contour=O, ep=1.4); t.forme(ellipse_pts(146, 106, 5, 4.4, 18), (246, 224, 212), contour=O, ep=1.1); capsule(t, (84, 92), (60, 84), 5.4, K, contour=O, ep=1.4); capsule(t, (60, 84), (52, 66), 5, K, contour=O, ep=1.4); t.forme(ellipse_pts(51, 61, 5, 4.6, 18), (246, 224, 212), contour=O, ep=1.1)
    ri_tete(t, 100, 60, 14, (48, 44, 60), 0, False, (246, 224, 212), .06); ri_tete(t, 124, 74, 13, C, 0, False, (244, 222, 212), -.5); t.forme(ellipse_pts(139, 64, 6.4, 6, 20), C, contour=O, ep=1.2)      # son chignon ; son front sur son épaule
    vignette(t, .2); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def epi_route():
    """Un an après (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (60, 56, 80); ri_ciel(sc, (120, 184, 238), (255, 238, 208), ((40, 26, 16), (112, 14, 10)), graine=1501); t.lueur(ellipse_pts(26, 70, 20, 20, 30), (255, 240, 190), 60, 1.1)
    for y, c in ((104, (170, 204, 190)), (118, (140, 190, 150))): t.forme(lisse_ouvert([(-6, y + 6), (60, y - 8), (130, y + 2), (196, y - 12), (262, y - 2)], 9) + [(262, 210), (-6, 210)], c, contour=None)
    ep_maison(t, 186, 108, .5); t.forme(lisse_ouvert([(-6, 142), (60, 128), (130, 116), (190, 104), (262, 112)], 9) + [(262, 210), (-6, 210)], (116, 176, 112), contour=None); t.forme(lisse_ouvert([(-6, 168), (80, 156), (170, 148), (262, 160)], 9) + [(262, 210), (-6, 210)], (100, 160, 98), contour=None)
    t.forme(lisse_ouvert([(66, 210), (82, 186), (128, 166), (160, 146), (170, 128), (184, 108)], 10) + lisse_ouvert([(188, 108), (182, 130), (176, 150), (150, 172), (124, 190), (126, 210)], 10), (236, 216, 176), contour=(206, 180, 136), ep=1.2)
    rnd = random.Random(1502)
    for _ in range(70):
        x, y = rnd.uniform(0, 256), rnd.uniform(152, 196)
        if abs(x - 108) > 44: c = rnd.choice(((255, 246, 236), (250, 200, 90), (232, 120, 140), (170, 130, 220))); t.trait([(x, y), (x, y + 4)], (70, 130, 76), .9); t.forme(ellipse_pts(x, y, 1.7, 1.7, 8), c, contour=None)
    x = 98; gt_un(t, x, 194, 76, RI_K["kael"]); t.forme(lisse([(x - 10, 144), (x + 10, 144), (x + 12, 166), (x - 12, 166)], 5), (176, 116, 74), contour=O, ep=1.4); t.trait([(x - 9, 152), (x + 9, 152)], (130, 80, 52), 1.6); t.forme([(x + 11, 150), (x + 21, 146), (x + 24, 158), (x + 14, 162)], (252, 232, 180), contour=O, ep=1)      # son sac, et la vieille feuille
    vignette(t, .1); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def epi_cachette():
    """Moi, je compte (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (60, 38, 40); degrade(sc, (112, 74, 58), (150, 102, 74)); [t.trait([(x, 0), (x, 200)], (92, 58, 48), 1.6) for x in range(8, 256, 24)]
    t.lueur(ellipse_pts(72, 66, 46, 46, 40), (255, 230, 170), 26, 1.1); t.forme(ellipse_pts(72, 66, 52, 52, 50), (190, 140, 82), contour=O, ep=2); C = ellipse_pts(72, 66, 44, 44, 50); t.forme(C, (190, 224, 244), contour=O, ep=1.6)
    t.forme([(x, max(y, 62 + 5 * math.sin(x * .07))) for x, y in C], (132, 186, 122), contour=None); t.forme(lisse_ouvert([(66, 109), (70, 92), (82, 80), (74, 70), (77, 61)], 8) + lisse_ouvert([(80, 61), (79, 70), (89, 80), (80, 93), (82, 109)], 8), (240, 222, 184), contour=None)
    for q in range(7): x, y = 71 + (q % 3) * 5 + q % 2, 90 - (q // 3) * 7 - (q % 2) * 2; t.forme(ellipse_pts(x, y, 1.5, 2.4, 10), ((40, 60, 130), (238, 126, 48), (36, 34, 46), (240, 152, 192), (222, 226, 236), (110, 80, 60), (240, 210, 90))[q], contour=None, opacite=.35)      # il les avait vus arriver
    t.trait([(72, 22), (72, 110)], (190, 140, 82), 3); t.trait([(28, 66), (116, 66)], (190, 140, 82), 3)
    for q in range(3): t.trait([(18 + q * 7, 134), (18 + q * 7, 144)], (236, 220, 190), 1.6)
    for q in range(7): t.trait([(16 + q * 7, 154), (17 + q * 7, 166)], (250, 240, 214), 2)
    [t.trait([(70 + q * 6, 153), (70 + q * 6, 161)], (250, 240, 214), 2.2) or t.forme(ellipse_pts(70 + q * 6, 166, 1.4, 1.4, 8), (250, 240, 214), contour=None) for q in range(3)]                                    # sept d'un coup : « !!! »
    P = lambda a, b: (134 + a * 1.06 - b * .1, 30 + b * 1.14 + a * .1)                                                                                       # noqa: E731
    t.forme([P(0, 0), P(100, 0), P(100, 100), P(0, 100)], (252, 240, 206), contour=(150, 112, 76), ep=1.8); t.trait([P(50, 0), P(50, 100)], (232, 214, 170), 1.4); t.trait([P(0, 50), P(100, 50)], (232, 214, 170), 1.4); B = (52, 62, 140); rnd = random.Random(1503)
    for q, g in enumerate(([(0, 12), (0, 0), (6, 1), (6, 6), (0, 6)], [(10, 7), (15, 7), (14, 4), (10, 5), (10, 10), (15, 11)], [(19, 11), (19, 5), (23, 4)], [(33, 0), (33, 11), (28, 10), (28, 6), (33, 5)], [(37, 5), (37, 10), (41, 11), (43, 5), (43, 12)], [(49, 0), (49, 8)])): t.trait(lisse_ouvert([P(24 + a, 10 + b) for a, b in g], 4) if q not in (0, 5) else [P(24 + a, 10 + b) for a, b in g], B, 2.2)      # « Perdu ! »
    t.forme(ellipse_pts(*P(73, 21.6), 1.4, 1.4, 8), B, contour=None)
    for r in range(6): n = 13 if r not in (2, 5) else 8; t.trait(lisse_ouvert([P(10 + q * 6.2, 34 + r * 9 + (4 if r > 2 else 0) + rnd.uniform(-1.2, 1.2)) for q in range(n)], 3), (96, 102, 160), 1.3)
    t.forme([(218, 158), (256, 154), (258, 198), (220, 202)], (206, 62, 66), contour=O, ep=1.8); t.forme([(214, 150), (258, 146), (258, 156), (216, 160)], (232, 96, 90), contour=O, ep=1.6); t.forme(ellipse_pts(196, 184, 11, 9, 24), (226, 178, 110), contour=O, ep=1.4); [t.forme(ellipse_pts(196 + a, 184 + b, 1.4, 1.2, 8), (120, 74, 50), contour=None) for a, b in ((-4, -3), (3, -4), (5, 2), (-2, 3))]      # le biscuit
    vignette(t, .24); return sc, dict(pan=0, particules=PART_POUSSIERE, pulse=0)


def ep_lanternes(sc, P):
    t = sc.t
    for x, y, c in P: L = ellipse_pts(x, y, 5, 6.4, 20); t.trait([(x, y - 14), (x, y - 6)], (40, 30, 50), 1); t.lueur(L, (255, 190, 100), 20, 1.3); sc.marquer_lueur(t.forme(L, c, contour=(90, 50, 50), ep=1))


def epi_diner():
    """Onze bols (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (34, 26, 54); degrade(sc, (30, 34, 84), (86, 66, 120)); etoiles(t, 70, 46, 1504)
    for x, r in ((14, 34), (238, 38)): t.trait([(x, 150), (x, 60)], (50, 36, 52), 7); [t.forme(ellipse_pts(x + a, 46 + b, r, r * .72, 30), (38, 62, 74), contour=None) for a, b in ((-12, 0), (12, -8), (4, 10))]
    t.trait(lisse_ouvert([(22, 40), (80, 58), (128, 62), (176, 58), (232, 40)], 8), (40, 30, 50), 1.4); ep_lanternes(sc, ((44, 62, (255, 224, 150)), (84, 72, (255, 176, 130)), (128, 76, (255, 232, 160)), (172, 72, (200, 220, 255)), (212, 62, (255, 200, 140))))
    t.forme(lisse_ouvert([(-6, 126), (70, 120), (180, 120), (262, 126)], 8) + [(262, 210), (-6, 210)], (44, 70, 78), contour=None); t.lueur(ellipse_pts(128, 150, 90, 24, 40), (255, 190, 110), 30, .6)
    f = lambda n: RI_K[n]                                                                                                                                        # noqa: E731
    gt_un(t, 137, 136, 36, RI_K["karia"]); gt_un(t, 146, 136, 33, EP_MERE)                                                                                              # derrière, ils dansent déjà
    for x, y, r, g, l, rire, inc in ((66, 122, 10, f("leo"), 0, True, -.1), (90, 120, 9.6, f("elina"), .7, True, .1), (116, 118, 10, f("kael"), 0, True, 0), (168, 118, 10, f("elior"), .4, False, -.05), (191, 118, 10, RI_LF, .5, True, .08), (214, 112, 11, f("chaos"), .4, True, .06)):
        t.forme(lisse([(x - 13, 162), (x - 12, y + r * 1.8), (x - 5, y + r * 1.1), (x + 5, y + r * 1.1), (x + 12, y + r * 1.8), (x + 13, 162)], 7), g[0], contour=O, ep=1.4); ri_tete(t, x, y, r, g[1], l, rire, (236, 208, 200) if g is f("chaos") else (248, 224, 210), inc)
    t.forme(lisse([(40, 160), (38, 136), (43, 126), (42, 112), (50, 106), (57, 113), (56, 126), (61, 137), (60, 160)], 8), (70, 54, 112), contour=None, opacite=.62)      # l'ombre à côté de Léo
    t.forme([(28, 146), (228, 146), (240, 172), (16, 172)], (246, 244, 250), contour=O, ep=1.8); t.forme([(16, 172), (240, 172), (240, 186), (16, 186)], (214, 214, 232), contour=O, ep=1.6); [t.trait(lisse_ouvert([(24 + q * 24, 180), (30 + q * 24, 176), (36 + q * 24, 180), (42 + q * 24, 178)], 5), (90, 140, 220), 1.5) for q in range(9)]      # la nappe d'Elior : neuf vagues
    for q in range(11): x = 36 + q * 18.4; t.forme(lisse([(x - 6, 153), (x + 6, 153), (x + 3.4, 160), (x - 3.4, 160)], 5), ((90, 130, 200), (120, 170, 110), (224, 150, 80))[q % 3] if q < 9 else (240, 236, 226), contour=O, ep=1)
    for q in range(6): t.forme(ellipse_pts(128, 166 - q * 2.6, 13, 3.4, 26), (246, 200, 112) if q % 2 else (232, 176, 90), contour=(170, 110, 60), ep=.8)
    t.forme(lisse([(182, 170), (184, 160), (206, 163), (208, 170)], 5), (250, 236, 220), contour=O, ep=1.1); t.trait([(186, 163), (204, 165)], (220, 110, 120), 2)      # le gâteau, affaissé d'un côté
    vignette(t, .26); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


def epi_porte():
    """La dernière image : la porte est restée ouverte (PROPOSITION)."""
    sc = Scene(256, 4); t = sc.t; O = (20, 18, 44); degrade(sc, (14, 18, 58), (58, 54, 112)); etoiles(t, 120, 90, 1505); t.lueur(ellipse_pts(36, 30, 9, 9, 28), (220, 228, 255), 30, 1.1); t.forme(ellipse_pts(36, 30, 9, 9, 30), (250, 248, 232), contour=None)
    t.forme(lisse_ouvert([(-6, 112), (60, 104), (200, 104), (262, 112)], 8) + [(262, 210), (-6, 210)], (30, 44, 76), contour=None)
    for x, y, r in ((8, 96, 20), (30, 102, 15), (246, 94, 22), (222, 102, 15)): t.forme(ellipse_pts(x, y, r, r * .9, 28), (22, 34, 62), contour=None)
    ep_maison(t, 122, 112, .72, nuit=True)
    A = [(121, 112), (135, 112), (166, 192), (84, 192)]; t.lueur(A, (255, 206, 120), 12, .7); t.forme(A, (190, 160, 122), contour=None, opacite=.85); t.forme([(124, 112), (132, 112), (150, 192), (102, 192)], (236, 204, 148), contour=None, opacite=.8)      # la lumière descend jusqu'à la chaise
    for q in range(3): t.trait([(117 - q * 2, 113 + q * 2.6), (139 + q * 2, 113 + q * 2.6)], (120, 104, 130), 1.6)
    k, x, y = 1.0, 126, 190                                                                                                                                     # la chaise, tournée vers la maison ; personne dessus
    for s in (-1, 1): t.trait([(x + s * 15, y), (x + s * 13, y - 42)], (96, 64, 60), 3.2)
    for q in range(8): t.forme([(x - 13, y - 40 + q * 4), (x + 13, y - 40 + q * 4), (x + 13.2, y - 36 + q * 4), (x - 13.2, y - 36 + q * 4)], (176, 58, 74) if q % 2 else (236, 222, 206), contour=None)
    t.trait([(x - 15, y - 42), (x + 15, y - 42)], (120, 80, 70), 3.2); t.trait([(x - 14, y - 43.4), (x + 14, y - 43.4)], (255, 224, 160), 1.2)
    rnd = random.Random(1506); [t.trait([(a, b), (a + rnd.uniform(-1.5, 1.5), b - rnd.uniform(3, 7))], (46, 66, 96), 1.1) for a, b in ((rnd.uniform(0, 256), rnd.uniform(126, 196)) for _ in range(150)) if abs(a - 126) > 26 + (b - 112) * .35]
    vignette(t, .28); return sc, dict(pan=0, particules=PART_ETINCELLES, pulse=1)


CINEMATIQUES += [("epi_" + n, globals()["epi_" + n], "Épilogue : %s (PROPOSITION)" % d) for n, d in (("danse", "un, deux, trois"), ("route", "un an après"), ("cachette", "moi, je compte"), ("diner", "onze bols"), ("porte", "la porte ouverte"))]


def generer(seulement=None):
    resultats = []
    for nom, f, legende in CINEMATIQUES:
        if seulement and nom not in seulement:
            continue
        sc, params = f()
        W, data, pal, apercu = convertir(sc)
        resultats.append((nom, legende, W, data, pal, apercu, params))
        print("  cinématique :", nom, file=sys.stderr)
    return resultats


def ecrire(resultats):
    c = ["// Généré automatiquement par outils/cinematiques.py — ne pas modifier",
         '#include "cinematiques.h"', ""]
    for i, (nom, leg, W, data, pal, ap, prm) in enumerate(resultats):
        c.append("static const unsigned short cine_pal_%d[256] = { %s };" % (
            i, ", ".join("0x%04X" % rgb15(x) for x in pal)))
        # v0.20 : l'image va dans NitroFS (nitrofs/cine/NOM.bin), lue au moment voulu
        import assets
        os.makedirs(os.path.join(RACINE, "nitrofs", "cine"), exist_ok=True)
        assets.ecrire_si_change(os.path.join(RACINE, "nitrofs", "cine", nom + ".bin"), bytes(data))
    c.append("const CinematiqueDonnees cinematiques[%d] = {" % len(resultats))
    for i, (nom, leg, W, data, pal, ap, prm) in enumerate(resultats):
        c.append('    { "%s", %d, "nitro:/cine/%s.bin", cine_pal_%d, %d, %d, %d },' % (
            nom, W, nom, i, prm["pan"], prm["particules"], prm["pulse"]))
    c += ["};", "const int cinematiques_nb = %d;" % len(resultats)]
    h = ["// Généré automatiquement par outils/cinematiques.py — ne pas modifier",
         "#pragma once", "",
         "enum { PART_AUCUNE, PART_AMES, PART_OMBRES, PART_RUNES, PART_POUSSIERE, PART_ETINCELLES, PART_PLUIE };",
         "typedef struct {",
         "    const char *nom;",
         "    int largeur;                 // 256, ou plus pour un panoramique",
         "    const char *fichier;         // v0.20 : image dans NitroFS (largeur x 192, 8 bits)",
         "    const unsigned short *palette; // 0-223 : image, 224-255 : lueurs animées",
         "    int panoramique, particules, pulsation;",
         "} CinematiqueDonnees;",
         "extern const CinematiqueDonnees cinematiques[];",
         "extern const int cinematiques_nb;"]
    import assets
    assets.ecrire_si_change(os.path.join(GEN, "cinematiques.c"), "\n".join(c) + "\n")
    assets.ecrire_si_change(os.path.join(GEN, "cinematiques.h"), "\n".join(h) + "\n")
    planche(resultats)


def planche(resultats):
    Z = 2
    marge = 30
    W = 2 * (320 * Z) + 3 * 16
    lignes = (len(resultats) + 1) // 2
    im = Image.new("RGB", (W, lignes * (H * Z + marge + 16) + 16), (24, 24, 34))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    for i, (nom, leg, Wc, data, pal, ap, prm) in enumerate(resultats):
        x = 16 + (i % 2) * (320 * Z + 16)
        y = 16 + (i // 2) * (H * Z + marge + 16)
        im.paste(ap.resize((Wc * Z, H * Z), Image.NEAREST), (x, y))
        d.text((x, y + H * Z + 6), leg, font=f, fill=(250, 220, 90))
    im.save(os.path.join(RACINE, "conception", "cinematiques_v0.10.png"))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "essai":
        res = generer(sys.argv[2:] or None)
        for (nom, leg, W, data, pal, ap, prm) in res:
            ap.resize((W * 3, H * 3), Image.NEAREST).save("/tmp/cine_%s.png" % nom)
    else:
        h = hashlib.sha1()
        for f in ("cinematiques.py", "dessin.py", "portraits.py", "personnages.py"):
            h.update(open(os.path.join(ICI, f), "rb").read())
        marque = os.path.join(GEN, "cinematiques.empreinte")
        if (os.path.exists(marque) and open(marque).read() == h.hexdigest()
                and os.path.exists(os.path.join(GEN, "cinematiques.c"))
                and os.path.exists(os.path.join(RACINE, "nitrofs", "cine"))
                and len(os.listdir(os.path.join(RACINE, "nitrofs", "cine"))) == len(CINEMATIQUES)):
            sys.exit(0)
        ecrire(generer())
        open(marque, "w").write(h.hexdigest())

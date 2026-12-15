#!/usr/bin/env python3
"""Chapitre 2 — DIMENSION 1 : l'Archipel Suspendu (cartes/dim1_*.txt), 30 cartes.

Ce qui vient de DidiKaria :
  - après les 5 laboratoires, le groupe sauve 5 dimensions ; dès l'arrivée dans la première,
    Nox contrôle Chaos ; à la fin du chapitre on récupère Chaos (conception/chapitre2.md) ;
  - 30 cartes par dimension ; les thèmes proposés ont été validés (« Oui », 15/12/2026) ;
  - la magie de Nox est VIOLETTE : les yeux de Chaos contrôlé deviennent violets (règle des yeux) ;
  - Nox prend le contrôle de Chaos avec SES PROPRES POUVOIRS (ceux de Nox).
PROPOSITION (tout le reste) : les Ailés, Aëlle, la Doyenne Céleste, Plume, la pierre de vent,
les girouettes, les zones, les épreuves, le Héraut d'ombre (une forme d'ombre créée par la
magie de Nox : Nox n'a ni alliés ni serviteurs).
"""
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from labo_commun import _proteges  # noqa: E402

M = {"prefixe": "dim1_", "titre": "Chapitre 2 — Dimension 1", "lieu": "Archipel Suspendu",
     "outil": "construire_dimension1.py", "ambiance": "poussiere"}
T = "archipel"
CARTES = []


def C(court, num, titre, lieu, w, h, iles, village=False):
    """iles : [(cx, cy, rx, ry, relie)] ; relie=False : île séparée (un pont s'ouvrira plus tard)."""
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles
    c.village = village
    c.ponts_cond = []
    CARTES.append(c)
    return c


# ---------------------------------------------------------------------------
# Terrain : des îles dans le ciel, reliées par des chemins et des ponts de nuages
# ---------------------------------------------------------------------------
def _ile(gr, cx, cy, rx, ry, rnd):
    a1, a2 = rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
    for y in range(1, gr.h - 1):
        for x in range(1, gr.w - 1):
            dx, dy = (x - cx) / rx, (y - cy) / ry
            ang = math.atan2(dy, dx)
            r = 1 + 0.13 * math.sin(3 * ang + a1) + 0.08 * math.sin(5 * ang + a2)
            if dx * dx + dy * dy <= r * r:
                gr[x, y] = ","


def _chemin(gr, a, b, horiz_d_abord=True):
    (x, y), (tx, ty) = a, b
    etapes = []
    if horiz_d_abord:
        while x != tx:
            x += 1 if tx > x else -1; etapes.append((x, y))
        while y != ty:
            y += 1 if ty > y else -1; etapes.append((x, y))
    else:
        while y != ty:
            y += 1 if ty > y else -1; etapes.append((x, y))
        while x != tx:
            x += 1 if tx > x else -1; etapes.append((x, y))
    for (x, y) in [a] + etapes:
        if gr[x, y] == "~":
            gr[x, y] = "="
        elif gr[x, y] == ",":
            gr[x, y] = ":"


def terrain(c):
    rnd = random.Random(sum(map(ord, c.nom)))
    gr = c.gr
    gr.rect(0, 0, c.w - 1, c.h - 1, "~")
    for (cx, cy, rx, ry, _) in c.iles:
        _ile(gr, cx, cy, rx, ry, rnd)
    centres = [(int(cx), int(cy)) for (cx, cy, _, _, _) in c.iles]
    for k, (cx, cy, rx, ry, relie) in enumerate(c.iles[1:], 1):
        if relie:
            _chemin(gr, centres[0], centres[k], rnd.random() < 0.5)
    # chaque passage rejoint l'île la plus proche
    for t in c.taillages:
        if t[0] != "passage":
            continue
        _, x, y, ix, iy, _ = t
        k = min(range(len(centres)), key=lambda i: abs(centres[i][0] - ix) + abs(centres[i][1] - iy))
        _chemin(gr, (ix, iy), centres[k], horiz_d_abord=(x in (0, c.w - 1)))
    # les ponts qui n'apparaîtront qu'avec un drapeau
    for (cases, drapeau, ch) in c.ponts_cond:
        # le pont s'allonge jusqu'à toucher la terre des deux côtés ; seules les cases de ciel changent
        (x0, y0), (x1, y1) = cases[0], cases[-1]
        dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
        while 0 < x0 - dx < c.w - 1 and 0 < y0 - dy < c.h - 1 and gr[x0 - dx, y0 - dy] == "~":
            x0 -= dx; y0 -= dy
        while 0 < x1 + dx < c.w - 1 and 0 < y1 + dy < c.h - 1 and gr[x1 + dx, y1 + dy] == "~":
            x1 += dx; y1 += dy
        ligne = [(x0 + k * dx, y0 + k * dy) for k in range(max(abs(x1 - x0), abs(y1 - y0)) + 1)]
        cases = [(x, y) for (x, y) in ligne if gr[x, y] in "~=:"]
        for (x, y) in cases:
            gr[x, y] = "~"
            c.ouvrir.append((x, y, ch))
            c.l("si %s tuile %d %d %s" % (drapeau, x, y, ch))


def pont_cond(c, a, b, drapeau, ch="="):
    """Un pont (ligne droite de a à b) qui n'apparaît qu'avec `drapeau`."""
    (x0, y0), (x1, y1) = a, b
    cases = [(x, y) for x in range(min(x0, x1), max(x0, x1) + 1) for y in range(min(y0, y1), max(y0, y1) + 1)]
    c.ponts_cond.append((cases, drapeau, ch))


def orner(c):
    """Arbres, arbustes, rochers, lanternes et fleurs ; jamais sur un chemin ni devant un passage."""
    rnd = random.Random(sum(map(ord, c.nom)) * 7)
    gr = c.gr
    c.tailler()
    for ligne in c.L:
        m = re.match(r"(?:si_pas \S+ |si \S+ )*(?:rencontre|pnj \S+ \S+) (\d+) (\d+)", ligne)
        if m:
            c.cibles.append((int(m.group(1)), int(m.group(2)), "rencontre/pnj"))
    assert c._accessible(), c.nom
    interdit = _proteges(c)
    terre = [(x, y) for y in range(1, c.h - 1) for x in range(1, c.w - 1) if gr[x, y] == ","]
    rnd.shuffle(terre)
    choix = "AAaaarl" if not c.village else "Aalp"
    for (x, y) in terre:
        if (x, y) in interdit or gr[x, y] != ",":
            continue
        voisins = [gr[x + dx, y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        bord = any(v == "~" for v in voisins)
        if rnd.random() < (0.16 if bord else 0.09):
            gr[x, y] = rnd.choice(choix)
            if not c._accessible():
                gr[x, y] = ","
        elif rnd.random() < 0.12:
            gr[x, y] = rnd.choice(".f.")


def chaos_violet(c):
    """Chaos contrôlé : ses yeux prennent la couleur de la magie de Nox (violet) sur cette carte."""
    c.chaos_violet = True


# ---------------------------------------------------------------------------
# Les 30 cartes
# ---------------------------------------------------------------------------
porte = C("porte", 1, "La Porte d'arrivée", "Île du Seuil", 26, 20, [(13, 10, 9, 7, True)])
falaise = C("falaise", 2, "Les Falaises du Seuil", "Falaises du Seuil", 28, 20,
            [(8, 10, 6, 6, True), (20, 9, 6, 6, True)])
pont = C("pont", 3, "Le Pont des Nuages", "Pont des Nuages", 30, 16, [(5, 8, 4, 5, True), (25, 8, 4, 5, True)])
belvedere = C("belvedere", 4, "Le Belvédère", "Belvédère", 26, 20, [(13, 10, 10, 7, True)])
entree = C("bourg_entree", 5, "L'Entrée du Bourg-des-Vents", "Entrée du bourg", 26, 20,
           [(13, 10, 10, 7, True)], village=True)
place = C("place", 6, "La Place des Vents", "Place des Vents", 30, 22, [(15, 11, 12, 8, True)], village=True)
marche = C("marche", 7, "Le Marché suspendu", "Marché suspendu", 28, 20, [(14, 10, 11, 7, True)], village=True)
moulins = C("moulins", 8, "La Colline des moulins", "Colline des moulins", 28, 20,
            [(14, 10, 11, 7, True)], village=True)
doyenne = C("doyenne", 9, "La Terrasse de la Doyenne", "Terrasse de la Doyenne", 26, 18,
            [(13, 9, 10, 6, True)], village=True)
port = C("port", 10, "Le Port des Vents", "Port des Vents", 30, 22,
         [(10, 11, 8, 8, True), (25, 11, 3, 5, False)], village=True)
brume = C("brume", 11, "Les Brumes basses", "Brumes basses", 28, 20, [(14, 10, 10, 7, True)])
ile_roc = C("ile_roc", 12, "L'Île du Rocher", "Île du Rocher", 24, 18, [(12, 9, 9, 6, True)])
ile_feu = C("ile_feu", 13, "L'Île du Fanal", "Île du Fanal", 24, 18, [(12, 9, 9, 6, True)])
epave = C("epave", 14, "L'Épave volante", "Épave volante", 26, 18, [(13, 9, 10, 6, True)])
ile_source = C("ile_source", 15, "L'Île de la Source", "Île de la Source", 24, 18, [(12, 9, 9, 6, True)])
ile_coupee = C("ile_coupee", 16, "L'Île coupée", "Île coupée", 26, 20,
               [(18, 10, 6, 7, True), (5, 10, 3, 4, False)])
c_entree = C("courants", 17, "L'Entrée des Courants", "Entrée des Courants", 26, 20, [(13, 10, 10, 7, True)])
rafales = C("rafales", 18, "Le Couloir des rafales", "Couloir des rafales", 28, 20,
            [(14, 15, 11, 4, True), (14, 5, 11, 3, False)])
volieres = C("volieres", 19, "Les Volières", "Volières", 28, 20, [(8, 10, 6, 7, True), (23, 10, 4, 6, False)])
ombres = C("ombres", 20, "Le Bosquet des ombres", "Bosquet des ombres", 26, 18,
           [(13, 13, 10, 4, True), (13, 4, 8, 2, False)])
serre = C("serre", 21, "La Serre des vents", "Serre des vents", 26, 18, [(13, 9, 10, 6, True)], village=True)
sommet = C("sommet", 22, "Le Sommet des Courants", "Sommet des Courants", 28, 20, [(14, 10, 10, 7, True)])
s_base = C("spirale", 23, "Le Pied de la Spirale", "Pied de la Spirale", 26, 20, [(13, 10, 10, 7, True)])
marches = C("marches", 24, "Les Marches du vent", "Marches du vent", 24, 22,
            [(12, 17, 8, 4, True), (12, 6, 8, 4, True)])
corniche = C("corniche", 25, "La Corniche", "Corniche", 28, 18, [(14, 9, 11, 5, True)])
porte_nid = C("porte_nid", 26, "La Porte du Nid", "Porte du Nid", 26, 20,
              [(13, 14, 10, 5, True), (13, 4, 6, 2, False)])
haut = C("haut_spirale", 27, "Le Haut de la Spirale", "Haut de la Spirale", 26, 20, [(13, 10, 10, 7, True)])
parvis = C("nid_parvis", 28, "Le Parvis du Nid", "Parvis du Nid", 28, 20, [(14, 10, 11, 7, True)])
sanct = C("nid_sanctuaire", 29, "Le Sanctuaire", "Sanctuaire du Nid", 24, 18, [(12, 9, 9, 6, True)])
coeur = C("nid_coeur", 30, "Le Cœur du Nid", "Cœur du Nid", 28, 22, [(14, 11, 11, 8, True)])

# --- les liens ----------------------------------------------------------------------------
relier(porte, "E", 9, falaise, "O", 9)
relier(falaise, "E", 9, pont, "O", 7)
relier(pont, "E", 7, belvedere, "O", 9)
relier(belvedere, "S", 12, entree, "N", 12)
relier(entree, "E", 9, place, "O", 10)
relier(place, "N", 14, doyenne, "S", 12)
relier(place, "E", 10, marche, "O", 9)
relier(place, "S", 14, port, "N", 9)
relier(marche, "E", 9, moulins, "O", 9)
relier(moulins, "N", 13, c_entree, "S", 12)
relier(port, "S", 9, brume, "N", 13)
relier(port, "E", 10, s_base, "O", 9)
relier(brume, "O", 9, ile_roc, "E", 8)
relier(brume, "E", 9, ile_feu, "O", 8)
relier(brume, "S", 13, epave, "N", 12)
relier(epave, "S", 12, ile_source, "N", 11)
relier(epave, "O", 8, ile_coupee, "E", 9)
relier(c_entree, "N", 12, rafales, "S", 13)
relier(rafales, "N", 13, volieres, "S", 9)
relier(volieres, "E", 9, ombres, "O", 12)
relier(ombres, "N", 12, serre, "S", 12)
relier(serre, "E", 8, sommet, "O", 9)
relier(s_base, "N", 12, marches, "S", 11)
relier(marches, "N", 11, corniche, "O", 8)
relier(corniche, "E", 8, porte_nid, "S", 12)
relier(porte_nid, "N", 12, haut, "S", 12)
relier(haut, "N", 12, parvis, "S", 13)
relier(parvis, "N", 13, sanct, "S", 11)
relier(sanct, "N", 11, coeur, "S", 13)

# --- ponts qui apparaissent -----------------------------------------------------------------
pont_cond(port, (19, 11), (21, 11), "girouettes_ok")       # le grand pont vers la Spirale
pont_cond(port, (19, 12), (21, 12), "girouettes_ok")
pont_cond(ile_coupee, (9, 10), (11, 10), "jamais_d1", "=")   # la passerelle cassée (on passe par le portail)
pont_cond(rafales, (14, 9), (14, 11), "courant_egide")
pont_cond(volieres, (16, 10), (17, 10), "courant_provoc")
pont_cond(ombres, (13, 7), (13, 8), "courant_ombre")
pont_cond(porte_nid, (13, 7), (13, 8), "courants_ok")

for _c in CARTES:                     # le terrain d'abord, les objets ensuite
    terrain(_c)

# --- arrivée par la machine d'Angel ---------------------------------------------------------
porte.entree("machine", 13, 10, "haut")
porte.depart = (13, 10)
porte.debut.append("au_chargement d1_arrivee")
porte.l("si_pas d1_chaos_parti pnj chaos P_CHAOS 13 6 bas parler d1_chaos_parle")
porte.l("panneau 6 7 d1_porte_reste")
porte[6, 7] = "{"
porte.piece("Île du Seuil", 13, 10)

falaise.l("rencontre 20 8 d1_plumes")
falaise.piece("Falaises du Seuil", 8, 10)
pont.l("rencontre 25 9 d1_rafales")
pont.piece("Pont des Nuages", 15, 8)
belvedere.l("pnj aelle P_HABITANT 15 8 bas parler d1_aelle_belvedere")
belvedere.debut.append("au_chargement d1_belvedere_ev")
belvedere.piece("Belvédère", 13, 10)

# --- le Bourg-des-Vents --------------------------------------------------------------------
for c, maisons in ((entree, ((6, 6), (19, 6), (7, 14))), (place, ((7, 6), (22, 6), (8, 15), (23, 16))),
                   (marche, ((6, 6), (21, 14))), (moulins, ()), (doyenne, ((7, 6),)), (port, ((5, 6),)),
                   (serre, ((6, 6),))):
    for (x, y) in maisons:
        c[x, y] = "h"
entree.l("pnj garde P_HABITANT 15 12 gauche parler d1_garde")
entree.piece("Entrée du bourg", 13, 10)
place[15, 11] = "G"
place.l("panneau 15 11 d1_girouette_place",
        "pnj plume_enfant P_HABITANT 11 13 droite parler d1_enfant",
        "pnj ancien P_HABITANT 19 9 bas parler d1_ancien")
place.debut.append("au_chargement d1_place_ev")
place.piece("Place des Vents", 15, 14)
for x in (8, 11, 14, 17, 20):
    marche[x, 7] = "}"
marche.l("pnj marchande P_HABITANT 11 9 haut parler d1_marchande",
         "pnj tisseur P_HABITANT 18 9 haut parler d1_tisseur",
         "panneau 14 7 d1_etal")
marche.piece("Marché suspendu", 14, 11)
for (x, y) in ((7, 6), (13, 5), (20, 6), (9, 14), (19, 14)):
    moulins[x, y] = "W"
moulins.l("panneau 13 5 d1_moulin", "pnj meunier P_HABITANT 15 9 bas parler d1_meunier")
moulins.piece("Colline des moulins", 14, 10)
doyenne[13, 5] = "n"
doyenne.l("pnj doyenne P_HABITANT 13 7 bas parler d1_doyenne_parle", "panneau 13 5 d1_nid_doyenne")
doyenne.debut.append("au_chargement d1_doyenne_ev")
doyenne.piece("Terrasse de la Doyenne", 13, 10)
port.l("pnj passeur P_HABITANT 13 8 droite parler d1_passeur", "panneau 15 13 d1_grand_pont")
port[15, 13] = "p"
port.piece("Port des Vents", 10, 11)

# --- les Îles basses : quatre girouettes ----------------------------------------------------
brume.l("rencontre 9 12 d1_plumes", "rencontre 19 7 d1_mix")
brume.debut.append("au_chargement d1_brume_ev")
brume.piece("Brumes basses", 14, 10)
ile_roc[8, 6] = "G"; ile_roc[8, 8] = "r"
ile_roc.l("roc d1roc 8 8 d1_g_roc", "si roc_d1roc tuile 8 8 ,", "panneau 8 6 d1_girouette_cassee")
ile_roc.ouvrir.append((8, 8, ","))
ile_roc.voir(8, 9, "rocher")
ile_roc.piece("Île du Rocher", 12, 10)
ile_feu[12, 5] = "G"; ile_feu[9, 7] = "<"
ile_feu.l("brasero d1feu 9 7 d1_g_feu", "si brasero_d1feu tuile 9 7 >", "panneau 12 5 d1_girouette_cassee")
ile_feu.voir(9, 8, "fanal")
ile_feu.l("rencontre 16 11 d1_rafales")
ile_feu.piece("Île du Fanal", 12, 10)
epave[13, 6] = "x"; epave[12, 6] = "x"; epave[14, 6] = "x"
epave.l("panneau 13 6 d1_epave", "coffre d1_c_epave 19 11 d1_coffre Plume de vent")
epave[19, 11] = "c"
epave.voir(19, 11, "coffre")
epave.l("rencontre 7 11 d1_plumes")
epave.piece("Épave volante", 13, 9)
ile_source[12, 6] = "G"; ile_source[9, 8] = "{"
ile_source.l("source d1src 9 8 d1_g_source", "panneau 12 6 d1_girouette_cassee",
             "pnj plume P_HABITANT 15 9 gauche parler d1_plume_blesse")
ile_source.voir(9, 9, "source")
ile_source.piece("Île de la Source", 12, 10)
ile_coupee[5, 9] = "G"
ile_coupee[14, 10] = "@"; ile_coupee[6, 11] = "@"
ile_coupee.l("portail d1p 14 10", "portail d1p 6 11", "si portail_d1p tuile 14 10 &", "si portail_d1p tuile 6 11 &",
             "examiner 5 9 d1_g_portail", "panneau 14 13 d1_passerelle")
ile_coupee[14, 13] = "p"
ile_coupee.voir(14, 10, "portail"); ile_coupee.voir(6, 11, "portail")
ile_coupee.piece("Île coupée", 18, 12)

# --- le Jardin des Courants ------------------------------------------------------------------
c_entree.l("rencontre 18 8 d1_rafales")
c_entree.debut.append("au_chargement d1_courants_ev")
c_entree.piece("Entrée des Courants", 13, 12)
rafales[14, 13] = "{"
rafales.l("egide d1eg 14 13 d1_c_egide", "panneau 6 14 d1_rafale_panneau")
rafales[6, 14] = "p"
rafales.voir(14, 14, "pupitre")
rafales.piece("Couloir des rafales", 14, 16)
volieres[12, 10] = "n"
volieres.l("provoc d1pv 12 10 d1_c_provoc", "si provoc_d1pv tuile 12 10 ,")
volieres.ouvrir.append((12, 10, ","))
volieres.voir(11, 10, "nid")
volieres.l("rencontre 7 14 d1_plumes")
volieres.piece("Volières", 9, 10)
ombres.l("ombre d1om 9 13 d1_c_ombre", "pnj enfant_ombre P_HABITANT 17 13 gauche parler d1_petit_aile")
ombres.voir(9, 14, "ombre")
ombres.piece("Bosquet des ombres", 13, 14)
serre.l("panneau 6 6 d1_serre_note", "coffre d1_c_serre 20 12 d1_coffre Plume de vent",
        "pnj jardiniere P_HABITANT 13 7 bas parler d1_jardiniere")
serre[20, 12] = "c"
serre.voir(20, 12, "coffre")
serre.piece("Serre des vents", 13, 10)
sommet.debut.append("au_chargement d1_sommet_ev")
sommet.l("si_pas d1_sommet_vu pnj chaos P_CHAOS 19 8 gauche parler d1_chaos_sommet")
chaos_violet(sommet)
sommet.piece("Sommet des Courants", 14, 10)

# --- la Spirale et le Nid --------------------------------------------------------------------
s_base.l("rencontre 13 6 d1_mix")
s_base.debut.append("au_chargement d1_spirale_ev")
s_base.piece("Pied de la Spirale", 13, 12)
marches.l("rencontre 12 16 d1_rafales")
marches.piece("Marches du vent", 12, 17)
corniche.debut.append("au_chargement d1_corniche_ev")
corniche.l("si_pas d1_corniche_vu pnj chaos P_CHAOS 20 9 gauche parler d1_chaos_corniche")
chaos_violet(corniche)
corniche.l("rencontre 9 10 d1_mix")
corniche.piece("Corniche", 14, 9)
porte_nid.l("panneau 10 13 d1_porte_nid")
porte_nid[10, 13] = "{"
porte_nid.piece("Porte du Nid", 13, 15)
haut.l("rencontre 13 7 d1_plumes", "rencontre 8 12 d1_rafales")
haut.piece("Haut de la Spirale", 13, 12)
for (x, y) in ((8, 6), (20, 6), (8, 14), (20, 14)):
    parvis[x, y] = "l"
parvis.debut.append("au_chargement d1_parvis_ev")
parvis.piece("Parvis du Nid", 14, 10)
sanct[12, 5] = "{"
sanct.l("panneau 12 5 d1_sanctuaire", "si_pas d1_fini pnj chaos P_CHAOS 15 8 gauche parler d1_chaos_sanct")
chaos_violet(sanct)
sanct.debut.append("au_chargement d1_sanct_ev")
sanct.piece("Sanctuaire", 12, 10)
coeur[14, 5] = "{"; coeur[13, 5] = "n"; coeur[15, 5] = "n"
coeur.l("si_pas d1_heraut rencontre 14 10 d1_heraut d1_apres_heraut",
        "examiner 14 5 d1_pierre_ev", "si d1_fini pnj aelle P_HABITANT 17 12 gauche parler d1_aelle_fin")
coeur.voir(14, 6, "pierre de vent")
coeur.l("si d1_fini tuile 17 13 Y", "si d1_fini sortie 17 13 dim2_lisiere nid")   # v0.32 : la porte de lumière
coeur.voir(17, 13, "porte vers la dimension 2")
coeur.piece("Cœur du Nid", 14, 12)

# =============================================================================
# Événements
# =============================================================================
ev("""== d1_arrivee
sort P_CHAOS violet
si_pas d1_chaos_parti
attendre 20
cinematique archipel_vue
dialogue d1_arrivee
fin_cinematique
dialogue d1_chaos_1
cinematique chaos_controle
dialogue d1_chaos_controle
fin_cinematique
dialogue d1_chaos_2
flash
cacher chaos
drapeau d1_chaos_parti
secousse 20
dialogue d1_apres
sauvegarder""")
ev("""== d1_belvedere_ev
si_pas d1_aelle_vue
attendre 10
dialogue d1_aelle_rencontre
drapeau d1_aelle_vue""")
ev("""== d1_place_ev
si_pas d1_place_vue
attendre 10
dialogue d1_place
drapeau d1_place_vue""")
ev("""== d1_doyenne_ev
si_pas d1_doyenne_vue
attendre 10
dialogue d1_doyenne
drapeau d1_doyenne_vue""")
ev("""== d1_brume_ev
si_pas d1_brume_vue
attendre 10
dialogue d1_brume
drapeau d1_brume_vue""")
ev("""== d1_courants_ev
si_pas d1_courants_vus
attendre 10
dialogue d1_courants
drapeau d1_courants_vus""")
for qui in ("roc", "feu", "source", "portail"):
    ev("""== d1_g_%s
arreter_si girouette_%s
flash
drapeau girouette_%s
dialogue d1_girouette_%s
arreter_si_moins girouette_ 4
arreter_si girouettes_ok
drapeau girouettes_ok
secousse 12
dialogue d1_girouettes_ok""" % (qui, qui, qui, qui))
for (qui, cases) in (("egide", ((14, 9), (14, 10), (14, 11))), ("provoc", ((16, 10), (17, 10))),
                     ("ombre", ((13, 7), (13, 8)))):
    ouvre = "".join("tuile %d %d =\n" % xy for xy in cases)
    ev("""== d1_c_%s
flash
%sdrapeau courant_%s
dialogue d1_courant_%s
arreter_si_moins courant_ 3
arreter_si courants_ok
drapeau courants_ok
dialogue d1_courants_ok""" % (qui, ouvre, qui, qui))
ev("""== d1_sommet_ev
sort P_CHAOS violet
si_pas d1_sommet_vu
attendre 10
dialogue d1_sommet
cacher chaos
drapeau d1_sommet_vu""")
ev("""== d1_spirale_ev
si_pas d1_spirale_vue
attendre 10
dialogue d1_spirale
drapeau d1_spirale_vue""")
ev("""== d1_corniche_ev
sort P_CHAOS violet
si_pas d1_corniche_vu
attendre 10
dialogue d1_corniche
flash
cacher chaos
drapeau d1_corniche_vu""")
ev("""== d1_parvis_ev
si_pas d1_parvis_vu
attendre 10
dialogue d1_parvis
drapeau d1_parvis_vu""")
ev("""== d1_sanct_ev
sort P_CHAOS violet
si_pas d1_sanct_vu
attendre 10
dialogue d1_sanct
drapeau d1_sanct_vu""")
ev("""== d1_apres_heraut
drapeau d1_heraut
dialogue d1_heraut_vaincu
dialogue d1_pierre_rendue
flash
secousse 20
dialogue d1_chaos_fuite
drapeau d1_fini
sauvegarder
dialogue d1_fin_version""")
ev("== d1_pierre_ev\ndialogue_selon d1_fini d1_pierre_apres d1_pierre")

if __name__ == "__main__":
    for c in CARTES:
        orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(20, "Dimension 1", M["outil"])
    print("dimension 1 :", n, "cartes")

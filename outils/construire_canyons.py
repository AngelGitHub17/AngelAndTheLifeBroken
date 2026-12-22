#!/usr/bin/env python3
"""Chapitre 3 — MONDE 6 : les Canyons Rouges (cartes/canyons_*.txt), 30 cartes.

De DidiKaria : le thème et l'ordre des 6 mondes (validés le 16/12/2026) : des falaises rouges et
des ponts de corde, un peuple de nomades qui suit le vent ; une clé de la Geôle d'Obsidienne par
monde ; Léo parle à ses frères et à leurs alliés par le lien mental (sa fiche).
PROPOSITION (le reste) : Haltevent, le camp des nomades ; Nahia qui guide la caravane, Oren le
fabricant de cerfs-volants et Milo ; le vent qui tourne en rond depuis que Nox a planté la sixième
clé dans la Flûte de pierre ; les couloirs de vent et leurs cloches ; le Champ des cerfs-volants ;
le Vautour noir et le Cyclone d'ombre.

Le plan est en étoile (contrairement aux cinq autres mondes) : du Carrefour des vents partent
quatre branches, à faire dans l'ordre qu'on veut.
Couloirs de vent (source/exploration.c, vent_en) : N haut, R bas, C droite, P gauche.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire, BLOQUANT  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402

M = {"prefixe": "canyons_", "titre": "Chapitre 3 — Monde 6", "lieu": "Canyons Rouges",
     "outil": "construire_canyons.py", "ambiance": "vent"}
T = "canyon"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None, decor="AAaarrW", mur=False):
    """mur=True : le fond d'un canyon (falaises autour) ; sinon, un plateau au-dessus du ravin."""
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond, c.mur = False, [], mur
    c.choix_decor = decor
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = []
    for k in range(larg):
        for p in (1, 2):
            if cote == "E": cases.append((c.w - 1 - p, pos + k))
            elif cote == "O": cases.append((p, pos + k))
            elif cote == "N": cases.append((pos + k, p))
            else: cases.append((pos + k, c.h - 1 - p))
    c.ponts_cond.append((cases, drapeau, "=", False))


def epreuve(c, ligne, ev_id, drapeau, scene):
    c.l(ligne)
    EVENTS_PORTES.append((ev_id, drapeau, c, scene))


# ---------------------------------------------------------------------------
# Les 30 cartes
# ---------------------------------------------------------------------------
CAMP, FLUTE = "aalln", "rrlZ"
corniche = C("corniche", 1, "La Corniche", "Corniche")
sentier = C("sentier_rouge", 2, "Le Sentier rouge", "Sentier rouge", 28, 18, mur=True)
ponts = C("ponts_corde", 3, "Les Ponts de corde", "Ponts de corde", 30, 18, [(15, 9, 4, 4, True), (6, 9, 4, 5, True), (24, 9, 4, 5, True)])
hub = C("carrefour", 4, "Le Carrefour des vents", "Carrefour des vents", 30, 22)
camp = C("camp", 5, "Haltevent, le camp", "Haltevent", 30, 22, decor=CAMP, mur=True)
tentes = C("tentes", 6, "Haltevent, les tentes", "Haltevent, les tentes", 28, 18, decor=CAMP, mur=True)
marche = C("marche", 7, "Haltevent, le marché", "Haltevent, le marché", 26, 18, decor=CAMP, mur=True)
nahia = C("tente_nahia", 8, "La Tente de Nahia", "Tente de Nahia", 24, 18, decor="lln", mur=True)
oren = C("atelier_oren", 9, "L'Atelier d'Oren", "Atelier d'Oren", 24, 18, decor="nnl", mur=True)
ravin = C("ravin_echo", 10, "Le Ravin de l'Écho", "Ravin de l'Écho", 30, 16, [(9, 8, 7, 5, True), (22, 8, 6, 5, True)])
mesa = C("mesa_basse", 11, "La Mesa basse", "Mesa basse", 28, 20)
vent_1 = C("couloir_vent_1", 12, "Les Couloirs de vent I", "Couloirs de vent I", 24, 18)
grotte = C("grotte_braises", 13, "La Grotte aux braises", "Grotte aux braises", 26, 18, decor="rrW", mur=True)
oasis = C("oasis", 14, "L'Oasis cachée", "Oasis cachée", 26, 18, decor="AAaaa", mur=True)
arche = C("grande_arche", 15, "La Grande Arche", "Grande Arche", 28, 18, [(8, 9, 6, 6, True), (21, 9, 5, 6, True)])
falaises = C("falaises_jumelles", 16, "Les Falaises jumelles", "Falaises jumelles", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
ombres = C("ombres_ravin", 17, "Les Ombres du ravin", "Ombres du ravin", 28, 20, mur=True)
cerfs = C("champ_cerfs", 18, "Le Champ des cerfs-volants", "Champ des cerfs-volants", 26, 18, decor="aa", mur=True)
vent_2 = C("couloir_vent_2", 19, "Les Couloirs de vent II", "Couloirs de vent II", 24, 18)
geants = C("os_geants", 20, "Les Os géants", "Os géants", 30, 20, decor="WWWar", mur=True)
tempete = C("tempete_sable", 21, "La Tempête de sable", "Tempête de sable", 28, 18, decor="rrW")
sentinelles = C("sentinelles", 22, "Les Sentinelles du vent", "Sentinelles du vent", 28, 18, mur=True)
pied = C("pied_flute", 23, "Le Pied de la Flûte de pierre", "Pied de la Flûte", 28, 20, decor="arr")
f_hall = C("flute_hall", 24, "La Flûte de pierre, l'embouchure", "Flûte, l'embouchure", 26, 18, decor=FLUTE, mur=True)
f_tuyaux = C("flute_tuyaux", 25, "La Flûte de pierre, les tuyaux", "Flûte, les tuyaux", 30, 16, [(7, 8, 5, 6, True), (22, 8, 5, 6, False)], decor=FLUTE)
f_spirale = C("flute_spirale", 26, "La Flûte de pierre, la spirale", "Flûte, la spirale", 28, 20, decor=FLUTE, mur=True)
f_anti = C("flute_antichambre", 27, "La Flûte de pierre, l'antichambre", "Flûte, l'antichambre", 26, 18, decor=FLUTE, mur=True)
f_coeur = C("flute_coeur", 28, "Le Cœur de la Flûte", "Cœur de la Flûte", 28, 22, decor="rl", mur=True)
nid = C("nid", 29, "Le Nid abandonné", "Nid abandonné", 22, 16, decor="Wa")
crete = C("crete_vents", 30, "La Crête des vents", "Crête des vents", 26, 20, decor="na")

relier(corniche, "E", 9, sentier, "O", 8)
relier(sentier, "E", 8, ponts, "O", 8)
relier(ponts, "E", 8, hub, "O", 10)
relier(hub, "N", 14, camp, "S", 14)              # au nord : le camp
relier(camp, "O", 10, tentes, "E", 8)
relier(camp, "E", 10, marche, "O", 8)
relier(camp, "N", 14, nahia, "S", 11)
relier(tentes, "N", 12, oren, "S", 11)
relier(hub, "E", 10, arche, "O", 8)              # à l'est : l'arche, les falaises, les cerfs-volants
relier(arche, "E", 8, falaises, "O", 9)
relier(falaises, "E", 9, ombres, "O", 9)
relier(ombres, "N", 13, cerfs, "S", 12)
relier(ombres, "E", 9, vent_2, "O", 8)
relier(hub, "S", 14, geants, "N", 14)            # au sud : les os géants, la tempête, la Flûte
relier(geants, "E", 9, nid, "O", 7)
relier(geants, "O", 9, ravin, "E", 7)            # à l'ouest des os : le ravin et la mesa
relier(ravin, "O", 7, mesa, "E", 9)
relier(mesa, "N", 13, vent_1, "S", 12)
relier(mesa, "S", 13, grotte, "N", 12)
relier(mesa, "O", 9, oasis, "E", 8)
relier(geants, "S", 14, tempete, "N", 13)
relier(tempete, "S", 13, sentinelles, "N", 13)
relier(sentinelles, "E", 8, pied, "O", 9)
relier(pied, "N", 13, f_hall, "S", 12)
relier(f_hall, "E", 8, f_tuyaux, "O", 7)
relier(f_tuyaux, "E", 7, f_spirale, "O", 9)
relier(f_spirale, "N", 13, f_anti, "S", 12)
relier(f_anti, "N", 12, f_coeur, "S", 13)

gate(arche, "E", 8, "roc_cyroc")
gate(ombres, "N", 13, "ombre_cyom")
gate(tempete, "S", 13, "egide_cyeg")
gate(sentinelles, "E", 8, "provoc_cypv")
gate(pied, "N", 13, "cy_flute_ouverte")
gate(f_anti, "N", 12, "cy_vautour_vaincu")
pont_cond(falaises, (13, 10), (14, 10), "jamais_cy", "=")

for c in CARTES:
    terrain(c)
    if c.mur:                                    # le fond du canyon : falaises au lieu du vide
        portes = {(x, y) for cases in c.ponts_resolus.values() for (x, y, _) in cases}
        for y in range(c.h):
            for x in range(c.w):
                if c[x, y] == "~" and (x, y) not in portes:
                    c[x, y] = "#"
                elif c[x, y] == "=":
                    c[x, y] = ":"
for c in (f_hall, f_tuyaux, f_spirale, f_anti, f_coeur, nahia, oren):
    for y in range(c.h):
        for x in range(c.w):
            if c[x, y] == ",":
                c[x, y] = "m"
    c.sol_orne = "m"


# ---------------------------------------------------------------------------
# Les couloirs de vent, et leur vérification
# ---------------------------------------------------------------------------
SENS = {"N": (0, -1), "R": (0, 1), "C": (1, 0), "P": (-1, 0)}
D4 = ((0, -1), (0, 1), (-1, 0), (1, 0))


def plate(c, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c[x, y] = ","


def vent(c, ch, cases):
    for (x, y) in cases:
        assert c[x, y] == "~", (c.nom, x, y, c[x, y])
        c[x, y] = ch


def verifier_vent(c, but, girouettes=()):
    """girouettes : [((x, y), a, b)] — la toucher change tous les vents a en b.
    De chaque état atteignable, on doit pouvoir sonner la cloche ET ressortir ; et sans se
    laisser porter par le vent, la cloche doit rester hors d'atteinte."""
    base = {(x, y): c[x, y] for y in range(c.h) for x in range(c.w)}

    def suivants(p, g, avec_vent=True):
        def ch(q):
            v = base.get(q, "#")
            for (a, b) in g:
                if v == a: v = b
            return v
        libre = lambda q: ch(q) not in BLOQUANT and (avec_vent or ch(q) not in SENS)   # noqa: E731
        if ch(p) in SENS:
            dx, dy = SENS[ch(p)]
            q = (p[0] + dx, p[1] + dy)
            if libre(q): return [(q, g)]
        out = [((p[0] + dx, p[1] + dy), g) for dx, dy in D4 if libre((p[0] + dx, p[1] + dy))]
        for ((gx, gy), a, b) in girouettes:
            if abs(gx - p[0]) + abs(gy - p[1]) == 1:
                out.append((p, ((a, b),)))
        return out

    def explorer(e0, **k):
        vus, f = {e0}, [e0]
        while f:
            for s in suivants(*f.pop(), **k):
                if s not in vus: vus.add(s); f.append(s)
        return vus

    pres = lambda p: abs(p[0] - but[0]) + abs(p[1] - but[1]) == 1    # noqa: E731
    e0 = (c.depart, ())
    tous = explorer(e0)
    assert any(pres(p) for p, _ in tous), c.nom + " : cloche impossible"
    assert not any(pres(p) for p, _ in explorer(e0, avec_vent=False)), c.nom + " : cloche sans le vent"
    for e in tous:
        a = explorer(e)
        assert any(pres(p) for p, _ in a), (c.nom, "coincé (cloche)", e)
        assert any(p == c.depart for p, _ in a), (c.nom, "coincé (sortie)", e)
    print(c.nom, ": vent vérifié,", len(tous), "états")


def ligne(a, b):
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0))
    return [(x0 + (x1 - x0) * k // max(n, 1), y0 + (y1 - y0) * k // max(n, 1)) for k in range(n + 1)]


for c in (vent_1, vent_2):
    for y in range(c.h):
        for x in range(c.w):
            c[x, y] = "~"

# I : entrée au sud, cloche au centre ; ouest, nord, est, puis retour vers le milieu
for r in ((10, 13, 14, 16), (3, 10, 6, 13), (3, 2, 7, 5), (17, 10, 20, 13), (16, 2, 20, 5), (10, 7, 13, 9)):
    plate(vent_1, *r)
vent(vent_1, "P", ligne((9, 13), (7, 13)))                                   # entrée -> ouest
vent(vent_1, "C", ligne((15, 13), (16, 13)))                                 # entrée -> est
vent(vent_1, "N", ligne((4, 9), (4, 6)))                                     # ouest -> nord-ouest
vent(vent_1, "C", ligne((8, 3), (15, 3)))                                    # nord-ouest -> nord-est
vent(vent_1, "R", ligne((18, 6), (18, 9)))                                   # nord-est -> est
vent(vent_1, "P", ligne((15, 5), (13, 5))); vent(vent_1, "R", ligne((12, 5), (12, 6)))    # nord-est -> cloche
vent(vent_1, "R", ligne((11, 10), (11, 12)))                                 # cloche -> entrée
vent(vent_1, "P", ligne((16, 11), (15, 11))); vent(vent_1, "R", ligne((14, 11), (14, 12)))   # est -> entrée
vent_1[11, 7] = "<"
vent_1.voir(11, 8, "cloche")
vent_1[10, 15] = "Z"
vent_1.l("examiner 11 7 cy_cloche1_ev", "panneau 10 15 cy_note_vent_1")
verifier_vent(vent_1, (11, 7))

# II : deux girouettes changent les vents d'est en vents d'ouest, et inversement
for r in ((1, 7, 5, 10), (10, 2, 13, 4), (10, 8, 13, 10), (10, 13, 13, 15), (18, 8, 21, 10), (18, 2, 21, 4), (18, 13, 21, 15)):
    plate(vent_2, *r)
for (a, b) in (((6, 9), (9, 9)), ((14, 9), (17, 9)), ((14, 3), (17, 3)), ((14, 14), (17, 14))):
    vent(vent_2, "C", ligne(a, b))
vent(vent_2, "R", ligne((11, 5), (11, 7)))                                   # cloche -> milieu
vent(vent_2, "R", ligne((10, 11), (10, 12))); vent(vent_2, "N", ligne((13, 12), (13, 11)))
vent(vent_2, "R", ligne((18, 11), (18, 12))); vent(vent_2, "N", ligne((21, 12), (21, 11)))
vent(vent_2, "N", ligne((19, 7), (19, 5))); vent(vent_2, "R", ligne((21, 5), (21, 7)))
vent_2[12, 2] = "<"; vent_2[2, 7] = "G"; vent_2[20, 15] = "G"; vent_2[4, 7] = "Z"
vent_2.voir(12, 3, "cloche"); vent_2.voir(2, 8, "girouette"); vent_2.voir(20, 14, "girouette")
vent_2.l("examiner 12 2 cy_cloche2_ev", "examiner 2 7 cy_gir_est_ev", "examiner 20 15 cy_gir_ouest_ev",
         "panneau 4 7 cy_note_vent_2")
verifier_vent(vent_2, (12, 2), [((2, 7), "P", "C"), ((20, 15), "C", "P")])
ev("== cy_gir_est_ev\nremplacer P C\nsecousse 6\ndialogue cy_gir_est")
ev("== cy_gir_ouest_ev\nremplacer C P\nsecousse 6\ndialogue cy_gir_ouest")
for k in (1, 2):
    ev("== cy_cloche%d_ev\narreter_si cy_cloche%d\ndrapeau cy_cloche%d\nflash\nsecousse 10\ndialogue cy_cloche_ok" % (k, k, k))

# dans la Flûte : un vent à l'aller, un vent au retour
gauche = max(x for x in range(1, 15) if f_tuyaux[x, 5] in "m:") + 1
droite = min(x for x in range(15, 29) if f_tuyaux[x, 5] in "m:") - 1
vent(f_tuyaux, "C", ligne((gauche, 5), (droite, 5)))
gauche = max(x for x in range(1, 15) if f_tuyaux[x, 10] in "m:") + 1
droite = min(x for x in range(15, 29) if f_tuyaux[x, 10] in "m:") - 1
vent(f_tuyaux, "P", ligne((gauche, 10), (droite, 10)))

# --- le Champ des cerfs-volants : quel ordre d'envol ? (une petite déduction) ------------------------
y = cerfs.h - 5
for k, nom in enumerate(("bleu", "rouge", "jaune", "vert")):
    x = 5 + 5 * k
    cerfs[x, y] = str(k + 1)
    for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
        cerfs[a, b] = "#"
    cerfs[x, y - 1] = ","
    cerfs.voir(x, y - 1, "levier %d" % (k + 1))
    cerfs[x, 6] = "n"
    cerfs.l("panneau %d 6 cy_cerf_%s" % (x, nom))
    cerfs.voir(x, 7, "cerf-volant")
for (a, b) in ((12, 1), (14, 1), (12, 2), (14, 2), (12, 3), (14, 3), (12, 0), (13, 0), (14, 0)):
    cerfs[a, b] = "#"
cerfs[13, 1] = "#"; cerfs[13, 2] = "c"; cerfs[13, 3] = "D"; cerfs[13, 4] = ","
cerfs.voir(13, 2, "coffre")
cerfs.ouvrir.append((13, 3, "O"))
cerfs.l("enigme 2413 porte 13 3 ok cy_cerfs_ok erreur cy_cerfs_erreur",
        "si enigme_canyons_champ_cerfs tuile 13 3 O", "coffre cy_c_cerfs 13 2 cy_coffre Figue des canyons")
cerfs[13, 8] = "Z"
cerfs.l("panneau 13 8 cy_regle_cerfs")

# --- placements --------------------------------------------------------------------------------------
corniche.entree("porte", 13, 10, "haut")
corniche.depart = (13, 10)
corniche.debut.append("au_chargement cy_arrivee")
sentier.l("rencontre 14 6 cy_coyotes")
ponts.debut.append("au_chargement cy_ponts_ev")
ponts.l("rencontre 24 6 cy_buses")
hub[15, 9] = "G"
hub.l("panneau 15 9 cy_poteau", "rencontre 22 15 cy_scorpions")
hub.debut.append("au_chargement cy_carrefour_ev")
for c, maisons in ((camp, ((6, 7), (22, 6), (7, 15), (22, 15))), (tentes, ((6, 6), (18, 5), (21, 9), (8, 12), (18, 13))),
                   (marche, ((7, 5), (19, 5)))):
    for (x, yy) in maisons:
        c[x, yy] = "h"
        c.voir(x, yy + 1, "tente")
camp[15, 10] = "n"; camp[11, 7] = "p"; camp[18, 16] = "p"
camp.l("panneau 15 10 cy_mat", "panneau 11 7 cy_chariot", "pnj milo P_HABITANT 12 12 droite parler cy_milo",
       "pnj doyenne P_HABITANT 19 9 bas parler cy_doyenne", "pnj eclaireur P_HABITANT 9 11 droite parler cy_eclaireur")
camp.debut.append("au_chargement cy_camp_ev")
tentes.l("pnj tisseuse P_HABITANT 13 8 bas parler cy_tisseuse", "pnj pere P_HABITANT 14 12 gauche parler cy_pere")
for x in (8, 12, 16):
    marche[x, 9] = "}"
marche.l("pnj marchand P_HABITANT 12 11 haut parler cy_marchand", "panneau 12 9 cy_etal",
         "pnj fille P_HABITANT 17 12 gauche parler cy_fille")
nahia[8, 6] = "p"; nahia[15, 6] = "G"
nahia.l("pnj nahia P_HABITANT 12 7 bas parler cy_nahia_parle", "panneau 15 6 cy_carte_vents")
nahia.debut.append("au_chargement cy_nahia_ev")
oren[7, 6] = "}"; oren[16, 6] = "n"; oren[7, 11] = "c"
oren.l("pnj oren P_HABITANT 11 7 bas parler cy_oren", "panneau 16 6 cy_grand_cerf",
       "coffre cy_c_oren 7 11 cy_coffre Figue des canyons")
oren.voir(7, 11, "coffre")
ravin.debut.append("au_chargement cy_ravin_ev")
ravin.l("rencontre 9 6 cy_buses")
mesa.l("rencontre 9 7 cy_scorpions", "rencontre 19 13 cy_mix")
grotte[18, 11] = "{"; grotte[7, 11] = "c"
epreuve(grotte, "brasero cyfeu 18 11 cy_feu", "cy_feu", "brasero_cyfeu", "cy_feu_ok")
grotte.voir(18, 10, "braises")
grotte.l("coffre cy_c_grotte 7 11 cy_coffre Figue des canyons")
grotte.voir(7, 11, "coffre")
grotte.debut.append("au_chargement cy_grotte_ev")
oasis[10, 7] = "{"
epreuve(oasis, "source cysrc 10 7 cy_source", "cy_source", "source_cysrc", "cy_source_ok")
oasis.voir(10, 8, "source")
oasis.l("pnj berger P_HABITANT 15 10 gauche parler cy_berger")
arche[21, 7] = "v"
epreuve(arche, "roc cyroc 21 7 cy_roc", "cy_roc", "roc_cyroc", "cy_roc_ok")
arche.l("si roc_cyroc tuile 21 7 ,", "rencontre 8 6 cy_coyotes")
arche.ouvrir.append((21, 7, ","))
arche.voir(21, 8, "roche violette")
falaises[10, 10] = "@"; falaises[17, 10] = "@"
falaises.l("portail cyp 10 10", "portail cyp 17 10", "si portail_cyp tuile 10 10 &", "si portail_cyp tuile 17 10 &")
falaises.voir(10, 10, "portail"); falaises.voir(17, 10, "portail")
falaises.debut.append("au_chargement cy_falaises_ev")
epreuve(ombres, "ombre cyom 9 9 cy_ombre", "cy_ombre", "ombre_cyom", "cy_ombre_ok")
ombres.voir(9, 10, "ombre")
ombres.l("rencontre 20 14 cy_mix")
geants.debut.append("au_chargement cy_geants_ev")
geants.l("rencontre 21 6 cy_scorpions", "rencontre 8 13 cy_coyotes")
nid[14, 5] = "c"; nid[11, 9] = "W"
nid.l("coffre cy_c_nid 14 5 cy_coffre_nid Figue des canyons", "panneau 11 9 cy_nid")
nid.voir(14, 5, "coffre")
tempete[18, 7] = "{"
epreuve(tempete, "egide cyeg 18 7 cy_egide", "cy_egide", "egide_cyeg", "cy_egide_ok")
tempete.voir(18, 8, "socle")
tempete.l("rencontre 8 11 cy_mix")
sentinelles[19, 6] = "Z"
epreuve(sentinelles, "provoc cypv 19 6 cy_provoc", "cy_provoc", "provoc_cypv", "cy_provoc_ok")
sentinelles.l("si provoc_cypv tuile 19 6 ,")
sentinelles.ouvrir.append((19, 6, ","))
sentinelles.voir(19, 7, "sentinelle")
pied[11, 5] = "Z"
pied.l("examiner 11 5 cy_porte_flute_ev", "rencontre 20 13 cy_mix")
pied.voir(11, 6, "borne de la Flûte")
pied.debut.append("au_chargement cy_pied_ev")
f_hall.debut.append("au_chargement cy_flute_ev")
f_hall.l("rencontre 13 6 cy_scorpions")
f_tuyaux.debut.append("au_chargement cy_tuyaux_ev")
f_tuyaux.l("rencontre 23 10 cy_buses")
f_spirale[7, 5] = "c"
f_spirale.l("rencontre 20 13 cy_mix", "coffre cy_c_spirale 7 5 cy_coffre Figue des canyons")
f_spirale.voir(7, 5, "coffre")
f_anti.l("si_pas cy_vautour_vaincu rencontre 13 7 cy_vautour cy_apres_vautour")
f_anti.debut.append("au_chargement cy_anti_ev")
f_coeur[14, 4] = "{"
f_coeur.voir(14, 5, "cœur de la flûte")
f_coeur.l("si_pas cy_cyclone_vaincu rencontre 14 10 cy_cyclone cy_apres_cyclone", "examiner 14 4 cy_coeur_flute_ev")
f_coeur.debut.append("au_chargement cy_coeur_ev")
crete.entree("flute", 13, 14, "haut")
crete.depart = (13, 14)
crete[13, 5] = "Y"
crete.l("examiner 13 5 cy_porte_suivante", "pnj nahia P_HABITANT 17 9 gauche parler cy_nahia_fin",
        "pnj milo P_HABITANT 9 10 droite parler cy_milo_fin")
crete.voir(13, 6, "porte noire")
crete.debut.append("au_chargement cy_crete_ev")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene):
    ev("== %s\nsi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, nom, scene, nom))


ev("""== cy_arrivee
si_pas cy_arrivee_vue
attendre 20
cinematique canyons_vue
dialogue cy_arrivee
fin_cinematique
dialogue cy_arrivee_2
drapeau cy_arrivee_vue
sauvegarder""")
for n in ("ponts", "carrefour", "camp", "nahia", "ravin", "grotte", "falaises", "geants", "pied", "flute", "tuyaux", "anti", "coeur"):
    une_fois("cy_%s_ev" % n, "cy_" + n)
ev("""== cy_porte_flute_ev
dialogue cy_porte_flute
arreter_si_pas cy_cloche1
arreter_si_pas cy_cloche2
arreter_si_pas enigme_canyons_champ_cerfs
arreter_si cy_flute_ouverte
drapeau cy_flute_ouverte
dialogue cy_flute_ouverte
@@FLUTE@@""")
ev("""== cy_apres_vautour
drapeau cy_vautour_vaincu
dialogue cy_vautour_vaincu
@@VAUTOUR@@sauvegarder""")
ev("""== cy_apres_cyclone
drapeau cy_cyclone_vaincu
dialogue cy_cyclone_vaincu
cinematique cle_obsidienne
dialogue cy_cle
fin_cinematique
objet Clé d'obsidienne
drapeau cle_geole_6
dialogue cy_lien_leo
flash
secousse 20
dialogue cy_vent_libre
drapeau cy_fini
sauvegarder
aller canyons_crete_vents flute""")
ev("== cy_coeur_flute_ev\ndialogue_selon cy_fini cy_coeur_flute_apres cy_coeur_flute")
ev("""== cy_crete_ev
si_pas vu_cy_crete
attendre 20
dialogue cy_crete
cinematique geole_vue
dialogue cy_geole
fin_cinematique
dialogue cy_geole_2
drapeau vu_cy_crete
sauvegarder""")
ev("""== cy_porte_suivante
dialogue cy_porte_suivante
choix cy_geo 1 Entrer dans la Geôle|Pas encore
arreter_si_pas choix_cy_geo
flash
secousse 12
aller geole_parvis machine""")

if __name__ == "__main__":
    import monde
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(d, []))   # noqa: E731
    monde.EVENEMENTS[:] = [e.replace("@@FLUTE@@\n", ouvre(pied, "cy_flute_ouverte"))
                           .replace("@@VAUTOUR@@", ouvre(f_anti, "cy_vautour_vaincu")) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in (vent_1, vent_2):
            c.tailler()
        else:
            orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(30, "Chapitre 3, Canyons Rouges", M["outil"])
    print("canyons :", n, "cartes")

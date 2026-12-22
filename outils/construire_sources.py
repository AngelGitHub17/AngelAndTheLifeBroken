#!/usr/bin/env python3
"""Construit le MONDE 4 : la Vallée des Sources (cartes/sources_*.txt).

Le monde d'Élina. Demande de DidiKaria du 8/12 : « on peut faire le prochain monde
(avec une histoire aussi) ». Plan, noms, personnages, quêtes et textes : PROPOSITION.

L'histoire (PROPOSITION) : la vallée aux cent sources et son village, Clairefont.
Depuis que l'ancre d'ombre est plantée dans le Temple de la Cascade, l'eau est
devenue grise : qui en boit tombe dans « la langueur », une fièvre qui endort et
rend triste. Élina, la guérisseuse du groupe, soigne les sources… et apprend
qu'elle n'a pas à tout porter seule.

Caractères propres à la Vallée des Sources (thème « sources ») :
  ; eau grise   ~ eau vive   ' cascade   " source tarie   ? source vive
  0 rocher (on le pousse)   9 plaque dorée   ! rocher sur une plaque
  [ roseaux   < le Cerf des sources (couché)
Nouveaux mots-clés : « source ID X Y EVENEMENT » (Élina soigne), « plaques ID
EVENEMENT », « sol_rocher C » et « remplacer A B » (aussi dans les scripts).
"""
import os
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, ecrire, BLOQUANT, atteignables  # noqa: E402
from construire_brumevent import maison  # noqa: E402
from construire_cendrelune import foret, clairiere, chemin, nettoyer_arbres  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ_%@&$*^-ZIUWV{}();<>?|][/\\!0'\""))
BLOQUANT.discard("9")
EVENEMENTS = []
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---------------------------------------------------------------------------
# Vérifications
# ---------------------------------------------------------------------------
def copie(gr):
    v = Grille(gr.w, gr.h)
    v.g = [l[:] for l in gr.g]
    return v


def verif(gr, depart, cibles, nom, ouvrir=()):
    v = copie(gr)
    for (x, y, c) in ouvrir:
        v[x, y] = c
    acc = atteignables(v, depart)
    for c in cibles:
        ok = c in acc or any((c[0] + dx, c[1] + dy) in acc for dx, dy in D4)
        assert ok, (nom, c)


def sokoban(gr, depart, nom):
    """Vérifie qu'on peut pousser tous les rochers (« 0 ») sur toutes les plaques (« 9 »).
    Parcours des états (rochers + zone du joueur, normalisée) : seules les poussées comptent."""
    rochers = frozenset((x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] == "0")
    plaques = frozenset((x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] == "9")
    assert len(rochers) >= len(plaques) > 0, (nom, "rochers/plaques")

    def libre(x, y, rs):
        return 0 <= x < gr.w and 0 <= y < gr.h and (x, y) not in rs and \
            (gr[x, y] not in BLOQUANT or gr[x, y] == "0")

    def zone(p, rs):
        vu = {p}
        f = [p]
        while f:
            x, y = f.pop()
            for dx, dy in D4:
                q = (x + dx, y + dy)
                if q not in vu and libre(q[0], q[1], rs):
                    vu.add(q)
                    f.append(q)
        return vu

    def etat(p, rs):
        z = zone(p, rs)
        return (min(z), rs), z

    def mur(x, y):
        return not (0 <= x < gr.w and 0 <= y < gr.h) or (gr[x, y] in BLOQUANT and gr[x, y] != "0")

    def coin(x, y):        # un rocher poussé dans un coin (hors plaque) ne ressort jamais
        return (x, y) not in plaques and ((mur(x - 1, y) or mur(x + 1, y)) and (mur(x, y - 1) or mur(x, y + 1)))

    def h(rs):
        libres = [p for p in plaques if p not in rs]
        return sum(min(abs(px - rx) + abs(py - ry) for (rx, ry) in rs if (rx, ry) not in plaques or True)
                   for (px, py) in libres)

    import heapq
    e0, z0 = etat(depart, rochers)
    vus = {e0}
    n = 0
    file = [(h(rochers), n, e0, z0)]
    while file:
        _, _, (cle, rs), z = heapq.heappop(file)
        if plaques <= rs:
            return len(vus)
        if len(vus) > 300000:
            break
        for (rx, ry) in rs:
            if (rx, ry) in plaques:
                continue                              # bloqué sur sa plaque
            for dx, dy in D4:
                if (rx - dx, ry - dy) not in z:
                    continue                          # le joueur doit être derrière
                bx, by = rx + dx, ry + dy
                if not libre(bx, by, rs) or coin(bx, by):
                    continue
                n_rs = (rs - {(rx, ry)}) | {(bx, by)}
                e, nz = etat((rx, ry), n_rs)
                if e not in vus:
                    vus.add(e)
                    n += 1
                    heapq.heappush(file, (h(n_rs), n, e, nz))
    raise AssertionError("%s : énigme des rochers impossible" % nom)


# ---------------------------------------------------------------------------
# Aides
# ---------------------------------------------------------------------------
def source(nom, x, y, evenement_corps, scene="source_soignee"):
    """Une source qu'Élina soigne (le corps de l'événement suit le mini-jeu)."""
    EVENEMENTS.append("== sr_source_%s\n%s" % (nom, evenement_corps.strip("\n") + "\n"))
    return "source %s %d %d sr_source_%s %s" % (nom, x, y, nom, scene)


def plaques(nom, gr, evenement_corps, sol=","):
    """Énigme des rochers : quand toutes les plaques sont couvertes, l'événement se lance.
    Une fois résolue, les rochers restent sur leurs plaques (lignes « si »)."""
    rs = [(x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] == "0"]
    ps = [(x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] == "9"]
    EVENEMENTS.append("== sr_plaques_%s\nattendre 10\nflash\n%s" % (nom, evenement_corps.strip("\n") + "\n"))
    lignes = ["plaques %s sr_plaques_%s" % (nom, nom), "sol_rocher %s" % sol]
    lignes += ["si plaques_%s tuile %d %d %s" % (nom, x, y, sol) for (x, y) in rs]
    lignes += ["si plaques_%s tuile %d %d !" % (nom, x, y) for (x, y) in ps]
    return "\n".join(lignes)


def ronces(nom, cases, sol="."):
    """Ronces grises que Léo brûle (même mécanique qu'à Cendrelune)."""
    x, y = cases[0]
    EVENEMENTS.append("== sr_ronces_%s\n%sdialogue sr_ronces_brulees\n" % (
        nom, "".join("tuile %d %d %s\n" % (cx, cy, sol) for (cx, cy) in cases)))
    lignes = ["brasero ronces_%s %d %d sr_ronces_%s cl_ronces_deja" % (nom, x, y, nom)]
    lignes += ["si brasero_ronces_%s tuile %d %d %s" % (nom, cx, cy, sol) for (cx, cy) in cases]
    return "\n".join(lignes)


def devinette(ev, salut, e, bonne, reps):
    EVENEMENTS.append("""== %s
dialogue %s
arreter_si choix_%s
dialogue sr_%s_question
choix %s %d %s
dialogue_selon choix_%s sr_%s_bravo bv_enigme_rate
""" % (ev, salut, e, e, e, bonne, reps, e, e))


def porte_a_cle(nom, x, y, objet, ferme, ouvre):
    EVENEMENTS.append("== %s\narreter_si %s\ndialogue %s\narreter_si_pas_objet %s\nretirer_objet %s\n"
                      "tuile %d %d O\ndrapeau %s\ndialogue %s\n" % (nom, nom, ferme, objet, objet, x, y, nom, ouvre))
    return "examiner %d %d %s\nsi %s tuile %d %d O" % (x, y, nom, nom, x, y)


def entete(num, titre, lieu, pieces, corps, exterieur=True, ambiance="petales"):
    t = "\n# Monde 4 — Vallée des Sources : %s. %s\n# PROPOSITION de Claude (détails à valider).\n" % (num, titre)
    t += "".join("# piece: %s ; %d ; %d\n" % p for p in pieces)
    t += "lieu: Sources — %s\ntheme sources\n" % lieu
    if exterieur:
        t += "exterieur\n"
    if ambiance:
        t += "ambiance %s\n" % ambiance
    return t + corps.strip("\n") + "\n"


def pre(w, h):
    gr = Grille(w, h, ".")
    gr.rect(0, 0, w - 1, h - 1, ".")
    return gr


def lisiere_arbres(gr, epaisseur=1):
    for x in range(gr.w):
        for y in range(0, epaisseur * 2, 2):
            if y + 1 < gr.h:
                gr[x, y] = "a"; gr[x, y + 1] = "A"


# ---------------------------------------------------------------------------
# 1. Le Bassin du Cercle (arrivée)
# ---------------------------------------------------------------------------
def cercle():
    gr = pre(26, 20)
    lisiere_arbres(gr)
    for x in range(10, 16):
        gr[x, 0] = ","; gr[x, 1] = ","
    gr.rect(0, 2, 2, 19, "#"); gr.rect(23, 2, 25, 19, "#")       # falaises
    gr.rect(19, 2, 22, 7, "'")                                   # une cascade… grise ?
    gr.rect(16, 6, 22, 11, ";")                                  # le bassin d'eau grise
    gr[15, 9] = '"'                                               # la source tarie
    chemin(gr, [(12, 1), (12, 18)], large=2)
    for (x, y) in ((16, 14), (17, 14), (16, 15), (17, 15)):
        gr[x, y] = "R"                                           # le cercle, à côté du chemin
    for (x, y) in ((5, 5), (7, 12), (19, 16), (6, 17)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    for (x, y) in ((4, 9), (9, 6), (20, 13), (8, 15)):
        gr[x, y] = "f"
    gr[5, 14] = "c"
    gr[10, 11] = "s"
    s = source("cercle", 15, 9, "remplacer ; ~\ntuile 15 9 ?\ndialogue sr_source_cercle_soignee\n")
    corps = """
au_chargement sr_arrivee
entree arrivee 15 15 gauche
entree village 12 1 bas
sortie 10 0 sources_clairefont cercle
sortie 11 0 sources_clairefont cercle
sortie 12 0 sources_clairefont cercle
sortie 13 0 sources_clairefont cercle
sortie 14 0 sources_clairefont cercle
sortie 15 0 sources_clairefont cercle
si_pas ancre_4 sortie 16 14 reflets_esplanade arrivee
si_pas ancre_4 sortie 17 14 reflets_esplanade arrivee
si_pas ancre_4 sortie 16 15 reflets_esplanade arrivee
si_pas ancre_4 sortie 17 15 reflets_esplanade arrivee
si ancre_4 sortie 16 14 basalte_col arrivee
si ancre_4 sortie 17 14 basalte_col arrivee
si ancre_4 sortie 16 15 basalte_col arrivee
si ancre_4 sortie 17 15 basalte_col arrivee
%s
si source_cercle remplacer ; ~
si source_cercle tuile 15 9 ?
panneau 10 11 sr_borne_cercle
coffre cercle 5 14 sr_coffre_cercle Eau de source
rencontre 7 9 gouttes
""" % s
    ecrire("sources_cercle", entete(1, "Le Bassin du Cercle (arrivée)", "Bassin du Cercle",
                                    [("Bassin du Cercle", 12, 19), ("Cascade", 20, 1)], corps),
           gr, (15, 15), [(12, 0, "nord"), (15, 9, "source"), (5, 14, "coffre")])


# ---------------------------------------------------------------------------
# 2. Clairefont (le village)
# ---------------------------------------------------------------------------
def clairefont():
    gr = pre(32, 28)
    lisiere_arbres(gr)
    gr.rect(14, 0, 17, 1, ",")
    gr[15, 2] = "]"; gr[16, 2] = "]"                             # ronces au nord (Léo)
    gr.rect(13, 2, 13, 2, "b"); gr.rect(18, 2, 18, 2, "b")
    chemin(gr, [(15, 3), (15, 26)], large=2)
    chemin(gr, [(0, 13), (31, 13)], large=2)
    maison(gr, 2, 3, 7, porte=5)                                 # maison de Mère Ondine
    maison(gr, 22, 3, 7, porte=25)                               # l'infirmerie
    maison(gr, 2, 18, 7, porte=5)                                # l'auberge de la Goutte d'Or
    maison(gr, 22, 18, 6, porte=24)
    maison(gr, 9, 4, 4, porte=10)
    gr[5, 5] = "O"; gr[25, 5] = "O"; gr[5, 20] = "O"
    for (x, y) in ((5, 6), (25, 6), (5, 21)):
        gr[x, y] = ","
    # le Grand Bassin, au centre : vide et gris
    gr.rect(10, 9, 13, 11, ";")
    gr.rect(18, 9, 21, 11, ";")
    gr.rect(10, 15, 13, 17, ";"); gr.rect(18, 15, 21, 17, ";")
    gr[9, 13] = "?"                                              # (décor) une petite fontaine… tarie
    gr[9, 13] = '"'
    for (x, y) in ((8, 8), (23, 8), (8, 17), (23, 24), (29, 16), (1, 24)):
        gr[x, y] = "f"
    gr[28, 10] = "S"
    gr[29, 22] = "c"; gr[1, 10] = "c"
    gr[20, 24] = "$"
    r = ronces("nord", [(15, 2), (16, 2)], sol=",")
    pnjs = [
        "pnj maud P_HABITANT 12 13 droite parler sr_maud",
        "pnj anatole P_HABITANT 19 22 gauche evenement sr_anatole_ev",
        "pnj nina P_HABITANT 8 22 droite evenement sr_nina_ev",
        "pnj ferdinand P_HABITANT 20 23 haut evenement sr_ferdinand_ev",
        "pnj sourcier P_HABITANT 26 13 gauche parler sr_sourcier",
    ]
    corps = """
au_chargement sr_clairefont_ev
si source_nino si_pas sources_fatigue_vue si_pas ancre_4 au_chargement sr_fatigue_ev
si ancre_4 si_pas sources_fete_vue au_chargement sr_fete
entree cercle 15 26 haut
entree riviere 1 13 droite
entree pres 30 13 gauche
entree bois 15 3 bas
entree ondine 5 6 bas
entree infirmerie 25 6 bas
entree auberge 5 21 bas
entree fete 15 12 bas
sortie 15 27 sources_cercle village
sortie 16 27 sources_cercle village
sortie 0 13 sources_riviere village
sortie 0 14 sources_riviere village
sortie 31 13 sources_pres village
sortie 31 14 sources_pres village
sortie 15 0 sources_bois village
sortie 16 0 sources_bois village
sortie 5 5 sources_maison_ondine dehors
sortie 25 5 sources_infirmerie dehors
sortie 5 20 sources_auberge dehors
%s
si sources_rendues remplacer ; ~
si sources_rendues tuile 9 13 ?
examiner 9 13 sr_fontaine_place
coffre clairefont_1 29 22 sr_coffre_clairefont Eau de source
coffre clairefont_2 1 10 sr_coffre_clairefont_2 Champignon doré
%s
rencontre 27 24 vallee
""" % (r, "\n".join(pnjs))
    ecrire("sources_clairefont", entete(2, "Clairefont", "Clairefont",
                                        [("Clairefont", 15, 27), ("Grand Bassin", 15, 7), ("Maison de Mère Ondine", 5, 2),
                                         ("Infirmerie", 25, 2), ("Auberge de la Goutte d'Or", 5, 17)], corps),
           gr, (15, 26), [(0, 13, "ouest"), (31, 13, "est"), (15, 3, "ronces"), (5, 5, "Ondine"),
                          (25, 5, "infirmerie"), (5, 20, "auberge"), (28, 10, "cristal"), (29, 22, "coffre"),
                          (1, 10, "coffre 2")])
    verif(gr, (15, 26), [(15, 0)], "clairefont", [(15, 2, ","), (16, 2, ",")])


# ---------------------------------------------------------------------------
# 3-5. Intérieurs
# ---------------------------------------------------------------------------
def interieur(nom, num, titre, lieu, w, h, retour_entree, objets, corps, pieces):
    gr = Grille(w, h, "m")
    gr[w // 2, h - 1] = "O"
    for x in (2, w - 3):
        gr[x, 1] = "j"
    for (x, y, c) in objets:
        gr[x, y] = c
    c = """
entree dehors %d %d haut
sortie %d %d sources_clairefont %s
%s
""" % (w // 2, h - 2, w // 2, h - 1, retour_entree, corps.strip("\n"))
    ecrire(nom, entete(num, titre, lieu, pieces, c, exterieur=False, ambiance="poussiere"), gr,
           (w // 2, h - 2), [(w // 2, h - 1, "porte")] + [(x, y, "objet") for (x, y, k) in objets if k in "cTL"])


def interieurs():
    interieur("sources_infirmerie", 3, "Intérieur — l'infirmerie de Basile", "Infirmerie", 16, 11, "infirmerie",
              [(2, 3, "L"), (2, 4, "l"), (5, 3, "L"), (5, 4, "l"), (10, 3, "L"), (10, 4, "l"), (13, 3, "L"),
               (13, 4, "l"), (1, 7, "e"), (1, 8, "e"), (14, 8, "c"), (7, 6, "T")],
              """
pnj basile P_HABITANT 8 7 gauche evenement sr_basile_ev
si_pas source_nino panneau 5 3 sr_nino_malade
%s
panneau 2 3 sr_lit_malade
panneau 10 3 sr_lit_malade_2
panneau 13 3 sr_lit_malade_3
panneau 1 7 sr_remedes
panneau 7 6 sr_table_basile
coffre infirmerie 14 8 sr_coffre_infirmerie Eau de source
""" % source("nino", 5, 4, "dialogue sr_nino_soigne\ndrapeau nino_gueri\n", "sr_nino_deja"),
              [("Infirmerie", 8, 9)])
    interieur("sources_maison_ondine", 4, "Intérieur — la maison de Mère Ondine", "Maison de Mère Ondine", 14, 10,
              "ondine",
              [(1, 2, "e"), (2, 2, "e"), (6, 4, "T"), (7, 4, "T"), (11, 6, "L"), (11, 7, "l"), (12, 2, "v"),
               (2, 7, "c")],
              """
pnj ondine P_HABITANT 9 4 gauche evenement sr_ondine_ev
panneau 1 2 sr_livres_ondine
panneau 6 4 sr_carte_vallee
coffre ondine 2 7 sr_coffre_ondine Eau de source
""", [("Maison de Mère Ondine", 7, 8)])
    interieur("sources_auberge", 5, "Intérieur — l'auberge de la Goutte d'Or", "Auberge de la Goutte d'Or", 16, 11,
              "auberge",
              [(3, 4, "T"), (4, 4, "T"), (11, 4, "T"), (12, 4, "T"), (3, 7, "T"), (12, 7, "T"), (1, 2, "o"),
               (14, 2, "o"), (14, 8, "c")],
              """
pnj rosine P_HABITANT 8 3 bas evenement sr_rosine_ev
pnj voyageur P_HABITANT 5 7 gauche parler sr_voyageur
panneau 3 4 sr_table_auberge
coffre auberge_s 14 8 sr_coffre_auberge Eau de source
""", [("Auberge de la Goutte d'Or", 8, 9)])


# ---------------------------------------------------------------------------
# 6. La Rivière (1re grande source)
# ---------------------------------------------------------------------------
def riviere():
    gr = pre(30, 22)
    lisiere_arbres(gr)
    gr.rect(13, 0, 16, 21, ";")                                   # la rivière grise
    gr.rect(17, 0, 29, 1, ".")
    for (x, y) in ((4, 4), (8, 15), (22, 5), (26, 16), (3, 18)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    for y in (3, 7, 17):
        gr[12, y] = "["; gr[17, y] = "["
    gr.rect(20, 1, 22, 1, "#")
    gr[21, 2] = '"'                                               # la Source de la Rivière (rive est)
    chemin(gr, [(29, 13), (17, 13)], large=2)
    chemin(gr, [(12, 13), (3, 13)], large=2)
    gr.rect(1, 11, 4, 11, "#")
    gr[3, 12] = "O"                                               # entrée de la Grotte aux Fontaines (rive ouest)
    gr[24, 18] = "c"; gr[2, 8] = "c"
    gr[6, 10] = "s"
    s = source("riviere", 21, 2, """remplacer ; ~
tuile 13 13 =
tuile 14 13 =
tuile 15 13 =
tuile 16 13 =
tuile 13 14 =
tuile 14 14 =
tuile 15 14 =
tuile 16 14 =
tuile 21 2 ?
drapeau grande_source_riviere
dialogue sr_source_riviere_soignee
""", "sr_source_vive")
    corps = """
au_chargement sr_riviere_ev
entree village 28 13 gauche
entree grotte 3 13 bas
sortie 29 13 sources_clairefont riviere
sortie 29 14 sources_clairefont riviere
sortie 3 12 sources_grotte riviere
%s
si source_riviere remplacer ; ~
si source_riviere tuile 21 2 ?
%s
panneau 6 10 sr_moulin_riviere
coffre riviere_1 24 18 sr_coffre_riviere Eau de source
coffre riviere_2 2 8 sr_coffre_riviere_2 Plume de vent
pnj meunier P_HABITANT 24 12 gauche parler sr_meunier
rencontre 5 6 gouttes
rencontre 22 16 crapauds
""" % (s, "\n".join("si source_riviere tuile %d %d =" % (x, y) for x in range(13, 17) for y in (13, 14)))
    gr[29, 13] = ","; gr[29, 14] = ","
    # attention : l'entrée du village est à l'EST (Clairefont est à l'est de la rivière)
    ecrire("sources_riviere", entete(6, "La Rivière", "La Rivière",
                                     [("Rive ouest", 5, 21), ("Rive est", 22, 21), ("Source de la Rivière", 10, 0)], corps),
           gr, (28, 13), [(21, 2, "source"), (24, 18, "coffre")])
    verif(gr, (28, 13), [(3, 12), (2, 8), (6, 10)], "riviere", [(x, y, "=") for x in range(13, 17) for y in (13, 14)])


# ---------------------------------------------------------------------------
# 7. Les Prés fleuris (2e grande source, la grenouille de Nina)
# ---------------------------------------------------------------------------
def pres():
    gr = pre(30, 24)
    lisiere_arbres(gr)
    gr.rect(10, 8, 19, 15, ";")                                   # l'étang gris
    for (x, y) in ((10, 8), (19, 8), (10, 15), (19, 15)):
        gr[x, y] = "["
    gr[14, 7] = '"'
    for (x, y) in ((3, 4), (7, 18), (24, 4), (26, 19), (4, 12), (22, 12)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    for y in range(3, 22, 2):
        for x in (2, 6, 23, 27):
            if gr[x, y] == ".":
                gr[x, y] = "f"
    chemin(gr, [(0, 13), (9, 13)], large=2)
    chemin(gr, [(20, 13), (29, 13)], large=2)
    chemin(gr, [(9, 13), (9, 17), (20, 17), (20, 13)], large=1)
    gr[18, 20] = "c"; gr[27, 7] = "c"
    gr[11, 16] = "["                                              # la grenouille se cache dans les roseaux
    s = source("pres", 14, 7, """remplacer ; ~
tuile 14 7 ?
drapeau grande_source_pres
dialogue sr_source_pres_soignee
""", "sr_source_vive")
    corps = """
au_chargement sr_pres_ev
entree village 1 13 droite
entree lac 28 13 gauche
sortie 0 13 sources_clairefont pres
sortie 0 14 sources_clairefont pres
sortie 29 13 sources_lac pres
sortie 29 14 sources_lac pres
%s
si source_pres remplacer ; ~
si source_pres tuile 14 7 ?
examiner 11 16 sr_grenouille_ev
pnj capucine P_HABITANT 5 15 droite parler sr_capucine
coffre pres_1 18 20 sr_coffre_pres Eau de source
coffre pres_2 27 7 sr_coffre_pres_2 Graine de nuage
rencontre 24 16 libellules
rencontre 6 8 vallee
""" % s
    ecrire("sources_pres", entete(7, "Les Prés fleuris", "Prés fleuris",
                                  [("Prés fleuris", 15, 23), ("Étang", 15, 4)], corps),
           gr, (1, 13), [(14, 7, "source"), (11, 16, "roseaux"), (29, 13, "est"), (18, 20, "coffre"), (27, 7, "coffre 2")])


# ---------------------------------------------------------------------------
# 8. Le Lac des Saules
# ---------------------------------------------------------------------------
def lac():
    gr = pre(28, 22)
    lisiere_arbres(gr)
    for y in range(22):
        for x in range(28):
            if ((x - 15) / 10) ** 2 + ((y - 12) / 7) ** 2 <= 1:
                gr[x, y] = ";"
    for (x, y) in ((15, 12), (16, 12), (15, 13), (16, 13)):
        gr[x, y] = "."                                            # l'île aux saules
    gr[15, 11] = "a"; gr[15, 12] = "A"
    gr[16, 13] = "c"
    chemin(gr, [(0, 13), (5, 13)], large=2)
    gr.rect(6, 13, 14, 13, "=")                                   # un ponton jusqu'à l'île
    gr[3, 7] = "s"
    gr[2, 18] = "c"
    for (x, y) in ((4, 3), (23, 3), (24, 18), (3, 16)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    corps = """
au_chargement sr_lac_ev
entree pres 1 13 droite
sortie 0 13 sources_pres lac
sortie 0 14 sources_pres lac
si sources_rendues remplacer ; ~
pnj ernest P_HABITANT 5 11 bas evenement sr_ernest_ev
examiner 3 7 sr_stele_lac_ev
coffre sr_lac_ile 16 13 sr_coffre_lac_ile Champignon doré
coffre sr_lac_rive 2 18 sr_coffre_lac_rive Eau de source
rencontre 12 13 libellules
rencontre 22 19 crapauds
"""
    ecrire("sources_lac", entete(8, "Le Lac des Saules", "Lac des Saules",
                                 [("Lac des Saules", 14, 21), ("Île aux saules", 15, 4)], corps, ambiance="lucioles"),
           gr, (1, 13), [(16, 13, "coffre île"), (3, 7, "stèle"), (2, 18, "coffre")])


# ---------------------------------------------------------------------------
# 9. La Grotte aux Fontaines (rochers et plaques)
# ---------------------------------------------------------------------------
def grotte():
    gr = Grille(26, 18, ",")
    gr.mur(1, 8, 24, 8)
    gr[12, 8] = "D"                                               # la porte de la salle aux fontaines
    gr[12, 16] = "O"
    # énigme : 2 rochers, 2 plaques
    for (x, y) in ((8, 12), (16, 12)):
        gr[x, y] = "0"
    for (x, y) in ((6, 10), (18, 10)):
        gr[x, y] = "9"
    gr.rect(1, 13, 3, 15, "#"); gr.rect(22, 13, 24, 15, "#")
    gr[2, 10] = "q"
    # salle du haut : la petite source et le trésor
    gr[12, 4] = '"'
    gr[5, 3] = "c"; gr[19, 3] = "c"
    for (x, y) in ((3, 5), (21, 5), (9, 2), (15, 2)):
        gr[x, y] = "["
    gr[22, 11] = "S"
    p = plaques("grotte", gr, "tuile 12 8 O\ndialogue sr_grotte_ouverte\n")
    s = source("grotte", 12, 4, "tuile 12 4 ?\nobjet Eau de source\nobjet Eau de source\ndialogue sr_source_grotte_soignee\n",
               "sr_source_vive")
    corps = """
au_chargement sr_grotte_ev
entree riviere 12 15 haut
sortie 12 16 sources_riviere grotte
%s
si plaques_grotte tuile 12 8 O
%s
si source_grotte tuile 12 4 ?
examiner 2 10 sr_plaque_grotte
coffre grotte_hamecon 5 3 sr_coffre_hamecon Hameçon d'argent
coffre grotte_tresor 19 3 sr_coffre_grotte Plume de vent
rencontre 4 13 gouttes
rencontre 20 12 crapauds
""" % (p, s)
    ecrire("sources_grotte", entete(9, "La Grotte aux Fontaines", "Grotte aux Fontaines",
                                    [("Grotte", 12, 17), ("Salle aux fontaines", 12, 0)], corps,
                                    exterieur=False, ambiance="lucioles"),
           gr, (12, 15), [(8, 12, "rocher"), (22, 11, "cristal"), (2, 10, "plaque")])
    verif(gr, (12, 15), [(5, 3), (19, 3), (12, 4)], "grotte", [(12, 8, "O")])
    return sokoban(gr, (12, 15), "grotte")


# ---------------------------------------------------------------------------
# 10. Le Bois des Murmures (3e grande source, le Cerf des sources)
# ---------------------------------------------------------------------------
def bois():
    gr, rnd = foret(30, 26, 41)
    clairiere(gr, 15, 14, 9, 6)
    chemin(gr, [(15, 25), (15, 19)], large=2)
    chemin(gr, [(15, 9), (15, 3)], large=2)
    clairiere(gr, 6, 6, 4, 3)
    chemin(gr, [(14, 12), (6, 12), (6, 8)], large=1)
    clairiere(gr, 24, 20, 4, 3)
    chemin(gr, [(18, 16), (24, 16), (24, 18)], large=1)
    gr.rect(13, 0, 18, 2, "'")                                   # la cascade : le passage est derrière
    gr[15, 3] = ","; gr[16, 3] = ","
    gr[6, 5] = '"'                                                # la Source des Murmures
    gr[17, 14] = "<"                                              # le Cerf des sources, couché
    gr[24, 21] = "c"; gr[3, 7] = "c"
    gr[11, 16] = "S"
    nettoyer_arbres(gr)
    for (x, y) in ((6, 6), (6, 7), (16, 14), (18, 14), (17, 15), (24, 20), (3, 8), (11, 17), (15, 3), (16, 3)):
        if gr[x, y] in "aAb":
            gr[x, y] = "."
    nettoyer_arbres(gr)
    s1 = source("bois", 6, 5, """tuile 6 5 ?
drapeau grande_source_bois
dialogue sr_source_bois_soignee
""", "sr_source_vive")
    s2 = source("cerf", 17, 14, """cinematique sources_cerf
dialogue sr_cerf_soigne
fin_cinematique
tuile 17 14 .
tuile 15 0 ,
tuile 16 0 ,
tuile 15 1 ,
tuile 16 1 ,
tuile 15 2 ,
tuile 16 2 ,
drapeau cerf_gueri
dialogue sr_cerf_parti
""", "sr_cerf_deja")
    corps = """
au_chargement sr_bois_ev
entree village 15 24 haut
entree gorges 15 3 bas
sortie 15 25 sources_clairefont bois
sortie 16 25 sources_clairefont bois
sortie 15 0 sources_gorges bois
sortie 16 0 sources_gorges bois
%s
si source_bois tuile 6 5 ?
%s
si source_cerf tuile 17 14 .
si source_cerf tuile 15 0 ,
si source_cerf tuile 16 0 ,
si source_cerf tuile 15 1 ,
si source_cerf tuile 16 1 ,
si source_cerf tuile 15 2 ,
si source_cerf tuile 16 2 ,
examiner 15 2 sr_cascade_bois
coffre bois_1 24 21 sr_coffre_bois Eau de source
coffre bois_2 3 7 sr_coffre_bois_2 Champignon doré
rencontre 10 14 bois_gris
rencontre 22 12 libellules
""" % (s1, s2)
    ecrire("sources_bois", entete(10, "Le Bois des Murmures", "Bois des Murmures",
                                  [("Bois des Murmures", 15, 25), ("Clairière de la source", 6, 0),
                                   ("Cascade", 15, 0)], corps, ambiance="lucioles"),
           gr, (15, 24), [(6, 5, "source"), (17, 14, "cerf"), (24, 21, "coffre"), (3, 7, "coffre 2"),
                          (11, 16, "cristal"), (15, 2, "cascade")])
    verif(gr, (15, 24), [(15, 0)], "bois", [(x, y, ",") for x in (15, 16) for y in (0, 1, 2)])


# ---------------------------------------------------------------------------
# 11. Les Gorges (vers le Temple de la Cascade)
# ---------------------------------------------------------------------------
def gorges():
    gr = Grille(30, 26, ",")
    gr.rect(0, 0, 29, 25, "#")
    # un sentier en lacets dans les gorges
    for (x0, y0, x1, y1) in ((13, 21, 16, 25), (4, 19, 16, 22), (4, 12, 7, 22), (4, 12, 25, 15),
                             (22, 5, 25, 15), (10, 5, 25, 8), (12, 2, 17, 8)):
        gr.rect(x0, y0, x1, y1, ",")
    gr.rect(17, 16, 28, 24, "~")                                  # le torrent (redevenu gris ?)
    gr.rect(17, 16, 28, 24, ";")
    gr.rect(8, 16, 12, 18, ",")
    # énigme : les rochers retiennent le pont de pierre
    gr[10, 13] = "0"; gr[18, 13] = "0"
    gr[9, 12] = "9"; gr[20, 14] = "9"
    gr.rect(10, 9, 12, 9, "#")
    gr.rect(18, 5, 19, 6, "#")
    gr[14, 2] = "D"                                               # la porte du Temple de la Cascade
    gr[15, 2] = "D"
    gr[24, 6] = "c"; gr[9, 17] = "c"
    gr[5, 20] = "S"
    gr[13, 4] = "s"
    p = plaques("gorges", gr, "dialogue sr_gorges_plaques\nobjet Eau de source\n")
    corps = """
au_chargement sr_gorges_ev
entree bois 14 24 haut
entree temple 14 3 bas
sortie 14 25 sources_bois gorges
sortie 15 25 sources_bois gorges
sortie 14 2 sources_temple_bassins gorges
sortie 15 2 sources_temple_bassins gorges
si_pas sources_rendues tuile 14 2 D
si_pas sources_rendues tuile 15 2 D
si sources_rendues tuile 14 2 O
si sources_rendues tuile 15 2 O
si_pas sources_rendues examiner 14 2 sr_porte_temple_fermee
%s
examiner 13 4 sr_statue_gorges
coffre gorges_1 24 6 sr_coffre_gorges Eau de source
coffre gorges_2 9 17 sr_coffre_gorges_2 Plume de vent
rencontre 6 14 crapauds
rencontre 23 10 bois_gris
rencontre 15 6 vallee
""" % p
    gr[14, 25] = ","; gr[15, 25] = ","
    ecrire("sources_gorges", entete(11, "Les Gorges", "Les Gorges",
                                    [("Gorges", 9, 25), ("Torrent", 22, 25), ("Porte du temple", 14, 0)], corps),
           gr, (14, 24), [(14, 3, "porte"), (5, 20, "cristal"), (24, 6, "coffre"), (9, 17, "coffre 2")])
    return sokoban(gr, (14, 24), "gorges")


# ---------------------------------------------------------------------------
# 12-15. Le Temple de la Cascade (donjon)
# ---------------------------------------------------------------------------
def temple_bassins():
    gr = Grille(28, 22, ",")
    gr.mur(1, 6, 26, 6)
    gr[14, 6] = "D"
    gr[14, 3] = "Y"
    gr[14, 21] = "O"
    # trois rochers, trois plaques, des bassins d'eau grise qui gênent
    for (x, y) in ((8, 14), (14, 12), (20, 14)):
        gr[x, y] = "0"
    for (x, y) in ((5, 9), (14, 9), (23, 9)):
        gr[x, y] = "9"
    gr.rect(10, 15, 12, 17, ";"); gr.rect(16, 15, 18, 17, ";")
    gr.rect(2, 16, 4, 19, ";"); gr.rect(23, 16, 25, 19, ";")
    gr[2, 8] = "q"
    gr[25, 20] = "S"
    gr[3, 3] = "c"; gr[24, 3] = "c"
    p = plaques("bassins", gr, "tuile 14 6 O\ndialogue sr_bassins_ouverts\n")
    corps = """
au_chargement sr_temple_ev
entree gorges 14 20 haut
entree vasiere 14 4 bas
sortie 14 21 sources_gorges temple
sortie 14 3 sources_temple_vasiere bassins
%s
si plaques_bassins tuile 14 6 O
examiner 2 8 sr_plaque_bassins
coffre bassins_1 3 3 sr_coffre_bassins Eau de source
coffre bassins_2 24 3 sr_coffre_bassins_2 Champignon doré
rencontre 6 18 temple_eaux
rencontre 21 11 gouttes
""" % p
    ecrire("sources_temple_bassins", entete(12, "Donjon 1 — La Salle des Bassins", "Temple : Salle des Bassins",
                                            [("Salle des Bassins", 14, 22), ("Escalier", 14, 0)], corps,
                                            exterieur=False, ambiance="lucioles"),
           gr, (14, 20), [(8, 14, "rocher"), (25, 20, "cristal"), (2, 8, "plaque")])
    verif(gr, (14, 20), [(14, 3), (3, 3), (24, 3)], "bassins", [(14, 6, "O")])
    return sokoban(gr, (14, 20), "bassins")


def temple_vasiere():
    gr = Grille(28, 20, ",")
    gr.mur(1, 9, 26, 11)
    gr[14, 10] = ","; gr[14, 9] = ","; gr[14, 11] = ","          # le goulet : la Vasière y attend
    gr.rect(4, 13, 10, 16, ";")                                   # un bassin gris…
    gr[5, 12] = '"'                                               # …et sa source
    gr[2, 12] = "c"
    gr[2, 17] = "Y"; gr[14, 2] = "Y"
    gr[25, 17] = "S"
    gr[22, 4] = "c"
    s = source("vasiere_bassin", 5, 12, "remplacer ; ~\ntuile 5 12 ?\nobjet Eau de source\ndialogue sr_source_vasiere_soignee\n", "sr_source_vive")
    corps = """
au_chargement sr_vasiere_ev
entree bassins 3 17 droite
entree ecluses 14 3 bas
sortie 2 17 sources_temple_bassins vasiere
sortie 14 2 sources_temple_ecluses vasiere
%s
si source_vasiere_bassin remplacer ; ~
si source_vasiere_bassin tuile 5 12 ?
si_pas vasiere_vaincue rencontre 14 10 vasiere sr_vasiere_vaincue
coffre vasiere_1 2 12 sr_coffre_vasiere Plume de vent
coffre vasiere_2 22 4 sr_coffre_vasiere_2 Eau de source
rencontre 20 15 temple_eaux
rencontre 8 5 libellules
""" % s
    EVENEMENTS.append("== sr_vasiere_vaincue\ndialogue sr_vasiere_battue\nobjet Clé de nacre\ndrapeau vasiere_vaincue\n")
    ecrire("sources_temple_vasiere", entete(13, "Donjon 2 — La Galerie de la Vasière", "Temple : Galerie de la Vasière",
                                            [("Galerie basse", 14, 19), ("Galerie haute", 14, 8)], corps,
                                            exterieur=False, ambiance="lucioles"),
           gr, (3, 17), [(14, 10, "vasière"), (25, 17, "cristal"), (5, 12, "source")])
    verif(gr, (3, 17), [(14, 2), (22, 4)], "vasiere", [(14, 10, ",")])


def temple_ecluses():
    gr = Grille(28, 22, ",")
    gr.mur(1, 6, 26, 6)
    gr[14, 6] = "D"                                               # porte de nacre (Clé de nacre)
    gr[14, 3] = "Y"
    gr[14, 21] = "O"
    gr.mur(9, 7, 9, 20); gr.mur(18, 7, 18, 20)
    # énigme : un rocher à pousser dans l'aile ouest ouvre l'écluse de l'aile est
    gr[5, 14] = "0"; gr[5, 10] = "9"
    gr[18, 13] = "D"                                              # l'écluse (passage vers l'aile est)
    gr[9, 13] = ","                                               # passage vers l'aile ouest
    gr[23, 9] = "c"; gr[4, 18] = "c"
    gr[13, 9] = "s"
    gr[24, 19] = "S"
    p = plaques("ecluses", gr, "tuile 18 13 O\ndialogue sr_ecluse_ouverte\n")
    corps = """
au_chargement sr_ecluses_ev
entree vasiere 14 20 haut
entree source 14 4 bas
sortie 14 21 sources_temple_vasiere ecluses
sortie 14 3 sources_temple_source_mere ecluses
%s
si plaques_ecluses tuile 18 13 O
%s
examiner 13 9 sr_plaque_ecluses_ev
coffre ecluses_1 23 9 sr_coffre_ecluses Eau de source
coffre ecluses_2 4 18 sr_coffre_ecluses_2 Champignon doré
rencontre 5 17 temple_eaux
rencontre 13 15 gouttes
rencontre 22 16 temple_eaux
""" % (p, porte_a_cle("sr_porte_nacre", 14, 6, "Clé de nacre", "sr_porte_nacre", "sr_porte_nacre_ouverte"))
    ecrire("sources_temple_ecluses", entete(14, "Donjon 3 — La Salle des Écluses", "Temple : Salle des Écluses",
                                            [("Salle des Écluses", 13, 22), ("Aile ouest", 4, 13), ("Aile est", 23, 13)], corps,
                                            exterieur=False, ambiance="lucioles"),
           gr, (14, 20), [(14, 6, "porte"), (13, 9, "plaque"), (9, 13, "ouest")])
    verif(gr, (14, 20), [(23, 9), (24, 19), (4, 18)], "ecluses", [(18, 13, "O")])
    verif(gr, (14, 20), [(14, 3)], "ecluses porte", [(18, 13, "O"), (14, 6, "O")])
    return sokoban(gr, (14, 20), "ecluses")


def temple_source_mere():
    gr = Grille(24, 18, ",")
    gr[11, 3] = "^"
    gr.rect(1, 2, 3, 16, "'"); gr.rect(20, 2, 22, 16, "'")        # deux cascades de chaque côté
    gr[11, 7] = '"'                                               # la Source-Mère, tarie
    gr[11, 17] = "O"
    gr[18, 15] = "S"
    s = source("source_mere", 11, 7, """cinematique sources_renouveau
dialogue sr_renouveau
fin_cinematique
tuile 11 7 ?
dialogue sr_source_mere_apres
flash
aller sources_clairefont fete
""", "sr_source_mere_deja")
    corps = """
au_chargement sr_source_mere_ev
entree ecluses 11 16 haut
entree apres 11 9 haut
sortie 11 17 sources_temple_ecluses source
si_pas ancre_4 rencontre 11 5 buveur sr_buveur_vaincu
si ancre_4 tuile 11 3 -
si_pas ancre_4 examiner 11 7 sr_source_mere_avant
si ancre_4 %s
si source_source_mere tuile 11 7 ?
panneau 11 3 sr_ancre
"""  % s
    EVENEMENTS.append("""== sr_buveur_vaincu
dialogue sr_buveur_battu
secousse 20
flash
tuile 11 3 -
drapeau ancre_4
dialogue sr_ancre_detruite
aller sources_temple_source_mere apres
""")
    ecrire("sources_temple_source_mere", entete(15, "Donjon 4 — La Source-Mère (fin)", "Temple : la Source-Mère",
                                                [("Source-Mère (ancre d'ombre)", 11, 0)], corps,
                                                exterieur=False, ambiance="lucioles"),
           gr, (11, 16), [(18, 15, "cristal"), (11, 7, "source")])


# ---------------------------------------------------------------------------
# Événements de l'histoire
# ---------------------------------------------------------------------------
def evenements_histoire():
    E = EVENEMENTS
    devinette("sr_rosine_ev", "sr_rosine", "h1", 3, "Le feu|La glace|L'eau|Le vent")
    devinette("sr_stele_lac_ev", "sr_stele_lac", "h2", 1, "Une rivière|Un arbre|Une route|Un nuage")
    devinette("sr_plaque_ecluses_ev", "sr_plaque_ecluses", "h3", 2, "8|9|10|12")
    E.append("""== sr_arrivee
si_pas vu_sources
attendre 20
cinematique sources_vallee
dialogue sr_arrivee_cine
fin_cinematique
dialogue sr_arrivee
drapeau vu_sources

== sr_clairefont_ev
si_pas vu_clairefont
dialogue sr_clairefont_arrivee
drapeau vu_clairefont

== sr_fatigue_ev
si_pas sources_fatigue_vue
drapeau sources_fatigue_vue
dialogue sr_fatigue

== sr_basile_ev
dialogue_selon nino_gueri sr_basile_apres sr_basile

== sr_ondine_ev
dialogue_selon ancre_4 sr_ondine_fin sr_ondine
arreter_si ancre_4
arreter_si sources_rendues
arreter_si_moins grande_source_ 3
dialogue sr_ondine_trois
drapeau sources_rendues
aller sources_clairefont fete

== sr_anatole_ev
dialogue_selon coquillage_anatole sr_anatole_merci sr_anatole
arreter_si coquillage_anatole
dialogue sr_anatole_enigmes
arreter_si_moins choix_h 3
dialogue sr_anatole_cadeau
objet Coquillage chantant
drapeau coquillage_anatole

== sr_nina_ev
dialogue_selon grenouille_rendue sr_nina_merci sr_nina
arreter_si grenouille_rendue
arreter_si_pas_objet Grenouille Pistache
retirer_objet Grenouille Pistache
dialogue sr_nina_rendu
objet Eau de source
objet Champignon doré
drapeau grenouille_rendue

== sr_grenouille_ev
arreter_si grenouille_prise
dialogue sr_grenouille_trouvee
objet Grenouille Pistache
drapeau grenouille_prise

== sr_ernest_ev
dialogue_selon hamecon_rendu sr_ernest_merci sr_ernest
arreter_si hamecon_rendu
arreter_si_pas_objet Hameçon d'argent
retirer_objet Hameçon d'argent
dialogue sr_ernest_rendu
objet Plume de vent
objet Eau de source
drapeau hamecon_rendu

== sr_ferdinand_ev
dialogue_selon cadeau_ferdinand sr_ferdinand_merci sr_ferdinand
arreter_si cadeau_ferdinand
objet Eau de source
drapeau cadeau_ferdinand

== sr_riviere_ev
si_pas vu_riviere_s
dialogue sr_riviere_arrivee
drapeau vu_riviere_s

== sr_pres_ev
si_pas vu_pres
dialogue sr_pres_arrivee
drapeau vu_pres

== sr_lac_ev
si_pas vu_lac_saules
dialogue sr_lac_arrivee
drapeau vu_lac_saules

== sr_grotte_ev
si_pas vu_grotte_fontaines
dialogue sr_grotte_arrivee
drapeau vu_grotte_fontaines

== sr_bois_ev
si_pas vu_bois_murmures
dialogue sr_bois_arrivee
drapeau vu_bois_murmures

== sr_gorges_ev
si_pas vu_gorges
dialogue sr_gorges_arrivee
drapeau vu_gorges

== sr_temple_ev
si_pas vu_temple_cascade
dialogue sr_temple_arrivee
drapeau vu_temple_cascade

== sr_vasiere_ev
si_pas vu_vasiere
dialogue sr_vasiere_arrivee
drapeau vu_vasiere

== sr_ecluses_ev
si_pas vu_ecluses
dialogue sr_ecluses_arrivee
drapeau vu_ecluses

== sr_source_mere_ev
si_pas vu_source_mere
dialogue sr_source_mere_arrivee
drapeau vu_source_mere

== sr_source_mere_avant
dialogue sr_source_mere_avant

== sr_fontaine_place
dialogue_selon sources_rendues sr_fontaine_place_vive sr_fontaine_place_tarie

== sr_cascade_bois
dialogue_selon cerf_gueri sr_cascade_bois_ouverte sr_cascade_bois_fermee

== sr_porte_temple_fermee
dialogue sr_porte_temple_fermee

== sr_statue_gorges
dialogue sr_statue_gorges_texte

== sr_plaque_grotte
dialogue sr_plaque_grotte_texte

== sr_plaque_bassins
dialogue sr_plaque_bassins_texte

== sr_fete
si ancre_4
si_pas sources_fete_vue
dialogue sr_fete
drapeau sources_fete_vue
objet Fiole de la Source-Mère
dialogue sr_fin_partie
""")


if __name__ == "__main__":
    cercle(); clairefont(); interieurs(); riviere(); pres(); lac()
    n1 = grotte()
    bois()
    n2 = gorges()
    n3 = temple_bassins()
    temple_vasiere()
    n4 = temple_ecluses()
    temple_source_mere()
    evenements_histoire()
    print("énigmes des rochers résolues (états explorés) : grotte %d, gorges %d, bassins %d, écluses %d"
          % (n1, n2, n3, n4))
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes", "evenements.txt")
    s = open(p, encoding="utf-8").read()
    debut = "# === Monde 4 : Vallée des Sources (généré par outils/construire_sources.py) ==="
    fin = "# === fin du monde 4 (généré) ==="
    if debut in s:
        s = s[:s.index(debut)] + s[s.index(fin) + len(fin):].lstrip("\n")
    s = s.rstrip("\n") + "\n\n" + debut + "\n" + "\n".join(EVENEMENTS) + fin + "\n"
    open(p, "w", encoding="utf-8").write(s)
    print("événements du monde 4 :", len(EVENEMENTS))

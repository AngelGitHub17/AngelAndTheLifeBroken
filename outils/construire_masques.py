#!/usr/bin/env python3
"""Chapitre 4 — MONDE 2 : la Cité des Masques (cartes/masques_*.txt), 30 cartes.

De DidiKaria (22/12/2026) : le monde, sa place et le deuxième éclat ; les frères de Karia parlent un peu
de lui (sa fiche : personnages/13-karia.md).
PROPOSITION (le reste) : Mirevelle, ville de canaux où la nuit de carnaval ne finit plus ; Pervenche la
masquière, Crispin l'aubergiste, Odilon le gondolier, la petite sans prénom ; les masques qui ouvrent
les tentures ; les intrus à démasquer ; le Souffleur d'ombre et le Bal d'ombre.

Vestiaires (source/exploration.c, « masque ») : porter le renard (1), la lune (2) ou le soleil (3)
ouvre les tentures de la même couleur (u, o, T) et ferme les autres.
"""
import os
import random
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402

M = {"prefixe": "masques_", "titre": "Chapitre 4 — Monde 2", "lieu": "Cité des Masques",
     "outil": "construire_masques.py", "ambiance": "petales"}
CARTES, PORTES, FIGEES = [], [], []
D4 = ((0, -1), (0, 1), (-1, 0), (1, 0))


def C(court, num, titre, w=26, h=20, iles=None, decor="lAaarn", mur=False):
    c = Carte(M, court, num, titre, titre, w, h, "masques", fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond, c.mur, c.choix_decor = False, [], mur, decor
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = []
    for k in range(larg):
        for p in (1, 2):
            cases.append({"E": (c.w - 1 - p, pos + k), "O": (p, pos + k), "N": (pos + k, p), "S": (pos + k, c.h - 1 - p)}[cote])
    c.ponts_cond.append((cases, drapeau, "=", False))


def epreuve(c, genre, ident, x, y, tuile, devant, enleve=False):
    d = "%s_%s" % (genre, ident)
    c[x, y] = tuile
    c.l("%s %s %d %d mq_%s_ev mq_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("mq_%s_ev" % ident, d, c, "mq_%s_ok" % ident))


SALLE = "GnlWZ"
ruelle = C("ruelle_lampions", 1, "La Ruelle des lampions", 26, 18, decor="llAa")
porte = C("porte_masquee", 2, "La Porte masquée", 26, 18)
place = C("grande_place", 3, "La Place du Carnaval", 32, 24, decor="lAanG")
pervenche = C("atelier_pervenche", 4, "L'Atelier de Pervenche", 22, 16, decor="ZZWr", mur=True)
quai = C("quai_gondoles", 5, "Le Quai des gondoles", 30, 18, decor="lar")
pont = C("pont_lanternes", 6, "Le Pont des lanternes", 30, 18, [(7, 9, 5, 6, True), (22, 9, 5, 6, True)], decor="ll")
marche = C("marche_nuit", 7, "Le Marché de nuit", 28, 20, decor="lra")
musiciens = C("rue_musiciens", 8, "La Rue des musiciens", 28, 18, decor="lna")
auberge = C("auberge_demi_masque", 9, "L'Auberge du Demi-Masque", 24, 18, decor="lrW", mur=True)
vest1 = C("vestiaire_quais", 10, "Le Vestiaire des quais", mur=True)
parvis = C("parvis_theatre", 11, "Le Parvis du théâtre", 28, 20, decor="nGla")
salle = C("theatre_salle", 12, "Le Théâtre, la salle", 28, 20, decor="lG", mur=True)
vest2 = C("theatre_loges", 13, "Le Théâtre, les loges", mur=True)
scene = C("theatre_scene", 14, "Le Théâtre, la scène", 28, 20, decor="rlZ", mur=True)
sans_nom = C("quartier_sans_nom", 15, "Le Quartier sans nom", 28, 20, decor="raW")
miroirs = C("maison_miroirs", 16, "La Maison des miroirs", 26, 18, decor="WWWW", mur=True)
statues = C("jardin_statues", 17, "Le Jardin des statues", 28, 20, decor="nnAA")
fontaine = C("fontaine_masquee", 18, "La Fontaine masquée", 26, 18, decor="aAn")
toits_1 = C("toits_rouges", 19, "Les Toits, côté ruelles", 28, 20, [(7, 10, 5, 7, True), (21, 10, 5, 7, False)], decor="al")
toits_2 = C("toits_lune", 20, "Les Toits, côté lune", 28, 18, decor="arn")
clocher = C("clocher", 21, "Le Clocher", 24, 18, decor="Gl", mur=True)
sombres = C("ruelles_sombres", 22, "Les Ruelles sombres", 28, 20, decor="rZr")
brume = C("quai_brume", 23, "Le Quai de la brume", 28, 18, decor="lr")
passerelle = C("passerelle", 24, "La Passerelle du palais", 28, 18, [(7, 9, 5, 6, True), (21, 9, 5, 6, True)], decor="lG")
grille = C("grille_palais", 25, "La Grille du palais", 28, 20, decor="AnG")
hall = C("palais_hall", 26, "Le Palais, le hall", 28, 20, decor=SALLE, mur=True)
vest3 = C("palais_vestiaire", 27, "Le Palais, le grand vestiaire", mur=True)
danse = C("palais_danse", 28, "Le Palais, la salle des pas", 28, 18, decor=SALLE, mur=True)
bal = C("palais_bal", 29, "Le Palais, le Grand Bal", 30, 22, decor="Gl", mur=True)
terrasse = C("terrasse_aube", 30, "La Terrasse du matin", 26, 20, decor="Aan")

for c, (w, h) in ((vest1, (19, 13)), (vest2, (25, 13)), (vest3, (25, 17))):      # tailles des grilles de tentures
    c.w, c.h = w, h
    c.gr = monde.Grille(w, h); c.gr.rect(0, 0, w - 1, h - 1, "#")

relier(ruelle, "E", 8, porte, "O", 8)
relier(porte, "N", 12, pervenche, "S", 10)
relier(porte, "E", 8, place, "O", 11)
relier(place, "N", 15, parvis, "S", 13)              # au nord : le théâtre
relier(parvis, "N", 13, salle, "S", 13)
relier(place, "E", 11, marche, "O", 9)               # à l'est : le marché, l'auberge, les musiciens
relier(marche, "N", 13, auberge, "S", 11)
relier(marche, "E", 9, musiciens, "O", 8)
relier(musiciens, "E", 8, statues, "O", 9)
relier(statues, "N", 13, fontaine, "S", 12)
relier(statues, "E", 9, sans_nom, "O", 9)
relier(sans_nom, "N", 13, miroirs, "S", 12)
relier(place, "S", 15, quai, "N", 14)                # au sud : les quais, les toits, le clocher
relier(quai, "E", 8, pont, "O", 8)
relier(toits_1, "E", 9, toits_2, "O", 8)
relier(toits_2, "N", 13, clocher, "S", 11)
relier(quai, "O", 8, sombres, "E", 9)                # à l'ouest des quais : vers le palais
relier(sombres, "S", 13, brume, "N", 13)
relier(brume, "O", 8, passerelle, "E", 8)
relier(passerelle, "O", 8, grille, "E", 9)
relier(grille, "N", 13, hall, "S", 13)

gate(place, "E", 11, "mq_masques_mis"); gate(place, "N", 15, "mq_masques_mis"); gate(place, "S", 15, "mq_masques_mis")
gate(statues, "E", 9, "ombre_mqom")
gate(sombres, "S", 13, "provoc_mqpv")
gate(brume, "O", 8, "egide_mqeg")
gate(passerelle, "O", 8, "roc_mqroc")
gate(grille, "N", 13, "mq_palais_ouvert")
pont_cond(toits_1, (13, 10), (14, 10), "jamais_mq", "=")

for c in CARTES:
    c.exterieur = not c.mur                                  # dedans, la lumière des lampes
    if c in (vest1, vest2, vest3): c.ambiance = "poussiere"; continue
    terrain(c)
    if c.mur:
        portes = {(x, y) for cases in c.ponts_resolus.values() for (x, y, _) in cases}
        for y in range(c.h):
            for x in range(c.w):
                if c[x, y] == "~" and (x, y) not in portes: c[x, y] = "#"
                elif c[x, y] in "=:,": c[x, y] = "m"
        c.sol_orne, c.ambiance = "m", "poussiere"
        c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]


# ---------------------------------------------------------------------------
# Les vestiaires : des pièces séparées par des tentures de couleur
# ---------------------------------------------------------------------------
def explorer(liens, porteurs, depart):
    """États (pièce, masque) ; renvoie {état: nombre de changements et de pas}."""
    vus, f = {(depart, 0): 0}, deque([(depart, 0)])
    while f:
        p, m = f.popleft()
        suite = [(q, m) for q, k in liens[p] if k == 0 or k == m]
        if p in porteurs: suite.append((p, porteurs[p]))
        for e in suite:
            if e not in vus: vus[e] = vus[p, m] + 1; f.append(e)
    return vus


def vestiaire(c, nx, ny, depart, but, graine, vise):
    """Tire au sort des plans jusqu'à en trouver un qui demande au moins `vise` étapes, où l'on n'est jamais coincé."""
    rnd = random.Random(graine)
    P = [(i, j) for j in range(ny) for i in range(nx)]
    meilleur = (0, None)
    for _ in range(60000):
        liens = {p: [] for p in P}
        for (i, j) in P:
            for q in ((i + 1, j), (i, j + 1)):
                if q in liens:
                    k = rnd.choices((None, 0, 1, 2, 3), (3, 1, 3, 3, 3))[0]
                    if k is not None: liens[i, j].append((q, k)); liens[q].append(((i, j), k))
        libres = [p for p in P if p != but]
        porteurs = dict(zip(rnd.sample(libres, min(len(libres), rnd.randint(3, 4 + (nx > 3)))), (1, 2, 3, rnd.randint(1, 3), rnd.randint(1, 3))))
        vus = explorer(liens, porteurs, depart)
        fins = [n for (p, m), n in vus.items() if p == but]
        if not fins or len({p for p, _ in vus}) < len(P) - 1: continue
        n = min(fins)
        if n <= meilleur[0]: continue
        if any(not any(p == but for p, _ in explorer_de(liens, porteurs, e)) or not any(p == depart for p, _ in explorer_de(liens, porteurs, e)) for e in vus): continue
        meilleur = (n, (liens, porteurs))
        if n >= vise: break
    n, (liens, porteurs) = meilleur
    print(c.nom, ":", n, "étapes au moins")
    for (i, j) in P:
        c.rect(1 + i * 6, 1 + j * 4, 5 + i * 6, 3 + j * 4, "m")
        for (q, k) in liens[i, j]:
            t = "muoT"[k]
            if q == (i + 1, j): c[6 + i * 6, 2 + j * 4] = t
            if q == (i, j + 1): c[3 + i * 6, 4 + j * 4] = t
    c.solution = chemin_masques(liens, porteurs, depart, but)
    for (i, j), k in porteurs.items():
        x, y = 1 + i * 6, 1 + j * 4
        c[x, y] = str(k); c.l("examiner %d %d mq_prendre_%d" % (x, y, k)); c.voir(x + 1, y, "masque")
    for (i, j) in P:                                          # deux lampions par pièce, dans des coins libres
        x, y = 5 + i * 6, (1 if (i + j) % 2 else 3) + j * 4
        c[x, y] = "l" if (i, j) != but else "m"
    for y in range(c.h):                                      # pour la vérification du constructeur, tout s'ouvre
        for x in range(c.w):
            if c[x, y] in "uoT": c.ouvrir.append((x, y, "m"))
    FIGEES.append(c)
    return lambda p: (3 + p[0] * 6, 2 + p[1] * 4)


def explorer_de(liens, porteurs, e0):
    vus, f = {e0}, [e0]
    while f:
        p, m = f.pop()
        for e in [(q, m) for q, k in liens[p] if k == 0 or k == m] + ([(p, porteurs[p])] if p in porteurs else []):
            if e not in vus: vus.add(e); f.append(e)
    return vus


def chemin_masques(liens, porteurs, depart, but):
    prec, f = {(depart, 0): None}, deque([(depart, 0)])
    noms = {1: "renard", 2: "lune", 3: "soleil"}; dirs = {(1, 0): "droite", (-1, 0): "gauche", (0, 1): "bas", (0, -1): "haut"}
    while f:
        e = p, m = f.popleft()
        if p == but:
            out = []
            while prec[e]:
                a = prec[e]
                out.append("masque " + noms[e[1]] if a[0] == e[0] else dirs[e[0][0] - a[0][0], e[0][1] - a[0][1]]); e = a
            return out[::-1]
        for s in [(q, m) for q, k in liens[p] if k == 0 or k == m] + ([(p, porteurs[p])] if p in porteurs else []):
            if s not in prec: prec[s] = (p, m); f.append(s)


def sortie_vestiaire(c, piece, cote, dest, entree_dest, nom):
    """Une ouverture d'une case dans le mur du bord, au milieu d'une pièce."""
    (i, j) = piece
    x, y = 3 + i * 6, 2 + j * 4
    bx, by = {"N": (x, 0), "S": (x, c.h - 1), "O": (0, y), "E": (c.w - 1, y)}[cote]
    ix, iy = {"N": (x, 1), "S": (x, c.h - 2), "O": (1, y), "E": (c.w - 2, y)}[cote]
    c[bx, by] = "m"
    c.entree(nom, ix, iy, {"N": "bas", "S": "haut", "O": "droite", "E": "gauche"}[cote])
    c.l("sortie %d %d %s %s" % (bx, by, dest, entree_dest)); c.voir(bx, by, "sortie")


def vers_vestiaire(c, cote, pos, v, entree, nom):
    """Côté carte ordinaire : le passage vers un vestiaire."""
    c.ouverture(cote, pos, 2, v.nom, entree, nom)


# quais -> vestiaire -> toits ; salle -> loges -> scène ; hall -> grand vestiaire -> salle des pas
at = vestiaire(vest1, 3, 3, (1, 2), (1, 0), 7, 9)
sortie_vestiaire(vest1, (1, 2), "S", pont.nom, "vestiaire", "pont"); sortie_vestiaire(vest1, (1, 0), "N", toits_1.nom, "vestiaire", "toits")
at = vestiaire(vest2, 4, 3, (0, 2), (3, 0), 11, 13)
sortie_vestiaire(vest2, (0, 2), "O", salle.nom, "loges", "salle"); sortie_vestiaire(vest2, (3, 0), "E", scene.nom, "loges", "scene")
at = vestiaire(vest3, 4, 4, (1, 3), (2, 0), 23, 17)
sortie_vestiaire(vest3, (1, 3), "S", hall.nom, "vestiaire", "hall"); sortie_vestiaire(vest3, (2, 0), "N", danse.nom, "vestiaire", "danse")


def percer(c, cote, pos, v, entree, nom):
    """Ouvre un passage de deux cases vers un vestiaire (après terrain) et le relie au centre."""
    avant = len(c.taillages)
    vers_vestiaire(c, cote, pos, v, entree, nom)
    if c.mur: c.taillages[avant:] = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages[avant:]]
    sol = "m" if c.mur else ":"
    for k in range(2):
        x, y, dx, dy = {"N": (pos + k, 0, 0, 1), "S": (pos + k, c.h - 1, 0, -1), "O": (0, pos + k, 1, 0), "E": (c.w - 1, pos + k, -1, 0)}[cote]
        while c[x, y] in "~#": c[x, y] = sol if sol == "m" else "="; x += dx; y += dy


percer(pont, "N", 21, vest1, "pont", "vestiaire"); percer(toits_1, "S", 6, vest1, "toits", "vestiaire")
percer(salle, "E", 9, vest2, "salle", "loges"); percer(scene, "O", 9, vest2, "scene", "loges")
percer(hall, "N", 13, vest3, "hall", "vestiaire"); percer(danse, "S", 13, vest3, "danse", "vestiaire")
gate_h = [(13, 1), (14, 1), (13, 2), (14, 2)]
for (x, y) in gate_h:                                        # le grand vestiaire ne s'ouvre qu'à la bonne réponse
    hall[x, y] = "~"; hall.ouvrir.append((x, y, "m")); hall.l("si choix_mqportrait tuile %d %d m" % (x, y))


# ---------------------------------------------------------------------------
# Deux ordres à trouver : les cloches et la danse
# ---------------------------------------------------------------------------
def ordre(c, noms, y, x0, pas, code, porte_, regle, ok, err, prefixe):
    for k, nom in enumerate(noms):
        x = x0 + pas * k
        for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)): c[a, b] = "#"
        c[x, y] = str(k + 1); c[x, y - 1] = "m"; c.voir(x, y - 1, "dalle %d" % (k + 1))
        c[x, y - 3] = "n"; c.l("panneau %d %d %s_%s" % (x, y - 3, prefixe, nom)); c.voir(x, y - 2, nom)
        c[x, y - 2] = "m"
    c.l("enigme %s porte %d %d ok %s erreur %s" % (code, porte_[0], porte_[1], ok, err), "si enigme_%s tuile %d %d O" % (c.nom[:24], *porte_))
    c[porte_] = "D"; c.ouvrir.append((*porte_, "O"))
    c[regle[0], regle[1]] = "<"; c.l("panneau %d %d %s_regle" % (regle[0], regle[1], prefixe)); c.voir(regle[0], regle[1] + 1, "règle")


ordre(clocher, ("petite", "moyenne", "grande", "felee"), 13, 4, 5, "2431", (12, 1), (12, 7), "mq_cloches_ok", "mq_cloches_erreur", "mq_cloche")
for (a, b) in ((11, 0), (12, 0), (13, 0), (11, 1), (13, 1), (11, 2), (13, 2), (11, 3), (13, 3)): clocher[a, b] = "#"
clocher[12, 1] = "c"; clocher[12, 2] = "D"; clocher[12, 3] = "m"; clocher[12, 4] = "m"
clocher.L = [l.replace("porte 12 1 ", "porte 12 2 ").replace("tuile 12 1 O", "tuile 12 2 O") for l in clocher.L]
clocher.ouvrir = [(x, 2 if (x, y) == (12, 1) else y, q) for x, y, q in clocher.ouvrir]
clocher.l("coffre mq_c_clocher 12 1 mq_coffre Chocolat du carnaval"); clocher.voir(12, 1, "coffre")
ordre(danse, ("rose", "cygne", "flamme", "vent"), 10, 5, 6, "4132", (13, 1), (14, 4), "mq_danse_ok", "mq_danse_erreur", "mq_pas")

# la salle des pas mène au bal, une fois la danse dansée
for (a, b) in ((12, 0), (13, 0), (14, 0), (12, 1), (14, 1), (12, 2), (14, 2)): danse[a, b] = "#"
danse[13, 0] = "m"; danse[13, 1] = "D"; danse[13, 2] = "m"; danse[13, 3] = "m"
danse.entree("bal", 13, 2, "bas"); danse.l("sortie 13 0 %s danse" % bal.nom); danse.voir(13, 0, "sortie vers le bal")
bal.ouverture("S", 14, 2, danse.nom, "bal", "danse")
bal.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in bal.taillages]
for k in (14, 15):
    y = bal.h - 1
    while bal[k, y] == "#": bal[k, y] = "m"; y -= 1


# ---------------------------------------------------------------------------
# Placements
# ---------------------------------------------------------------------------
def une_fois(c, nom):
    c.debut.append("au_chargement mq_%s_ev" % nom)
    ev("== mq_%s_ev\nsi_pas vu_mq_%s\nattendre 10\ndialogue mq_%s\ndrapeau vu_mq_%s" % (nom, nom, nom, nom))


def maisons(c, liste):
    for (x, y) in liste: c[x, y] = "h"; c.voir(x, y + 1, "maison")


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre mq_c_%s %d %d mq_coffre Chocolat du carnaval" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


ruelle.entree("porte", 13, 9, "haut"); ruelle.depart = (13, 9)
ruelle.debut.append("au_chargement mq_arrivee_ev")
panneau(ruelle, 17, 7, "<", "mq_affiche")
une_fois(porte, "porte")
pnj(porte, "portier", 20, 7, "gauche", "mq_portier")
pnj(pervenche, "pervenche", 11, 6, "bas", "mq_pervenche_ev", genre="evenement")
panneau(pervenche, 15, 5, "Z", "mq_mannequin"); panneau(pervenche, 7, 5, "W", "mq_miroir_atelier")
pervenche.debut.append("au_chargement mq_masques_ev")
panneau(place, 16, 11, "n", "mq_statue_place")
maisons(place, ((6, 6), (10, 5), (22, 5), (26, 7), (6, 17), (25, 17)))
pnj(place, "passant", 12, 13, "droite", "mq_passant", "si_pas mq_fini "); pnj(place, "danseuse", 20, 9, "bas", "mq_danseuse", "si_pas mq_fini ")
pnj(place, "dame", 11, 9, "droite", "mq_dame", "si_pas mq_fini ")
pnj(place, "passant2", 18, 13, "gauche", "mq_passant_fin", "si mq_fini "); pnj(place, "dame2", 13, 9, "bas", "mq_dame_fin", "si mq_fini ")
une_fois(place, "place")
for x in (9, 13, 17): marche[x, 8] = "}"
marche.l("panneau 13 8 mq_etal"); marche.voir(13, 9, "étal")
pnj(marche, "homme", 11, 12, "haut", "mq_homme"); marche.l("rencontre 21 14 mq_masques")
pnj(auberge, "crispin", 12, 5, "bas", "mq_crispin")
pnj(auberge, "renard", 7, 8, "bas", "mq_renard", "si_pas mq_inv_1 "); pnj(auberge, "chouette", 10, 9, "bas", "mq_chouette", "si_pas mq_inv_1 ")
pnj(auberge, "chat", 14, 9, "bas", "mq_chat", "si_pas mq_inv_1 "); pnj(auberge, "cerf", 17, 8, "bas", "mq_cerf", "si_pas mq_inv_1 ")
auberge.l("examiner 12 12 mq_table_ev"); auberge[12, 12] = "{"; auberge.voir(12, 11, "table des accusations")
auberge.debut.append("au_chargement mq_auberge_ev")
pnj(musiciens, "chanteuse", 14, 7, "bas", "mq_chanteuse"); panneau(musiciens, 17, 7, "r", "mq_etui"); musiciens.l("rencontre 21 12 mq_danseurs")
epreuve(statues, "ombre", "mqom", 19, 7, "v", (19, 8), True)
panneau(statues, 9, 7, "n", "mq_statue_vide"); statues.l("rencontre 9 13 mq_pages"); une_fois(statues, "statues")
epreuve(fontaine, "source", "mqsrc", 13, 7, "{", (13, 8)); coffre(fontaine, "fontaine", 6, 11)
maisons(sans_nom, ((6, 5), (12, 4), (20, 5), (8, 14), (21, 14)))
pnj(sans_nom, "petite", 14, 9, "bas", "mq_petite_ev", "si_pas mq_fini ", "evenement"); pnj(sans_nom, "margot", 14, 9, "bas", "mq_margot", "si mq_fini ")
panneau(sans_nom, 17, 12, "<", "mq_plaques"); une_fois(sans_nom, "sans_nom")
panneau(miroirs, 13, 5, "W", "mq_grand_miroir"); coffre(miroirs, "miroirs", 19, 11); miroirs.debut.append("au_chargement mq_miroirs_ev")
ev("== mq_miroirs_ev\nsi_pas vu_mq_miroirs\nattendre 10\ndialogue mq_miroirs\ndrapeau vu_mq_miroirs")
for (x, y) in ((4, 14), (9, 15), (22, 15)):
    if quai[x, y] == "~": quai[x, y] = "p"
pnj(quai, "odilon", 14, 11, "haut", "mq_odilon"); panneau(quai, 20, 7, "r", "mq_filet"); quai.l("rencontre 7 7 mq_masques")
pont.l("rencontre 7 6 mq_danseurs"); une_fois(pont, "pont")
for v in (vest1, vest2, vest3): pass
une_fois(vest1, "vestiaire")
toits_1[9, 9] = "@"; toits_1[19, 9] = "@"
toits_1.l("portail mqp 9 9", "portail mqp 19 9", "si portail_mqp tuile 9 9 &", "si portail_mqp tuile 19 9 &", "rencontre 22 13 mq_masques")
toits_1.voir(9, 10, "portail"); toits_1.voir(19, 10, "portail"); une_fois(toits_1, "toits")
toits_2.l("rencontre 9 6 mq_mix"); panneau(toits_2, 18, 7, "n", "mq_gargouille")
une_fois(clocher, "clocher")
epreuve(sombres, "provoc", "mqpv", 12, 8, "Z", (12, 9), True); sombres.l("rencontre 20 6 mq_pages"); une_fois(sombres, "sombres")
epreuve(brume, "egide", "mqeg", 13, 7, "{", (13, 8)); brume.l("rencontre 20 12 mq_mix"); une_fois(brume, "brume")
epreuve(passerelle, "roc", "mqroc", 7, 6, "v", (7, 7), True); passerelle.l("rencontre 21 6 mq_danseurs")
grille[17, 7] = "<"; grille.l("examiner 17 7 mq_registre_ev", "rencontre 8 13 mq_mix"); grille.voir(17, 8, "registre"); une_fois(grille, "grille")
une_fois(parvis, "parvis"); pnj(parvis, "regisseur", 17, 9, "gauche", "mq_regisseur"); panneau(parvis, 9, 7, "<", "mq_programme")
for y in (6, 9, 12):
    for x in (7, 9, 11, 16, 18, 20):
        if salle[x, y] == "m": salle[x, y] = "r"
pnj(salle, "spectatrice", 14, 8, "haut", "mq_spectatrice"); une_fois(salle, "salle")
scene.l("si_pas mq_souffleur_vaincu rencontre 15 9 mq_souffleur mq_apres_souffleur"); coffre(scene, "scene", 21, 13); une_fois(scene, "scene")
for k, (x, nom) in enumerate(((8, "lune"), (14, "soleil"), (20, "etoile"))): panneau(hall, x, 6, "W", "mq_portrait_" + nom)
hall[14, 11] = "{"; hall.l("examiner 14 11 mq_portrait_ev", "rencontre 7 13 mq_pages"); hall.voir(14, 12, "pupitre"); une_fois(hall, "hall")
une_fois(danse, "danse")
bal[15, 4] = "{"; bal.voir(15, 5, "lustre")
bal.l("si_pas mq_bal_vaincu rencontre 15 10 mq_bal mq_apres_bal", "examiner 15 4 mq_lustre_ev"); une_fois(bal, "bal")
terrasse.entree("bal", 13, 13, "haut"); terrasse.depart = (13, 13)
terrasse[13, 5] = "Y"; terrasse.voir(13, 6, "porte de lumière")
terrasse.l("examiner 13 5 mq_porte_suivante_ev", "examiner 7 12 mq_retour_ev"); terrasse[7, 12] = "<"; terrasse.voir(7, 13, "borne")
pnj(terrasse, "pervenche", 17, 9, "gauche", "mq_pervenche_aube"); pnj(terrasse, "margot", 9, 9, "droite", "mq_margot_aube")
terrasse.debut.append("au_chargement mq_aube_ev")
place.l("examiner 26 14 mq_borne_ev"); place[26, 14] = "<"; place.voir(25, 14, "borne"); place.entree("borne", 25, 14, "gauche")

# =============================================================================
# Événements
# =============================================================================
for k, n in ((1, "renard"), (2, "lune"), (3, "soleil")):
    ev("== mq_prendre_%d\nmasque %d" % (k, k))
ev("""== mq_arrivee_ev
si_pas mq_arrivee_vue
attendre 20
cinematique masques_vue
dialogue mq_arrivee
fin_cinematique
dialogue mq_arrivee_2
drapeau mq_arrivee_vue
sauvegarder""")
ev("""== mq_masques_ev
si_pas mq_masques_mis
attendre 10
dialogue mq_pervenche
drapeau mq_masques_mis
flash
dialogue mq_pervenche_2
sauvegarder""")
ev("== mq_pervenche_ev\ndialogue_selon mq_fini mq_pervenche_fin mq_pervenche_rappel")
ev("""== mq_auberge_ev
si_pas vu_mq_auberge
attendre 10
dialogue mq_auberge
drapeau vu_mq_auberge
dialogue mq_karia
sauvegarder""")
ev("""== mq_table_ev
arreter_si mq_inv_1
dialogue mq_table
choix mqcerf 4 Le Renard|La Chouette|Le Chat|Le Cerf
dialogue_selon choix_mqcerf mq_table_ok mq_table_non
arreter_si_pas choix_mqcerf
cacher cerf
flash
drapeau mq_inv_1
objet Invitation dorée
sauvegarder""")
ev("""== mq_apres_souffleur
drapeau mq_souffleur_vaincu
dialogue mq_souffleur_vaincu
drapeau mq_inv_2
objet Invitation dorée
sauvegarder""")
ev("""== mq_petite_ev
dialogue_selon vu_mq_petite mq_petite_encore mq_petite
arreter_si vu_mq_petite
drapeau vu_mq_petite""")
ev("""== mq_registre_ev
dialogue mq_grille_lire
arreter_si mq_palais_ouvert
arreter_si_pas mq_inv_1
arreter_si_pas mq_inv_2
arreter_si_pas enigme_masques_clocher
drapeau mq_palais_ouvert
@@GRILLE@@secousse 10
dialogue mq_grille_ouverte
sauvegarder""")
ev("""== mq_portrait_ev
arreter_si choix_mqportrait
dialogue mq_portrait
choix mqportrait 2 La Lune|Le Soleil|L'Étoile
dialogue_selon choix_mqportrait mq_portrait_ok mq_portrait_non
arreter_si_pas choix_mqportrait
%sflash""" % "".join("tuile %d %d m\n" % q for q in gate_h))
ev("""== mq_apres_bal
drapeau mq_bal_vaincu
dialogue mq_bal_vaincu
cinematique masques_tombent
dialogue mq_eclat
fin_cinematique
objet Éclat du Cœur d'Aube
drapeau eclat_aube_2
drapeau mq_fini
dialogue mq_matin
flash
sauvegarder
aller masques_terrasse_aube bal""")
ev("== mq_lustre_ev\ndialogue_selon mq_fini mq_lustre_apres mq_lustre")
ev("== mq_aube_ev\nsi_pas vu_mq_aube\nattendre 20\ndialogue mq_aube\ndrapeau vu_mq_aube\nsauvegarder")
ev("== mq_retour_ev\ndialogue mq_retour\nchoix mqre 1 Redescendre en ville|Rester ici\narreter_si_pas choix_mqre\nflash\naller masques_grande_place borne")
ev("== mq_borne_ev\ndialogue_selon mq_fini mq_borne mq_borne_avant\narreter_si_pas mq_fini\nchoix mqbo 1 Monter à la terrasse|Rester ici\narreter_si_pas choix_mqbo\nflash\naller masques_terrasse_aube bal")
ev("== mq_porte_suivante_ev\ndialogue mq_porte_suivante\nchoix mqsu 1 Entrer dans la Bibliothèque|Pas encore\narreter_si_pas choix_mqsu\nflash\nsecousse 12\naller livres_perron porte")

if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    monde.EVENEMENTS[:] = [e.replace("@@GRILLE@@", "".join("tuile %d %d %s\n" % q for q in grille.ponts_resolus["mq_palais_ouvert"])) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in FIGEES: c.tailler()
        else: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(41, "Chapitre 4, Cité des Masques", M["outil"])
    print("masques :", n, "cartes")

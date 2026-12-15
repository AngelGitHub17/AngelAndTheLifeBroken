"""Outils communs aux laboratoires d'Angel (chapitre 2) : coffres, arrivées, portes,
panneaux, circuits laser, vannes et leviers. `configurer(prefixe_textes)` choisit le
préfixe des événements générés (l1_, l2_, …)."""
from itertools import product

from monde import ev, atteignables, D4
from construire_prison import Grille
from construire_reflets import rayon, SLASH, ANTI  # noqa: F401

P = {"t": "l1_"}
PORTES = {}


def configurer(prefixe):
    P["t"] = prefixe
    PORTES.clear()


def coffre(c, id_, x, y, objet, texte):
    c[x, y] = "c"
    c.l("coffre %s %d %d %s %s" % (id_, x, y, texte, objet))
    c.voir(x, y, "coffre " + id_)


def arrivee(c, scene, flag=None):
    flag = flag or "vu_" + c.nom
    e = P["t"] + "arr_" + c.court
    ev("== %s\nsi_pas %s\nattendre 10\ndialogue %s\ndrapeau %s" % (e, flag, scene, flag))
    c.debut.append("au_chargement " + e)


def porte(c, cases, drapeau):
    """Une porte de laboratoire fermée (D) qui s'ouvre quand `drapeau` est levé."""
    PORTES[drapeau] = cases
    for (x, y) in cases:
        c[x, y] = "D"
        c.ouvrir.append((x, y, "O"))
        c.l("si %s tuile %d %d O" % (drapeau, x, y))


def panneau(c, x, y, texte):
    c.l("panneau %d %d %s" % (x, y, texte))
    c.voir(x, y, "panneau " + texte)


def circuit(c, nom, depart, coins, cible, faux=(), acces=None, condition=""):
    """Un circuit laser : émetteur `depart` = (x, y, direction), miroirs aux `coins`,
    récepteur `cible`. TOUS les miroirs sont posés dans le mauvais sens ; on vérifie
    qu'une solution existe et que chaque miroir peut être tourné."""
    gr = c.gr
    px, py, d = depart
    gr[px, py] = "!"
    x, y = px, py
    points = list(coins) + [cible]
    bons = {}
    for i, (cx, cy) in enumerate(points):
        dx = (cx > x) - (cx < x)
        dy = (cy > y) - (cy < y)
        assert dx == 0 or dy == 0, (nom, "coin non aligné", (x, y), (cx, cy))
        while (x + dx, y + dy) != (cx, cy):
            x += dx; y += dy
            if gr[x, y] not in ",~":
                gr[x, y] = ","
        x, y = cx, cy
        if i < len(coins):
            nx, ny = points[i + 1]
            d_out = "droite" if nx > cx else "gauche" if nx < cx else "bas" if ny > cy else "haut"
            d_in = {(1, 0): "droite", (-1, 0): "gauche", (0, 1): "bas", (0, -1): "haut"}[(dx, dy)]
            bons[(cx, cy)] = "/" if SLASH[d_in] == d_out else "\\"
    for pos, ch in bons.items():
        gr[pos] = "\\" if ch == "/" else "/"
    gr[cible] = "0"
    for (fx, fy, ch) in faux:
        gr[fx, fy] = ch
    assert rayon(gr, px, py, d)[0] != cible, (nom, "déjà résolu")
    miroirs = [(a, b) for b in range(gr.h) for a in range(gr.w) if gr[a, b] in "/\\"]
    acc = atteignables(gr, acces or c.depart)
    for (mx, my) in miroirs:
        assert any((mx + a, my + b) in acc for a, b in D4), (nom, "miroir inaccessible", mx, my)
    sol = 0
    for combo in product("/\\", repeat=len(miroirs)):
        v = Grille(gr.w, gr.h)
        v.g = [ligne[:] for ligne in gr.g]
        for (mx, my), ch in zip(miroirs, combo):
            v[mx, my] = ch
        sol += rayon(v, px, py, d)[0] == cible
    assert sol, (nom, "aucune solution")
    c.l("%sprisme %d %d %s" % (condition, px, py, d),
        ("cible %s %d %d " + P["t"] + "laser_%s") % (nom, cible[0], cible[1], nom),
        "si cible_%s tuile %d %d 9" % (nom, cible[0], cible[1]))
    for (mx, my) in miroirs:
        c.voir(mx, my, "miroir")


def rangee(c, y, x0, x1, ch, pas=2):
    for x in range(x0, x1 + 1, pas):
        if c[x, y] == ",":
            c[x, y] = ch



def vanne(c, x, y, nom, cases, scene, deja):
    """Une vanne (machine) qui vide l'eau (%) des `cases` quand on l'examine."""
    c[x, y] = "{"
    for (a, b) in cases:
        c[a, b] = "%"
        c.ouvrir.append((a, b, ","))
        c.l("si vanne_%s tuile %d %d ," % (nom, a, b))
    c.l("examiner %d %d %svanne_%s" % (x, y, P["t"], nom))
    c.voir(x, y, "vanne " + nom)
    vide = "".join("tuile %d %d ,\n" % ab for ab in cases)
    ev("== %svanne_%s\ndialogue_selon vanne_%s %s %s\narreter_si vanne_%s\nsecousse 8\n%sdrapeau vanne_%s"
       % (P["t"], nom, nom, deja, scene, nom, vide, nom))

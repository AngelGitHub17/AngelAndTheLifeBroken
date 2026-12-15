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
        if not hasattr(c, "faisceau"):
            c.faisceau = set()
        c.faisceau |= {(a, b) for a in range(min(x, px if i == 0 else points[i - 1][0]), max(x, px if i == 0 else points[i - 1][0]) + 1)
                       for b in range(min(y, py if i == 0 else points[i - 1][1]), max(y, py if i == 0 else points[i - 1][1]) + 1)}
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


# ---------------------------------------------------------------------------
# v0.30 : meubler les laboratoires (DidiKaria : « garnir vraiment les labos de détail »)
# ---------------------------------------------------------------------------
STYLES = {
    # mobilier le long des murs, îlots au centre, décor des murs, sol (grilles, câbles)
    "maison": dict(bord="TTdllbrgvno", ilot="TT", mur="JtyJt", sol="mk"),
    "lac":    dict(bord="TlbrvgTzn", ilot="TT", mur="jjtjy", sol="mk"),
    "forge":  dict(bord="buzvbTru", ilot="uz", mur="ttJt", sol="mkk"),
    "orage":  dict(bord="|gvzbT|r", ilot="|g", mur="tyty", sol="kkm"),
    "temps":  dict(bord="ZldTlrnu", ilot="ZT", mur="hJyh", sol="mk"),
}


def _proteges(c):
    """Cases à ne jamais meubler : objets, passages, faisceaux et leurs abords."""
    import re
    pts = set()
    for ligne in c.L + c.debut:
        for a, b in re.findall(r"(?<![\w])(\d+) (\d+)(?![\w])", ligne):
            pts.add((int(a), int(b)))
    pts |= {(x, y) for (x, y, _) in c.cibles}
    pts |= {(x, y) for (x, y, _) in c.ouvrir}
    for t in c.taillages:
        if t[0] == "passage":
            pts |= {(t[1], t[2]), (t[3], t[4])}
    autour = set()
    for (x, y) in pts:
        autour |= {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    for t in c.taillages:                     # deux cases devant chaque passage
        if t[0] == "passage":
            x, y, ix, iy = t[1], t[2], t[3], t[4]
            dx, dy = ix - x, iy - y
            for k in range(1, 4):
                for e in (-1, 0, 1):
                    autour.add((ix + dx * k + (e if dy else 0), iy + dy * k + (e if dx else 0)))
    autour |= getattr(c, "faisceau", set())
    for (x, y) in getattr(c, "faisceau", set()):
        autour |= {(x + dx, y + dy) for dx, dy in D4}
    return autour


def meubler(c, style, graine=0):
    """Mobilier le long des murs, décor des murs, grilles et câbles au sol, îlots au centre.
    Chaque meuble n'est gardé que si tout reste accessible."""
    import random
    st = STYLES[style]
    rnd = random.Random(sum(map(ord, c.nom)) * 13 + graine)
    gr = c.gr
    c.tailler()                               # les passages d'abord, sinon rien n'est « accessible »
    assert c._accessible(), c.nom
    interdit = _proteges(c)
    # les rencontres et les personnages doivent rester accessibles
    import re
    for ligne in c.L:
        m = re.match(r"(?:si_pas \S+ |si \S+ )*(?:rencontre|pnj \S+ \S+) (\d+) (\d+)", ligne)
        if m:
            c.cibles.append((int(m.group(1)), int(m.group(2)), "rencontre/pnj"))
    # 1. décor des murs (rangée de face, au-dessus du sol)
    for x in range(1, c.w - 1):
        if gr[x, 1] == "#" and gr[x, 0] == "#" and gr[x, 2] not in "#" and (x, 1) not in interdit \
                and (x, 2) not in interdit and rnd.random() < 0.42:
            if gr[x - 1, 1] == "#" or x < 2:
                gr[x, 1] = rnd.choice(st["mur"])
    # 2. mobilier le long des murs (par petites séries)
    bord = [(x, y) for y in range(2, c.h - 1) for x in range(1, c.w - 1)
            if gr[x, y] == "," and (gr[x - 1, y] == "#" or gr[x + 1, y] == "#" or gr[x, y - 1] in "#Jtyjh"
                                    or gr[x, y + 1] == "#")]
    rnd.shuffle(bord)
    for (x, y) in bord:
        if (x, y) in interdit or gr[x, y] != "," or rnd.random() > 0.55:
            continue
        ch = rnd.choice(st["bord"])
        gr[x, y] = ch
        if c._accessible():
            # parfois un deuxième meuble identique juste à côté (paillasses, étagères)
            for (a, b) in ((x + 1, y), (x - 1, y), (x, y + 1)):
                if 0 < a < c.w - 1 and 0 < b < c.h - 1 and gr[a, b] == "," and (a, b) not in interdit \
                        and rnd.random() < 0.35:
                    gr[a, b] = ch
                    if not c._accessible():
                        gr[a, b] = ","
                    break
        else:
            gr[x, y] = ","
    # 3. îlots au centre des grandes salles
    if c.w * c.h >= 300:
        for _ in range(3 if c.w * c.h >= 420 else 2):
            for _essai in range(40):
                x, y = rnd.randint(4, c.w - 6), rnd.randint(5, c.h - 5)
                cases = [(x, y), (x + 1, y)]
                if all(gr[a, b] == "," and (a, b) not in interdit for (a, b) in cases) and \
                        all(gr[a + dx, b + dy] == "," for (a, b) in cases for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                            if (a + dx, b + dy) not in cases):
                    for (a, b), ch in zip(cases, st["ilot"]):
                        gr[a, b] = ch
                    if c._accessible():
                        interdit |= {(a + dx, b + dy) for (a, b) in cases for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)}
                        break
                    for (a, b) in cases:
                        gr[a, b] = ","
    # 4. sol : grilles et câbles (on marche dessus)
    for y in range(2, c.h - 1):
        for x in range(1, c.w - 1):
            if gr[x, y] == "," and (x, y) not in getattr(c, "faisceau", set()) and rnd.random() < 0.07:
                ch = rnd.choice(st["sol"])
                gr[x, y] = ch
                if ch == "k":                     # un câble court sur 2 ou 3 cases
                    for k in range(1, rnd.randint(2, 3)):
                        if x + k < c.w - 1 and gr[x + k, y] == "," and (x + k, y) not in getattr(c, "faisceau", set()):
                            gr[x + k, y] = "k"

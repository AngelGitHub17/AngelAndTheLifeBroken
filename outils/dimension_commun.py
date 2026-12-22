"""Outils communs aux dimensions du chapitre 2 : terrain (îles, clairières), chemins,
ponts qui apparaissent avec un drapeau, décor qui ne bloque jamais rien."""
import math
import random
import re

from labo_commun import _proteges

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
    c.ponts_resolus = {}
    for (cases0, drapeau, ch, etendre) in c.ponts_cond:
        cases = cases0
        # le pont s'allonge jusqu'à toucher la terre des deux côtés ; seules les cases de ciel changent
        (x0, y0), (x1, y1) = cases[0], cases[-1]
        dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
        while 0 < x0 - dx < c.w - 1 and 0 < y0 - dy < c.h - 1 and gr[x0 - dx, y0 - dy] == "~":
            x0 -= dx; y0 -= dy
        while 0 < x1 + dx < c.w - 1 and 0 < y1 + dy < c.h - 1 and gr[x1 + dx, y1 + dy] == "~":
            x1 += dx; y1 += dy
        ligne = [(x0 + k * dx, y0 + k * dy) for k in range(max(abs(x1 - x0), abs(y1 - y0)) + 1)]
        cases = [(x, y) for (x, y) in ligne if gr[x, y] in "~=:"]
        if not etendre:
            cases = list(cases0)
        for (x, y) in cases:
            gr[x, y] = "~"
            c.ouvrir.append((x, y, ch))
            c.l("si %s tuile %d %d %s" % (drapeau, x, y, ch))
        c.ponts_resolus.setdefault(drapeau, []).extend((x, y, ch) for (x, y) in cases)


def pont_cond(c, a, b, drapeau, ch="=", etendre=True):
    """Un pont (ligne droite de a à b) qui n'apparaît qu'avec `drapeau`."""
    (x0, y0), (x1, y1) = a, b
    cases = [(x, y) for x in range(min(x0, x1), max(x0, x1) + 1) for y in range(min(y0, y1), max(y0, y1) + 1)]
    c.ponts_cond.append((cases, drapeau, ch, etendre))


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
    sol = getattr(c, "sol_orne", ",")            # v0.41 : "m" pour l'intérieur des donjons
    terre = [(x, y) for y in range(1, c.h - 1) for x in range(1, c.w - 1) if gr[x, y] == sol]
    rnd.shuffle(terre)
    choix = getattr(c, "choix_decor", None) or ("AAaaarl" if not c.village else "Aalp")
    for (x, y) in terre:
        if (x, y) in interdit or gr[x, y] != sol:
            continue
        voisins = [gr[x + dx, y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        bord = any(v == "~" or (sol == "m" and v == "#") for v in voisins)
        if rnd.random() < (0.16 if bord else 0.09):
            gr[x, y] = rnd.choice(choix)
            if not c._accessible():
                gr[x, y] = sol
        elif sol == "," and rnd.random() < 0.12:
            gr[x, y] = rnd.choice(".f.")



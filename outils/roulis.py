"""Les caisses qui glissent (v0.63) : toutes ensemble, jusqu'au bout. Partagé par le générateur de cartes et le vérificateur."""
import collections
import random

DIRS = {"^": (0, -1), "_": (0, 1), "(": (-1, 0), ")": (1, 0)}


def pencher(caisses, libres, d):
    """caisses : un ensemble de cases ; libres : les cases de la fosse. Les caisses de devant bougent d'abord."""
    dx, dy = DIRS[d]
    C = set(caisses)
    for (x, y) in sorted(caisses, key=lambda q: -(q[0] * dx + q[1] * dy)):
        C.discard((x, y))
        while (x + dx, y + dy) in libres and (x + dx, y + dy) not in C: x += dx; y += dy
        C.add((x, y))
    return frozenset(C)


def explorer(depart, libres, plafond=60000):
    pr = {depart: None}; f = collections.deque([depart]); ordre = [depart]
    while f and len(pr) < plafond:
        e = f.popleft()
        for d in DIRS:
            n = pencher(e, libres, d)
            if n not in pr: pr[n] = (e, d); f.append(n); ordre.append(n)
    return pr, ordre


def chemin(pr, e):
    s = ""
    while pr[e]: e, d = pr[e]; s = d + s
    return s


def resoudre(caisses, croix, libres):
    """La plus courte suite de leviers qui met une caisse sur chaque croix ; None si c'est impossible."""
    pr, ordre = explorer(frozenset(caisses), frozenset(libres))
    return next((chemin(pr, e) for e in ordre if set(croix) <= e), None)


def inventer(w, h, nb, piliers, coups, graine):
    """Une fosse w x h, « nb » caisses, autant de croix, et une plus courte solution de « coups » leviers."""
    r = random.Random(graine)
    while True:
        cases = [(x, y) for x in range(w) for y in range(h)]
        P = set(r.sample(cases, piliers)); L = frozenset(q for q in cases if q not in P)
        dep = frozenset(r.sample(sorted(L), nb)); pr, ordre = explorer(dep, L)
        bons = [e for e in ordre if not (e & dep) and len(chemin(pr, e)) == coups]
        if bons and len({d for d in chemin(pr, bons[-1])}) >= 3:
            fin = r.choice(bons); return P, dep, fin, chemin(pr, fin)

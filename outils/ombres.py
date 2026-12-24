"""Marcher sur l'ombre des arbres (v0.65). Partagé par le générateur de cartes et le vérificateur.

La lumière a quatre sens (0 haut, 1 droite, 2 bas, 3 gauche : là où vont les ombres). Un cadran la tourne d'un quart de tour."""
import collections
import random

D = ((0, -1), (1, 0), (0, 1), (-1, 0))


def ombre(g, sens, long):
    O = set()
    for (x, y), c in g.items():
        if c != "A": continue
        for k in range(1, long + 1):
            q = (x + k * D[sens][0], y + k * D[sens][1]); t = g.get(q)
            if t == "v": O.add(q)
            elif t != ",": break
    return O


def resoudre(g, dep, sens, long, libres=",:+m="):
    """Le chemin qui tourne le moins de fois un cadran, jusqu'à « + ». Renvoie (tours, [(cadran, sens après)]) ou None."""
    O = [ombre(g, s, long) for s in range(4)]; e0 = (dep, sens); dist = {e0: (0, None, None)}; f = collections.deque([e0])
    while f:
        e = f.popleft(); (q, s) = e; n = dist[e][0]
        if g.get(q) == "+":
            r = []
            while dist[e][1]:
                if dist[e][2]: r.append((dist[e][2], e[1]))
                e = dist[e][1]
            return n, r[::-1]
        for d in D:
            p = (q[0] + d[0], q[1] + d[1]); c = g.get(p)
            if c and (c in libres or (c == "v" and p in O[s])):
                if (p, s) not in dist or dist[p, s][0] > n: dist[p, s] = (n, e, None); f.appendleft((p, s))
            elif c == "*" and g[q] != "v":
                z = (q, (s + 1) % 4)
                if z not in dist or dist[z][0] > n + 1: dist[z] = (n + 1, e, p); f.append(z)
    return None


def inventer(w, h, iles, arbres, cadrans, long, graine, essais=4000, vise=5):
    """Une étendue de blanc, des îles, des arbres, des cadrans ; on garde celle qui demande le plus de tours."""
    r = random.Random(graine); mieux = None
    for _ in range(essais):
        g = {(x, y): "v" for x in range(w) for y in range(h)}; I = [(w // 2 - 2, h - 2, 5, 2), (w // 2 - 2, 0, 5, 2)]
        for _k in range(iles): a, b = r.choice((2, 3, 3, 4)), r.choice((2, 2, 3)); I.append((r.randrange(0, w - a), r.randrange(2, h - b - 1), a, b))
        for x, y, a, b in I:
            for i in range(a):
                for j in range(b): g[x + i, y + j] = ","
        bout = (w // 2, 0); dep = (w // 2, h - 1); L = [q for q, c in g.items() if c == "," and q not in (bout, dep, (dep[0], h - 2), (bout[0], 1))]; r.shuffle(L)
        if len(L) < arbres + cadrans + 12: continue
        for q in L[:arbres]: g[q] = "A"
        bas = [q for q in L[arbres:] if q[1] >= h - 2]; reste = [q for q in L[arbres:] if q[1] < h - 2]
        if not bas: continue
        for q in [bas[0]] + reste[:cadrans - 1]: g[q] = "*"
        g[bout] = "+"; s = r.randrange(4); sol = resoudre(g, dep, s, long)
        if not sol: continue
        differents = len({c for c, _ in sol[1]}); note = min(sol[0], vise) + 2 * differents - max(0, sol[0] - vise)
        if mieux is None or note > mieux[0]: mieux = (note, g, s, sol)
    return mieux[1:]

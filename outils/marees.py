"""Les marées (v0.66). Partagé par le générateur de cartes et le vérificateur.

L'eau a trois niveaux : 1 basse mer (on passe sur le sable « 1 »), 2 mi-marée (sur les barques « 2 »), 3 pleine mer (sur les pontons « 3 »).
Une cloche « * » fait passer au niveau suivant ; on ne la sonne que depuis une île."""
import collections
import random

D = ((0, -1), (1, 0), (0, 1), (-1, 0))


def resoudre(g, dep, niveau, libres=",:+m="):
    """Le chemin qui sonne le moins de cloches, jusqu'à « + ». Renvoie (coups, [(cloche, niveau après)]) ou None."""
    e0 = (dep, niveau); dist = {e0: (0, None, None)}; f = collections.deque([e0])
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
            if c and (c in libres or c == str(s)):
                if (p, s) not in dist or dist[p, s][0] > n: dist[p, s] = (n, e, None); f.appendleft((p, s))
            elif c == "*" and g[q] not in "123":
                z = (q, s % 3 + 1)
                if z not in dist or dist[z][0] > n + 1: dist[z] = (n + 1, e, p); f.append(z)
    return None


def coincable(g, dep, niveau, libres=",:+m="):
    """Vrai s'il existe un état atteignable d'où l'on ne peut plus finir."""
    vus = {(dep, niveau)}; f = [(dep, niveau)]
    while f:
        q, s = f.pop()
        for d in D:
            p = (q[0] + d[0], q[1] + d[1]); c = g.get(p); z = None
            if c and (c in libres or c == str(s)): z = (p, s)
            elif c == "*" and g[q] not in "123": z = (q, s % 3 + 1)
            if z and z not in vus: vus.add(z); f.append(z)
    iles = {}
    for (q, s) in vus: iles.setdefault(s, set()).add(q)
    for s, Q in iles.items():
        reste = {q for q in Q if g[q] not in "123"}
        while reste:
            a = reste.pop(); comp = {a}; p_ = [a]
            while p_:
                q = p_.pop()
                for d in D:
                    p = (q[0] + d[0], q[1] + d[1])
                    if p not in comp and g.get(p) and (g[p] in libres or g[p] == str(s)): comp.add(p); p_.append(p)
            reste -= comp
            if not resoudre(g, a, s): return True
    return False


def inventer(cols, ligs, cloches, graine, essais=4000, vise=6, manque=.12):
    """Un archipel : des îles en quinconce, des passes des trois sortes ; on garde celui qui demande le plus de coups de cloche."""
    r = random.Random(graine); mieux = None; w, h = cols * 5 - 2, ligs * 5 - 2; m = cols // 2; n0, n1 = (m, ligs - 1), (m, 0)
    for _ in range(essais):
        N = {(a, b) for a in range(cols) for b in range(ligs) if (a, b) in (n0, n1) or r.random() > manque}
        A = {}
        for a, b in N:
            for q in ((a + 1, b), (a, b + 1)):
                if q in N and r.random() < .8: A[(a, b), q] = r.choice("123")
        g = {(x, y): "~" for x in range(w) for y in range(h)}
        for a, b in N:
            for i in range(3):
                for j in range(3): g[a * 5 + i, b * 5 + j] = ","
            if (a, b) not in (n0, n1):
                for i, j in r.sample(((0, 0), (2, 0), (0, 2), (2, 2)), r.choice((0, 1, 1, 2))): g[a * 5 + i, b * 5 + j] = "~"
        for (p, q), t in A.items():
            x, y = p[0] * 5 + 1, p[1] * 5 + 1
            for k in (2, 3): g[(x + k, y) if q[0] > p[0] else (x, y + k)] = t
        L = [q for q in N if q not in (n0, n1)]; r.shuffle(L)
        for a, b in [n0] + L[:cloches - 1]:
            C = [(a * 5 + i, b * 5 + j) for i in (0, 2) for j in (0, 2) if g[a * 5 + i, b * 5 + j] == "," and (j == 0 or (a, b) != n0)]
            if C: g[r.choice(C)] = "*"
        g[m * 5 + 1, 0] = "+"; dep = (m * 5 + 1, h - 1); s = r.choice((1, 2, 3)); sol = resoudre(g, dep, s)
        if not sol or sol[0] < 2: continue
        note = min(sol[0], vise) + 2 * len({c for c, _k in sol[1]}) - max(0, sol[0] - vise)
        if (mieux is None or note > mieux[0]) and not coincable(g, dep, s): mieux = (note, g, s, sol)
    return mieux[1:]


if __name__ == "__main__":
    for c, l, k, gr, v in ((3, 3, 2, 1, 3), (3, 4, 3, 2, 5), (5, 3, 4, 3, 7), (5, 4, 5, 4, 9)):
        g, s, sol = inventer(c, l, k, gr, 3000, v); print("départ", s, sol)
        for y in range(l * 5 - 2): print("".join(g[x, y] for x in range(c * 5 - 2)))

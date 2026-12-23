"""v0.48 : les lanternes des Monts des Bambous (même règle que dans source/exploration.c).

On prend une flamme à un foyer (« { ») ou à une lanterne allumée (« o »). Sous la pluie, elle tient N pas ;
sur le plancher d'un pavillon (« m »), elle ne faiblit pas. Une lanterne allumée chasse la brume (« % »)
autour d'elle. Rien ne se referme jamais : on ne peut pas rester coincé."""
import collections

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def couts(libre, abri, source):
    """Pas sous la pluie, depuis une source, jusqu'à chaque case."""
    x0, y0 = source; vu = {}; f = collections.deque()
    for dx, dy in D4:
        q = (x0 + dx, y0 + dy)
        if libre(*q): vu[q] = 0; f.append(q)
    while f:
        q = f.popleft()
        for dx, dy in D4:
            n = (q[0] + dx, q[1] + dy)
            if not libre(*n): continue
            c = vu[q] + (0 if abri(*n) else 1)
            if c < vu.get(n, 9999): vu[n] = c; (f.appendleft if abri(*n) else f.append)(n)
    return vu


def allumer(g, foyers, lanternes, N, depart, libre_=None):
    """g : grille (listes, modifiée). lanternes : {(x, y): rayon}. Renvoie la suite des étapes [(lanterne, depuis, pas)], une par lanterne allumée."""
    W, H = len(g[0]), len(g); allumees, etapes = set(), []
    base = libre_ or (lambda x, y: g[y][x] in ",.f:=m")
    libre = lambda x, y: 0 <= x < W and 0 <= y < H and g[y][x] != "%" and base(x, y)      # noqa: E731
    abri = lambda x, y: g[y][x] == "m"                                                    # noqa: E731
    while True:
        a_pied = set(); f = [depart]; a_pied.add(depart)
        while f:
            x, y = f.pop()
            for dx, dy in D4:
                q = (x + dx, y + dy)
                if q not in a_pied and libre(*q): a_pied.add(q); f.append(q)
        touche = lambda p: any((p[0] + a, p[1] + b) in a_pied for a, b in D4)             # noqa: E731
        trouve = []
        for s in list(foyers) + sorted(allumees):
            if not touche(s): continue
            c = couts(lambda x, y: (x, y) in a_pied, abri, s)
            for l in lanternes:
                if l in allumees: continue
                p = min((c.get((l[0] + a, l[1] + b), 9999) for a, b in D4))
                if p <= N: trouve.append((p, l, s))
        if not trouve: return etapes, len(allumees) == len(lanternes)
        vagues = sorted(trouve)
        p, l, s = vagues[0]
        etapes.append((l, s, p, len({v[1] for v in vagues})))
        allumees.add(l); g[l[1]][l[0]] = "o"; r = lanternes[l]
        for y in range(H):
            for x in range(W):
                if g[y][x] == "%" and (x - l[0]) ** 2 + (y - l[1]) ** 2 <= r * r: g[y][x] = ","

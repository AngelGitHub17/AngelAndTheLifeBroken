#!/usr/bin/env python3
"""v0.42 : des cartes vraiment différentes (demande de DidiKaria du 22/12/2026).

Avant, les cartes des dimensions et du chapitre 3 étaient presque toutes le même ovale traversé par
un chemin en croix, avec des objets semés au hasard. Cet outil donne à chacune :
  - une FORME (lac, anneau, croissant, gorge, archipel, spirale, croix, galerie…), choisie selon son
    nom quand il dit quelque chose, sinon jamais deux fois de suite la même dans un monde ;
  - des CHEMINS qui serpentent ;
  - deux LIEUX MARQUANTS (cercle de pierres, allée, bassin, ruines, verger, place, amphithéâtre…) ;
  - une TEINTE de lumière à elle (ligne « teinte R V B », en centièmes, lue par source/carte.c).

Règle absolue : ce qui était accessible le reste, et ce qu'une épreuve ferme reste fermé. On compare,
avant et après, quels points (entrées, sorties, objets, personnages, combats) communiquent, portes
fermées puis portes ouvertes ; au moindre écart, la modification est annulée.
Les salles à énigme (blocs, vent, rayons) ne sont pas touchées.

À relancer après un constructeur (qui réécrit ses cartes). Usage : sculpter.py [préfixe...]
"""
import collections, glob, heapq, math, os, random, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(ICI))
sys.path.insert(0, ICI)
from monde import BLOQUANT  # noqa: E402

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
MARQUE = "# sculptée (outils/sculpter.py)"
PREFIXES = ["dim1", "dim2", "dim3", "dim4", "dim5", "abysses", "glacebrume", "rouages", "lucioles", "jungle", "canyons", "chateau", "geole", "moisson", "masques", "livres", "mine", "bambou", "echo", "ronce", "lame", "astre", "forge", "loi", "ame", "omb", "sng", "jad", "mtl", "tsl", "gtr", "fet", "pqt", "thc", "bla", "riv"]
# décor de chaque thème : grand, petit, rocher, lumière, objets marquants, objets qui ont une version sur sol dallé, sol dallé ?
VOC = {
    "archipel": ("A", "a", "r", "l", "W", "", False), "verre": ("A", "a", "r", "l", "n", "", False),
    "etoiles": ("A", "a", "r", "l", "pnv", "", True), "geant": ("A", "a", "r", "l", "pnGvW", "", True),
    "seuil": ("A", "a", "r", "l", "p", "", True), "abysses": ("A", "a", "r", "l", "nGWZ", "AlZ", True),
    "glace": ("A", "a", "r", "l", "nGWZ", "lGZ", True), "rouages": ("A", "a", "r", "l", "pnGWZ", "AlGZ", True),
    "lucioles": ("A", "a", "r", "l", "nGWZ", "lGZ", True), "jungle": ("A", "a", "r", "l", "pnGWZ", "lGZ", True),
    "canyon": ("A", "a", "r", "l", "nWZ", "rlnWZ", True), "chateau": ("p", "}", ";", "}", ";", "p};", False),
    "geole": ("A", "a", "r", "l", "nGWZ", "AarlnGWZ", True),
    "moisson": ("A", "a", "r", "l", "pnWZ", "rlnZ", True),
    "masques": ("A", "a", "r", "l", "nGWZ", "rlnGWZ", True),
    "livres": ("A", "a", "r", "l", "pnGWZ", "AarlpnGWZ", True),
    "mine": ("A", "a", "r", "l", "GWZz", "AarlGWZz", True),
    "bambou": ("A", "a", "r", "l", "nWz", "alnWz", True),
    "echo": ("A", "a", "r", "l", "nWzG", "AlnWzG", True),
    "ronce": ("A", "a", "r", "l", "rGW", "arlGW", True),
    "lame": ("A", "a", "r", "l", "nGa", "lnG", True),
    "ciel": ("A", "a", "r", "l", "nGl", "AarlnG", True),
    "forge": ("A", "a", "r", "l", "nGA", "AarlnG", True),
    "balance": ("A", "a", "r", "l", "nGW", "AarlnGW", True),
    "ames": ("A", "a", "r", "l", "nGr", "AarlnGW", True),
    "midi": ("A", "a", "r", "l", "nGW", "AarlnGW", True),
    "songe": ("A", "a", "r", "l", "nGW", "AarlnGW", True),
    "jadis": ("A", "a", "r", "l", "nG", "AarlnG", True),
    "lampes": ("A", "a", "r", "l", "nG", "AarlnG", True),
    "sansloi": ("A", "r", "r", "l", "nG", "AarlnG", True),
    "tribunal": ("A", "a", "r", "l", "nG", "AarlnG", True),
    "pesee": ("A", "a", "W", "l", "W", "AalW", True),
    "rivage": ("A", "a", "r", "l", "AG", "AarlAG", True),
    "blanche": ("A", "a", "r", "l", "AV", "AarlAV", True),
    "theatre": ("A", "a", "r", "l", "GW", "AarlGW", True),
    "paquebot": ("A", "a", "r", "l", "GW", "AarlGW", True),
    "fete": ("A", "a", "r", "l", "nG", "AarlnG", True)}
SOLS = set(",.f:=m")
SPECIAUX = set("09!NRCP/\\")
# un mot du nom de la carte -> une forme
MOTS = [("spirale|escargot|colimacon", "spirale"), ("lac|source|bassin|oasis|etang|mare", "lac"), ("gorge|ravin|canyon|defile|couloir|sentier|chemin", "gorge"),
        ("cercle|cirque|cratere|arene|coeur", "anneau"), ("pont|ilot|passerelle|gue|archipel", "archipel"), ("croisee|carrefour", "etoile"),
        ("crete|corniche|falaise", "croissant"), ("place|marche|village|camp|hall", "place"), ("racine|branche", "delta"),
        ("foret|bosquet|bois|jardin|clairiere", "clairieres"), ("grotte|caverne|creux|antre", "grotte"), ("plaine|champ|dune|desert", "plaine")]
FORMES = ["lac", "anneau", "croissant", "gorge", "archipel", "spirale", "etoile", "place", "delta", "clairieres", "grotte", "plaine",
          "sablier", "fer", "terrasses", "diagonale", "trefle", "peigne"]
ARCHI = ["croix", "galerie", "octogone", "nef", "ailes", "escalier", "losange", "colonnade", "chapelles", "rotonde", "zigzag", "peigne"]


class Annule(Exception):
    pass


def bruit(rnd, w, h, pas=5):
    g = [[rnd.random() for _ in range(max(w, h) // pas + 3)] for _ in range(max(w, h) // pas + 3)]
    def f(x, y):
        a, b = x / pas, y / pas
        i, j = int(a), int(b); u, v = a - i, b - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (g[j][i] * (1 - u) + g[j][i + 1] * u) * (1 - v) + (g[j + 1][i] * (1 - u) + g[j + 1][i + 1] * u) * v
    return f


def forme(nom, w, h, rnd):
    """Renvoie f(x, y) -> vrai si la case est de la terre. u, v : de -1 à 1."""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    b = bruit(rnd, w, h)
    miroir, s = rnd.random() < 0.5, rnd.choice((-1, 1))
    a0 = rnd.uniform(0, 6.28)
    pts = [(rnd.uniform(-.75, .75), rnd.uniform(-.7, .7)) for _ in range(8)]
    n = rnd.choice((3, 4, 5))
    def f(x, y):
        u, v = (x - cx) / (cx - 1), (y - cy) / (cy - 1)
        if miroir: u = -u
        v *= s
        r, a = math.hypot(u, v), math.atan2(v, u)
        k = (b(x, y) - .5) * .35
        if nom == "lac": return r < .98 + k and math.hypot(u - .15, v * 1.1) > .42 + k
        if nom == "anneau": return .5 + k * .4 < r < 1.0 + k * .4 or r < .2
        if nom == "croissant": return r < 1.02 + k and math.hypot(u - .55, v - .1) > .62 + k
        if nom == "gorge": return abs(v - .5 * math.sin(u * 3.1 + a0)) < .3 + k * .6 and abs(u) < 1.02
        if nom == "archipel": return any(math.hypot((u - p) * 1.25, v - q) < .33 + k * .5 for p, q in pts[:6])
        if nom == "spirale":
            t = (a - a0) % 6.283
            return r < 1.02 and ((r - t / 6.283 * .48) % .48) < .3 or r < .16
        if nom == "etoile": return r < .34 + .62 * abs(math.cos(n * (a - a0) / 2)) ** 2 + k * .4
        if nom == "place": return max(abs(u), abs(v)) < .84 + (.12 if (x // 3 + y // 3) % 2 else 0) and abs(u) + abs(v) < 1.55
        if nom == "delta": return any(abs(v - (q * (u + 1) / 2 + .15 * math.sin(u * 4 + q * 9))) < .17 + k * .3 for q in (-.75, -.05, .7))
        if nom == "clairieres": return any(math.hypot((u - p) * 1.1, v - q) < .4 + k for p, q in ((-.55, -.45), (.5, -.5), (.6, .5), (-.45, .5), (0, 0)))
        if nom == "grotte": return b(x, y) + .28 * b(y, x) - max(0, r - .75) * 1.6 > .42
        if nom == "plaine": return max(abs(u) ** 3, abs(v) ** 3) ** (1 / 3) < .97 + k
        if nom == "sablier": return abs(v) < .3 + .68 * abs(u) + k * .4 and abs(u) < 1.0
        if nom == "fer": return .42 < max(abs(u), abs(v) * .95) + k * .3 < 1.0 and not (v > .1 and abs(u) < .5)
        if nom == "terrasses": return abs(v - round(v * 2.2) / 2.2) < .17 or abs(u - (.6 if round(v * 2.2 - .5) % 2 else -.6)) < .16
        if nom == "diagonale": return abs(u - v) < .52 + k or abs(u + v) < .22
        if nom == "trefle": return any(math.hypot(u - .5 * math.cos(a0 + t * 2.094), v - .5 * math.sin(a0 + t * 2.094)) < .46 + k * .5 for t in range(3))
        if nom == "peigne": return v < -.4 or (int((u + 1) * 3.49) % 2 == 0)
        # intérieurs : des plans de bâtiment, à angles droits
        U, V = abs(u), abs(v)
        if nom == "croix": return U < .36 or V < .36 or (U > .72 and V > .66)
        if nom == "galerie": return max(U, V) > .55 or max(U, V) < .26
        if nom == "octogone": return U + V < 1.35
        if nom == "nef": return U < .5 or (V < .2) or (U > .68 and int((v + 1) * 4.9) % 2 == 0)
        if nom == "ailes": return V < .34 or U > .55
        if nom == "escalier": return abs(round(u * 3) / 3 - round(v * 3) / 3) < .45
        if nom == "losange": return U + V < 1.02 or max(U, V) > .8
        if nom == "colonnade": return not (int((u + 1) * 5.49) % 3 == 1 and int((v + 1) * 4.49) % 3 == 1)
        if nom == "chapelles": return U < .62 or int((v + 1) * 2.99) != 1
        if nom == "rotonde": return r < .8 or V < .2 or U < .16
        if nom == "zigzag": return int((v + 1) * 2.99) % 2 == 0 or (u > .6 if v < 0 else u < -.6)
        return True
    return f


class C:
    """Une carte lue sur le disque, avec ses points à protéger."""
    def __init__(self, chemin, evs):
        self.chemin, self.nom = chemin, os.path.basename(chemin)[:-4]
        s = open(chemin, encoding="utf-8").read()
        self.tete, g = s.split("== grille\n")
        self.g = [list(l) for l in g.rstrip("\n").split("\n")]
        self.h, self.w = len(self.g), max(map(len, self.g))
        for l in self.g: l += ["~"] * (self.w - len(l))
        self.theme = re.search(r"^theme (\w+)", self.tete, re.M)[1]
        self.points, self.gele, self.ouvre, self.fixes, noms = {}, set(), [], set(), set()
        self.entrees, self.combats = [], []
        for l in self.tete.split("\n"):
            if not l or l[0] == "#" or ":" in l.split()[0]: continue
            m = l.split(); cond = m[0] in ("si", "si_pas")
            while m[0] in ("si", "si_pas"): m = m[2:]
            noms |= set(m)
            nb = [(int(m[i]), int(m[i + 1])) for i in range(len(m) - 1) if re.fullmatch(r"\d+", m[i]) and re.fullmatch(r"\d+", m[i + 1])]
            if m[0] == "tuile":
                self.ouvre.append((nb[0], m[3])); self.gele |= self.autour(nb[0], 2)
                self.fixes.add(nb[0]); continue
            if m[0] == "remplacer": self.special = True
            for q in nb[:1]:
                if q[0] < self.w and q[1] < self.h: self.points[q] = m[0]
            if m[0] == "entree": self.entrees.append(nb[0])
            if m[0] == "rencontre": self.combats.append(nb[0])
        for e in noms & set(evs):
            for q, c in evs[e]:
                if q[0] < self.w and q[1] < self.h:
                    self.ouvre.append((q, c)); self.gele |= self.autour(q, 1); self.fixes.add(q)
        plat = [c for l in self.g for c in l]
        self.sol = max(",m", key=plat.count)
        self.vide = max("~#", key=plat.count)
        self.dedans = self.sol == "m" or self.theme in ("chateau", "geole")
        self.enigme = bool(SPECIAUX & set(plat)) and self.theme not in ("chateau",) or "remplacer" in self.tete or "prisme" in self.tete or "\noeil " in self.tete or "\nportail " in self.tete and self.theme == "geole"
        if self.theme == "chateau": self.enigme = bool(set("09") & set(plat))
        if "\nwagon " in self.tete or "mi_nox_ev" in self.tete or "mi_grimoire_ev" in self.tete or "\nflamme " in self.tete or "\ncolonnes " in self.tete or "\negarement " in self.tete or "\nepoques ronde" in self.tete or "\njumelle " in self.tete or "\nreves " in self.tete or "\ntrio " in self.tete or "\nlampes " in self.tete or "\nregle " in self.tete or "\npesee " in self.tete or "\ndanse " in self.tete or "\nroulis " in self.tete or "\npoursuite " in self.tete or "\nombres " in self.tete or "\nmarees " in self.tete or "ri_fige" in self.tete or "bl_dedans" in self.tete or "bl_bord_ev" in self.tete or "th_loge_ev" in self.tete or "pq_seuil_ev" in self.tete or "pq_cabine_ev" in self.tete or "pq_matin_ev" in self.tete or "pnj balancine " in self.tete or "gt_piece_ev" in self.tete or "gt_maison_ev" in self.tete: self.enigme = True    # v0.47 : les gares et l'éboulement
        if self.theme == "masques" and set("uoT") & set(plat): self.enigme = True       # les vestiaires à tentures
        self.decor = set("".join(VOC[self.theme][:5]))
        for y in range(self.h):                            # leviers, coffres, portails… : tout ce qui se touche
            for x in range(self.w):
                if self.g[y][x] not in SOLS | self.decor | set("~#") and (x, y) not in self.points: self.points[x, y] = "objet"

    def autour(self, q, r):
        return {(q[0] + a, q[1] + b) for a in range(-r, r + 1) for b in range(-r, r + 1) if 0 <= q[0] + a < self.w and 0 <= q[1] + b < self.h}

    def signature(self, g):
        out = []
        for ouvert in (False, True):
            v = [l[:] for l in g]
            if ouvert:
                for (x, y), c in self.ouvre: v[y][x] = c
            n, k = {}, 0
            for y in range(self.h):
                for x in range(self.w):
                    if (x, y) in n or v[y][x] in BLOQUANT: continue
                    k += 1; f = [(x, y)]; n[x, y] = k
                    while f:
                        a, b = f.pop()
                        for dx, dy in D4:
                            q = (a + dx, b + dy)
                            if q not in n and 0 <= q[0] < self.w and 0 <= q[1] < self.h and v[q[1]][q[0]] not in BLOQUANT: n[q] = k; f.append(q)
            s = []
            for q in sorted(self.points):
                z = {n[q]} if q in n else {n.get((q[0] + dx, q[1] + dy)) for dx, dy in D4} - {None}
                s.append(z)
            # deux points communiquent-ils ?
            out.append(tuple(tuple(bool(a & b) for b in s) for a in s))
        return out

    def libre(self, g, q):
        return 0 <= q[0] < self.w and 0 <= q[1] < self.h and g[q[1]][q[0]] not in BLOQUANT


def route(c, g, a, buts, cout):
    f, d, p = [(0, a)], {a: 0}, {}
    while f:
        k, q = heapq.heappop(f)
        if q in buts:
            r = [q]
            while q in p: q = p[q]; r.append(q)
            return r
        if k > d[q]: continue
        for dx, dy in D4:
            z = (q[0] + dx, q[1] + dy)
            if not (0 <= z[0] < c.w and 0 <= z[1] < c.h): continue
            n = cout(z, (dx, dy))
            if n is None: continue
            if k + n < d.get(z, 1e9): d[z] = k + n; p[z] = q; heapq.heappush(f, (k + n, z))
    return None


def resculpter(c, nom, rnd):
    """Nouvelle forme de terre. Renvoie la grille, ou lève Annule."""
    V, S, g0 = c.vide, c.sol, c.g
    f = forme(nom, c.w, c.h, rnd)
    retire = c.theme == "chateau"                      # dans le château, on ajoute des murs, jamais de sol
    bord = {(x, y) for y in range(c.h) for x in range(c.w) if x < 1 or y < 1 or x > c.w - 2 or y > c.h - 2}
    prises = set(c.gele)                               # copiées telles quelles
    for q, quoi in c.points.items():
        if quoi == "sortie": prises |= c.autour(q, 2)
    for y in range(c.h):
        for x in range(c.w):
            ch = g0[y][x]
            if ch not in SOLS | {V} | c.decor or (x, y) in c.points and ch not in SOLS:
                prises |= c.autour((x, y), 1)
    g = [[V] * c.w for _ in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            q = (x, y)
            if q in prises or q in bord:
                ch = g0[y][x]
                g[y][x] = ch if ch not in c.decor or q in c.points or ch in "h{}" else S
            elif f(x, y) and not (retire and g0[y][x] == V): g[y][x] = S
    for q in c.points:
        for z in c.autour(q, 1):
            if z not in prises and z not in bord and not (retire and g0[z[1]][z[0]] == V): g[z[1]][z[0]] = S
    # relier les morceaux qui contiennent un point
    sig0 = c.signature(g0)
    b = bruit(rnd, c.w, c.h, 4)
    entree = c.entrees[0] if c.entrees else sorted(c.points)[0]
    pts = sorted(c.points)
    i0 = pts.index(entree)
    interdit = {q for q in c.gele if g0[q[1]][q[0]] == V} | bord
    def cout(z, _):
        if g[z[1]][z[0]] not in BLOQUANT: return 1
        if z in interdit or z in prises or (retire and g0[z[1]][z[0]] == V): return None
        return 2.5 + 5 * b(*z)
    for i, q in enumerate(pts):
        if q == entree or not sig0[0][i0][i]: continue
        cibles = {q} if g[q[1]][q[0]] not in BLOQUANT else {(q[0] + dx, q[1] + dy) for dx, dy in D4 if c.libre(g, (q[0] + dx, q[1] + dy))}
        if not cibles: raise Annule("point muré")
        r = route(c, g, entree, cibles, cout)
        if r is None: raise Annule("pas de route")
        for (x, y) in r:
            for (a, d) in ((x, y), (x + 1, y), (x, y + 1)):
                if (a, d) in bord or (a, d) in prises or not (0 <= a < c.w and 0 <= d < c.h): continue
                if g[d][a] == V and not (retire and g0[d][a] == V): g[d][a] = S
    # les morceaux perdus (sans point) disparaissent
    vus, f2 = set(), [q for q in pts if c.libre(g, q)] + [(q[0] + dx, q[1] + dy) for q in pts for dx, dy in D4 if c.libre(g, (q[0] + dx, q[1] + dy))]
    vus |= set(f2)
    while f2:
        q = f2.pop()
        for dx, dy in D4:
            z = (q[0] + dx, q[1] + dy)
            if z not in vus and c.libre(g, z): vus.add(z); f2.append(z)
    for y in range(c.h):
        for x in range(c.w):
            if g[y][x] == S and (x, y) not in vus and (x, y) not in c.gele and (x, y) not in bord: g[y][x] = V
    # et les pointes d'une case de vide au milieu de la terre aussi
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if g[y][x] == V and (x, y) not in prises and (x, y) not in bord and not retire and sum(g[y + dy][x + dx] == S for dx, dy in D4) >= 3: g[y][x] = S
    if c.signature(g) != sig0: raise Annule("accès changés")
    n0, n1 = (sum(ch not in BLOQUANT for l in G for ch in l) for G in (g0, g))
    if n1 < n0 * .38: raise Annule("trop petit")
    return g


def vocabulaire(c):
    """v0.47 : dans les pièces habitées de la mine, des caisses et des tonneaux plutôt que des cristaux."""
    if c.theme == "mine" and any(k in c.nom for k in ("auberge", "ecole", "bureau", "lampisterie", "fonderie", "atelier", "marche")): return ("W", "r", "r", "l", "GWZ", "rlGWZ", True)
    return VOC[c.theme]


# ---------------------------------------------------------------------------
# Lieux marquants
# ---------------------------------------------------------------------------
def motifs(c, rnd):
    A, a, r, l, obj, dalle, mok = vocabulaire(c)
    o = rnd.choice(obj)
    dedans = c.sol == "m"
    if dedans:                                         # sur sol dallé, seulement ce qui a une version dallée
        ok = dalle or (A + r)
        A, a, r, l, o = (z if z in ok else rnd.choice(ok) for z in (A, a, r, l, o))
    def cercle(R, ch, centre=None, trous=2):
        k0 = rnd.randrange(8)
        P = {}
        for k in range(40):
            if (k // 5 + k0) % 8 < trous: continue
            t = k * 6.283 / 40
            P[round(R * math.cos(t)), round(R * .85 * math.sin(t))] = ch
        if centre: P[0, 0] = centre
        return P
    def lignes(nx, ny, px, py, ch): return {(i * px - (nx - 1) * px // 2, j * py - (ny - 1) * py // 2): (ch if isinstance(ch, str) and len(ch) == 1 else ch[(i + j) % len(ch)]) for i in range(nx) for j in range(ny)}
    def arcs():
        P = {(0, 1): o}
        for R in (3, 5, 7):
            for k in range(3, 14):
                t = 3.1416 + k * 3.1416 / 16
                if k != 8: P[round(R * math.cos(t)), round(R * .7 * math.sin(t))] = a if R < 7 else r
        return P
    def spirale():
        return {(round((.6 + t * .33) * math.cos(t * .8)), round((.6 + t * .28) * math.sin(t * .8))): (l if t % 5 == 0 else a) for t in range(3, 19)}
    def ruines():
        W, H = rnd.randint(3, 4), rnd.randint(2, 3)
        P = {(x, y): r for x in range(-W, W + 1) for y in range(-H, H + 1) if (abs(x) == W or abs(y) == H) and (x + 2 * y) % 5 and not (x == 0 and y == H)}
        P[0, 0] = o; return P
    def jardin():
        P = {(sx * i, sy * j): (a if (i + j) % 2 else "f") for sx in (-1, 1) for sy in (-1, 1) for i in (2, 3, 4) for j in (2, 3)}
        P[0, 0] = o; return P
    def place(R=4):
        P = {(x, y): "m" for x in range(-R, R + 1) for y in range(-R + 1, R) if abs(x) + abs(y) * 1.3 <= R + 1}
        if not dedans and dalle: P[0, 0] = rnd.choice(dalle)
        return P
    def damier(): return {(x, y): "m" for x in range(-4, 5) for y in range(-3, 4) if (x + y) % 2 == 0}
    def bassin(R):
        return {(x, y): c.vide for x in range(-R - 1, R + 2) for y in range(-R, R + 1) if x * x / (R + 1.2) ** 2 + y * y / (R + .2) ** 2 <= 1}
    def etang():
        P = bassin(2)
        P.update({k: v for k, v in cercle(4.6, a, None, 3).items() if k not in P}); return P
    def bosquet():
        return {(x, y): rnd.choice((A, A, a)) for x in range(-4, 5) for y in range(-3, 4) if (x + y) % 2 == 0 and rnd.random() < .7 and x * x / 18 + y * y / 11 < 1}
    def rayons():
        P = {(round(R * math.cos(k * 1.0472)), round(R * .8 * math.sin(k * 1.0472))): ("." if R < 5 else l) for k in range(6) for R in (2, 3, 4, 5)}
        P[0, 0] = o; return P
    def haies():
        return {(x, y): a for y in (-3, -1, 1, 3) for x in range(-5, 6) if x != (4 if (y // 2) % 2 else -4) and x != (3 if (y // 2) % 2 else -3)}
    def eboulis():
        return {(i + rnd.randint(-1, 1), i * 2 // 3 + rnd.randint(-1, 1)): rnd.choice((r, r, ".")) for i in range(-6, 7)}
    def porte(): return {(-2, 0): o, (2, 0): o, (-2, 3): l, (2, 3): l, (-2, -3): l, (2, -3): l}
    M = {"cercle de pierres": cercle(3.6, r, o), "double cercle": {**cercle(5, A), **cercle(2.6, a, l)}, "verger": lignes(4, 3, 3, 2, A),
         "alignements": lignes(5, 2, 2, 3, o), "amphithéâtre": arcs(), "spirale": spirale(), "ruines": ruines(), "bosquet": bosquet(),
         "étoile": rayons(), "haies": haies(), "éboulis": eboulis(), "portique": porte(), "couronne": cercle(4.4, A, o, 3),
         "lampions": lignes(3, 3, 3, 3, l), "champ": {(x, y): rnd.choice("..f") for x in range(-5, 6) for y in range(-2, 3)}, "quinconce": lignes(5, 3, 2, 2, (r, a))}
    if not dedans:
        M["jardin"] = jardin()
        if mok: M["place ronde"] = place(); M["damier"] = damier()
    if c.theme != "chateau":
        M["bassin"] = bassin(2); M["trois bassins"] = {**{(x - 5, y): v for (x, y), v in bassin(1).items()}, **{(x + 4, y - 2): v for (x, y), v in bassin(1).items()}, **{(x + 2, y + 3): v for (x, y), v in bassin(1).items()}}
        if not dedans: M["étang"] = etang()
    else:
        M = {k: v for k, v in M.items() if k not in ("champ", "étoile")}
    if dedans:
        M = {k: {q: v for q, v in P.items() if v in dalle or v == c.vide} for k, P in M.items()}
        M = {k: v for k, v in M.items() if len(v) >= 4}
    return M


def poser(c, g, P, sig, rnd, interdit, essais=60):
    """Place un motif là où le plus de ses cases tombent sur du sol libre."""
    cases = [(x, y) for y in range(2, c.h - 2) for x in range(2, c.w - 2) if g[y][x] not in BLOQUANT]
    if not cases: return False
    meilleur = (0, None)
    for _ in range(essais):
        ox, oy = rnd.choice(cases)
        n = sum(1 for (x, y) in P if 1 < ox + x < c.w - 2 and 1 < oy + y < c.h - 2 and (ox + x, oy + y) not in interdit and g[oy + y][ox + x] == c.sol)
        if (0, 0) in P and ((ox, oy) in interdit or g[oy][ox] != c.sol): n *= .5
        if n > meilleur[0]: meilleur = (n, (ox, oy))
    if meilleur[0] < len(P) * .6: return False
    ox, oy = meilleur[1]
    sauve = [l[:] for l in g]
    eau = c.vide in P.values()
    for (x, y), ch in P.items():
        a, b = ox + x, oy + y
        if not (1 < a < c.w - 2 and 1 < b < c.h - 2) or (a, b) in interdit or g[b][a] != c.sol: continue
        g[b][a] = ch
        if ch in BLOQUANT and not eau and c.signature(g) != sig: g[b][a] = c.sol
    if c.signature(g) != sig:
        for y in range(c.h): g[y][:] = sauve[y]
        return False
    return (ox, oy)


def chemins(c, g, rnd, interdit):
    """Des chemins qui serpentent, des entrées vers le milieu."""
    if not c.entrees: return
    b = bruit(rnd, c.w, c.h, 3)
    for y in range(c.h):
        for x in range(c.w):
            if g[y][x] == ":" and (x, y) not in c.gele: g[y][x] = ","
    libres = [(x, y) for y in range(3, c.h - 3) for x in range(3, c.w - 3) if g[y][x] == ","]
    if not libres: return
    but = min(libres, key=lambda q: abs(q[0] - c.w / 2 + rnd.uniform(-4, 4)) + abs(q[1] - c.h / 2 + rnd.uniform(-3, 3)))
    large = rnd.random() < .45
    trace = set()
    def cout(z, _):
        if g[z[1]][z[0]] in BLOQUANT: return None
        return 1 if z in trace else 1.5 + 6 * b(*z)
    for e in c.entrees:
        r = route(c, g, e, {but} | trace if trace and rnd.random() < .5 else {but}, cout)
        if r: trace |= set(r)
    for (x, y) in trace:
        for q in ((x, y), (x + 1, y)) if large else ((x, y),):
            if g[q[1]][q[0]] in ",.f" and q not in c.gele: g[q[1]][q[0]] = ":"


def semer(c, g, sig, rnd, interdit):
    """Le décor de fond : par bouquets (pas éparpillé), plus serré près des bords."""
    A, a, r, l, obj, dalle, _ = vocabulaire(c)
    b = bruit(rnd, c.w, c.h, 4)
    fond = [A, a, a, r] if c.sol == "," else [z for z in (r, l, A) if z in dalle]
    if c.theme == "chateau": fond = [A, r, a]
    if not fond: return
    seuil = .7 if c.dedans else .62
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if g[y][x] != c.sol or (x, y) in interdit: continue
            bord = any(g[y + dy][x + dx] == c.vide for dx, dy in D4)
            v = b(x, y) + (.1 if bord else 0)
            if v > seuil and rnd.random() < (.3 if bord else .17):
                g[y][x] = fond[int(v * 40) % len(fond)]
                if c.signature(g) != sig: g[y][x] = c.sol
            elif c.sol == "," and v < .3 and rnd.random() < .5: g[y][x] = rnd.choice(".f.")
            elif c.sol == "," and rnd.random() < .04: g[y][x] = "."


def sculpter(prefixe, evs, bilan):
    fichiers = sorted(glob.glob("cartes/%s_*.txt" % prefixe))
    cartes = [C(f, evs) for f in fichiers]
    cartes = [c for c in cartes if c.theme in VOC and MARQUE not in c.tete]
    if not cartes: return
    rnd0 = random.Random(prefixe)
    pile = {False: [], True: []}
    motifs_vus = collections.Counter()
    formes_vues = collections.Counter()
    for c in cartes:
        rnd = random.Random(c.nom + "42")
        teinte = [round(100 + 6 * math.sin(k * 2.1 + rnd.uniform(0, 6.28))) for k in range(3)]
        m = max(teinte); teinte = [min(100, t * 100 // m + 2) for t in teinte]
        lignes = [MARQUE, "teinte %d %d %d" % tuple(teinte)]
        if "\nteinte " in c.tete: lignes[1] = "# (teinte du constructeur)"
        if not c.enigme:
            sig = c.signature(c.g)
            court = c.nom.split("_", 1)[1]
            choix = [f for mots, f in MOTS if re.search(mots, court)] if not c.dedans else []
            choix = [f for f in choix if formes_vues[f] < 3]
            if not pile[c.dedans]:
                pile[c.dedans] = (ARCHI if c.dedans else FORMES)[:]; rnd0.shuffle(pile[c.dedans])
            reste = sorted(pile[c.dedans], key=lambda f: formes_vues[f])
            autres = [f for f in (ARCHI if c.dedans else FORMES) if f not in reste]
            g = None
            for essai in range(4):
                for f in choix + reste + autres:
                    try: g = resculpter(c, f, random.Random("%s %s %d" % (c.nom, f, essai))); break
                    except Annule: pass
                if g: break
            if g:
                formes_vues[f] += 1
                if f in pile[c.dedans]: pile[c.dedans].remove(f)
            else:
                f, g = "(forme gardée)", [l[:] for l in c.g]
                for y in range(c.h):
                    for x in range(c.w):
                        if g[y][x] in c.decor and (x, y) not in c.points and (x, y) not in c.fixes and g[y][x] not in "h{}" and c.theme != "chateau": g[y][x] = c.sol
                if c.signature(g) != sig: g = [l[:] for l in c.g]
            interdit = set(c.gele) | set(c.fixes)
            for q, quoi in c.points.items(): interdit |= c.autour(q, 2 if quoi in ("sortie", "entree") else 1)
            for y in range(c.h):
                for x in range(c.w):
                    if g[y][x] in "h@Y" or g[y][x] in "{}" and c.theme != "chateau": interdit |= c.autour((x, y), 1)
            if c.theme != "chateau" and c.sol == ",": chemins(c, g, rnd, interdit)
            M = motifs(c, rnd)
            poses = []
            for nom in sorted(M, key=lambda k: (motifs_vus[k], rnd.random())):
                if len(poses) >= (2 if c.w * c.h > 380 else 1): break
                ou = poser(c, g, M[nom], sig, rnd, interdit)
                if ou:
                    poses.append(nom); motifs_vus[nom] += 1
                    interdit |= {(ou[0] + x + dx, ou[1] + y + dy) for (x, y) in M[nom] for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            semer(c, g, sig, rnd, interdit)
            assert c.signature(g) == sig, c.nom
            c.g = g
            lignes[0] += " : %s ; %s" % (f, ", ".join(poses) or "-")
        bilan.append((c.nom, lignes[0].split(" : ")[-1] if ":" in lignes[0] else "énigme, inchangée"))
        t = c.tete.rstrip("\n").split("\n")
        i = next(k for k, l in enumerate(t) if l.startswith("theme "))
        t[i + 1:i + 1] = [lignes[1]]
        t.insert(next((k for k, l in enumerate(t) if not l.startswith("#")), 0), lignes[0])
        open(c.chemin, "w", encoding="utf-8").write("\n".join(t) + "\n\n== grille\n" + "\n".join("".join(l) for l in c.g) + "\n")


def evenements():
    s = open("cartes/evenements.txt", encoding="utf-8").read()
    ev = {}
    for bloc in re.split(r"^== ", s, flags=re.M)[1:]:
        nom, _, corps = bloc.partition("\n")
        ev[nom.strip()] = [((int(a), int(b)), c) for a, b, c in re.findall(r"^tuile (\d+) (\d+) (\S)", corps, re.M)]
    return ev


if __name__ == "__main__":
    bilan, evs = [], evenements()
    for p in sys.argv[1:] or PREFIXES: sculpter(p, evs, bilan)
    for n, t in bilan: print("%-32s %s" % (n, t))

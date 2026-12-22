#!/usr/bin/env python3
"""Chapitre 3 — la GEÔLE D'OBSIDIENNE (cartes/geole_*.txt), 70 cartes (v0.43).

De DidiKaria : la prison où Nox retient Léo, qu'il contrôle, différente de la prison des âmes ; son nom et
ses six clés (validés) ; 70 cartes ; « fais ce que tu veux » pour l'ambiance (22/12/2026).
PROPOSITION : un hall et six quartiers de neuf cartes, un par clé, chacun fait avec un reste de magie du
monde où la clé dormait ; six sceaux à briser, dans l'ordre qu'on veut ; puis la tour de douze cartes.

Chaque quartier a son propre plan (marche au hasard sur une grille) et ses propres énigmes :
  yeux    : des yeux de surveillance balaient la salle (source/exploration.c, yeux_maj). Un solveur vérifie
            qu'on peut passer dans les deux sens, et qu'il FAUT regarder leur rythme pour passer.
  blocs   : des blocs à pousser sur leurs marques, vérifiés par un solveur (au moins 8 poussées).
  vent    : des plateformes reliées par des souffles à sens unique, sans cul-de-sac.
  leviers : une petite déduction ; et une épreuve par personnage.
"""
import collections, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire, BLOQUANT  # noqa: E402
import monde  # noqa: E402

M = {"prefixe": "geole_", "titre": "Chapitre 3 — Geôle d'Obsidienne", "lieu": "Geôle d'Obsidienne",
     "outil": "construire_geole.py", "ambiance": "ames"}
D4 = ((0, -1), (0, 1), (-1, 0), (1, 0))
VERS = {"N": (0, -1), "S": (0, 1), "O": (-1, 0), "E": (1, 0)}
OPP = {"N": "S", "S": "N", "O": "E", "E": "O"}
TEINTES = {1: (80, 96, 112), 2: (94, 106, 114), 3: (114, 98, 82), 4: (92, 112, 82), 5: (84, 110, 90), 6: (114, 88, 86), 0: (100, 100, 100), 7: (104, 88, 112)}
VIVRES = "Vivres des nomades"
SALLES = []
num = 0


def salle(court, titre, w, h, quartier, vide="#"):
    global num
    num += 1
    c = Carte(M, court, num, titre, titre, w, h, "geole", fond=",", bord=None)
    c.gr.rect(0, 0, w - 1, h - 1, vide)
    c.vide, c.q, c.genre, c.sorties_, c.grilles = vide, quartier, "libre", {}, {}
    c.debut.append("teinte %d %d %d" % TEINTES[quartier])
    c.exterieur = False
    SALLES.append(c)
    return c


def lier(a, cote, b, pa=None, pb=None):
    """Passage de deux cases entre a (côté cote) et b (côté opposé)."""
    pa = pa if pa is not None else (a.w if cote in "NS" else a.h) // 2 - 1
    pb = pb if pb is not None else (b.w if cote in "NS" else b.h) // 2 - 1
    relier(a, cote, pa, b, OPP[cote], pb)
    a.sorties_[b.court] = (cote, pa)
    b.sorties_[a.court] = (OPP[cote], pb)


def cases_passage(c, vers, prof=(0, 1, 2)):
    cote, p = c.sorties_[vers]
    out = []
    for k in prof:
        for i in (0, 1):
            out.append({"N": (p + i, k), "S": (p + i, c.h - 1 - k), "O": (k, p + i), "E": (c.w - 1 - k, p + i)}[cote])
    return out


def terre(c, marge=2):
    """Le sol d'une salle libre : un grand rectangle (outils/sculpter.py lui donne sa forme), et les accès."""
    for y in range(marge, c.h - marge):
        for x in range(marge, c.w - marge): c[x, y] = ","
    for v in c.sorties_:
        for q in cases_passage(c, v, range(0, marge + 1)): c[q] = ","


def grille(c, vers, drapeau):
    """Une grille de cellule ferme le passage tant que `drapeau` n'est pas levé."""
    qs = cases_passage(c, vers, (1,))
    for (x, y) in qs:
        c[x, y] = "h"
        c.ouvrir.append((x, y, ","))
        c.l("si %s tuile %d %d ," % (drapeau, x, y))
    c.grilles[drapeau] = "".join("tuile %d %d ,\n" % q for q in qs)
    return c.grilles[drapeau]


def libres(c, n, rnd, loin=3):
    pris = [(x, y) for (x, y, _) in c.cibles]
    cand = [(x, y) for y in range(3, c.h - 3) for x in range(3, c.w - 3) if c[x, y] == "," and all(abs(x - a) + abs(y - b) > loin for a, b in pris)]
    out = []
    while cand and len(out) < n:
        q = rnd.choice(cand); out.append(q)
        cand = [z for z in cand if abs(z[0] - q[0]) + abs(z[1] - q[1]) > loin + 2]
    return out


# ---------------------------------------------------------------------------
# Yeux de surveillance
# ---------------------------------------------------------------------------
def regard(c, x, y, d):
    dx, dy = {"H": (0, -1), "B": (0, 1), "G": (-1, 0), "D": (1, 0)}[d] if d != "-" else (0, 0)
    vu = set()
    if d == "-": return vu
    for cote in (-1, 0, 1):
        for pas in range(1, 8):
            if cote and pas < 3: continue
            q = (x + dx * pas + (cote if dy else 0), y + dy * pas + (cote if dx else 0))
            if not (0 <= q[0] < c.w and 0 <= q[1] < c.h) or c[q] not in ",.f:m": break
            vu.add(q)
    return vu


def solution_yeux(c, yeux, a, b, statique=False):
    """Durée du trajet a -> b en pas de 8 images, ou None. Une case est dangereuse un pas avant et après."""
    P = yeux[0][2] // 8
    cyc = P * 12
    vus = [set() for _ in range(cyc)]
    for (x, y, per, dirs) in yeux:
        r = [regard(c, x, y, d) for d in dirs]
        for s in range(cyc): vus[s] |= r[(s // P) % len(dirs)]
    if statique:
        jamais = set().union(*vus)
        vus = [jamais] * cyc
    danger = [vus[(s - 1) % cyc] | vus[s] | vus[(s + 1) % cyc] for s in range(cyc)]
    sur = {(x, y) for (x, y, q) in c.cibles if q.startswith("entrée")}
    f, vu = collections.deque([(a, 0, 0)]), {(a, 0)}
    while f:
        q, s, n = f.popleft()
        if q == b: return n
        for dx, dy in D4 + ((0, 0),):
            z = (q[0] + dx, q[1] + dy)
            if not (0 <= z[0] < c.w and 0 <= z[1] < c.h) or c[z] in BLOQUANT and z not in {(u, v) for u, v, _ in c.ouvrir}: continue
            t = (s + 1) % cyc
            if z in danger[t] and z not in sur or (z, t) in vu: continue
            vu.add((z, t)); f.append((z, t, n + 1))
    return None


def salle_yeux(c, graine, nb):
    entrees = [(x, y) for (x, y, q) in c.cibles if q.startswith("entrée")]
    for essai in range(4000):
        rnd = random.Random("%s %d %d" % (c.nom, graine, essai))
        terre(c)
        for _ in range(rnd.randint(7, 13)):                 # colonnes, blocs, murets
            x, y = rnd.randint(3, c.w - 4), rnd.randint(3, c.h - 4)
            forme = rnd.choice((((0, 0),), ((0, 0), (1, 0)), ((0, 0), (0, 1)), ((0, 0), (1, 0), (2, 0)), ((0, 0), (0, 1), (0, 2))))
            for dx, dy in forme:
                if c[x + dx, y + dy] == "," and all(abs(x + dx - a) + abs(y + dy - b) > 2 for a, b in entrees) and y + dy < c.h - 2 and x + dx < c.w - 2:
                    c[x + dx, y + dy] = rnd.choice("AAr") if len(forme) < 3 else "#"
        per = rnd.choice((64, 72, 80))
        pos = [(x, y) for y in range(4, c.h - 4) for x in range(4, c.w - 4) if c[x, y] == "," and all(abs(x - a) + abs(y - b) > 5 for a, b in entrees)]
        yeux = []
        for _ in range(nb):
            if not pos: break
            x, y = rnd.choice(pos)
            pos = [q for q in pos if abs(q[0] - x) + abs(q[1] - y) > 6]
            yeux.append((x, y, per, rnd.choice(("HDBG", "GBDH", "HB", "GD", "DB", "HG", "HD-B", "G-D-", "BD-", "HBG", "DHB"))))
        if len(yeux) < nb: continue
        for (x, y, _, _) in yeux: c[x, y] = "?"
        if not c._accessible(): continue
        # assez difficile (on ne peut pas passer sans regarder le rythme), mais toujours possible
        temps = [solution_yeux(c, yeux, a, b) for a in entrees for b in entrees if a != b]
        if None in temps or max(temps) > 90: continue
        if solution_yeux(c, yeux, entrees[0], entrees[1], True) is not None: continue
        for (x, y, p, d) in yeux: c.l("oeil %d %d %d %s" % (x, y, p, d))
        print("%-10s yeux : %d, trajet le plus long %.0f s, essai %d" % (c.court, nb, max(temps) * 8 / 60, essai))
        return
    raise AssertionError(c.nom + " : pas de salle d'yeux")


# ---------------------------------------------------------------------------
# Blocs à pousser
# ---------------------------------------------------------------------------
def solution_blocs(c, blocs, marques, depart, maxi=60000):
    """Nombre de poussées de la plus courte solution (un bloc sur une marque n'en bouge plus)."""
    murs = {(x, y) for y in range(c.h) for x in range(c.w) if c[x, y] in BLOQUANT - set("09")}
    def zone(p, bs):
        v, f = {p}, [p]
        while f:
            x, y = f.pop()
            for dx, dy in D4:
                q = (x + dx, y + dy)
                if q not in v and q not in murs and q not in bs and 0 <= q[0] < c.w and 0 <= q[1] < c.h: v.add(q); f.append(q)
        return v
    b0, m = frozenset(blocs), frozenset(marques)
    z = zone(depart, b0)
    vus, f = {(min(z), b0)}, collections.deque([(b0, z, 0)])
    while f and len(vus) < maxi:
        bs, z, n = f.popleft()
        for (x, y) in bs - m:
            for dx, dy in D4:
                q = (x + dx, y + dy)
                if (x - dx, y - dy) not in z or q in murs or q in bs: continue
                nb = (bs - {(x, y)}) | {q}
                if nb >= m: return n + 1
                nz = zone((x, y), nb)
                if (min(nz), nb) not in vus: vus.add((min(nz), nb)); f.append((nb, nz, n + 1))
    return None


def salle_blocs(c, graine, nb, ident):
    e = next((x, y) for (x, y, q) in c.cibles if q.startswith("entrée"))
    proches = [(x, y) for (x, y, q) in c.cibles]
    for essai in range(3000):
        rnd = random.Random("%s b%d %d" % (c.nom, graine, essai))
        terre(c)
        for _ in range(rnd.randint(8, 14)):
            x, y = rnd.randint(3, c.w - 4), rnd.randint(3, c.h - 4)
            for dx, dy in rnd.choice((((0, 0),), ((0, 0), (1, 0)), ((0, 0), (0, 1)), ((0, 0), (1, 0), (0, 1)))):
                if all(abs(x + dx - a) + abs(y + dy - b) > 2 for a, b in proches) and c[x + dx, y + dy] == ",": c[x + dx, y + dy] = rnd.choice("#Ar")
        cand = [(x, y) for y in range(4, c.h - 4) for x in range(4, c.w - 4) if c[x, y] == "," and all(abs(x - a) + abs(y - b) > 3 for a, b in proches)]
        if len(cand) < 2 * nb: continue
        pts = rnd.sample(cand, 2 * nb)
        blocs, marques = pts[:nb], pts[nb:]
        if not c._accessible(): continue
        n = solution_blocs(c, blocs, marques, e)
        if n is None or not 8 <= n <= 22: continue
        for q in blocs: c[q] = "0"
        for q in marques: c[q] = "9"
        if not c._accessible(): continue
        c.l("plaques %s ge_plq_%s" % (ident, ident))
        print("%-10s blocs : %d, %d poussées, essai %d" % (c.court, nb, n, essai))
        return
    raise AssertionError(c.nom + " : pas de salle de blocs")


# ---------------------------------------------------------------------------
# Souffles à sens unique (27 x 19, neuf plateformes)
# ---------------------------------------------------------------------------
def salle_vent(c, graine):
    X, Y = (2, 11, 20), (2, 8, 14)
    def plate_de(q): return min(range(9), key=lambda k: abs(X[k % 3] + 2 - q[0]) + abs(Y[k // 3] + 1 - q[1]))
    ports = [plate_de((x, y)) for (x, y, q) in c.cibles if q.startswith("entrée")]
    for essai in range(5000):
        rnd = random.Random("%s v%d %d" % (c.nom, graine, essai))
        plaques = set(range(9)) - set(rnd.sample([k for k in range(9) if k not in ports], rnd.randint(1, 2)))
        A = set()
        for k in plaques:
            for d, n in ((1, k + 1 if k % 3 < 2 else None), (3, k + 3 if k < 6 else None)):
                if n not in plaques: continue
                r = rnd.random()
                if r < .42: A.add((k, n))
                elif r < .84: A.add((n, k))
                elif r < .92: A |= {(k, n), (n, k)}
        def dist(a):
            D, f = {a: 0}, [a]
            for q in f:
                for u, v in A:
                    if u == q and v not in D: D[v] = D[q] + 1; f.append(v)
            return D
        if any(len(dist(k)) < len(plaques) for k in plaques): continue
        d = dist(ports[0])[ports[1]]
        if d < 4: continue
        c.gr.rect(0, 0, c.w - 1, c.h - 1, "~")
        for k in plaques:
            for y in range(3):
                for x in range(5): c[X[k % 3] + x, Y[k // 3] + y] = ","
        for v in c.sorties_:
            for q in cases_passage(c, v, (0, 1, 2)): c[q] = ","
        for (a, b) in A:
            (ax, ay), (bx, by) = (X[a % 3], Y[a // 3]), (X[b % 3], Y[b // 3])
            if ay == by:
                y, ch = (ay, "C") if bx > ax else (ay + 2, "P")
                for x in range(min(ax, bx) + 5, max(ax, bx)): c[x, y] = ch
            else:
                x, ch = (ax, "R") if by > ay else (ax + 4, "N")
                for y in range(min(ay, by) + 3, max(ay, by)): c[x, y] = ch
        for k in plaques:                                          # un peu de décor, un objet par plateforme
            q = (X[k % 3] + 2, Y[k // 3] + rnd.randint(0, 2))
            if all(abs(q[0] - x) + abs(q[1] - y) > 1 for (x, y, _) in c.cibles): c[q] = rnd.choice("AlnW")
        print("%-10s vent : %d plateformes, %d souffles à prendre, essai %d" % (c.court, len(plaques), d, essai))
        return
    raise AssertionError(c.nom + " : pas de salle de vent")


# ---------------------------------------------------------------------------
# Leviers et épreuves
# ---------------------------------------------------------------------------
def salle_leviers(c, n, ordre, vers):
    terre(c)
    y = c.h - 5
    pas = (c.w - 8) // 4
    for k in range(4):
        x = 5 + pas * k + (n % 2)
        c[x, y] = str(k + 1)
        for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)): c[a, b] = "#"
        c.voir(x, y - 1, "dalle %d" % (k + 1))
    (x1, y1), (x2, y2) = cases_passage(c, vers, (1,))
    c[x1, y1] = "D"; c[x2, y2] = "h"
    c.ouvrir.append((x1, y1, "O"))
    c[c.w // 2, 4] = "<"
    c.voir(c.w // 2, 5, "stèle")
    c.l("panneau %d 4 ge_leviers_%d" % (c.w // 2, n), "enigme %s porte %d %d ok ge_leviers_ok erreur ge_leviers_erreur" % (ordre, x1, y1),
        "si enigme_%s tuile %d %d O" % (c.nom, x1, y1))


EPREUVES = {"source": ("{", "ge_source_ok"), "egide": ("{", "ge_egide_ok"), "provoc": ("Z", "ge_provoc_ok"), "brasero": ("{", "ge_feu_ok"),
            "ombre": ("a", "ge_ombre_ok"), "roc": ("v", "ge_roc_ok")}


def salle_epreuve(c, genre, vers, rnd):
    terre(c)
    ident = "ge%s%s" % (genre[:2], c.court.replace("_", ""))
    ouvre = grille(c, vers, "%s_%s" % (genre, ident))
    (x, y), = libres(c, 1, rnd, 4)
    c[x, y] = EPREUVES[genre][0]
    c.voir(x, y + 1, genre)
    c.l("%s %s %d %d ev_%s" % (genre, ident, x, y, ident))
    if genre in ("provoc", "roc", "ombre"):
        c.l("si %s_%s tuile %d %d ," % (genre, ident, x, y)); c.ouvrir.append((x, y, ","))
        ouvre += "tuile %d %d ,\n" % (x, y)
    ev("== ev_%s\nflash\n%sdialogue %s" % (ident, ouvre, EPREUVES[genre][1]))


def une_fois(c, scene, avant="", apres=""):
    n = "vu_" + scene
    c.debut.append("au_chargement ev_%s" % scene)
    ev("== ev_%s\nsi_pas %s\nattendre 12\n%sdialogue %s\n%sdrapeau %s" % (scene, n, avant, scene, apres, n))


def coffre(c, ident, rnd, q=None):
    (x, y) = q or libres(c, 1, rnd, 3)[0]
    c[x, y] = "c"
    c.voir(x, y + 1 if c[x, y + 1] not in BLOQUANT else y - 1, "coffre")
    c.l("coffre ge_%s %d %d ge_coffre %s" % (ident, x, y, VIVRES))


# =============================================================================
# Les salles
# =============================================================================
parvis = salle("parvis", "Le Seuil d'obsidienne", 24, 18, 0, "~")
pont = salle("pont", "Le Pont des Chaînes", 16, 28, 0, "~")
porte = salle("porte", "La Grande Porte", 26, 18, 0)
hall = salle("hall", "Le Hall des Six Couloirs", 30, 28, 0)
lier(parvis, "N", pont); lier(pont, "N", porte); lier(porte, "N", hall)

NOMS = {
    1: ("Quartier des Marées", "Les Quais noirs", "L'Écluse", "La Galerie mouillée", "La Vasque", "Les Cellules basses", "La Cale", "Le Couloir des algues", "Le Sceau des Marées", "La Cellule inondée"),
    2: ("Quartier du Givre", "Le Vestibule gelé", "Le Premier Regard", "Les Cellules de glace", "La Grêle noire", "Le Deuxième Regard", "Le Couloir blanc", "Le Troisième Regard", "Le Sceau du Givre", "La Cellule au givre"),
    3: ("Quartier des Rouages", "Les Engrenages vides", "Les Quatre Dalles", "La Salle du Guet", "Le Garde de fer", "Les Cellules de fer", "La Salle des mots", "La Courroie", "Le Sceau des Rouages", "La Cellule du remonteur"),
    4: ("Quartier des Lueurs", "L'Allée des lueurs", "La Chambre noire", "Les Cellules sombres", "La Petite Ombre", "La Salle des signes", "Le Regard dans le noir", "Le Couloir des lampes", "Le Sceau des Lueurs", "La Cellule éclairée"),
    5: ("Quartier des Racines", "Sous les racines", "Le Cristal", "Le Nœud", "La Faille", "Les Cellules tordues", "Le Regard des racines", "La Montée", "Le Sceau des Racines", "La Cellule envahie"),
    6: ("Quartier du Vent", "Le Premier Souffle", "Les Plateformes I", "Les Cellules suspendues", "Les Plateformes II", "L'Ombre au vent", "La Passerelle", "Les Plateformes III", "Le Sceau du Vent", "La Cellule ouverte")}
GENRES = {1: ("libre", "blocs", "libre", "source", "cellules", "blocs", "libre", "sceau"),
          2: ("libre", "yeux", "cellules", "egide", "yeux", "libre", "yeux", "sceau"),
          3: ("libre", "leviers", "yeux", "provoc", "cellules", "leviers", "libre", "sceau"),
          4: ("libre", "brasero", "cellules", "ombre", "leviers", "yeux", "libre", "sceau"),
          5: ("libre", "roc", "blocs", "portail", "cellules", "yeux", "libre", "sceau"),
          6: ("libre", "vent", "cellules", "vent", "ombre", "libre", "vent", "sceau")}
ANNEXE = {1: 2, 2: 2, 3: 4, 4: 2, 5: 4, 6: 5}                  # à quelle salle s'accroche la cellule cachée
Q = {}
for q in range(1, 7):
    cote = "O" if q % 2 else "E"                               # quartiers impairs à l'ouest, pairs à l'est
    rnd = random.Random("geole quartier %d" % q)
    for _ in range(10000):                                     # une promenade qui ne se recoupe pas
        pas, pos, ok = [], [(0, 0)], True
        for k in range(7):
            ch = [d for d in "NSEO" if (pos[-1][0] + VERS[d][0], pos[-1][1] + VERS[d][1]) not in pos
                  and not (k == 0 and d == OPP[cote]) and (k < 1 or d != OPP[pas[-1]])
                  and (pos[-1][0] + VERS[d][0], pos[-1][1] + VERS[d][1]) != (-VERS[cote][0], 0)]
            if not ch: ok = False; break
            d = rnd.choice(ch); pas.append(d); pos.append((pos[-1][0] + VERS[d][0], pos[-1][1] + VERS[d][1]))
        if not ok: continue
        a = ANNEXE[q]
        ch = [d for d in "NSEO" if (pos[a][0] + VERS[d][0], pos[a][1] + VERS[d][1]) not in pos]
        if ch and len(set(pas)) >= 3: break
    da = rnd.choice(ch)
    rs = []
    for k in range(9):
        g = GENRES[q][k] if k < 8 else "annexe"
        w, h = {"vent": (27, 19), "blocs": (20, 16), "yeux": (24, 18), "sceau": (24, 20), "annexe": (16, 14), "portail": (26, 18)}.get(g, (rnd.choice((22, 24, 26, 28)), rnd.choice((16, 18, 20))))
        c = salle("q%d_%d" % (q, k + 1), "%s — %s" % (NOMS[q][0], NOMS[q][k + 1]), w, h, q, "~" if g in ("vent",) or q == 6 and g not in ("ombre", "sceau") else "#")
        c.genre = g
        rs.append(c)
    lier(hall, cote, rs[0], 4 + 8 * ((q - 1) // 2))
    for k, d in enumerate(pas): lier(rs[k], d, rs[k + 1])
    lier(rs[a], da, rs[8])
    Q[q] = rs

TOUR = [("La Tour — le premier palier", "libre", 24, 18), ("La Tour — les Grands Yeux", "yeux", 28, 20), ("La Tour — les Blocs du guet", "blocs", 22, 16),
        ("La Tour — le Vide intérieur", "vent", 27, 19), ("La Tour — la Fenêtre", "fenetre", 22, 16), ("La Tour — la Pluie noire", "egide", 24, 18),
        ("La Tour — l'Énigme du prisonnier", "leviers", 24, 18), ("La Tour — les Yeux jumeaux", "yeux", 28, 18), ("La Tour — le Dernier repos", "repos", 20, 16),
        ("La Tour — l'Escalier aux clés", "porte_cles", 24, 20), ("La Tour — le Sommet", "geolier", 26, 22), ("La Chambre de Léo", "leo", 18, 16)]
tour = []
for k, (nom, g, w, h) in enumerate(TOUR):
    c = salle("tour_%d" % (k + 1), nom, w, h, 7, "~" if g == "vent" else "#")
    c.genre = g
    tour.append(c)
lier(hall, "N", tour[0])
for a, b, d in zip(tour, tour[1:], "ENOONENWNNN".replace("W", "N")): lier(a, d, b)

# =============================================================================
# Le contenu
# =============================================================================
GROUPES = ("ge_spectres", "ge_chaines", "ge_verrous", "ge_guetteurs", "ge_mix1", "ge_mix2", "ge_mix3")
n_lev, n_combat = 0, 0
SCEAUX = {1: "Marées", 2: "Givre", 3: "Rouages", 4: "Lueurs", 5: "Racines", 6: "Vent"}


def combats(c, n, rnd):
    global n_combat
    for (x, y) in libres(c, n, rnd, 4):
        c.l("rencontre %d %d %s" % (x, y, GROUPES[n_combat % len(GROUPES)])); c.voir(x, y, "combat"); n_combat += 1


terre(parvis)
parvis.entree("machine", 12, 13, "haut"); parvis.depart = (12, 13)
parvis[12, 15] = "Y"; parvis.voir(12, 14, "porte du retour")
parvis.l("examiner 12 15 ge_retour_ev")
ev("== ge_retour_ev\nchoix ge_ret 1 Retourner aux Canyons|Rester ici\narreter_si_pas choix_ge_ret\nflash\naller canyons_crete_vents flute")
une_fois(parvis, "ge_arrivee", apres="sauvegarder\n")
# le pont : une longue passerelle, des îlots de chaînes
for y in range(0, pont.h):
    for x in (7, 8): pont[x, y] = "=" if y % 9 not in (0, 1, 2, 8) else ","
for (cy) in (9, 18):
    for y in range(cy - 2, cy + 3):
        for x in range(4, 12): pont[x, y] = ","
    pont[4, cy] = "n"; pont[11, cy] = "n"
for x, y in ((5, 9), (10, 18)): pont.l("rencontre %d %d ge_chaines" % (x, y)); pont.voir(x, y, "combat")
une_fois(pont, "ge_pont")
terre(porte)
for k, x in enumerate((5, 8, 10, 15, 17, 20)): porte[x, 4 if k in (2, 3) else 6 if k in (1, 4) else 8] = "}"
une_fois(porte, "ge_porte", "secousse 10\n", "flash\n")
terre(hall)
for (x, y) in ((9, 7), (20, 7), (9, 13), (20, 13), (9, 20), (20, 20)): hall[x, y] = "A"
hall[14, 13] = "S"; hall.voir(14, 14, "cristal")
ouvre_tour = grille(hall, "tour_1", "geo_tour")
hall[12, 4] = "}"; hall.voir(12, 5, "sceau de la tour")
hall.l("examiner 12 4 ge_grille_ev")
ev("== ge_grille_ev\narreter_si geo_tour\ndialogue ge_grille")
hall.debut += ["si_pas vu_ge_hall au_chargement ge_hall1_ev", "si vu_ge_hall au_chargement ge_hall2_ev"]
ev("== ge_hall1_ev\nattendre 12\ndialogue ge_hall\ndrapeau vu_ge_hall\nsauvegarder")
ev("== ge_hall2_ev\narreter_si geo_tour\narreter_si_moins geo_sceau_ 6\nattendre 12\nsecousse 24\nflash\n"
   + ouvre_tour + "drapeau geo_tour\ndialogue ge_grille_ouverte\nsauvegarder")

aide_yeux = aide_cellules = False
ident_blocs = 0


def remplir(c, suivant, rnd):
    """Le contenu d'une salle selon son genre ; suivant : nom de la salle d'après (celle qu'une épreuve ouvre)."""
    global n_lev, ident_blocs, aide_yeux
    g = c.genre
    if g == "yeux":
        salle_yeux(c, c.q, 3 if c.q in (3, 4, 5) or c.w < 26 else 4)
        if not aide_yeux: pass
    elif g == "blocs":
        ident_blocs += 1
        ident = "ge%d" % ident_blocs
        ouvre = None
        terre(c)
        ouvre = grille(c, suivant, "plaques_" + ident)
        garde = {q: c[q] for q in cases_passage(c, suivant, (1,))}
        def remettre():
            for q, v in garde.items(): c[q] = v
        ancien = globals()["terre"]
        def terre2(cc, marge=2): ancien(cc, marge); remettre()
        globals()["terre"] = terre2
        salle_blocs(c, c.q, 3 if c.q != 1 or ident_blocs > 1 else 2, ident)
        globals()["terre"] = ancien
        ev("== ge_plq_%s\nflash\nsecousse 10\n%sdialogue ge_blocs_ok" % (ident, ouvre))
        x, y = next((x, y) for y in range(2, c.h - 2) for x in range(2, c.w - 2)
                    if c[x, y] == "," and any(abs(x - a) + abs(y - b) == 2 for (a, b, t) in c.cibles if t.startswith("entrée")) and not any(abs(x - a) + abs(y - b) < 2 for (a, b, _) in c.cibles))
        c[x, y] = "<"; c.l("panneau %d %d ge_blocs_note" % (x, y))
        assert c._accessible(), c.nom
    elif g == "vent": salle_vent(c, c.q)
    elif g == "leviers":
        n_lev += 1
        salle_leviers(c, n_lev, ("2413", "2143", "3241", "2134")[n_lev - 1] if n_lev < 3 else ("2134" if n_lev == 3 else "3241"), suivant)
    elif g in EPREUVES: salle_epreuve(c, g, suivant, rnd)
    elif g == "portail":
        terre(c)
        m = c.w // 2
        horiz = c.sorties_[suivant][0] in "EO" or any(v[0] in "EO" for v in c.sorties_.values())
        cote_s = c.sorties_[suivant][0]
        if cote_s in "EO":
            for y in range(c.h):
                for x in range(m - 1, m + 2): c[x, y] = "~"
            a, b = (m - 5, c.h // 2), (m + 5, c.h // 2)
        else:
            m = c.h // 2
            for x in range(c.w):
                for y in range(m - 1, m + 2): c[x, y] = "~"
            a, b = (c.w // 2, m - 4), (c.w // 2, m + 4)
        ident = "gep%d" % c.q
        for (x, y) in (a, b): c[x, y] = "@"; c.l("portail %s %d %d" % (ident, x, y), "si portail_%s tuile %d %d &" % (ident, x, y))
        c.portail = True
        # l'accès des deux rives est vérifié à part (le portail relie les deux)
        c.cibles = [t for t in c.cibles if (t[0] < m if cote_s in "EO" else t[1] < m) == ((c.depart[0] < m) if cote_s in "EO" else (c.depart[1] < m))]
    elif g == "sceau":
        terre(c)
        k = c.q
        x, y = c.w // 2, 5
        if any(abs(x - a) + abs(y - b) < 4 for (a, b, _) in c.cibles): y = c.h - 6
        c[x, y] = "}"; c.voir(x, y + 1, "sceau")
        yy = y + 3 if y < c.h // 2 else y - 3
        c.voir(x, yy, "gardien")
        c.l("si_pas geo_sceau_%d rencontre %d %d ge_garde%d ge_sceau_%d_ev" % (k, x, yy, 1 + (k - 1) % 3, k), "panneau %d %d ge_sceau" % (x, y))
        ev("== ge_sceau_%d_ev\ndrapeau geo_sceau_%d\nflash\nsecousse 16\ndialogue ge_s%d\nsauvegarder" % (k, k, k))
        c[x - 4, y] = "A"; c[x + 4, y] = "A"
    else:
        terre(c)


for q in range(1, 7):
    rnd = random.Random("contenu %d" % q)
    rs = Q[q]
    for k, c in enumerate(rs):
        remplir(c, rs[k + 1].court if k < 7 else None, rnd)
        if c.genre == "libre": combats(c, 2, rnd)
        if c.genre == "cellules":
            for x in range(4, c.w - 4, 4):
                for y in (c.h - 4,):
                    if c[x, y] == "," and all(abs(x - a) + abs(y - b) > 3 for a, b, _ in c.cibles): c[x, y] = rnd.choice("GW")
            combats(c, 1, rnd)
        if c.genre == "annexe":
            coffre(c, "q%d" % q, rnd)
            (x, y), = libres(c, 1, rnd, 2)
            c[x, y] = "G"; c.voir(x, y + 1, "cage"); c.l("panneau %d %d ge_cellule" % (x, y))
        if c.genre in EPREUVES: combats(c, 1, rnd)
    une_fois(rs[0], "ge_q%d" % q)
une_fois(Q[2][1], "ge_oeil_aide")
une_fois(Q[1][4], "ge_cellules_vides")
Q[5][3].debut.append("au_chargement ev_ge_portail"); ev("== ev_ge_portail\nsi_pas vu_ge_portail\nattendre 12\ndialogue ge_portail\ndrapeau vu_ge_portail")
rnd = random.Random("tour")
for k, c in enumerate(tour):
    remplir(c, tour[k + 1].court if k < 11 else None, rnd)
une_fois(tour[0], "ge_tour"); combats(tour[0], 2, rnd)
combats(tour[5], 2, rnd)
c = tour[4]
c[c.w // 2, 3] = "<"; une_fois(c, "ge_tour_milieu"); combats(c, 1, rnd)
c = tour[8]
c[6, 6] = "S"; c.voir(6, 7, "cristal"); une_fois(c, "ge_repos", apres="sauvegarder\n"); coffre(c, "tour", rnd)
for (c, groupe, drap, avant, apres) in ((tour[9], "ge_porte_cles", "geo_porte_cles", "ge_porte_cles", "ge_porte_cles_ok"), (tour[10], "ge_geolier", "geo_geolier", "ge_geolier", "ge_geolier_ok")):
    x, y = c.w // 2, c.h // 2 - 2
    c.voir(x, y, "gardien")
    ouvre = grille(c, tour[tour.index(c) + 1].court, drap)
    c.l("si_pas %s rencontre %d %d %s ev_%s" % (drap, x, y, groupe, apres))
    une_fois(c, avant)
    ev("== ev_%s\ndrapeau %s\nflash\nsecousse 24\n%sdialogue %s\nsauvegarder" % (apres, drap, ouvre, apres))
    for (a, b) in ((x - 6, y - 2), (x + 6, y - 2), (x - 6, y + 4), (x + 6, y + 4)): c[a, b] = "l"
leo = tour[11]
leo[9, 5] = "A" if False else ","
leo.l("si_pas geo_leo pnj leo P_LEO_FRERE 9 6 bas evenement ge_leo_ev")
leo.voir(9, 7, "Léo")
leo.debut.append("au_chargement ge_leo_ev")
leo[4, 4] = "l"; leo[13, 4] = "l"; leo[13, 10] = "W"
ev("""== ge_leo_ev
si_pas geo_leo
attendre 20
cinematique leo_cellule
dialogue ge_leo_cine
fin_cinematique
dialogue ge_leo
emotion leo note
dialogue ge_leo_2
dialogue ge_leo_sort
dialogue ge_sortie
drapeau geo_leo
drapeau yeux_fermes
sauvegarder
flash
aller labo1_coeur rituel""")

# =============================================================================
# Le sort interdit, dans le laboratoire de la maison d'Angel (carte labo1_coeur)
# =============================================================================
ev("""== ge_rituel_ev
si geo_leo
si_pas c3_fini
attendre 20
dialogue ge_rituel_avant
dialogue ge_rituel_1
cinematique sort_interdit
dialogue ge_rituel_cine
inversion inv_1 1 3
sort elior noir
secousse 12
dialogue ge_rituel_2
inversion inv_2 2 3
secousse 24
dialogue ge_rituel_3
inversion inv_3 3 3
secousse 40
flash
drapeau elior_blesse
dialogue ge_rituel_fin
fin_sort elior
cinematique angel_retour
dialogue ge_retour_cine
fin_cinematique
apparaitre angel
dialogue ge_retour
dialogue ge_oeil
cinematique oeil_don
dialogue ge_don_cine
fin_cinematique
drapeau elior_oeil
dialogue ge_don
cinematique nouvel_oeil
dialogue ge_nouvel_oeil_cine
fin_cinematique
dialogue ge_nouvel_oeil
drapeau c3_fini
cinematique fin_chapitre_3
dialogue ge_fin_chapitre
fin_cinematique
sauvegarder
aller labo1_coeur rituel""")
ev("== ge_apres_machine_ev\ndialogue ge_apres_machine")


def preparer_labo():
    """Ajoute au Cœur du laboratoire l'entrée du rituel et ce qu'on y trouve après (sans rien changer d'autre)."""
    p = os.path.join(monde.CARTES, "labo1_coeur.txt")
    s = open(p, encoding="utf-8").read()
    s = "\n".join(l for l in s.split("\n") if not l.endswith("# c3"))
    s = s.replace("si chapitre_3 examiner 12 5 c3_machine_ev", "si chapitre_3 si_pas c3_fini examiner 12 5 c3_machine_ev")
    s = s.replace("au_chargement l1_arr_coeur\n", "au_chargement l1_arr_coeur\n")
    ajout = ["si geo_leo au_chargement ge_rituel_ev # c3", "entree rituel 12 12 haut # c3", "si c3_fini examiner 12 5 ge_apres_machine_ev # c3",
             "si geo_leo pnj leofrere P_LEO_FRERE 15 10 gauche parler ge_apres_leo # c3", "si geo_leo pnj angel P_ANGEL_ANGE 9 10 droite parler ge_apres_angel # c3",
             "si geo_leo si_pas c3_fini cacher angel # c3"]
    i = s.index("\n\n== grille")
    open(p, "w", encoding="utf-8").write(s[:i] + "\n" + "\n".join(ajout) + s[i:])


if __name__ == "__main__":
    for c in SALLES:
        if getattr(c, "portail", False): c.garnitures = []
        c.tailler_ = c.tailler
        for (x, y, ch) in c.ouvrir:                          # les grilles restent fermées
            pass
    n = tout_ecrire(M["prefixe"])
    preparer_labo()
    ecrire_evenements(31, "Chapitre 3, Geôle d'Obsidienne", M["outil"])
    print("geole :", n, "cartes")

#!/usr/bin/env python3
"""v0.41 : vérifications de tout le jeu, à lancer avant chaque version.

1. Repères en double (coffres, plaques, épreuves) : deux objets différents partageaient le même
   drapeau, donc le second était déjà « fait » en arrivant.
2. Liens : chaque sortie et chaque « aller » mène à une carte et une entrée qui existent.
3. Placements : personnages et combats sur une case libre.
4. Progression : on parcourt le jeu comme un joueur (cases atteignables, portes, drapeaux,
   épreuves réussies, combats gagnés) et on vérifie que la fin est atteinte.
   Les rochers et les salles de vent ont leur propre solveur dans les constructeurs.

Usage : verifier_jeu.py [carte entree but [drapeau...]]
"""
import collections
import flamme
import marees
import ombres
import roulis
import glob
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(ICI))
sys.path.insert(0, ICI)
from monde import BLOQUANT  # noqa: E402

EPREUVES = ("brasero", "roc", "source", "ombre", "provoc", "egide", "moulin", "sceau")
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
VENT = {"N": (0, -1), "R": (0, 1), "C": (1, 0), "P": (-1, 0)}


DOUBLES = []


def lire():
    cartes = {}
    for f in sorted(glob.glob("cartes/*.txt")):
        s = open(f, encoding="utf-8").read()
        if "== grille\n" not in s:
            continue
        tete, g = s.split("== grille\n")
        lignes = [l.split() for l in tete.split("\n") if l and l[0] != "#" and ":" not in l.split()[0]]
        cartes[os.path.basename(f)[:-4]] = (lignes, [list(l) for l in g.split("\n") if l])
    evs, cour = {}, None
    for l in open("cartes/evenements.txt", encoding="utf-8").read().split("\n"):
        if l.startswith("=="):
            nom = l[2:].strip()
            if nom in evs: DOUBLES.append(nom); cour = []          # v0.48 : le jeu ne lit que le premier
            else: cour = evs[nom] = []
        elif l.strip() and l[0] != "#" and cour is not None:
            cour.append(l.split())
    return cartes, evs


CARTES, EVS = lire()
nom31 = lambda f: f[:31]          # les drapeaux sont gardés sur 31 lettres  # noqa: E731


def conditions(m, F):
    """Retire les « si F » / « si_pas F » d'une ligne ; None si une condition est fausse."""
    while m and m[0] in ("si", "si_pas") and len(m) > 2:
        if (nom31(m[1]) in F) != (m[0] == "si"):
            return None
        m = m[2:]
    return m


def lignes_nues(nom):
    for m in CARTES[nom][0]:
        while m and m[0] in ("si", "si_pas") and len(m) > 2:
            m = m[2:]
        yield m


# ---------------------------------------------------------------------------
def hache(s):
    h = 2166136261
    for b in s.encode(): h = (h ^ b) * 16777619 & 0xFFFFFFFF
    return h


def controles():
    err = ["événement en double : " + n for n in DOUBLES]
    err += ["événement trop long : " + n for n, l in EVS.items() if len(l) > 96]                       # source/exploration.c
    err += ["ligne trop longue : " + " ".join(m)[:60] for l in EVS.values() for m in l if len(" ".join(m).encode()) > 127]
    # v0.50 : le jeu retrouve scènes et événements par une empreinte de leur nom (source/histoire.c)
    for quoi, noms in (("événements", list(EVS)), ("scènes", re.findall(r"^== *(.+?) *$", "\n".join(open(f, encoding="utf-8").read() for f in glob.glob("histoire/*.txt")), re.M))):
        if len({hache(n) for n in noms}) != len(set(noms)): err.append("deux %s ont la même empreinte" % quoi)
    for f in glob.glob("histoire/*.txt"):
        for b in re.split(r"^(?===)", open(f, encoding="utf-8").read(), flags=re.M)[1:]:
            if len(b.encode()) > 65000: err.append("scène trop longue : " + b[:40])
    ids = collections.defaultdict(set)
    entrees = {n: {m[1][:15] for m in lignes_nues(n) if m[0] == "entree"} for n in CARTES}
    for n in CARTES:
        g = CARTES[n][1]
        for m in lignes_nues(n):
            if m[0] in ("coffre", "plaques", "portail") + EPREUVES and len(m) > 2:
                ids[m[0], m[1]].add(n)
            if m[0] == "sortie" and (m[3] not in CARTES or (len(m) > 4 and m[4][:15] not in entrees[m[3]])):
                err.append("%s : sortie cassée vers %s" % (n, m[3:]))
            pos = (m[1], m[2]) if m[0] == "rencontre" else (m[3], m[4]) if m[0] == "pnj" else None
            if pos and g[int(pos[1])][int(pos[0])] in BLOQUANT - set("|;Xob"):   # (gens figés, cage… : voulu)
                err.append("%s : %s sur une case occupée %s" % (n, m[0], pos))
        n_type = collections.Counter(m[0] for m in lignes_nues(n))
        for k, maxi in (("pnj", 12), ("sortie", 32), ("entree", 16), ("rencontre", 6)):      # source/carte.h
            if n_type[k] > maxi: err.append("%s : trop de lignes « %s » (%d)" % (n, k, n_type[k]))
        if len(g) > 32 or max(map(len, g)) > 32: err.append(n + " : carte trop grande")
    # Tables du programme : pas d'identifiant en double, et chaque combat demandé existe
    tables = {}
    for f in sorted(glob.glob("source/*.c")):
        for nom, corps in re.findall(r"^static const \w+ (\w+)\[\w*\] = \{\n(.*?)\n\};", open(f, encoding="utf-8").read(), re.M | re.S):
            tables[nom] = re.findall(r'^\s*\{\s*"(\w+)",(.*)', corps, re.M)
            if nom in ("ENNEMIS", "GROUPES", "OBJETS"):
                err += ["%s : « %s » en double" % (nom, k) for k, v in collections.Counter(x[0] for x in tables[nom]).items() if v > 1]
    connus = {x[0] for x in tables["ENNEMIS"]}
    groupes = {x[0] for x in tables["GROUPES"]}
    for g, reste in tables["GROUPES"]:
        err += ["groupe %s : ennemi inconnu %s" % (g, e) for e in re.findall(r'"(\w+)"', reste) if e not in connus]
    for n, (lignes, _) in CARTES.items():
        for m in lignes_nues(n):
            if m[0] == "rencontre" and len(m) > 3 and m[3] not in groupes: err.append("%s : combat inconnu %s" % (n, m[3]))
    for e, ls in EVS.items():
        for m in ls:
            if "combat" in m and m.index("combat") + 1 < len(m) and m[m.index("combat") + 1] not in groupes:
                err.append("événement %s : combat inconnu %s" % (e, " ".join(m)))
    # v0.54 : chaque témoignage a ses phrases, leurs détails et son dossier, et la bonne réponse existe ; rien n'est trop long pour l'écran
    H = {}
    for f in glob.glob("histoire/*.txt"):
        for b in re.split(r"^== ", open(f, encoding="utf-8").read(), flags=re.M)[1:]: H[b.split("\n", 1)[0].strip()] = re.findall(r"^\[([^\]|]*)[^\]]*\] ?(.*)$", b, re.M)
    for e, ls in EVS.items():
        for m in ls:
            if m[0] != "temoignage": continue
            t, d = H.get("tm_" + m[1], []), H.get("tm_%s_d" % m[1], [])
            if not (1 <= int(m[2]) <= len(t) <= 6 and 1 <= int(m[3]) <= len(d) <= 4): err.append("témoignage %s : réponse impossible" % m[1])
            err += ["témoignage %s : pas de détail pour la phrase %d" % (m[1], k + 1) for k in range(len(t)) if "tm_%s_%d" % (m[1], k + 1) not in H]
            err += ["témoignage %s : trop long : %s" % (m[1], x[:30]) for _, x in t + d if len(x) > 130]
    # v0.52 : une constellation se trace d'un seul geste (au plus deux étoiles impaires, et le départ conseillé est l'une d'elles)
    figures = {}
    for nom, nb, pts, traits, dep in re.findall(r'\{ "(\w+)", "[^"]+", (\d+), \{(.*?)\},\s+"([A-P ]+)", \'(\w)\' \}', open("source/constel.c", encoding="utf-8").read(), re.S):
        t = traits.split(); d = collections.Counter("".join(t)); imp = [c for c in d if d[c] % 2]; figures[nom] = 1
        grp = {t[0][0]}
        for _ in t: grp |= {c for a in t if set(a) & grp for c in a}
        if len(imp) > 2 or imp and dep not in imp or len(set(map(frozenset, t))) != len(t) or grp != set(d) or len(d) != int(nb) or len(re.findall(r"\{ \d+, \d+", pts)) != int(nb): err.append("constellation %s : intraçable" % nom)
    for e, ls in EVS.items():
        for m in ls:
            if m[0] == "constellation" and m[1] not in figures: err.append("constellation inconnue : " + m[1])
    err += ["%s %s en double : %s" % (k + (sorted(v),)) for k, v in ids.items() if len(v) > 1]
    for e, ls in EVS.items():
        if len(ls) > 96:
            err.append("événement %s trop long" % e)
        for m in ls:
            if m[0] == "aller" and (m[1] not in CARTES or m[2][:15] not in entrees[m[1]]):
                err.append("événement %s : aller cassé %s" % (e, m[1:]))
    return err


# ---------------------------------------------------------------------------
COINCES = set()                                  # v0.55


def jouer(depart, but, drapeaux=()):
    F, places, faits = set(map(nom31, drapeaux)), {depart}, set()

    def lancer(e):
        n0 = len(F), len(places)
        for m in EVS.get(e, []):
            c = m[0]
            if c in ("si_pas", "arreter_si") and nom31(m[1]) in F: break
            if c in ("si", "arreter_si_pas") and nom31(m[1]) not in F: break
            if c == "arreter_si_moins" and sum(f.startswith(m[1]) for f in F) < int(m[2]): break
            if c == "drapeau": F.add(nom31(m[1]))
            if c == "angel_bloquer": F.add("angel_bloque")      # v0.64
            elif c == "choix": F.add(nom31("choix_" + m[1]))
            elif c == "colonnes_baisser": F.add(nom31("colonnes_" + m[1]))
            elif c == "melodie": F.add(nom31("melodie_" + m[1][:20]))
            elif c == "coeur": F.add(nom31("coeur_" + m[1][:20]))
            elif c == "temoignage": F.add(nom31("temoin_" + m[1][:20]))
            elif c == "forger": F.add(nom31("forge_" + m[1][:20]))
            elif c == "constellation": F.add(nom31("constel_" + m[1][:20]))
            elif c == "ranger": F.add(nom31("recit_" + m[1][:24]))
            elif c == "aller": places.add((m[1], m[2][:15]))
        return (len(F), len(places)) != n0

    def explorer(nom, entree):
        g = [l[:] for l in CARTES[nom][1]]
        L = [m for m in (conditions(m, F) for m in CARTES[nom][0]) if m]
        W, H = len(g[0]), len(g)
        for m in L:
            if m[0] == "tuile": g[int(m[2])][int(m[1])] = m[3]
            elif m[0] == "remplacer": g = [[m[2] if c == m[1] else c for c in l] for l in g]
            elif m[0] == "au_chargement": lancer(m[1])
        if any(m[0] == "ombres" and nom31("ombres_" + m[1]) in F for m in L): g = [["," if c == "v" else c for c in l] for l in g]      # v0.65 : résolu, les ombres restent
        pnj = {(int(m[3]), int(m[4])) for m in L if m[0] == "pnj"}
        combats = {(int(m[1]), int(m[2])): m[4] if len(m) > 4 else "" for m in L if m[0] == "rencontre"}
        deux_sens = any(m[0] == "remplacer" for m0 in L if m0[0] == "examiner" for m in EVS.get(m0[3], []))
        canyon = ["theme", "canyon"] in L or ["theme", "geole"] in L
        portails = collections.defaultdict(list)
        for m in L:
            if m[0] == "portail": portails[m[1]].append((int(m[2]), int(m[3])))
        sorties = {(int(m[1]), int(m[2])): (m[3], m[4][:15]) for m in L if m[0] == "sortie"}
        libre = lambda x, y: 0 <= x < W and 0 <= y < H and (x, y) not in pnj and g[y][x] not in BLOQUANT   # noqa: E731
        p0 = [(int(m[2]), int(m[3])) for m in L if m[0] == "entree" and m[1][:15] == entree]
        vus, f = set(p0), list(p0)
        if ["theme", "masques"] in L and any(c in "uoT" for l in g for c in l):      # v0.45 : le masque porté fait partie de l'état
            etats, fe = {(q, 0) for q in p0}, [(q, 0) for q in p0]
            while fe:
                (x, y), m0 = fe.pop()
                if (x, y) in sorties and (x, y) not in p0: places.add(sorties[x, y]); continue
                for dx, dy in D4:
                    a, b = x + dx, y + dy
                    if not (0 <= a < W and 0 <= b < H): continue
                    c = g[b][a]
                    if c in "123": s = ((x, y), int(c))
                    elif libre(a, b) or c in "uoT" and "uoT".index(c) + 1 == m0: s = ((a, b), m0)
                    else: continue
                    if s not in etats: etats.add(s); fe.append(s)
            vus, f = {q for q, _ in etats}, []
        col = next((m[1] for m in L if m[0] == "colonnes"), None)
        if col and p0:                                            # v0.49 : les colonnes font partie de l'état
            H_, B_, S_ = "();", "+CP", "_$*"
            if nom31("colonnes_" + col) in F: g = [[B_[H_.index(c)] if c in H_ else c for c in l] for l in g]
            else:
                def ouvert(x, y, e):
                    if not (0 <= x < W and 0 <= y < H) or (x, y) in pnj: return False
                    c = g[y][x]
                    return not e >> B_.index(c) & 1 if c in B_ else bool(e >> H_.index(c) & 1) if c in H_ else c not in BLOQUANT
                levees = {H_.index(c) for l in g for c in l if c in H_}       # (chaque couleur a un seul état, chez les roses)

                def rose(e, o, f):
                    if o in levees: e |= 1 << o
                    else: e &= ~(1 << o)
                    return e & ~(1 << f) if f in levees else e | 1 << f
                etats, fe = {(p0[0], 0)}, [(p0[0], 0)]
                while fe:
                    (x, y), e = fe.pop()
                    if (x, y) in sorties and (x, y) not in p0: places.add(sorties[x, y]); continue
                    for dx, dy in D4:
                        a, b = x + dx, y + dy
                        c = g[b][a] if 0 <= a < W and 0 <= b < H else "#"
                        ROSES = {"_": (0, 1), "$": (0, 2), "*": (1, 0), "&": (1, 2), "@": (2, 0), "^": (2, 1)}
                        if ["theme", "ronce"] in L:                # v0.50 : une rose ouvre une couleur et en referme une autre
                            s = ((x, y), rose(e, *ROSES[c])) if c in ROSES else ((a, b), e) if ouvert(a, b, e) else None
                        else: s = ((x, y), e ^ 1 << S_.index(c)) if c in S_ else ((a, b), e) if ouvert(a, b, e) else None
                        if s and s not in etats: etats.add(s); fe.append(s)
                vus, f = {q for q, _ in etats}, []
        rv = next((m for m in L if m[0] == "reves"), None)
        if rv:                                                    # v0.57 : celui d'avant reste sur son coussin ; au plus NOMBRE rêveurs
            if nom31("reves_" + rv[1]) in F: g = [["m" if c in "();" else c for c in l] for l in g]
            elif p0:
                dep = (int(rv[3]), int(rv[4]))
                def tenus(H):
                    v, fe = {dep}, [dep]
                    while fe:
                        x, y = fe.pop()
                        for dx, dy in D4:
                            q = (x + dx, y + dy)
                            if q in v or not (0 <= q[0] < W and 0 <= q[1] < H_) or q in pnj: continue
                            c = g[q[1]][q[0]]
                            if c in "();" and "();".index(c) + 1 in H or c not in BLOQUANT: v.add(q); fe.append(q)
                    return v
                H_ = H; essais, vus_h, reste = [()], {()}, set()
                for h in essais:
                    v = tenus(set(h)); reste |= v
                    if len(h) < int(rv[2]):
                        for k in {int(g[y][x]) for x, y in v if g[y][x] in "123"} - set(h):
                            n = tuple(sorted(h + (k,)))
                            if n not in vus_h: vus_h.add(n); essais.append(n)
                vus, f = reste | {q for q in p0}, []
                for q in reste:
                    if q in sorties and q not in p0: places.add(sorties[q])
        ici, fe_ = set(p0), list(p0) if any(m[0] in ("danse", "roulis", "poursuite") for m in L) else []                               # v0.63 : les cases où l'on marche, depuis l'entrée
        while fe_:
            x, y = fe_.pop()
            for dx, dy in D4:
                q = (x + dx, y + dy)
                if q not in ici and 0 <= q[1] < len(g) and 0 <= q[0] < len(g[q[1]]) and g[q[1]][q[0]] not in BLOQUANT: ici.add(q); fe_.append(q)
        dn = next((m for m in L if m[0] == "danse"), None)
        if dn and p0 and nom31("danse_" + dn[1]) not in F:        # v0.62 : la rosace et les quatre dalles sont à portée
            if {"+", "1", "2", "3", "4"} <= {g[y][x] for x, y in ici} and 1 < int(dn[3]) <= int(dn[4]) <= 9: F.add(nom31("danse_" + dn[1])); lancer(dn[2])
        ma = next((m for m in L if m[0] == "marees"), None)
        if ma and p0 and nom31("marees_" + ma[1]) not in F:       # v0.66 : en sonnant les cloches, on arrive à la marque ; et jamais coincé
            G_ = {(x, y): g[y][x] for y in range(len(g)) for x in range(len(g[y]))}
            sol_ = marees.resoudre(G_, p0[0], int(ma[3]))
            if sol_ and sol_[0] > 0 and not marees.coincable(G_, p0[0], int(ma[3])): F.add(nom31("marees_" + ma[1])); lancer(ma[2])
        ob = next((m for m in L if m[0] == "ombres"), None)
        if ob and p0 and nom31("ombres_" + ob[1]) not in F:       # v0.65 : en tournant les cadrans, on arrive à la marque ; et sans les tourner, non
            G_ = {(x, y): g[y][x] for y in range(len(g)) for x in range(len(g[y]))}
            sol_ = ombres.resoudre(G_, p0[0], int(ob[3]), int(ob[4]))
            if sol_ and sol_[0] > 0: F.add(nom31("ombres_" + ob[1])); lancer(ob[2])
        sv = next((m for m in L if m[0] == "poursuite"), None)
        if sv and p0 and nom31("poursuite_" + sv[1]) not in F:    # v0.64 : la marque est à portée, et la lumière a de la place autour d'elle
            M_ = {q for q in ici if g[q[1]][q[0]] in "m+"}
            if sum(g[y][x] == "+" for x, y in ici) == 1 and len(M_) >= 60 and 5 <= int(sv[3]) and int(sv[4]) >= 18: F.add(nom31("poursuite_" + sv[1])); lancer(sv[2])
        rl = next((m for m in L if m[0] == "roulis"), None)
        if rl and p0 and nom31("roulis_" + rl[1]) not in F:       # v0.63 : tous les leviers sont à portée, et la fosse a une solution
            Q_ = {c_: [(x, y) for y in range(len(g)) for x in range(len(g[y])) if g[y][x] == c_] for c_ in "^_()!yxbB"}
            pres = lambda q: any((q[0] + a, q[1] + b) in ici for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))                          # noqa: E731
            if all(Q_[c_] and all(pres(q) for q in Q_[c_]) for c_ in "^_()!") and not any(q in ici for q in Q_["y"] + Q_["x"]) and roulis.resoudre(Q_["b"] + Q_["B"], Q_["x"] + Q_["B"], Q_["y"] + Q_["x"] + Q_["b"] + Q_["B"]):
                F.add(nom31("roulis_" + rl[1])); lancer(rl[2])
        ps = next((m for m in L if m[0] == "pesee"), None)
        if ps and nom31("pesee_" + ps[1]) not in F:               # v0.61 : on peut équilibrer les poids, sans toucher à ceux qui sont scellés
            P_ = [(int(m[3]), g[int(m[2])][int(m[1])], len(m) > 4) for m in L if m[0] == "poids"]; atteints = {0}
            for v, c_, sc in P_: atteints = {a + s * v for a in atteints for s in (((1,) if c_ == "_" else (-1,)) if sc else (1, -1))}
            if P_ and all(c_ in "_$" for _, c_, _ in P_) and 0 in atteints and sum(v if c_ == "_" else -v for v, c_, _ in P_): F.add(nom31("pesee_" + ps[1])); lancer(ps[2])
        rg = next((m for m in L if m[0] == "regle"), None)
        if rg and p0 and nom31("regle_" + rg[1]) not in F:        # v0.60 : la sortie s'atteint en respectant la règle ; sans elle, on ne passe pas
            GD = {(0, -1): (-1, 0), (-1, 0): (0, 1), (0, 1): (1, 0), (1, 0): (0, -1)}; h_, b_ = int(rg[5]), int(rg[6])
            def permis(x, y, d0, d):
                if not h_ <= y <= b_: return True
                if d == (-d0[0], -d0[1]): return False
                return d != GD[d0] if rg[2][0] == "g" else d0 != GD[d] if rg[2][0] == "d" else not (d == d0 and g[y][x] == "+")
            e0 = ((int(rg[3]), int(rg[4])), (0, -1)); et, fe = {e0}, [e0]
            while fe:
                (x, y), d0 = fe.pop()
                for d in D4:
                    q = (x + d[0], y + d[1])
                    if libre(*q) and permis(x, y, d0, d) and (q, d) not in et and q not in sorties: et.add((q, d)); fe.append((q, d))
            zone = {q for q, _ in et}; vus, f = zone | set(p0), []
            for q in p0:                                          # l'entrée du sud, elle, reste toujours libre
                for d in D4:
                    if (q[0] + d[0], q[1] + d[1]) in sorties: vus.add((q[0] + d[0], q[1] + d[1]))
            if int(rg[6]) > int(rg[5]) and not any(q[1] < h_ for q in zone): COINCES.add(nom)
        lp = next((m for m in L if m[0] == "lampes"), None)
        if lp and p0 and nom31("lampes_" + lp[1]) not in F:       # v0.59 : les lampes sœurs ; on peut toujours tout allumer, et toutes se touchent
            LP = [(x, y) for y in range(H) for x in range(W) if g[y][x] in "uo"]; IX = {q: 1 << k for k, q in enumerate(LP)}
            V_ = [IX[q] | sum(IX.get((q[0] + a, q[1] + b), 0) for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3))) for q in LP]
            dep_ = sum(IX[q] for q in LP if g[q[1]][q[0]] == "u"); at, fe = set(p0), list(p0)
            while fe:
                x, y = fe.pop()
                for d in D4:
                    q = (x + d[0], y + d[1])
                    if libre(*q) and q not in at: at.add(q); fe.append(q)
            touche = all(any((q[0] + d[0], q[1] + d[1]) in at for d in D4) for q in LP); base = []
            for v in V_:
                for b in base: v = min(v, v ^ b)
                if v: base.append(v)
            for b in sorted(base, reverse=True): dep_ = min(dep_, dep_ ^ b)
            if touche and dep_ == 0: F.add(nom31("lampes_" + lp[1])); lancer(lp[2])
            else: COINCES.add(nom)
        tr = next((m for m in L if m[0] == "trio"), None)
        if tr:                                                    # v0.58 : les amis séparés ; on peut toujours se retrouver, d'où que l'on soit
            if nom31("trio_" + tr[1]) in F: g = [["m" if c in "();" else c for c in l] for l in g]
            elif p0:
                comp, D_ = {}, {}
                nu = lambda q: 0 <= q[0] < W and 0 <= q[1] < H and q not in pnj and g[q[1]][q[0]] not in "ENR();" and g[q[1]][q[0]] not in BLOQUANT      # noqa: E731
                for y in range(H):
                    for x in range(W):
                        if nu((x, y)) and (x, y) not in comp:
                            k = len(D_); D_[k] = set(); comp[x, y] = k; fe = [(x, y)]
                            while fe:
                                a = fe.pop()
                                if g[a[1]][a[0]] in "123": D_[k].add(g[a[1]][a[0]])
                                for d in D4:
                                    b = (a[0] + d[0], a[1] + d[1])
                                    if nu(b) and b not in comp: comp[b] = k; fe.append(b)
                AR = collections.defaultdict(set)
                for y in range(H):
                    for x in range(W):
                        if g[y][x] in "ENR();":
                            for (a, b) in (((x - 1, y), (x + 1, y)), ((x, y - 1), (x, y + 1))):
                                if a in comp and b in comp: AR[comp[a]].add((comp[b], g[y][x])); AR[comp[b]].add((comp[a], g[y][x]))
                qui = "ER" if nom.endswith("passage_deux") else "ENR"
                d0, but = comp[int(tr[2]), int(tr[3])], comp[(int(tr[4]) + int(tr[6])) // 2, (int(tr[5]) + int(tr[7])) // 2]
                S0 = (d0,) * len(qui); pr = collections.defaultdict(list); et = {S0}; fe = [S0]
                while fe:
                    e = fe.pop()
                    for i, c in enumerate(qui):
                        for q, t in AR[e[i]]:
                            if t == c or t in "();" and any("123"["();".index(t)] in D_[e[j]] for j in range(len(qui)) if j != i):
                                s = e[:i] + (q,) + e[i + 1:]; pr[s].append(e)
                                if s not in et: et.add(s); fe.append(s)
                fin_ = (but,) * len(qui); bon, fe = {fin_}, [fin_]
                while fe:
                    for q in pr[fe.pop()]:
                        if q not in bon: bon.add(q); fe.append(q)
                if fin_ not in et or bon != et: COINCES.add(nom)
                if fin_ in et: F.add(nom31("trio_" + tr[1])); lancer(tr[8])
        ju = next((m for m in L if m[0] == "jumelle"), None)
        if ju and p0 and nom31("jumelle_" + ju[1]) not in F:       # v0.56 : l'ombre fait les mêmes pas, en miroir
            j0 = (int(ju[2]), int(ju[3])); vu_, fe = {(p0[0], j0)}, [(p0[0], j0)]; gagne = False
            while fe and not gagne:
                (x, y), (a, b) = fe.pop()
                if g[y][x] == "P" and g[b][a] == "C": gagne = True
                for dx, dy in D4:
                    if not libre(x + dx, y + dy) or (x + dx, y + dy) in sorties: continue
                    q = (a - dx, b + dy); q = q if libre(*q) and g[q[1]][q[0]] != "P" else (a, b)
                    s = ((x + dx, y + dy), q)
                    if s not in vu_: vu_.add(s); fe.append(s)
            if gagne: F.add(nom31("jumelle_" + ju[1])); lancer(ju[4])
        ep = next((m[1] for m in L if m[0] == "epoques"), None)
        if ep:                                                    # v0.55 : aujourd'hui, ou le jour de l'évasion ; on ne reste jamais coincé
            if nom31("epoques_" + ep) in F: g = [["m" if c in "()+C" else c for c in l] for l in g]
            elif "pa_lanterne" in F and p0:
                def ouv(x, y, t):
                    if not (0 <= x < W and 0 <= y < H) or (x, y) in pnj: return False
                    c = g[y][x]
                    return t == 1 if c == "(" else t == 0 if c == "C" else c not in BLOQUANT
                S0 = [(q, 0) for q in p0]; suiv = {}; fe = list(S0); etats = set(S0)
                while fe:
                    e = fe.pop(); (x, y), t = e
                    if (x, y) in sorties and (x, y) not in p0: suiv[e] = []; continue
                    v = [((x + dx, y + dy), t) for dx, dy in D4 if ouv(x + dx, y + dy, t)]
                    if g[y][x] != "P" and ouv(x, y, 1 - t): v.append(((x, y), 1 - t))
                    suiv[e] = v
                    for s in v:
                        if s not in etats: etats.add(s); fe.append(s)
                for q, _ in etats:
                    if q in sorties: places.add(sorties[q])
                prec = {}
                for e, v in suiv.items():
                    for s in v: prec.setdefault(s, []).append(e)
                ok_, fe = {e for e in etats if e[0] in sorties}, [e for e in etats if e[0] in sorties]
                while fe:
                    for q in prec.get(fe.pop(), []):
                        if q not in ok_: ok_.add(q); fe.append(q)
                if ok_ and len(ok_) != len(etats): COINCES.add(nom)
                vus, f = {q for q, _ in etats}, []
        eg = next((m for m in L if m[0] == "egarement"), None)
        if eg and p0:                                             # v0.51 : suivre les épées mène toujours au bout (les quatre bords sont ouverts)
            vus2, f2 = set(p0), list(p0)
            while f2:
                x, y = f2.pop()
                for dx, dy in D4:
                    if libre(x + dx, y + dy) and (x + dx, y + dy) not in vus2: vus2.add((x + dx, y + dy)); f2.append((x + dx, y + dy))
            if any(x == 0 for x, _ in vus2) and any(y == 0 for _, y in vus2) and any(x == W - 1 for x, _ in vus2) and any(y == H - 1 for _, y in vus2): F.add(nom31("egarement_" + eg[1])); lancer(eg[3])
        fl = next((m for m in L if m[0] == "flamme"), None)
        if fl:                                                    # v0.48 : porter la flamme de lanterne en lanterne
            lant = {(int(m[1]), int(m[2])): int(m[3]) for m in L if m[0] == "lanterne"}
            if nom31("flamme_" + fl[1]) in F: g = [["," if c == "%" else c for c in l] for l in g]
            elif p0:
                tout = flamme.allumer([l[:] for l in g], [(int(m[1]), int(m[2])) for m in L if m[0] == "foyer"], lant, int(fl[2]), p0[0])[1]
                if tout: F.add(nom31("flamme_" + fl[1])); lancer(fl[3])
        quais = [(int(m[1]), int(m[2])) for m in L if m[0] == "wagon"]
        if quais and p0:                                          # v0.47 : aiguillages et place du wagonnet font partie de l'état
            DN = {"bas": (0, 1), "haut": (0, -1), "gauche": (-1, 0), "droite": (1, 0)}
            aig = [(int(m[1]), int(m[2]), DN[m[3]], (DN[m[4]], DN[m[5]])) for m in L if m[0] == "aiguillage"]
            lev = {(int(m[1]), int(m[2])): [int(q) for q in m[3:]] for m in L if m[0] == "levier"}
            rail = lambda x, y: 0 <= x < W and 0 <= y < H and g[y][x] == "T"   # noqa: E731

            def rouler(x, y, et):
                d = next(q for q in D4 if rail(x + q[0], y + q[1]))
                while True:
                    x, y = x + d[0], y + d[1]; venu = (-d[0], -d[1])
                    k = next((k for k, a in enumerate(aig) if a[:2] == (x, y)), None)
                    if k is not None: d = aig[k][3][et >> k & 1] if venu == aig[k][2] else aig[k][2]; continue
                    s = [q for q in D4 if q != venu and rail(x + q[0], y + q[1])]
                    if not s: return x, y
                    d = s[0]
            w0 = min(quais, key=lambda q: abs(q[0] - p0[0][0]) + abs(q[1] - p0[0][1]))
            etats, fe = {(p0[0], 0, w0)}, [(p0[0], 0, w0)]
            while fe:
                (x, y), et, w = fe.pop()
                if (x, y) in sorties and (x, y) not in p0: places.add(sorties[x, y]); continue
                for dx, dy in D4:
                    a, b = x + dx, y + dy; s = None
                    if (a, b) == w:
                        q = rouler(a, b, et); r = next(((q[0] + i, q[1] + j) for i, j in ((0, -1), (0, 1), (-1, 0), (1, 0)) if libre(q[0] + i, q[1] + j)), None)
                        if r: s = (r, et, q)
                    elif (a, b) in lev:
                        n = et
                        for q in lev[a, b]: n ^= 1 << q
                        s = ((x, y), n, w)
                    elif libre(a, b): s = ((a, b), et, w)
                    if s and s not in etats: etats.add(s); fe.append(s)
            vus, f = {q for q, _, _ in etats}, []
        while f:
            x, y = f.pop()
            if (x, y) in sorties and (x, y) not in p0:
                places.add(sorties[x, y]); continue
            v = VENT.get(g[y][x]) if canyon else None
            if v and deux_sens and v[0]: pas = [v, (-v[0], 0)]
            elif v and libre(x + v[0], y + v[1]): pas = [v]
            else: pas = D4
            suite = [(x + dx, y + dy) for dx, dy in pas]
            for ps in portails.values():
                if len(ps) == 2:
                    for a, b in (ps, ps[::-1]):
                        if abs(a[0] - x) + abs(a[1] - y) == 1: suite += [(b[0] + dx, b[1] + dy) for dx, dy in D4]
            for q in suite:
                if q not in vus and libre(*q): vus.add(q); f.append(q)
        pres = lambda x, y: any((x + dx, y + dy) in vus for dx, dy in D4)    # noqa: E731
        for (x, y), e in combats.items():
            if e and ((x, y) in vus or pres(x, y)): lancer(e)
        for m in L:
            c = m[0]
            if c in EPREUVES and len(m) >= 5 and pres(int(m[2]), int(m[3])):
                F.add(nom31("%s_%s" % (c, m[1]))); lancer(m[4])
            elif c == "portail" and pres(int(m[2]), int(m[3])): F.add(nom31("portail_" + m[1]))
            elif c == "examiner" and pres(int(m[1]), int(m[2])): lancer(m[3])
            elif c == "coffre" and pres(int(m[2]), int(m[3])): F.add(nom31("coffre_" + m[1]))
            elif c == "pnj" and len(m) > 7 and m[6] != "parler" and pres(int(m[3]), int(m[4])): lancer(m[7])
            elif c == "champ" and any(g[y][x] == "x" for x, y in vus): F.add(nom31("champ_" + m[1])); lancer(m[4])
            elif c == "plaques" and vus: F.add(nom31("plaques_" + m[1])); lancer(m[2])
            elif c == "enigme":
                cases = [(x, y) for y in range(H) for x in range(W) if g[y][x] in set(m[1])]
                if len(cases) >= len(set(m[1])) and all(q in vus for q in cases): F.add(nom31("enigme_" + nom[:24]))
            elif c in ("declencheur", "decl") and (int(m[1]), int(m[2])) in vus: lancer(m[3])
        faits.add((nom, entree))

    while True:
        avant = len(F), len(places)
        for p in sorted(places): explorer(*p)
        if (len(F), len(places)) == avant: break
    return {n for n, _ in places}, F


if __name__ == "__main__":
    if len(sys.argv) > 3:
        c, F = jouer((sys.argv[1], sys.argv[2]), None, sys.argv[4:])
        print(len(c), "cartes atteintes ;", sys.argv[3], "atteint" if sys.argv[3] in c or sys.argv[3] in F else "NON ATTEINT")
        sys.exit()
    err = controles()
    print("contrôles :", len(err), "problème(s)")
    for e in err: print("  -", e)
    ok = not err
    # chapitre 3, en une seule partie : de la machine du laboratoire à la porte de la Geôle
    c, F = jouer(("abysses_recif", "machine"), None, ["chapitre_3"])
    for k, w in enumerate(("abysses", "glacebrume", "rouages", "lucioles", "jungle", "canyons"), 1):
        tot = {n for n in CARTES if n.startswith(w + "_")}
        manque = sorted(tot - c)
        cle = "cle_geole_%d" % k in F
        ok = ok and cle and not manque
        print("  %-11s %d/%d cartes, clé %s%s" % (w, len(tot) - len(manque), len(tot), "obtenue" if cle else "MANQUANTE",
                                                  " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    # la Geôle et la fin du chapitre 3
    tot = {n for n in CARTES if n.startswith("geole_")}
    manque = sorted(tot - c)
    fin = "c3_fini" in F
    ok = ok and fin and not manque
    print("  %-11s %d/%d cartes, fin du chapitre %s%s" % ("geole", len(tot) - len(manque), len(tot), "atteinte" if fin else "NON ATTEINTE",
                                                         " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    # chapitre 4 : la machine du laboratoire ouvre la route des mondes
    for w, n in (("moisson", 1), ("masques", 2), ("livres", 3), ("mine", 4), ("bambou", 5), ("echo", 6), ("ronce", 7), ("lame", 8)):
        tot = {x for x in CARTES if x.startswith(w + "_")}
        manque = sorted(tot - c)
        ecl = "eclat_aube_%d" % n in F
        ok = ok and ecl and not manque
        print("  %-11s %d/%d cartes, éclat %s%s" % (w, len(tot) - len(manque), len(tot), "obtenu" if ecl else "MANQUANT",
                                                    " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    # v0.52 : la montée vers la Forge des Étoiles
    tot = {x for x in CARTES if x.startswith("astre_")}; manque = sorted(tot - c); fin = "fo_portes" in F; ok = ok and fin and not manque
    print("  %-11s %d/%d cartes, portes de la Forge %s%s" % ("astre", len(tot) - len(manque), len(tot), "atteintes" if fin else "NON ATTEINTES", " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    # v0.53 : la Forge des Étoiles et la fin du chapitre 4
    tot = {x for x in CARTES if x.startswith("forge_")}; manque = sorted(tot - c); fin = "c4_fini" in F and "seth_mort" in F; ok = ok and fin and not manque
    print("  %-11s %d/%d cartes, fin du chapitre 4 %s%s" % ("forge", len(tot) - len(manque), len(tot), "atteinte" if fin else "NON ATTEINTE", " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    # v0.54 : chapitre 5
    tot = {x for x in CARTES if x.startswith("loi_")}; manque = sorted(tot - c); fin = "cb_affaire" in F; ok = ok and fin and not manque
    print("  %-11s %d/%d cartes, affaire %s%s" % ("loi", len(tot) - len(manque), len(tot), "acceptée" if fin else "NON ACCEPTÉE", " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    tot = {x for x in CARTES if x.startswith("ame_")}; manque = sorted(tot - c); fin = "pa_registre" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, registre %s%s%s" % ("ame", len(tot) - len(manque), len(tot), "corrigé" if fin else "NON CORRIGÉ", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; ON PEUT RESTER COINCÉ : %s" % sorted(COINCES) if COINCES else ""))
    tot = {x for x in CARTES if x.startswith("omb_")}; manque = sorted(tot - c); fin = "qo_fini" in F; ok = ok and fin and not manque
    print("  %-11s %d/%d cartes, ombres %s%s" % ("omb", len(tot) - len(manque), len(tot), "rendues" if fin else "NON RENDUES", " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    tot = {x for x in CARTES if x.startswith("sng_")}; manque = sorted(tot - c); fin = "so_fini" in F; ok = ok and fin and not manque
    print("  %-11s %d/%d cartes, Chaos %s%s" % ("sng", len(tot) - len(manque), len(tot), "réveillé" if fin else "NON RÉVEILLÉ", " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    tot = {x for x in CARTES if x.startswith("jad_")}; manque = sorted(tot - c); fin = "ja_fini" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, carnet %s%s ; %d drapeaux en tout (2048 au plus)" % ("jad", len(tot) - len(manque), len(tot), "lu" if fin else "NON LU", " ; jamais atteintes : " + ", ".join(manque) if manque else "", len(F)))
    tot = {x for x in CARTES if x.startswith("mtl_")}; manque = sorted(tot - c); fin = "mt_fini" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, lampes %s%s%s" % ("mtl", len(tot) - len(manque), len(tot), "allumées" if fin else "NON ALLUMÉES", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; COINCÉ : %s" % sorted(COINCES) if COINCES else ""))
    tot = {x for x in CARTES if x.startswith("tsl_")}; manque = sorted(tot - c); fin = "ts_fini" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, jury %s%s%s" % ("tsl", len(tot) - len(manque), len(tot), "au complet" if fin else "INCOMPLET", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; COINCÉ : %s" % sorted(COINCES) if COINCES else ""))
    tot = {x for x in CARTES if x.startswith("gtr_")}; manque = sorted(tot - c); fin = "c5_fini" in F; ok = ok and fin and len(tot) == 70 and not manque and not COINCES
    print("  %-11s %d/%d cartes, chapitre 5 %s%s%s" % ("gtr", len(tot) - len(manque), len(tot), "terminé" if fin else "INCOMPLET", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; COINCÉ : %s" % sorted(COINCES) if COINCES else ""))
    tot = {x for x in CARTES if x.startswith("fet_")}; manque = sorted(tot - c); fin = "ft_fini" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, %s%s%s" % ("fet", len(tot) - len(manque), len(tot), "Grand Bal" if fin else "INCOMPLET", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; COINCÉ : %s" % sorted(COINCES) if COINCES else ""))
    tot = {x for x in CARTES if x.startswith("pqt_")}; manque = sorted(tot - c); fin = "pq_fini" in F and "soren_mort" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, %s%s%s" % ("pqt", len(tot) - len(manque), len(tot), "troisième jour" if fin else "INCOMPLET", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; COINCÉ : %s" % sorted(COINCES) if COINCES else ""))
    tot = {x for x in CARTES if x.startswith("thc_")}; manque = sorted(tot - c); fin = "th_fini" in F and "angel_bloque" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, %s%s%s ; %d drapeaux" % ("thc", len(tot) - len(manque), len(tot), "la pièce est finie" if fin else "INCOMPLET", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; COINCÉ : %s" % sorted(COINCES) if COINCES else "", len(F)))
    tot = {x for x in CARTES if x.startswith("bla_")}; manque = sorted(tot - c); fin = "bl_fini" in F and "noam_mort" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, %s%s%s" % ("bla", len(tot) - len(manque), len(tot), "l'autre lisière" if fin else "INCOMPLET", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; COINCÉ : %s" % sorted(COINCES) if COINCES else ""))
    tot = {x for x in CARTES if x.startswith("riv_")}; manque = sorted(tot - c); fin = "ri_fini" in F and "angel_mort" in F; ok = ok and fin and not manque and not COINCES
    print("  %-11s %d/%d cartes, %s%s%s" % ("riv", len(tot) - len(manque), len(tot), "la mer est revenue" if fin else "INCOMPLET", " ; jamais atteintes : " + ", ".join(manque) if manque else "", " ; COINCÉ : %s" % sorted(COINCES) if COINCES else ""))
    tot = {x for x in CARTES if x.startswith("epi_")}; manque = sorted(tot - c); fin = "ep_fini" in F; ok = ok and fin and not manque
    print("  %-11s %d/%d cartes, %s%s" % ("epi", len(tot) - len(manque), len(tot), "FIN DU JEU" if fin else "INCOMPLET", " ; jamais atteintes : " + ", ".join(manque) if manque else ""))
    print("TOUT EST BON" if ok else "À CORRIGER")
    sys.exit(not ok)

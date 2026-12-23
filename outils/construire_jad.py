#!/usr/bin/env python3
"""Chapitre 5 — MONDE 5 : l'École de Magie, aujourd'hui et autrefois (cartes/jad_*.txt), 60 cartes.

De DidiKaria : on joue Seth, avec Angel et Nox, autrefois ; pourquoi Angel est parti (Vitae) ; pourquoi Nox et Seth ont été renvoyés (Côme).
PROPOSITION (le reste) : les lieux, les gens de l'école, les bêtises, l'allure de Vitae, les combats et toutes les paroles.

Nouveau : les amis séparés (ligne « trio », source/exploration.c) : on passe de l'un à l'autre, et on doit se retrouver.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "jad_", "titre": "Chapitre 5 — Monde 5", "lieu": "École de Magie",
     "outil": "construire_jad.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="jadis", decor="AAa.", genre="foret"):
    """genre : « vallee » (les douves autour), « foret » (murs et jardins), « maison » (les salles)."""
    c = Carte(M, court, num, titre, titre, w, h, theme, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond, c.genre, c.choix_decor = False, [], genre, decor
    if genre == "maison": c.ambiance = "poussiere"
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = [{"E": (c.w - 1 - p, pos + k), "O": (p, pos + k), "N": (pos + k, p), "S": (pos + k, c.h - 1 - p)}[cote] for k in range(larg) for p in (1, 2)]
    c.ponts_cond.append((cases, drapeau, ":" if c.genre == "foret" else "m" if c.genre == "maison" else "=", False))


def epreuve(c, genre, ident, x, y, tuile, devant, enleve=False):
    d = "%s_%s" % (genre, ident)
    c[x, y] = tuile
    c.l("%s %s %d %d ja_%s_ev ja_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("ja_%s_ev" % ident, d, c, "ja_%s_ok" % ident))


# --- aujourd'hui
grille = C("grille", 1, "La Grille, aujourd'hui", 26, 18, genre="vallee", decor="Aa.")
hall_p = C("hall_present", 2, "Le Hall, aujourd'hui", 28, 18, genre="maison", decor="GGl")
classe_p = C("classe_present", 3, "La Classe de Xavier, aujourd'hui", 26, 16, genre="maison", decor="}}n")
aile = C("aile_fermee", 4, "L'Aile fermée", 28, 18, genre="maison", decor="rGn")
chambre = C("chambre_12", 5, "La Chambre 12", 24, 16, genre="maison", decor="n}")
# --- I. la rentrée
dortoir = C("dortoir", 6, "Le Dortoir", 28, 18, genre="maison", decor="WWr")
escalier = C("escalier", 7, "Le Grand Escalier", 26, 18, genre="maison", decor="Gl")
hall = C("hall", 8, "Le Hall des quatre horloges", 30, 18, genre="maison", decor="GGl")
refectoire = C("refectoire", 9, "Le Réfectoire", 30, 18, genre="maison", decor="}}}")
cuisines = C("cuisines", 10, "Les Cuisines", 26, 16, genre="maison", decor="{{}")
portraits = C("portraits", 11, "La Galerie des portraits", 28, 16, genre="maison", decor="Gl")
classe = C("classe", 12, "La Classe de Xavier", 26, 16, genre="maison", decor="}}n")
cour = C("cour", 13, "La Cour d'honneur", 32, 22, genre="vallee", decor="AaA.")
serre = C("serre", 14, "La Serre", 26, 16, genre="maison", decor="aaA")
terrain_ = C("terrain", 15, "Le Terrain de duel", 28, 18, genre="vallee", decor="a.r")
# --- II. les quatre cents coups
dortoir_n = C("dortoir_nuit", 16, "Le Dortoir, la nuit", 28, 18, genre="maison", decor="WWr")
rondes = C("rondes", 17, "Le Couloir des rondes", 28, 18, genre="maison")
trio1 = C("passage_balais", 18, "Le Passage des balais", 28, 20, genre="maison")
grenier = C("grenier", 19, "Le Grenier aux costumes", 26, 18, genre="maison", decor="r{r")
cloches = C("cloches", 20, "La Chambre des cloches", 24, 16, genre="maison", decor="lG")
toits = C("toits", 21, "Les Toits", 30, 20, genre="vallee", decor="l.")
# --- III. les cinq matières
amphi = C("amphi", 22, "L'Amphithéâtre", 30, 18, genre="maison", decor="}}")
controle = C("controle", 23, "La Salle de contrôle", 26, 16, genre="maison", decor="{{")
defense = C("defense", 24, "La Salle de défense", 28, 18, genre="maison", decor="GG")
biblio = C("bibliotheque", 25, "La Grande Bibliothèque", 30, 18, genre="maison", decor="nnn}")
reserve = C("reserve", 26, "La Réserve enchaînée", 24, 16, genre="maison", decor="nnl")
examen = C("examen", 27, "La Salle d'examen", 28, 18, genre="maison", decor="}}")
retenue = C("retenue", 28, "La Retenue", 24, 16, genre="maison", decor="}Z")
bureau = C("bureau", 29, "Le Bureau de Xavier", 24, 16, genre="maison", decor="nl")
# --- IV. le samedi
route = C("route", 30, "Le Chemin du Bourg", 28, 18, genre="foret", decor="Aa.")
bourg = C("bourg", 31, "Le Bourg de la Craie", 32, 22, genre="vallee", decor="Aa.l")
confiserie = C("confiserie", 32, "Chez Praline", 24, 16, genre="maison", decor="{{}")
marionnettes = C("marionnettes", 33, "Le Théâtre de marionnettes", 26, 16, genre="maison", decor="lr")
bois = C("bois", 34, "Le Bois défendu", 30, 20, genre="foret", decor="AAAa")
trio2 = C("cloitre", 35, "Le Cloître en ruine", 28, 20, genre="maison")
ronde = C("salle_ronde", 36, "La Salle ronde", 24, 16, genre="maison", decor="rl")
lac = C("lac", 37, "Le Lac d'encre", 30, 20, genre="vallee", decor="Aa..")
# --- V. ce qui bat
miroirs = C("miroirs", 38, "La Galerie des miroirs", 28, 18, genre="maison", decor="lG")
sous_sols = C("sous_sols", 39, "Les Sous-sols", 28, 18, genre="maison", decor="r{r")
trio3 = C("caves", 40, "Les Anciennes Caves", 28, 20, genre="maison")
racines = C("racines", 41, "La Galerie des racines", 30, 18, genre="maison", decor="***")
respire = C("salle_respire", 42, "La Salle qui respire", 30, 20, genre="maison", decor="*l")
infirmerie = C("infirmerie", 43, "L'Infirmerie", 26, 16, genre="maison", decor="WW{")
trois_h = C("trois_heures", 44, "Trois heures du matin", 28, 18, genre="maison", decor="WWr")
couloir_b = C("couloir_bat", 45, "La Galerie, la nuit", 28, 18, genre="maison")
au_bout = C("au_bout", 46, "Au bout du couloir", 26, 18, genre="maison", decor="**")
grille_s = C("grille_soir", 47, "La Grille au crépuscule", 28, 20, genre="vallee", decor="Aa.")
# --- VI. à deux
lit_vide = C("lit_vide", 48, "Le Lit vide", 28, 18, genre="maison", decor="WWr")
banc = C("banc", 49, "Le Banc à trois places", 28, 18, genre="vallee", decor="A.a")
duo = C("passage_deux", 50, "Le Passage, à deux", 28, 20, genre="maison")
delegue = C("delegue", 51, "Le Bureau du délégué", 24, 16, genre="maison", decor="nn")
preau = C("preau", 52, "Le Préau des petits", 28, 18, genre="maison", decor="rl")
refectoire_s = C("refectoire_soir", 53, "Le Réfectoire, ce soir-là", 30, 18, genre="maison", decor="}}}")
# --- VII et VIII
vingt_deux = C("vingt_deux", 54, "Le Couloir, vingt-deux heures", 28, 18, genre="maison")
galerie = C("galerie", 55, "La Galerie couverte", 28, 16, genre="maison", decor="l")
attente = C("attente", 56, "La Salle d'attente", 24, 16, genre="maison", decor="}G")
conseil = C("conseil", 57, "La Salle du Conseil", 28, 18, genre="maison", decor="GlG")
grille_f = C("grille_fermee", 58, "La Grille fermée", 26, 18, genre="vallee", decor="A.a")
croisee = C("croisee", 59, "La Croisée des chemins", 30, 18, genre="foret", decor="Aa.")
cour_p = C("cour_present", 60, "La Cour, aujourd'hui", 32, 22, genre="vallee", decor="AaA.")

relier(grille, "N", 12, hall_p, "S", 13)
relier(hall_p, "O", 8, classe_p, "E", 7)
relier(hall_p, "N", 13, aile, "S", 13)
relier(aile, "N", 13, chambre, "S", 11)
relier(chambre, "N", 11, cour_p, "S", 15)
relier(dortoir, "N", 13, escalier, "S", 12)
relier(escalier, "N", 12, hall, "S", 14)
relier(hall, "O", 8, refectoire, "E", 8)
relier(refectoire, "N", 14, cuisines, "S", 12)
relier(hall, "E", 8, portraits, "O", 7)
relier(portraits, "E", 7, classe, "O", 7)
relier(classe, "N", 12, cour, "S", 15)
relier(cour, "O", 10, serre, "E", 7)
relier(cour, "E", 10, terrain_, "O", 8)
relier(dortoir_n, "N", 13, rondes, "S", 13)
relier(rondes, "N", 13, trio1, "S", 13)
relier(trio1, "N", 13, grenier, "S", 12)
relier(grenier, "N", 12, cloches, "S", 11)
relier(cloches, "N", 11, toits, "S", 14)
relier(amphi, "O", 8, controle, "E", 7)
relier(amphi, "E", 8, defense, "O", 8)
relier(amphi, "N", 14, biblio, "S", 14)
relier(biblio, "O", 8, reserve, "E", 7)
relier(biblio, "N", 14, examen, "S", 13)
relier(examen, "N", 13, retenue, "S", 11)
relier(retenue, "N", 11, bureau, "S", 11)
relier(route, "N", 13, bourg, "S", 15)
relier(bourg, "O", 10, confiserie, "E", 7)
relier(bourg, "E", 10, marionnettes, "O", 7)
relier(bourg, "N", 15, bois, "S", 14)
relier(bois, "N", 14, trio2, "S", 13)
relier(trio2, "N", 13, ronde, "S", 11)
relier(ronde, "N", 11, lac, "S", 14)
relier(miroirs, "N", 13, sous_sols, "S", 13)
relier(sous_sols, "N", 13, trio3, "S", 13)
relier(trio3, "N", 13, racines, "S", 14)
relier(racines, "N", 14, respire, "S", 14)
relier(trois_h, "N", 13, couloir_b, "S", 13)
relier(couloir_b, "N", 13, au_bout, "S", 12)
relier(lit_vide, "N", 13, banc, "S", 13)
relier(banc, "N", 13, duo, "S", 13)
relier(duo, "N", 13, delegue, "S", 11)
relier(delegue, "N", 11, preau, "S", 13)
relier(preau, "N", 13, refectoire_s, "S", 14)
relier(vingt_deux, "N", 13, galerie, "S", 13)
relier(attente, "N", 11, conseil, "S", 13)

gate(hall_p, "N", 13, "ja_cle")
gate(chambre, "N", 11, "ja_fini")
gate(hall, "E", 8, "ja_soupe")
gate(classe, "N", 12, "ja_cours1")
gate(cour, "E", 10, "sceau_jasc")
gate(grenier, "N", 12, "ombre_jaom")
gate(cloches, "N", 11, "melodie_jam")
gate(amphi, "O", 8, "ja_histoire")
gate(amphi, "E", 8, "provoc_jactl")
gate(amphi, "N", 14, "ja_def")
gate(biblio, "N", 14, "ja_reserve")
gate(examen, "N", 13, "ja_examen")
gate(bourg, "N", 15, "ja_vu_marionnettes")
gate(ronde, "N", 11, "ja_racine")
gate(miroirs, "N", 13, "ja_miroirs")
gate(sous_sols, "N", 13, "ombre_jaom2")
gate(racines, "N", 14, "sceau_jasc2")
gate(lit_vide, "N", 13, "ja_mot")
gate(delegue, "N", 11, "ja_anniversaire")
gate(preau, "N", 13, "ja_preau")
gate(attente, "N", 11, "ja_attente")

for c in CARTES:
    c.exterieur = False
    terrain(c)
    if c.genre != "vallee":
        for y in range(c.h):
            for x in range(c.w):
                if c[x, y] == "~": c[x, y] = "#"
                elif c.genre == "maison" and c[x, y] in "=:,": c[x, y] = "m"
                elif c[x, y] == "=": c[x, y] = ":"
        if c.genre == "maison":
            c.sol_orne = "m"
            c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]


# ---------------------------------------------------------------------------
# Outils de placement
# ---------------------------------------------------------------------------
def une_fois(c, nom, avant="", apres=""):
    c.debut.append("au_chargement ja_%s_ev" % nom)
    ev("== ja_%s_ev\nsi_pas vu_ja_%s\nattendre 10\n%sdialogue ja_%s\n%sdrapeau vu_ja_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre ja_c_%s %d %d ja_coffre Soupe de la cantine" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "ja_barre_%s_ev" % tid)
    ev("== ja_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


def quelquun(c, ident, perso, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s %s %d %d %s %s %s" % (cond, ident, perso, x, y, d, genre, sc))


def cristal(c, x, y):
    c[x, y] = "S"; c.voir(x, y + 1, "cristal")


# ---------------------------------------------------------------------------
# Les rondes : une salle ouverte, des cloisons pour se cacher, et des lanternes qui regardent une fois sur deux
# ---------------------------------------------------------------------------
FIGEES = []


def veilles(c, murs, yeux):
    c.rect(0, 0, c.w - 1, c.h - 1, "#"); c.rect(2, 2, c.w - 3, c.h - 3, "m"); FIGEES.append(c.nom)
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y, _, _, _ = t; dy = 1 if y == 0 else -1
            while c[x, y] == "#": c[x, y] = "m"; y += dy
    for (x0, y0, x1, y1) in murs: c.rect(x0, y0, x1, y1, "#")
    for (x, y, per, dirs) in yeux: c[x, y] = "?"; c.l("oeil %d %d %d %s" % (x, y, per, dirs)); c.voir(x, y, "lanterne")


veilles(rondes, [(6, 4, 6, 10), (11, 7, 11, 15), (17, 2, 17, 8), (22, 6, 22, 13), (12, 11, 14, 11)], [(8, 5, 96, "B-"), (4, 8, 90, "D-"), (15, 9, 96, "H-"), (20, 11, 84, "H-B-"), (24, 5, 90, "G-"), (9, 13, 90, "G-D-")])
veilles(couloir_b, [(5, 5, 9, 5), (18, 5, 22, 5), (12, 8, 15, 8), (5, 11, 9, 11), (18, 11, 22, 11)], [(3, 3, 84, "B-"), (24, 3, 84, "B-"), (7, 8, 80, "D-G-"), (20, 8, 80, "G-D-"), (13, 5, 90, "B-"), (12, 13, 84, "G-"), (15, 12, 84, "D-")])
veilles(vingt_deux, [(7, 2, 7, 9), (12, 6, 12, 15), (17, 2, 17, 9), (21, 7, 21, 15)], [(4, 6, 90, "B-"), (9, 11, 84, "H-"), (14, 4, 90, "B-"), (19, 12, 84, "H-"), (24, 8, 90, "B-H-")])


# ---------------------------------------------------------------------------
# Les amis séparés : des pièces de 5 x 5 ; « E » Seth, « N » Angel, « R » Nox ; des dalles et des portes de trois couleurs
# ---------------------------------------------------------------------------
NC, NL = 4, 3
TRIOS = {}
ZONES = "ENR"


def resoudre(V, P, depart, but, qui):
    """Plus court chemin (qui passe où) ; None s'il n'y en a pas, ou si l'on peut se coincer."""
    deb = (depart,) * len(qui); vu = {deb: None}; f = collections.deque([deb]); arr = collections.defaultdict(list)
    while f:
        e = f.popleft()
        for i, k in enumerate(qui):
            for q, t in V[e[i]]:
                if t is None or t == k or (isinstance(t, int) and any(P.get(e[j]) == t for j in range(len(qui)) if j != i)):
                    s = e[:i] + (q,) + e[i + 1:]; arr[s].append(e)
                    if s not in vu: vu[s] = e; f.append(s)
    fin = (but,) * len(qui)
    if fin not in vu: return None
    ok = {fin}; f = [fin]
    while f:
        for q in arr[f.pop()]:
            if q not in ok: ok.add(q); f.append(q)
    if len(ok) != len(vu): return None
    sol, e = [fin], fin
    while vu[e]: e = vu[e]; sol.append(e)
    return sol[::-1], len(vu)


def trio(c, ident, qui, couleurs, graine, essais, evenement, absent=""):
    W, H = c.w, c.h; X0, Y0 = 2, 1
    centre = lambda r: (X0 + r[0] * 6 + 2, Y0 + r[1] * 6 + 2)                    # noqa: E731
    passages = {}
    for t in c.taillages:
        if t[0] == "passage":
            x, y = t[1], t[2]; passages.setdefault("N" if y == 0 else "S", []).append((x, y))
    piece = lambda cote: (min(NC - 1, max(0, (passages[cote][0][0] - X0) // 6)), 0 if cote == "N" else NL - 1)      # noqa: E731
    depart, but = piece("S"), piece("N"); mieux = None
    pieces = [(i, j) for i in range(NC) for j in range(NL)]
    aretes = [((i, j), (i + 1, j)) for i in range(NC - 1) for j in range(NL)] + [((i, j), (i, j + 1)) for i in range(NC) for j in range(NL - 1)]
    for essai in range(essais):
        r = random.Random(graine * 100000 + essai)
        E = {a: r.choice([None] + list(qui) * 2 + list(range(couleurs)) * 2) for a in aretes if r.random() < .82}
        if {k for k in E.values() if k is not None} != set(qui) | set(range(couleurs)): continue
        P = dict(zip(r.sample([p for p in pieces if p not in (depart, but)], couleurs), range(couleurs)))
        V = collections.defaultdict(list)
        for (a, b), k in E.items(): V[a].append((b, k)); V[b].append((a, k))
        if len(V) < 11: continue
        res = resoudre(V, P, depart, but, qui)
        if not res: continue
        sol, n = res
        releves = sum(next(i for i in range(len(qui)) if a[i] != b[i]) != next(i for i in range(len(qui)) if b[i] != d[i]) for a, b, d in zip(sol, sol[1:], sol[2:]))
        note = len(sol) + 2 * releves
        if mieux is None or note > mieux[0]: mieux = (note, E, P, sol, releves)
    _, E, P, sol, releves = mieux
    r = random.Random(graine); c.rect(0, 0, W - 1, H - 1, "#")
    libres = [a for a in aretes if a not in E]
    for a in libres[:2] if absent else []: E[a] = absent                         # le chemin de celui qui n'est plus là
    for p in pieces: x, y = centre(p); c.rect(x - 2, y - 2, x + 2, y + 2, "m")
    for (a, b), k in E.items():
        (x, y), t = centre(a), "m" if k is None else k if isinstance(k, str) else "();"[k]
        for q in [(x + 3, y + d) for d in (-1, 0, 1)] if b[0] > a[0] else [(x + d, y + 3) for d in (-1, 0, 1)]:
            c[q] = t
            if t in "();": c.ouvrir.append((q[0], q[1], "m"))
    for cote, l in passages.items():
        for (x, y) in l:
            dy = 1 if cote == "N" else -1
            while c[x, y] == "#": c[x, y] = "m"; y += dy
    for p in pieces:
        X, Y = centre(p)
        for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
            if p != depart and not any(abs(X + a - x) + abs(Y + b - y) < 4 for l in passages.values() for x, y in l) and r.random() < .5: c[X + a, Y + b] = r.choice("rlnG")
    for p, k in P.items(): c[centre(p)] = "123"[k]
    x, y = centre(but); sx, sy = centre(depart); FIGEES.append(c.nom)
    c.l("trio %s %d %d %d %d %d %d %s" % (ident, sx, sy + 1, x - 2, y - 2, x + 2, y + 2, evenement)); TRIOS[c.nom] = (len(sol) - 1, releves)
    # on ne quitte pas la salle par le nord sans les autres
    for (px, py) in passages["N"]: c.L[:] = [("si trio_%s " % ident) + l if l.startswith("sortie %d %d " % (px, py)) else l for l in c.L]


trio(trio1, "ja1", "ENR", 1, 51, 6000, "ja_trio1_ev")
trio(trio2, "ja2", "ENR", 2, 52, 9000, "ja_trio2_ev")
trio(trio3, "ja3", "ENR", 3, 53, 12000, "ja_trio3_ev")
trio(duo, "ja4", "ER", 2, 54, 9000, "ja_trio4_ev", absent="N")
for n, t in ((1, "ja_trio_fin_1"), (2, "ja_trio_fin_2"), (3, "ja_trio_fin_3"), (4, "ja_duo_fin")): ev("== ja_trio%d_ev\ndialogue %s\nsauvegarder" % (n, t))
for c, n in ((trio1, "trio_1"), (trio2, "trio_2"), (trio3, "trio_3"), (duo, "duo")): une_fois(c, n)

# =============================================================================
# Placements
# =============================================================================
# --- aujourd'hui
grille.entree("reveil", 13, 12, "haut"); grille.depart = (13, 12); grille.debut.append("au_chargement ja_arrivee_ev"); panneau(grille, 17, 8, "<", "ja_plaque_grille"); examiner(grille, 9, 11, "Z", "ja_retour_ev"); quelquun(grille, "el1", "P_ELEVE", 10, 7, "droite", "ja_eleve_present")
une_fois(hall_p, "hall_present"); panneau(hall_p, 10, 7, "G", "ja_porte_nord"); cristal(hall_p, 19, 11)
une_fois(classe_p, "classe_present"); panneau(classe_p, 12, 4, "Z", "ja_tableau_present"); examiner(classe_p, 12, 7, "}", "ja_tiroir_ev"); panneau(classe_p, 9, 10, "}", "ja_chaise")
une_fois(aile, "aile"); panneau(aile, 9, 7, "G", "ja_aile_porte"); aile.l("rencontre 20 11 ja_encre")
une_fois(chambre, "chambre12"); chambre.entree("carnet", 12, 9, "haut"); chambre.debut.append("si ja_carnet si_pas ja_fini au_chargement ja_reveil_ev"); examiner(chambre, 12, 6, "W", "ja_carnet_ev"); cristal(chambre, 17, 9)
cour_p.entree("montagne", 16, 7, "bas"); cour_p.debut.append("au_chargement ja_cour_present_ev"); panneau(cour_p, 16, 9, "}", "ja_banc_present"); quelquun(cour_p, "el2", "P_ELEVE", 10, 12, "droite", "ja_eleves_fin"); panneau(cour_p, 22, 8, "<", "ja_plaque_fin"); examiner(cour_p, 16, 5, "Z", "ja_porte_suivante_ev"); cristal(cour_p, 21, 14)
# --- I
dortoir.entree("reveil", 14, 9, "bas"); dortoir.depart = (14, 9); dortoir.debut.append("au_chargement ja_dortoir_ev"); panneau(dortoir, 9, 7, "{", "ja_chaussure"); panneau(dortoir, 19, 8, "W", "ja_lits"); cristal(dortoir, 8, 12)
une_fois(escalier, "escalier"); pnj(escalier, "barnabe", 11, 9, "droite", "ja_barnabe_1"); panneau(escalier, 17, 8, "<", "ja_rampe")
hall.debut.append("au_chargement ja_hall_ev"); quelquun(hall, "come", "P_COME", 15, 7, "bas", "ja_come_1"); panneau(hall, 10, 6, "Z", "ja_horloge"); panneau(hall, 21, 7, "<", "ja_hall_porte"); cristal(hall, 9, 12)
une_fois(refectoire, "refectoire"); panneau(refectoire, 9, 11, "}", "ja_table_trois"); quelquun(refectoire, "el3", "P_ELEVE", 19, 8, "gauche", "ja_eleve_soupe")
une_fois(cuisines, "cuisines"); epreuve(cuisines, "provoc", "japv", 13, 6, "{", (13, 7)); PORTES.pop(); pnj(cuisines, "louchette", 9, 7, "droite", "ja_louchette", cond="si_pas ja_soupe "); pnj(cuisines, "louchette2", 9, 7, "droite", "ja_louchette_2", cond="si ja_soupe "); panneau(cuisines, 18, 8, "{", "ja_epices"); coffre(cuisines, "cuisines", 7, 11)
une_fois(portraits, "portraits"); panneau(portraits, 10, 5, "G", "ja_portrait_1"); panneau(portraits, 18, 5, "G", "ja_portrait_2")
classe.debut.append("au_chargement ja_cours_ev"); quelquun(classe, "xavier", "P_XAVIER", 13, 5, "bas", "ja_xavier_1"); panneau(classe, 10, 4, "Z", "ja_tableau_1"); panneau(classe, 13, 9, "}", "ja_pupitre_seth")
une_fois(cour, "cour"); panneau(cour, 16, 8, "}", "ja_banc_1"); panneau(cour, 11, 13, "l", "ja_fontaine"); quelquun(cour, "el4", "P_ELEVE", 21, 13, "gauche", "ja_eleve_cour"); cristal(cour, 9, 7)
une_fois(serre, "serre"); epreuve(serre, "sceau", "jasc", 12, 6, "a", (12, 7)); pnj(serre, "terreau", 10, 6, "droite", "ja_terreau_0", cond="si_pas sceau_jasc "); pnj(serre, "terreau2", 10, 6, "droite", "ja_terreau", cond="si sceau_jasc "); pnj(serre, "barnabe2", 17, 10, "gauche", "ja_barnabe_2"); panneau(serre, 18, 6, "a", "ja_bouture"); coffre(serre, "serre", 7, 11)
une_fois(terrain_, "terrain"); quelquun(terrain_, "xavier2", "P_XAVIER", 14, 5, "bas", "ja_xavier_duel"); terrain_.l("rencontre 9 11 ja_lecon", "si_pas ja_duel rencontre 14 8 ja_duel ja_apres_duel"); terrain_.voir(14, 9, "duel")
# --- II
dortoir_n.entree("nuit", 14, 9, "haut"); dortoir_n.depart = (14, 9); une_fois(dortoir_n, "nuit"); panneau(dortoir_n, 9, 7, "W", "ja_dormeurs"); panneau(dortoir_n, 20, 11, "W", "ja_come_dort"); cristal(dortoir_n, 8, 12)
une_fois(rondes, "rondes"); panneau(rondes, 25, 14, "<", "ja_reglement_nuit")
une_fois(grenier, "grenier"); epreuve(grenier, "ombre", "jaom", 13, 6, "v", (13, 7)); panneau(grenier, 9, 8, "{", "ja_robe"); coffre(grenier, "grenier", 18, 11); grenier.l("rencontre 18 7 ja_lecon")
une_fois(cloches, "cloches"); examiner(cloches, 12, 6, "Z", "ja_melodie_ev"); panneau(cloches, 7, 8, "r", "ja_graffiti"); cristal(cloches, 17, 9)
toits.debut.append("au_chargement ja_toits_ev"); panneau(toits, 9, 9, "l", "ja_cheminee"); examiner(toits, 22, 8, "<", "ja_loin_ev"); examiner(toits, 15, 5, "Z", "ja_descendre_ev")
# --- III
amphi.entree("matin", 15, 14, "haut"); amphi.depart = (15, 14); amphi.debut.append("au_chargement ja_amphi_ev"); quelquun(amphi, "xavier3", "P_XAVIER", 15, 5, "bas", "ja_q4_fin"); panneau(amphi, 20, 11, "}", "ja_banc_amphi"); cristal(amphi, 9, 12)
une_fois(controle, "controle"); epreuve(controle, "provoc", "jactl", 13, 6, "{", (13, 7)); panneau(controle, 8, 8, "{", "ja_nox_bocal"); panneau(controle, 18, 9, "{", "ja_bocal")
une_fois(defense, "defense"); defense.l("rencontre 9 12 ja_lecon", "si_pas ja_def rencontre 14 8 ja_armures ja_apres_def"); defense.voir(14, 9, "armures"); panneau(defense, 20, 7, "G", "ja_ratelier"); coffre(defense, "defense", 21, 12)
une_fois(biblio, "biblio"); pnj(biblio, "chut", 12, 7, "bas", "ja_chut"); panneau(biblio, 20, 7, "n", "ja_biblio_livre"); cristal(biblio, 21, 12); biblio.l("rencontre 9 12 ja_encre")
une_fois(reserve, "reserve"); examiner(reserve, 11, 6, "n", "ja_livre_ev"); panneau(reserve, 7, 8, "n", "ja_livre_ronfle"); quelquun(reserve, "come2", "P_COME", 17, 8, "gauche", "ja_reserve_come", cond="si ja_reserve ")
une_fois(examen, "examen"); examen.l("si_pas ja_examen rencontre 14 8 ja_copie ja_apres_copie"); examen.voir(14, 9, "copie"); panneau(examen, 20, 7, "<", "ja_affiche_examen"); cristal(examen, 8, 12)
une_fois(retenue, "retenue"); panneau(retenue, 11, 8, "}", "ja_lignes")
bureau.debut.append("au_chargement ja_bureau_ev"); quelquun(bureau, "xavier4", "P_XAVIER", 12, 5, "bas", "ja_samedi_ev", genre="evenement"); panneau(bureau, 7, 7, "n", "ja_etagere_xavier")
# --- IV
route.entree("ecole", 14, 14, "haut"); route.depart = (14, 14); une_fois(route, "route"); panneau(route, 17, 8, "<", "ja_borne"); route.l("rencontre 9 9 ja_encres")
une_fois(bourg, "bourg")
for (x, y) in [(8, 6), (12, 5), (20, 5), (24, 7), (7, 15), (12, 16), (21, 16), (25, 14)]:
    if bourg[x, y] in ",.:": bourg[x, y] = "I"; bourg.voir(x, y + 1, "maison")
quelquun(bourg, "el5", "P_ELEVE", 20, 10, "gauche", "ja_eleve_bourg"); cristal(bourg, 11, 12)
une_fois(confiserie, "confiserie"); pnj(confiserie, "praline", 12, 6, "bas", "ja_praline"); panneau(confiserie, 16, 7, "{", "ja_bonbons"); coffre(confiserie, "confiserie", 7, 10)
marionnettes.debut.append("au_chargement ja_marionnettes_ev"); pnj(marionnettes, "ficelin", 13, 5, "bas", "ja_ficelin"); panneau(marionnettes, 18, 7, "r", "ja_marionnette_objet"); pnj(marionnettes, "barnabe3", 10, 9, "haut", "ja_barnabe_2")
une_fois(bois, "bois"); panneau(bois, 17, 9, "<", "ja_panneau_bois"); bois.l("rencontre 9 9 ja_encres", "rencontre 21 13 ja_encre"); coffre(bois, "bois", 22, 7)
une_fois(ronde, "ronde"); examiner(ronde, 12, 7, "*", "ja_racine_ev"); cristal(ronde, 7, 9)
une_fois(lac, "lac"); examiner(lac, 15, 6, "Z", "ja_bord_lac_ev"); panneau(lac, 21, 9, "r", "ja_lac_barque")
# --- V
miroirs.entree("nuit", 14, 14, "haut"); miroirs.depart = (14, 14); miroirs.debut.append("au_chargement ja_miroirs_ev"); panneau(miroirs, 9, 7, "G", "ja_miroir_objet"); panneau(miroirs, 19, 7, "{", "ja_miroir_voile"); cristal(miroirs, 8, 12)
une_fois(sous_sols, "sous_sols"); epreuve(sous_sols, "ombre", "jaom2", 14, 6, "v", (14, 7)); panneau(sous_sols, 9, 8, "{", "ja_trophee"); sous_sols.l("rencontre 20 11 ja_armures"); coffre(sous_sols, "sous_sols", 8, 12)
une_fois(racines, "racines"); epreuve(racines, "sceau", "jasc2", 15, 6, "*", (15, 7)); racines.l("rencontre 9 11 ja_racines", "rencontre 21 10 ja_racines_3"); panneau(racines, 20, 6, "*", "ja_mur_racines"); cristal(racines, 11, 7)
une_fois(respire, "respire"); respire.l("si_pas ja_statue rencontre 15 8 ja_statue ja_apres_statue"); respire.voir(15, 9, "boss")
infirmerie.entree("matin", 13, 10, "haut"); infirmerie.depart = (13, 10); une_fois(infirmerie, "infirmerie"); pnj(infirmerie, "compresse", 9, 7, "droite", "ja_compresse"); examiner(infirmerie, 13, 7, "W", "ja_inf_ev"); panneau(infirmerie, 18, 7, "{", "ja_potions"); cristal(infirmerie, 8, 10)
trois_h.entree("nuit", 14, 9, "bas"); trois_h.depart = (14, 9); trois_h.debut.append("au_chargement ja_trois_heures_ev"); panneau(trois_h, 18, 8, "W", "ja_seth_dort"); panneau(trois_h, 10, 8, "W", "ja_nox_dort"); panneau(trois_h, 14, 7, "W", "ja_cartes")
une_fois(couloir_b, "couloir_bat"); panneau(couloir_b, 3, 14, "G", "ja_portrait_nuit")
une_fois(au_bout, "au_bout"); examiner(au_bout, 13, 6, "*", "ja_vitae_ev")
grille_s.entree("soir", 14, 16, "haut"); grille_s.depart = (14, 16); grille_s.debut.append("au_chargement ja_grille_soir_ev"); examiner(grille_s, 9, 9, "}", "ja_banc_soir_ev"); examiner(grille_s, 19, 10, "l", "ja_fenetre_ev"); examiner(grille_s, 14, 4, "Z", "ja_partir_ev")
# --- VI
lit_vide.entree("matin", 14, 11, "haut"); lit_vide.depart = (14, 11); une_fois(lit_vide, "lit_vide"); examiner(lit_vide, 14, 7, "W", "ja_mot_ev"); cristal(lit_vide, 8, 12)
une_fois(banc, "banc"); quelquun(banc, "xavier5", "P_XAVIER", 13, 8, "bas", "ja_xavier_banc"); panneau(banc, 14, 8, "}", "ja_lettres_banc")
delegue.debut.append("au_chargement ja_delegue_ev"); quelquun(delegue, "come3", "P_COME", 12, 6, "bas", "ja_come_2"); panneau(delegue, 8, 8, "}", "ja_assiettes"); panneau(delegue, 16, 7, "l", "ja_lampe_delegue"); cristal(delegue, 7, 10)
une_fois(preau, "preau"); preau.l("si_pas ja_preau rencontre 14 8 ja_armure ja_apres_armure"); preau.voir(14, 9, "armures"); pnj(preau, "barnabe4", 14, 5, "bas", "ja_barnabe_3"); panneau(preau, 20, 10, ".", "ja_marelle")
refectoire_s.debut.append("au_chargement ja_non_ev")
for (k, x, y, d) in ((1, 9, 7, "droite"), (2, 20, 7, "gauche"), (3, 8, 11, "droite"), (4, 21, 11, "gauche")): quelquun(refectoire_s, "muet%d" % k, "P_ELEVE", x, y, d, "ja_eleve_soupe")
quelquun(refectoire_s, "barnabe5", "P_ENFANT", 15, 6, "bas", "ja_barnabe_3"); quelquun(refectoire_s, "come4", "P_COME", 11, 9, "haut", "ja_come_2")
# --- VII, VIII
vingt_deux.entree("nuit", 14, 15, "haut"); vingt_deux.depart = (14, 15); vingt_deux.debut.append("au_chargement ja_vingt_deux_ev"); panneau(vingt_deux, 24, 14, "l", "ja_couloir_22"); panneau(vingt_deux, 3, 14, "W", "ja_lit_nox")
galerie.debut.append("au_chargement ja_galerie_ev")
attente.entree("conseil", 12, 11, "haut"); attente.depart = (12, 11); attente.debut.append("au_chargement ja_attente_ev"); pnj(attente, "barnabe6", 9, 7, "droite", "ja_barnabe_ev", genre="evenement"); quelquun(attente, "el6", "P_ELEVE", 16, 8, "gauche", "ja_eleve_attente"); panneau(attente, 13, 7, "}", "ja_lampe_objet"); cristal(attente, 7, 10)
une_fois(conseil, "conseil"); examiner(conseil, 14, 8, "Z", "ja_silence_ev"); quelquun(conseil, "aubepin", "P_ANCIENNE", 14, 4, "bas", "ja_fauteuil"); quelquun(conseil, "xavier6", "P_XAVIER", 17, 4, "bas", "ja_fauteuil"); quelquun(conseil, "nox", "P_NOX_ELEVE", 11, 7, "droite", "ja_conseil_avant")
grille_f.entree("dehors", 13, 8, "bas"); grille_f.depart = (13, 8); grille_f.debut.append("au_chargement ja_grille_fermee_ev"); quelquun(grille_f, "xavier7", "P_XAVIER", 11, 7, "droite", "ja_xavier_adieu_2"); panneau(grille_f, 16, 6, "}", "ja_banc_fleurs"); examiner(grille_f, 13, 13, "Z", "ja_exclus_ev")
croisee.entree("ecole", 15, 14, "haut"); croisee.depart = (15, 14); une_fois(croisee, "croisee"); panneau(croisee, 11, 9, "<", "ja_borne_croisee"); examiner(croisee, 15, 7, "Z", "ja_choix_route_ev")

# =============================================================================
# Événements
# =============================================================================
ev("== ja_arrivee_ev\nsi_pas ja_arrivee_vue\nattendre 20\ndialogue ja_arrivee\ndrapeau ja_arrivee_vue\nsauvegarder")
ev("== ja_retour_ev\ndialogue ja_retour\nchoix jaret 1 Remonter|Rester\narreter_si_pas choix_jaret\nflash\naller sng_chemin_reveil ecole")
ev("== ja_tiroir_ev\ndialogue_selon ja_cle ja_tiroir_deja ja_tiroir\narreter_si ja_cle\ndrapeau ja_cle\nobjet Clé de l'aile Nord\nsauvegarder")
ev("""== ja_carnet_ev
dialogue_selon ja_carnet ja_lit_come_deja ja_lit_come
arreter_si ja_carnet
dialogue ja_ouvrir
choix jaouv 1 Ouvrir le carnet|Attendre
dialogue_selon choix_jaouv ja_ouvrir_oui ja_ouvrir_attendre
arreter_si_pas choix_jaouv
sauvegarder
cinematique jad_carnet
dialogue ja_carnet_cine
fin_cinematique
drapeau ja_carnet
jadis_entrer
flash
aller jad_dortoir reveil""")
ev("== ja_dortoir_ev\nsi_pas vu_ja_dortoir\nattendre 10\ncinematique jad_vue\ndialogue ja_vue_cine\nfin_cinematique\ndialogue ja_dortoir\ndrapeau vu_ja_dortoir\nsauvegarder")
ev("== ja_hall_ev\nsi_pas vu_ja_hall\nattendre 10\ndialogue ja_hall\ndialogue ja_come_1\ndrapeau vu_ja_hall\nsauvegarder")
ev("""== ja_japv_ev
flash
secousse 20
cinematique jad_soupe
dialogue ja_soupe_cine
fin_cinematique
secousse 40
drapeau ja_soupe
dialogue ja_soupe_apres
sauvegarder""")
ev("""== ja_cours_ev
si_pas ja_cours1
attendre 20
dialogue ja_cours
dialogue ja_q1
choix jaq1 2 Ils se ferment|Ils brillent|Ils deviennent noirs
dialogue_selon choix_jaq1 ja_q1_oui ja_q1_non
dialogue ja_q2
choix jaq2 3 De l'argent|Du sommeil|On ne le sait jamais
dialogue_selon choix_jaq2 ja_q2_oui ja_q2_non
dialogue ja_q3
choix jaq3 1 Je sors|J'obéis|J'appelle le professeur
dialogue_selon choix_jaq3 ja_q3_oui ja_q3_non
dialogue ja_cours_fin
drapeau ja_cours1
@@CLASSE@@sauvegarder""")
ev("== ja_apres_duel\ndrapeau ja_duel\ndialogue ja_duel_fini\nsauvegarder\nflash\naller jad_dortoir_nuit nuit")
ev("== ja_melodie_ev\ndialogue_selon melodie_jam ja_melodie_deja ja_melodie_avant\narreter_si melodie_jam\nmelodie jam 5316\ndialogue_selon melodie_jam ja_melodie_ok ja_melodie_rate\narreter_si_pas melodie_jam\nflash\n@@CLOCHES@@sauvegarder")
ev("== ja_toits_ev\nsi_pas vu_ja_toits\nattendre 10\ndialogue ja_toits\ncinematique jad_serment\ndialogue ja_serment_cine\nfin_cinematique\ndialogue ja_serment_fin\ndrapeau vu_ja_toits\nsauvegarder")
ev("== ja_loin_ev\ndialogue_selon ja_loin ja_loin_deja ja_loin_avant\narreter_si ja_loin\ndrapeau ja_loin\ncinematique jad_loin\ndialogue ja_loin_cine\nfin_cinematique\nsauvegarder")
ev("== ja_descendre_ev\nchoix jadesc 1 Attendre le matin|Rester encore\narreter_si_pas choix_jadesc\ndialogue ja_descendre\nsauvegarder\nflash\naller jad_amphi matin")
ev("""== ja_amphi_ev
si_pas ja_histoire
attendre 10
dialogue ja_amphi
dialogue ja_xavier_histoire
dialogue ja_q4
choix jaq4 3 Il est très vieux|Il est très grand|On n'y croit plus
dialogue_selon choix_jaq4 ja_q4_oui ja_q4_non
dialogue ja_q4_fin
drapeau ja_histoire
@@AMPHI@@sauvegarder""")
ev("== ja_apres_def\ndrapeau ja_def\ndialogue ja_def_fini\nsauvegarder")
ev("== ja_livre_ev\ndialogue_selon ja_reserve ja_livre_vitae_deja ja_livre_vitae\narreter_si ja_reserve\nattendre 10\ndialogue ja_reserve_come\ndrapeau ja_reserve\nsauvegarder")
ev("== ja_apres_copie\ndrapeau ja_examen\n@@EXAMEN@@dialogue ja_copie_vaincue\nsauvegarder")
ev("== ja_bureau_ev\nsi_pas vu_ja_bureau\nattendre 10\ndialogue ja_bureau\ndialogue ja_xavier_angel\ndrapeau vu_ja_bureau\nsauvegarder")
ev("== ja_samedi_ev\ndialogue ja_xavier_bureau\nchoix jasam 1 Aller au Bourg|Pas encore\narreter_si_pas choix_jasam\nsauvegarder\nflash\naller jad_route ecole")
ev("== ja_marionnettes_ev\nsi_pas ja_vu_marionnettes\nattendre 10\ndialogue ja_marionnettes\nsecousse 10\ndialogue ja_marionnettes_2\ndrapeau ja_vu_marionnettes\nsauvegarder")
ev("== ja_racine_ev\ndialogue_selon ja_racine ja_racine_deja ja_racine_scene\narreter_si ja_racine\nflash\ndrapeau ja_racine\n@@RONDE@@sauvegarder")
ev("""== ja_bord_lac_ev
dialogue ja_lac_scene
attendre 20
dialogue ja_lac_angel
choix jalac 1 Rentrer|Rester encore un peu
arreter_si_pas choix_jalac
sauvegarder
flash
aller jad_miroirs nuit""")
ev("== ja_miroirs_ev\nsi_pas ja_miroirs\nattendre 20\ndialogue ja_miroirs\ncinematique jad_miroir\ndialogue ja_miroir_cine\nfin_cinematique\nflash\ndialogue ja_miroirs_2\ndrapeau ja_miroirs\n@@MIROIRS@@sauvegarder")
ev("== ja_apres_statue\ndrapeau ja_statue\nsecousse 40\ndialogue ja_statue_vaincue\nsauvegarder\nflash\naller jad_infirmerie matin")
ev("== ja_inf_ev\ndialogue ja_inf_scene\nsauvegarder\nflash\naller jad_trois_heures nuit")
ev("== ja_trois_heures_ev\nsi_pas vu_ja_trois_heures\nchef P_ANGEL_ELEVE\ngroupe_vider\nattendre 20\ndialogue ja_trois_heures\ndrapeau vu_ja_trois_heures\nsauvegarder")
ev("""== ja_vitae_ev
secousse 20
cinematique jad_vitae
dialogue ja_vitae_cine
fin_cinematique
dialogue ja_vitae_1
choix javit 1 Non.|Qui êtes-vous ?
dialogue_selon choix_javit ja_vitae_non ja_vitae_qui
dialogue ja_vitae_amis
dialogue ja_vitae_2
flash
dialogue ja_vitae_3
drapeau ja_vitae
sauvegarder
flash
aller jad_grille_soir soir""")
ev("== ja_grille_soir_ev\nsi_pas vu_ja_grille_soir\nattendre 20\ndialogue ja_grille_soir\ndrapeau vu_ja_grille_soir\nsauvegarder")
ev("== ja_banc_soir_ev\ndialogue ja_banc_soir\narreter_si ja_mot_ecrit\ndialogue ja_mot_ecrire\ndrapeau ja_mot_ecrit")
ev("== ja_fenetre_ev\ndialogue ja_xavier_fenetre")
ev("""== ja_partir_ev
dialogue_selon ja_mot_ecrit ja_partir_oui ja_partir_pas
arreter_si_pas ja_mot_ecrit
choix japart 1 Partir|Pas encore
arreter_si_pas choix_japart
cinematique jad_depart
dialogue ja_depart_cine
fin_cinematique
chef P_SETH_ELEVE
groupe_vider
groupe_ajouter P_NOX_ELEVE
sauvegarder
flash
aller jad_lit_vide matin""")
ev("== ja_mot_ev\ndialogue_selon ja_mot ja_mot_deja ja_mot_lu\narreter_si ja_mot\ndrapeau ja_mot\n@@LIT@@sauvegarder")
ev("== ja_delegue_ev\nsi_pas ja_anniversaire\nattendre 10\ndialogue ja_delegue\nflash\ndialogue ja_anniversaire\ndrapeau ja_anniversaire\n@@DELEGUE@@sauvegarder")
ev("== ja_apres_armure\ndrapeau ja_preau\n@@PREAU@@dialogue ja_armure_finie\nsauvegarder")
ev("""== ja_non_ev
si_pas ja_non
attendre 20
dialogue ja_non_avant
cinematique jad_non
dialogue ja_non_cine
fin_cinematique
dialogue ja_non_apres
drapeau ja_non
sauvegarder
flash
aller jad_vingt_deux nuit""")
ev("== ja_vingt_deux_ev\nsi_pas vu_ja_vingt_deux\ngroupe_vider\nattendre 20\ndialogue ja_vingt_deux\ndrapeau vu_ja_vingt_deux\nsauvegarder")
ev("""== ja_galerie_ev
si_pas ja_galerie
attendre 10
cinematique jad_lampe
dialogue ja_galerie_cine
fin_cinematique
attendre 40
dialogue ja_galerie_apres
attendre 60
dialogue ja_galerie_seth
drapeau ja_galerie
drapeau ja_plus_de_rondes
sauvegarder
flash
aller jad_attente conseil""")
ev("== ja_attente_ev\nsi_pas vu_ja_attente\nattendre 20\ndialogue ja_attente\ndrapeau vu_ja_attente")
ev("== ja_barnabe_ev\ndialogue ja_barnabe_4\narreter_si ja_attente\ndrapeau ja_attente\n@@ATTENTE@@sauvegarder")
ev("""== ja_silence_ev
dialogue ja_conseil_avant
temoignage silence 2 1
arreter_si_pas temoin_silence
dialogue ja_silence
attendre 30
dialogue ja_defense_avant
choix japl 1 C'est mon ami|Il n'a plus personne
dialogue_selon choix_japl ja_plaide_1 ja_plaide_2
dialogue ja_plaide_3
attendre 20
dialogue ja_verdict
drapeau ja_verdict
sauvegarder
flash
aller jad_grille_fermee dehors""")
ev("== ja_grille_fermee_ev\nsi_pas vu_ja_grille_fermee\ngroupe_ajouter P_NOX_ELEVE\nattendre 20\ndialogue ja_grille_fermee\ndialogue ja_xavier_adieu\ndrapeau vu_ja_grille_fermee\nsauvegarder")
ev("== ja_exclus_ev\nchoix jaex 1 Partir|Pas encore\narreter_si_pas choix_jaex\ncinematique jad_exclus\ndialogue ja_exclus_cine\nfin_cinematique\nsauvegarder\naller jad_croisee ecole")
ev("== ja_choix_route_ev\ngroupe_vider\ndialogue ja_choix_route\nflash\nattendre 40\njadis_sortir\naller jad_chambre_12 carnet")
ev("""== ja_reveil_ev
attendre 30
dialogue ja_reveil
dialogue ja_reveil_angel
dialogue ja_reveil_elior
dialogue ja_preuve
drapeau ja_fini
@@CHAMBRE@@objet Carnet de Côme
sauvegarder""")
ev("== ja_cour_present_ev\nsi_pas vu_ja_cour_present\nattendre 10\ndialogue ja_cour_present\ncinematique jad_fin\ndialogue ja_fin_cine\nfin_cinematique\ndialogue ja_fin_apres\ndrapeau vu_ja_cour_present\nsauvegarder")
ev("== ja_porte_suivante_ev\ndialogue ja_porte_suivante\nchoix jamt 1 On y va|Pas encore\narreter_si_pas choix_jamt\nsauvegarder\nflash\naller mtl_pied ecole")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@CLASSE@@": ouvre(classe, "ja_cours1"), "@@CLOCHES@@": ouvre(cloches, "melodie_jam"), "@@AMPHI@@": ouvre(amphi, "ja_histoire"), "@@EXAMEN@@": ouvre(examen, "ja_examen"), "@@RONDE@@": ouvre(ronde, "ja_racine"), "@@MIROIRS@@": ouvre(miroirs, "ja_miroirs"),
         "@@LIT@@": ouvre(lit_vide, "ja_mot"), "@@DELEGUE@@": ouvre(delegue, "ja_anniversaire"), "@@PREAU@@": ouvre(preau, "ja_preau"), "@@ATTENTE@@": ouvre(attente, "ja_attente"), "@@CHAMBRE@@": ouvre(chambre, "ja_fini")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(54, "Chapitre 5, l'École de Magie, autrefois", M["outil"])
    print("jad :", n, "cartes ;", " ; ".join("%s : %d pas, %d relais" % (k, a, b) for k, (a, b) in TRIOS.items()))

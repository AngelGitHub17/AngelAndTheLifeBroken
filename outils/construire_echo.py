#!/usr/bin/env python3
"""Chapitre 4 — MONDE 6 : le Vallon des Échos (cartes/echo_*.txt), 30 cartes.

Validé par DidiKaria : le monde, sa place dans le chapitre, « chaque son fait bouger quelque chose », rejouer des mélodies courtes.
PROPOSITION (le reste) : le village de Sourdine, ses habitants, Écho, les quatre grandes cornes, les combats et toutes les paroles.

Nouveau : des pierres qui sonnent et font monter ou descendre les colonnes de leur couleur (« colonnes »),
et des mélodies à rejouer au stylet (« melodie », source/melodie.c).
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "echo_", "titre": "Chapitre 4 — Monde 6", "lieu": "Vallon des Échos",
     "outil": "construire_echo.py", "ambiance": "petales"}
CARTES, PORTES, CORNES = [], [], {}


def C(court, num, titre, w=26, h=18, iles=None, decor="aaar.", genre="vallee"):
    """genre : « vallee » (le vide autour), « orgues » (murs de pierre), « maison » (dallage)."""
    c = Carte(M, court, num, titre, titre, w, h, "echo", fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond, c.genre, c.choix_decor = False, [], genre, decor
    if genre == "maison": c.ambiance = "poussiere"
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = [{"E": (c.w - 1 - p, pos + k), "O": (p, pos + k), "N": (pos + k, p), "S": (pos + k, c.h - 1 - p)}[cote] for k in range(larg) for p in (1, 2)]
    c.ponts_cond.append((cases, drapeau, ":" if c.genre == "orgues" else "m" if c.genre == "maison" else "=", False))


def epreuve(c, genre, ident, x, y, tuile, devant, enleve=False):
    d = "%s_%s" % (genre, ident)
    c[x, y] = tuile
    c.l("%s %s %d %d ec_%s_ev ec_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("ec_%s_ev" % ident, d, c, "ec_%s_ok" % ident))


porte = C("porte", 1, "Le Balcon du vallon", 26, 18)
village = C("village", 2, "Sourdine", 32, 24, decor="aar.")
mairie = C("mairie", 3, "La Maison du maire", 24, 16, genre="maison", decor="}Gl")
auberge = C("auberge", 4, "Auberge « Au Mot de trop »", 26, 16, genre="maison", decor="lWG")
luthier = C("luthier", 5, "L'Atelier du luthier", 24, 16, genre="maison", decor="Wn}")
pre = C("pre_clochettes", 6, "Le Pré aux clochettes", 28, 20, decor="a..z")
chemin = C("grand_chemin", 7, "Le Chemin des crêtes", 30, 22)
corne1 = C("corne_est", 8, "La Corne de l'Est", 28, 20, genre="maison")
orgues = C("grandes_orgues", 9, "Les Grandes Orgues", 28, 20, genre="orgues", decor="AAAr")
pont = C("pont_chantant", 10, "Le Pont qui chante", 30, 18, [(7, 9, 5, 6, True), (22, 9, 5, 6, True)], decor="r.")
tuyaux = C("quatre_tuyaux", 11, "Les Quatre Tuyaux", 26, 18, genre="orgues", decor="AAr")
corne2 = C("corne_sud", 12, "La Corne du Sud", 28, 20, genre="maison")
foret = C("foret_flutes", 13, "Le Bois des flûtes", 30, 22, genre="orgues", decor="AAaaa.")
clairiere = C("clairiere_diapasons", 14, "La Clairière des diapasons", 26, 18, genre="orgues", decor="nna.")
lac = C("lac_tambour", 15, "Le Lac tambour", 28, 20, decor="Wra.")
corne3 = C("corne_ouest", 16, "La Corne de l'Ouest", 28, 20, genre="maison")
defile = C("defile", 17, "Le Défilé des murmures", 28, 20, genre="orgues", decor="ArA")
grotte = C("grotte", 18, "La Grotte aux gouttes", 26, 18, genre="orgues", decor="rrA")
amphi = C("amphitheatre", 19, "L'Amphithéâtre", 28, 20, genre="maison", decor="GGl")
terrasse = C("terrasse_vents", 20, "La Terrasse des vents", 30, 20, decor="ra.")
escalier = C("escalier_gammes", 21, "L'Escalier des gammes", 26, 24, decor="GGr.")
corne4 = C("corne_nord", 22, "La Corne du Nord", 28, 20, genre="maison")
jardin = C("jardin_silence", 23, "Le Jardin du silence", 26, 18, decor="aa..")
tour = C("tour_veilleur", 24, "La Tour du veilleur", 24, 16, genre="maison", decor="lG{")
conque = C("conque", 25, "La Grande Conque", 28, 20, genre="maison", decor="GGl")
coeur = C("coeur_conque", 26, "Le Cœur de la Conque", 30, 22, genre="maison", decor="GAA")
aube = C("premier_matin", 27, "Le Premier Matin", 26, 18, decor="a..")
fete = C("village_chante", 28, "Carillon", 32, 24, decor="aa.")
belvedere = C("belvedere", 29, "Le Balcon du départ", 26, 18, decor="a..")
suite = C("porte_roses", 30, "Le Sentier des épines", 24, 16, decor="aaa")
LES_CORNES = (corne1, corne2, corne3, corne4)

relier(porte, "N", 12, village, "S", 15)
relier(village, "O", 11, mairie, "E", 7)
relier(village, "E", 11, auberge, "O", 7)
relier(auberge, "N", 12, luthier, "S", 11)
relier(village, "N", 15, chemin, "S", 14)
relier(chemin, "O", 10, pre, "E", 9)
relier(chemin, "E", 10, orgues, "O", 9)
relier(orgues, "E", 9, corne1, "O", 9)
relier(orgues, "N", 13, pont, "S", 7)
relier(pont, "N", 21, tuyaux, "S", 12)
relier(tuyaux, "N", 12, corne2, "S", 13)
relier(chemin, "N", 14, foret, "S", 14)
relier(foret, "O", 10, clairiere, "E", 8)
relier(foret, "E", 10, lac, "O", 9)
relier(lac, "N", 13, corne3, "S", 13)
relier(foret, "N", 14, defile, "S", 13)
relier(defile, "E", 9, grotte, "O", 8)
relier(defile, "N", 13, amphi, "S", 13)
relier(amphi, "N", 13, terrasse, "S", 14)
relier(terrasse, "O", 9, jardin, "E", 8)
relier(terrasse, "E", 9, tour, "O", 7)
relier(terrasse, "N", 14, escalier, "S", 12)
relier(escalier, "N", 12, corne4, "S", 13)
relier(corne4, "N", 13, conque, "S", 13)

gate(village, "N", 15, "ec_chaussons")
gate(tuyaux, "N", 12, "choix_ecgrave")
gate(chemin, "N", 14, "ec_deux")
gate(lac, "N", 13, "source_ecsrc")
gate(foret, "N", 14, "ec_corne_3")
gate(defile, "N", 13, "brasero_ecfeu")
gate(amphi, "N", 13, "ec_metronome_vaincu")
gate(terrasse, "N", 14, "egide_ecegi")
gate(corne4, "N", 13, "ec_corne_4")

for c in CARTES:
    c.exterieur = False
    if c in LES_CORNES: c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]; continue
    terrain(c)
    if c.genre != "vallee":
        portes = {(x, y) for cases in c.ponts_resolus.values() for (x, y, _) in cases}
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
    c.debut.append("au_chargement ec_%s_ev" % nom)
    ev("== ec_%s_ev\nsi_pas vu_ec_%s\nattendre 10\n%sdialogue ec_%s\n%sdrapeau vu_ec_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre ec_c_%s %d %d ec_coffre Caramel silencieux" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


# ---------------------------------------------------------------------------
# Les salles des cornes : des pièces, des colonnes de trois couleurs, des pierres qui sonnent
# ---------------------------------------------------------------------------
NC, NL = 4, 3
NOMS_G = ("rouge", "jaune", "bleue")


def corne(c, n, nb_g, nb_p, notes, graine):
    W, H = c.w, c.h; X0, Y0 = 2, 1                                              # pièces de 5 x 5, murs d'une case
    centre = lambda r: (X0 + r[0] * 6 + 2, Y0 + r[1] * 6 + 2)                    # noqa: E731
    passages = {}
    for t in c.taillages:
        if t[0] == "passage":
            x, y = t[1], t[2]; cote = "N" if y == 0 else "S" if y == H - 1 else "O" if x == 0 else "E"
            passages.setdefault(cote, []).append((x, y))
    def piece(cote):
        x, y = passages[cote][0]
        return (min(NC - 1, max(0, (x - X0) // 6)), 0) if cote == "N" else (min(NC - 1, max(0, (x - X0) // 6)), NL - 1) if cote == "S" else (0 if cote == "O" else NC - 1, min(NL - 1, max(0, (y - Y0) // 6)))
    depart = piece("O" if "O" in passages else "S"); mieux = None
    pieces = [(i, j) for i in range(NC) for j in range(NL)]
    for essai in range(6000):
        r = random.Random(graine * 100000 + essai)
        buts = [p for p in pieces if abs(p[0] - depart[0]) + abs(p[1] - depart[1]) >= 3]
        but = piece("N") if "N" in passages else r.choice(buts)
        aretes = [((i, j), (i + 1, j)) for i in range(NC - 1) for j in range(NL)] + [((i, j), (i, j + 1)) for i in range(NC) for j in range(NL - 1)]
        r.shuffle(aretes); rep = {p: p for p in pieces}
        def racine(p):
            while rep[p] != p: p = rep[p]
            return p
        E = {}
        for a, b in aretes:
            A, B = racine(a), racine(b)
            if A != B: rep[A] = B
            elif r.random() < .55: continue
            E[a, b] = None if r.random() < .24 else (r.randrange(nb_g), r.random() < .62)      # (couleur, levée au départ)
        P = {}
        for p in r.sample([p for p in pieces if p != but], nb_p): P[p] = r.randrange(nb_g)
        if len(set(P.values())) < nb_g: continue
        V = collections.defaultdict(list)
        for (a, b), k in E.items(): V[a].append((b, k)); V[b].append((a, k))
        deb = (depart, 0); vu = {deb: None}; f = collections.deque([deb]); arr = collections.defaultdict(list); fin = None
        while f:
            e = f.popleft(); p, et = e
            if p == but and fin is None: fin = e
            S = [((p, et ^ 1 << P[p]), "sonner")] if p in P else []
            S += [((b, et), "marcher") for b, k in V[p] if k is None or (et >> k[0] & 1) == k[1]]
            for s, g in S:
                arr[s].append(e)
                if s not in vu: vu[s] = (e, g); f.append(s)
        if fin is None: continue
        ok = {e for e in vu if e[0] == but}; f = list(ok)
        while f:
            for q in arr[f.pop()]:
                if q in vu and q not in ok: ok.add(q); f.append(q)
        if len(ok) != len(vu): continue                                          # jamais coincé
        sol, e = [], fin
        while vu[e]:
            if vu[e][1] == "sonner": sol.append(e[0])
            e = vu[e][0]
        sol = sol[::-1]; suite = [P[p] for p in sol]
        note = 4 * len(sol) + 2 * len(set(sol)) + 2 * len(set(suite)) - (3 * (len(sol) - 7) if len(sol) > 7 else 0) + .2 * len(E)
        if mieux is None or note > mieux[0]: mieux = (note, but, E, P, sol)
    _, but, E, P, sol = mieux
    r = random.Random(graine)
    c.rect(0, 0, W - 1, H - 1, "#")
    for p in pieces:
        x, y = centre(p); c.rect(x - 2, y - 2, x + 2, y + 2, "m")
    for (a, b), k in E.items():
        (x, y), t = centre(a), "m" if k is None else ("();" if k[1] else "+CP")[k[0]]
        cases = [(x + 3, y + d) for d in (-1, 0, 1)] if b[0] > a[0] else [(x + d, y + 3) for d in (-1, 0, 1)]
        for q in cases: c[q] = t
    for p, g in P.items():
        x, y = centre(p); c[x, y] = "_$*"[g]; c.voir(x, y, "pierre")
    for cote, l in passages.items():                                             # le passage rejoint sa pièce
        X, Y = centre(piece(cote))
        for (x, y) in l:
            dx, dy = {"N": (0, 1), "S": (0, -1), "O": (1, 0), "E": (-1, 0)}[cote]
            while c[x, y] == "#": c[x, y] = "m"; x += dx; y += dy
    x, y = centre(but); examiner(c, x, y, "Z", "ec_corne_%d_ev" % n)
    for p in pieces:                                                             # un peu de décor, dans les coins
        X, Y = centre(p)
        for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
            libre = all(c[X + a + dx, Y + b + dy] in "m#" for dx in (-1, 0, 1) for dy in (-1, 0, 1)) and not any(abs(X + a - x) + abs(Y + b - y) < 4 for l in passages.values() for x, y in l)
            if libre and r.random() < .55: c[X + a, Y + b] = r.choice("GlWnA}")
    c.ponts_resolus = {}
    for (cases, d, ch, _) in c.ponts_cond:
        for (x, y) in cases: c[x, y] = "#"; c.ouvrir.append((x, y, ch)); c.l("si %s tuile %d %d %s" % (d, x, y, ch))
        c.ponts_resolus.setdefault(d, []).extend((x, y, ch) for (x, y) in cases)
    for y in range(H):
        for x in range(W):
            if c[x, y] in "();": c.ouvrir.append((x, y, "m"))
    c.l("colonnes ec%d" % n)
    CORNES[c.nom] = (c, [(centre(p), P[p]) for p in sol], notes)
    ev("""== ec_corne_%d_ev
arreter_si ec_corne_%d
dialogue ec_corne_%d_avant
melodie ec%d %s
arreter_si_pas melodie_ec%d
colonnes_baisser ec%d
drapeau ec_corne_%d
%sflash
dialogue ec_corne_%d
sauvegarder
@@SUITE%d@@""" % (n, n, n, n, notes, n, n, n, "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get("ec_corne_%d" % n, [])), n, n))


corne(corne1, 1, 2, 3, "134", 1)
corne(corne2, 2, 2, 4, "3465", 2)
corne(corne3, 3, 3, 4, "64531", 3)
corne(corne4, 4, 3, 5, "143526", 4)
for c, nom in ((corne1, "salle_est"), (corne2, "salle_sud"), (corne3, "salle_ouest"), (corne4, "salle_nord")): une_fois(c, nom)

# =============================================================================
# Placements
# =============================================================================
porte.entree("porte", 13, 11, "haut"); porte.depart = (13, 11); porte.debut.append("au_chargement ec_arrivee_ev")
panneau(porte, 17, 8, "<", "ec_bienvenue"); panneau(porte, 9, 9, "z", "ec_clochette_coton")
MAISONS = [(8, 6), (11, 6), (20, 6), (23, 7), (6, 14), (8, 17), (20, 18), (24, 17), (26, 14)]
une_fois(village, "village"); examiner(village, 25, 15, "<", "ec_borne_ev"); village.entree("borne", 24, 15, "gauche")
for c in (village, fete):
    for (x, y) in MAISONS:
        if c[x, y] in ",.:": c[x, y] = "I"; c.voir(x, y + 1, "maison")
pnj(village, "crieur", 15, 9, "bas", "ec_crieur"); pnj(village, "croche", 11, 14, "droite", "ec_croche"); pnj(village, "ritournelle", 21, 10, "gauche", "ec_ritournelle")
panneau(village, 13, 7, "{", "ec_gong_village"); panneau(village, 18, 14, "z", "ec_cloche_village")
pnj(mairie, "bemol", 12, 6, "bas", "ec_bemol_ev", genre="evenement"); une_fois(mairie, "mairie"); panneau(mairie, 8, 6, "}", "ec_registre_maire"); panneau(mairie, 16, 6, "n", "ec_diapason_maire")
une_fois(auberge, "auberge"); pnj(auberge, "chut", 13, 6, "bas", "ec_chut"); panneau(auberge, 18, 7, "}", "ec_menu"); pnj(auberge, "client", 8, 9, "droite", "ec_client")
une_fois(luthier, "luthier"); pnj(luthier, "archet", 12, 6, "bas", "ec_archet"); panneau(luthier, 8, 7, "W", "ec_tambour_luthier"); panneau(luthier, 16, 7, "}", "ec_partition")
une_fois(pre, "pre"); pnj(pre, "tobie", 12, 8, "bas", "ec_tobie"); coffre(pre, "pre", 7, 13); panneau(pre, 18, 10, "z", "ec_mouton"); pre.l("rencontre 19 13 ec_cloches")
une_fois(chemin, "chemin"); chemin.l("rencontre 21 14 ec_notes"); panneau(chemin, 17, 9, "<", "ec_carrefour"); chemin[15, 8] = "S"; chemin.voir(15, 9, "cristal")
une_fois(orgues, "orgues"); orgues.l("rencontre 8 13 ec_tambours"); panneau(orgues, 17, 7, "A", "ec_tuyau")
une_fois(pont, "pont"); pont.l("rencontre 24 11 ec_cloches"); panneau(pont, 6, 7, "<", "ec_pont_regle")
une_fois(tuyaux, "tuyaux"); examiner(tuyaux, 13, 7, "}", "ec_grave_ev"); [panneau(tuyaux, x, 6, "A", "ec_tuyau_%s" % n) for x, n in ((7, "a"), (10, "b"), (16, "c"), (19, "d"))]
une_fois(foret, "foret"); foret.l("rencontre 8 14 ec_mix", "rencontre 21 8 ec_notes"); panneau(foret, 10, 7, "A", "ec_flute")
une_fois(clairiere, "clairiere"); panneau(clairiere, 13, 7, "n", "ec_grand_diapason"); coffre(clairiere, "clairiere", 8, 11); pnj(clairiere, "souffleur", 16, 10, "gauche", "ec_souffleur")
une_fois(lac, "lac"); epreuve(lac, "source", "ecsrc", 14, 6, "v", (14, 7), True); lac.l("rencontre 19 12 ec_tambours")
for y in range(10, 14):
    for x in range(6, 12):
        if lac[x, y] in ",.": lac[x, y] = "T"
une_fois(defile, "defile"); epreuve(defile, "brasero", "ecfeu", 14, 6, "v", (14, 7), True); defile.l("rencontre 8 12 ec_mix")
une_fois(grotte, "grotte"); panneau(grotte, 13, 7, "r", "ec_goutte"); coffre(grotte, "grotte", 19, 11); grotte.l("rencontre 9 11 ec_cloches")
une_fois(amphi, "amphi"); amphi.l("si_pas ec_metronome_vaincu rencontre 14 9 ec_metronome ec_apres_metronome"); panneau(amphi, 19, 9, "}", "ec_programme")
une_fois(terrasse, "terrasse"); epreuve(terrasse, "egide", "ecegi", 15, 5, "v", (15, 6), True); terrasse.l("rencontre 22 13 ec_notes"); terrasse[9, 8] = "S"; terrasse.voir(9, 9, "cristal")
une_fois(jardin, "jardin"); panneau(jardin, 13, 8, "G", "ec_banc"); coffre(jardin, "jardin", 7, 11); pnj(jardin, "liseuse", 9, 8, "droite", "ec_liseuse")
une_fois(tour, "tour"); pnj(tour, "sol", 12, 7, "bas", "ec_sol"); panneau(tour, 16, 6, "{", "ec_gong_tour")
une_fois(escalier, "escalier"); escalier.l("rencontre 17 14 ec_mix"); [panneau(escalier, x, y, "<", "ec_marche_%s" % n) for x, y, n in ((9, 17, "do"), (16, 11, "sol"), (10, 6, "do2"))]
une_fois(conque, "conque"); examiner(conque, 14, 5, "{", "ec_grande_porte_ev"); conque[19, 11] = "S"; conque.voir(19, 12, "cristal"); panneau(conque, 9, 8, "}", "ec_conque_livre")
# --- le Cœur de la Conque ---
coeur.entree("conque", 15, 17, "haut"); coeur.depart = (15, 17)
for y in range(8, 18): coeur[15, y] = "m"; coeur[14, y] = "m"
une_fois(coeur, "coeur"); coeur.l("si_pas ec_vacarme_vaincu rencontre 15 9 ec_vacarme ec_apres_vacarme"); coeur.voir(15, 10, "boss"); examiner(coeur, 14, 6, "Z", "ec_coeur_stele_ev")
# --- le premier matin, la fête, le départ ---
aube.entree("coeur", 13, 9, "bas"); aube.depart = (13, 9); aube.debut.append("au_chargement ec_aube_ev")
relier(aube, "S", 12, fete, "N", 15); relier(fete, "S", 15, belvedere, "N", 12); relier(belvedere, "S", 12, suite, "N", 11)
for (c, cotes) in ((aube, (("S", 12),)), (fete, (("N", 15), ("S", 15))), (belvedere, (("N", 12), ("S", 12))), (suite, (("N", 11),))):
    for cote, p in cotes:
        for k in (p, p + 1):
            y, d = (0, 1) if cote == "N" else (c.h - 1, -1)
            while c[k, y] == "~": c[k, y] = "="; y += d
une_fois(fete, "fete")
for (i, x, y, d, sc) in (("crieur", 15, 8, "bas", "ec_f_crieur"), ("bemol", 10, 11, "droite", "ec_f_bemol"), ("chut", 21, 10, "gauche", "ec_f_chut"), ("croche", 12, 15, "droite", "ec_f_croche"), ("archet", 20, 15, "gauche", "ec_f_archet"), ("tobie", 24, 12, "gauche", "ec_f_tobie")): pnj(fete, i, x, y, d, sc)
panneau(fete, 13, 6, "{", "ec_f_gong")
belvedere.debut.append("au_chargement ec_belvedere_ev"); panneau(belvedere, 17, 8, "<", "ec_au_revoir")
SORTIE_B = [(12, belvedere.h - 2), (13, belvedere.h - 2), (12, belvedere.h - 3), (13, belvedere.h - 3)]
for q in SORTIE_B: belvedere[q] = "~"; belvedere.ouvrir.append((*q, "=")); belvedere.l("si ec_fini tuile %d %d =" % q)
une_fois(suite, "suite"); suite[12, 10] = "Y"; suite.voir(12, 9, "porte de lumière"); suite.l("examiner 12 10 ec_porte_suivante_ev")

# =============================================================================
# Événements
# =============================================================================
ev("== ec_arrivee_ev\nsi_pas ec_arrivee_vue\nattendre 20\ncinematique echo_vue\ndialogue ec_arrivee\nfin_cinematique\ndialogue ec_arrivee_2\ndrapeau ec_arrivee_vue\nsauvegarder")
ev("""== ec_bemol_ev
dialogue_selon ec_chaussons ec_bemol_rappel ec_bemol
arreter_si ec_chaussons
drapeau ec_chaussons
objet Chaussons de feutre
dialogue ec_bemol_2
sauvegarder""")
ev("""== ec_grave_ev
arreter_si choix_ecgrave
dialogue ec_grave_question
choix ecgrave 3 Le tuyau du chat|Le tuyau du hibou|Le tuyau de la souris|Le tuyau du renard
dialogue_selon choix_ecgrave ec_grave_ok ec_grave_non
arreter_si_pas choix_ecgrave
@@GRAVE@@flash
sauvegarder""")
ev("== ec_apres_metronome\ndrapeau ec_metronome_vaincu\n@@METRO@@dialogue ec_metronome_vaincu\nsauvegarder")
ev("""== ec_grande_porte_ev
dialogue_selon ec_vacarme_vaincu ec_conque_apres ec_conque_porte
arreter_si ec_vacarme_vaincu
melodie ecole 134346
arreter_si_pas melodie_ecole
dialogue ec_conque_ouverte
sauvegarder
aller echo_coeur_conque conque""")
ev("== ec_coeur_stele_ev\narreter_si_pas ec_vacarme_vaincu\naller echo_premier_matin coeur")
ev("""== ec_apres_vacarme
drapeau ec_vacarme_vaincu
dialogue ec_vacarme_vaincu
cinematique echo_petite
dialogue ec_non
fin_cinematique
objet Éclat du Cœur d'Aube
drapeau eclat_aube_6
flash
dialogue ec_eclat
sauvegarder
aller echo_premier_matin coeur""")
ev("== ec_aube_ev\nsi_pas vu_ec_aube\nattendre 20\ncinematique echo_matin\ndialogue ec_aube\nfin_cinematique\ndialogue ec_aube_2\ndrapeau vu_ec_aube\nsauvegarder")
ev("""== ec_belvedere_ev
si_pas ec_fini
attendre 20
dialogue ec_belvedere
drapeau ec_fini
%ssauvegarder""" % "".join("tuile %d %d =\n" % q for q in SORTIE_B))
ev("== ec_borne_ev\ndialogue ec_borne")
ev("== ec_porte_suivante_ev\ndialogue ec_porte_suivante\nchoix ecsu 1 Passer la porte|Pas encore\narreter_si_pas choix_ecsu\nflash\naller ronce_porte porte")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    deux = "arreter_si_pas ec_corne_%d\ndrapeau ec_deux\ndialogue ec_deux\nsauvegarder"
    S = {"@@GRAVE@@": ouvre(tuyaux, "choix_ecgrave"), "@@METRO@@": ouvre(amphi, "ec_metronome_vaincu"), "@@SUITE1@@": deux % 2, "@@SUITE2@@": deux % 1, "@@SUITE3@@": "", "@@SUITE4@@": ""}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in LES_CORNES: c.tailler()
        else: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(45, "Chapitre 4, le Vallon des Échos", M["outil"])
    for c, sol, notes in CORNES.values():
        print("  %s : pierres %s ; mélodie %s" % (c.lieu, ", ".join("%s (%d, %d)" % (NOMS_G[g], *q) for q, g in sol), "-".join(notes)))
    print("echo :", n, "cartes")

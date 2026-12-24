#!/usr/bin/env python3
"""Chapitre 6 — MONDE 1 : le Pays des Mille Fêtes (cartes/fet_*.txt), 30 cartes. Et l'ouverture du chapitre (maison d'Angel).

De DidiKaria : un sixième chapitre en cinq mondes ; le Vide et ce monde (validés).
PROPOSITION (le reste) : la liste d'Angel, le pays, ses habitants, les fêtes, les combats et toutes les paroles.

Nouveau : la piste de danse (ligne « danse », source/exploration.c) : la piste montre une suite de dalles, on la refait.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flamme  # noqa: E402
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "fet_", "titre": "Chapitre 6", "lieu": "Pays des Mille Fêtes",
     "outil": "construire_fet.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="fete", decor="AAa.", genre="foret"):
    """genre : « vallee » (le vide autour), « foret » (murs et jardins), « maison » (les salles)."""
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
    c.l("%s %s %d %d ft_%s_ev ft_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("ft_%s_ev" % ident, d, c, "ft_%s_ok" % ident))


CH = []


def K(court, titre, w, h, genre="vallee", decor="Aal"):
    c = C(court, len(CH) + 1, titre, w, h, genre=genre, decor=decor); CH.append(c); return c


quai = K("quai", "Le Bord du lac", 28, 18, "vallee", "Al.")
porte = K("porte", "La Porte des Mille Fêtes", 28, 18, "vallee", "GaA")
place = K("place", "La Grand-Place", 32, 24, "vallee", "Glna")
pain = K("pain", "La Fête du Pain", 30, 20, "vallee", "}n}l")
chaussettes = K("chaussettes", "La Fête des Chaussettes", 30, 20, "vallee", "GGr")
piste1 = K("piste_1", "La Piste de l'Ouest", 26, 18, "maison", "l")
atelier = K("atelier", "L'Atelier des Costumes", 26, 16, "maison", "rnl")
lampions = K("lampions", "La Rue des Lampions", 26, 20, "maison", "l")
pont = K("pont_rubans", "Le Pont des Rubans", 28, 18, "vallee", "GG.")
excuses = K("excuses", "La Fête des Excuses", 28, 18, "vallee", "}Wa")
perdues = K("perdues", "La Fête des Choses perdues", 28, 18, "vallee", "rr.")
silence = K("silence", "La Fête du Silence", 30, 20, "foret", "Al")
trou = K("trou", "La Fête qui manque", 30, 20, "vallee", "}*v")
pluie = K("pluie", "La Fête de la Pluie", 30, 20, "vallee", "aAG")
manege = K("manege", "La Gare des Manèges", 30, 18, "vallee", "**l")
roue = K("roue", "La Grande Roue", 28, 20, "vallee", "lnG")
anniv = K("anniversaires", "La Fête des Anniversaires oubliés", 28, 18, "maison", "ral")
piste2 = K("piste_2", "La Piste des Reflets", 28, 18, "vallee", "l")
ombres = K("ombres", "La Fête des Ombres", 28, 18, "maison", "lWv")
stands = K("stands", "Les Stands", 30, 18, "vallee", "nnr")
feux = K("feux", "Le Champ des Feux", 30, 20, "vallee", "{lA")
calendrier = K("calendrier", "Dans le Calendrier", 30, 20, "maison", "ZZl")
mois = K("mois_vide", "Le Mois Vide", 30, 20, "vallee", "vZv")
semaine = K("semaine_vide", "La Semaine Vide", 28, 18, "vallee", "}vv")
piste3 = K("piste_3", "La Dernière Piste", 26, 18, "vallee", "v")
jour = K("jour_sans_nom", "Le Jour sans nom", 30, 20, "vallee", "vv")
bal = K("grand_bal", "Le Grand Bal", 32, 24, "maison", "lGa}")
balcon = K("balcon", "Le Balcon", 24, 16, "vallee", "la")
parade = K("parade", "La Parade du matin", 32, 20, "vallee", "GaA")
quai_nuit = K("quai_nuit", "L'Embarcadère du ciel", 28, 18, "vallee", "l.G")
assert len(CH) == 30, len(CH)


def suite(*cs):
    for a, b in zip(cs, cs[1:]): relier(a, "N", a.w // 2 - 1, b, "S", b.w // 2 - 1)


suite(quai, porte, place, pluie, manege, roue, anniv, piste2, ombres, stands, feux, calendrier, mois, semaine, piste3, jour)
relier(place, "O", 11, pain, "E", 9)
suite(pain, chaussettes, piste1, atelier)
relier(place, "E", 11, lampions, "O", 9)
suite(lampions, pont, excuses, perdues, silence, trou)
suite(bal, balcon)
suite(parade, quai_nuit)
for c, d in ((place, "ft_nord"), (piste1, "danse_ft1"), (lampions, "lampes_ft1"), (pont, "egide_fteg"), (manege, "roc_ftro"), (anniv, "ft_anniv"), (piste2, "danse_ft2"), (ombres, "ombre_ftom"), (feux, "brasero_ftbr"), (calendrier, "ft_almanach"), (piste3, "danse_ft3")):
    gate(c, "N", c.w // 2 - 1, d)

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
    c.debut.append("au_chargement ft_%s_ev" % nom)
    ev("== ft_%s_ev\nsi_pas vu_ft_%s\nattendre 10\n%sdialogue ft_%s\n%sdrapeau vu_ft_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre ft_c_%s %d %d ft_coffre Dragées de fête" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "ft_barre_%s_ev" % tid)
    ev("== ft_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


def quelquun(c, ident, perso, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s %s %d %d %s %s %s" % (cond, ident, perso, x, y, d, genre, sc))


def cristal(c, x, y):
    c[x, y] = "S"; c.voir(x, y + 1, "cristal")


# ---------------------------------------------------------------------------
# Les règles : un labyrinthe de carrefours (« + ») tous les trois pas ; on garde celui où la règle fait faire le plus grand détour
# ---------------------------------------------------------------------------
FIGEES, SOLUTIONS = [], {}
N_, S_, O_, E_ = (0, -1), (0, 1), (-1, 0), (1, 0)
GAUCHE_DE = {N_: O_, O_: S_, S_: E_, E_: N_}


def permis(genre, d0, d):
    if d == (-d0[0], -d0[1]): return False
    return d != GAUCHE_DE[d0] if genre == "g" else d0 != GAUCHE_DE[d] if genre == "d" else d != d0


def regle(c, ident, genre, graine, essais, evenement, plafond=99):
    NC, NL = 8, 5; W, H = c.w, c.h; FIGEES.append(c.nom); P = lambda q: (3 + 3 * q[0], 4 + 3 * q[1]); mieux = None                      # noqa: E731
    noeuds = [(i, j) for i in range(NC) for j in range(NL)]
    aretes = [((i, j), (i + 1, j)) for i in range(NC - 1) for j in range(NL)] + [((i, j), (i, j + 1)) for i in range(NC) for j in range(NL - 1)]
    for essai in range(essais):
        r = random.Random(graine * 100000 + essai); A = {a for a in aretes if r.random() < .66}
        V = collections.defaultdict(list)
        for a, b in A: d = (b[0] - a[0], b[1] - a[1]); V[a].append((b, d)); V[b].append((a, (-d[0], -d[1])))
        dep, but = (r.choice((3, 4)), NL - 1), (r.randrange(NC), 0)
        def chercher(regle_):
            e0 = (dep, N_); pr = {e0: None}; f = collections.deque([e0])
            while f:
                e = f.popleft()
                if e[0] == but and (not regle_ or permis(genre, e[1], N_)):
                    s = [e]
                    while pr[e]: e = pr[e]; s.append(e)
                    return s[::-1]
                for q, d in V[e[0]]:
                    if (not regle_ or permis(genre, e[1], d)) and (q, d) not in pr: pr[q, d] = e; f.append((q, d))
            return None
        a, b = chercher(True), chercher(False)
        if not a or not b or len(a) > plafond: continue
        note = len(a) - .6 * len(b) + .5 * len({q for q, _ in a}) + 2 * (len(a) - len({q for q, _ in a}))
        if mieux is None or note > mieux[0]: mieux = (note, A, dep, but, a, b)
    _, A, dep, but, sol, court = mieux
    c.rect(0, 0, W - 1, H - 1, "#"); c.rect(3, 1, W - 4, 2, "m"); c.rect(3, 18, W - 4, 18, "m")
    for a, b in A:
        (x, y), (u, v) = P(a), P(b); c.rect(x, y, u, v, "m")
    for q in {n for a in A for n in a}: c[P(q)] = "+"
    x, y = P(dep); c[x, y + 1] = "m"; c.l("regle %s %s %d %d 4 16" % (ident, genre, x, y + 2)); u, v = P(but); c[u, v - 1] = "m"
    for t in c.taillages:
        if t[0] == "passage": c[t[1], t[2]] = "m"
    c.l("si_pas regle_%s declencheur %d %d %s" % (ident, u, v - 1, evenement))
    c[x + 3 if x < 14 else x - 3, 17] = "<"; c.l("panneau %d 17 ft_%s_panneau" % (x + 3 if x < 14 else x - 3, c.court)); c.voir(x + 3 if x < 14 else x - 3, 18, "panneau")
    NOM = {N_: "haut", S_: "bas", O_: "gauche", E_: "droite"}; pas = [NOM[d] for _, d in sol[1:]] + ["haut"]; t = []
    for q in pas:
        if t and t[-1][0] == q: t[-1][1] += 1
        else: t.append([q, 1])
    SOLUTIONS[c.nom] = (len(sol), len(court), ", ".join("%d %s" % (n, q) for q, n in t))
    ev("== %s\narreter_si regle_%s\ndrapeau regle_%s\ndialogue ft_%s_ok\nsauvegarder" % (evenement, ident, ident, c.court))




FIGEES = []


# ---------------------------------------------------------------------------
# Les pistes de danse : une rosace, quatre dalles autour, et de la place pour marcher entre elles
# ---------------------------------------------------------------------------
def danse(c, n, mini, maxi):
    FIGEES.append(c.nom); W, H = c.w, c.h; X, Y = W // 2 - 1, H // 2; interieur = c.nom.endswith("_1")
    c.rect(0, 0, W - 1, H - 1, "#" if interieur else "~"); c.rect(X - 7, Y - 5, X + 8, Y + 5, "m")
    if not interieur: c.rect(X - 8, Y - 6, X + 9, Y - 6, ","); c.rect(X - 8, Y + 6, X + 9, Y + 6, ","); c.rect(X - 8, Y - 6, X - 8, Y + 6, ","); c.rect(X + 9, Y - 6, X + 9, Y + 6, ",")
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y = t[:3]; dy = 1 if y == 0 else -1
            while c[x, y] in "#~": c[x, y] = ":"; y += dy
    c[X, Y] = "+"; c[X, Y - 3] = "1"; c[X + 4, Y] = "2"; c[X, Y + 3] = "3"; c[X - 4, Y] = "4"
    for x, y in ((X - 6, Y - 4), (X + 7, Y - 4), (X - 6, Y + 4), (X + 7, Y + 4)): c[x, y] = "l" if n < 3 else "v"
    for x, y in ((X - 6, Y), (X + 7, Y)): c[x, y] = "W"
    c.l("danse ft%d ft_danse%d_ev %d %d" % (n, n, mini, maxi)); une_fois(c, "piste_%d" % n)
    ev("== ft_danse%d_ev\nflash\n@@D%d@@dialogue ft_danse_ok_%d\nsauvegarder" % (n, n, n))


danse(piste1, 1, 2, 4); danse(piste2, 2, 3, 5); danse(piste3, 3, 4, 6); pnj(piste1, "tralala", 17, 5, "bas", "ft_tralala")

def soeurs(c, ident, col_, lig, touches, graine, evenement):
    W, H = c.w, c.h; c.rect(0, 0, W - 1, H - 1, "#"); FIGEES.append(c.nom)
    r = random.Random(graine); x0, y0 = (W - 3 * (col_ - 1)) // 2, (H - 3 * (lig - 1)) // 2
    c.rect(2, 2, W - 3, H - 3, "m")
    for (a, b) in ((2, 2), (W - 5, 2), (2, H - 4), (W - 5, H - 4)): c.rect(a, b, a + 2, b + 1, "#")
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y, _, _, _ = t; dx, dy = (0, 1) if y == 0 else (0, -1) if y == H - 1 else (1, 0) if x == 0 else (-1, 0)
            while c[x, y] == "#": c[x, y] = "m"; x += dx; y += dy
    L = {(i, j): True for i in range(col_) for j in range(lig)}
    def touche(q):
        for d in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (q[0] + d[0], q[1] + d[1])
            if p in L: L[p] = not L[p]
    while True:                                                                    # la solution la plus courte a bien « touches » lampes
        for p in L: L[p] = True
        s = r.sample(sorted(L), touches)
        for q in s: touche(q)
        noyau = []
        for m in range(1 << col_):                                                 # la première rangée décide de tout
            G = dict(L); sol = []
            def t2(q):
                sol.append(q)
                for d in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    p = (q[0] + d[0], q[1] + d[1])
                    if p in G: G[p] = not G[p]
            for i in range(col_):
                if m >> i & 1: t2((i, 0))
            for j in range(1, lig):
                for i in range(col_):
                    if not G[i, j - 1]: t2((i, j))
            if all(G.values()): noyau.append(sol)
        mini = min(noyau, key=len)
        if len(mini) == touches: break
    for (i, j), a in L.items(): c[x0 + 3 * i, y0 + 3 * j] = "o" if a else "u"; c.voir(x0 + 3 * i, y0 + 3 * j + 1, "lampe")
    for (a, b) in ((5, 3), (W - 6, 3), (5, H - 4), (W - 6, H - 4)):
        if c[a, b] == "m" and all(abs(a - x0 - 3 * i) + abs(b - y0 - 3 * j) > 2 for i, j in L): c[a, b] = "r"
    c.l("lampes %s %s" % (ident, evenement)); SOLUTIONS[c.nom] = sorted((j + 1, i + 1) for i, j in mini)




soeurs(lampions, "ft1", 4, 3, 5, 91, "ft_soeurs_ev")
FIGEES.append(lampions.nom)

# =============================================================================
# Placements
# =============================================================================
quai.entree("maison", 13, 14, "haut"); quai.depart = (13, 14); quai.debut.append("au_chargement ft_arrivee_ev"); panneau(quai, 17, 9, "<", "ft_plaque"); examiner(quai, 9, 13, "<", "ft_retour_ev"); cristal(quai, 18, 12)
une_fois(porte, "porte"); pnj(porte, "petard", 16, 7, "gauche", "ft_petard"); panneau(porte, 11, 8, "r", "ft_chapeaux"); porte.l("rencontre 8 12 ft_confettis")
une_fois(place, "place"); pnj(place, "guirlande", 16, 9, "bas", "ft_guirlande_ev", genre="evenement"); panneau(place, 13, 5, "Z", "ft_calendrier"); place[12, 5] = place[14, 5] = place[18, 5] = place[19, 5] = "Z"; cristal(place, 22, 13)
for (x, y) in ((7, 6), (26, 6), (7, 17), (26, 17)):
    if place[x, y] in ",.:": place[x, y] = "I"; place.voir(x, y + 1, "maison")
une_fois(pain, "pain"); pnj(pain, "brioche", 13, 7, "bas", "ft_brioche"); panneau(pain, 18, 8, "}", "ft_table_pain"); pain.l("rencontre 8 13 ft_confettis"); coffre(pain, "pain", 21, 13)
une_fois(chaussettes, "chaussettes"); pnj(chaussettes, "dentelle", 17, 8, "gauche", "ft_dentelle"); panneau(chaussettes, 10, 7, "G", "ft_fil"); chaussettes.l("rencontre 21 12 ft_ballons"); cristal(chaussettes, 8, 12)
une_fois(atelier, "atelier"); pnj(atelier, "popeline", 13, 6, "bas", "ft_popeline_ev", genre="evenement"); panneau(atelier, 18, 7, "G", "ft_cintres"); coffre(atelier, "atelier", 8, 10)
une_fois(lampions, "lampions")
une_fois(pont, "pont"); epreuve(pont, "egide", "fteg", 13, 7, "G", (13, 8)); pont.l("rencontre 20 11 ft_ballons")
une_fois(excuses, "excuses"); pnj(excuses, "pomme", 11, 8, "droite", "ft_pomme"); panneau(excuses, 17, 7, "}", "ft_tarte"); cristal(excuses, 19, 11)
une_fois(perdues, "perdues"); pnj(perdues, "trouvetout", 14, 6, "bas", "ft_trouvetout"); panneau(perdues, 10, 9, "r", "ft_couverture"); coffre(perdues, "perdues", 20, 10); perdues.l("rencontre 8 12 ft_lampions")
une_fois(silence, "silence"); pnj(silence, "chut", 17, 7, "gauche", "ft_chut"); quelquun(silence, "noam_s", "P_NOAM", 11, 9, "bas", "ft_noam_chut"); cristal(silence, 20, 13)
une_fois(trou, "trou_avant"); trou.l("si_pas ft_lampe_est rencontre 15 8 ft_manege ft_apres_manege"); trou.voir(15, 9, "boss")
une_fois(pluie, "pluie"); pnj(pluie, "goutte", 13, 7, "bas", "ft_goutte"); panneau(pluie, 18, 9, "a", "ft_arrosoir"); pluie.l("rencontre 8 12 ft_mix"); cristal(pluie, 21, 13)
une_fois(manege, "manege"); epreuve(manege, "roc", "ftro", 14, 6, "*", (14, 7)); manege.l("rencontre 21 11 ft_confettis")
une_fois(roue, "roue"); pnj(roue, "tourniquet", 11, 8, "droite", "ft_forain"); quelquun(roue, "angel_r", "P_ANGEL_DEMON", 17, 9, "gauche", "ft_angel_roue"); coffre(roue, "roue", 21, 14); roue.l("rencontre 7 14 ft_lampions")
anniv.debut.append("au_chargement ft_anniv_ev"); pnj(anniv, "bougie", 13, 6, "bas", "ft_bougie"); panneau(anniv, 17, 8, "}", "ft_gateau"); cristal(anniv, 8, 11)
une_fois(ombres, "ombres"); epreuve(ombres, "ombre", "ftom", 13, 6, "v", (13, 7)); ombres.l("rencontre 20 11 ft_ballons")
une_fois(stands, "stands"); pnj(stands, "forain2", 12, 7, "bas", "ft_stand"); panneau(stands, 18, 8, "r", "ft_lapins"); stands.l("rencontre 8 11 ft_mix"); cristal(stands, 21, 11); coffre(stands, "stands", 23, 7)
une_fois(feux, "feux"); epreuve(feux, "brasero", "ftbr", 14, 6, "{", (14, 7)); pnj(feux, "meche", 18, 9, "gauche", "ft_meche"); feux.l("rencontre 8 13 ft_lampions")
une_fois(calendrier, "calendrier_in"); pnj(calendrier, "almanach", 14, 7, "bas", "ft_almanach_ev", genre="evenement"); panneau(calendrier, 19, 8, "Z", "ft_portes"); cristal(calendrier, 9, 12)
une_fois(mois, "mois"); panneau(mois, 17, 8, "Z", "ft_mois_porte"); mois.l("rencontre 9 9 ft_mix"); mois.l("rencontre 21 13 ft_ballons"); coffre(mois, "mois", 22, 6)
une_fois(semaine, "semaine"); panneau(semaine, 16, 8, "}", "ft_serviette"); semaine.l("rencontre 9 11 ft_mix"); cristal(semaine, 19, 11)
jour.debut.append("au_chargement ft_jour_ev"); jour.l("si_pas ft_fini rencontre 15 8 ft_jour ft_apres_jour"); jour.voir(15, 9, "boss"); cristal(jour, 9, 14)
bal.entree("calendrier", 16, 17, "haut"); bal.depart = (16, 17); bal.debut.append("au_chargement ft_bal_ev")
for i, p, x, y, d, sc in (("soren_b", "P_SOREN", 12, 9, "droite", "ft_g_soren"), ("noam_b", "P_NOAM", 20, 9, "gauche", "ft_g_noam"), ("karia_b", "P_KARIA", 11, 14, "droite", "ft_g_karia"), ("chaos_b", "P_CHAOS", 13, 14, "gauche", "ft_g_chaos"), ("elina_b", "P_ELINA", 21, 14, "gauche", "ft_lapin_ev")):
    quelquun(bal, i, p, x, y, d, sc, genre="evenement" if sc.endswith("_ev") else "parler")
panneau(bal, 17, 8, "}", "ft_buffet"); cristal(bal, 24, 17)
balcon.debut.append("au_chargement ft_balcon_ev"); panneau(balcon, 11, 7, "W", "ft_balcon_apres"); panneau(balcon, 13, 7, "W", "ft_balcon_apres"); examiner(balcon, 16, 9, "I", "ft_descendre_ev")
parade.entree("bal", 15, 15, "haut"); parade.depart = (15, 15); une_fois(parade, "parade"); cristal(parade, 22, 13)
for i, x, y, d in (("guirlande", 11, 8, "droite"), ("petard", 20, 8, "gauche"), ("popeline", 10, 13, "droite"), ("brioche", 21, 13, "gauche")): pnj(parade, "p_" + i, x, y, d, "ft_p_" + i)
une_fois(quai_nuit, "quai_nuit"); panneau(quai_nuit, 17, 8, "<", "ft_liste"); examiner(quai_nuit, 13, 5, "I", "ft_porte_suivante_ev"); cristal(quai_nuit, 9, 11)

# =============================================================================
# Événements
# =============================================================================
ev("""== c6_debut_ev
si_pas chapitre_6
dialogue c6_avant
choix c6go 1 On regarde ensemble|Plus tard
arreter_si_pas choix_c6go
chapitre 6
dialogue c6_table
drapeau chapitre_6
dialogue c6_depart
sauvegarder
flash
aller fet_quai maison""")
ev("== ft_arrivee_ev\nsi_pas ft_arrivee_vue\nattendre 20\ncinematique fet_vue\ndialogue ft_arrivee\nfin_cinematique\ndialogue ft_arrivee_2\ndrapeau ft_arrivee_vue\nsauvegarder")
ev("== ft_retour_ev\ndialogue ft_retour\nchoix ftret 1 Rentrer à la maison|Rester\narreter_si_pas choix_ftret\nflash\naller gtr_maison fete")
ev("== ft_guirlande_ev\narreter_si ft_nord\ndialogue_selon ft_mairesse ft_guirlande_rappel ft_guirlande\ndrapeau ft_mairesse\narreter_si_pas ft_lampe_ouest\narreter_si_pas ft_lampe_est\nflash\ndialogue ft_guirlande_ok\ndrapeau ft_nord\n@@NORD@@sauvegarder")
ev("== ft_popeline_ev\ndialogue_selon ft_lampe_ouest ft_popeline_rappel ft_popeline\narreter_si ft_lampe_ouest\ndrapeau ft_lampe_ouest\nobjet Lanterne de l'ouest\nsauvegarder")
ev("== ft_soeurs_ev\nflash\n@@SOEURS@@dialogue ft_lampions_ok\nsauvegarder")
ev("== ft_apres_manege\ndialogue ft_manege_vaincu\ndrapeau ft_lampe_est\nobjet Lanterne de l'est\nsauvegarder")
ev("== ft_anniv_ev\nsi_pas ft_anniv\nattendre 20\ndialogue ft_anniv\ncinematique fet_anniv\ndialogue ft_anniv_cine\nfin_cinematique\ndialogue ft_anniv_apres\ndrapeau ft_anniv\n@@ANNIV@@sauvegarder")
ev("== ft_almanach_ev\ndialogue ft_almanach\ndrapeau ft_almanach\n@@ALMA@@sauvegarder")
ev("== ft_jour_ev\nsi_pas vu_ft_jour\nattendre 20\ncinematique fet_vide\ndialogue ft_jour_avant\nfin_cinematique\ndrapeau vu_ft_jour\nsauvegarder")
ev("== ft_apres_jour\nmusique rien\ndialogue ft_jour_vaincu\nflash\nsecousse 20\ndialogue ft_couture\ndrapeau ft_fini\nsauvegarder\nflash\naller fet_grand_bal calendrier")
ev("== ft_bal_ev\nsi_pas vu_ft_bal\nattendre 20\ndialogue ft_bal\ncinematique fet_bal\ndialogue ft_bal_cine\nfin_cinematique\ndrapeau vu_ft_bal\nsauvegarder")
ev("== ft_lapin_ev\ndialogue_selon ft_lapin ft_g_lapins_deja ft_g_lapins\narreter_si ft_lapin\ndrapeau ft_lapin\nobjet Lapin de Kaël\nsauvegarder")
ev("== ft_balcon_ev\nsi_pas vu_ft_balcon\nattendre 20\ndialogue ft_balcon\ncinematique fet_assis\ndialogue ft_assis\nattendre 30\nfin_cinematique\ndrapeau vu_ft_balcon\nsauvegarder")
ev("== ft_descendre_ev\nchoix ftdes 1 Aller dormir|Rester encore un peu\narreter_si_pas choix_ftdes\nsauvegarder\nflash\nattendre 30\naller fet_parade bal")
quai_nuit.entree("paquebot", 13, 7, "bas")
ev("== ft_porte_suivante_ev\ndialogue ft_porte_suivante\nchoix ftpaq 1 Monter à bord|Pas encore\narreter_si_pas choix_ftpaq\nflash\naller pqt_quai fetes")
ev("== c6_repartir_1_ev\ndialogue c6_repartir\nchoix c6rep 1 On repart|On reste un peu\narreter_si_pas choix_c6rep\nflash\naller fet_quai maison")


def maison_c6():
    """Au bout du chapitre 5, dans la maison : Angel ouvre le chapitre 6 (lignes « # c6 » ajoutées à cartes/gtr_maison.txt)."""
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes", "gtr_maison.txt")
    s = open(p, encoding="utf-8").read(); tete, grille = s.split("== grille", 1) if "== grille" in s else (s, None)
    assert grille is not None, "gtr_maison : format inattendu"
    tete = "\n".join(l for l in tete.split("\n") if not l.endswith("# c6")).rstrip("\n")
    ligne = next((l for l in tete.split("\n") if "pnj m_angel " in l), "pnj m_angel P_ANGEL_DEMON 16 6 bas"); m = ligne[ligne.index("pnj m_angel "):].split()
    tete = "\n".join(l for l in tete.split("\n") if "pnj m_angel " not in l)
    leo = next(l for l in tete.split("\n") if "pnj m_leo " in l); q = leo[leo.index("pnj m_leo "):]; tete = tete.replace(leo, "si_pas soren_mort " + q)
    for cond, k in (("si chapitre_6 si_pas pq_arrivee_vue", 1), ("si pq_arrivee_vue si_pas pq_fini", 2), ("si pq_fini si_pas th_arrivee_vue", 3), ("si th_arrivee_vue si_pas th_fini", 4), ("si th_fini si_pas bl_fini", 5), ("si bl_fini si_pas ri_arrivee_vue", 7), ("si ri_arrivee_vue si_pas ri_garde", 8)):      # pour repartir de la maison
        tete += "\n%s pnj m_angel %s evenement c6_repartir_%d_ev # c6" % (cond, " ".join(m[2:6]).replace("P_ANGEL_DEMON", "P_ANGEL_ANGE") if k >= 5 else " ".join(m[2:6]), k)
    tete += "\nsi soren_mort %s # c6" % q.replace("gt_m_leo", "c6_leo_soren").replace("P_LEO ", "P_LEO_FRERE ")
    tete += "\nentree fete 13 14 haut # c6\nsi c5_fini si_pas chapitre_6 pnj m_angel %s evenement c6_debut_ev # c6\n" % " ".join(m[2:6])
    open(p, "w", encoding="utf-8").write(tete + "== grille" + grille)


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@NORD@@": ouvre(place, "ft_nord"), "@@SOEURS@@": ouvre(lampions, "lampes_ft1"), "@@ANNIV@@": ouvre(anniv, "ft_anniv"), "@@ALMA@@": ouvre(calendrier, "ft_almanach")}
    S.update({"@@D%d@@" % k: ouvre(c, "danse_ft%d" % k) for k, c in enumerate((piste1, piste2, piste3), 1)})
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"]); maison_c6()
    ecrire_evenements(58, "Chapitre 6, le Pays des Mille Fêtes", M["outil"])
    print("fet :", n, "cartes")
    if "solutions" in sys.argv:
        for k, s in SOLUTIONS.items(): print("  -", k, ":", s)

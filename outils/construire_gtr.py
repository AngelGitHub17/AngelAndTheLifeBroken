#!/usr/bin/env python3
"""Chapitre 5 — LIEU FINAL : le Grand Tribunal (cartes/gtr_*.txt), 70 cartes.

De DidiKaria : le procès de Nox ; il est déclaré coupable ; un combat, puis sa fin ; il reste le même jusqu'au bout.
PROPOSITION (le reste) : le bâtiment, ses habitants, le déroulé des audiences, la déclaration de Seth, les combats et toutes les paroles.

Nouveau : la pesée (lignes « pesee » et « poids », source/exploration.c) : le pour et le contre doivent peser pareil.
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

M = {"prefixe": "gtr_", "titre": "Chapitre 5", "lieu": "Grand Tribunal",
     "outil": "construire_gtr.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="tribunal", decor="AAa.", genre="foret"):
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
    c.l("%s %s %d %d gt_%s_ev gt_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("gt_%s_ev" % ident, d, c, "gt_%s_ok" % ident))


CH = []                                          # l'ordre des cartes, tel qu'on les traverse


def K(court, titre, w, h, genre="maison", decor="AlaW", theme="tribunal"):
    c = C(court, len(CH) + 1, titre, w, h, genre=genre, decor=decor, theme=theme); CH.append(c); return c


# --- I. la veille
parvis = K("parvis", "Le Parvis", 30, 20, "vallee", "AlG")
escalier = K("escalier", "Le Grand Escalier", 28, 18, "maison", "AAG")
vestiaire = K("vestiaire", "Le Vestiaire", 24, 16, "maison", "nnW")
pas_perdus = K("pas_perdus", "La Salle des Pas perdus", 32, 22, "maison", "AWWa")
aile = K("aile_temoins", "L'Aile des témoins", 28, 18, "maison", "laG")
l_solange = K("loge_solange", "La Loge de Dame Solange", 22, 14, "maison", "a}l")
l_prison = K("loge_prison", "La Loge des gardiens", 24, 16, "maison", "}rl")
l_ombres = K("loge_ombres", "La Loge des ombres", 22, 14, "maison", "W}")
greffe = K("greffe", "Le Greffe", 26, 18, "maison", "nnrl")
buvette = K("buvette", "La Buvette", 26, 16, "maison", "}}a")
l_montagne = K("loge_montagne", "La Loge de la montagne", 22, 14, "maison", "l}r")
l_jures = K("loge_jures", "La Chambre des jurés", 26, 16, "maison", "W}l")
archives = K("archives", "Les Archives", 30, 20, "maison", "nnnr")
lecture = K("lecture", "La Salle de lecture", 26, 18, "maison", "n")
pesee1 = K("pesee_1", "Le Petit Contradictoire", 24, 16, "maison", "W", "pesee")
portraits = K("portraits", "La Galerie des juges", 32, 18, "maison", "AGl")
pesee2 = K("pesee_2", "Le Grand Contradictoire", 26, 16, "maison", "W", "pesee")
terrasse = K("terrasse", "La Terrasse", 28, 18, "vallee", "aWl")
nuit = K("nuit", "Les Chambres", 26, 16, "maison", "Wl}")
# --- II. le procès
matin = K("matin_proces", "Les Pas perdus, neuf heures", 32, 22, "maison", "WGa")
ch1 = K("chambre_1", "La Grande Chambre", 30, 20, "maison", "l")
robes = K("couloir_robes", "Le Couloir des Robes", 28, 18, "maison", "nGA")
cour = K("cour_interieure", "La Cour intérieure", 30, 20, "foret", "AaW")
pesee3 = K("pesee_3", "L'Escalier contradictoire", 28, 18, "maison", "W", "pesee")
ch2 = K("chambre_2", "La Grande Chambre, rideaux tirés", 30, 20, "maison", "l")
coulisses = K("coulisses", "Les Coulisses", 28, 18, "maison", "rGn")
antichambre = K("antichambre", "L'Antichambre", 22, 14, "maison", "Wa")
ch3 = K("chambre_3", "La Grande Chambre, troisième jour", 30, 20, "maison", "l")
passerelle = K("passerelle", "La Passerelle des Avis", 28, 18, "vallee", "lG")
etiquette = K("etiquette", "La Salle de l'Étiquette", 28, 20, "maison", "l")
biblio = K("biblio", "La Bibliothèque des lois", 30, 20, "maison", "nnl")
ch4 = K("chambre_4", "La Grande Chambre, aux lampes", 30, 20, "maison", "l")
chapelle = K("chapelle", "La Petite Chapelle des lampes", 26, 20, "maison", "l")
l_angel = K("loge_angel", "La Loge des avocats", 24, 16, "maison", "}rl")
depot = K("depot", "Le Dépôt", 30, 20, "maison", "rrn")
allees = K("allees", "Les Allées", 30, 20, "maison", "nnr")
procedure = K("procedure", "L'Allée quarante et un", 30, 20, "maison", "nrl")
casier = K("casier", "Le Casier sept", 22, 14, "maison", "nr")
toit = K("toit", "Le Toit", 28, 18, "vallee", "Al")
ch5 = K("chambre_5", "La Grande Chambre, dernier jour", 30, 20, "maison", "l")
delib = K("deliberation", "Devant la porte", 24, 16, "maison", "Wal")
verdict = K("verdict", "Le Verdict", 30, 20, "maison", "l")
# --- III. le noir
noir = K("noir", "La Chambre sans murs", 26, 18, "vallee", "Wv")
pas_noirs = K("pas_noirs", "Les Pas perdus, dans le noir", 32, 22, "vallee", "AWr")
aile_noire = K("aile_noire", "L'Aile engloutie", 26, 18, "vallee", "rl")
vestiaire_noir = K("vestiaire_noir", "Le Vestiaire, dans le noir", 30, 20, "foret", "A")
escalier_noir = K("escalier_noir", "L'Escalier qui descend", 28, 18, "vallee", "AG")
greffe_noir = K("greffe_noir", "Le Greffe à la dérive", 26, 18, "vallee", "nr")
s_prison = K("souv_prison", "Un morceau de prison", 28, 18, "vallee", "lrG", "ames")
s_soir = K("souv_soir", "Un morceau de bord de mer", 28, 18, "vallee", "Aa", "midi")
s_songe = K("souv_songe", "Un morceau de rêve", 28, 18, "vallee", "Wa", "songe")
s_ecole = K("souv_ecole", "Un morceau d'école", 28, 18, "vallee", "Aa", "jadis")
s_montagne = K("souv_montagne", "Un morceau de montagne", 28, 20, "maison", "r", "lampes")
s_village = K("souv_village", "Un morceau de Fin-des-Lois", 28, 20, "maison", "r", "sansloi")
sans_murs = K("sans_murs", "La Galerie sans murs", 32, 22, "foret", "A")
jures_noir = K("jures_noir", "Le Cercle des six", 30, 20, "vallee", "vl")
refuge = K("refuge", "La Table du greffier", 30, 20, "maison", "l}W")
pesee4 = K("pesee_4", "La Grande Balance renversée", 28, 18, "maison", "W", "pesee")
seuil = K("seuil", "La Porte sans mur", 24, 16, "vallee", "W")
pretoire = K("pretoire", "Le Prétoire englouti", 30, 20, "vallee", "v")
montee = K("montee", "La Montée", 28, 20, "vallee", "AG")
sous_coupole = K("sous_coupole", "Sous la Coupole", 26, 18, "vallee", "A")
coupole = K("coupole", "La Coupole", 30, 20, "vallee", "A")
# --- IV. le matin
silence = K("silence", "La Coupole, au matin", 30, 20, "vallee", "A")
descente = K("descente", "L'Escalier", 28, 18, "maison", "AAG")
vide = K("chambre_vide", "La Grande Chambre, vide", 30, 20, "maison", "l")
parvis_m = K("parvis_matin", "Le Parvis, au matin", 32, 22, "vallee", "AGa")
banc = K("banc", "Un banc, dans une cour", 28, 18, "vallee", "AaA.", "jadis")
chemin = K("chemin", "Le Chemin du retour", 30, 18, "vallee", "a.A")
maison = K("maison", "La Maison d'Angel", 28, 18, "maison", "aWl")
assert len(CH) == 70, len(CH)
CHAMBRES = (ch1, ch2, ch3, ch4, ch5, verdict, vide)
LIBRES = {c.nom for c in CHAMBRES}


def suite(*cs):
    """Des cartes l'une derrière l'autre, vers le nord."""
    for a, b in zip(cs, cs[1:]):
        relier(a, "N", 24 if a in CHAMBRES else a.w // 2 - 1, b, "S", b.w // 2 - 1)


relier(escalier, "E", 8, vestiaire, "O", 7)
relier(pas_perdus, "O", 10, aile, "E", 8)
relier(aile, "O", 8, l_solange, "E", 6)
relier(aile, "N", 13, l_prison, "S", 11)
relier(aile, "S", 13, l_ombres, "N", 10)
relier(pas_perdus, "E", 10, greffe, "O", 8)
relier(greffe, "N", 12, buvette, "S", 12)
relier(greffe, "E", 8, archives, "O", 9)
relier(archives, "N", 14, lecture, "S", 12)
relier(buvette, "E", 7, l_montagne, "O", 6)
relier(buvette, "O", 7, l_jures, "E", 7)
suite(parvis, escalier, pas_perdus, pesee1, portraits, pesee2, terrasse, nuit)
suite(matin, ch1, robes, cour, pesee3, ch2, coulisses, antichambre, ch3, passerelle, etiquette, biblio, ch4, chapelle, l_angel, depot, allees, procedure, casier, toit)
suite(ch5, delib, verdict)
relier(pas_noirs, "O", 10, aile_noire, "E", 8)
relier(escalier_noir, "E", 8, greffe_noir, "O", 8)
suite(noir, pas_noirs, vestiaire_noir, escalier_noir, s_prison, s_soir, s_songe, s_ecole, s_montagne, s_village, sans_murs, jures_noir, refuge, pesee4, seuil, pretoire, montee, sous_coupole, coupole)
relier(descente, "E", 8, vide, "O", 9)
suite(silence, descente, parvis_m)
suite(banc, chemin, maison)

for c, d in ((pas_perdus, "gt_depose"), (pesee1, "pesee_gt1"), (portraits, "roc_gtro"), (pesee2, "pesee_gt2"), (cour, "gt_nox_cour"), (pesee3, "pesee_gt3"), (coulisses, "ombre_gtom"), (antichambre, "vu_gt_antichambre"), (passerelle, "egide_gteg"),
             (chapelle, "lampes_gt2"), (l_angel, "gt_raison"), (allees, "provoc_gtpv"), (procedure, "gt_procedure"), (casier, "gt_lampe"), (delib, "gt_delib"),
             (pas_noirs, "gt_placard"), (vestiaire_noir, "gt_flamme_1"), (s_prison, "ombre_gtoa"), (s_montagne, "lampes_gt3"), (sans_murs, "gt_flamme_2"), (jures_noir, "gt_nuit"), (pesee4, "pesee_gt4"), (pretoire, "gt_nox"), (descente, "gt_piece")):
    gate(c, "N", c.w // 2 - 1, d)

for c in CARTES:
    c.exterieur = False
    if c.nom in LIBRES: continue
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
    c.debut.append("au_chargement gt_%s_ev" % nom)
    ev("== gt_%s_ev\nsi_pas vu_gt_%s\nattendre 10\n%sdialogue gt_%s\n%sdrapeau vu_gt_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre gt_c_%s %d %d gt_coffre Sandwich de la Buvette" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "gt_barre_%s_ev" % tid)
    ev("== gt_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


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
    c[x + 3 if x < 14 else x - 3, 17] = "<"; c.l("panneau %d 17 gt_%s_panneau" % (x + 3 if x < 14 else x - 3, c.court)); c.voir(x + 3 if x < 14 else x - 3, 18, "panneau")
    NOM = {N_: "haut", S_: "bas", O_: "gauche", E_: "droite"}; pas = [NOM[d] for _, d in sol[1:]] + ["haut"]; t = []
    for q in pas:
        if t and t[-1][0] == q: t[-1][1] += 1
        else: t.append([q, 1])
    SOLUTIONS[c.nom] = (len(sol), len(court), ", ".join("%d %s" % (n, q) for q, n in t))
    ev("== %s\narreter_si regle_%s\ndrapeau regle_%s\ndialogue gt_%s_ok\nsauvegarder" % (evenement, ident, ident, c.court))



CARTES_L = {"c1": (ch1, 1), "c2": (ch2, 2), "c3": (ch3, 3), "c4": (ch4, 4), "c5": (ch5, 5)}


def chambre(c, sorte):
    """La Grande Chambre : la juge en haut, six chaises à droite, une table et un verre d'eau à gauche, la barre au milieu, le public en bas."""
    W, H = c.w, c.h; FIGEES.append(c.nom); c.ponts_resolus = {}
    c.rect(0, 0, W - 1, H - 1, "#"); c.rect(2, 2, W - 3, H - 3, "m"); c.rect(14, 7, 15, H - 3, ":"); c.rect(2, 9, W - 3, 9, "m")
    for x in (3, 7, 22, 26): c[x, 3] = "G" if sorte != 2 else "A"
    for x in (12, 13, 14, 15, 16, 17): c[x, 5] = "}"
    for y in (6, 8, 10): c[23, y] = c[25, y] = "W"
    for x in (4, 6): c[x, 8] = "}" if x == 4 else "W"
    for y in (13, 15):
        for x in list(range(4, 12, 2)) + list(range(18, 26, 2)): c[x, y] = "W"
    for x, y in ((2, 5), (27, 13), (2, 13), (27, 16), (2, 16)): c[x, y] = "l" if sorte != 2 else "A"
    if sorte == 4:
        for x in range(4, 26, 3): c[x, 11] = "l"
        for y in (4, 7, 12, 14): c[2, y] = c[27, y] = "l"
    if sorte in (6, 7): c[14, 10] = c[15, 10] = ":"
    c.taillages = [t for t in c.taillages]
    for t in c.taillages:                                                          # les passages traversent le mur
        if t[0] == "passage":
            _, x, y = t[:3]; dx, dy = (0, 1) if y == 0 else (0, -1) if y == H - 1 else (1, 0) if x == 0 else (-1, 0)
            for _k in range(3):
                if c[x, y] in "#lAG": c[x, y] = "m"
                x += dx; y += dy


for c, n in ((ch1, 1), (ch2, 2), (ch3, 3), (ch4, 4), (ch5, 5), (verdict, 6), (vide, 7)): chambre(c, n)


def barriere_nord(c, drapeau):
    """La porte du fond d'une chambre ne s'ouvre qu'une fois l'audience finie."""
    for x in (24, 25):
        for y in (0, 1): c[x, y] = "#" if y else c[x, y]
    cases = [(24, 1, "m"), (25, 1, "m")]
    for x, y, ch in cases: c.l("si %s tuile %d %d %s" % (drapeau, x, y, ch)); c.ouvrir.append((x, y, ch))
    c.ponts_resolus[drapeau] = cases


for c, d in ((ch1, "gt_a1"), (ch2, "gt_a2"), (ch3, "gt_a3"), (ch4, "gt_a4"), (ch5, "gt_a5")): barriere_nord(c, d)


# ---------------------------------------------------------------------------
# Les pesées : le pour et le contre. On garde un tirage où il y a peu de façons d'équilibrer, et où il faut toucher plusieurs poids
# ---------------------------------------------------------------------------
def pesee(c, ident, nb, scelles, graine, evenement):
    W, H = c.w, c.h; c.rect(0, 0, W - 1, H - 1, "#"); FIGEES.append(c.nom); c.rect(2, 2, W - 3, H - 3, "m")
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y = t[:3]; dx, dy = (0, 1) if y == 0 else (0, -1) if y == H - 1 else (1, 0) if x == 0 else (-1, 0)
            while c[x, y] == "#": c[x, y] = "m"; x += dx; y += dy
    r = random.Random(graine)
    while True:
        v = [r.randint(1, 9) for _ in range(nb)]; cote = [r.random() < .5 for _ in v]; sc = set(r.sample(range(nb), scelles))
        if sum(v) % 2 or len(set(v)) < nb - 2: continue
        sols = []
        for m in range(1 << nb):
            q = [bool(m >> i & 1) for i in range(nb)]
            if any(q[i] != cote[i] for i in sc): continue
            if sum(a if s else -a for a, s in zip(v, q)) == 0: sols.append([i for i in range(nb) if q[i] != cote[i]])
        if sols and len(sols) <= 2 + (nb > 6) * (nb - 5) and min(map(len, sols)) >= 2 + (nb > 6): break
    par = (nb + 1) // 2; X0 = (W - 1 - 4 * (par - 1)) // 2
    pos = [(X0 + 4 * (i % par) + (2 if i >= par and nb % 2 else 0), H // 2 - 2 + 4 * (i // par)) for i in range(nb)]
    c.l("pesee %s %s" % (ident, evenement))
    for i, (x, y) in enumerate(pos):
        c[x, y] = "_" if cote[i] else "$"; c.l("poids %d %d %d%s" % (x, y, v[i], " scelle" if i in sc else "")); c.voir(x, y + 1, "poids")
    for (x, y) in ((3, 2), (W - 4, 2), (3, H - 3), (W - 4, H - 3)): c[x, y] = "l"
    for (x, y) in ((2, 5), (W - 3, 5)): c[x, y] = "a"
    s = min(sols, key=len); SOLUTIONS[c.nom] = "toucher " + ", ".join("le %d (rangée %d, n° %d)" % (v[i], i // par + 1, i % par + 1) for i in sorted(s))


pesee(pesee1, "gt1", 5, 0, 11, "gt_pesee1_ev"); pesee(pesee2, "gt2", 6, 1, 12, "gt_pesee2_ev"); pesee(pesee3, "gt3", 7, 2, 13, "gt_pesee3_ev"); pesee(pesee4, "gt4", 8, 2, 14, "gt_pesee4_ev")
for k, c in enumerate((pesee1, pesee2, pesee3, pesee4), 1): une_fois(c, "pesee_%d" % k); ev("== gt_pesee%d_ev\nflash\n@@P%d@@dialogue gt_pesee_ok_%d\nsauvegarder" % (k, k, k))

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



soeurs(lecture, "gt1", 3, 3, 4, 81, "gt_soeurs1_ev"); soeurs(chapelle, "gt2", 4, 4, 5, 82, "gt_soeurs2_ev"); soeurs(s_montagne, "gt3", 5, 4, 7, 83, "gt_soeurs3_ev")
SOL_LAMPES = {k: SOLUTIONS.pop(k) for k in (lecture.nom, chapelle.nom, s_montagne.nom)}
REGLES = {}
regle(etiquette, "gt1", "d", 84, 5000, "gt_regle1_ev", 27); regle(s_village, "gt2", "t", 85, 5000, "gt_regle2_ev")
for c in (etiquette, s_village): REGLES[c.nom] = SOLUTIONS.pop(c.nom)
PLUIES = {}


def pavillon(c, n, pas, nb, graine):
    bords = [(x, y) for t in c.taillages if t[0] == "passage" for (x, y) in [(t[1], t[2])]]
    portes = {(x, y) for (cases, d, ch, _) in c.ponts_cond for (x, y) in cases}
    e0 = c.depart; mieux = None; W, H = c.w, c.h
    for essai in range(1500):
        r = random.Random(graine * 10000 + essai); g = [["#"] * W for _ in range(H)]
        for y in range(2, H - 2):
            for x in range(2, W - 2): g[y][x] = ","
        for (x, y) in bords:                                                   # l'entrée et la sortie
            dx, dy = (1 if x == 0 else -1 if x == W - 1 else 0), (1 if y == 0 else -1 if y == H - 1 else 0)
            for k in range(4): g[y + dy * k][x + dx * k] = ","
        for (x, y) in portes: g[y][x] = "#"
        garde = {(x + a, y + b) for (x, y) in bords for a in range(-3, 4) for b in range(-3, 4)}
        for _ in range(r.randint(8, 12)):                                      # des haies de bambous
            x, y = r.randrange(3, W - 3), r.randrange(3, H - 3); d = r.choice(((1, 0), (0, 1)))
            for k in range(r.randint(4, 8)):
                q = (x + d[0] * k, y + d[1] * k)
                if 2 <= q[0] < W - 2 and 2 <= q[1] < H - 2 and q not in garde: g[q[1]][q[0]] = "A"
        for _ in range(r.randint(2, 3)):                                       # des bassins
            x, y, w, h = r.randrange(4, W - 8), r.randrange(4, H - 6), r.randint(2, 4), r.randint(2, 3)
            for b in range(y, y + h):
                for a in range(x, x + w):
                    if (a, b) not in garde: g[b][a] = "r"
        for _ in range(r.randint(2, 4)):                                       # des galeries couvertes
            x, y = r.randrange(3, W - 9), r.randrange(3, H - 5); w, h = r.choice(((5, 2), (6, 2), (2, 5), (3, 3)))
            for b in range(y, min(H - 3, y + h)):
                for a in range(x, x + w):
                    if (a, b) not in garde and g[b][a] in ",A": g[b][a] = "m"
        libres = [(x, y) for y in range(3, H - 3) for x in range(3, W - 3) if g[y][x] == "," and (x, y) not in garde and sum(g[y + b][x + a] in ",m" for a, b in flamme.D4) >= 2]
        pres = [q for q in libres if 3 <= abs(q[0] - e0[0]) + abs(q[1] - e0[1]) <= 8]
        if not pres: continue
        foyer = r.choice(pres); L = {}
        for q in r.sample(libres, len(libres)):
            if len(L) == nb: break
            if all(abs(q[0] - p[0]) + abs(q[1] - p[1]) >= 7 for p in list(L) + [foyer]): L[q] = r.choice((3, 4, 4))
        if len(L) < nb: continue
        g[foyer[1]][foyer[0]] = "{"
        for q in L: g[q[1]][q[0]] = "u"
        for q, ray in L.items():                                               # la brume, autour de certaines lanternes : elle en cache l'accès
            if r.random() < .3: continue
            a0 = r.uniform(0, 6.28)
            for y in range(H):
                for x in range(W):
                    d2 = (x - q[0]) ** 2 + (y - q[1]) ** 2
                    if 1 < d2 <= ray * ray and g[y][x] == "," and (x, y) not in garde and (abs(d2 ** .5 - ray) < 1.2) and max(abs(x - foyer[0]), abs(y - foyer[1])) > 1: g[y][x] = "%"
        base = [l[:] for l in g]
        etapes, tout = flamme.allumer([l[:] for l in g], [foyer], L, pas, e0)
        if not tout: continue
        # tout reste accessible à la fin, et l'on ne marche dans aucun cul-de-sac inutile
        serres = sum(max(0, p - pas * .5) for _, _, p, _ in etapes); chaine = sum(s != foyer for _, s, _, _ in etapes); seuls = sum(v <= 2 for _, _, _, v in etapes)
        brume = sum(l.count("%") for l in base)
        note = serres * 1.2 + chaine * 4 + seuls * 2 + min(brume, 30) * .25
        if mieux is None or note > mieux[0]: mieux = (note, base, foyer, L, etapes)
    _, base, foyer, L, etapes = mieux
    for y in range(H):
        for x in range(W): c[x, y] = base[y][x]
    r = random.Random(graine * 77); cles = [(l, s, p) for l, s, p, _ in etapes]            # le décor, tant qu'il ne change rien à la solution
    for _ in range(420):
        x, y = r.randrange(2, W - 2), r.randrange(2, H - 2); d = r.choice("....aarlA")
        if c[x, y] != "," or any(c[x + a, y + b] in "u{%" for a in (-1, 0, 1) for b in (-1, 0, 1)) or any(abs(x - a) + abs(y - b) < 4 for a, b in bords): continue
        if d != "." and sum(base[y + b][x + a] in "#A" for a, b in flamme.D4) == 0 and r.random() < .75: continue
        c[x, y] = base[y][x] = d
        if d != "." and [(l, s, p) for l, s, p, _ in flamme.allumer([l[:] for l in base], [foyer], L, pas, e0)[0]] != cles: c[x, y] = base[y][x] = ","
    c.l("flamme gtf%d %d gt_feux_%d_ev" % (n, pas + 3, n), "foyer %d %d" % foyer, *("lanterne %d %d %d" % (*q, r) for q, r in L.items()))
    for q in [foyer] + list(L): c.voir(q[0], q[1], "lanterne")
    for y in range(H):
        for x in range(W):
            if base[y][x] == "%": c.ouvrir.append((x, y, ","))
    c.ponts_resolus = {}
    for (cases, d, ch, _) in c.ponts_cond:
        for (x, y) in cases: c.ouvrir.append((x, y, ch)); c.l("si %s tuile %d %d %s" % (d, x, y, ch))
        c.ponts_resolus.setdefault(d, []).extend((x, y, ch) for (x, y) in cases)
    PLUIES[c.nom] = (c, pas + 3, foyer, etapes)        # trois pas de marge : on n'allume pas toujours du meilleur côté
    ev("== gt_feux_%d_ev\nattendre 30\nflash\ndrapeau gt_flamme_%d\n%sdialogue gt_flamme_ok_%d\nsauvegarder\n@@SUITE%d@@" % (
        n, n, "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get("gt_flamme_%d" % n, [])), n, n))
pavillon(vestiaire_noir, 1, 9, 4, 86); pavillon(sans_murs, 2, 10, 6, 87)
FIGEES += [vestiaire_noir.nom, sans_murs.nom]


# =============================================================================
# Placements
# =============================================================================
def temoin(c, ident, x, y, d, sc, cond=""): pnj(c, ident, x, y, d, sc, cond=cond)


parvis.entree("terres", 14, 14, "haut"); parvis.depart = (14, 14); parvis.debut.append("au_chargement gt_arrivee_ev"); panneau(parvis, 18, 11, "<", "gt_plaque"); examiner(parvis, 10, 13, "I", "gt_retour_ev"); cristal(parvis, 19, 14)
une_fois(escalier, "escalier"); panneau(escalier, 17, 8, "Z", "gt_marche"); escalier.l("rencontre 8 11 gt_maillets")
une_fois(vestiaire, "vestiaire"); examiner(vestiaire, 13, 5, "G", "gt_robe_ev"); coffre(vestiaire, "vestiaire", 17, 10); vestiaire.l("rencontre 7 10 gt_robes")
une_fois(pas_perdus, "pas_perdus"); pnj(pas_perdus, "talon", 18, 9, "gauche", "gt_talon"); panneau(pas_perdus, 11, 12, ".", "gt_pas"); cristal(pas_perdus, 20, 14)
une_fois(aile, "aile"); panneau(aile, 16, 7, "<", "gt_registre_temoins"); aile.l("rencontre 8 12 gt_maillets")
une_fois(l_solange, "loge_solange"); pnj(l_solange, "solange", 10, 6, "droite", "gt_solange"); l_solange.l("pnj solange_fille P_HABITANTE 12 6 gauche parler gt_solange")
une_fois(l_prison, "loge_prison"); pnj(l_prison, "theodule", 9, 7, "droite", "gt_theodule"); pnj(l_prison, "ferrane", 14, 6, "bas", "gt_ferrane"); pnj(l_prison, "clavette", 8, 10, "haut", "gt_theodule")
une_fois(l_ombres, "loge_ombres"); pnj(l_ombres, "nuitee", 8, 6, "droite", "gt_nuitee"); pnj(l_ombres, "helio", 14, 6, "gauche", "gt_helio"); pnj(l_ombres, "lazare", 11, 8, "bas", "gt_lazare")
une_fois(greffe, "greffe"); pnj(greffe, "paraphe", 13, 7, "bas", "gt_paraphe_ev", genre="evenement"); panneau(greffe, 17, 9, "}", "gt_livre"); greffe.l("rencontre 8 12 gt_dossiers")
une_fois(buvette, "buvette"); pnj(buvette, "ciboulette", 13, 6, "bas", "gt_ciboulette"); panneau(buvette, 17, 7, "<", "gt_menu_buv"); coffre(buvette, "buvette", 9, 10)
une_fois(l_montagne, "loge_montagne"); pnj(l_montagne, "tobin", 8, 6, "droite", "gt_tobin"); pnj(l_montagne, "galine", 11, 5, "bas", "gt_galine"); pnj(l_montagne, "tampon", 14, 7, "gauche", "gt_tampon")
une_fois(l_jures, "loge_jures")
for i, x, y, d in (("zoe", 7, 6, "bas"), ("taillefer", 10, 5, "bas"), ("peutetre", 13, 5, "bas"), ("crieur", 16, 6, "bas"), ("sanprix", 18, 9, "gauche"), ("barnabe", 8, 10, "droite")): pnj(l_jures, "j_" + i, x, y, d, "gt_j_" + i)
une_fois(archives, "archives"); archives.l("rencontre 21 13 gt_dossiers"); archives.l("rencontre 9 6 gt_mix"); cristal(archives, 8, 14); coffre(archives, "archives", 22, 6)
une_fois(lecture, "archives_soeurs"); examiner(lecture, 13, 3, "n", "gt_article_ev")
une_fois(portraits, "portraits"); epreuve(portraits, "roc", "gtro", 16, 6, "A", (16, 7)); panneau(portraits, 10, 7, "G", "gt_portrait"); portraits.l("rencontre 23 11 gt_robes"); cristal(portraits, 8, 11)
une_fois(terrasse, "terrasse"); quelquun(terrasse, "karia_t", "P_KARIA", 14, 7, "haut", "gt_freres_ev", cond="si_pas gt_freres ", genre="evenement"); quelquun(terrasse, "elior_t", "P_ELIOR", 18, 10, "gauche", "gt_elior")
une_fois(nuit, "nuit"); quelquun(nuit, "leo_n", "P_LEO", 8, 7, "bas", "gt_nuit_leo"); quelquun(nuit, "noam_n", "P_NOAM", 17, 7, "gauche", "gt_nuit_noam"); examiner(nuit, 13, 5, "W", "gt_dormir_ev"); cristal(nuit, 8, 11)
matin.entree("nuit", 16, 14, "haut"); matin.depart = (16, 14); une_fois(matin, "matin"); cristal(matin, 22, 14)
for i, x, y, d in ((1, 10, 9, "droite"), (2, 21, 9, "gauche"), (3, 12, 15, "droite")): pnj(matin, "foule%d" % i, x, y, d, "gt_foule_%d" % i)
JURES = [("zoe", 24, 6), ("taillefer", 24, 7), ("peutetre", 24, 8), ("crieur", 24, 9), ("sanprix", 24, 10), ("barnabe", 24, 11)]
for c in CHAMBRES[:6]:                            # la juge, le jury, l'accusé, et quelques visages dans le public
    c.l("pnj balancine P_HABITANTE 15 4 bas parler gt_reprise"); quelquun(c, "nox", "P_NOX", 5, 9, "droite", "gt_silence_nox")
    for i, x, y in JURES:
        if c[x, y] not in "#W": pnj(c, "jj_" + i, x, y, "gauche", "gt_jure_muet")
    for k, (x, y) in enumerate(((9, 14), (19, 14))): pnj(c, "public%d" % k, x, y, "haut", "gt_public")
PRES = {1: (("theodule_c", 12, 11), ("solange_c", 18, 11)), 2: (("nuitee_c", 12, 11), ("lazare_c", 18, 11)), 3: (), 4: (("tobin_c", 12, 12), ("tampon_c", 18, 12)), 5: ()}
for c, n in ((ch1, 1), (ch2, 2), (ch3, 3), (ch4, 4), (ch5, 5)):
    for i, x, y in PRES[n]: pnj(c, i, x, y, "haut", "gt_public")
    examiner(c, 14, 8, "Z", "gt_aud%d_ev" % n); c[15, 8] = "Z"; c.l("examiner 15 8 gt_aud%d_ev" % n); cristal(c, 27, 9)
quelquun(ch3, "chaos_c", "P_CHAOS", 14, 7, "haut", "gt_chaos_barre", cond="si_pas gt_a3 "); c5 = ch5; c5.l("panneau 17 8 gt_dossier_come"); c5[17, 8] = "l"
ch1.debut.append("au_chargement gt_entree_ev"); ch3.debut.append("au_chargement gt_chaos_ev")
for c, n in ((ch2, 2), (ch4, 4), (ch5, 5)): une_fois(c, "chambre_%d" % n)
ch5.entree("nuit", 14, 16, "haut"); ch5.depart = (14, 16); verdict.debut.append("au_chargement gt_verdict_ev")
une_fois(robes, "couloir_robes"); panneau(robes, 17, 8, "G", "gt_robe_mur"); robes.l("rencontre 14 9 gt_robes"); cristal(robes, 8, 11)
une_fois(cour, "cour"); quelquun(cour, "nox_f", "P_NOX", 15, 7, "bas", "gt_nox_cour_ev", genre="evenement"); panneau(cour, 20, 10, "A", "gt_arbre"); coffre(cour, "cour", 9, 13)
une_fois(coulisses, "coulisse"); epreuve(coulisses, "ombre", "gtom", 14, 6, "v", (14, 7)); panneau(coulisses, 18, 9, "W", "gt_chaise"); coulisses.l("rencontre 8 11 gt_mix")
quelquun(antichambre, "chaos_a", "P_CHAOS", 10, 6, "bas", "gt_banquette", cond="si_pas gt_a3 "); une_fois(antichambre, "antichambre", apres="@@ANTI@@"); panneau(antichambre, 12, 5, "W", "gt_banquette")
une_fois(passerelle, "passerelle"); epreuve(passerelle, "egide", "gteg", 14, 7, "G", (14, 8)); passerelle.l("rencontre 20 11 gt_maillets"); cristal(passerelle, 8, 11)
une_fois(etiquette, "etiquette"); une_fois(biblio, "biblio"); panneau(biblio, 14, 7, "n", "gt_livre_loi"); biblio.l("rencontre 21 13 gt_dossiers"); biblio.l("rencontre 9 13 gt_mix"); coffre(biblio, "biblio", 22, 7)
une_fois(chapelle, "chapelle"); une_fois(l_angel, "loge_angel", apres="drapeau gt_raison\n@@RAISON@@"); quelquun(l_angel, "angel_l", "P_ANGEL_DEMON", 9, 7, "droite", "gt_angel_loge"); panneau(l_angel, 14, 7, "r", "gt_dossier_come")
une_fois(depot, "depot"); panneau(depot, 9, 9, "r", "gt_parapluies"); depot.l("rencontre 20 12 gt_dossiers"); cristal(depot, 20, 7)
une_fois(allees, "allees"); epreuve(allees, "provoc", "gtpv", 15, 7, "r", (15, 8)); allees.l("rencontre 8 12 gt_mix"); coffre(allees, "allees", 23, 13)
une_fois(procedure, "procedure_avant"); procedure.l("si_pas gt_procedure rencontre 15 8 gt_procedure gt_apres_procedure"); procedure.voir(15, 9, "boss"); cristal(procedure, 8, 13)
examiner(casier, 11, 5, "r", "gt_casier_ev")
une_fois(toit, "toit"); panneau(toit, 14, 6, "l", "gt_etoile"); examiner(toit, 18, 9, "I", "gt_dormir2_ev"); cristal(toit, 9, 10)
une_fois(delib, "delib"); examiner(delib, 12, 5, "I", "gt_delib_porte_ev"); panneau(delib, 16, 7, "G", "gt_delib_horloge")
# le noir
noir.entree("souffle", 13, 11, "haut"); noir.depart = (13, 11); une_fois(noir, "noir"); panneau(noir, 9, 9, "W", "gt_banc_noir"); cristal(noir, 18, 10)
une_fois(pas_noirs, "pas_noirs"); pnj(pas_noirs, "talon_n", 19, 9, "gauche", "gt_talon_noir"); pas_noirs.l("rencontre 11 14 gt_remous")
une_fois(aile_noire, "aile_noire"); pnj(aile_noire, "theodule_n", 11, 7, "bas", "gt_placard_ev", genre="evenement"); panneau(aile_noire, 15, 7, "*", "gt_balais"); aile_noire.l("rencontre 8 12 gt_regards")
for c, n in ((vestiaire_noir, "flamme_1"), (sans_murs, "flamme_2")): une_fois(c, n)
une_fois(escalier_noir, "escalier_noir"); pnj(escalier_noir, "nuitee_n", 17, 8, "gauche", "gt_nuitee_noir"); escalier_noir.l("rencontre 8 11 gt_remous"); cristal(escalier_noir, 9, 7)
une_fois(greffe_noir, "greffe_noir"); panneau(greffe_noir, 14, 7, "}", "gt_livre_noir"); coffre(greffe_noir, "greffe_noir", 18, 11)
une_fois(s_prison, "souv_prison"); epreuve(s_prison, "ombre", "gtoa", 14, 7, "v", (14, 8)); s_prison.l("rencontre 8 11 gt_regards")
une_fois(s_soir, "souv_soir"); pnj(s_soir, "helio_n", 11, 8, "droite", "gt_helio_noir"); cristal(s_soir, 19, 10); s_soir.l("rencontre 20 6 gt_remous")
une_fois(s_songe, "souv_songe"); panneau(s_songe, 17, 8, "W", "gt_oreiller"); s_songe.l("rencontre 9 11 gt_regards"); coffre(s_songe, "songe", 20, 12)
une_fois(s_ecole, "souv_ecole"); panneau(s_ecole, 14, 8, "}", "gt_banc_ecole"); cristal(s_ecole, 9, 10)
une_fois(s_montagne, "souv_montagne"); une_fois(s_village, "souv_village")
une_fois(jures_noir, "jures_noir"); jures_noir.l("si_pas gt_nuit rencontre 15 8 gt_nuit gt_apres_nuit"); jures_noir.voir(15, 9, "boss"); cristal(jures_noir, 9, 13)
for i, x, y, d in (("zoe", 11, 6, "bas"), ("taillefer", 13, 5, "bas"), ("peutetre", 18, 5, "bas"), ("crieur", 20, 6, "bas"), ("sanprix", 10, 9, "droite"), ("barnabe", 21, 9, "gauche")): pnj(jures_noir, "n_" + i, x, y, d, "gt_jure_non")
une_fois(refuge, "tous"); cristal(refuge, 20, 14); panneau(refuge, 19, 8, "}", "gt_t_dessin")
for i, x, y, d in (("solange", 8, 8, "droite"), ("clavette", 18, 9, "gauche"), ("plaideur", 10, 13, "haut"), ("barnabe", 14, 7, "bas")): pnj(refuge, "t_" + i, x, y, d, "gt_t_" + i)
une_fois(seuil, "seuil"); panneau(seuil, 15, 8, "W", "gt_the_seuil"); cristal(seuil, 7, 9)
une_fois(pretoire, "pretoire_avant"); pretoire.l("si_pas gt_nox rencontre 15 8 gt_nox gt_apres_nox"); pretoire.voir(15, 9, "boss")
une_fois(montee, "montee", avant="dialogue gt_fosse\n"); panneau(montee, 10, 11, "G", "gt_balustrade"); panneau(montee, 16, 6, "Z", "gt_marche_neuve"); cristal(montee, 18, 13); montee.l("rencontre 20 9 gt_regards")
une_fois(sous_coupole, "sous_coupole"); panneau(sous_coupole, 16, 7, "Z", "gt_crepes"); cristal(sous_coupole, 9, 9)
coupole.debut.append("au_chargement gt_coupole_ev"); coupole.l("si_pas gt_fini rencontre 15 8 gt_devoreur gt_apres_devoreur"); coupole.voir(15, 9, "boss")
# le matin
silence.entree("matin", 14, 12, "haut"); silence.depart = (14, 12); une_fois(silence, "silence"); quelquun(silence, "karia_s", "P_KARIA", 22, 12, "gauche", "gt_silence_karia"); quelquun(silence, "chaos_s", "P_CHAOS", 22, 10, "bas", "gt_silence_karia"); quelquun(silence, "angel_s", "P_ANGEL_DEMON", 9, 7, "bas", "gt_silence_angel"); panneau(silence, 15, 8, ".", "gt_cendre")
une_fois(descente, "descente"); panneau(descente, 11, 9, "Z", "gt_marche_posee")
une_fois(vide, "vide_", apres=""); pnj(vide, "paraphe_v", 12, 10, "droite", "gt_piece_ev", genre="evenement"); vide[14, 8] = vide[15, 8] = "Z"; vide.l("panneau 14 8 gt_barre_fin"); vide.l("panneau 15 8 gt_barre_fin")
une_fois(parvis_m, "parvis_matin"); examiner(parvis_m, 16, 5, "I", "gt_partir_ev"); cristal(parvis_m, 22, 15)
for i, x, y, d in (("balancine", 11, 8, "droite"), ("theodule", 21, 8, "gauche"), ("solange", 9, 12, "droite"), ("lazare", 23, 12, "gauche"), ("barnabe", 12, 15, "haut"), ("tobin", 20, 16, "haut"), ("jures", 17, 10, "gauche")): pnj(parvis_m, "p_" + i, x, y, d, "gt_p_" + i)
banc.entree("tribunal", 13, 12, "haut"); banc.depart = (13, 12); banc.debut.append("au_chargement gt_banc_ev"); panneau(banc, 14, 8, "}", "gt_banc_deja"); panneau(banc, 18, 8, "<", "gt_plaque_come")
une_fois(chemin, "chemin"); quelquun(chemin, "angel_c", "P_ANGEL_DEMON", 18, 7, "gauche", "gt_chemin_angel"); panneau(chemin, 11, 11, "a", "gt_fleurs"); cristal(chemin, 21, 10)
maison.debut.append("au_chargement gt_maison_ev"); cristal(maison, 20, 12)
for x in range(9, 19): maison[x, 8] = "}"
for i, p, x, y, d in (("leo", "P_LEO", 8, 7, "droite"), ("karia", "P_KARIA", 19, 7, "gauche"), ("chaos", "P_CHAOS", 10, 6, "bas"), ("angel", "P_ANGEL_DEMON", 16, 6, "bas")): quelquun(maison, "m_" + i, p, x, y, d, "gt_m_" + i)

# =============================================================================
# Événements
# =============================================================================
ev("== gt_arrivee_ev\nsi_pas gt_arrivee_vue\nattendre 20\ncinematique gtr_vue\ndialogue gt_arrivee\nfin_cinematique\ndialogue gt_arrivee_2\ndrapeau gt_arrivee_vue\nsauvegarder")
ev("== gt_retour_ev\ndialogue gt_retour\nchoix gtret 1 Retourner aux Terres sans Loi|Rester\narreter_si_pas choix_gtret\nflash\naller tsl_porte_tribunal tribunal")
ev("== gt_robe_ev\ndialogue_selon gt_robe gt_robe_deja gt_robe\narreter_si gt_robe\ndrapeau gt_robe\nobjet Robe de stagiaire\nsauvegarder")
ev("== gt_paraphe_ev\ndialogue_selon gt_depose gt_paraphe_deja gt_paraphe\narreter_si gt_depose\ndrapeau gt_depose\nsauvegarder")
ev("== gt_soeurs1_ev\nflash\ndialogue gt_soeurs_ok\nsauvegarder")
ev("== gt_soeurs2_ev\nflash\n@@S2@@dialogue gt_soeurs_ok_2\nsauvegarder")
ev("== gt_soeurs3_ev\nflash\n@@S3@@dialogue gt_soeurs_ok_3\nsauvegarder")
ev("== gt_article_ev\ndialogue_selon lampes_gt1 gt_article gt_article_ferme\narreter_si_pas lampes_gt1\ndrapeau gt_article\nsauvegarder")
ev("== gt_freres_ev\narreter_si gt_freres\ndialogue gt_freres\ndrapeau gt_freres\nsauvegarder")
ev("== gt_dormir_ev\ndialogue gt_dormir\nchoix gtdor 1 Dormir|Pas encore\narreter_si_pas choix_gtdor\nsauvegarder\nflash\nattendre 40\naller gtr_matin_proces nuit")
ev("== gt_entree_ev\nsi_pas vu_gt_chambre_1\nattendre 20\ncinematique gtr_entree\ndialogue gt_entree\nfin_cinematique\ndialogue gt_chambre\ndrapeau vu_gt_chambre_1\nsauvegarder")
ev("== gt_chaos_ev\nsi_pas vu_gt_chambre_3\nattendre 20\ndialogue gt_chambre_3\ncinematique gtr_chaos\ndialogue gt_chaos_cine\nfin_cinematique\ndrapeau vu_gt_chambre_3\nsauvegarder")
for n, tid, ph, pr in ((1, "evasion", 3, 1), (2, "ombres", 3, 2), (3, "volonte", 3, 1), (4, "montagne", 2, 1)):
    ev("== gt_aud%d_ev\narreter_si gt_a%d\ndialogue_selon vu_gt_aud%d gt_reprise gt_aud_%d\ndrapeau vu_gt_aud%d\ntemoignage %s %d %d\narreter_si_pas temoin_%s\nflash\ndialogue gt_aud_%d_fin\ndrapeau gt_a%d\n@@A%d@@sauvegarder" % (n, n, n, n, n, tid, ph, pr, tid, n, n, n))
ev("""== gt_aud5_ev
arreter_si gt_a5
dialogue_selon vu_gt_aud5 gt_reprise gt_aud_5
drapeau vu_gt_aud5
temoignage lampe 2 2
arreter_si_pas temoin_lampe
flash
dialogue gt_aud_5_fin
secousse 10
dialogue gt_aud_5_nox
dialogue gt_plaidoirie
dialogue gt_pl_1
choix gtpl1 1 Parler de lui|Parler d'eux
dialogue_selon choix_gtpl1 gt_pl_1a gt_pl_1b
choix gtpl2 1 Parler de Xavier|Parler de Côme
dialogue_selon choix_gtpl2 gt_pl_2a gt_pl_2b
dialogue gt_pl_3
dialogue gt_pl_nox
drapeau gt_a5
@@A5@@sauvegarder""")
ev("== gt_nox_cour_ev\ndialogue gt_nox_cour\ndrapeau gt_nox_cour\n@@COUR@@")
ev("== gt_apres_procedure\ndrapeau gt_procedure\n@@PROC@@dialogue gt_procedure_vaincue\nsauvegarder")
ev("""== gt_casier_ev
dialogue_selon gt_lampe gt_casier_deja gt_casier
arreter_si gt_lampe
cinematique gtr_lampe
dialogue gt_lampe_cine
dialogue gt_lampe_lettre
fin_cinematique
dialogue gt_lampe_apres
objet Déclaration de Seth
objet Lampe de Côme
drapeau gt_lampe
@@LAMPE@@sauvegarder""")
ev("== gt_dormir2_ev\ndialogue gt_dormir_2\nchoix gtdo2 1 Descendre|Rester encore un peu\narreter_si_pas choix_gtdo2\nsauvegarder\nflash\nattendre 40\naller gtr_chambre_5 nuit")
ev("== gt_delib_porte_ev\narreter_si gt_delib\ndialogue gt_delib_2\ndrapeau gt_delib\n@@DELIB@@sauvegarder")
ev("""== gt_verdict_ev
si_pas gt_souffle
attendre 20
dialogue gt_verdict_avant
cinematique gtr_verdict
dialogue gt_verdict
dialogue gt_verdict_barnabe
fin_cinematique
dialogue gt_verdict_juge
musique rien
attendre 30
cinematique gtr_noir
dialogue gt_noir_cine
fin_cinematique
secousse 40
drapeau gt_souffle
sauvegarder
flash
aller gtr_noir souffle""")
ev("== gt_placard_ev\ndialogue gt_theodule_noir\ndrapeau gt_placard\nsauvegarder")
ev("== gt_apres_nuit\ndrapeau gt_nuit\n@@NUIT@@dialogue gt_nuit_vaincue\nsauvegarder")
ev("== gt_apres_nox\ndrapeau gt_nox\nsecousse 30\n@@NOX@@dialogue gt_pretoire_apres\nsauvegarder")
ev("== gt_coupole_ev\nsi_pas vu_gt_coupole\nattendre 20\ndialogue gt_coupole\ncinematique gtr_coupole\ndialogue gt_coupole_cine\nfin_cinematique\ndrapeau vu_gt_coupole\nsauvegarder")
ev("""== gt_apres_devoreur
musique rien
dialogue gt_devoreur_vaincu
flash
secousse 30
dialogue gt_annule
cinematique gtr_fin
dialogue gt_fin_1
dialogue gt_fin_2
flash
cinematique gtr_cendre
dialogue gt_fin_3
attendre 40
cinematique gtr_main
dialogue gt_main_cine
attendre 30
fin_cinematique
drapeau gt_fini
sauvegarder
flash
aller gtr_silence matin""")
ev("== gt_piece_ev\ndialogue_selon gt_piece gt_vide_deja gt_vide\ndrapeau gt_piece\nsauvegarder")
ev("== gt_partir_ev\ndialogue gt_partir\nchoix gtpar 1 En route|Pas encore\narreter_si_pas choix_gtpar\nsauvegarder\nflash\naller gtr_banc tribunal")
ev("== gt_banc_ev\nsi_pas vu_gt_banc\nattendre 20\ncinematique gtr_banc\ndialogue gt_banc\nfin_cinematique\ndrapeau vu_gt_banc\nsauvegarder")
ev("== gt_maison_ev\nsi_pas c5_fini\nattendre 20\ndialogue gt_maison\ndrapeau c5_fini\ncinematique fin_chapitre_5\ndialogue gt_fin_chapitre\nfin_cinematique\nsauvegarder\nflash\naller gtr_maison fete")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@P%d@@" % k: ouvre(c, "pesee_gt%d" % k) for k, c in enumerate((pesee1, pesee2, pesee3, pesee4), 1)}
    S.update({"@@A%d@@" % k: ouvre(c, "gt_a%d" % k) for k, c in enumerate((ch1, ch2, ch3, ch4, ch5), 1)})
    S.update({"@@S2@@": ouvre(chapelle, "lampes_gt2"), "@@S3@@": ouvre(s_montagne, "lampes_gt3"), "@@ANTI@@": ouvre(antichambre, "vu_gt_antichambre"), "@@RAISON@@": ouvre(l_angel, "gt_raison"), "@@COUR@@": ouvre(cour, "gt_nox_cour"), "@@PROC@@": ouvre(procedure, "gt_procedure"),
              "@@LAMPE@@": ouvre(casier, "gt_lampe"), "@@DELIB@@": ouvre(delib, "gt_delib"), "@@NUIT@@": ouvre(jures_noir, "gt_nuit"), "@@NOX@@": ouvre(pretoire, "gt_nox"), "@@SUITE1@@": "", "@@SUITE2@@": ""})
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(57, "Chapitre 5, le Grand Tribunal", M["outil"])
    print("gtr :", n, "cartes")
    if "solutions" in sys.argv:
        for k, s in SOLUTIONS.items(): print("  -", k, ":", s)
        for k, s in SOL_LAMPES.items(): print("  -", k, ":", ", ".join("%d-%d" % q for q in s))
        for k, s in REGLES.items(): print("  -", k, ": %d carrefours (sans la règle : %d) : %s" % s)
        for c, pas, foyer, etapes in PLUIES.values(): print("  -", c.nom, ": foyer", foyer, ";", " ; ".join("%s depuis %s" % (l, s) for l, s, _, _ in etapes))

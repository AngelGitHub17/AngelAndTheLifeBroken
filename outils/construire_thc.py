#!/usr/bin/env python3
"""Chapitre 6 — MONDE 3 : le Théâtre du Ciel (cartes/thc_*.txt), 30 cartes.

De DidiKaria : le Théâtre, ce qui arrive à Angel, Élina qui essaie de le soigner, et les autres qui l'apprennent peu à peu (validés).
PROPOSITION (le reste) : la troupe, la pièce, l'ordre dans lequel chacun comprend, les combats et toutes les paroles.

Nouveau : la poursuite (ligne « poursuite », source/exploration.c) : un projecteur bouge, il faut rester dans sa lumière.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "thc_", "titre": "Chapitre 6", "lieu": "Théâtre du Ciel",
     "outil": "construire_thc.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="theatre", decor="AAa.", genre="foret"):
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
    c.l("%s %s %d %d th_%s_ev th_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("th_%s_ev" % ident, d, c, "th_%s_ok" % ident))



CH = []


def K(court, titre, w, h, genre="maison", decor="Al"):
    c = C(court, len(CH) + 1, titre, w, h, genre=genre, decor=decor); CH.append(c); return c


route = K("route", "La Route des affiches", 28, 18, "vallee", "<Al")
parvis = K("parvis", "Le Parvis", 32, 20, "vallee", "AIa")
foyer = K("foyer", "Le Grand Foyer", 32, 24, decor="Aal")
loges = K("loges", "Le Couloir des loges", 30, 16, decor="lar")
troupe = K("troupe", "La Loge de la troupe", 26, 16, decor="nn{")
pours1 = K("poursuite_1", "La Salle de répétition", 24, 18, decor="Z")
paradis = K("paradis", "Le Paradis", 30, 18, decor="WWl")
grenier = K("grenier", "Le Grenier aux pièces", 28, 18, decor="rrl")
decors = K("decors", "L'Atelier des décors", 30, 18, decor="ZZ*")
cintres = K("cintres", "Les Cintres", 28, 20, "vallee", "l")
costumes = K("costumes", "L'Atelier des costumes", 28, 16, decor="{{n")
accessoires = K("accessoires", "Les Accessoires", 28, 18, decor="}}r")
reserve = K("reserve", "La Réserve", 30, 20, decor="ZGG")
marches = K("marches", "Le Grand Escalier", 28, 20, decor="Aal")
coulisses = K("coulisses", "Les Coulisses", 28, 18, decor="G*r")
generale = K("generale", "Le Plateau, la nuit", 26, 18, decor="Z")
scene = K("scene", "La Première", 30, 18, decor="GZ")
loge = K("loge", "La Loge à l'étoile", 20, 14, decor="n")
couloir = K("couloir_nuit", "Le Couloir, la nuit", 30, 16, decor="lar")
infirmerie = K("infirmerie", "L'Infirmerie", 26, 16, decor="}l")
couture = K("couture", "La Dernière Lampe", 26, 16, decor="{{l")
dessous = K("dessous", "Les Dessous", 26, 20, decor="*")
fosse = K("fosse", "La Fosse d'orchestre", 28, 18, decor="WWl")
trappe = K("trappe", "La Trappe", 26, 16, decor="*ZZ")
toit = K("toit", "Le Toit", 28, 20, "vallee", "Il")
soir = K("soir", "Les Coulisses, le lendemain", 28, 18, decor="G*r")
plateau = K("plateau", "Le Plateau", 28, 18, decor="Z")
trou = K("trou", "Le Trou du souffleur", 30, 20, decor="GGv")
salle = K("salle", "La Salle", 32, 22, decor="WWWA")
perron = K("perron", "Le Perron", 32, 18, "vallee", "AIa")
assert len(CH) == 30, len(CH)


def suite(*cs):
    for a, b in zip(cs, cs[1:]): relier(a, "N", a.w // 2 - 1, b, "S", b.w // 2 - 1)


suite(route, parvis, foyer, marches, coulisses, generale, scene)
relier(foyer, "O", 11, loges, "E", 7); suite(loges, troupe, pours1, paradis, grenier)
relier(foyer, "E", 11, decors, "O", 8); suite(decors, cintres, costumes, accessoires, reserve)
suite(loge, couloir, infirmerie, couture, dessous, fosse, trappe, toit)
suite(soir, plateau, trou)
suite(salle, perron)
for c, d in ((foyer, "th_nord"), (pours1, "poursuite_th1"), (paradis, "ombre_thom"), (cintres, "egide_theg"), (generale, "poursuite_th2"), (loge, "source_thsrc"), (infirmerie, "th_sang"), (dessous, "lampes_th1"), (trappe, "provoc_thpv"), (plateau, "poursuite_th3")):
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
    c.debut.append("au_chargement th_%s_ev" % nom)
    ev("== th_%s_ev\nsi_pas vu_th_%s\nattendre 10\n%sdialogue th_%s\n%sdrapeau vu_th_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre th_c_%s %d %d th_coffre Chocolats glacés" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "th_barre_%s_ev" % tid)
    ev("== th_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


def quelquun(c, ident, perso, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s %s %d %d %s %s %s" % (cond, ident, perso, x, y, d, genre, sc))


def cristal(c, x, y):
    c[x, y] = "S"; c.voir(x, y + 1, "cristal")



FIGEES, SOLUTIONS = [], {}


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






# ---------------------------------------------------------------------------
# La poursuite : une scène dans le noir, une marque, et quelques morceaux de décor à contourner
# ---------------------------------------------------------------------------
def poursuite(c, n, pas, rythme, obstacles):
    FIGEES.append(c.nom); W, H = c.w, c.h
    c.rect(0, 0, W - 1, H - 1, "#"); c.rect(4, 3, W - 5, H - 4, "m")
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y = t[:3]; dy = 1 if y == 0 else -1
            while c[x, y] == "#": c[x, y] = "m"; y += dy
    for x, y, t in obstacles: c[x, y] = t
    for x in (4, W - 5):
        for y in range(3, H - 3): c[x, y] = "G"
    c[W // 2 - 1, H // 2] = "+"; c.voir(W // 2 - 1, H // 2, "marque")
    c.l("poursuite th%d th_poursuite%d_ev %d %d" % (n, n, pas, rythme)); une_fois(c, "poursuite_%d" % n if n == 1 else "generale" if n == 2 else "plateau")
    ev("== th_poursuite%d_ev\nflash\n@@P%d@@dialogue th_poursuite_ok_%d\nsauvegarder" % (n, n, n))


poursuite(pours1, 1, 16, 36, [(7, 5, "Z"), (16, 12, "Z")])
poursuite(generale, 2, 22, 30, [(8, 6, "Z"), (17, 6, "Z"), (8, 12, "Z"), (17, 12, "Z")])
poursuite(plateau, 3, 26, 28, [(8, 5, "Z"), (13, 5, "Z"), (19, 5, "Z"), (9, 12, "Z"), (18, 12, "Z")])
soeurs(dessous, "th1", 4, 4, 5, 64, "th_soeurs_ev")

# La loge à l'étoile : faite à la main. Un divan, une coiffeuse, une lampe
FIGEES.append(loge.nom); loge.rect(0, 0, 19, 13, "#"); loge.rect(5, 4, 14, 10, "m"); loge.rect(8, 6, 11, 9, ":")
for t in loge.taillages:
    if t[0] == "passage":
        _, x, y = t[:3]; dy = 1 if y == 0 else -1
        while loge[x, y] == "#": loge[x, y] = "m"; y += dy
for x, y, t in ((6, 4, "n"), (13, 4, "l"), (5, 4, "a"), (14, 9, "{"), (14, 4, "a"), (5, 9, "W"), (5, 10, "r")): loge[x, y] = t

# =============================================================================
# Placements
# =============================================================================
route.entree("escale", 13, 14, "haut"); route.depart = (13, 14); route.debut.append("au_chargement th_arrivee_ev"); panneau(route, 17, 9, "<", "th_affiche"); examiner(route, 9, 13, "<", "th_retour_ev"); cristal(route, 18, 12)
une_fois(parvis, "parvis"); pnj(parvis, "entracte", 12, 8, "droite", "th_entracte"); pnj(parvis, "rappel", 20, 9, "gauche", "th_rappel"); panneau(parvis, 18, 6, "<", "th_guichet"); parvis.l("rencontre 9 13 th_marionnettes")
une_fois(foyer, "foyer"); pnj(foyer, "rideau", 16, 9, "bas", "th_rideau_ev", genre="evenement"); panneau(foyer, 12, 7, "}", "th_miroir"); cristal(foyer, 21, 14)
une_fois(loges, "loges"); pnj(loges, "tirade", 12, 6, "bas", "th_tirade"); panneau(loges, 18, 6, "<", "th_etoile"); coffre(loges, "loges", 7, 9); loges.l("rencontre 20 10 th_costumes")
une_fois(troupe, "troupe"); pnj(troupe, "grandiloque", 11, 7, "droite", "th_grandiloque"); panneau(troupe, 16, 6, "n", "th_perruque"); cristal(troupe, 8, 10)
une_fois(paradis, "paradis"); epreuve(paradis, "ombre", "thom", 14, 6, "v", (14, 7)); panneau(paradis, 18, 9, "W", "th_banc"); paradis.l("rencontre 20 12 th_projecteurs"); cristal(paradis, 9, 12)
grenier.debut.append("au_chargement th_grenier_ev"); panneau(grenier, 10, 7, "r", "th_pages"); coffre(grenier, "grenier", 20, 11); cristal(grenier, 8, 11)
une_fois(decors, "decors"); pnj(decors, "poulie", 13, 7, "bas", "th_poulie"); panneau(decors, 18, 8, "Z", "th_foret"); decors.l("rencontre 21 12 th_marionnettes"); cristal(decors, 8, 12)
une_fois(cintres, "cintres"); epreuve(cintres, "egide", "theg", 13, 7, "A", (13, 8)); panneau(cintres, 18, 9, "l", "th_lune"); cintres.l("rencontre 8 13 th_projecteurs")
une_fois(costumes, "costumes"); pnj(costumes, "paillette", 11, 6, "droite", "th_paillette"); panneau(costumes, 17, 6, "{", "th_neuvieme"); coffre(costumes, "costumes", 21, 10); cristal(costumes, 8, 10)
une_fois(accessoires, "accessoires"); pnj(accessoires, "babiole", 12, 7, "bas", "th_babiole"); panneau(accessoires, 17, 8, "}", "th_pommes"); accessoires.l("rencontre 20 11 th_mix")
une_fois(reserve, "reserve"); reserve.l("si_pas th_toile rencontre 14 8 th_decor th_apres_decor"); reserve.voir(14, 9, "boss"); cristal(reserve, 20, 13); coffre(reserve, "reserve", 8, 13)
une_fois(marches, "marches"); panneau(marches, 17, 9, "a", "th_vase"); marches.l("rencontre 9 7 th_mix"); cristal(marches, 8, 13)
une_fois(coulisses, "coulisses"); quelquun(coulisses, "karia_c", "P_KARIA", 11, 7, "droite", "th_c_karia"); quelquun(coulisses, "angel_c", "P_ANGEL_DEMON", 17, 8, "gauche", "th_c_angel"); panneau(coulisses, 10, 11, "<", "th_c_marque"); cristal(coulisses, 19, 12)
scene.debut.append("au_chargement th_scene_ev")

loge.entree("scene", 9, 9, "haut"); loge.depart = (9, 9); une_fois(loge, "loge"); loge[12, 6] = "V"; loge.l("source thsrc 12 6 th_thsrc_ev th_angel_lit"); loge.voir(11, 6, "divan"); cristal(loge, 13, 9)
une_fois(couloir, "couloir_nuit"); quelquun(couloir, "noam_n", "P_NOAM", 12, 7, "bas", "th_noam"); panneau(couloir, 18, 6, "}", "th_fard"); couloir.l("rencontre 21 10 th_costumes")
une_fois(infirmerie, "infirmerie"); pnj(infirmerie, "tisane", 9, 6, "bas", "th_tisane"); quelquun(infirmerie, "karia_i", "P_KARIA", 14, 6, "bas", "th_karia_ev", genre="evenement"); panneau(infirmerie, 17, 8, "}", "th_bocaux"); cristal(infirmerie, 8, 10)
une_fois(couture, "couture"); panneau(couture, 13, 6, "{", "th_ourlet"); quelquun(couture, "elior_c", "P_ELIOR", 15, 7, "gauche", "th_elior_ev", genre="evenement"); cristal(couture, 8, 10)
une_fois(dessous, "dessous"); panneau(dessous, 21, 16, "r", "th_rampe")
une_fois(fosse, "fosse"); quelquun(fosse, "kael_f", "P_KAEL", 13, 7, "bas", "th_carnet"); panneau(fosse, 17, 8, "}", "th_pupitre"); fosse.l("rencontre 20 12 th_mix"); cristal(fosse, 8, 12)
une_fois(trappe, "trappe"); epreuve(trappe, "provoc", "thpv", 12, 5, "*", (12, 6)); panneau(trappe, 17, 8, "Z", "th_confettis"); cristal(trappe, 8, 10)
toit.debut.append("au_chargement th_toit_ev"); panneau(toit, 17, 8, "I", "th_girouette"); examiner(toit, 13, 5, "l", "th_descendre_ev")

soir.entree("toit", 13, 14, "haut"); soir.depart = (13, 14); une_fois(soir, "soir", apres="sauvegarder\n"); pnj(soir, "grandiloque_s", 9, 8, "droite", "th_grandiloque"); pnj(soir, "paillette_s", 18, 7, "gauche", "th_s_paillette"); quelquun(soir, "chaos_s", "P_CHAOS", 11, 6, "bas", "th_s_chaos"); panneau(soir, 17, 11, "<", "th_s_marque"); cristal(soir, 9, 12)
trou.debut.append("au_chargement th_trou_ev"); trou.l("si_pas th_fini rencontre 14 8 th_rideau th_apres_rideau"); trou.voir(14, 9, "boss"); cristal(trou, 9, 14)
salle.entree("trou", 15, 18, "haut"); salle.depart = (15, 18); une_fois(salle, "salle", apres="sauvegarder\n"); cristal(salle, 22, 15); panneau(salle, 12, 9, "W", "th_programme")
for i, x, y, d, sc in (("rappel", 11, 12, "droite", "th_a_rappel"), ("murmure", 15, 6, "bas", "th_a_murmure"), ("rideau", 20, 8, "gauche", "th_a_rideau"), ("tirade", 20, 13, "gauche", "th_a_tirade")): pnj(salle, i + "_a", x, y, d, sc)
une_fois(perron, "perron", apres="sauvegarder\n"); perron.entree("maison", 15, 12, "bas"); quelquun(perron, "karia_f", "P_KARIA", 11, 8, "droite", "th_karia_fin"); quelquun(perron, "elina_f", "P_ELINA", 20, 8, "gauche", "th_elina_fin"); panneau(perron, 18, 7, "<", "th_liste"); examiner(perron, 9, 12, "<", "th_ruelle_ev"); examiner(perron, 15, 5, "l", "th_porte_suivante_ev"); cristal(perron, 21, 12)

# =============================================================================
# Événements
# =============================================================================
ev("== th_arrivee_ev\nsi_pas th_arrivee_vue\nattendre 20\ncinematique thc_vue\ndialogue th_arrivee\nfin_cinematique\ndialogue th_arrivee_2\ndrapeau th_arrivee_vue\nsauvegarder")
ev("== th_retour_ev\ndialogue th_retour\nchoix thret 1 Redescendre|Rester\narreter_si_pas choix_thret\nflash\naller pqt_escale theatre")
ev("== th_rideau_ev\narreter_si th_nord\ndialogue_selon th_directrice th_rideau_rappel th_rideau\ndrapeau th_directrice\narreter_si_pas th_manuscrit\narreter_si_pas th_toile\nflash\ndialogue th_rideau_ok\ndrapeau th_nord\n@@NORD@@sauvegarder")
ev("== th_grenier_ev\nsi_pas th_manuscrit\nattendre 20\ndialogue th_grenier\nattendre 20\ndialogue th_texte\ndrapeau th_manuscrit\nobjet Manuscrit\nsauvegarder")
ev("== th_apres_decor\ndialogue th_decor_vaincu\ndrapeau th_toile\nobjet Toile de fond\nsauvegarder")
# La première : Angel change de forme, et ne peut plus revenir (DidiKaria)
ev("== th_scene_ev\nattendre 20\ndialogue th_premiere\ncinematique thc_scene\ndialogue th_scene_cine\nmusique rien\nattendre 40\ncinematique thc_chute\ndialogue th_chute_cine\nattendre 30\nangel_bloquer\nperdre P_ANGEL_ANGE P_KAEL\nfin_cinematique\naller thc_loge scene")
ev("== th_soeurs_ev\nflash\n@@SOEURS@@dialogue th_soeurs_ok\nsauvegarder")
ev("== th_karia_ev\ndialogue_selon th_sang th_karia_apres th_karia\narreter_si th_sang\ncinematique thc_sang\ndialogue th_sang_cine\nfin_cinematique\ndialogue th_karia_apres\ndrapeau th_sang\n@@SANG@@sauvegarder")
ev("== th_elior_ev\ndialogue th_ourlet")
ev("== th_toit_ev\nsi_pas th_debout\nattendre 20\ndialogue th_toit\ncinematique thc_toit\ndialogue th_toit_cine\nattendre 30\nfin_cinematique\ndialogue th_conseil\ngroupe_ajouter P_ANGEL_ANGE\ndrapeau th_debout\nsauvegarder")
ev("== th_descendre_ev\narreter_si_pas th_debout\nchoix thdes 1 Aller dormir|Rester un peu\narreter_si_pas choix_thdes\nsauvegarder\nflash\nattendre 30\naller thc_soir toit")
ev("== th_trou_ev\nsi_pas vu_th_trou\nattendre 20\ndialogue th_trou\ndrapeau vu_th_trou")
ev("== th_apres_rideau\nmusique rien\ndialogue th_rideau_vaincu\nflash\ncinematique thc_acte\ndialogue th_acte5\ncinematique thc_couture\ndialogue th_couture_cine\ncinematique thc_salut\ndialogue th_salut_cine\nattendre 60\ndrapeau th_fini\nfin_cinematique\naller thc_salle trou")
ev("== th_ruelle_ev\ndialogue pq_ruelle\nchoix thrue 1 Rentrer à la maison|Rester ici\narreter_si_pas choix_thrue\nflash\naller gtr_maison fete")
perron.entree("foret", 15, 7, "bas")
ev("== th_porte_suivante_ev\ndialogue th_porte_suivante\nchoix thfor 1 Entrer dans la forêt|Pas encore\narreter_si_pas choix_thfor\nflash\naller bla_oree perron")
for k, ou in ((4, "thc_route escale"), (5, "thc_perron maison")): ev("== c6_repartir_%d_ev\ndialogue c6_repartir\nchoix c6rep 1 On repart|On reste un peu\narreter_si_pas choix_c6rep\nflash\naller %s" % (k, ou))


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    ev("== th_thsrc_ev\ndialogue th_thsrc_ok\ncinematique thc_soin\ndialogue th_soin_cine\nattendre 40\nfin_cinematique\ndialogue th_reveil\n%ssauvegarder" % ouvre(loge, "source_thsrc"))
    S = {"@@NORD@@": ouvre(foyer, "th_nord"), "@@SOEURS@@": ouvre(dessous, "lampes_th1"), "@@SANG@@": ouvre(infirmerie, "th_sang")}
    S.update({"@@P%d@@" % k: ouvre(c, "poursuite_th%d" % k) for k, c in enumerate((pours1, generale, plateau), 1)})
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(60, "Chapitre 6, le Théâtre du Ciel", M["outil"])
    print("thc :", n, "cartes")
    if "solutions" in sys.argv:
        for k, s in SOLUTIONS.items(): print("  -", k, ":", s)

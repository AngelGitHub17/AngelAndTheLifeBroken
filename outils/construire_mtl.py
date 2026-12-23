#!/usr/bin/env python3
"""Chapitre 5 — MONDE 6 : la Montagne des Lampes (cartes/mtl_*.txt), 30 cartes.

De DidiKaria : Léo (l'élève) manque de mourir ; Élina guérit et revient au combat pour l'aider (validé) ; la mort de Xavier (chapitre 4).
PROPOSITION (le reste) : la montagne, ses veilleurs, l'enquête, la Main restée et toutes les paroles.

Nouveau : les lampes sœurs (ligne « lampes », source/exploration.c), et le cœur à tenir (« coeur », source/coeur.c).
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "mtl_", "titre": "Chapitre 5 — Monde 6", "lieu": "Montagne des Lampes",
     "outil": "construire_mtl.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="lampes", decor="AAa.", genre="foret"):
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
    c.l("%s %s %d %d mt_%s_ev mt_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("mt_%s_ev" % ident, d, c, "mt_%s_ok" % ident))


pied = C("pied", 1, "Le Pied de la montagne", 26, 18, genre="vallee", decor="Aa.")
refuge = C("refuge", 2, "Le Refuge des veilleurs", 32, 22, genre="vallee", decor="Aa.l")
atelier = C("atelier", 3, "L'Atelier des lampes", 24, 16, genre="maison", decor="n{l")
soupe = C("soupe", 4, "Chez Galine", 24, 16, genre="maison", decor="}}{")
sentier = C("sentier", 5, "Le Sentier des mille lampes", 28, 20, decor="llA")
soeurs1 = C("soeurs_1", 6, "Les Lampes sœurs", 26, 18, genre="maison")
cairns = C("cairns", 7, "Le Champ des cairns", 30, 20, genre="vallee", decor="aaA")
cabane = C("cabane", 8, "La Cabane du veilleur", 24, 16, genre="maison", decor="{}W")
inspecteur = C("inspecteur", 9, "Le Bureau de l'inspecteur", 24, 16, genre="maison", decor="n}{")
corniche = C("corniche", 10, "La Corniche", 28, 18, genre="vallee", decor="Gl")
tunnel = C("tunnel", 11, "L'Entrée de la montagne", 26, 18, genre="maison", decor="rl{")
croisee = C("croisee", 12, "La Croisée des lampes", 28, 18, genre="maison")
etais = C("etais", 13, "La Galerie des étais", 28, 18, genre="maison", decor="r")
casques = C("casques", 14, "La Chapelle des casques", 24, 16, genre="maison", decor="nnl")
glaces = C("glaces", 15, "La Salle des glaces", 28, 18, genre="maison", decor="GGG")
puits = C("puits", 16, "Le Puits", 26, 18, genre="maison", decor="rl")
crochet = C("crochet", 17, "Le Dernier Crochet", 26, 16, genre="maison", decor="lr")
plafond = C("plafond", 18, "Le Plafond étoilé", 28, 20, genre="maison")
eboulis = C("eboulis", 19, "La Salle bouchée", 28, 18, genre="maison", decor="rr")
longue = C("longue", 20, "La Longue Galerie", 26, 20, genre="maison", decor="l")
rochers = C("rochers", 21, "Les Rochers", 26, 16, genre="maison", decor="rrl")
tenu = C("tenu", 22, "Là où il a tenu", 26, 16, genre="maison", decor="r")
noir = C("noir", 23, "Le Noir", 30, 22, genre="maison", decor="r")
main_ = C("main", 24, "La Paume", 30, 20, genre="maison", decor="rG")
jour = C("jour", 25, "La Sortie", 26, 18, genre="vallee", decor="A.r")
montee = C("montee", 26, "La Montée", 28, 20, decor="lA.")
perce = C("perce_neige", 27, "Le Champ des perce-neige", 28, 18, genre="vallee", decor="...")
couronne = C("couronne", 28, "La Grande Couronne", 28, 20, genre="maison")
sommet = C("sommet", 29, "Le Sommet", 30, 20, genre="vallee", decor="ll.")
col = C("col", 30, "Le Col", 28, 18, genre="vallee", decor="a.l")

relier(pied, "N", 12, refuge, "S", 15)
relier(refuge, "O", 10, atelier, "E", 7)
relier(refuge, "E", 10, soupe, "O", 7)
relier(refuge, "N", 15, sentier, "S", 13)
relier(sentier, "N", 13, soeurs1, "S", 12)
relier(soeurs1, "N", 12, cairns, "S", 14)
relier(cairns, "O", 9, cabane, "E", 7)
relier(cairns, "E", 9, inspecteur, "O", 7)
relier(cairns, "N", 14, corniche, "S", 13)
relier(corniche, "N", 13, tunnel, "S", 12)
relier(tunnel, "N", 12, croisee, "S", 13)
relier(croisee, "O", 8, etais, "E", 8)
relier(croisee, "E", 8, casques, "O", 7)
relier(croisee, "N", 13, glaces, "S", 13)
relier(glaces, "N", 13, puits, "S", 12)
relier(puits, "N", 12, crochet, "S", 12)
relier(crochet, "N", 12, plafond, "S", 13)
relier(plafond, "N", 13, eboulis, "S", 13)
relier(eboulis, "N", 13, longue, "S", 12)
relier(longue, "N", 12, rochers, "S", 12)
relier(tenu, "N", 12, main_, "S", 14)
relier(jour, "N", 12, montee, "S", 13)
relier(montee, "N", 13, perce, "S", 13)
relier(perce, "N", 13, couronne, "S", 13)
relier(couronne, "N", 13, sommet, "S", 14)
relier(sommet, "N", 14, col, "S", 13)

gate(refuge, "N", 15, "mt_lampes")
gate(soeurs1, "N", 12, "lampes_mt1")
gate(corniche, "N", 13, "egide_mteg")
gate(croisee, "O", 8, "lampes_mt2")
gate(croisee, "E", 8, "lampes_mt2")
gate(croisee, "N", 13, "mt_rapport")
gate(glaces, "N", 13, "brasero_mtbr")
gate(puits, "N", 12, "ombre_mtom")
gate(crochet, "N", 12, "mt_tobin")
gate(plafond, "N", 13, "lampes_mt3")
gate(eboulis, "N", 13, "mt_eboulis_vaincu")
gate(tenu, "N", 12, "elina_guerie")
gate(montee, "N", 13, "source_mtsr")
gate(couronne, "N", 13, "lampes_mt4")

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
    c.debut.append("au_chargement mt_%s_ev" % nom)
    ev("== mt_%s_ev\nsi_pas vu_mt_%s\nattendre 10\n%sdialogue mt_%s\n%sdrapeau vu_mt_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre mt_c_%s %d %d mt_coffre Chocolat des veilleurs" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "mt_barre_%s_ev" % tid)
    ev("== mt_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


def quelquun(c, ident, perso, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s %s %d %d %s %s %s" % (cond, ident, perso, x, y, d, genre, sc))


def cristal(c, x, y):
    c[x, y] = "S"; c.voir(x, y + 1, "cristal")


# ---------------------------------------------------------------------------
# Les lampes sœurs : une grille, un pas de trois cases ; on part de « toutes allumées » et on en touche quelques-unes
# ---------------------------------------------------------------------------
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


soeurs(soeurs1, "mt1", 3, 3, 3, 61, "mt_soeurs1_ev")
soeurs(croisee, "mt2", 4, 3, 4, 62, "mt_soeurs2_ev")
soeurs(plafond, "mt3", 4, 4, 4, 63, "mt_soeurs3_ev")
soeurs(couronne, "mt4", 5, 3, 6, 64, "mt_soeurs4_ev")

# =============================================================================
# Placements
# =============================================================================
pied.entree("ecole", 13, 11, "haut"); pied.depart = (13, 11); pied.debut.append("au_chargement mt_arrivee_ev"); panneau(pied, 17, 8, "<", "mt_plaque"); examiner(pied, 9, 9, "Z", "mt_retour_ev")
une_fois(refuge, "refuge")
for (x, y) in [(8, 6), (12, 5), (20, 5), (24, 7), (7, 15), (12, 16), (21, 16), (25, 14)]:
    if refuge[x, y] in ",.:": refuge[x, y] = "I"; refuge.voir(x, y + 1, "maison")
pnj(refuge, "neve", 12, 11, "droite", "mt_neve", cond="si_pas mt_fini "); pnj(refuge, "nino", 20, 9, "gauche", "mt_nino", cond="si_pas mt_fini "); cristal(refuge, 18, 13)
for (i, x, y, d, sc) in (("tobin3", 12, 9, "droite", "mt_v_tobin"), ("galine2", 19, 8, "gauche", "mt_v_galine"), ("nino2", 21, 12, "gauche", "mt_v_nino"), ("tampon2", 11, 13, "droite", "mt_v_tampon"), ("neve2", 17, 7, "bas", "mt_v_neve")): pnj(refuge, i, x, y, d, sc, cond="si mt_fini ")
pnj(atelier, "tobin", 12, 6, "bas", "mt_lampes_ev", cond="si_pas mt_fini ", genre="evenement"); une_fois(atelier, "atelier_"); panneau(atelier, 16, 8, "}", "mt_etabli")
une_fois(soupe, "soupe"); pnj(soupe, "galine", 12, 6, "bas", "mt_galine", cond="si_pas mt_fini "); panneau(soupe, 17, 7, "}", "mt_bol"); coffre(soupe, "soupe", 7, 10)
une_fois(sentier, "sentier"); panneau(sentier, 17, 9, "l", "mt_mots"); panneau(sentier, 9, 11, "l", "mt_mots_2"); sentier.l("rencontre 20 13 mt_neiges")
une_fois(soeurs1, "soeurs_1"); pnj(soeurs1, "rosalie", 18, 15, "gauche", "mt_soeurs_1")
une_fois(cairns, "cairns"); pnj(cairns, "rosalie2", 17, 9, "gauche", "mt_rosalie"); panneau(cairns, 11, 12, "a", "mt_cairn"); cristal(cairns, 20, 12); cairns.l("rencontre 9 7 mt_neiges")
une_fois(cabane, "cabane"); pnj(cabane, "anselme", 11, 6, "bas", "mt_anselme"); panneau(cabane, 16, 7, "{", "mt_poele"); coffre(cabane, "cabane", 7, 10)
une_fois(inspecteur, "inspecteur"); pnj(inspecteur, "tampon", 12, 5, "bas", "mt_rapport_0", cond="si_pas mt_rapport "); pnj(inspecteur, "tampon3", 12, 5, "bas", "mt_rapport_deja", cond="si mt_rapport "); examiner(inspecteur, 12, 7, "Z", "mt_barre_rapport_ev"); panneau(inspecteur, 17, 7, "n", "mt_formulaire")
une_fois(corniche, "corniche"); epreuve(corniche, "egide", "mteg", 14, 7, "G", (14, 8)); panneau(corniche, 20, 9, "<", "mt_vue"); corniche.l("rencontre 8 11 mt_neiges")
une_fois(tunnel, "tunnel"); panneau(tunnel, 17, 7, "<", "mt_casque_mur"); cristal(tunnel, 8, 11); tunnel.l("rencontre 18 11 mt_suies")
une_fois(croisee, "croisee")
une_fois(etais, "etais"); examiner(etais, 14, 7, "Z", "mt_bois_ev"); etais.l("rencontre 9 11 mt_suies"); coffre(etais, "etais", 20, 12)
une_fois(casques, "casques"); panneau(casques, 12, 6, "n", "mt_lunettes"); cristal(casques, 16, 9)
une_fois(glaces, "glaces"); epreuve(glaces, "brasero", "mtbr", 14, 6, "G", (14, 7)); panneau(glaces, 9, 8, "G", "mt_reflet"); glaces.l("rencontre 20 11 mt_mix")
une_fois(puits, "puits"); epreuve(puits, "ombre", "mtom", 13, 6, "v", (13, 7)); puits.l("rencontre 8 11 mt_mortes"); coffre(puits, "puits", 19, 11)
une_fois(crochet, "crochet"); pnj(crochet, "tobin2", 11, 5, "bas", "mt_tobin_apres", cond="si mt_tobin "); pnj(crochet, "tobin4", 11, 5, "bas", "mt_barre_tobin_ev", cond="si_pas mt_tobin ", genre="evenement"); panneau(crochet, 13, 6, "l", "mt_tobin_avant_deja"); cristal(crochet, 19, 10)
une_fois(plafond, "plafond"); panneau(plafond, 24, 16, "G", "mt_eclat")
une_fois(eboulis, "salle_eboulis"); eboulis.l("si_pas mt_eboulis_vaincu rencontre 14 8 mt_eboulis mt_apres_eboulis"); eboulis.voir(14, 9, "boss"); cristal(eboulis, 8, 12)
une_fois(longue, "longue"); panneau(longue, 17, 10, "Z", "mt_nom")
rochers.debut.append("au_chargement mt_rochers_ev")
tenu.entree("porte", 13, 11, "haut"); tenu.depart = (13, 11); tenu.debut.append("au_chargement mt_tenu_ev"); tenu.debut.append("si mt_flamme si_pas elina_guerie au_chargement mt_coeur_ev"); panneau(tenu, 10, 7, "Z", "mt_tenu_apres"); panneau(tenu, 16, 7, "}", "mt_grimoire"); cristal(tenu, 19, 10)
noir.entree("tenu", 15, 19, "haut"); noir.depart = (15, 19); noir.debut.append("au_chargement mt_noir_ev"); panneau(noir, 9, 15, "r", "mt_noir_1"); panneau(noir, 21, 13, "Z", "mt_noir_2"); panneau(noir, 10, 8, "r", "mt_noir_3"); examiner(noir, 15, 4, "l", "mt_flamme_ev")
une_fois(main_, "main_avant"); main_.l("si_pas mt_main rencontre 15 8 mt_main mt_apres_main"); main_.voir(15, 9, "boss")
jour.entree("dehors", 13, 11, "haut"); jour.depart = (13, 11); une_fois(jour, "jour"); panneau(jour, 9, 9, "r", "mt_leo_dos"); cristal(jour, 17, 10)
une_fois(montee, "montee"); epreuve(montee, "source", "mtsr", 14, 7, "G", (14, 8)); panneau(montee, 9, 11, "<", "mt_anselme_2"); montee.l("rencontre 20 12 mt_neiges")
une_fois(perce, "perce"); panneau(perce, 13, 8, ".", "mt_perce_2"); coffre(perce, "perce", 20, 11)
une_fois(couronne, "couronne"); pnj(couronne, "rosalie3", 9, 17, "droite", "mt_rosalie_2")
sommet.debut.append("au_chargement mt_sommet_ev"); panneau(sommet, 15, 7, "l", "mt_lampe_haute"); examiner(sommet, 20, 10, "Z", "mt_descendre_ev")
refuge.entree("matin", 17, 11, "haut"); refuge.debut.append("si mt_fini au_chargement mt_veillee_ev"); examiner(refuge, 24, 11, "Z", "mt_remonter_ev")
col.entree("terres", 14, 9, "bas"); une_fois(col, "porte"); panneau(col, 9, 9, "<", "mt_borne_col"); examiner(col, 14, 6, "Z", "mt_porte_suivante_ev"); cristal(col, 18, 10)

# =============================================================================
# Événements
# =============================================================================
ev("== mt_arrivee_ev\nsi_pas mt_arrivee_vue\nattendre 20\ncinematique mtl_vue\ndialogue mt_arrivee\nfin_cinematique\ndialogue mt_arrivee_2\ndrapeau mt_arrivee_vue\nsauvegarder")
ev("== mt_retour_ev\ndialogue mt_retour\nchoix mtret 1 Retourner à l'école|Rester\narreter_si_pas choix_mtret\nflash\naller jad_cour_present montagne")
ev("== mt_lampes_ev\ndialogue_selon mt_lampes mt_tobin_deja mt_tobin_atelier\narreter_si mt_lampes\ndrapeau mt_lampes\nobjet Lampes des veilleurs\nsauvegarder")
for k in range(1, 5): ev("== mt_soeurs%d_ev\nflash\n@@S%d@@dialogue mt_soeurs_ok_%d\nsauvegarder" % (k, k, k))
ev("== mt_bois_ev\ndialogue_selon mt_bois mt_bois_deja mt_bois\narreter_si mt_bois\ndrapeau mt_bois\nobjet Relevé de Noam\nsauvegarder")
ev("""== mt_barre_rapport_ev
dialogue_selon mt_rapport mt_rapport_deja mt_rapport_vide
arreter_si mt_rapport
dialogue_selon mt_bois mt_rapport_1 mt_rapport_0
arreter_si_pas mt_bois
temoignage rapport 2 1
arreter_si_pas temoin_rapport
drapeau mt_rapport
flash
dialogue mt_rapport_fin
objet Rapport corrigé
sauvegarder""")
ev("""== mt_barre_tobin_ev
dialogue mt_tobin_avant
temoignage lampiste 2 1
arreter_si_pas temoin_lampiste
drapeau mt_tobin
flash
@@TOBIN@@dialogue mt_tobin_fin
objet Déposition de Tobin
sauvegarder""")
ev("== mt_apres_eboulis\ndrapeau mt_eboulis_vaincu\n@@EBOULIS@@dialogue mt_eboulis_vaincu\nsauvegarder")
ev("""== mt_rochers_ev
si_pas mt_leo_touche
attendre 30
dialogue mt_rochers
secousse 20
dialogue mt_main_1
flash
cinematique mtl_flamme
dialogue mt_flamme_cine
fin_cinematique
groupe_retirer P_LEO
dialogue mt_main_2
drapeau mt_leo_touche
drapeau leo_faible
sauvegarder
flash
aller mtl_tenu porte""")
ev("""== mt_tenu_ev
si mt_leo_touche
si_pas mt_flamme
attendre 20
dialogue mt_tenu
dialogue mt_depart_elina
groupe_garder
chef P_ELINA
groupe_vider
sauvegarder
flash
aller mtl_noir tenu""")
ev("== mt_noir_ev\nsi_pas vu_mt_noir\nattendre 20\ndialogue mt_noir\ndrapeau vu_mt_noir\nsauvegarder")
ev("== mt_flamme_ev\narreter_si mt_flamme\ndialogue mt_flamme\nflash\ndrapeau mt_flamme\nsauvegarder\naller mtl_tenu porte")
ev("""== mt_coeur_ev
attendre 20
dialogue mt_retour_elina
cinematique mtl_coeur
dialogue mt_coeur_cine
coeur leo
flash
attendre 30
dialogue mt_coeur_fin
fin_cinematique
drapeau elina_guerie
groupe_rendre
groupe_ajouter P_LEO
@@TENU@@sauvegarder""")
ev("== mt_apres_main\ndrapeau mt_main\nsecousse 30\ndialogue mt_main_vaincue\nobjet Fil du pacte\nsauvegarder\nflash\naller mtl_jour dehors")
ev("== mt_sommet_ev\nsi_pas mt_fini\nattendre 20\ncinematique mtl_sommet\ndialogue mt_sommet_cine\nfin_cinematique\ndialogue mt_sommet\ndrapeau mt_fini\nsauvegarder")
ev("== mt_descendre_ev\nchoix mtdes 1 Redescendre au Refuge|Rester\narreter_si_pas choix_mtdes\nflash\naller mtl_refuge matin")
ev("== mt_remonter_ev\ndialogue_selon mt_fini mt_remonter mt_pierre\narreter_si_pas mt_fini\nflash\naller mtl_sommet couronne")
ev("== mt_veillee_ev\nsi_pas vu_mt_veillee\nattendre 10\ndialogue mt_veillee\ndrapeau vu_mt_veillee")
ev("== mt_porte_suivante_ev\ndialogue mt_porte_suivante\nchoix mtts 1 On y va|Pas encore\narreter_si_pas choix_mtts\nsauvegarder\nflash\naller tsl_frontiere col")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@S1@@": ouvre(soeurs1, "lampes_mt1"), "@@S2@@": ouvre(croisee, "lampes_mt2"), "@@S3@@": ouvre(plafond, "lampes_mt3"), "@@S4@@": ouvre(couronne, "lampes_mt4"), "@@TOBIN@@": ouvre(crochet, "mt_tobin"), "@@EBOULIS@@": ouvre(eboulis, "mt_eboulis_vaincu"), "@@TENU@@": ouvre(tenu, "elina_guerie")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(55, "Chapitre 5, la Montagne des Lampes", M["outil"])
    print("mtl :", n, "cartes ;", " ; ".join("%s : %s" % (k, " ".join("%d-%d" % q for q in s)) for k, s in SOLUTIONS.items()))

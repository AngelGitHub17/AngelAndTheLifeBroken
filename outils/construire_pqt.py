#!/usr/bin/env python3
"""Chapitre 6 — MONDE 2 : le Paquebot des Nuages (cartes/pqt_*.txt), 30 cartes.

De DidiKaria : le Paquebot, et ce que Soren y fait (validés).
PROPOSITION (le reste) : le bateau, l'équipage, les passagers, la partie d'échecs, la lettre, les combats et toutes les paroles.

Nouveau : le roulis (ligne « roulis », source/exploration.c et outils/roulis.py) : le bateau penche, toutes les caisses glissent.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roulis  # noqa: E402
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "pqt_", "titre": "Chapitre 6", "lieu": "Paquebot des Nuages",
     "outil": "construire_pqt.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="paquebot", decor="AAa.", genre="foret"):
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
    c.l("%s %s %d %d pq_%s_ev pq_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("pq_%s_ev" % ident, d, c, "pq_%s_ok" % ident))



CH = []


def K(court, titre, w, h, genre="maison", decor="Al"):
    c = C(court, len(CH) + 1, titre, w, h, genre=genre, decor=decor); CH.append(c); return c


quai = K("quai", "La Passerelle", 28, 18, "vallee", "Ga")
promenade = K("promenade", "Le Pont-Promenade", 32, 20, "vallee", "WWaI")
hall = K("hall", "Le Grand Hall", 32, 24, decor="AAl")
coursive = K("coursive", "La Coursive des cabines", 30, 16, decor="rAl")
cabine = K("cabine", "La Cabine des garçons", 24, 16, decor="Vr")
jeux = K("jeux", "Le Salon de jeux", 28, 18, decor="}}l")
biblio = K("biblio", "La Bibliothèque du bord", 28, 18, decor="ZZl")
cuisines = K("cuisines", "Les Cuisines", 30, 18, decor="nn}")
cale1 = K("cale_1", "La Petite Cale", 18, 15, decor="r")
buanderie = K("buanderie", "La Buanderie", 28, 18, decor="nrl")
machines = K("machines", "La Salle des machines", 30, 20, decor="***l")
superieur = K("superieur", "Le Pont Supérieur", 32, 20, "vallee", "IWa")
piscine = K("piscine", "La Piscine", 30, 20, "vallee", "WWA")
vigie = K("vigie", "La Vigie", 24, 18, "vallee", "Gl")
cartes = K("cartes", "La Salle des cartes", 28, 18, decor="ZZl")
cale2 = K("cale_2", "La Cale du Courrier", 18, 15, decor="r")
commandement = K("commandement", "La Passerelle de commandement", 28, 18, decor="*lA")
gala = K("gala", "Le Gala", 32, 24, decor="}}lA")
pont_nuit = K("pont_nuit", "Le Pont, la nuit", 28, 18, "vallee", "WaI")
penchee = K("penchee", "La Coursive penchée", 30, 16, decor="rrv")
chaloupes = K("chaloupes", "Le Pont des Chaloupes", 32, 20, "vallee", "IIa")
bagages = K("bagages", "La Soute aux bagages", 30, 20, decor="rrr")
cale3 = K("cale_3", "La Grande Cale", 18, 15, decor="r")
tordue = K("tordue", "La Dernière Porte", 26, 16, decor="*v")
arbre = K("arbre", "Le Tunnel de l'hélice", 28, 20, decor="**v")
helice = K("helice", "Port-Dimanche", 30, 20, decor="vvl")
poupe = K("poupe", "La Poupe", 24, 18, "vallee", "v")
matin = K("matin", "Le Troisième Jour", 24, 16, decor="Vr")
adieu = K("adieu", "Le Pont-Promenade", 32, 20, "vallee", "WGl")
escale = K("escale", "Port-Dimanche", 32, 20, "vallee", "AGr")
assert len(CH) == 30, len(CH)


def suite(*cs):
    for a, b in zip(cs, cs[1:]): relier(a, "N", a.w // 2 - 1, b, "S", b.w // 2 - 1)


suite(quai, promenade, hall, superieur, piscine, vigie, cartes, cale2, commandement, gala, pont_nuit)
relier(hall, "O", 11, coursive, "E", 7); suite(coursive, cabine, jeux, biblio)
relier(hall, "E", 11, cuisines, "O", 8); suite(cuisines, cale1, buanderie, machines)
suite(penchee, chaloupes, bagages, cale3, tordue, arbre, helice)
suite(matin, adieu, escale)
for c, d in ((hall, "pq_nord"), (cuisines, "brasero_pqbr"), (cale1, "roulis_pq1"), (cartes, "ombre_pqom"), (cale2, "roulis_pq2"), (commandement, "pq_minuit"), (chaloupes, "egide_pqeg"), (bagages, "provoc_pqpv"), (cale3, "roulis_pq3"), (tordue, "roc_pqro"), (matin, "pq_lu")):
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
    c.debut.append("au_chargement pq_%s_ev" % nom)
    ev("== pq_%s_ev\nsi_pas vu_pq_%s\nattendre 10\n%sdialogue pq_%s\n%sdrapeau vu_pq_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre pq_c_%s %d %d pq_coffre Caramels au beurre salé" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "pq_barre_%s_ev" % tid)
    ev("== pq_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


def quelquun(c, ident, perso, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s %s %d %d %s %s %s" % (cond, ident, perso, x, y, d, genre, sc))


def cristal(c, x, y):
    c[x, y] = "S"; c.voir(x, y + 1, "cristal")



FIGEES, SOLUTIONS = [], {}


# ---------------------------------------------------------------------------
# Le roulis : une fosse au milieu, un garde-corps, et cinq leviers en bas (outils/roulis.py)
# ---------------------------------------------------------------------------
def fosse(c, n, w, h, nb, piliers, coups, graine):
    FIGEES.append(c.nom); W, H = c.w, c.h; X, Y = (W - w) // 2, 4
    P, dep, croix, sol = roulis.inventer(w, h, nb, piliers, coups, graine)
    c.rect(0, 0, W - 1, H - 1, "#"); c.rect(2, 2, W - 3, H - 3, "m"); c.rect(X - 1, Y - 1, X + w, Y + h, "p")
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y = t[:3]; dy = 1 if y == 0 else -1
            while c[x, y] == "#": c[x, y] = "m"; y += dy
    for i in range(w):
        for j in range(h): q = (i, j); c[X + i, Y + j] = "p" if q in P else "b" if q in dep else "x" if q in croix else "y"
    y = 11
    for k, t in enumerate("(^_)"): x = W // 2 - 5 + k * 2 + (k > 1) * 3; c[x, y] = t; c.voir(x, y + 1, "levier")
    c[15, 6] = "!"; c.voir(15, 7, "cloche")
    for x, v in ((2, 2), (W - 3, 2), (2, H - 3), (W - 3, H - 3)): c[x, v] = "r"
    for v in (4, 8): c[2, v] = "l"
    c.l("roulis pq%d pq_roulis%d_ev" % (n, n)); une_fois(c, "cale_%d" % n)
    ev("== pq_roulis%d_ev\nflash\n@@R%d@@dialogue pq_cale_ok_%d\nsauvegarder" % (n, n, n))
    SOLUTIONS[c.nom] = ", ".join({"^": "haut", "_": "bas", "(": "gauche", ")": "droite"}[d] for d in sol)


fosse(cale1, 1, 6, 4, 2, 3, 4, 1); fosse(cale2, 2, 7, 5, 3, 5, 6, 5); fosse(cale3, 3, 8, 5, 3, 6, 8, 9)



def la_cabine(c):
    """La même pièce, avant et après : quatre couchettes, une table, neuf sacs dans un coin."""
    FIGEES.append(c.nom); c.rect(0, 0, 23, 15, "#"); c.rect(5, 4, 18, 11, "m")
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y = t[:3]; dy = 1 if y == 0 else -1
            while c[x, y] == "#": c[x, y] = "m"; y += dy
    for x, y, t in ((5, 4, "V"), (8, 4, "V"), (15, 4, "V"), (18, 4, "V"), (6, 4, "l"), (17, 4, "l"), (5, 10, "r"), (5, 11, "r"), (6, 11, "r"), (18, 10, "A"), (18, 7, "Z"), (18, 8, "Z")): c[x, y] = t
    for y in range(6, 10): c.rect(9, y, 14, y, ":")


la_cabine(cabine); la_cabine(matin)

# =============================================================================
# Placements
# =============================================================================
quai.entree("fetes", 13, 14, "haut"); quai.depart = (13, 14); quai.debut.append("au_chargement pq_arrivee_ev"); panneau(quai, 17, 9, "<", "pq_affiche"); examiner(quai, 9, 13, "<", "pq_retour_ev"); cristal(quai, 18, 12)
une_fois(promenade, "promenade"); quelquun(promenade, "karia_p", "P_KARIA", 11, 8, "bas", "pq_karia"); pnj(promenade, "terminus", 20, 9, "gauche", "pq_terminus"); panneau(promenade, 18, 13, "W", "pq_transat")
une_fois(hall, "hall"); pnj(hall, "plumeau", 16, 9, "bas", "pq_plumeau_ev", genre="evenement"); panneau(hall, 12, 7, "<", "pq_tableau"); cristal(hall, 21, 14)
une_fois(coursive, "coursive"); pnj(coursive, "valse", 12, 6, "bas", "pq_valse"); panneau(coursive, 18, 6, "Z", "pq_porte"); coffre(coursive, "coursive", 7, 9); coursive.l("rencontre 20 10 pq_valises")
une_fois(cabine, "cabine"); panneau(cabine, 8, 4, "V", "pq_lit"); panneau(cabine, 5, 10, "r", "pq_sac"); cristal(cabine, 16, 10)
jeux.debut.append("au_chargement pq_jeux_ev"); panneau(jeux, 13, 8, "}", "pq_echiquier"); coffre(jeux, "jeux", 20, 11)
une_fois(biblio, "biblio"); panneau(biblio, 10, 7, "Z", "pq_livre"); quelquun(biblio, "noam_l", "P_NOAM", 17, 8, "gauche", "pq_noam"); coffre(biblio, "biblio", 20, 12); cristal(biblio, 8, 11)
une_fois(cuisines, "cuisines"); epreuve(cuisines, "brasero", "pqbr", 14, 6, "{", (14, 7)); pnj(cuisines, "louche", 18, 8, "gauche", "pq_louche"); panneau(cuisines, 10, 8, "n", "pq_marmite"); cuisines.l("rencontre 21 12 pq_valises"); cristal(cuisines, 8, 12)
une_fois(buanderie, "buanderie"); pnj(buanderie, "savonnette", 11, 7, "droite", "pq_savonnette"); panneau(buanderie, 17, 7, "r", "pq_linge"); buanderie.l("rencontre 19 11 pq_bouees"); cristal(buanderie, 8, 11)
une_fois(machines, "machines"); machines.l("si_pas pq_clef rencontre 14 8 pq_chaudiere pq_apres_chaudiere"); machines.voir(14, 9, "boss"); pnj(machines, "bielle", 20, 12, "gauche", "pq_bielle"); coffre(machines, "machines", 8, 13)
une_fois(superieur, "superieur"); pnj(superieur, "hublot", 13, 9, "bas", "pq_hublot"); panneau(superieur, 19, 8, "a", "pq_bouee"); superieur.l("rencontre 9 13 pq_mouettes"); cristal(superieur, 21, 13)
une_fois(piscine, "piscine"); panneau(piscine, 18, 6, "<", "pq_plongeoir"); piscine.l("rencontre 21 12 pq_mouettes"); coffre(piscine, "piscine", 8, 13)
une_fois(vigie, "vigie"); pnj(vigie, "longuevue", 13, 5, "bas", "pq_longuevue"); quelquun(vigie, "angel_v", "P_ANGEL_DEMON", 9, 10, "droite", "pq_angel_vigie"); cristal(vigie, 15, 11)
une_fois(cartes, "cartes"); epreuve(cartes, "ombre", "pqom", 13, 6, "v", (13, 7)); cartes.l("rencontre 19 11 pq_bouees"); coffre(cartes, "cartes", 8, 11)
une_fois(commandement, "commandement"); pnj(commandement, "boussole", 13, 6, "bas", "pq_boussole_ev", genre="evenement"); panneau(commandement, 17, 7, "}", "pq_journal"); cristal(commandement, 8, 11)
gala.debut.append("au_chargement pq_gala_ev"); panneau(gala, 20, 8, "n", "pq_g_buffet"); cristal(gala, 23, 16)
pnj(gala, "valse_g", 11, 9, "droite", "pq_g_valse")
for i, p, x, y, d, sc in (("leo_g", "P_LEO", 20, 10, "haut", "pq_g_leo"), ("karia_g", "P_KARIA", 12, 14, "droite", "pq_g_karia"), ("chaos_g", "P_CHAOS", 18, 14, "gauche", "pq_g_chaos")): quelquun(gala, i, p, x, y, d, sc)
pont_nuit.debut.append("au_chargement pq_nuit_ev")
penchee.entree("nuit", 14, 12, "haut"); penchee.depart = (14, 12); une_fois(penchee, "penchee"); panneau(penchee, 18, 6, "v", "pq_cabine_13"); penchee.l("rencontre 9 8 pq_mix")
une_fois(chaloupes, "chaloupes"); epreuve(chaloupes, "egide", "pqeg", 15, 6, "G", (15, 7)); pnj(chaloupes, "plumeau_n", 11, 9, "droite", "pq_plumeau_nuit"); panneau(chaloupes, 20, 9, "I", "pq_chaloupe"); cristal(chaloupes, 9, 13)
une_fois(bagages, "bagages"); epreuve(bagages, "provoc", "pqpv", 14, 6, "r", (14, 7)); panneau(bagages, 19, 9, "r", "pq_malle"); bagages.l("rencontre 9 12 pq_valises"); coffre(bagages, "bagages", 21, 14)
une_fois(tordue, "tordue"); epreuve(tordue, "roc", "pqro", 12, 5, "#", (12, 6)); cristal(tordue, 17, 9); tordue.l("rencontre 7 9 pq_mix")
une_fois(arbre, "arbre"); panneau(arbre, 17, 8, "*", "pq_acier"); arbre.l("rencontre 9 13 pq_mix"); cristal(arbre, 18, 14)
une_fois(helice, "port_avant"); helice.l("si_pas soren_tient rencontre 14 8 pq_port pq_apres_port"); helice.voir(14, 9, "boss"); cristal(helice, 9, 14)

# La poupe : une carte faite à la main. Le trou au sud, la porte au nord, et vingt pas entre les deux
FIGEES.append(poupe.nom); poupe.rect(0, 0, 23, 17, "~"); poupe.rect(6, 1, 17, 13, ","); poupe.rect(11, 1, 12, 12, ":"); poupe.rect(5, 0, 18, 0, "#"); poupe.rect(11, 0, 12, 0, "Z")
for x in range(4, 20): poupe[x, 14] = "v"; poupe[x, 15] = "v"
for x in (4, 5, 18, 19): poupe[x, 13] = "v"
for x, y, t in ((7, 3, "r"), (16, 3, "a"), (7, 7, "I"), (16, 7, "I"), (8, 11, "."), (15, 12, "r")): poupe[x, y] = t
poupe.taillages = []; poupe.entree("helice", 12, 10, "haut"); poupe.depart = (12, 10); une_fois(poupe, "poupe", apres="sauvegarder\n"); quelquun(poupe, "soren_t", "P_SOREN", 11, 13, "bas", "pq_soren_tient")
for x in range(6, 18): poupe.l("si_pas soren_mort declencheur %d 1 pq_seuil_ev" % x)

matin.entree("nuit", 11, 11, "haut"); matin.depart = (11, 11); une_fois(matin, "matin", apres="drapeau soren_mort\nsauvegarder\n")
examiner(matin, 13, 7, "}", "pq_plateau_ev"); examiner(matin, 8, 4, "V", "pq_boite_ev"); examiner(matin, 18, 7, "Z", "pq_lettre_ev"); quelquun(matin, "noam_m", "P_NOAM", 6, 6, "droite", "pq_couchette"); cristal(matin, 16, 10)
adieu.debut.append("au_chargement pq_adieu_ev"); pnj(adieu, "valse_a", 11, 8, "droite", "pq_a_valse"); pnj(adieu, "hublot_a", 20, 8, "gauche", "pq_a_hublot"); pnj(adieu, "bielle_a", 10, 13, "droite", "pq_a_bielle"); quelquun(adieu, "angel_a", "P_ANGEL_DEMON", 21, 13, "gauche", "pq_a_angel"); panneau(adieu, 17, 7, "W", "pq_couronne")
une_fois(escale, "escale", apres="drapeau pq_fini\nsauvegarder\n"); escale.entree("maison", 15, 13, "bas"); pnj(escale, "plumeau_f", 11, 9, "droite", "pq_plumeau_fin"); pnj(escale, "boussole_f", 20, 9, "gauche", "pq_boussole_fin"); panneau(escale, 18, 7, "<", "pq_liste"); examiner(escale, 9, 13, "<", "pq_ruelle_ev"); examiner(escale, 15, 5, "G", "pq_porte_suivante_ev"); cristal(escale, 21, 13)

# =============================================================================
# Événements
# =============================================================================
ev("== pq_arrivee_ev\nsi_pas pq_arrivee_vue\nattendre 20\ncinematique pqt_vue\ndialogue pq_arrivee\nfin_cinematique\ndialogue pq_arrivee_2\ndrapeau pq_arrivee_vue\nsauvegarder")
ev("== pq_retour_ev\ndialogue pq_retour\nchoix pqret 1 Redescendre|Rester à bord\narreter_si_pas choix_pqret\nflash\naller fet_quai_nuit paquebot")
ev("== pq_plumeau_ev\narreter_si pq_nord\ndialogue_selon pq_steward pq_plumeau_rappel pq_plumeau\ndrapeau pq_steward\narreter_si_pas pq_carton\narreter_si_pas pq_clef\nflash\ndialogue pq_plumeau_ok\ndrapeau pq_nord\n@@NORD@@sauvegarder")
ev("== pq_jeux_ev\nsi_pas pq_carton\nattendre 20\ndialogue pq_jeux\nattendre 40\ndialogue pq_partie\ndrapeau pq_carton\nobjet Carton d'invitation\nsauvegarder")
ev("== pq_apres_chaudiere\ndialogue pq_chaudiere_vaincue\ndrapeau pq_clef\nobjet Clef de l'ascenseur\nsauvegarder")
ev("== pq_boussole_ev\ndialogue_selon pq_minuit pq_boussole_rappel pq_boussole\narreter_si pq_minuit\ndrapeau pq_minuit\n@@MINUIT@@sauvegarder")
ev("== pq_gala_ev\nsi_pas vu_pq_gala\nattendre 20\ndialogue pq_gala\ncinematique pqt_gala\ndialogue pq_gala_cine\nfin_cinematique\ndrapeau vu_pq_gala\nsauvegarder")
ev("== pq_nuit_ev\nattendre 20\ndialogue pq_nuit\ncinematique pqt_nuit\ndialogue pq_nuit_cine\nattendre 40\nfin_cinematique\nmusique rien\nsecousse 50\nflash\ndialogue pq_alarme\naller pqt_penchee nuit")
ev("== pq_apres_port\nmusique rien\nsecousse 30\ndialogue pq_port_vaincu\ndrapeau soren_tient\nperdre P_SOREN P_KAEL\nflash\naller pqt_poupe helice")
ev("== pq_seuil_ev\nsi_pas soren_mort\ndialogue pq_seuil\ncinematique pqt_tient\ndialogue pq_tient\nmusique rien\nsecousse 20\ncinematique pqt_coupe\ndialogue pq_coupe\nattendre 40\ncinematique pqt_lumiere\ndialogue pq_lumiere\nattendre 90\ndialogue pq_compte\ndrapeau soren_mort\nfin_cinematique\naller pqt_matin nuit")
LU = "arreter_si pq_lu\narreter_si_pas pq_vu_plateau\narreter_si_pas pq_vu_boite\narreter_si_pas pq_vu_lettre\ndrapeau pq_lu\n@@LU@@sauvegarder"
ev("== pq_plateau_ev\ndialogue pq_plateau\ndrapeau pq_vu_plateau\n" + LU)
ev("== pq_boite_ev\ndialogue pq_boite\ndrapeau pq_vu_boite\n" + LU)
ev("== pq_lettre_ev\ndialogue pq_lettre\ncinematique pqt_lettre\ndialogue pq_lettre_cine\nattendre 30\nfin_cinematique\ndialogue pq_lettre_apres\ndrapeau pq_vu_lettre\n" + LU)
ev("== pq_adieu_ev\nsi_pas vu_pq_adieu\nattendre 30\ndialogue pq_adieu\ncinematique pqt_feux\ndialogue pq_adieu_cine\nattendre 60\nfin_cinematique\ndrapeau vu_pq_adieu\nsauvegarder")
ev("== pq_ruelle_ev\ndialogue pq_ruelle\nchoix pqrue 1 Rentrer à la maison|Rester ici\narreter_si_pas choix_pqrue\nflash\naller gtr_maison fete")
escale.entree("theatre", 15, 7, "bas")
ev("== pq_porte_suivante_ev\ndialogue pq_porte_suivante\nchoix pqthe 1 Prendre la route|Pas encore\narreter_si_pas choix_pqthe\nflash\naller thc_route escale")
ev("== c6_repartir_2_ev\ndialogue c6_repartir\nchoix c6rep 1 On repart|On reste un peu\narreter_si_pas choix_c6rep\nflash\naller pqt_quai fetes")
ev("== c6_repartir_3_ev\ndialogue c6_repartir\nchoix c6rep 1 On repart|On reste un peu\narreter_si_pas choix_c6rep\nflash\naller pqt_escale maison")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@NORD@@": ouvre(hall, "pq_nord"), "@@MINUIT@@": ouvre(commandement, "pq_minuit"), "@@LU@@": ouvre(matin, "pq_lu")}
    S.update({"@@R%d@@" % k: ouvre(c, "roulis_pq%d" % k) for k, c in enumerate((cale1, cale2, cale3), 1)})
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(59, "Chapitre 6, le Paquebot des Nuages", M["outil"])
    print("pqt :", n, "cartes")
    if "solutions" in sys.argv:
        for k, s in SOLUTIONS.items(): print("  -", k, ":", s)

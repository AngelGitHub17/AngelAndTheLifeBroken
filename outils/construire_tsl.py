#!/usr/bin/env python3
"""Chapitre 5 — MONDE 7 : les Terres sans Loi (cartes/tsl_*.txt), 30 cartes.

De DidiKaria : ce monde et sa place ; Léo et Kaël se remettent, et Kaël reprend la tête du groupe (validé).
PROPOSITION (le reste) : ces terres, leurs habitants, le jury, ce que Barnabé est devenu, les combats et toutes les paroles.

Nouveau : la règle du panneau (ligne « regle », source/exploration.c) : interdit de tourner à gauche, à droite, ou d'aller tout droit.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "tsl_", "titre": "Chapitre 5 — Monde 7", "lieu": "Terres sans Loi",
     "outil": "construire_tsl.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="sansloi", decor="AAa.", genre="foret"):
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
    c.l("%s %s %d %d ts_%s_ev ts_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("ts_%s_ev" % ident, d, c, "ts_%s_ok" % ident))


frontiere = C("frontiere", 1, "La Frontière", 26, 18, genre="vallee", decor="A.r")
camp = C("camp", 2, "Fin-des-Lois", 32, 22, genre="vallee", decor="AGrl")
taverne = C("taverne", 3, "Au Bon Plaisir", 26, 16, genre="maison", decor="}}r")
marche = C("marche", 4, "Le Marché des prix au choix", 28, 18, genre="vallee", decor="nr}")
piste = C("piste", 5, "La Piste", 28, 20, decor="AG<")
regle1 = C("regle_1", 6, "Le Domaine du Gauchissime", 28, 20, genre="maison")
ferme = C("ferme", 7, "La Ferme de Zoé", 28, 18, genre="vallee", decor="aaaA")
ravin = C("ravin", 8, "Le Ravin", 28, 18, genre="vallee", decor="Ar")
dispensaire = C("dispensaire", 9, "Le Dispensaire", 26, 16, genre="maison", decor="W{l")
regle2 = C("regle_2", 10, "Le Domaine du Droitissime", 28, 20, genre="maison")
moulin = C("moulin", 11, "Le Moulin à drapeaux", 28, 18, genre="vallee", decor="GGA")
place = C("place_crieur", 12, "La Place du Crieur", 30, 20, genre="vallee", decor="GlA")
urnes = C("urnes", 13, "La Salle des urnes", 24, 16, genre="maison", decor="ZZr")
prison = C("prison", 14, "La Prison ouverte", 28, 18, genre="maison", decor="WW}")
pont = C("pont", 15, "Le Pont des drapeaux", 28, 18, genre="vallee", decor="GG")
regle3 = C("regle_3", 16, "Le Domaine de l'Indécis", 28, 20, genre="maison")
champ = C("champ", 17, "Le Champ des panneaux", 30, 20, genre="vallee", decor="<<A")
vieux_puits = C("vieux_puits", 18, "Le Vieux Puits", 24, 16, genre="vallee", decor="A.r")
tempete = C("tempete", 19, "La Plaine des tempêtes", 30, 20, genre="vallee", decor="A.")
porte = C("porte_palais", 20, "La Porte du Palais", 28, 18, genre="vallee", decor="Gl{")
cour = C("cour", 21, "La Cour du palais", 30, 20, genre="vallee", decor="{lG")
salon = C("salon", 22, "Le Salon des oui", 28, 18, genre="maison", decor="Gl}")
cuisines = C("cuisines", 23, "Les Cuisines du palais", 26, 16, genre="maison", decor="aar")
regle4 = C("regle_4", 24, "La Salle de la dernière règle", 24, 16, genre="maison", decor="Gl")
trone = C("trone", 25, "La Salle du trône", 28, 18, genre="maison", decor="GGl")
plaisir = C("plaisir", 26, "Le Grenier du trône", 30, 20, genre="maison", decor="r{n")
matin = C("matin", 27, "Fin-des-Lois, le lendemain", 32, 22, genre="vallee", decor="}}lA")
cercle = C("cercle", 28, "Le Cercle", 26, 18, genre="vallee", decor="A.")
carrefour = C("carrefour", 29, "Le Carrefour", 28, 18, genre="vallee", decor="A..")
tribunal = C("porte_tribunal", 30, "La Porte du Grand Tribunal", 28, 18, genre="vallee", decor="l.")

relier(frontiere, "N", 12, camp, "S", 15)
relier(camp, "O", 10, taverne, "E", 7)
relier(camp, "E", 10, marche, "O", 8)
relier(camp, "N", 15, piste, "S", 13)
relier(piste, "N", 13, regle1, "S", 13)
relier(regle1, "N", 13, ferme, "S", 13)
relier(ferme, "N", 13, ravin, "S", 13)
relier(ravin, "N", 13, dispensaire, "S", 12)
relier(dispensaire, "N", 12, regle2, "S", 13)
relier(regle2, "N", 13, moulin, "S", 13)
relier(moulin, "N", 13, place, "S", 14)
relier(place, "E", 9, urnes, "O", 7)
relier(place, "N", 14, prison, "S", 13)
relier(prison, "N", 13, pont, "S", 13)
relier(pont, "N", 13, regle3, "S", 13)
relier(regle3, "N", 13, champ, "S", 14)
relier(champ, "O", 9, vieux_puits, "E", 7)
relier(champ, "N", 14, tempete, "S", 14)
relier(tempete, "N", 14, porte, "S", 13)
relier(porte, "N", 13, cour, "S", 14)
relier(cour, "N", 14, salon, "S", 13)
relier(salon, "N", 13, cuisines, "S", 12)
relier(cuisines, "N", 12, regle4, "S", 11)
relier(regle4, "N", 11, trone, "S", 13)
relier(trone, "N", 13, plaisir, "S", 14)
relier(matin, "N", 15, cercle, "S", 12)
relier(cercle, "N", 12, carrefour, "S", 13)
relier(carrefour, "N", 13, tribunal, "S", 13)

gate(ferme, "N", 13, "ts_j_zoe")
gate(ravin, "N", 13, "roc_tsro")
gate(dispensaire, "N", 12, "ts_j_taillefer")
gate(moulin, "N", 13, "ts_j_peutetre")
gate(place, "N", 14, "ts_j_crieur")
gate(pont, "N", 13, "egide_tseg")
gate(champ, "N", 14, "ts_j_sanprix")
gate(tempete, "N", 14, "provoc_tspv")
gate(porte, "N", 13, "ts_percepteur")
gate(salon, "N", 13, "ombre_tsom")
gate(cuisines, "N", 12, "ts_motus")
gate(regle4, "N", 11, "ts_non_panneau")
gate(trone, "N", 13, "ts_baronne")
gate(carrefour, "N", 13, "ts_carte")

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
    c.debut.append("au_chargement ts_%s_ev" % nom)
    ev("== ts_%s_ev\nsi_pas vu_ts_%s\nattendre 10\n%sdialogue ts_%s\n%sdrapeau vu_ts_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre ts_c_%s %d %d ts_coffre Choucroute de voyage" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "ts_barre_%s_ev" % tid)
    ev("== ts_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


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
    c[x + 3 if x < 14 else x - 3, 17] = "<"; c.l("panneau %d 17 ts_%s" % (x + 3 if x < 14 else x - 3, c.court)); c.voir(x + 3 if x < 14 else x - 3, 18, "panneau")
    NOM = {N_: "haut", S_: "bas", O_: "gauche", E_: "droite"}; pas = [NOM[d] for _, d in sol[1:]] + ["haut"]; t = []
    for q in pas:
        if t and t[-1][0] == q: t[-1][1] += 1
        else: t.append([q, 1])
    SOLUTIONS[c.nom] = (len(sol), len(court), ", ".join("%d %s" % (n, q) for q, n in t))
    ev("== %s\narreter_si regle_%s\ndrapeau regle_%s\ndialogue ts_regle_fin_%s\nsauvegarder" % (evenement, ident, ident, c.court[-1]))


regle(regle1, "ts1", "g", 71, 5000, "ts_regle1_ev", 17); regle(regle2, "ts2", "d", 72, 9000, "ts_regle2_ev", 25); regle(regle3, "ts3", "t", 73, 9000, "ts_regle3_ev")
for c, n in ((regle1, "regle_1"), (regle2, "regle_2"), (regle3, "regle_3")): une_fois(c, n)

# =============================================================================
# Placements
# =============================================================================
frontiere.entree("col", 13, 11, "haut"); frontiere.depart = (13, 11); frontiere.debut.append("au_chargement ts_arrivee_ev"); panneau(frontiere, 17, 8, "<", "ts_plaque"); examiner(frontiere, 9, 9, "*", "ts_retour_ev")
une_fois(camp, "camp")
for (x, y) in [(8, 6), (12, 5), (20, 5), (24, 7), (7, 15), (12, 16), (21, 16), (25, 14)]:
    if camp[x, y] in ",.:": camp[x, y] = "I"; camp.voir(x, y + 1, "maison")
pnj(camp, "gamin", 20, 10, "gauche", "ts_gamin"); panneau(camp, 12, 11, "<", "ts_panneau_camp"); panneau(camp, 22, 13, "Z", "ts_cristal_camp"); cristal(camp, 18, 13)
une_fois(taverne, "taverne"); pnj(taverne, "motus", 8, 9, "droite", "ts_motus"); panneau(taverne, 16, 7, "}", "ts_tabouret"); coffre(taverne, "taverne", 19, 10)
une_fois(marche, "marche"); pnj(marche, "sanprix", 14, 7, "bas", "ts_sanprix_0"); panneau(marche, 18, 8, "n", "ts_etal"); marche.l("rencontre 20 12 ts_drapeaux")
une_fois(piste, "piste"); panneau(piste, 17, 9, "<", "ts_affiche"); piste.l("rencontre 9 12 ts_epineux")
une_fois(ferme, "ferme"); pnj(ferme, "zoe", 14, 7, "bas", "ts_zoe_ev", genre="evenement"); panneau(ferme, 18, 9, "a", "ts_chou"); coffre(ferme, "ferme", 8, 11)
une_fois(ravin, "ravin"); epreuve(ravin, "roc", "tsro", 14, 7, "*", (14, 8)); ravin.l("rencontre 20 11 ts_epineux"); cristal(ravin, 8, 10)
une_fois(dispensaire, "dispensaire"); pnj(dispensaire, "taillefer", 13, 5, "bas", "ts_soins_ev", genre="evenement"); panneau(dispensaire, 9, 9, "r", "ts_queue")
une_fois(moulin, "moulin"); pnj(moulin, "peutetre", 14, 7, "bas", "ts_peutetre_ev", genre="evenement"); panneau(moulin, 19, 8, "G", "ts_drapeau"); cristal(moulin, 8, 10); moulin.l("rencontre 20 12 ts_drapeaux")
une_fois(place, "pancartes"); pnj(place, "crieur", 15, 7, "bas", "ts_crieur_ev", genre="evenement"); place.l("rencontre 9 13 ts_tampons")
une_fois(urnes, "urnes"); examiner(urnes, 12, 6, "Z", "ts_bulletins_ev"); coffre(urnes, "urnes", 17, 10)
une_fois(prison, "prison"); pnj(prison, "prisonnier", 11, 7, "bas", "ts_prisonnier"); panneau(prison, 18, 8, "*", "ts_porte_prison"); cristal(prison, 8, 12); prison.l("rencontre 20 12 ts_tampons")
une_fois(pont, "pont"); epreuve(pont, "egide", "tseg", 14, 7, "G", (14, 8)); pont.l("rencontre 8 11 ts_drapeaux")
une_fois(champ, "champ"); pnj(champ, "sanprix2", 15, 8, "bas", "ts_sanprix_ev", genre="evenement"); panneau(champ, 20, 10, "<", "ts_affiche"); cristal(champ, 10, 13)
une_fois(vieux_puits, "puits_"); panneau(vieux_puits, 12, 6, "<", "ts_vieux_panneau"); coffre(vieux_puits, "puits", 7, 9)
une_fois(tempete, "tempete"); epreuve(tempete, "provoc", "tspv", 15, 7, "v", (15, 8)); panneau(tempete, 9, 11, "l", "ts_baton"); tempete.l("rencontre 21 12 ts_mix")
une_fois(porte, "porte"); porte.l("si_pas ts_percepteur rencontre 14 8 ts_percepteur ts_apres_percepteur"); porte.voir(14, 9, "boss"); cristal(porte, 8, 11)
une_fois(cour, "cour"); pnj(cour, "courtisan", 18, 9, "gauche", "ts_courtisan"); panneau(cour, 11, 10, "{", "ts_fontaine_or"); cour.l("rencontre 20 14 ts_tampons")
une_fois(salon, "salon"); epreuve(salon, "ombre", "tsom", 14, 6, "v", (14, 7)); panneau(salon, 9, 8, "G", "ts_miroir_oui"); salon.l("rencontre 20 11 ts_mix")
une_fois(cuisines, "cuisines"); pnj(cuisines, "motus2", 13, 6, "bas", "ts_motus_ev", genre="evenement", cond="si_pas ts_motus "); panneau(cuisines, 18, 7, "r", "ts_four"); coffre(cuisines, "cuisines", 7, 10); cristal(cuisines, 18, 10)
une_fois(regle4, "regle_4"); examiner(regle4, 12, 5, "<", "ts_panneau_ev")
une_fois(trone, "trone"); pnj(trone, "baronne", 14, 5, "bas", "ts_baronne_ev", genre="evenement", cond="si_pas ts_baronne "); examiner(trone, 14, 7, "Z", "ts_barre_ev"); cristal(trone, 20, 11)
une_fois(plaisir, "bon_plaisir"); plaisir.l("si_pas ts_fini rencontre 15 8 ts_plaisir ts_apres_plaisir"); plaisir.voir(15, 9, "boss")
matin.entree("palais", 17, 11, "haut"); matin.depart = (17, 11); une_fois(matin, "matin")
for (i, x, y, d, sc) in (("zoe2", 12, 9, "droite", "ts_m_zoe"), ("baronne2", 21, 9, "gauche", "ts_m_baronne"), ("gamin2", 11, 13, "droite", "ts_m_gamin"), ("crieur2", 22, 13, "gauche", "ts_crieur_rappel"), ("peutetre2", 17, 7, "bas", "ts_peutetre_rappel"), ("sanprix3", 14, 16, "droite", "ts_sanprix_rappel")): pnj(matin, i, x, y, d, sc)
panneau(matin, 18, 9, "<", "ts_m_panneau"); cristal(matin, 20, 15)
for (x, y) in [(8, 6), (24, 7), (7, 15), (25, 14)]:
    if matin[x, y] in ",.:": matin[x, y] = "I"; matin.voir(x, y + 1, "maison")
cercle.debut.append("au_chargement ts_cercle_ev"); panneau(cercle, 13, 8, "l", "ts_feu")
for (i, x, y, d, sc) in (("c_zoe", 10, 7, "droite", "ts_zoe_rappel"), ("c_tail", 16, 7, "gauche", "ts_taillefer_rappel"), ("c_peut", 9, 9, "droite", "ts_peutetre_rappel"), ("c_crieur", 17, 9, "gauche", "ts_crieur_rappel"), ("c_san", 11, 11, "haut", "ts_sanprix_rappel"), ("c_barn", 15, 11, "haut", "ts_barnabe")): pnj(cercle, i, x, y, d, sc)
une_fois(carrefour, "carrefour"); examiner(carrefour, 14, 8, "}", "ts_carte_ev"); panneau(carrefour, 17, 8, "r", "ts_the")
tribunal.entree("tribunal", 14, 8, "bas"); tribunal.debut.append("au_chargement ts_porte_tribunal_ev"); examiner(tribunal, 14, 5, "Z", "ts_porte_suivante_ev"); cristal(tribunal, 18, 10)

# =============================================================================
# Événements
# =============================================================================
ev("== ts_arrivee_ev\nsi_pas ts_arrivee_vue\nattendre 20\ncinematique tsl_vue\ndialogue ts_arrivee\nfin_cinematique\ndialogue ts_arrivee_2\ndrapeau ts_arrivee_vue\nsauvegarder")
ev("== ts_retour_ev\ndialogue ts_retour\nchoix tsret 1 Remonter au Col|Rester\narreter_si_pas choix_tsret\nflash\naller mtl_col terres")
ev("== ts_zoe_ev\ndialogue_selon ts_j_zoe ts_zoe_rappel ts_zoe\narreter_si ts_j_zoe\ndrapeau ts_j_zoe\n@@ZOE@@objet Chou de Zoé\nsauvegarder")
ev("""== ts_soins_ev
dialogue_selon ts_j_taillefer ts_taillefer_rappel ts_taillefer
arreter_si ts_j_taillefer
flash
cinematique tsl_carnet
dialogue ts_carnet
fin_cinematique
drapeau kael_gueri
drapeau leo_gueri
chef P_KAEL
groupe_ajouter P_SOREN
dialogue ts_taillefer_jure
drapeau ts_j_taillefer
objet Vieux plâtre
@@TAIL@@sauvegarder""")
ev("== ts_peutetre_ev\ndialogue_selon ts_j_peutetre ts_peutetre_rappel ts_peutetre\narreter_si ts_j_peutetre\ndrapeau ts_j_peutetre\n@@PEUT@@sauvegarder")
ev("== ts_bulletins_ev\ndialogue_selon ts_bulletins ts_bulletins_deja ts_bulletins\narreter_si ts_bulletins\ndrapeau ts_bulletins\nobjet Bulletins de vote\nsauvegarder")
ev("""== ts_crieur_ev
dialogue_selon ts_j_crieur ts_crieur_rappel ts_crieur_0
arreter_si ts_j_crieur
arreter_si_pas ts_bulletins
temoignage crieur 2 1
arreter_si_pas temoin_crieur
flash
dialogue ts_crieur_fin
drapeau ts_j_crieur
@@CRIEUR@@sauvegarder""")
ev("== ts_sanprix_ev\ndialogue_selon ts_j_sanprix ts_sanprix_rappel ts_sanprix_1\narreter_si ts_j_sanprix\ndrapeau ts_j_sanprix\n@@SAN@@sauvegarder")
ev("== ts_apres_percepteur\ndrapeau ts_percepteur\n@@PERC@@dialogue ts_percepteur_vaincu\nsauvegarder")
ev("== ts_motus_ev\narreter_si ts_motus\ndialogue ts_motus_2\ndrapeau ts_motus\ncacher motus2\n@@MOTUS@@sauvegarder")
ev("""== ts_panneau_ev
dialogue_selon ts_non_panneau ts_panneau_deja ts_panneau_or
arreter_si ts_non_panneau
choix tsnon 1 Non.|D'accord
dialogue_selon choix_tsnon ts_panneau_non ts_panneau_attendre
arreter_si_pas choix_tsnon
secousse 14
drapeau ts_non_panneau
@@PANNEAU@@objet Panneau d'or
sauvegarder""")
ev("""== ts_barre_ev
dialogue_selon ts_baronne ts_barre_baronne_deja ts_barre_baronne
arreter_si ts_baronne
temoignage baronne 3 1
arreter_si_pas temoin_baronne
flash
dialogue ts_baronne_fin
secousse 30
drapeau ts_baronne
@@BARONNE@@sauvegarder""")
ev("== ts_baronne_ev\ndialogue ts_barre_baronne")
ev("""== ts_apres_plaisir
dialogue ts_plaisir_vaincu
cinematique tsl_non
dialogue ts_non_cine
fin_cinematique
flash
secousse 40
dialogue ts_non_apres
drapeau ts_fini
sauvegarder
flash
aller tsl_matin palais""")
ev("== ts_cercle_ev\nsi_pas vu_ts_cercle\nattendre 10\ndialogue ts_m_partir\ndialogue ts_cercle\ndialogue ts_cercle_scene\ndrapeau vu_ts_cercle\nsauvegarder")
ev("== ts_carte_ev\ndialogue_selon ts_carte ts_carte_deja ts_carte_nox\narreter_si ts_carte\ndrapeau ts_carte\n@@CARTE@@sauvegarder")
ev("== ts_porte_tribunal_ev\nsi_pas vu_ts_porte_tribunal\nattendre 20\ncinematique tsl_porte\ndialogue ts_porte_tribunal\nfin_cinematique\ndrapeau vu_ts_porte_tribunal\nsauvegarder")
ev("== ts_porte_suivante_ev\ndialogue ts_porte_suivante\nchoix tsgt 1 Entrer|Pas encore\narreter_si_pas choix_tsgt\nsauvegarder\nflash\naller gtr_parvis terres")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@ZOE@@": ouvre(ferme, "ts_j_zoe"), "@@TAIL@@": ouvre(dispensaire, "ts_j_taillefer"), "@@PEUT@@": ouvre(moulin, "ts_j_peutetre"), "@@CRIEUR@@": ouvre(place, "ts_j_crieur"), "@@SAN@@": ouvre(champ, "ts_j_sanprix"), "@@PERC@@": ouvre(porte, "ts_percepteur"),
         "@@MOTUS@@": ouvre(cuisines, "ts_motus"), "@@PANNEAU@@": ouvre(regle4, "ts_non_panneau"), "@@BARONNE@@": ouvre(trone, "ts_baronne"), "@@CARTE@@": ouvre(carrefour, "ts_carte")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(56, "Chapitre 5, les Terres sans Loi", M["outil"])
    print("tsl :", n, "cartes"); [print("  %s : %d carrefours (sans la règle : %d) : %s" % ((k,) + s)) for k, s in SOLUTIONS.items()]

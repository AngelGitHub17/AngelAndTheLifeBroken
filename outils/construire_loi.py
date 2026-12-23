#!/usr/bin/env python3
"""Chapitre 5 — MONDE 1 : la Cité des Balances (cartes/loi_*.txt), 30 cartes, et l'ouverture du chapitre.

De DidiKaria : Karia devient jouable ; le chapitre raconte le procès de Nox ; ce monde et sa place sont validés.
PROPOSITION (le reste) : la ville, ses habitants, les trois Poids, les témoignages, les combats et toutes les paroles.

Nouveau : écouter un témoignage et trouver la contradiction (source/temoin.c).
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "loi_", "titre": "Chapitre 5 — Monde 1", "lieu": "Cité des Balances",
     "outil": "construire_loi.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="balance", decor="AAa.", genre="foret"):
    """genre : « vallee » (le ciel autour), « foret » (murs et jardins), « maison » (les salles)."""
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
    c.l("%s %s %d %d cb_%s_ev cb_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("cb_%s_ev" % ident, d, c, "cb_%s_ok" % ident))


parvis = C("parvis", 1, "Le Parvis des plaideurs", 26, 18, genre="vallee", decor="A.l")
place = C("deux_plateaux", 2, "La Place des Deux Plateaux", 32, 24, genre="vallee", decor="AalW")
cabinet = C("cabinet", 3, "Le Cabinet de Karia", 26, 16, genre="maison", decor="n}lG")
bureau = C("bureau_karia", 4, "Le Bureau de Karia", 24, 16, genre="maison", decor="nnl")
dossiers = C("salle_dossiers", 5, "La Salle des dossiers", 26, 18, genre="maison", decor="nn{")
auberge = C("auberge", 6, "L'Auberge du Sursis", 26, 16, genre="maison", decor="}}lW")
marche = C("marche", 7, "Le Marché des arrangements", 30, 20, genre="vallee", decor="{{.A")
ruelle = C("ruelle_temoins", 8, "La Ruelle des témoins", 28, 18, decor="{al.")
patisserie = C("patisserie", 9, "La Pâtisserie du Coin", 24, 16, genre="maison", decor="}{l")
petite = C("petite_chambre", 10, "La Petite Chambre", 26, 18, genre="maison", decor="WWG")
code = C("escalier_code", 11, "L'Escalier du Code", 28, 20, genre="vallee", decor="rl.")
greffe = C("greffe", 12, "Le Greffe", 28, 18, genre="maison", decor="nn}")
archives = C("archives", 13, "Les Archives des plaintes", 26, 18, genre="maison", decor="nnn{")
serments = C("jardin_serments", 14, "Le Jardin des serments", 28, 20, genre="vallee", decor="Aa.r")
fleau = C("grand_fleau", 15, "Le Grand Fléau", 30, 20, genre="vallee", decor="l.")
quai = C("quai_poids", 16, "Le Quai des Poids", 28, 18, genre="vallee", decor="{l.")
entrepot = C("entrepot", 17, "L'Entrepôt des pièces à conviction", 28, 20, genre="maison", decor="{{{n")
moyenne = C("moyenne_chambre", 18, "La Moyenne Chambre", 28, 18, genre="maison", decor="WWG")
bas = C("plateau_bas", 19, "Le Plateau du bas", 30, 22, genre="vallee", decor="a{.")
amendes = C("rue_amendes", 20, "La Rue des amendes", 26, 18, decor="<l.a")
cellule = C("cellule_papier", 21, "La Cellule de papier", 24, 16, genre="maison", decor="n.n")
delais = C("tour_delais", 22, "La Tour des Délais", 26, 18, genre="maison", decor="Gn{")
toits = C("toits_barreau", 23, "Les Toits du Barreau", 30, 20, genre="vallee", decor="l.r")
bustes = C("cour_bustes", 24, "La Cour des bustes", 28, 20, decor="rrA")
perdus = C("pas_perdus", 25, "La Salle des Pas perdus", 30, 20, genre="maison", decor="GGW")
vestiaire = C("vestiaire", 26, "Le Vestiaire des robes", 24, 16, genre="maison", decor="{Gl")
haute = C("haute_chambre", 27, "La Haute Chambre", 30, 22, genre="maison", decor="WWG")
sous = C("sous_balance", 28, "Sous la Grande Balance", 30, 22, genre="vallee", decor="Gr")
verdict = C("grande_balance", 29, "La Grande Balance", 30, 22, genre="vallee", decor="A.lW")
depart = C("embarcadere", 30, "L'Embarcadère", 24, 16, genre="vallee", decor=".l")

relier(parvis, "N", 12, place, "S", 15)
relier(place, "O", 11, cabinet, "E", 7)
relier(cabinet, "N", 12, bureau, "S", 11)
relier(cabinet, "O", 7, dossiers, "E", 8)
relier(place, "E", 11, auberge, "O", 7)
relier(auberge, "N", 12, marche, "S", 14)
relier(marche, "E", 9, ruelle, "O", 8)
relier(ruelle, "N", 13, patisserie, "S", 11)
relier(ruelle, "E", 8, petite, "O", 8)
relier(place, "N", 15, code, "S", 13)
relier(code, "N", 13, greffe, "S", 13)
relier(greffe, "O", 8, archives, "E", 8)
relier(greffe, "E", 8, serments, "O", 9)
relier(greffe, "N", 13, fleau, "S", 14)
relier(fleau, "O", 9, quai, "E", 8)
relier(quai, "N", 13, entrepot, "S", 13)
relier(fleau, "E", 9, moyenne, "O", 8)
relier(fleau, "N", 14, bas, "S", 14)
relier(bas, "O", 10, amendes, "E", 8)
relier(bas, "E", 10, cellule, "O", 7)
relier(bas, "N", 14, delais, "S", 12)
relier(delais, "N", 12, toits, "S", 14)
relier(toits, "N", 14, bustes, "S", 13)
relier(bustes, "N", 13, perdus, "S", 14)
relier(perdus, "O", 9, vestiaire, "E", 7)
relier(perdus, "N", 14, haute, "S", 14)

gate(auberge, "N", 12, "cb_mandat")
gate(place, "N", 15, "cb_poids_1")
gate(greffe, "N", 13, "choix_cbgr")
gate(quai, "N", 13, "roc_cbroc")
gate(fleau, "N", 14, "cb_poids_2")
gate(bas, "N", 14, "provoc_cbpv")
gate(delais, "N", 12, "ombre_cbom")
gate(toits, "N", 14, "egide_cbeg")
gate(bustes, "N", 13, "cb_code_vaincu")
gate(perdus, "N", 14, "cb_robe")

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
    c.debut.append("au_chargement cb_%s_ev" % nom)
    ev("== cb_%s_ev\nsi_pas vu_cb_%s\nattendre 10\n%sdialogue cb_%s\n%sdrapeau vu_cb_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre cb_c_%s %d %d cb_coffre Sandwich du plaideur" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "cb_barre_%s_ev" % tid)
    ev("== cb_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


# =============================================================================
# Placements
# =============================================================================
parvis.entree("porte", 13, 11, "haut"); parvis.depart = (13, 11); parvis.debut.append("au_chargement cb_arrivee_ev")
panneau(parvis, 17, 8, "<", "cb_bienvenue"); pnj(parvis, "plaideur", 9, 9, "droite", "cb_plaideur")
une_fois(place, "place"); examiner(place, 25, 15, "<", "cb_borne_ev"); place.entree("borne", 24, 15, "gauche")
for (x, y) in [(8, 6), (11, 6), (20, 6), (23, 7), (6, 14), (8, 17), (20, 18), (24, 18), (26, 14)]:
    if place[x, y] in ",.:": place[x, y] = "I"; place.voir(x, y + 1, "maison")
pnj(place, "alinea", 11, 14, "droite", "cb_alinea"); pnj(place, "pourtant", 21, 10, "gauche", "cb_pourtant"); place[19, 14] = "S"; place.voir(19, 15, "cristal"); panneau(place, 13, 8, "r", "cb_statue")
une_fois(cabinet, "cabinet"); pnj(cabinet, "virgule", 13, 6, "bas", "cb_virgule_ev", genre="evenement"); panneau(cabinet, 8, 6, "n", "cb_bureau_angel"); panneau(cabinet, 18, 6, "}", "cb_plaque")
une_fois(bureau, "bureau"); panneau(bureau, 12, 5, "}", "cb_echiquier"); panneau(bureau, 17, 6, "{", "cb_lit_pliant"); coffre(bureau, "bureau", 7, 9)
une_fois(dossiers, "dossiers"); panneau(dossiers, 9, 7, "n", "cb_dossier_1"); panneau(dossiers, 17, 7, "n", "cb_dossier_2"); dossiers.l("rencontre 13 12 cb_papiers")
une_fois(auberge, "auberge"); pnj(auberge, "colette", 13, 6, "bas", "cb_colette"); panneau(auberge, 18, 7, "}", "cb_menu"); panneau(auberge, 8, 6, "W", "cb_miroir"); auberge.l("si_pas cb_mandat declencheur 12 4 cb_pas_encore_ev")
une_fois(marche, "marche"); panneau(marche, 11, 8, "{", "cb_etal_1"); panneau(marche, 19, 8, "{", "cb_etal_2"); coffre(marche, "marche", 22, 13); marche.l("rencontre 9 13 cb_tampons")
une_fois(ruelle, "ruelle"); panneau(ruelle, 9, 7, "<", "cb_rumeur"); ruelle.l("rencontre 18 11 cb_robes"); ruelle[20, 6] = "S"; ruelle.voir(20, 7, "cristal")
une_fois(patisserie, "patisserie"); panneau(patisserie, 12, 6, "}", "cb_rebord"); panneau(patisserie, 16, 8, "{", "cb_niche")
une_fois(petite, "petite"); pnj(petite, "quignon", 16, 7, "gauche", "cb_quignon"); proces(petite, 13, 7, "cb_poids_1", "tarte", 3, 1, "cb_proces_1", "drapeau cb_poids_1\nflash\ndialogue cb_proces_1_fin\nobjet Poids de la Parole\nsauvegarder")
une_fois(code, "code"); code.l("rencontre 18 11 cb_papiers"); panneau(code, 9, 8, "r", "cb_article")
une_fois(greffe, "greffe"); pnj(greffe, "paraphe", 14, 7, "bas", "cb_paraphe_ev", genre="evenement"); panneau(greffe, 9, 7, "n", "cb_formulaire"); greffe[19, 11] = "S"; greffe.voir(19, 12, "cristal")
une_fois(archives, "archives"); panneau(archives, 9, 7, "n", "cb_plainte_1"); panneau(archives, 16, 7, "n", "cb_plainte_2"); coffre(archives, "archives", 18, 12); archives.l("rencontre 9 12 cb_mix")
une_fois(serments, "serments"); epreuve(serments, "source", "cbsrc", 14, 7, "v", (14, 8)); coffre(serments, "serments", 21, 13); panneau(serments, 9, 8, "a", "cb_serment")
une_fois(fleau, "fleau"); fleau.l("rencontre 21 13 cb_robes"); panneau(fleau, 17, 8, "<", "cb_poteau")
une_fois(quai, "quai"); epreuve(quai, "roc", "cbroc", 14, 7, "v", (14, 8)); quai.l("rencontre 8 11 cb_tampons"); panneau(quai, 20, 7, "{", "cb_poids_plume")
une_fois(entrepot, "entrepot"); pnj(entrepot, "fulgence", 14, 8, "bas", "cb_fulgence"); panneau(entrepot, 18, 7, "G", "cb_socle"); coffre(entrepot, "entrepot", 7, 11); entrepot.l("rencontre 20 13 cb_mix")
une_fois(moyenne, "moyenne"); proces(moyenne, 14, 7, "cb_poids_2", "poids", 4, 1, "cb_proces_2", "drapeau cb_poids_2\nflash\ndialogue cb_proces_2_fin\nobjet Poids de la Preuve\nsauvegarder")
une_fois(bas, "bas"); epreuve(bas, "provoc", "cbpv", 15, 8, "v", (15, 9)); bas.l("rencontre 8 13 cb_robes", "rencontre 22 14 cb_tampons"); panneau(bas, 20, 8, "a", "cb_chaine")
une_fois(amendes, "amendes"); panneau(amendes, 9, 8, "<", "cb_amende_1"); panneau(amendes, 14, 8, "<", "cb_amende_2"); panneau(amendes, 19, 8, "<", "cb_amende_3")
une_fois(cellule, "cellule"); panneau(cellule, 12, 6, "n", "cb_mur_papier"); coffre(cellule, "cellule", 17, 9)
une_fois(delais, "delais"); epreuve(delais, "ombre", "cbom", 13, 7, "v", (13, 8)); panneau(delais, 18, 7, "G", "cb_cloche"); delais.l("rencontre 8 12 cb_papiers")
une_fois(toits, "toits"); epreuve(toits, "egide", "cbeg", 15, 8, "v", (15, 9)); toits.l("rencontre 22 12 cb_mix"); panneau(toits, 9, 8, ".", "cb_ciel"); toits[20, 7] = "S"; toits.voir(20, 8, "cristal")
une_fois(bustes, "bustes"); bustes.l("si_pas cb_code_vaincu rencontre 14 9 cb_code cb_apres_code"); panneau(bustes, 19, 9, "r", "cb_buste")
une_fois(perdus, "perdus"); perdus[20, 10] = "S"; perdus.voir(20, 11, "cristal"); panneau(perdus, 11, 8, "W", "cb_banc")
une_fois(vestiaire, "vestiaire"); examiner(vestiaire, 12, 6, "{", "cb_robe_ev"); coffre(vestiaire, "vestiaire", 7, 9)
une_fois(haute, "haute"); pnj(haute, "balancine", 15, 6, "bas", "cb_balancine"); pnj(haute, "solange", 18, 8, "gauche", "cb_solange")
examiner(haute, 15, 9, "Z", "cb_barre_haute_ev")
# --- sous la Grande Balance ---
sous.entree("chambre", 15, 17, "haut"); sous.depart = (15, 17)
for y in range(8, 18):
    for x in (14, 15): sous[x, y] = ":" if sous[x, y] != "~" else "="
sous.debut.append("au_chargement cb_sous_ev"); sous.l("si_pas cb_parjure_vaincu rencontre 15 9 cb_parjure cb_apres_parjure"); sous.voir(15, 10, "boss"); examiner(sous, 14, 6, "Z", "cb_remonter_ev")
# --- la Grande Balance ---
verdict.entree("sous", 15, 11, "bas"); verdict.depart = (15, 11); verdict.debut.append("au_chargement cb_verdict_ev")
relier(verdict, "N", 14, depart, "S", 11)
for (c, cote, p) in ((verdict, "N", 14), (depart, "S", 11)):
    for k in (p, p + 1):
        y, d = (0, 1) if cote == "N" else (c.h - 1, -1)
        while c[k, y] == "~": c[k, y] = "="; y += d
for (i, x, y, d, sc) in (("balancine", 12, 8, "bas", "cb_v_balancine"), ("solange", 18, 8, "bas", "cb_v_solange"), ("alinea", 9, 11, "droite", "cb_v_alinea"), ("virgule", 21, 11, "gauche", "cb_v_virgule"), ("plaideur", 11, 15, "droite", "cb_v_plaideur"), ("quignon", 19, 15, "gauche", "cb_v_quignon")): pnj(verdict, i, x, y, d, sc)
une_fois(depart, "depart"); depart[12, 6] = "Y"; depart.voir(12, 7, "le départ"); depart.l("examiner 12 6 cb_porte_suivante_ev"); panneau(depart, 16, 8, "<", "cb_horaires")

# =============================================================================
# Événements
# =============================================================================
# L'ouverture du chapitre, dans le hall de la maison d'Angel
ev("""== c5_debut_ev
si_pas chapitre_5
dialogue c5_avant
choix c5go 1 On est prêts|Pas encore
arreter_si_pas choix_c5go
chapitre 5
cacher karia
dialogue c5_table
groupe_ajouter P_KARIA
drapeau chapitre_5
dialogue c5_depart
sauvegarder
flash
secousse 14
aller loi_parvis porte""")
ev("== cb_arrivee_ev\nsi_pas cb_arrivee_vue\nattendre 20\ncinematique loi_vue\ndialogue cb_arrivee\nfin_cinematique\ndialogue cb_arrivee_2\ndrapeau cb_arrivee_vue\nsauvegarder")
ev("== cb_borne_ev\ndialogue cb_borne")
ev("== cb_virgule_ev\ndialogue_selon cb_mandat cb_virgule_rappel cb_virgule\narreter_si cb_mandat\ndrapeau cb_mandat\nobjet Mandat de Karia\ndialogue cb_virgule_2\nsauvegarder")
ev("== cb_pas_encore_ev\ndialogue cb_pas_encore")
ev("""== cb_paraphe_ev
dialogue_selon choix_cbgr cb_paraphe_rappel cb_paraphe
arreter_si choix_cbgr
choix cbgr 2 Le bleu|Le vert|Le rouge
dialogue_selon choix_cbgr cb_paraphe_ok cb_paraphe_non
arreter_si_pas choix_cbgr
@@GREFFE@@flash
sauvegarder""")
ev("== cb_apres_code\ndrapeau cb_code_vaincu\n@@CODE@@dialogue cb_code_vaincu\nsauvegarder")
ev("== cb_robe_ev\ndialogue_selon cb_robe cb_robe_encore cb_robe\narreter_si cb_robe\ndrapeau cb_robe\nflash\ndialogue cb_robe_2\nsauvegarder")
ev("""== cb_barre_haute_ev
dialogue_selon cb_poids_3 cb_haute_deja cb_haute_1
arreter_si cb_poids_3
temoignage solange 2 1
arreter_si_pas temoin_solange
dialogue cb_haute_2
temoignage solange2 4 2
arreter_si_pas temoin_solange2
cinematique loi_objection
dialogue cb_haute_3
fin_cinematique
dialogue cb_haute_4
drapeau cb_poids_3
objet Poids du Doute
secousse 30
dialogue cb_haute_5
sauvegarder
aller loi_sous_balance chambre""")
ev("== cb_sous_ev\nsi_pas vu_cb_sous\nattendre 20\ndialogue cb_sous\ndrapeau vu_cb_sous")
ev("== cb_remonter_ev\narreter_si_pas cb_parjure_vaincu\naller loi_grande_balance sous")
ev("== cb_apres_parjure\ndrapeau cb_parjure_vaincu\ndialogue cb_parjure_vaincu\nsauvegarder\naller loi_grande_balance sous")
ev("== cb_verdict_ev\nsi_pas cb_affaire\nattendre 20\ncinematique loi_balance\ndialogue cb_verdict\nfin_cinematique\ndialogue cb_verdict_2\ndrapeau cb_affaire\nsauvegarder")
ev("== cb_porte_suivante_ev\ndialogue cb_porte_suivante\nchoix pago 1 On y va|Pas encore\narreter_si_pas choix_pago\nsauvegarder\nflash\naller ame_porte porte")


def preparer_maison():
    """Le hall de la maison d'Angel : Karia ouvre le chapitre 5 (lignes « # c5 »)."""
    p = os.path.join(monde.CARTES, "manoir_hall.txt")
    s = "\n".join(l for l in open(p, encoding="utf-8").read().split("\n") if not l.endswith("# c5"))
    s = s.replace("si fg_retour pnj karia P_KARIA 15 14 bas parler fg_apres_karia # c4fin", "si fg_retour si_pas c4_fini pnj karia P_KARIA 15 14 bas parler fg_apres_karia # c4fin")
    ajout = ["si c4_fini si_pas chapitre_5 pnj karia P_KARIA 15 14 bas evenement c5_debut_ev # c5"]
    i = s.index("\n\n== grille")
    open(p, "w", encoding="utf-8").write(s[:i] + "\n" + "\n".join(ajout) + s[i:])


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@GREFFE@@": ouvre(greffe, "choix_cbgr"), "@@CODE@@": ouvre(bustes, "cb_code_vaincu")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES: orner(c)
    n = tout_ecrire(M["prefixe"])
    preparer_maison()
    ecrire_evenements(50, "Chapitre 5, la Cité des Balances", M["outil"])
    print("loi :", n, "cartes")

#!/usr/bin/env python3
"""Chapitre 6 — MONDE 5 : le Rivage (cartes/riv_*.txt), 60 cartes.

De DidiKaria : la mort d'Angel à la fin de ce monde, dans une chambre, Elior, Karia et Chaos près de lui, les autres à côté de la porte ;
Léo (le frère) qui arrive au milieu ; pas de second sort interdit ; le groupe referme le dernier trou sans Angel (validés).
PROPOSITION (le reste) : la mer partie, le village, la petite liste, les combats, les derniers mots, et toutes les paroles.

Nouveau : les marées (ligne « marees », source/exploration.c et outils/marees.py).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marees  # noqa: E402
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "riv_", "titre": "Chapitre 6", "lieu": "Le Rivage",
     "outil": "construire_riv.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="rivage", decor="Aar.", genre="foret"):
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
    c.l("%s %s %d %d ri_%s_ev ri_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("ri_%s_ev" % ident, d, c, "ri_%s_ok" % ident))



CH = []


def K(court, titre, w, h, genre="vallee", decor="Aar"):
    c = C(court, len(CH) + 1, titre, w, h, genre=genre, decor=decor); CH.append(c); return c


D_, F_ = "AAA", "AAar"
# I. Il n'y a pas de mer
dune = K("dune", "La Dune", 28, 18, decor=D_)
sentier = K("sentier", "Le Sentier de planches", 28, 18, decor=D_)
greve = K("greve", "La Grève", 32, 22, decor="VGA")
village = K("village", "Port-du-Bout", 32, 24, decor="IIl")
maison = K("maison", "La Maison du bout", 28, 18, decor="AAW")
salon = K("salon", "Le Salon", 26, 16, "maison", "n}l")
chambre = K("chambre", "La Chambre blanche", 22, 15, "maison", "n")
jetee = K("jetee", "La Jetée", 30, 18, decor="rrl")
# II. La petite liste
phare_bas = K("phare_bas", "Le Pied du phare", 24, 16, "maison", "rrl")
phare_esc = K("phare_escalier", "Trois cent douze marches", 22, 20, "maison", "l")
phare_haut = K("phare_haut", "Tout en haut", 24, 16, decor="r")
marche = K("marche", "Le Marché", 30, 20, decor="}}r")
conserverie = K("conserverie", "La Conserverie", 28, 16, "maison", "nnr")
glacier = K("glacier", "Le Glacier", 26, 16, "maison", "}}n")
cabines = K("cabines", "Les Cabines de bain", 30, 18, decor="IWa")
sable = K("sable", "Les Châteaux de sable", 28, 18, decor="aWA")
rochers = K("rochers", "Les Rochers", 30, 20, decor="Ar")
mares = K("mares", "Les Mares", 28, 18, decor="Ar")
grotte = K("grotte", "La Grotte aux coquillages", 28, 20, "foret", "rG")
chantier = K("chantier", "Le Chantier naval", 30, 18, decor="VVr")
voilerie = K("voilerie", "La Voilerie", 26, 16, "maison", "Gn}")
# III. Notre Léo
gare = K("gare", "La Gare de Port-du-Bout", 30, 16, decor="lWr")
chemin_gare = K("chemin_gare", "Le Chemin de la dune", 28, 18, decor=D_)
soiree = K("soiree", "Douze chaises", 26, 16, "maison", "n}l")
nuit = K("nuit", "La Nuit", 26, 16, "maison", "nl")
depart = K("depart", "L'Aube", 28, 18, decor=D_)
# IV. Le fond de la mer
estran = K("f_estran", "L'Estran", 30, 18, decor="A")
vasiere = K("f_vasiere", "La Vasière", 28, 20, decor="AAr")
maree1 = K("f_maree_1", "La Première Cloche", 22, 19, decor="A")
epaves = K("f_epaves", "Les Épaves", 32, 22, decor="VVG")
algues = K("f_algues", "La Forêt d'algues", 30, 20, decor="AAA")
maree2 = K("f_maree_2", "Trois Cloches", 22, 24, decor="A")
ancres = K("f_ancres", "Le Cimetière des ancres", 30, 20, decor="rrr")
bivouac = K("f_bivouac", "La Couverture de trop", 26, 18, decor="Ar")
ville = K("f_ville", "La Ville basse", 32, 24, "foret", "Iaa")
clocher = K("f_clocher", "Le Clocher", 22, 16, "maison", "r")
bouteilles = K("f_bouteilles", "La Fosse aux bouteilles", 28, 18, decor="aA")
maree3 = K("f_maree_3", "La Marée qui court", 32, 19, decor="A")
corail = K("f_corail", "Le Jardin de corail", 30, 20, decor="aaa")
baleine = K("f_baleine", "La Baleine", 30, 18, decor="Ga")
plaine = K("f_plaine", "La Plaine", 32, 20, decor="v")
fosse = K("f_fosse", "La Fosse", 28, 18, decor="Av")
maree4 = K("f_maree_4", "La Dernière Cloche", 32, 24, decor="A")
seuil = K("f_seuil", "Le Seuil", 26, 18, decor="vv")
horizon = K("f_horizon", "Le Bord de l'horizon", 30, 20, decor="vvr")
# V. La mer
barque = K("barque", "LA CHAUSSETTE", 22, 18, decor="r")
plage = K("plage", "La Mer", 32, 22, decor="aWA")
soir_mer = K("soir_mer", "Le Soir", 26, 18, decor="AW")
promenade = K("promenade", "La Promenade", 32, 18, decor="WWl")
terrasse = K("terrasse", "La Terrasse", 26, 16, decor="WAl")
jardin = K("jardin", "Le Jardin aux draps", 26, 18, decor="GAA")
cuisine = K("cuisine", "La Cuisine", 24, 16, "maison", "nn}")
salon_soir = K("salon_soir", "Le Cinquième Soir", 26, 16, "maison", "n}l")
etage = K("etage", "La Porte", 24, 15, "maison", "l")
# VI. Le matin
aube = K("aube", "La Porte, ouverte", 24, 15, "maison", "l")
chambre_aube = K("chambre_aube", "La Chambre blanche", 22, 15, "maison", "n")
marches = K("marches", "La Septième Marche", 28, 18, decor=D_)
greve_aube = K("greve_aube", "La Chaise", 32, 20, decor="AG")
sentier_fin = K("sentier_fin", "Le Sentier de planches", 28, 18, decor=D_)
dune_fin = K("dune_fin", "La Dune", 28, 18, decor=D_)
assert len(CH) == 60, len(CH)


def suite(*cs, sens="N"):
    o = {"N": "S", "S": "N"}[sens]
    for a, b in zip(cs, cs[1:]): relier(a, sens, a.w // 2 - 1, b, o, b.w // 2 - 1)


suite(dune, sentier, greve, village, maison, salon, chambre)
relier(greve, "E", 10, jetee, "O", 8); suite(jetee, phare_bas, phare_esc, phare_haut)
relier(greve, "O", 10, chantier, "E", 8); suite(chantier, voilerie)
relier(village, "O", 11, marche, "E", 9); suite(marche, conserverie); relier(marche, "O", 9, glacier, "E", 7)
relier(village, "E", 11, cabines, "O", 8); suite(cabines, sable); relier(cabines, "E", 8, rochers, "O", 9); suite(rochers, mares, grotte)
suite(gare, chemin_gare, soiree, nuit, depart, estran, vasiere, maree1, epaves, algues, maree2, ancres, bivouac, ville, bouteilles, maree3, corail, baleine, plaine, fosse, maree4, seuil, horizon)
relier(ville, "E", 11, clocher, "O", 7)
suite(barque, plage, soir_mer, promenade, terrasse, jardin, cuisine, salon_soir, etage)
suite(aube, chambre_aube); suite(aube, marches, greve_aube, sentier_fin, dune_fin, sens="S")
for c, d in ((phare_bas, "egide_rieg"), (rochers, "provoc_ripv"), (mares, "source_risrc"), (maree1, "marees_ri1"), (maree2, "marees_ri2"), (ancres, "ri_epave"), (ville, "ri_cloche"), (maree3, "marees_ri3"), (maree4, "marees_ri4")):
    gate(c, "N", c.w // 2 - 1, d)
gate(village, "O", 11, "ri_garde"); gate(village, "E", 11, "ri_garde"); gate(greve, "O", 10, "ri_garde"); gate(greve, "E", 10, "ri_garde")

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
    c.debut.append("au_chargement ri_%s_ev" % nom)
    ev("== ri_%s_ev\nsi_pas vu_ri_%s\nattendre 10\n%sdialogue ri_%s\n%sdrapeau vu_ri_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre ri_c_%s %d %d ri_coffre Sardines à l'huile" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def quelquun(c, ident, perso, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s %s %d %d %s %s %s" % (cond, ident, perso, x, y, d, genre, sc))


def cristal(c, x, y):
    c[x, y] = "S"; c.voir(x, y + 1, "cristal")




FIGEES, SOLUTIONS = [], {}
NIVEAUX = {1: "basse mer", 2: "mi-marée", 3: "pleine mer"}


# ---------------------------------------------------------------------------
# Les marées : des îles, trois sortes de passes, des cloches (outils/marees.py)
# ---------------------------------------------------------------------------
def maree(c, n, cols, ligs, cloches, graine, vise):
    FIGEES.append(c.nom); W, H = c.w, c.h; w, h = cols * 5 - 2, ligs * 5 - 2; X, Y = W // 2 - w // 2, 3; g, niveau, sol = marees.inventer(cols, ligs, cloches, graine, 6000, vise)
    c.rect(0, 0, W - 1, H - 1, "~")
    for (x, y), t in g.items(): c[X + x, Y + y] = t
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y = t[:3]; dy = 1 if y == 0 else -1
            while c[x, y] == "~": c[x, y] = ":"; y += dy
    c.l("marees ri%d ri_marees%d_ev %d" % (n, n, niveau)); une_fois(c, "maree_%d" % n)
    ev("== ri_marees%d_ev\nflash\n@@M%d@@dialogue ri_maree_ok_%d\nsauvegarder" % (n, n, n))
    noms = {}; txt = []
    for (q, s) in sol[1]: noms.setdefault(q, "ABCDEF"[len(noms)]); txt.append("%s (%s)" % (noms[q], NIVEAUX[s]))
    SOLUTIONS[c.nom] = "départ à %s ; cloches : %s ; coups : %s" % (NIVEAUX[niveau], ", ".join("%s (%d, %d)" % (v, X + q[0], Y + q[1]) for q, v in noms.items()), ", ".join(txt))


maree(maree1, 1, 3, 3, 2, 1, 3); maree(maree2, 2, 3, 4, 3, 2, 5); maree(maree3, 3, 5, 3, 4, 3, 7); maree(maree4, 4, 5, 4, 5, 4, 9)

# LA CHAUSSETTE, faite à la main
FIGEES.append(barque.nom); barque.l("# ri_fige"); barque.rect(0, 0, 21, 17, "~"); barque.rect(7, 5, 14, 13, "m"); barque.rect(8, 14, 13, 14, "m"); barque.rect(9, 4, 12, 4, "m"); barque.rect(10, 0, 11, 3, "=")
for x, y, t in ((7, 5, "r"), (14, 5, "r"), (14, 13, "a"), (7, 13, "l")): barque[x, y] = t

# L'étage et la chambre, faits à la main : presque rien, et une porte
for c in (etage, aube):
    FIGEES.append(c.nom); c.l("# ri_fige"); c.rect(0, 0, 23, 14, "#"); c.rect(3, 5, 20, 9, "m"); c.rect(11, 9, 12, 14, "m"); c[3, 5] = c[20, 5] = "A"; c[7, 5] = c[16, 5] = "l"; c[18, 5] = "}"; c[19, 8] = c[4, 8] = "r"
aube.rect(11, 0, 12, 4, "m")
for c in (chambre, chambre_aube):
    FIGEES.append(c.nom); c.l("# ri_fige"); c.rect(0, 0, 21, 14, "#"); c.rect(4, 4, 17, 11, "m"); c.rect(10, 11, 11, 14, "m"); c[16, 4] = "A"; c[5, 4] = "n"; c[6, 4] = "l"; c[8, 4] = "Z"; c[14, 6] = "W"; c[17, 9] = "r"; c[4, 9] = "}"

# =============================================================================
# Placements
# =============================================================================
X_ = lambda c: c.w // 2 - 1                                                                                              # noqa: E731
dune.entree("perron", 13, 14, "haut"); dune.depart = (13, 14); dune.debut.append("au_chargement ri_arrivee_ev"); panneau(dune, 17, 9, "<", "ri_ecriteau"); examiner(dune, 9, 13, "<", "ri_retour_ev"); cristal(dune, 18, 12)
une_fois(sentier, "sentier"); panneau(sentier, 10, 8, "<", "ri_barriere"); sentier.l("rencontre 20 11 ri_crabes"); coffre(sentier, "sentier", 19, 6)
greve.debut.append("au_chargement ri_greve_ev"); pnj(greve, "palourde", 13, 9, "bas", "ri_palourde"); panneau(greve, 19, 12, "r", "ri_laisse"); cristal(greve, 11, 15)
une_fois(village, "village"); pnj(village, "bernique", 12, 9, "bas", "ri_bernique"); panneau(village, 19, 8, "<", "ri_marees"); cristal(village, 20, 15); coffre(village, "village", 11, 16)
une_fois(maison, "maison"); pnj(maison, "galet", 17, 7, "gauche", "ri_galet"); cristal(maison, 9, 12)
quelquun(maison, "angel_t", "P_ANGEL_ANGE", 10, 7, "bas", "ri_angel_ev", cond="si ri_garde si_pas ri_tout ", genre="evenement"); quelquun(maison, "angel_o", "P_ANGEL_ANGE", 10, 7, "bas", "ri_angel_ok_ev", cond="si ri_tout si_pas ri_liste ", genre="evenement")
une_fois(salon, "salon"); panneau(salon, 13, 8, "}", "ri_table"); panneau(salon, 17, 6, "q", "ri_escalier"); cristal(salon, 8, 9)
chambre.debut.append("au_chargement ri_chambre_ev"); panneau(chambre, 12, 3, "#", "ri_fenetre"); panneau(chambre, 8, 4, "Z", "ri_lit")
une_fois(jetee, "jetee"); pnj(jetee, "coquille", 18, 7, "bas", "ri_coquille"); panneau(jetee, 11, 11, "r", "ri_anneau"); cristal(jetee, 20, 11)
une_fois(phare_bas, "phare_bas"); epreuve(phare_bas, "egide", "rieg", 9, 6, "q", (9, 7)); pnj(phare_bas, "fanal", 15, 8, "gauche", "ri_fanal"); cristal(phare_bas, 15, 11)
une_fois(phare_esc, "phare_escalier"); panneau(phare_esc, 7, 9, "n", "ri_graffiti"); phare_esc.l("rencontre 14 8 ri_filets"); coffre(phare_esc, "phare", 14, 13)
phare_haut.debut.append("au_chargement ri_phare_ev"); panneau(phare_haut, 11, 6, "l", "ri_lampe"); cristal(phare_haut, 15, 9)
une_fois(marche, "marche"); pnj(marche, "filet", 12, 8, "bas", "ri_filet"); panneau(marche, 18, 8, "<", "ri_cartes"); cristal(marche, 18, 13)
une_fois(conserverie, "conserverie"); epreuve(conserverie, "brasero", "ribr", 13, 5, "{", (13, 6)); pnj(conserverie, "sardine", 17, 8, "gauche", "ri_sardine"); panneau(conserverie, 9, 7, "n", "ri_boites"); coffre(conserverie, "conserverie", 19, 11)
une_fois(glacier, "glacier"); pnj(glacier, "sorbet_a", 12, 6, "bas", "ri_sorbet_avant", cond="si_pas brasero_ribr "); pnj(glacier, "sorbet_b", 12, 6, "bas", "ri_sorbet_ev", cond="si brasero_ribr ", genre="evenement"); cristal(glacier, 17, 9)
une_fois(cabines, "cabines"); pnj(cabines, "rayure", 12, 7, "bas", "ri_rayure"); panneau(cabines, 18, 11, "a", "ri_bouee_v"); cabines.l("rencontre 21 12 ri_crabes"); cristal(cabines, 9, 12)
une_fois(sable, "sable"); panneau(sable, 14, 7, "I", "ri_chateau"); coffre(sable, "sable", 19, 11)
une_fois(rochers, "rochers"); epreuve(rochers, "provoc", "ripv", 14, 6, "V", (14, 7)); rochers.l("rencontre 9 14 ri_mix"); cristal(rochers, 20, 13)
une_fois(mares, "mares"); epreuve(mares, "source", "risrc", 12, 6, "V", (12, 7)); panneau(mares, 17, 10, "r", "ri_oursin"); mares.l("rencontre 9 11 ri_bouteilles")
une_fois(grotte, "grotte"); grotte.l("si_pas ri_bernard rencontre 13 8 ri_bernard ri_apres_bernard"); grotte.voir(13, 9, "boss"); panneau(grotte, 18, 12, "r", "ri_nacre"); cristal(grotte, 9, 14)
une_fois(chantier, "chantier"); pnj(chantier, "bordage", 12, 7, "droite", "ri_bordage_ev", genre="evenement"); panneau(chantier, 15, 6, "V", "ri_barque"); cristal(chantier, 9, 12)
une_fois(voilerie, "voilerie"); pnj(voilerie, "drisse", 16, 7, "gauche", "ri_drisse"); panneau(voilerie, 11, 6, "G", "ri_voile"); coffre(voilerie, "voilerie", 17, 11)

gare.entree("village", 14, 12, "haut"); gare.depart = (14, 12); gare.debut.append("au_chargement ri_gare_ev"); pnj(gare, "quai", 18, 7, "gauche", "ri_quai_c"); panneau(gare, 11, 6, "l", "ri_horloge"); cristal(gare, 19, 10)
une_fois(chemin_gare, "chemin_gare"); panneau(chemin_gare, 17, 9, "r", "ri_murette"); cristal(chemin_gare, 9, 11)
soiree.debut.append("au_chargement ri_soiree_ev"); panneau(soiree, 12, 8, "}", "ri_s_bols"); cristal(soiree, 8, 10)
quelquun(soiree, "leo_s", "P_LEO", 9, 7, "droite", "ri_s_leo", cond="si vu_ri_soiree ")
nuit.debut.append("au_chargement ri_nuit_ev"); panneau(nuit, 11, 6, "{", "ri_n_poele"); cristal(nuit, 16, 9)
une_fois(depart, "depart"); cristal(depart, 18, 11)

une_fois(estran, "estran"); panneau(estran, 18, 9, "r", "ri_couteau"); cristal(estran, 9, 11)
une_fois(vasiere, "vasiere"); panneau(vasiere, 16, 8, "r", "ri_ancre_1"); vasiere.l("rencontre 9 13 ri_crabes"); coffre(vasiere, "vasiere", 18, 13)
une_fois(epaves, "epaves"); panneau(epaves, 12, 8, "V", "ri_figure"); panneau(epaves, 20, 9, "G", "ri_filets"); panneau(epaves, 18, 15, "r", "ri_flotteur"); epaves.l("rencontre 9 14 ri_filets"); epaves.l("rencontre 23 13 ri_mix"); cristal(epaves, 13, 15)
une_fois(algues, "algues"); panneau(algues, 17, 8, "A", "ri_hippo"); algues.l("rencontre 9 12 ri_bouteilles"); coffre(algues, "algues", 21, 12); cristal(algues, 11, 7)
une_fois(ancres, "ancres"); panneau(ancres, 19, 12, "r", "ri_chaine"); ancres.debut.append("au_chargement ri_epave_ev"); ancres.l("si_pas ri_epave rencontre 14 8 ri_epave ri_apres_epave"); ancres.voir(14, 9, "boss"); cristal(ancres, 9, 13)
une_fois(bivouac, "bivouac", apres="sauvegarder\n"); panneau(bivouac, 13, 8, "l", "ri_biv_feu"); cristal(bivouac, 8, 11)
une_fois(ville, "ville"); panneau(ville, 14, 9, "V", "ri_fontaine"); ville.l("rencontre 9 9 ri_filets"); ville.l("rencontre 20 16 ri_crabes"); coffre(ville, "ville", 10, 16); cristal(ville, 19, 8)
une_fois(clocher, "clocher"); examiner(clocher, 11, 6, "G", "ri_corde_ev"); cristal(clocher, 14, 10)
une_fois(bouteilles, "bouteilles"); panneau(bouteilles, 17, 8, "r", "ri_message"); bouteilles.l("rencontre 9 11 ri_bouteilles"); cristal(bouteilles, 19, 12)
une_fois(corail, "corail"); panneau(corail, 18, 8, "a", "ri_polype"); corail.l("rencontre 9 12 ri_mix"); coffre(corail, "corail", 21, 13); cristal(corail, 11, 7)
une_fois(baleine, "baleine"); panneau(baleine, 11, 7, "G", "ri_cotes"); baleine.l("rencontre 21 11 ri_filets"); cristal(baleine, 9, 12)
une_fois(plaine, "plaine"); panneau(plaine, 19, 9, "<", "ri_poteau"); plaine.l("rencontre 10 13 ri_bouteilles"); plaine.l("rencontre 22 13 ri_mix"); cristal(plaine, 11, 7)
une_fois(fosse, "fosse_m"); panneau(fosse, 17, 8, "r", "ri_echo"); coffre(fosse, "fosse", 19, 12); cristal(fosse, 9, 11)
une_fois(seuil, "seuil"); panneau(seuil, 16, 6, "v", "ri_mur"); cristal(seuil, 9, 11)
horizon.debut.append("au_chargement ri_horizon_ev"); horizon.l("si_pas ri_vague rencontre 14 8 ri_vague ri_apres_vague"); horizon.voir(14, 9, "boss"); cristal(horizon, 9, 14)

barque.entree("fond", 10, 12, "haut"); barque.depart = (10, 12); une_fois(barque, "barque_m", avant="cinematique riv_retour\n", apres="fin_cinematique\nsauvegarder\n"); barque[10, 8] = "G"; panneau(barque, 10, 8, "G", "ri_mat")
plage.debut.append("au_chargement ri_plage_ev"); panneau(plage, 16, 8, "W", "ri_p_angel"); pnj(plage, "palourde_p", 11, 10, "bas", "ri_p_palourde"); pnj(plage, "rayure_p", 21, 9, "gauche", "ri_p_rayure"); pnj(plage, "bernique_p", 20, 14, "gauche", "ri_p_bernique"); cristal(plage, 10, 15)
soir_mer.debut.append("au_chargement ri_soir_mer_ev"); cristal(soir_mer, 9, 11)
une_fois(promenade, "promenade"); panneau(promenade, 19, 7, "W", "ri_pr_banc"); pnj(promenade, "sorbet_p", 11, 7, "bas", "ri_pr_sorbet"); pnj(promenade, "coquille_p", 21, 10, "gauche", "ri_pr_coquille"); cristal(promenade, 10, 12)
terrasse.debut.append("au_chargement ri_terrasse_ev"); panneau(terrasse, 13, 7, "}", "ri_t_echecs"); quelquun(terrasse, "angel_te", "P_ANGEL_ANGE", 14, 7, "gauche", "ri_t_echecs"); cristal(terrasse, 8, 10)
une_fois(jardin, "jardin"); panneau(jardin, 16, 7, "G", "ri_j_draps"); cristal(jardin, 9, 11)
une_fois(cuisine, "cuisine"); panneau(cuisine, 13, 7, "}", "ri_c_tartine"); quelquun(cuisine, "leo_f_c", "P_LEO_FRERE", 8, 7, "droite", "ri_c_leo_f"); cristal(cuisine, 15, 10)
salon_soir.debut.append("au_chargement ri_salon_soir_ev"); panneau(salon_soir, 11, 6, "{", "ri_so_poele"); cristal(salon_soir, 17, 9)
une_fois(etage, "etage"); quelquun(etage, "leo_f_e", "P_LEO_FRERE", 13, 5, "bas", "ri_e_leo_f"); quelquun(etage, "elina_e", "P_ELINA", 9, 5, "bas", "ri_e_elina"); quelquun(etage, "leo_e", "P_LEO", 14, 7, "gauche", "ri_e_leo"); examiner(etage, 11, 4, "h", "ri_porte_ev"); cristal(etage, 6, 8)

aube.entree("nuit", 11, 8, "bas"); aube.depart = (11, 8); une_fois(aube, "aube", apres="sauvegarder\n"); quelquun(aube, "karia_a", "P_KARIA", 15, 8, "gauche", "ri_a_karia"); quelquun(aube, "elior_a", "P_ELIOR", 9, 5, "droite", "ri_a_elior"); panneau(aube, 13, 4, "h", "ri_a_porte")
une_fois(chambre_aube, "ch_aube"); panneau(chambre_aube, 12, 3, "#", "ri_ca_fenetre")
une_fois(marches, "marches", apres="groupe_ajouter P_LEO\ngroupe_ajouter P_ELINA\ngroupe_ajouter P_ELIOR\ngroupe_ajouter P_KARIA\ngroupe_ajouter P_CHAOS\ngroupe_ajouter P_LEO_FRERE\nsauvegarder\n"); cristal(marches, 18, 10)
greve_aube.debut.append("au_chargement ri_aube_cine_ev"); panneau(greve_aube, 16, 9, "W", "ri_chaise"); examiner(greve_aube, 12, 12, "r", "ri_leo_aube_ev"); cristal(greve_aube, 21, 13)
une_fois(sentier_fin, "sentier_fin"); panneau(sentier_fin, 10, 8, "<", "ri_sf_barriere"); cristal(sentier_fin, 18, 11)
une_fois(dune_fin, "dune_fin", apres="drapeau ri_fini\nsauvegarder\n"); examiner(dune_fin, 15, 9, "<", "ri_porte_suivante_ev"); cristal(dune_fin, 9, 8)

# =============================================================================
# Événements
# =============================================================================
G6 = ("P_LEO", "P_ELINA", "P_ELIOR", "P_KARIA", "P_CHAOS")
RETOUR = "".join("groupe_ajouter %s\n" % p for p in G6)
TOUT = "".join("arreter_si_pas %s\n" % f for f in ("ri_glace", "ri_coquillages", "ri_phare", "ri_bateau")) + "drapeau ri_tout\nsauvegarder"
ev("== ri_arrivee_ev\nsi_pas ri_arrivee_vue\nattendre 20\ndialogue ri_arrivee\ncinematique riv_greve\nattendre 30\ndialogue ri_arrivee_2\nattendre 20\nfin_cinematique\ndrapeau ri_arrivee_vue\nsauvegarder")
ev("== ri_retour_ev\ndialogue_selon ri_garde ri_retour_non ri_retour\narreter_si ri_garde\nchoix riret 1 Vers la forêt|Rester\narreter_si_pas choix_riret\nflash\naller bla_sortie rivage")
ev("== ri_greve_ev\nsi_pas vu_ri_greve\nattendre 10\ndialogue ri_greve\ndialogue ri_greve_cine\ndrapeau vu_ri_greve\nsauvegarder")
ev("== ri_chambre_ev\nsi_pas ri_garde\nattendre 10\ndialogue ri_chambre\nflash\nperdre P_ANGEL_ANGE P_KAEL\ndrapeau ri_garde\nsauvegarder")
ev("== ri_angel_ev\ndialogue_selon vu_ri_angel ri_angel_mots ri_angel_1\ndrapeau vu_ri_angel")
ev("== ri_angel_ok_ev\narreter_si ri_liste\ndialogue ri_angel_ok\ndrapeau ri_liste\nflash\naller riv_gare village")
ev("== ri_phare_ev\nsi_pas ri_phare\nattendre 20\ndialogue ri_phare_haut\ndrapeau ri_phare\nsauvegarder\n" + TOUT)
ev("== ri_sorbet_ev\ndialogue_selon ri_glace ri_sorbet_apres ri_sorbet\narreter_si ri_glace\nobjet Glace à deux boules\ndrapeau ri_glace\nsauvegarder\n" + TOUT)
ev("== ri_apres_bernard\ndialogue ri_bernard_vaincu\nobjet Neuf coquillages\ndrapeau ri_bernard\ndrapeau ri_coquillages\nsauvegarder\n" + TOUT)
ev("== ri_bordage_ev\ndialogue_selon ri_bateau ri_barque ri_bordage\narreter_si ri_bateau\ndrapeau ri_bateau\nsauvegarder\n" + TOUT)
ev("== ri_gare_ev\nsi_pas vu_ri_gare\nattendre 20\ndialogue ri_gare\ncinematique riv_gare\ndialogue ri_gare_2\nattendre 30\nfin_cinematique\ngroupe_ajouter P_LEO_FRERE\ndrapeau vu_ri_gare\nsauvegarder")
ev("== ri_soiree_ev\nsi_pas vu_ri_soiree\nattendre 20\ndialogue ri_soiree\ncinematique riv_quatre\ndialogue ri_quatre_cine\nattendre 40\nfin_cinematique\nperdre P_LEO_FRERE P_KAEL\ndrapeau vu_ri_soiree\nsauvegarder")
ev("== ri_nuit_ev\nsi_pas vu_ri_nuit\nattendre 30\ndialogue ri_nuit_f\ncinematique riv_refus\ndialogue ri_refus\nattendre 40\nfin_cinematique\ndrapeau vu_ri_nuit\nsauvegarder")
ev("== ri_epave_ev\nsi_pas vu_ri_epave\nattendre 10\nsecousse 30\ndialogue ri_epave_avant\ndrapeau vu_ri_epave")
ev("== ri_apres_epave\ndialogue ri_epave_vaincue\ndrapeau ri_epave\n@@EPAVE@@sauvegarder")
ev("== ri_corde_ev\ndialogue_selon ri_cloche ri_ricl_fini ri_corde\narreter_si ri_cloche\nsecousse 30\ndrapeau ri_cloche\nsauvegarder")
ev("== ri_horizon_ev\nsi_pas vu_ri_horizon\nattendre 20\nsecousse 30\ndialogue ri_horizon\ndrapeau vu_ri_horizon")
ev("== ri_apres_vague\nmusique rien\ndialogue ri_vague_vaincue\ncinematique riv_fermer\ndialogue ri_fermer_cine\nattendre 40\nsecousse 40\ndialogue ri_fermer_2\ndrapeau ri_vague\ndrapeau ri_mer\nfin_cinematique\nflash\naller riv_barque fond")
ev("== ri_plage_ev\nsi_pas vu_ri_plage\nattendre 20\ndialogue ri_plage\ncinematique riv_mer\nattendre 90\ndialogue ri_mer_cine\nattendre 60\nfin_cinematique\ndrapeau vu_ri_plage\nsauvegarder")
ev("== ri_soir_mer_ev\nsi_pas vu_ri_soir_mer\nattendre 20\ndialogue ri_soir_mer\ncinematique riv_ombres\ndialogue ri_ombres_cine\nattendre 60\nfin_cinematique\ndrapeau vu_ri_soir_mer\nsauvegarder")
ev("== ri_terrasse_ev\nsi_pas vu_ri_terrasse\nattendre 20\ndialogue ri_terrasse\nobjet La vieille feuille\ndrapeau vu_ri_terrasse\nsauvegarder")
ev("== ri_salon_soir_ev\nsi_pas vu_ri_salon_soir\nattendre 20\ndialogue ri_salon_soir\nseul P_KAEL\ndrapeau vu_ri_salon_soir\nsauvegarder")
# La chambre (la mort d'Angel, le lieu et qui est là : DidiKaria ; les paroles : PROPOSITION)
ev("== ri_porte_ev\ndialogue ri_porte_choix\nchoix riporte 1 S'approcher|Attendre encore\narreter_si_pas choix_riporte\ndialogue ri_porte\nmusique rien\ncinematique riv_chambre\ndialogue ri_chambre_1\ndialogue ri_chambre_2\ncinematique riv_pose\ndialogue ri_chambre_3\ndialogue ri_chambre_4\ncinematique riv_fenetre\nattendre 60\ndialogue ri_chambre_5\nattendre 150\ndialogue ri_chambre_6\nattendre 150\ndrapeau angel_mort\nfin_cinematique\naller riv_aube nuit")
ev("== ri_aube_cine_ev\nsi_pas vu_ri_greve_aube\nattendre 20\ndialogue ri_greve_aube\ncinematique riv_aube\ndialogue ri_aube_cine\nattendre 90\nfin_cinematique\ndrapeau vu_ri_greve_aube\nsauvegarder")
ev("== ri_leo_aube_ev\ndialogue ri_leo_aube")
ev("== ri_porte_suivante_ev\ndialogue ri_porte_suivante\nchoix rifin 1 Rentrer|Regarder encore\narreter_si_pas choix_rifin\nflash\nseul P_KARIA\naller epi_rue arrivee")
ev("== c6_repartir_8_ev\ndialogue c6_repartir\nchoix c6rep 1 On repart|On reste un peu\narreter_si_pas choix_c6rep\nflash\naller riv_dune perron")


if __name__ == "__main__":
    SUITE = {"ri_ribr_ev": "\nobjet Sel de la dernière marée\nsauvegarder"}
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s%s" % (ev_id, ouvre, sc, SUITE.get(ev_id, "")))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@EPAVE@@": ouvre(ancres, "ri_epave")}
    S.update({"@@M%d@@" % k: ouvre(c, "marees_ri%d" % k) for k, c in enumerate((maree1, maree2, maree3, maree4), 1)})
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for k, c in enumerate(CARTES):                              # du sable doré ; au fond de la mer, plus froid (pas de dune verte)
        c.l("teinte %d %d %d" % ((97 + k % 3, 96 + k % 3, 100) if "_f_" in c.nom else (100, 97 + k % 3, 90 + (k * 5) % 8)))
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(62, "Chapitre 6, le Rivage", M["outil"])
    print("riv :", n, "cartes")
    if "solutions" in sys.argv:
        for k, s in SOLUTIONS.items(): print("  -", k, ":", s)

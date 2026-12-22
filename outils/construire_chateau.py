#!/usr/bin/env python3
"""Construit le CHÂTEAU DE NOX (cartes/chateau_*.txt), 70 cartes. Fin du chapitre 1.

Demande de DidiKaria du 15/12/2026 : « fait le château (en 70 maps) ».
Ce qui vient de l'histoire de DidiKaria (conception/chapitre1.md) :
  - après les 8 mondes, le groupe arrive au château de Nox, où « quelques puzzles et
    pièges sont au rendez-vous » ;
  - au combat de fin de chapitre (scripté), Angel est tué en voulant sauver Elior
    d'une mort certaine. Nox en est responsable (fiche de Nox §8).
Ce qui vient de la fiche de Nox : il agit seul, sans allié ni serviteur (les ennemis
du château sont donc des FORMES D'OMBRE créées par sa magie) ; il manipule et exploite
les faiblesses des autres ; il veut vivre sans aucune règle ; il annule la magie tant
qu'il reste concentré.
Tout le reste (plan, salles, pièges, épreuves, textes) : PROPOSITION. Rien n'est dit
de ce qui se passe après la mort d'Angel (l'écran passe au noir : fin du chapitre 1).

Caractères du thème « chateau » :
  ~ le vide   * pointes levées   + pointes baissées (elles montent et descendent seules)
  | torche   ; statue noire   " barrière d'ombre   ? orbe   { trône   } chandelier
  ) rideau   ' forme d'ombre   . dalle fêlée (piège : elle s'effondre)   0 9 ! rochers
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, relier_escalier, ev, ecrire_evenements, tout_ecrire, EVENEMENTS, BLOQUANT  # noqa: E402

BLOQUANT.add(".")      # on vérifie qu'on peut toujours passer SANS marcher sur une dalle fêlée

M = {"prefixe": "chateau_", "titre": "Château de Nox", "lieu": "Château", "outil": "construire_chateau.py",
     "ambiance": "poussiere"}
T = "chateau"
OBJETS_COFFRE = {"Datte dorée": "nx_coffre_datte", "Champignon doré": "nx_coffre_champignon",
                 "Plume de vent": "nx_coffre_plume", "Ration du rempart": "nx_coffre_ration",
                 "Bouillon de pluie": "nx_coffre_bouillon"}


def C(court, num, titre, lieu, w, h, ext=False, **k):
    if ext:
        return Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord="~", **k)
    return Carte(M, court, num, titre, lieu, w, h, T, interieur=True, fond=",", **k)


def coffre(c, id_, x, y, objet, texte=None):
    c[x, y] = "c"
    c.l("coffre %s %d %d %s %s" % (id_, x, y, texte or OBJETS_COFFRE[objet], objet))
    c.voir(x, y, "coffre " + id_)


def arrivee(c, scene, apres=None, flag=None):
    flag = flag or "vu_" + c.nom
    e = "nx_arr_" + c.court
    ev("== %s\nsi_pas %s\ndialogue %s\n%sdrapeau %s" % (e, flag, scene, ("dialogue %s\n" % apres) if apres else "", flag))
    c.debut.append("au_chargement " + e)


def pointes(c, x0, y0, x1, y1):
    """Une bande de pointes qui montent et descendent (on passe quand elles sont baissées)."""
    c.rect(x0, y0, x1, y1, "+")


def trappes(c, cases, retour):
    """Dalles fêlées : marcher dessus et elles s'effondrent (retour à l'entrée de la salle)."""
    for (x, y) in cases:
        c[x, y] = "."
        c.l("declencheur %d %d nx_trappe_%s" % (x, y, c.court))
    ev("== nx_trappe_%s\nsecousse 8\ndialogue nx_trappe\naller %s %s" % (c.court, c.nom, retour))


def rochers(c, paires, id_, evn, apres):
    for (rx, ry, px, py) in paires:
        c[rx, ry] = "0"; c[px, py] = "9"
    c.l("plaques %s %s" % (id_, evn), "sol_rocher ,")
    ev("== %s\n%s" % (evn, apres.strip("\n")))


def porte_plaques(c, x, y, id_, scene):
    c[x, y] = "D"
    c.ouvrir.append((x, y, "O"))
    c.l("si plaques_%s tuile %d %d O" % (id_, x, y))
    rochers_ev = "tuile %d %d O\nflash\ndialogue %s" % (x, y, scene)
    return rochers_ev


def barriere(c, cases, drapeau):
    for (x, y) in cases:
        c[x, y] = '"'
        c.ouvrir.append((x, y, ","))
        c.l("si %s tuile %d %d ," % (drapeau, x, y))


def salle(c, piliers=(), torches=True):
    for (x, y) in piliers:
        c[x, y] = "p"
    if torches:
        for x in range(3, c.w - 3, 5):
            if c[x, 2] == ",":
                c[x, 2] = "|"


# =============================================================================
# Les 70 cartes
# =============================================================================
# I. L'approche
cercle = C("cercle", 1, "Le Cercle de la Brèche (arrivée)", "Cercle de la Brèche", 22, 16, ext=True)
lande = C("lande", 2, "La Lande noire", "Lande noire", 28, 22, ext=True)
pont = C("pont", 3, "Le Pont des Ombres", "Pont des Ombres", 16, 28, ext=True)
jardins = C("jardins", 4, "Les Jardins de pierre", "Jardins de pierre", 28, 22, ext=True)
parvis = C("parvis", 5, "Le Parvis du château", "Parvis", 26, 20, ext=True)
vestibule = C("vestibule", 6, "Le Vestibule", "Vestibule", 22, 16)
# II. La cour et l'aile basse
cour = C("grande_cour", 7, "La Grande Cour", "Grande Cour", 30, 24, ext=True)
ecuries = C("ecuries", 8, "Les Écuries vides", "Écuries", 20, 14)
cuisines = C("cuisines", 9, "Les Cuisines", "Cuisines", 20, 14)
cellier = C("cellier", 10, "Le Cellier", "Cellier", 20, 16)
gardes = C("salle_gardes", 11, "La Salle des Gardes", "Salle des Gardes", 22, 16)
lavoir = C("lavoir", 12, "Le Lavoir", "Lavoir", 18, 14)
cour_int = C("cour_interieure", 13, "La Cour intérieure", "Cour intérieure", 26, 20, ext=True)
portraits = C("galerie_portraits", 14, "La Galerie des cadres vides", "Galerie des cadres", 28, 14)
echos = C("salle_echos", 15, "La Salle des Échos", "Salle des Échos", 20, 16)
biblio = C("bibliotheque", 16, "La Bibliothèque noire", "Bibliothèque noire", 24, 18)
cartes = C("salle_cartes", 17, "La Salle des Cartes", "Salle des Cartes", 20, 14)
hub = C("grand_escalier", 18, "Le Grand Escalier", "Grand Escalier", 30, 22)
# III. Aile ouest : les pièges
o = [C("ouest_%d" % i, 18 + i, t, "Aile ouest — " + l, w, h) for i, (t, l, w, h) in enumerate([
    ("Aile ouest — L'entrée", "Entrée", 20, 14),
    ("Aile ouest — Le Couloir des Pointes", "Couloir des Pointes", 28, 12),
    ("Aile ouest — La Salle des Dalles", "Salle des Dalles", 22, 18),
    ("Aile ouest — La Salle des Rochers", "Salle des Rochers", 22, 18),
    ("Aile ouest — Le Long Couloir", "Long Couloir", 30, 12),
    ("Aile ouest — La Salle des Leviers", "Salle des Leviers", 24, 16),
    ("Aile ouest — La Galerie du Vide", "Galerie du Vide", 26, 18),
    ("Aile ouest — La Salle obscure", "Salle obscure", 22, 16),
    ("Aile ouest — Le Couloir des Trappes", "Couloir des Trappes", 28, 14),
    ("Aile ouest — La Salle des Statues", "Salle des Statues", 22, 18),
    ("Aile ouest — L'Antichambre", "Antichambre ouest", 20, 14),
    ("Aile ouest — La Salle de la Grande Forme", "Salle de la Grande Forme", 24, 18),
], start=1)]
# IV. Aile est : les épreuves (couloir + salle, pour chacun des huit compagnons)
EPREUVES = [("kael", "Kaël"), ("leo", "Léo"), ("noam", "Noam"), ("elina", "Élina"), ("soren", "Soren"),
            ("seth", "Seth"), ("elior", "Elior"), ("angel", "Angel")]
est_c, est_e = [], []
for i, (k, nom) in enumerate(EPREUVES):
    est_c.append(C("est_couloir_%d" % (i + 1), 31 + 2 * i, "Aile est — Couloir %d" % (i + 1),
                   "Aile est — Couloir %d" % (i + 1), 24, 12))
    est_e.append(C("epreuve_" + k, 32 + 2 * i, "Aile est — L'Épreuve de " + nom,
                   "Épreuve de " + nom, 22, 16))
# V. Les souterrains
s = [C("sous_%d" % i, 46 + i, t, "Souterrains — " + l, w, h) for i, (t, l, w, h) in enumerate([
    ("Souterrains — La Descente", "Descente", 18, 16),
    ("Souterrains — Les Cachots vides", "Cachots vides", 28, 18),
    ("Souterrains — Les Oubliettes", "Oubliettes", 22, 18),
    ("Souterrains — La Citerne", "Citerne", 26, 18),
    ("Souterrains — Les Catacombes", "Catacombes", 26, 20),
    ("Souterrains — Les Catacombes profondes", "Catacombes profondes", 26, 20),
    ("Souterrains — La Salle des Cages", "Salle des Cages", 22, 16),
    ("Souterrains — La Forge noire", "Forge noire", 22, 16),
    ("Souterrains — Le Passage secret", "Passage secret", 28, 10),
    ("Souterrains — La Crypte", "Crypte", 22, 18),
    ("Souterrains — Le Puits d'ombre", "Puits d'ombre", 20, 18),
    ("Souterrains — La Salle de l'Écho", "Salle de l'Écho", 24, 18),
], start=1)]
# VI. Les tours
tw = [C("tour_%d" % i, 58 + i, t, "Tours — " + l, w, h, ext=e) for i, (t, l, w, h, e) in enumerate([
    ("Tours — Le Pied de la tour nord", "Pied de la tour nord", 18, 14, False),
    ("Tours — L'Escalier de la tour nord", "Escalier nord", 16, 18, False),
    ("Tours — Le Sommet de la tour nord", "Sommet nord", 18, 16, False),
    ("Tours — Le Chemin de ronde", "Chemin de ronde", 30, 12, True),
    ("Tours — Le Pont suspendu", "Pont suspendu", 30, 14, True),
    ("Tours — Le Pied de la tour sud", "Pied de la tour sud", 18, 14, False),
    ("Tours — Le Sommet de la tour sud", "Sommet sud", 18, 16, False),
    ("Tours — La Chambre du Ciel", "Chambre du Ciel", 18, 14, False),
], start=1)]
# VII. Le donjon final
porte_t = C("porte_tenebres", 67, "Le Donjon — La Porte des Ténèbres", "Porte des Ténèbres", 22, 16)
galerie = C("galerie_finale", 68, "Le Donjon — La Galerie des Adieux", "Galerie des Adieux", 26, 14)
antich = C("antichambre", 69, "Le Donjon — L'Antichambre du Trône", "Antichambre du Trône", 22, 16)
trone = C("salle_trone", 70, "Le Donjon — La Salle du Trône (fin du chapitre 1)", "Salle du Trône", 26, 22)

# =============================================================================
# Passages
# =============================================================================
relier(cercle, "N", 10, lande, "S", 13)
relier(lande, "N", 13, pont, "S", 7)
relier(pont, "N", 7, jardins, "S", 13)
relier(jardins, "N", 13, parvis, "S", 12)
relier(parvis, "N", 12, vestibule, "S", 10)
relier(vestibule, "N", 10, cour, "S", 14)
relier(cour, "O", 11, ecuries, "E", 6)
relier(cour, "E", 11, cuisines, "O", 6)
relier(cuisines, "N", 9, cellier, "S", 9)
relier(cour, "N", 14, cour_int, "S", 12)
relier(cour_int, "O", 9, gardes, "E", 7)
relier(cour_int, "E", 9, lavoir, "O", 6)
relier(cour_int, "N", 12, portraits, "S", 13)
relier(portraits, "E", 6, echos, "O", 7)
relier(echos, "N", 9, biblio, "S", 11)
relier(portraits, "O", 6, cartes, "E", 6)
relier(portraits, "N", 13, hub, "S", 14)
relier(hub, "O", 9, o[0], "E", 6)
for a, b in zip(o, o[1:]):
    relier(a, "N", a.w // 2 - 1, b, "S", b.w // 2 - 1)
relier(hub, "E", 9, est_c[0], "O", 5)
for i in range(8):
    relier(est_c[i], "N", 11, est_e[i], "S", 10)
    if i < 7:
        relier(est_c[i], "E", 5, est_c[i + 1], "O", 5)
relier_escalier(hub, 5, 18, s[0], 8, 13)
for a, b in zip(s, s[1:]):
    relier(a, "E", a.h // 2 - 1, b, "O", b.h // 2 - 1)
relier_escalier(hub, 24, 18, tw[0], 8, 11)
relier(tw[0], "N", 8, tw[1], "S", 7)
relier(tw[1], "N", 7, tw[2], "S", 8)
relier(tw[2], "E", 7, tw[3], "O", 5)
relier(tw[3], "E", 5, tw[4], "O", 6)
relier(tw[4], "E", 6, tw[5], "O", 6)
relier(tw[5], "N", 8, tw[6], "S", 8)
relier(tw[6], "N", 8, tw[7], "S", 8)
relier(hub, "N", 14, porte_t, "S", 10)
relier(porte_t, "N", 10, galerie, "S", 12)
relier(galerie, "N", 12, antich, "S", 10)
relier(antich, "N", 10, trone, "S", 12)

# =============================================================================
# I. L'approche
# =============================================================================
c = cercle
for (x, y) in ((10, 7), (11, 7), (10, 8), (11, 8)):
    c[x, y] = "R"
c.entree("arrivee", 11, 10, "haut")
for (x, y) in ((10, 7), (11, 7), (10, 8), (11, 8)):
    c.l("sortie %d %d sablier_cercle arrivee" % (x, y))
c.debut.append("au_chargement nx_arrivee")
coffre(c, "ch_cercle", 19, 13, "Datte dorée")
c.garnir(";|", 6)

c = lande
c.rect(3, 4, 7, 7, "~"); c.rect(20, 12, 24, 16, "~")
c.l("rencontre 9 12 lames", "rencontre 19 6 ailes")
coffre(c, "lande1", 26, 2, "Champignon doré")
arrivee(c, "nx_lande")
c.garnir(";", 10)

c = pont                      # un pont étroit au-dessus du vide, des dalles fêlées
c.rect(1, 1, 14, 26, "~")
c.rect(6, 1, 9, 26, ",")
trappes(c, [(6, 8), (7, 8), (8, 13), (9, 13), (6, 18), (7, 18), (8, 22), (9, 22)], "lande")
for y in range(3, 26, 4):
    c[5, y] = "|"; c[10, y] = "|"
arrivee(c, "nx_pont")
c.l("rencontre 7 4 ailes")

c = jardins
for (x, y) in ((5, 5), (9, 5), (18, 5), (22, 5), (5, 15), (9, 15), (18, 15), (22, 15), (13, 9)):
    c[x, y] = ";"
c.l("panneau 13 9 nx_statue_jardin")
coffre(c, "ch_jardins1", 1, 20, "Plume de vent")
coffre(c, "jardins2", 26, 1, "Datte dorée")
c.l("rencontre 7 11 griffes", "rencontre 20 11 lames")
arrivee(c, "nx_jardins")
c.garnir(";", 8)

c = parvis                    # la porte du château, fermée par un sceau d'ombre (Angel)
c.rect(1, 1, 24, 6, "#")
c.rect(12, 1, 13, 6, ",")
c[12, 6] = '"'; c[13, 6] = '"'
c.ouvrir += [(12, 6, ","), (13, 6, ",")]
c.l("sceau parvis 12 6 nx_sceau_parvis", "si sceau_parvis tuile 12 6 ,", "si sceau_parvis tuile 13 6 ,")
c.voir(12, 7, "sceau")
ev("== nx_sceau_parvis\ntuile 12 6 ,\ntuile 13 6 ,\nflash\ndialogue nx_parvis_ouvert")
for x in (4, 8, 17, 21):
    c[x, 9] = "|"
c[2, 17] = "S"; c.voir(2, 17, "cristal")
c.l("rencontre 6 14 ch_ombres", "rencontre 19 14 lames")
arrivee(c, "nx_parvis")

c = vestibule
salle(c, [(4, 6), (17, 6), (4, 11), (17, 11)])
c[10, 7] = ")"; c[11, 7] = ")"
c.rect(10, 7, 11, 7, ",")
arrivee(c, "nx_vestibule", "nx_voix_bienvenue")

# =============================================================================
# II. La cour et l'aile basse
# =============================================================================
c = cour
for (x, y) in ((6, 5), (23, 5), (6, 18), (23, 18)):
    c[x, y] = "*"
c.rect(13, 9, 16, 12, "~"); c[14, 10] = ";"
c.l("panneau 14 10 nx_fontaine_seche")
coffre(c, "ch_cour1", 28, 22, "Ration du rempart")
c.l("rencontre 8 12 lames", "rencontre 21 12 griffes", "rencontre 14 4 ailes")
arrivee(c, "nx_cour")
c.garnir(";", 10)

c = ecuries
for x in range(2, 18, 3):
    c.rect(x, 2, x, 6, "#")
c.l("panneau 3 8 nx_ecuries_vides")
coffre(c, "ecuries1", 17, 3, "Champignon doré")
arrivee(c, "nx_ecuries")

c = cuisines
c.rect(3, 3, 8, 3, "T"); c.rect(12, 3, 16, 3, "T"); c[2, 9] = "o"; c[17, 9] = "o"
c.l("panneau 3 3 nx_cuisines_table")
coffre(c, "cuisines1", 17, 11, "Datte dorée")
arrivee(c, "nx_cuisines")

c = cellier                   # deux rochers à pousser pour ouvrir la réserve
c.rect(14, 2, 14, 13, "#"); c[14, 7] = "D"
c.ouvrir.append((14, 7, "O"))
c.l("si plaques_cellier tuile 14 7 O")
rochers(c, [(5, 6, 5, 3), (10, 10, 10, 13)], "cellier", "nx_rochers_cellier",
        "tuile 14 7 O\nflash\ndialogue nx_porte_ouverte")
coffre(c, "cellier1", 17, 4, "Ration du rempart")
coffre(c, "cellier2", 17, 11, "Plume de vent")
arrivee(c, "nx_cellier")

c = gardes                    # pointes
salle(c)
pointes(c, 6, 2, 6, 13); pointes(c, 11, 2, 11, 13); pointes(c, 16, 2, 16, 13)
coffre(c, "gardes1", 2, 3, "Champignon doré")
c.l("rencontre 13 8 lames")
arrivee(c, "nx_gardes", "nx_pointes_aide")

c = lavoir
c.rect(4, 4, 13, 8, "~")
c.l("panneau 4 10 nx_lavoir")
coffre(c, "lavoir1", 16, 11, "Bouillon de pluie")
arrivee(c, "nx_lavoir")

c = cour_int
c.rect(9, 6, 16, 12, ";")
c.rect(10, 7, 15, 11, ",")
c[12, 12] = ","
c[12, 9] = "?"
c.l("panneau 12 9 nx_orbe_cour")
c.voir(12, 10, "orbe")
c.l("rencontre 5 15 ch_ombres", "rencontre 20 15 cauchemar")
c[23, 3] = "S"; c.voir(23, 3, "cristal")
arrivee(c, "nx_cour_int")

c = portraits
salle(c, torches=False)
for x in range(2, 26, 3):
    c[x, 2] = "Q"
c.l("panneau 5 2 nx_cadres_vides", "panneau 20 2 nx_cadre_brise")
arrivee(c, "nx_portraits", "nx_voix_portraits")

c = echos
salle(c, [(5, 5), (14, 5), (5, 10), (14, 10)])
c[9, 7] = "R"
c.l("examiner 9 7 nx_echo_ev")
ev("== nx_echo_ev\ndialogue nx_echo")
coffre(c, "ch_echos1", 18, 13, "Datte dorée")
arrivee(c, "nx_echos")

c = biblio
for y in (4, 8, 12):
    c.rect(2, y, 9, y, "e"); c.rect(14, y, 21, y, "e")
c.l("panneau 2 4 nx_livre_regles", "panneau 14 8 nx_livre_liberte", "panneau 2 12 nx_livre_dechire")
coffre(c, "ch_biblio1", 22, 15, "Plume de vent")
arrivee(c, "nx_biblio")

c = cartes
c.rect(6, 5, 13, 8, "T")
c.l("panneau 6 5 nx_carte_mondes", "panneau 13 8 nx_carte_croix")
coffre(c, "cartes1", 2, 11, "Champignon doré")
arrivee(c, "nx_cartes")

c = hub                       # le grand escalier : la porte des ténèbres au nord
salle(c, [(9, 6), (20, 6), (9, 14), (20, 14)])
c.rect(13, 1, 16, 3, ",")
c[14, 2] = '"'; c[15, 2] = '"'
c.ouvrir += [(14, 2, ","), (15, 2, ",")]
c.l("si porte_tenebres_ouverte tuile 14 2 ,", "si porte_tenebres_ouverte tuile 15 2 ,",
    "examiner 14 3 nx_porte_tenebres_ev")
c[14, 3] = ","
ev("""== nx_porte_tenebres_ev
arreter_si porte_tenebres_ouverte
dialogue nx_porte_tenebres
arreter_si_moins eclat_ 8
arreter_si_pas_objet Clé d'argent
arreter_si_pas_objet Clé d'ombre
arreter_si_pas_objet Clé du ciel
retirer_objet Clé d'argent
retirer_objet Clé d'ombre
retirer_objet Clé du ciel
tuile 14 2 ,
tuile 15 2 ,
secousse 20
flash
dialogue nx_porte_tenebres_ouverte
drapeau porte_tenebres_ouverte""")
c[2, 19] = "S"; c.voir(2, 19, "cristal")
arrivee(c, "nx_hub", "nx_voix_xavier")

# =============================================================================
# III. Aile ouest : les pièges (la Clé d'argent)
# =============================================================================
o1, o2, o3, o4, o5, o6, o7, o8, o9, o10, o11, o12 = o
salle(o1); coffre(o1, "o1", 17, 11, "Datte dorée"); arrivee(o1, "nx_ouest")
o1.l("rencontre 6 8 lames")

pointes(o2, 6, 2, 7, 10); pointes(o2, 13, 2, 14, 10); pointes(o2, 20, 2, 21, 10)
coffre(o2, "o2", 26, 2, "Champignon doré"); arrivee(o2, "nx_pointes_couloir")

trappes(o3, [(x, y) for x in range(4, 18) for y in range(6, 12) if (x * 7 + y * 3) % 5 == 0 and x != 10],
        "ouest_2")
o3.rect(10, 2, 10, 15, ",")
o3.l("panneau 3 3 nx_dalles_indice"); o3[3, 3] = "q"
coffre(o3, "o3", 20, 2, "Plume de vent"); arrivee(o3, "nx_dalles")

o4.rect(1, 9, 20, 9, "#"); o4[10, 9] = "D"; o4.ouvrir.append((10, 9, "O"))
o4.l("si plaques_ouest4 tuile 10 9 O")
rochers(o4, [(5, 13, 5, 16), (15, 12, 15, 15)], "ouest4", "nx_rochers_ouest4",
        "tuile 10 9 O\nflash\ndialogue nx_porte_ouverte")
coffre(o4, "o4", 1, 3, "Datte dorée"); arrivee(o4, "nx_rochers")

pointes(o5, 5, 2, 5, 10); pointes(o5, 10, 2, 11, 10); pointes(o5, 17, 2, 17, 10); pointes(o5, 23, 2, 24, 10)
o5.l("rencontre 14 6 griffes"); arrivee(o5, "nx_long_couloir")

o6.rect(1, 6, 22, 6, "#"); o6[11, 6] = "D"; o6.ouvrir.append((11, 6, "O"))
for i, x in enumerate((4, 9, 14, 19)):
    o6[x, 10] = str(i + 1)
o6.l("enigme 4213 porte 11 6 ok nx_leviers_ok erreur nx_leviers_erreur",
     "si enigme_chateau_ouest_6 tuile 11 6 O", "panneau 2 12 nx_leviers_indice")
o6[2, 12] = ";"
coffre(o6, "o6", 22, 3, "Champignon doré"); arrivee(o6, "nx_leviers")

o7.rect(1, 6, 24, 10, "~")
o7.l("portail nxvide 5 12", "portail nxvide 19 4"); o7[5, 12] = "@"; o7[19, 4] = "@"
o7.voir(5, 12, "portail"); o7.ouvrir += [(19, y, ",") for y in range(6, 11)]
coffre(o7, "o7", 2, 3, "Datte dorée"); arrivee(o7, "nx_vide")

for (k, (x, y)) in enumerate(((4, 4), (17, 4), (10, 12))):
    o8[x, y] = "<"
    o8.l("brasero ouest%d %d %d nx_feu_ouest" % (k + 1, x, y), "si brasero_ouest%d tuile %d %d >" % (k + 1, x, y))
    o8.voir(x, y, "brasero")
ev("== nx_feu_ouest\nattendre 10\nflash\ndialogue nx_feu")
coffre(o8, "o8", 20, 13, "Plume de vent"); arrivee(o8, "nx_obscure")

trappes(o9, [(x, y) for x in range(3, 25) for y in range(3, 11) if (x + y * 2) % 7 == 0 and y not in (6, 7)],
        "ouest_8")
pointes(o9, 13, 2, 13, 11)
coffre(o9, "o9", 26, 2, "Champignon doré"); arrivee(o9, "nx_couloir_trappes")

o10.rect(1, 8, 20, 8, "#"); o10[10, 8] = ";"
o10.l("roc statue 10 8 nx_roc_statue", "si roc_statue tuile 10 8 ,"); o10.ouvrir.append((10, 8, ","))
o10.voir(10, 9, "statue")
ev("== nx_roc_statue\ntuile 10 8 ,\nsecousse 10\ndialogue nx_statue_brisee")
for x in (4, 16):
    o10[x, 4] = ";"; o10[x, 13] = ";"
coffre(o10, "o10", 2, 3, "Datte dorée"); arrivee(o10, "nx_statues")

salle(o11, [(5, 5), (14, 5)]); o11[17, 10] = "S"; o11.voir(17, 10, "cristal")
arrivee(o11, "nx_antichambre_ouest")

salle(o12, [(5, 5), (18, 5), (5, 13), (18, 13)])
o12.l("si_pas grande_forme_vaincue rencontre 11 8 grande_forme nx_grande_forme_vaincue")
o12.voir(11, 9, "Grande Forme")
ev("== nx_grande_forme_vaincue\ndialogue nx_grande_forme_battue\nobjet Clé d'argent\ndrapeau grande_forme_vaincue")
coffre(o12, "o12", 22, 15, "Ration du rempart"); arrivee(o12, "nx_grande_forme")

# =============================================================================
# IV. Aile est : les huit épreuves (chacune donne un Éclat de la Porte)
# =============================================================================
for i, cc in enumerate(est_c):
    salle(cc)
    if i % 2:
        pointes(cc, 7, 2, 7, 10); pointes(cc, 16, 2, 16, 10)
    else:
        cc.l("rencontre 6 6 %s" % ("lames", "griffes", "orbes", "reflets_o", "ombres", "ailes", "cauchemar",
                                    "ombres")[i])
    if i in (2, 5):
        cc[2, 9] = "S"; cc.voir(2, 9, "cristal")
    coffre(cc, "est_c%d" % (i + 1), 21, 9,
           ("Datte dorée", "Champignon doré", "Plume de vent", "Ration du rempart")[i % 4])
    arrivee(cc, "nx_est_couloir")


def eclat(nom, apres=""):
    ev("""== nx_eclat_%s
%sdialogue nx_epreuve_%s_fin
objet Éclat de la Porte
drapeau eclat_%s""" % (nom, apres, nom, nom))


kae, leo_, noa, eli, sor, set_, eli2, ang = est_e
# Kaël : un gouffre et deux pierres de portail ; l'éclat est de l'autre côté
kae.rect(1, 6, 20, 9, "~")
kae.l("portail nxkael 4 11", "portail nxkael 17 4"); kae[4, 11] = "@"; kae[17, 4] = "@"
kae.voir(4, 11, "portail"); kae.ouvrir += [(17, y, ",") for y in range(6, 10)]
kae[10, 3] = "?"; kae.l("si_pas eclat_kael examiner 10 3 nx_eclat_kael"); kae.voir(10, 4, "éclat")
eclat("kael")
# Léo : trois braseros dans le noir
for (k, (x, y)) in enumerate(((4, 5), (17, 5), (10, 11))):
    leo_[x, y] = "<"
    leo_.l("brasero epleo%d %d %d nx_feu_leo" % (k + 1, x, y), "si brasero_epleo%d tuile %d %d >" % (k + 1, x, y))
    leo_.voir(x, y, "brasero")
ev("== nx_feu_leo\nattendre 10\nflash\narreter_si_moins brasero_epleo 3\narreter_si eclat_leo\n"
   "dialogue nx_epreuve_leo_fin\nobjet Éclat de la Porte\ndrapeau eclat_leo")
# Noam : deux ombres prisonnières
noa.l("ombre epnoam1 5 5 nx_ombre_noam", "ombre epnoam2 16 10 nx_ombre_noam")
noa.voir(5, 5, "ombre"); noa.voir(16, 10, "ombre")
ev("== nx_ombre_noam\ndialogue nx_ombre_liberee\narreter_si_moins ombre_epnoam 2\narreter_si eclat_noam\n"
   "dialogue nx_epreuve_noam_fin\nobjet Éclat de la Porte\ndrapeau eclat_noam")
# Élina : un orbe corrompu à purifier
eli[10, 5] = "?"
eli.l("source epelina 10 5 nx_eclat_elina nx_orbe_purifie"); eli.voir(10, 6, "orbe")
eclat("elina")
# Soren : une statue qui ferme le passage
sor.rect(1, 7, 20, 7, "#"); sor[10, 7] = ";"
sor.l("roc epsoren 10 7 nx_eclat_soren", "si roc_epsoren tuile 10 7 ,"); sor.ouvrir.append((10, 7, ","))
sor.voir(10, 8, "statue")
eclat("soren", "tuile 10 7 ,\nsecousse 10\n")
# Seth : une forme d'ombre qui garde l'éclat
set_.rect(1, 7, 20, 7, "#"); set_[10, 7] = "'"
set_.l("provoc epseth 10 7 nx_eclat_seth", "si provoc_epseth tuile 10 7 ,"); set_.ouvrir.append((10, 7, ","))
set_.voir(10, 8, "forme d'ombre")
eclat("seth", "tuile 10 7 ,\n")
# Elior : un orbe à protéger pendant que les ombres frappent
eli2[10, 5] = "?"
eli2.l("egide epelior 10 5 nx_eclat_elior"); eli2.voir(10, 6, "orbe")
eclat("elior")
# Angel : un sceau d'ombre
ang.rect(1, 7, 20, 7, "#"); ang[10, 7] = '"'
ang.l("sceau epangel 10 7 nx_eclat_angel", "si sceau_epangel tuile 10 7 ,"); ang.ouvrir.append((10, 7, ","))
ang.voir(10, 8, "sceau")
eclat("angel", "tuile 10 7 ,\nflash\n")
for (k, _), cc in zip(EPREUVES, est_e):
    salle(cc)
    arrivee(cc, "nx_epreuve_%s_voix" % k)

# =============================================================================
# V. Les souterrains (la Clé d'ombre)
# =============================================================================
s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12 = s
arrivee(s1, "nx_descente"); coffre(s1, "s1", 16, 2, "Datte dorée")
for x in range(3, 26, 5):                                    # les cachots vides
    s2.rect(x, 2, x + 3, 5, "#"); s2.rect(x + 1, 3, x + 2, 5, ","); s2[x + 1, 5] = "b"
s2.l("panneau 4 6 nx_cachot"); arrivee(s2, "nx_cachots", "nx_cachots_seth")
s2.l("rencontre 14 12 griffes")
trappes(s3, [(x, y) for x in range(3, 19) for y in range(4, 14) if (x * 3 + y) % 6 == 0 and x != 11], "sous_2")
s3.rect(11, 2, 11, 15, ","); coffre(s3, "s3", 20, 2, "Champignon doré"); arrivee(s3, "nx_oubliettes")
s4.rect(5, 4, 20, 13, "~"); s4.rect(5, 8, 20, 8, "="); arrivee(s4, "nx_citerne")
coffre(s4, "s4", 24, 15, "Bouillon de pluie")
pointes(s5, 8, 2, 8, 17); pointes(s5, 17, 2, 17, 17); s5.l("rencontre 12 9 ch_ombres"); arrivee(s5, "nx_catacombes")
for x in range(4, 23, 4):
    s5[x, 3] = ";"
s6.rect(1, 9, 24, 9, "#"); s6[12, 9] = "D"; s6.ouvrir.append((12, 9, "O"))
s6.l("si plaques_sous6 tuile 12 9 O")
rochers(s6, [(6, 14, 6, 17), (19, 13, 19, 16)], "sous6", "nx_rochers_sous6",
        "tuile 12 9 O\nflash\ndialogue nx_porte_ouverte")
pointes(s6, 3, 2, 3, 8); arrivee(s6, "nx_catacombes_2")
for x in range(3, 20, 4):
    s7.rect(x, 3, x + 2, 5, "b")
s7.l("panneau 3 6 nx_cages_texte"); coffre(s7, "s7", 20, 13, "Datte dorée"); arrivee(s7, "nx_cages")
s8.rect(3, 3, 6, 4, "X"); s8[15, 4] = "<"
s8.l("brasero forge 15 4 nx_feu_forge", "si brasero_forge tuile 15 4 >"); s8.voir(15, 5, "forge")
ev("== nx_feu_forge\nattendre 10\nflash\ndialogue nx_forge")
coffre(s8, "s8", 20, 13, "Ration du rempart"); arrivee(s8, "nx_forge_noire")
pointes(s9, 6, 2, 6, 7); pointes(s9, 12, 2, 13, 7); pointes(s9, 20, 2, 20, 7)
arrivee(s9, "nx_passage"); s9[26, 2] = "S"; s9.voir(26, 2, "cristal")
s10.rect(1, 8, 20, 8, "#"); s10[10, 8] = "D"; s10.ouvrir.append((10, 8, "O"))
for i, x in enumerate((4, 8, 12, 16)):
    s10[x, 12] = str(i + 1)
s10.l("enigme 1342 porte 10 8 ok nx_leviers_ok erreur nx_leviers_erreur",
      "si enigme_chateau_sous_10 tuile 10 8 O", "panneau 2 14 nx_crypte_indice")
s10[2, 14] = ";"
coffre(s10, "s10", 19, 3, "Champignon doré"); arrivee(s10, "nx_crypte")
s11.rect(7, 6, 12, 11, "~"); s11.l("rencontre 4 13 cauchemar"); arrivee(s11, "nx_puits")
coffre(s11, "s11", 18, 2, "Plume de vent")
salle(s12, [(5, 5), (18, 5), (5, 13), (18, 13)])
s12.l("si_pas echo_vaincu rencontre 11 8 echo_nox nx_echo_vaincu"); s12.voir(11, 9, "Écho de Nox")
ev("== nx_echo_vaincu\ndialogue nx_echo_battu\nobjet Clé d'ombre\ndrapeau echo_vaincu")
s12[2, 15] = "S"; s12.voir(2, 15, "cristal"); arrivee(s12, "nx_salle_echo")

# =============================================================================
# VI. Les tours (la Clé du ciel)
# =============================================================================
t1, t2, t3, t4, t5, t6, t7, t8 = tw
arrivee(t1, "nx_tour_nord"); coffre(t1, "t1", 16, 2, "Datte dorée")
pointes(t2, 2, 5, 13, 5); pointes(t2, 2, 11, 13, 11); arrivee(t2, "nx_escalier_tour")
t3.rect(5, 6, 12, 10, "~"); t3[16, 3] = "S"; t3.voir(16, 3, "cristal")
t3.l("panneau 8 4 nx_vue_tour"); t3[8, 4] = "q"; arrivee(t3, "nx_sommet_nord", "nx_vue_monde")
t4.rect(1, 1, 28, 3, "~"); t4.rect(1, 9, 28, 10, "~")
pointes(t4, 9, 4, 9, 8); pointes(t4, 19, 4, 19, 8); t4.l("rencontre 14 6 ailes"); arrivee(t4, "nx_ronde")
t5.rect(1, 1, 28, 12, "~"); t5.rect(1, 6, 28, 7, ",")
trappes(t5, [(x, y) for x in range(4, 26) for y in (6, 7) if (x * 5 + y) % 7 == 0], "tour_4")
arrivee(t5, "nx_pont_suspendu")
arrivee(t6, "nx_tour_sud"); t6.l("rencontre 9 7 orbes")
t7.rect(1, 6, 16, 6, "#"); t7[8, 6] = "D"; t7.ouvrir.append((8, 6, "O"))
for i, x in enumerate((3, 7, 11, 15)):
    t7[x, 10] = str(i + 1)
t7.l("enigme 3421 porte 8 6 ok nx_leviers_ok erreur nx_leviers_erreur",
     "si enigme_chateau_tour_7 tuile 8 6 O", "panneau 2 12 nx_tour_indice")
t7[2, 12] = ";"
arrivee(t7, "nx_sommet_sud")
t8[8, 4] = "?"
t8.l("si_pas cle_ciel examiner 8 4 nx_cle_ciel_ev"); t8.voir(8, 5, "Clé du ciel")
ev("== nx_cle_ciel_ev\narreter_si cle_ciel\ndialogue nx_cle_ciel\nobjet Clé du ciel\ndrapeau cle_ciel")
arrivee(t8, "nx_chambre_ciel")

# =============================================================================
# VII. Le donjon final
# =============================================================================
salle(porte_t, [(5, 5), (16, 5), (5, 11), (16, 11)])
porte_t[2, 13] = "S"; porte_t.voir(2, 13, "cristal")
arrivee(porte_t, "nx_donjon")
c = galerie
salle(c)
for x in range(3, 24, 4):
    c[x, 11] = "g"
c[2, 4] = "S"; c.voir(2, 4, "cristal")
c.l("panneau 3 11 nx_banc")
arrivee(c, "nx_veillee_finale", flag="veillee_finale")
c = antich
c.rect(2, 2, 3, 13, ")"); c.rect(18, 2, 19, 13, ")")
arrivee(c, "nx_antichambre")
c = trone
c.rect(1, 2, 24, 3, ")")
c[12, 4] = "{"; c[13, 4] = "{"
for x in (4, 9, 16, 21):
    c[x, 8] = "}"; c[x, 15] = "}"
c.l("si_pas nox_affronte pnj nox P_NOX 12 6 bas parler nx_nox_parle",
    "si_pas nox_affronte rencontre 12 8 nox_final nx_fin_chapitre")
c.voir(12, 9, "Nox")
c.debut.append("au_chargement nx_trone_ev")
ev("""== nx_trone_ev
si_pas vu_trone_nox
drapeau vu_trone_nox
attendre 20
cinematique nox_trone
dialogue nx_trone_1
fin_cinematique
dialogue nx_trone_2""")
ev("""== nx_fin_chapitre
drapeau nox_affronte
dialogue nx_apres_combat
cinematique angel_sacrifice
dialogue nx_sacrifice
fin_cinematique
dialogue nx_derniers_mots
cinematique fin_chapitre_1
dialogue nx_noir
groupe_retirer P_ANGEL_ANGE
groupe_retirer P_ANGEL_DEMON
drapeau chapitre_2
fin_cinematique
chapitre 2
attendre 160
fin_cinematique
aller manoir_hall chapitre2""")

# --- l'arrivée -------------------------------------------------------------------
ev("""== nx_arrivee
si_pas vu_chateau
attendre 20
cinematique chateau_nox
dialogue nx_arrivee_cine
fin_cinematique
dialogue nx_arrivee
drapeau vu_chateau""")
ev("== nx_echo_ev2\ndialogue nx_echo")

# --- décor semé (gardé seulement s'il ne bloque rien) --------------------------------
for cc in list(Carte.TOUTES.values()):
    if cc.nom.startswith("chateau_") and not cc.garnitures:
        cc.garnir("p;}|" if not cc.exterieur else ";|", 4 if cc.w * cc.h < 400 else 7)

if __name__ == "__main__":
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(9, "Château de Nox", M["outil"])
    print("château :", n, "cartes,", len([e for e in EVENEMENTS if e.strip()]), "événements")

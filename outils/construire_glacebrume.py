#!/usr/bin/env python3
"""Chapitre 3 — MONDE 2 : Glacebrume (cartes/glacebrume_*.txt), 30 cartes.

De DidiKaria : le thème et l'ordre des 6 mondes (validés le 16/12/2026) ; une clé de la Geôle
d'Obsidienne par monde ; Léo parle à ses frères et à leurs alliés par le lien mental (sa fiche).
PROPOSITION (le reste) : Hautegivre, le village des chasseurs ; l'Ancienne Ysolde ; la brume de
glace qui ne se lève plus depuis que Nox a planté la deuxième clé au cœur du Glacier ; les blocs
de glace qui glissent ; l'Observatoire des aurores ; le Loup noir et le Colosse de givre.
"""
import os
import sys
import heapq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402
from construire_sources import D4  # noqa: E402
from construire_prison import BLOQUANT  # noqa: E402

M = {"prefixe": "glacebrume_", "titre": "Chapitre 3 — Monde 2", "lieu": "Glacebrume",
     "outil": "construire_glacebrume.py", "ambiance": "neige"}
T = "glace"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None, village=False):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond = village, []
    c.choix_decor = "AAaarWGn" if not village else "Aal<n"
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = []
    for k in range(larg):
        for p in (1, 2):
            if cote == "E": cases.append((c.w - 1 - p, pos + k))
            elif cote == "O": cases.append((p, pos + k))
            elif cote == "N": cases.append((pos + k, p))
            else: cases.append((pos + k, c.h - 1 - p))
    c.ponts_cond.append((cases, drapeau, "=", False))


def epreuve(c, ligne, ev_id, drapeau, scene):
    c.l(ligne)
    EVENTS_PORTES.append((ev_id, drapeau, c, scene))


# ---------------------------------------------------------------------------
# Vérification des salles de glace : les blocs glissent jusqu'à un obstacle
# (ou s'arrêtent sur leur marque), comme dans source/exploration.c.
# ---------------------------------------------------------------------------
def glissades(gr, depart, nom):
    blocs = frozenset((x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] == "0")
    marques = frozenset((x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] == "9")
    assert len(blocs) >= len(marques) > 0, nom
    bloq = set(BLOQUANT) | set("~#AarWGn<pvZ{}hl") - {"9"}

    def libre(x, y, bs):
        return 0 <= x < gr.w and 0 <= y < gr.h and (x, y) not in bs and \
            (gr[x, y] not in bloq or gr[x, y] == "0")

    def zone(p, bs):
        vu, f = {p}, [p]
        while f:
            x, y = f.pop()
            for dx, dy in D4:
                q = (x + dx, y + dy)
                if q not in vu and libre(q[0], q[1], bs):
                    vu.add(q); f.append(q)
        return vu

    vus = set()
    z0 = zone(depart, blocs)
    file = [(0, blocs, z0)]
    vus.add((min(z0), blocs))
    while file:
        n, bs, z = heapq.heappop(file)
        if marques <= bs:
            return len(vus)
        for (bx, by) in bs:
            if (bx, by) in marques:
                continue
            for dx, dy in D4:
                if (bx - dx, by - dy) not in z:
                    continue
                reste = bs - {(bx, by)}
                x, y = bx, by
                while libre(x + dx, y + dy, reste) and (x + dx, y + dy) != (bx - dx, by - dy):
                    x, y = x + dx, y + dy
                    if (x, y) in marques:
                        break
                if (x, y) == (bx, by):
                    continue
                nb = reste | {(x, y)}
                nz = zone((bx, by), nb)
                cle = (min(nz), nb)
                if cle not in vus:
                    vus.add(cle)
                    heapq.heappush(file, (n + 1, nb, nz))
    raise AssertionError("%s : salle de glace impossible" % nom)


# ---------------------------------------------------------------------------
# Les 30 cartes
# ---------------------------------------------------------------------------
crete = C("crete", 1, "La Crête d'arrivée", "Crête d'arrivée")
plaine = C("plaine_blanche", 2, "La Plaine blanche", "Plaine blanche", 28, 16, [(7, 8, 5, 5, True), (20, 8, 6, 5, True)])
entree = C("entree_village", 3, "L'Entrée de Hautegivre", "Entrée de Hautegivre")
place = C("place", 4, "La Place de Hautegivre", "Place de Hautegivre", 30, 22, village=True)
chasseurs = C("quartier_chasseurs", 5, "Le Quartier des chasseurs", "Quartier des chasseurs", 28, 18, village=True)
marche = C("marche_fourrures", 6, "Le Marché aux fourrures", "Marché aux fourrures", 26, 18, village=True)
ancienne = C("maison_ancienne", 7, "La Maison de l'Ancienne", "Maison de l'Ancienne", 24, 18, village=True)
lac = C("lac_gele", 8, "Le Lac gelé", "Lac gelé", 28, 18)
glisse_1 = C("glissades_1", 9, "Les Glissades I", "Glissades I", 24, 18)
sapiniere = C("sapiniere", 10, "La Sapinière", "Sapinière", 28, 18)
grotte = C("grotte_givre", 11, "La Grotte de givre", "Grotte de givre", 26, 18)
pont_glace = C("pont_glace", 12, "Le Pont de glace", "Pont de glace", 28, 16, [(14, 8, 12, 5, True)])
crevasses = C("crevasses", 13, "Les Crevasses", "Crevasses", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
source = C("source_chaude", 14, "La Source chaude", "Source chaude", 26, 18)
foret = C("foret_blanche", 15, "La Forêt blanche", "Forêt blanche", 28, 18)
observatoire = C("observatoire", 16, "L'Observatoire des aurores", "Observatoire des aurores", 26, 18)
col = C("col_venteux", 17, "Le Col venteux", "Col venteux", 30, 20)
arche = C("arche_givre", 18, "L'Arche de givre", "Arche de givre", 26, 20, [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
ombres = C("ombres_neige", 19, "Les Ombres dans la neige", "Ombres dans la neige")
glisse_2 = C("glissades_2", 20, "Les Glissades II", "Glissades II", 24, 18)
blizzard = C("blizzard", 21, "Le Blizzard", "Blizzard", 28, 18)
sentinelles = C("sentinelles", 22, "Les Sentinelles de glace", "Sentinelles de glace", 28, 18)
pied = C("pied_glacier", 23, "Le Pied du Glacier", "Pied du Glacier", 28, 20)
g_hall = C("glacier_hall", 24, "Le Glacier — la grande salle", "Glacier, la grande salle")
g_galeries = C("glacier_galeries", 25, "Le Glacier — les galeries", "Glacier, les galeries", 30, 16, [(15, 8, 13, 5, True)])
g_cascades = C("glacier_cascades", 26, "Le Glacier — les cascades figées", "Glacier, les cascades figées", 28, 18)
g_anti = C("glacier_antichambre", 27, "Le Glacier — l'antichambre", "Glacier, l'antichambre", 26, 18)
g_coeur = C("glacier_coeur", 28, "Le Cœur du Glacier", "Cœur du Glacier", 28, 22)
camp = C("camp_chasseurs", 29, "Le Camp des chasseurs", "Camp des chasseurs", 24, 18)
sommet = C("sommet_aurore", 30, "Le Sommet de l'aurore", "Sommet de l'aurore", 26, 20)

relier(crete, "E", 9, plaine, "O", 7)
relier(plaine, "E", 7, entree, "O", 9)
relier(entree, "N", 12, place, "S", 14)
relier(place, "O", 10, chasseurs, "E", 8)
relier(place, "N", 14, marche, "S", 12)
relier(chasseurs, "N", 12, ancienne, "S", 11)
relier(chasseurs, "O", 8, camp, "E", 8)
relier(place, "E", 10, lac, "O", 8)
relier(lac, "N", 13, glisse_1, "S", 12)
relier(lac, "E", 8, sapiniere, "O", 8)
relier(sapiniere, "N", 13, grotte, "S", 12)
relier(sapiniere, "E", 8, pont_glace, "O", 7)
relier(pont_glace, "E", 7, crevasses, "O", 9)
relier(crevasses, "E", 9, foret, "O", 8)
relier(foret, "N", 13, source, "S", 12)
relier(foret, "E", 8, col, "O", 9)
relier(col, "N", 14, observatoire, "S", 12)
relier(col, "E", 9, arche, "O", 13)
relier(arche, "S", 12, ombres, "N", 12)
relier(ombres, "O", 9, glisse_2, "E", 8)
relier(ombres, "E", 9, blizzard, "O", 8)
relier(blizzard, "E", 8, sentinelles, "O", 8)
relier(sentinelles, "N", 13, pied, "S", 13)
relier(pied, "N", 13, g_hall, "S", 12)
relier(g_hall, "E", 9, g_galeries, "O", 7)
relier(g_galeries, "E", 7, g_cascades, "O", 8)
relier(g_cascades, "N", 13, g_anti, "S", 12)
relier(g_anti, "N", 12, g_coeur, "S", 13)

gate(arche, "S", 12, "roc_glroc")
gate(ombres, "E", 9, "ombre_glom")
gate(blizzard, "E", 8, "egide_gleg")
gate(sentinelles, "N", 13, "provoc_glpv")
gate(pied, "N", 13, "glacier_ouvert")
gate(g_anti, "N", 12, "gl_loup_vaincu")
pont_cond(crevasses, (13, 10), (14, 10), "jamais_gl", "=")

for _c in CARTES:
    terrain(_c)

# --- le Glacier : sol de glace lisse ----------------------------------------------------------------
for c in (g_hall, g_galeries, g_cascades, g_anti, g_coeur):
    for y in range(c.h):
        for x in range(c.w):
            if c[x, y] == ",":
                c[x, y] = "m"
    c.choix_decor, c.sol_orne = "GZl", "m"
    c.ambiance = "poussiere"
for c in (place, marche):
    c.choix_decor = "Aal<n"


# --- les salles de glace : les blocs glissent -------------------------------------------------------
def salle_de_glace(c, blocs, marques, rochers, nom, note):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            c[x, y] = "m"
    for (x, y) in blocs:
        c[x, y] = "0"
    for (x, y) in marques:
        c[x, y] = "9"
        c.voir(x, y, "marque")
    for (x, y) in rochers:
        c[x, y] = "r"
    c.l("plaques %s gl_%s_ev" % (nom, nom), "sol_rocher m",
        "si plaques_%s remplacer 9 !" % nom, "si plaques_%s remplacer 0 m" % nom)
    c[2, 2] = "<"
    c.l("panneau 2 2 %s" % note)
    print(c.nom, ":", glissades(c.gr, c.depart, c.nom), "états")
    ev("== gl_%s_ev\nflash\nsecousse 10\ndialogue gl_blocs_ok" % nom)


salle_de_glace(glisse_1, blocs=[(7, 12), (12, 6), (15, 10)], marques=[(17, 4), (5, 14), (10, 10)],
               rochers=[(18, 12), (4, 6), (9, 10)], nom="g1", note="gl_note_glissades_1")
salle_de_glace(glisse_2, blocs=[(8, 5), (12, 12), (11, 8)], marques=[(17, 13), (5, 4), (11, 3)],
               rochers=[(18, 5), (4, 12), (15, 10)], nom="g2", note="gl_note_glissades_2")

# --- l'Observatoire : les quatre totems, dans l'ordre de l'aurore ------------------------------------
y = observatoire.h - 5
for k, nom in enumerate(("rose", "bleu", "violet", "vert")):
    x = 6 + 4 * k
    observatoire[x, y] = str(k + 1)
    for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
        observatoire[a, b] = "~"
    observatoire[x, y - 1] = ","
    observatoire.voir(x, y - 1, "levier %d" % (k + 1))
    observatoire[x, 4] = "<"
    observatoire.l("panneau %d 4 gl_totem_%s" % (x, nom))
    observatoire.voir(x, 5, "totem")
observatoire[13, 1] = "D"
observatoire.ouvrir.append((13, 1, "O"))
observatoire[13, 2] = ","
observatoire.l("enigme 4231 porte 13 1 ok gl_aurore_ok erreur gl_aurore_erreur",
               "si enigme_glacebrume_observatoire tuile 13 1 O", "pnj odo P_HABITANT 3 8 droite parler gl_odo")
observatoire[3, 6] = "Z"
observatoire.l("panneau 3 6 gl_regle_aurore")

# --- placements --------------------------------------------------------------------------------------
crete.entree("porte", 13, 10, "haut")
crete.depart = (13, 10)
crete.debut.append("au_chargement gl_arrivee")
plaine.l("rencontre 20 6 gl_loups")
entree[13, 4] = "<"
entree.l("panneau 13 4 gl_totem_entree", "pnj veilleur P_HABITANT 15 6 bas parler gl_veilleur")
entree.debut.append("au_chargement gl_entree_ev")
for c, maisons in ((place, ((6, 5), (23, 5), (7, 17), (22, 16))), (chasseurs, ((5, 5), (12, 4), (20, 5), (8, 13), (19, 13))),
                   (marche, ((5, 5), (20, 5))), (ancienne, ((12, 4),)), (camp, ((6, 5), (17, 5)))):
    for (x, yy) in maisons:
        c[x, yy] = "h"
        c.voir(x, yy + 1, "chalet")
place[15, 10] = "Z"
place.l("panneau 15 10 gl_statue_place", "pnj pipa P_HABITANT 11 13 droite parler gl_pipa",
        "pnj vieux P_HABITANT 19 9 bas parler gl_vieux", "pnj mere P_HABITANT 9 8 droite parler gl_mere")
place.debut.append("au_chargement gl_place_ev")
chasseurs.l("pnj garen P_HABITANT 15 9 bas parler gl_garen", "pnj apprenti P_HABITANT 9 10 droite parler gl_apprenti")
for x in (8, 12, 16):
    marche[x, 9] = "}"
marche.l("pnj mira P_HABITANT 12 11 haut parler gl_mira", "panneau 12 9 gl_etal",
         "pnj enfant P_HABITANT 17 13 gauche parler gl_enfant")
ancienne[9, 7] = "n"; ancienne[15, 7] = "<"
ancienne.l("pnj ysolde P_HABITANT 12 8 bas parler gl_ysolde_parle", "panneau 15 7 gl_totem_ancienne")
ancienne.debut.append("au_chargement gl_ancienne_ev")
camp[11, 9] = "p"
camp.l("panneau 11 9 gl_traineau", "pnj chasseuse P_HABITANT 15 11 gauche parler gl_chasseuse",
       "coffre gl_c_camp 18 12 gl_coffre Infusion chaude")
camp[18, 12] = "c"
camp.voir(18, 12, "coffre")
lac.l("rencontre 18 6 gl_hiboux")
lac.debut.append("au_chargement gl_lac_ev")
sapiniere.l("rencontre 9 12 gl_loups", "rencontre 21 6 gl_mix")
grotte[18, 6] = "l"
epreuve(grotte, "brasero glfeu 18 6 gl_feu", "gl_feu", "brasero_glfeu", "gl_feu_ok")
grotte.voir(18, 7, "lanterne gelée")
grotte.l("coffre gl_c_grotte 8 6 gl_coffre Infusion chaude")
grotte[8, 6] = "c"
grotte.voir(8, 6, "coffre")
grotte.debut.append("au_chargement gl_grotte_ev")
pont_glace.l("rencontre 18 8 gl_givrelins")
pont_glace.debut.append("au_chargement gl_pont_ev")
crevasses[10, 10] = "@"; crevasses[17, 10] = "@"
crevasses.l("portail glp 10 10", "portail glp 17 10", "si portail_glp tuile 10 10 &", "si portail_glp tuile 17 10 &")
crevasses.voir(10, 10, "portail"); crevasses.voir(17, 10, "portail")
crevasses.debut.append("au_chargement gl_crevasses_ev")
foret.l("rencontre 8 6 gl_hiboux", "rencontre 20 12 gl_mix")
source[11, 7] = "{"
epreuve(source, "source glsrc 11 7 gl_source", "gl_source", "source_glsrc", "gl_source_ok")
source.voir(11, 8, "source")
source.l("pnj baigneur P_HABITANT 16 9 gauche parler gl_baigneur")
col.debut.append("au_chargement gl_col_ev")
col.l("rencontre 20 6 gl_givrelins", "rencontre 9 14 gl_loups")
col[15, 5] = "n"
col.l("panneau 15 5 gl_cairn")
arche[13, 8] = "v"
epreuve(arche, "roc glroc 13 8 gl_roc", "gl_roc", "roc_glroc", "gl_roc_ok")
arche.l("si roc_glroc tuile 13 8 ,")
arche.ouvrir.append((13, 8, ","))
arche.voir(13, 7, "glace violette")
epreuve(ombres, "ombre glom 9 9 gl_ombre", "gl_ombre", "ombre_glom", "gl_ombre_ok")
ombres.voir(9, 10, "ombre")
blizzard[18, 9] = "{"
epreuve(blizzard, "egide gleg 18 9 gl_egide", "gl_egide", "egide_gleg", "gl_egide_ok")
blizzard.voir(17, 9, "socle")
blizzard.l("rencontre 8 6 gl_mix")
sentinelles[20, 9] = "W"
epreuve(sentinelles, "provoc glpv 20 9 gl_provoc", "gl_provoc", "provoc_glpv", "gl_provoc_ok")
sentinelles.l("si provoc_glpv tuile 20 9 ,")
sentinelles.ouvrir.append((20, 9, ","))
sentinelles.voir(19, 9, "sentinelle")
pied[13, 4] = "Z"
pied.l("examiner 13 4 gl_porte_glacier_ev", "rencontre 20 12 gl_mix")
pied.voir(13, 5, "porte du glacier")
pied.debut.append("au_chargement gl_pied_ev")
g_hall.debut.append("au_chargement gl_glacier_ev")
g_hall.l("rencontre 13 6 gl_givrelins")
g_galeries.l("rencontre 22 8 gl_mix", "coffre gl_c_galerie 8 6 gl_coffre Infusion chaude")
g_galeries[8, 6] = "c"
g_galeries.voir(8, 6, "coffre")
g_cascades.l("rencontre 8 12 gl_hiboux", "rencontre 19 7 gl_loups")
g_anti.l("si_pas gl_loup_vaincu rencontre 13 8 gl_loup_noir gl_apres_loup")
g_anti.debut.append("au_chargement gl_anti_ev")
g_coeur[14, 4] = "{"
g_coeur.voir(14, 5, "cœur du glacier")
g_coeur.l("si_pas gl_colosse_vaincu rencontre 14 10 gl_colosse gl_apres_colosse", "examiner 14 4 gl_coeur_glace_ev")
g_coeur.debut.append("au_chargement gl_coeur_ev")
sommet.entree("glacier", 13, 14, "haut")
sommet.depart = (13, 14)
sommet[13, 5] = "Y"
sommet.l("examiner 13 5 gl_porte_suivante", "pnj ysolde P_HABITANT 17 9 gauche parler gl_ysolde_fin")
sommet.voir(13, 6, "porte de lumière")
sommet.debut.append("au_chargement gl_sommet_ev")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, avant, nom, scene, nom))


ev("""== gl_arrivee
si_pas gl_arrivee_vue
attendre 20
cinematique glacebrume_vue
dialogue gl_arrivee
fin_cinematique
dialogue gl_arrivee_2
drapeau gl_arrivee_vue
sauvegarder""")
for (nom, scene) in (("gl_entree_ev", "gl_entree"), ("gl_place_ev", "gl_place"), ("gl_ancienne_ev", "gl_ancienne"),
                     ("gl_lac_ev", "gl_lac"), ("gl_grotte_ev", "gl_grotte"), ("gl_pont_ev", "gl_pont"),
                     ("gl_crevasses_ev", "gl_crevasses"), ("gl_col_ev", "gl_col"), ("gl_pied_ev", "gl_pied"),
                     ("gl_glacier_ev", "gl_glacier"), ("gl_anti_ev", "gl_anti"), ("gl_coeur_ev", "gl_coeur")):
    une_fois(nom, scene)
ev("""== gl_porte_glacier_ev
dialogue gl_porte_glacier
arreter_si_pas plaques_g1
arreter_si_pas plaques_g2
arreter_si_pas enigme_glacebrume_observatoire
arreter_si glacier_ouvert
drapeau glacier_ouvert
dialogue gl_glacier_ouvert
@@GLACIER@@""")
ev("""== gl_apres_loup
drapeau gl_loup_vaincu
dialogue gl_loup_vaincu
@@LOUP@@sauvegarder""")
ev("""== gl_apres_colosse
drapeau gl_colosse_vaincu
dialogue gl_colosse_vaincu
cinematique cle_obsidienne
dialogue gl_cle
fin_cinematique
objet Clé d'obsidienne
drapeau cle_geole_2
dialogue gl_lien_leo
flash
secousse 20
dialogue gl_brume_levee
drapeau gl_fini
sauvegarder
aller glacebrume_sommet_aurore glacier""")
ev("== gl_coeur_glace_ev\ndialogue_selon gl_fini gl_coeur_glace_apres gl_coeur_glace")
ev("""== gl_sommet_ev
si_pas vu_gl_sommet
attendre 20
cinematique aurore
dialogue gl_sommet
fin_cinematique
drapeau vu_gl_sommet
sauvegarder""")
ev("== gl_porte_suivante\ndialogue gl_porte_suivante\nchoix glgo 1 Partir pour Rouages|Pas encore\narreter_si_pas choix_glgo\nflash\naller rouages_quai porte")

if __name__ == "__main__":
    import monde
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    ouvre_g = "".join("tuile %d %d %s\n" % xyc for xyc in pied.ponts_resolus.get("glacier_ouvert", []))
    ouvre_l = "".join("tuile %d %d %s\n" % xyc for xyc in g_anti.ponts_resolus.get("gl_loup_vaincu", []))
    monde.EVENEMENTS[:] = [e.replace("@@GLACIER@@\n", ouvre_g).replace("@@LOUP@@", ouvre_l) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c not in (glisse_1, glisse_2):
            orner(c)
        else:
            c.tailler()
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(26, "Chapitre 3, Glacebrume", M["outil"])
    print("glacebrume :", n, "cartes")

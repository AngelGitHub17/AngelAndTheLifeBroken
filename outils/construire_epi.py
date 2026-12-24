#!/usr/bin/env python3
"""Chapitre 6 — L'ÉPILOGUE (cartes/epi_*.txt), 16 cartes.

De DidiKaria : l'épilogue, un an après, dans la maison d'Angel ; Karia porte la lettre de Soren à sa mère (validés).
PROPOSITION : ce que chacun est devenu, le cache-cache, la vingt-neuvième cachette, la dernière image, et toutes les paroles.

Les pièces de la maison sont celles du chapitre 1 (cartes/manoir_*.txt) : on reprend leurs grilles, et on change ce qui a changé.
Nouveau : le cache-cache (ligne « tiede », source/exploration.c) et le générique (source/generique.c).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import BLOQUANT, ev, ecrire_evenements  # noqa: E402

CARTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes")
PIECES = "domaine hall aile_ouest aile_est bibliotheque service serre etage grenier observatoire".split()
TITRES = dict(domaine="Le Jardin", hall="Le Grand Hall", aile_ouest="Le Salon et la Musique", aile_est="La Cuisine", bibliotheque="La Bibliothèque", service="La Lingerie", serre="La Serre", etage="L'Étage", grenier="Le Grenier",
              observatoire="L'Observatoire", rue="La Maison grise", mere="Trente-six coupes", route="Un an après", cachette="La Vingt-Neuvième", diner="Onze bols", nuit="Minuit")
CHANGE = {"maison_table_longue": "ep_x_table", "maison_buffet": "ep_x_buffet", "maison_table_basse": "ep_x_the", "maison_armoire_hall": "ep_x_herisson", "maison_lit_amis": "ep_x_amis", "maison_lit_amis_2": "ep_x_amis_2", "maison_grille": "ep_x_grille",
          "maison_lucarne": "ep_x_lucarne", "maison_grand_lit": "ep_x_lit", "maison_cadres_grenier": "ep_x_cadres", "maison_plante": "ep_x_plante", "maison_table_cuisine": "ep_x_miettes", "maison_galerie_est_tableau": "ep_x_maison",
          "maison_horloge": "ep_x_horloge", "maison_piano": "ep_x_piano", "maison_tableau_salon": "ep_x_tableau_salon", "maison_cheminee_salon": "ep_x_coupe", "maison_galerie_tableau_1": "ep_x_porte_murs", "maison_obs_journal": "ep_obs_journal"}
CACHES = dict(aile_est=(30, 8, "leo"), serre=(20, 6, "elina"), bibliotheque=(22, 20, "karia"), service=(22, 8, "elior"), aile_ouest=(6, 15, "leo_frere"), grenier=(18, 7, "chaos"))
PERSO = dict(leo="P_LEO", elina="P_ELINA", karia="P_KARIA", elior="P_ELIOR", leo_frere="P_LEO_FRERE", chaos="P_CHAOS")
TOUTES = {}


class E:
    def __init__(self, court, grille, exterieur=False):
        self.nom, self.court, self.g, self.l = "epi_" + court, court, [list(r) for r in grille], []
        self.ext = exterieur; TOUTES[court] = self; self.w, self.h = len(self.g[0]), len(self.g); assert all(len(r) == self.w for r in self.g), court

    def __getitem__(self, q): return self.g[q[1]][q[0]]
    def __setitem__(self, q, t): self.g[q[1]][q[0]] = t
    def rect(self, x0, y0, x1, y1, t): [self.__setitem__((x, y), t) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    def texte(self):
        tete = ["# Épilogue — %s" % TITRES[self.court], "# PROPOSITION de Claude (détails à valider). Généré par outils/construire_epi.py.", "# piece: %s ; %d ; %d" % (TITRES[self.court], self.w // 2, self.h - 2), "lieu: Épilogue — %s" % TITRES[self.court]]
        return "\n".join(tete + (["theme manoir"] + (["exterieur"] if self.ext else [])) + self.l) + "\n\n== grille\n" + "\n".join("".join(r) for r in self.g) + "\n"


def une_fois(c, nom, avant="", apres="", cond=""):
    c.l.append("au_chargement ep_%s_ev" % nom)
    ev("== ep_%s_ev\n%ssi_pas vu_ep_%s\nattendre 10\n%sdialogue ep_%s\n%sdrapeau vu_ep_%s\nsauvegarder" % (nom, cond, nom, avant, nom, apres, nom))


def panneau(c, x, y, sc, t=None, cond=""):
    if t: c[x, y] = t
    assert c[x, y] in BLOQUANT, (c.nom, x, y, c[x, y], sc); c.l.append("%spanneau %d %d %s" % (cond, x, y, sc))


def examiner(c, x, y, e, t=None, cond=""):
    if t: c[x, y] = t
    assert c[x, y] in BLOQUANT, (c.nom, x, y, c[x, y], e); c.l.append("%sexaminer %d %d %s" % (cond, x, y, e))


def quelquun(c, ident, perso, x, y, d, sc, cond=""): c.l.append("%spnj %s %s %d %d %s parler %s" % (cond, ident, perso, x, y, d, sc))


# --- les pièces du chapitre 1 ---
for p in PIECES:
    s = open(os.path.join(CARTES, "manoir_%s.txt" % p), encoding="utf-8").read(); tete, _, gr = s.partition("== grille\n")
    c = E(p, [l for l in gr.split("\n") if l], exterieur="\nexterieur" in tete)
    for l in tete.split("\n"):
        m = l.split()
        if not m or l.startswith("#"): continue
        if m[0] == "sortie":
            x, y, cible = int(m[1]), int(m[2]), m[3].replace("manoir_", "")
            if cible in PIECES: c.l.append("sortie %d %d epi_%s %s" % (x, y, cible, m[4]))
            else: c[x, y] = "#"
        elif m[0] == "entree" and not l.endswith("# c4fin") and m[1] not in ("chapitre2", "chapitre2_fin", "forge", "arrivee"): c.l.append(l)
        elif m[0] == "panneau":
            if m[3] == "maison_cercle_arrivee": continue
            if m[3] == "maison_lucarne": m[1] = "6"
            c.l.append("panneau %s %s %s" % (m[1], m[2], CHANGE.get(m[3], m[3])))
        elif m[0] == "cachette":
            q = (int(m[2]), int(m[3]))
            if p in CACHES and CACHES[p][:2] == q: continue
            if p != "observatoire" and q != (16, 4): c.l.append("panneau %d %d %s" % (q[0], q[1], m[4]))
for p, (x, y, qui) in CACHES.items():
    c = TOUTES[p]; examiner(c, x, y, "ep_t_%s_ev" % qui, cond="si ep_compte si_pas ep_t_%s " % qui); c.l.append("tiede %d %d ep_t_%s" % (x, y, qui))
    ev("== ep_t_%s_ev\narreter_si ep_t_%s\nflash\ndialogue ep_t_%s\ngroupe_ajouter %s\ndrapeau ep_t_%s\nsauvegarder\n%sdialogue ep_tous\ndrapeau ep_tous\nsauvegarder" % (qui, qui, qui, PERSO[qui], qui, "".join("arreter_si_pas ep_t_%s\n" % q for q in PERSO)))
D, H_, O = TOUTES["domaine"], TOUTES["hall"], TOUTES["observatoire"]

# --- I. la lettre ---
rue = E("rue", ["#" * 26] + ["#" + "." * 24 + "#" for _ in range(18)] + ["#" * 26], True)
for x in range(26): rue[x, 0] = "#"; rue[x, 1] = "j" if x % 3 == 2 and x not in (11, 14) else "#"
rue[12, 1] = rue[13, 1] = "O"; rue.rect(11, 2, 14, 18, ","); rue.rect(8, 7, 17, 11, ","); rue[12, 8] = rue[13, 8] = rue[12, 9] = rue[13, 9] = "F"
for x in (3, 6, 19, 22):
    for y in (4, 8, 12, 16): rue[x, y] = "b"
for y in (6, 13): rue[9, y] = rue[16, y] = "f"
rue.l += ["entree arrivee 12 16 haut", "entree maison 12 3 bas", "sortie 12 1 epi_mere entree", "sortie 13 1 epi_mere entree"]
une_fois(rue, "rue"); panneau(rue, 6, 8, "ep_rue_buis"); panneau(rue, 19, 8, "ep_rue_buis"); panneau(rue, 12, 9, "ep_rue_fontaine"); panneau(rue, 13, 9, "ep_rue_fontaine"); panneau(rue, 10, 5, "ep_rue_banc", "g"); panneau(rue, 11, 1, "ep_rue_porte")
mere = E("mere", ["#" * 24, "##j##j###Qi#Q###j##j####"] + ["#" + "M" * 22 + "#" for _ in range(12)] + ["#" * 11 + "OO" + "#" * 11])
mere.rect(8, 5, 15, 10, "k"); mere[3, 3] = mere[20, 3] = "s"; mere[3, 12] = mere[20, 12] = "p"; mere[2, 7] = mere[2, 8] = "e"; mere[21, 7] = mere[21, 8] = "e"; mere[17, 6] = "T"; mere[18, 6] = "T"; mere[17, 7] = "n"; mere[5, 6] = "n"
mere.l += ["entree entree 11 12 haut", "si vu_ep_mere sortie 11 14 epi_rue maison", "si vu_ep_mere sortie 12 14 epi_rue maison"]
mere.l.append("au_chargement ep_mere_ev"); quelquun(mere, "mere_s", "P_HABITANT", 12, 6, "bas", "ep_mere_parle"); panneau(mere, 10, 1, "ep_mere_coupes"); panneau(mere, 17, 6, "ep_mere_registre"); panneau(mere, 18, 6, "ep_mere_registre"); panneau(mere, 2, 7, "ep_mere_horloge")
ev("== ep_mere_ev\nsi_pas vu_ep_mere\nattendre 20\ndeplacer joueur haut 4\nattendre 10\ndialogue ep_mere\ncinematique epi_danse\ndialogue ep_danse\nattendre 60\nfin_cinematique\ndialogue ep_mere_apres\ndrapeau vu_ep_mere\nsauvegarder\nattendre 30\nseul P_KAEL\ncarton ep_carton\naller epi_route arrivee")

# --- II. un an après ---
R_ = ["#" * 26] + ["#" + "." * 24 + "#" for _ in range(20)] + ["#" * 26]
route = E("route", R_, True); xs = [12, 12, 12, 11, 10, 9, 8, 7, 7, 7, 8, 9, 11, 13, 14, 15, 15, 15, 14, 13, 12, 12]
for y, x in enumerate(xs): route.rect(x, y, x + 1, y, ","); y and route.rect(min(x, xs[y - 1]), y, max(x, xs[y - 1]) + 1, y, ",")
for x, y in ((3, 3), (17, 4), (21, 8), (3, 11), (12, 8), (18, 13), (5, 17), (9, 15), (22, 17), (15, 2)): route[x, y] = "a"; route[x, y + 1] = "A"
for x, y in ((5, 6), (13, 5), (20, 11), (10, 18), (2, 15), (17, 17), (12, 12)): route[x, y] = "f"
for x, y in ((6, 3), (19, 6), (22, 13), (4, 9), (11, 16)): route[x, y] = "b"
route.l += ["entree arrivee 12 19 haut", "entree maison 12 2 bas", "sortie 12 0 epi_domaine grille", "sortie 13 0 epi_domaine grille"]; route[12, 21] = route[13, 21] = "#"
une_fois(route, "route", avant="cinematique epi_route\n", apres="attendre 30\nfin_cinematique\n"); panneau(route, 17, 15, "ep_route_borne", "s"); panneau(route, 6, 8, "ep_route_banc", "g"); panneau(route, 4, 9, "ep_route_fleurs")
D[16, 19] = D[16, 15] = ","; D[15, 26] = D[16, 26] = ","; D[15, 27] = D[16, 27] = ","; D[15, 23] = D[16, 23] = D[15, 24] = D[16, 24] = ","
D.l += ["entree grille 15 25 haut", "entree matin 15 3 bas", "sortie 15 27 epi_route maison", "sortie 16 27 epi_route maison"]
une_fois(D, "domaine", cond="si_pas ep_fini\n"); D.l.append("au_chargement ep_matin_ev"); panneau(D, 17, 20, "ep_d_chaise", "W")
ev("== ep_matin_ev\nsi ep_fini\nsi_pas vu_ep_matin\nattendre 40\ndialogue ep_matin\ndrapeau vu_ep_matin\nsauvegarder")
H_.l.append("au_chargement ep_hall_ev")
ev("== ep_hall_ev\nsi_pas ep_compte\nattendre 20\ndialogue ep_hall\nchoix epc 2 Compter jusqu'à vingt|Faire semblant de repartir\ndialogue_selon choix_epc ep_hall_semblant ep_hall_sac\ndialogue ep_hall_compte\ndrapeau ep_compte\nsauvegarder")
panneau(TOUTES["aile_ouest"], 26, 1, "ep_x_bureau"); panneau(TOUTES["aile_ouest"], 27, 1, "ep_x_bureau")
une_fois(O, "obs"); examiner(O, 10, 6, "ep_29_ev")
O.l.append("entree cachette 10 8 haut")
ev("== ep_29_ev\ndialogue_selon ep_tous ep_29 ep_obs_avant\narreter_si_pas ep_tous\nseul P_KAEL\nflash\naller epi_cachette entree")

# --- III. la vingt-neuvième cachette ---
cach = E("cachette", ["#" * 16] * 4 + ["####" + "]##>####" + "####"] + ["####" + "m" * 8 + "####" for _ in range(4)] + ["#" * 16] * 3)
cach[5, 6] = "("; cach[10, 6] = "("; cach[11, 5] = ")"; cach[4, 8] = "l"; cach[6, 9] = "<"
cach.l += ["entree entree 6 8 haut"]
une_fois(cach, "cachette"); panneau(cach, 7, 4, "ep_ca_fenetre"); panneau(cach, 4, 4, "ep_ca_traits"); panneau(cach, 5, 6, "ep_ca_coussins"); panneau(cach, 10, 6, "ep_ca_coussins"); examiner(cach, 11, 5, "ep_boite_ev")
ev("== ep_boite_ev\ndialogue ep_ca_boite\ncinematique epi_cachette\ndialogue ep_ca_mot\nattendre 60\ndialogue ep_ca_apres\nattendre 20\nfin_cinematique\nflash\naller epi_diner table")

# --- IV. la table ---
dn = E("diner", ["".join(r) for r in D.g], True); dn.g[27] = list("#" * 32); dn[17, 20] = "W"
dn.rect(3, 13, 28, 14, "."); dn.rect(0, 13, 2, 14, "#"); dn.rect(29, 13, 31, 14, "#"); dn.rect(10, 13, 21, 14, ","); dn.rect(12, 15, 19, 15, ","); dn[12, 12] = dn[19, 12] = "*"; dn[9, 15] = dn[22, 15] = "*"; dn[15, 15] = ","; dn.rect(12, 14, 19, 14, "{")
dn.l += ["entree table 15 17 haut", "au_chargement ep_diner_ev"]
ev("== ep_diner_ev\nsi_pas vu_ep_diner\nattendre 30\ndialogue ep_diner\ncinematique epi_diner\ndialogue ep_diner_cine\nattendre 60\nfin_cinematique\ndrapeau vu_ep_diner\nsauvegarder")
for ident, perso, x, y, d, sc in (("d_mere", "P_HABITANT", 21, 14, "gauche", "mere"), ("d_leo", "P_LEO", 13, 15, "haut", "leo"), ("d_elina", "P_ELINA", 18, 15, "haut", "elina"), ("d_chaos", "P_CHAOS", 14, 13, "bas", "chaos"), ("d_elior", "P_ELIOR", 17, 13, "bas", "elior"), ("d_leo_f", "P_LEO_FRERE", 10, 14, "droite", "leo_f"), ("d_karia", "P_KARIA", 23, 12, "gauche", "karia")):
    quelquun(dn, ident, perso, x, y, d, "ep_di_" + sc)
panneau(dn, 15, 14, "ep_di_bols"); panneau(dn, 16, 14, "ep_di_bols"); panneau(dn, 12, 12, "ep_di_lanterne"); panneau(dn, 17, 20, "ep_d_chaise")
dn.l += ["declencheur 15 2 ep_rentrer_ev", "declencheur 16 2 ep_rentrer_ev", "declencheur 14 2 ep_rentrer_ev", "declencheur 17 2 ep_rentrer_ev"]; dn[15, 1] = dn[16, 1] = "O"
ev("== ep_rentrer_ev\nsi vu_ep_diner\ndialogue ep_di_rentrer\nchoix eprent 1 Rentrer|Rester encore un peu\narreter_si_pas choix_eprent\nflash\naller epi_nuit porte")
nuit = E("nuit", ["".join(r) for r in H_.g]); nuit.rect(0, 0, 31, 0, "#")
for x, y in ((0, 11), (0, 12), (31, 11), (31, 12)): nuit[x, y] = "#"
nuit[15, 23] = nuit[16, 23] = "O"
nuit.l += ["entree porte 15 17 bas"]; une_fois(nuit, "nuit"); quelquun(nuit, "n_elior", "P_ELIOR", 18, 21, "gauche", "ep_n_elior"); panneau(nuit, 28, 19, "ep_x_herisson"); panneau(nuit, 11, 1, "ep_x_horloge"); panneau(nuit, 2, 3, "ep_x_plante")
for x in range(12, 20): nuit.l.append("declencheur %d 22 ep_fin_ev" % x)
ev("== ep_fin_ev\nsi_pas ep_fini\ndialogue ep_n_porte\nchoix epfin 1 Sortir un moment|Rester là\narreter_si_pas choix_epfin\nmusique rien\ncinematique epi_porte\nattendre 60\ndialogue ep_fin\nattendre 90\ngenerique ep_generique\nattendre 60\ndrapeau ep_fini\nfin_cinematique\n" + "".join("groupe_ajouter %s\n" % p for p in PERSO.values()) + "aller epi_domaine matin")


def verifier():
    """Tout ce qui se touche est accessible à pied."""
    for c in TOUTES.values():
        ent = [tuple(map(int, l.split()[2:4])) for l in c.l if l.startswith("entree ")]
        vus = {ent[0]}; f = [ent[0]]
        while f:
            x, y = f.pop()
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= a < c.w and 0 <= b < c.h and (a, b) not in vus and c[a, b] not in BLOQUANT: vus.add((a, b)); f.append((a, b))
        for q in ent: assert q in vus, (c.nom, "entrée", q)
        for l in c.l:
            m = re.sub(r"^((si|si_pas) \S+ )*", "", l).split()
            if m[0] in ("panneau", "examiner"):
                x, y = int(m[1]), int(m[2])
                if not any(q in vus for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))): print("  inaccessible :", c.nom, l)
            if m[0] in ("sortie", "declencheur") and (int(m[1]), int(m[2])) not in vus and c[int(m[1]), int(m[2])] != "O": print("  inaccessible :", c.nom, l)
            if m[0] == "pnj": assert (int(m[3]), int(m[4])) in vus, (c.nom, l)


if __name__ == "__main__":
    verifier()
    for c in TOUTES.values(): open(os.path.join(CARTES, c.nom + ".txt"), "w", encoding="utf-8").write(c.texte())
    assert len(TOUTES) == 16, len(TOUTES)
    ecrire_evenements(63, "Chapitre 6, l'épilogue", "construire_epi.py")
    print("epi :", len(TOUTES), "cartes")

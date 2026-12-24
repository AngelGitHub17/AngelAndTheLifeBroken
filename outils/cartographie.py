#!/usr/bin/env python3
"""Cartographie d'un ensemble de cartes, rendue avec les vraies tuiles du jeu.

Usage : python3 outils/cartographie.py manoir conception/maison_angel_plan.png

Reprend la logique de bloc_a() (source/exploration.c) pour choisir les tuiles,
puis ajoute : nom des pièces, cachettes possibles (numérotées), sorties vers les
autres cartes, et la porte scellée du laboratoire.
"""
import glob
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = 16
POLICE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
POLICE_G = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

planche = Image.open(os.path.join(RACINE, "graphismes/decors.png")).convert("RGB")
NOMS = open(os.path.join(RACINE, "graphismes/decors.txt")).read().split()
IDX = {n[2:]: i for i, n in enumerate(NOMS)}


def tuile(nom):
    i = IDX[nom]
    return planche.crop((i * T, 0, i * T + T, T))


def variante(x, y, n):
    return ((x * 73856093) ^ (y * 19349663)) % (1 << 32) % n


MUR = set("#tqhwjJiyQ")
NUIT_C = {";": "C_CHAMPI", "<": "C_BRASERO", ">": "C_BRASERO_ALLUME", "?": "C_BRUME", "|": "C_LANTERNE",
          "]": "C_RONCES", "[": "C_SOUCHE", "+": "C_NENUPHAR", "A": "C_ARBRE_BAS", "a": "C_ARBRE_HAUT",
          "b": "C_BUISSON", "f": "C_HERBE_FLEURS"}
BRUME = {"=": "PONT_H", ":": "PONT_V", "_": "PONT_LEVE", "%": "COURANT", "@": "PORTAIL_PIERRE",
         "&": "PORTAIL_ACTIF", "$": "ETAL", "*": "PUITS", "^": "ANCRE", "-": "ANCRE_BRISEE",
         "Z": "MUR_BOIS", "I": "MUR_BOIS_FENETRE", "{": "B_FILET", "}": "B_CERF_VOLANT", "(": "B_FLOCON", ")": "B_CHAPEAU"}
SOL = set(",EmM")
HERBEUX = set(".fNPbAa")
HERBE = set(".fNP")
PORTES = set("DOKH")
FIXES = {"Y": "ESCALIER", "L": "LIT_HAUT", "l": "LIT_BAS", "T": "TABLE", "n": "CANAPE",
         "r": "ARMOIRE", "z": "PIANO", "v": "PLANTE", "u": "BAIGNOIRE", "o": "TONNEAU",
         "D": "PORTE_FERMEE", "O": "PORTE_OUVERTE", "~": "VIDE", "B": "BARRIERE",
         "x": "BARRIERE_BRISEE", "C": "SOL_CELLULE", "R": "RUNE", "b": "BUISSON",
         "S": "CRISTAL", "X": "CAISSE", "s": "STATUE", "K": "PORTE_CODE", "H": "PORTE_SCELLEE",
         "d": "BUREAU", "g": "BANC", "G": "GRILLE", "A": "ARBRE_BAS", "a": "ARBRE_HAUT",
         "c": "COFFRE"}


SUR_DALLE = {'RI_' + n for n in 'FLEURS OYATS BOUEE CASIERS FANAL TABLE TRANSAT BLANC PANNEAU'.split()} | {'BL_' + n for n in 'FLEURS BOULEAU HOUX BUCHES LANTERNE TABLE BANC BLANC PANNEAU FEU'.split()} | {'TH_' + n for n in 'FLEURS COLONNE ROSES MALLE TORCHERE RIDEAU TABLE FAUTEUIL BLANC PANNEAU'.split()} | {'PB_' + n for n in 'FLEURS PALMIER BOUEE VALISES LAMPE PAVOIS FOURNEAU TABLE TRANSAT BLANC PANNEAU'.split()} | {'FE_' + n for n in 'FLEURS ARBRE BALLONS CADEAUX LAMPION ETAL FANION TORCHE TABLE BANC PORTES BLANC PANNEAU MANEGE'.split()} | {'GT_' + n for n in 'FLEURS COLONNE PLANTE DOSSIERS LAMPE ETAGERE BANNIERE BRASERO TABLE BANC BARRE VIOLET PANNEAU GRILLE'.split()} | {'TS_' + n for n in 'FLEURS ARBRE CHOUX CAISSE TORCHE BUTIN DRAPEAU COFFRE TABLE HAMAC URNE VIOLET PANNEAU BARRICADE'.split()} | {'MT_' + n for n in 'FLEURS SAPIN CAIRN ROCHE LAMPE CROCHETS GLACE CAISSE TABLE LIT STELE VIOLET PANNEAU ETEINTE ALLUMEE'.split()} | {'JA_' + n for n in 'FLEURS ARBRE BUISSON MALLE LAMPE LIVRES ARMURE COFFRE TABLE LIT TABLEAU PANNEAU RACINE'.split()} | {'SG_' + n for n in 'FLEURS ARBRE OREILLERS LAINE VEILLEUSE CONTES PARAVENT JOUETS TABLE LIT REVEIL VIOLET PANNEAU'.split()} | {'QO_' + n for n in 'FLEURS ARBRE BUISSON JARRE LAMPE LINGE PARASOL CAISSE TABLE BANC CADRAN VIOLET PANNEAU'.split()} | {'AM_' + n for n in 'FLEURS ARBRE BUISSON STATUE LAMPE REGISTRES COLONNE CAISSE TABLE LIT LUTRIN VIOLET PANNEAU'.split()} | {'BA_' + n for n in 'FLEURS ARBRE BUISSON BUSTE LAMPE DOSSIERS COLONNE CAISSE TABLE BANC BARRE VIOLET PANNEAU'.split()} | {'FG_' + n for n in 'ETINCELLES CREUSET BARRE ROCHE LAMPE ENCLUME RATELIER CAISSE TABLE LIT FOYER VIOLET PANNEAU'.split()} | {'CI_' + n for n in 'FLEURS ARBRE POUSSE ROCHE LAMPE LUNETTE SPHERE CAISSE TABLE COUSSIN PUPITRE VIOLET PANNEAU'.split()} | {'LM_' + n for n in 'COQUELICOT EPEES EPEE ROCHE FEU CAISSE TABLE BOUCLIER ETENDARD CHOUX STELE VIOLET PANNEAU'.split()} | {'RO_' + n for n in 'PETALES ROSIER BUIS STATUE LAMPE LIT TABLE MANNEQUIN ARMURE TAPISSERIE GRAND_ROSIER VIOLET PANNEAU'.split()} | {'EC_' + n for n in 'FLEURS ORGUE BUISSON ROCHE LAMPE GONG PUPITRE DIAPASON COLONNE TAMBOUR CLOCHETTES CORNE VIOLET PANNEAU'.split()} | {'BB_' + n for n in 'FOUGERE BAMBOU POUSSE ROCHE LAMPION FOYER TABLE STELE POTEAU JARRE CARILLON VIOLET PANNEAU LANTERNE LANTERNE_ON PARAVENT'.split()} | {'MI_CRISTAL', 'MI_ROCHE', 'MI_TONNEAU', 'MI_LAMPE', 'MI_GRANDE_LAMPE', 'MI_GRANDE_LAMPE_ON', 'MI_ETAI', 'MI_MINERAI', 'MI_WAGONNET', 'MI_CHAMPI', 'MI_CANARI', 'MI_ETABLI', 'MI_PANNEAU', 'MI_VIOLET', 'BI_PILE', 'BI_PETITE_PILE', 'BI_GLOBE', 'BI_LAMPE', 'BI_ECHELLE', 'BI_PUPITRE', 'BI_BUREAU', 'BI_BUSTE', 'BI_COLONNE', 'BI_VITRINE', 'BI_FAUTEUIL', 'BI_PANNEAU', 'BI_LIVRE', 'BI_VIOLET', 'MQ_MALLE', 'MQ_LAMPION', 'MQ_STATUE', 'MQ_COLONNE', 'MQ_MIROIR', 'MQ_MANNEQUIN', 'MQ_SOCLE', 'MQ_ETAL', 'MQ_AFFICHE', 'Z_MEULE', 'Z_LANTERNE', 'Z_SOCLE', 'Z_ETAL', 'Z_CHARRETTE', 'Z_COURGE', 'Z_EPOUVANTAIL', 'Z_STELE', 'D_GIROUETTE', 'H_LAMPADAIRE', 'I_COLONNE', 'Q_STATUE', 'D_TOTEM', 'W_LANTERNE', 'D_CERF_VOLANT', 'L_CHAMPI', 'D_SOCLE', 'H_PENDULE', 'Q_MEDUSE', 'D_CHARIOT', 'H_STATUE', 'W_GLACON', 'L_TOTEM', 'W_STATUE', 'I_TORCHE', 'D_ROCHER', 'L_LANTERNE', 'D_FANION', 'D_ETAL', 'H_ENGRENAGE', 'I_STATUE', 'Q_CORAIL', 'D_OS'}
PONTS_BASES = {"PONT_H": ("PONT_H", "PONT_V", "PONT_LH", "PONT_LV")}
for _b in ("K_PONT_NUAGE", "J_PASSAGE", "X_PASSAGE", "G_PONT", "U_PONT", "Q_PONT", "W_PONT", "H_PASSERELLE", "L_PONT", "I_PONT", "D_PONT", "P_PONT", "Z_PONT", "MQ_PONT", "BI_PONT", "MI_PONT", "BB_PONT", "EC_PONT", "RO_PONT", "LM_PONT", "CI_PONT", "FG_PONT", "BA_PONT", "AM_PONT", "QO_PONT", "SG_PONT", "JA_PONT", "MT_PONT", "TS_PONT", "GT_PONT", "FE_PONT", "PB_PONT", "TH_PONT", "BL_PONT", "RI_PONT"):
    PONTS_BASES[_b] = (_b, _b + "_V", _b + "_LH", _b + "_LV")


def pont_forme(g, x, y):
    """v0.37 : même choix que pont_tuile() dans source/exploration.c."""
    def c(xx, yy):
        if 0 <= yy < len(g) and 0 <= xx < len(g[yy]):
            return g[yy][xx]
        return "#"
    g0, d0, h0, b0 = x, x, y, y
    while c(g0 - 1, y) == "=": g0 -= 1
    while c(d0 + 1, y) == "=": d0 += 1
    while c(x, h0 - 1) == "=": h0 -= 1
    while c(x, b0 + 1) == "=": b0 += 1
    lh, lv = d0 - g0 + 1, b0 - h0 + 1
    bout_h = c(g0 - 1, y) != "~" and c(d0 + 1, y) != "~"
    bout_v = c(x, h0 - 1) != "~" and c(x, b0 + 1) != "~"
    eg, ed, eh, eb = c(x - 1, y) == "~", c(x + 1, y) == "~", c(x, y - 1) == "~", c(x, y + 1) == "~"
    if bout_h != bout_v:
        vertical = bout_v
    else:
        vertical = lv > lh if lv != lh else ((eg and ed) or (not eh and not eb and (eg or ed)))
    E = lambda a, b: c(a, b) == "="
    if vertical:
        return 3 if (not eg or not ed or (E(x, y - 1) and (E(x - 1, y - 1) or E(x + 1, y - 1)))
                     or (E(x, y + 1) and (E(x - 1, y + 1) or E(x + 1, y + 1)))) else 1
    return 2 if (not eh or not eb or (E(x - 1, y) and (E(x - 1, y - 1) or E(x - 1, y + 1)))
                 or (E(x + 1, y) and (E(x + 1, y - 1) or E(x + 1, y + 1)))) else 0


# v0.42 : coins arrondis (mêmes règles que bloc_a() dans source/exploration.c)
ARRONDIS = {"archipel": ("K", 0), "verre": ("J", 0), "etoiles": ("X", 1), "geant": ("G", 1), "seuil": ("U", 1), "abysses": ("Q", 1),
            "glace": ("W", 1), "rouages": ("H", 1), "lucioles": ("L", 1), "jungle": ("I", 1), "canyon": ("D", 1), "geole": ("P", 1), "moisson": ("Z", 1), "masques": ("MQ", 1), "livres": ("BI", 1), "mine": ("MI", 1), "bambou": ("BB", 1), "echo": ("EC", 1), "ronce": ("RO", 1), "lame": ("LM", 1), "ciel": ("CI", 1), "forge": ("FG", 1), "balance": ("BA", 1), "ames": ("AM", 1), "midi": ("QO", 1), "songe": ("SG", 1), "jadis": ("JA", 1), "lampes": ("MT", 1), "sansloi": ("TS", 1), "tribunal": ("GT", 1), "fete": ("FE", 1), "paquebot": ("PB", 1), "theatre": ("TH", 1), "blanche": ("BL", 1), "rivage": ("RI", 1)}


def arrondi(g, theme, x, y):
    if theme not in ARRONDIS or not (0 < y < len(g) - 1 and 0 < x < min(len(g[y]), len(g[y - 1]), len(g[y + 1])) - 1): return None
    c, h, b, gg, d = g[y][x], g[y - 1][x], g[y + 1][x], g[y][x - 1], g[y][x + 1]
    pre, dalle = ARRONDIS[theme]
    if c == ":": t, genre = (lambda q: q in ",.faAr"), "RC"
    elif c == "," or c == "m" and dalle: t, genre = (lambda q: q == "~"), "RV" if c == "," else "RM"
    else: return None
    for coin, a, e, k, l in (("HG", h, gg, b, d), ("HD", h, d, b, gg), ("BG", b, gg, h, d), ("BD", b, d, h, gg)):
        if t(a) and t(e) and not t(k) and not t(l): return "%s_%s_%s" % (pre, genre, coin)


def bloc_a(g, theme, x, y):
    r = arrondi(g, theme, x, y)
    if r: return r
    n = _bloc_a(g, theme, x, y)
    if g[y][x] == "=" and n in PONTS_BASES:
        return PONTS_BASES[n][pont_forme(g, x, y)]
    if n in SUR_DALLE and any(0 <= yy < len(g) and 0 <= xx < len(g[yy]) and g[yy][xx] == "m"
                              for (xx, yy) in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
        return n + "_M"
    return n


def _bloc_a(g, theme, x, y):
    def case(xx, yy):
        if 0 <= yy < len(g) and 0 <= xx < len(g[0]):
            return g[yy][xx]
        return "~"
    c = case(x, y)
    dessous, dessus = case(x, y + 1), case(x, y - 1) if y > 0 else "."
    ecole, manoir, brume = theme == "ecole", theme == "manoir", theme == "brumevent"
    if manoir and c in "W{*()><]":                 # v0.67 : l'épilogue
        return "EP_" + dict(zip("W{*()><]", ("TRANSAT", "NAPPE", "LANTERNE", "COUSSIN", "BOITE", "HUBLOT", "PORTILLON", "TRAITS")))[c]
    nuit = theme == "cendrelune"
    if theme == "rivage":                         # v0.66 : le Rivage
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "OYATS", "a": "BOUEE", "r": "CASIERS", "l": "FANAL", "}": "TABLE", "W": "TRANSAT", "v": "BLANC", "<": "PANNEAU", "I": "MAISON",
              "V": "COQUE", "G": "FILET", "{": "FOUR_M", "n": "ETAGERE_M", "Z": "LIT_M", "h": "PORTE_M", "q": "ESCALIER_M", "*": "CLOCHE", "+": "MARQUE", "1": "PASSE", "2": "BARQUE_OK", "3": "PONTON"}
        if c in B_: return "RI_" + B_[c]
        if c == "~": return "RI_BORD" if (y > 0 and dessus not in "~=") else ("RI_VIDE_1" if not variante(x, y, 5) else "RI_VIDE_2")
        if c == ",": return "RI_SOL_1" if variante(x, y, 5) else "RI_SOL_2"
        if c == "#": return "RI_MUR_DESSUS" if dessous == "#" else "RI_MUR_2" if x % 5 == 2 else "RI_MUR_3" if x % 10 == 5 else "RI_MUR_1"
    if theme == "blanche":                        # v0.65 : la Forêt Blanche
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "BOULEAU", "a": "HOUX", "r": "BUCHES", "l": "LANTERNE", "}": "TABLE", "W": "BANC", "v": "BLANC", "<": "PANNEAU", "I": "CABANE",
              "V": "SOUCHE", "G": "CLOTURE", "{": "FEU", "n": "FIOLES_M", "Z": "LIT_M", "*": "CADRAN_H", "+": "MARQUE"}
        if c in B_: return "BL_" + B_[c]
        if c == "~": return "BL_BORD" if (y > 0 and dessus not in "~=") else ("BL_VIDE_1" if not variante(x, y, 4) else "BL_VIDE_2")
        if c == ",": return "BL_SOL_1" if variante(x, y, 5) else "BL_SOL_2"
        if c == "#": return "BL_MUR_DESSUS" if dessous == "#" else "BL_MUR_2" if x % 6 == 2 else "BL_MUR_1"
    if theme == "theatre":                        # v0.64 : le Théâtre du Ciel
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "COLONNE", "a": "ROSES", "r": "MALLE", "l": "TORCHERE", "G": "RIDEAU", "}": "TABLE", "W": "FAUTEUIL", "v": "BLANC", "<": "PANNEAU", "I": "STATUE",
              "V": "DIVAN_M", "n": "COIFFEUSE_M", "{": "PORTANT_M", "Z": "DECOR_M", "*": "POULIE_M", "u": "ETEINTE", "o": "ALLUMEE", "+": "MARQUE"}
        if c in B_: return "TH_" + B_[c]
        if c == "~": return "TH_BORD" if (y > 0 and dessus not in "~=") else ("TH_VIDE_1" if not variante(x, y, 4) else "TH_VIDE_2")
        if c == ",": return "TH_SOL_1" if variante(x, y, 5) else "TH_SOL_2"
        if c == "#": return "TH_MUR_DESSUS" if dessous == "#" else "TH_MUR_2" if x % 5 == 2 else "TH_MUR_3" if x % 10 == 5 else "TH_MUR_1"
    if theme == "paquebot":                       # v0.63 : le Paquebot des Nuages
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "PALMIER", "a": "BOUEE", "r": "VALISES", "l": "LAMPE", "G": "PAVOIS", "{": "FOURNEAU", "}": "TABLE", "W": "TRANSAT", "v": "BLANC", "<": "PANNEAU",
              "I": "CHALOUPE", "V": "COUCHETTE_M", "n": "COMPTOIR_M", "Z": "ARMOIRE_M", "*": "MACHINE_M", "y": "FOSSE", "x": "CROIX", "b": "CAISSE", "B": "CAISSE_OK", "p": "PILIER", "^": "LEV_H", "_": "LEV_B", "(": "LEV_G", ")": "LEV_D", "!": "CLOCHE"}
        if c in B_: return "PB_" + B_[c]
        if c == "~": return "PB_BORD" if (y > 0 and dessus not in "~=") else ("PB_VIDE_1" if not variante(x, y, 4) else "PB_VIDE_2")
        if c == ",": return "PB_SOL_1" if variante(x, y, 5) else "PB_SOL_2"
        if c == "#": return "PB_MUR_DESSUS" if dessous == "#" else "PB_MUR_2" if x % 4 == 1 else "PB_MUR_3" if x % 12 == 7 else "PB_MUR_1"
    if theme == "fete":                           # v0.62 : le Pays des Mille Fêtes
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ARBRE", "a": "BALLONS", "r": "CADEAUX", "l": "LAMPION", "n": "ETAL", "G": "FANION", "{": "TORCHE", "}": "TABLE", "W": "BANC",
              "Z": "PORTES", "v": "BLANC", "<": "PANNEAU", "I": "MAISON", "+": "ROSACE", "*": "MANEGE", "u": "ETEINTE", "o": "ALLUMEE", "1": "PAS_E1", "2": "PAS_E2", "3": "PAS_E3", "4": "PAS_E4"}
        if c in B_: return "FE_" + B_[c]
        if c == "~": return "FE_BORD" if (y > 0 and dessus not in "~=") else ("FE_VIDE_1" if not variante(x, y, 5) else "FE_VIDE_2")
        if c == ",": return "FE_SOL_1" if variante(x, y, 4) else "FE_SOL_2"
        if c == "#": return "FE_MUR_DESSUS" if dessous == "#" else "FE_MUR_2" if x % 6 == 2 else "FE_MUR_3" if x % 6 == 5 else "FE_MUR_1"
    if theme == "pesee":                          # v0.61 : les salles de pesée (le nombre est lu dans la ligne « poids »)
        if c == "#": return "GP_MUR_DESSUS" if dessous == "#" else "GP_MUR_2" if x % 6 == 2 else "GP_MUR_3" if x % 6 == 5 else "GP_MUR_1"
        return {"_": "GP_POIDS_P1", "$": "GP_POIDS_C1", "l": "GP_LAMPE_M", "<": "GP_PANNEAU_M", "W": "GP_BANC_M", "A": "GP_COLONNE_M", "a": "GP_PLANTE_M", ":": "GP_CHEMIN", ",": "GP_SOL_1"}.get(c, "GP_DALLE")
    if theme == "tribunal":                       # v0.61 : le Grand Tribunal
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "COLONNE", "a": "PLANTE", "r": "DOSSIERS", "l": "LAMPE", "n": "ETAGERE", "G": "BANNIERE", "{": "BRASERO", "}": "TABLE",
              "W": "BANC", "Z": "BARRE", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON", "+": "ROSACE", "*": "GRILLE", "u": "ETEINTE", "o": "ALLUMEE", "%": "NOIR_1"}
        if c in B_: return "GT_" + B_[c]
        if c == "~": return "GT_BORD" if (y > 0 and dessus not in "~=") else ("GT_VIDE_1" if not variante(x, y, 6) else "GT_VIDE_2")
        if c == ",": return "GT_SOL_1" if variante(x, y, 5) else "GT_SOL_2"
        if c == "#": return "GT_MUR_DESSUS" if dessous == "#" else "GT_MUR_2" if x % 6 == 2 else "GT_MUR_3" if x % 6 == 5 else "GT_MUR_1"
    if theme == "sansloi":                        # v0.60 : les Terres sans Loi
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ARBRE", "a": "CHOUX", "r": "CAISSE", "l": "TORCHE", "n": "BUTIN", "G": "DRAPEAU", "{": "COFFRE", "}": "TABLE",
              "W": "HAMAC", "Z": "URNE", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON", "+": "ROSACE", "*": "BARRICADE"}
        if c in B_: return "TS_" + B_[c]
        if c == "~": return "TS_BORD" if (y > 0 and dessus not in "~=") else ("TS_VIDE_1" if not variante(x, y, 5) else "TS_VIDE_2")
        if c == ",": return "TS_SOL_1" if variante(x, y, 4) else "TS_SOL_2"
        if c == "#": return "TS_MUR_DESSUS" if dessous == "#" else "TS_MUR_2" if x % 6 == 2 else "TS_MUR_3" if x % 6 == 5 else "TS_MUR_1"
    if theme == "lampes":                         # v0.59 : la Montagne des Lampes
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "SAPIN", "a": "CAIRN", "r": "ROCHE", "l": "LAMPE", "n": "CROCHETS", "G": "GLACE", "{": "CAISSE", "}": "TABLE",
              "W": "LIT", "Z": "STELE", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON", "u": "ETEINTE", "o": "ALLUMEE"}
        if c in B_: return "MT_" + B_[c]
        if c == "~": return "MT_BORD" if (y > 0 and dessus not in "~=") else ("MT_VIDE_1" if not variante(x, y, 7) else "MT_VIDE_2")
        if c == ",": return "MT_SOL_1" if variante(x, y, 3) else "MT_SOL_2"
        if c == "#": return "MT_MUR_DESSUS" if dessous == "#" else "MT_MUR_2" if x % 6 == 2 else "MT_MUR_3" if x % 6 == 5 else "MT_MUR_1"
    if theme == "jadis":                          # v0.58 : l'École de Magie, autrefois
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ARBRE", "a": "BUISSON", "r": "MALLE", "l": "LAMPE", "n": "LIVRES", "G": "ARMURE", "{": "COFFRE", "}": "TABLE",
              "W": "LIT", "Z": "TABLEAU", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON", "*": "RACINE", "?": "VEILLE", "1": "PLAQUE_1", "2": "PLAQUE_2", "3": "PLAQUE_3", "(": "PORTE_1", ")": "PORTE_2", ";": "PORTE_3", "E": "ZONE_1", "N": "ZONE_2", "R": "ZONE_3"}
        if c in B_: return "JA_" + B_[c]
        if c == "~": return "JA_BORD" if (y > 0 and dessus not in "~=") else ("JA_VIDE_1" if not variante(x, y, 13) else "JA_VIDE_2")
        if c == ",": return "JA_SOL_1" if (x // 2 + y // 2) % 2 else "JA_SOL_2"
        if c == "#": return "JA_MUR_DESSUS" if dessous == "#" else "JA_MUR_2" if x % 6 == 2 else "JA_MUR_3" if x % 6 == 5 else "JA_MUR_1"
    if theme == "songe":                          # v0.57 : la Maison des Songes
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ARBRE", "a": "OREILLERS", "r": "LAINE", "l": "VEILLEUSE", "n": "CONTES", "G": "PARAVENT", "{": "JOUETS", "}": "TABLE",
              "W": "LIT", "Z": "REVEIL", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON", "1": "COUSSIN_1", "2": "COUSSIN_2", "3": "COUSSIN_3", "(": "RIDEAU_1", ")": "RIDEAU_2", ";": "RIDEAU_3", "+": "OUVERT_1", "C": "OUVERT_2", "P": "OUVERT_3"}
        if c in B_: return "SG_" + B_[c]
        if c == "~": return "SG_BORD" if (y > 0 and dessus not in "~=") else ("SG_VIDE_1" if variante(x, y, 4) else "SG_VIDE_2")
        if c == ",": return "SG_SOL_1" if (x + y) % 2 else "SG_SOL_2"
        if c == "#": return "SG_MUR_DESSUS" if dessous == "#" else "SG_MUR_2" if x % 6 == 2 else "SG_MUR_3" if x % 6 == 5 else "SG_MUR_1"
    if theme == "midi":                           # v0.56 : le Quartier des Ombres volées
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ARBRE", "a": "BUISSON", "r": "JARRE", "l": "LAMPE", "n": "LINGE", "G": "PARASOL", "{": "CAISSE", "}": "TABLE",
              "W": "BANC", "Z": "CADRAN", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON", "P": "SOLEIL", "C": "LUNE"}
        if c in B_: return "QO_" + B_[c]
        if c == "~": return "QO_BORD" if (y > 0 and dessus not in "~=") else ("QO_VIDE_1" if variante(x, y, 4) else "QO_VIDE_2")
        if c == ",": return "QO_SOL_1" if variante(x, y, 5) else "QO_SOL_2"
        if c == "#": return "QO_MUR_DESSUS" if dessous == "#" else "QO_MUR_2" if x % 5 == 2 else "QO_MUR_3" if x % 5 == 4 else "QO_MUR_1"
    if theme == "ames":                           # v0.55 : la Prison des âmes
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ARBRE", "a": "BUISSON", "r": "STATUE", "l": "LAMPE", "n": "REGISTRES", "G": "COLONNE", "{": "CAISSE", "}": "TABLE",
              "W": "LIT", "Z": "LUTRIN", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON", "(": "BARRIERE", "+": "BARRIERE_B", ")": "GRILLE", "C": "GRILLE_B", "P": "MUET"}
        if c in B_: return "AM_" + B_[c]
        if c == "~": return "AM_BORD" if (y > 0 and dessus not in "~=") else ("AM_VIDE_1" if variante(x, y, 5) else "AM_VIDE_2")
        if c == ",": return "AM_SOL_1" if variante(x, y, 5) else "AM_SOL_2"
        if c == "#": return "AM_MUR_DESSUS" if dessous == "#" else "AM_MUR_2" if x % 6 == 2 else "AM_MUR_3" if x % 6 == 5 else "AM_MUR_1"
    if theme == "balance":                        # v0.54 : la Cité des Balances
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ARBRE", "a": "BUISSON", "r": "BUSTE", "l": "LAMPE", "n": "DOSSIERS", "G": "COLONNE", "{": "CAISSE", "}": "TABLE",
              "W": "BANC", "Z": "BARRE", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON"}
        if c in B_: return "BA_" + B_[c]
        if c == "~": return "BA_BORD" if (y > 0 and dessus not in "~=") else ("BA_VIDE_1" if variante(x, y, 3) else "BA_VIDE_2")
        if c == ",": return "BA_SOL_1" if variante(x, y, 5) else "BA_SOL_2"
        if c == "#": return "BA_MUR_DESSUS" if dessous == "#" else "BA_MUR_2" if x % 6 == 2 else "BA_MUR_3" if x % 3 == 1 else "BA_MUR_1"
    if theme == "forge":                          # v0.53 : la Forge des Étoiles
        B_ = {".": "ETINCELLES", "f": "ETINCELLES", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "CREUSET", "a": "BARRE", "r": "ROCHE", "l": "LAMPE", "n": "ENCLUME", "G": "RATELIER", "{": "CAISSE", "}": "TABLE",
              "W": "LIT", "Z": "FOYER", "v": "VIOLET", "<": "PANNEAU", "(": "HAUT_1", ")": "HAUT_2", ";": "HAUT_3", "+": "BAS_1", "C": "BAS_2", "P": "BAS_3", "_": "VANNE_1", "$": "VANNE_2", "*": "VANNE_3"}
        if c in B_: return "FG_" + B_[c]
        if c == "~": return "FG_BORD" if (y > 0 and dessus not in "~=") else ("FG_VIDE_1" if variante(x, y, 2) else "FG_VIDE_2")
        if c == ",": return "FG_SOL_1" if variante(x, y, 5) else "FG_SOL_2"
        if c == "#": return "FG_MUR_DESSUS" if dessous == "#" else "FG_MUR_2" if x % 6 == 2 else "FG_MUR_3" if x % 6 == 5 else "FG_MUR_1"
    if theme == "ciel":                           # v0.52 : chapitre 4, la montée vers la Forge
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ARBRE", "a": "POUSSE", "r": "ROCHE", "l": "LAMPE", "{": "CAISSE", "}": "TABLE", "n": "LUNETTE", "G": "SPHERE",
              "W": "COUSSIN", "Z": "PUPITRE", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON"}
        if c in B_: return "CI_" + B_[c]
        if c == "~": return "CI_BORD" if (y > 0 and dessus not in "~=") else ("CI_VIDE_1" if variante(x, y, 3) else "CI_VIDE_2")
        if c == ",": return "CI_SOL_1" if variante(x, y, 2) else "CI_SOL_2"
        if c == "#": return "CI_MUR_DESSUS" if dessous == "#" else "CI_MUR_2" if x % 4 == 2 else "CI_MUR_1" if variante(x, y, 4) else "CI_MUR_3"
    if theme == "lame":                           # v0.51 : chapitre 4, monde 8
        B_ = {".": "COQUELICOT", "f": "COQUELICOT", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "EPEES", "a": "EPEE", "r": "ROCHE", "l": "FEU", "{": "CAISSE", "}": "TABLE", "n": "BOUCLIER", "G": "ETENDARD",
              "z": "CHOUX", "Z": "STELE", "v": "VIOLET", "<": "PANNEAU", "I": "TENTE", "*": "STELE_M"}
        if c in B_: return "LM_" + B_[c]
        if c == "~": return "LM_BORD" if (y > 0 and dessus not in "~=") else ("LM_VIDE_1" if variante(x, y, 5) else "LM_VIDE_2")
        if c == ",": return "LM_SOL_1" if variante(x, y, 4) else "LM_SOL_2"
        if c == "#": return "LM_MUR_DESSUS" if dessous == "#" else "LM_MUR_2" if x % 5 == 2 else "LM_MUR_1" if variante(x, y, 6) else "LM_MUR_3"
    if theme == "ronce":                          # v0.50 : chapitre 4, monde 7
        B_ = {".": "PETALES", "f": "PETALES", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ROSIER", "a": "BUIS", "r": "STATUE", "l": "LAMPE", "{": "LIT", "}": "TABLE", "n": "MANNEQUIN", "G": "ARMURE",
              "W": "TAPISSERIE", "Z": "GRAND_ROSIER", "v": "VIOLET", "<": "PANNEAU", "I": "MAISON", "(": "HAUT_1", ")": "HAUT_2", ";": "HAUT_3", "+": "BAS_1", "C": "BAS_2", "P": "BAS_3",
              "_": "ROSE_12", "$": "ROSE_13", "*": "ROSE_21", "&": "ROSE_23", "@": "ROSE_31", "^": "ROSE_32"}
        if c in B_: return "RO_" + B_[c]
        if c == "~": return "RO_BORD" if (y > 0 and dessus not in "~=") else ("RO_VIDE_1" if variante(x, y, 5) else "RO_VIDE_2")
        if c == ",": return "RO_SOL_1" if variante(x, y, 4) else "RO_SOL_2"
        if c == "#": return "RO_MUR_DESSUS" if dessous == "#" else "RO_MUR_2" if x % 5 == 2 else "RO_MUR_1" if variante(x, y, 6) else "RO_MUR_3"
    if theme == "echo":                           # v0.49 : chapitre 4, monde 6
        B_ = {".": "FLEURS", "f": "FLEURS", ":": "CHEMIN", "=": "PONT", "m": "DALLE", "A": "ORGUE", "a": "BUISSON", "r": "ROCHE", "l": "LAMPE", "{": "GONG", "}": "PUPITRE", "n": "DIAPASON", "G": "COLONNE",
              "W": "TAMBOUR", "z": "CLOCHETTES", "Z": "CORNE", "v": "VIOLET", "<": "PANNEAU", "T": "EAU", "I": "MAISON", "_": "PIERRE_1", "$": "PIERRE_2", "*": "PIERRE_3", "(": "HAUT_1", ")": "HAUT_2", ";": "HAUT_3",
              "+": "BAS_1", "C": "BAS_2", "P": "BAS_3"}
        if c in B_: return "EC_" + B_[c]
        if c == "~": return "EC_BORD" if (y > 0 and dessus not in "~=") else ("EC_VIDE_1" if variante(x, y, 5) else "EC_VIDE_2")
        if c == ",": return "EC_SOL_1" if variante(x, y, 4) else "EC_SOL_2"
        if c == "#": return "EC_MUR_DESSUS" if dessous == "#" else "EC_MUR_2" if x % 5 == 2 else "EC_MUR_1" if variante(x, y, 6) else "EC_MUR_3"
    if theme == "bambou":                         # v0.48 : chapitre 4, monde 5
        B_ = {".": "FOUGERE", "f": "FOUGERE", ":": "CHEMIN", "=": "PONT", "m": "PLANCHER", "A": "BAMBOU", "a": "POUSSE", "r": "ROCHE", "l": "LAMPION", "{": "FOYER", "}": "TABLE", "n": "STELE", "G": "POTEAU",
              "W": "JARRE", "z": "CARILLON", "v": "VIOLET", "<": "PANNEAU", "u": "LANTERNE", "o": "LANTERNE_ON", "p": "PARAVENT", "I": "MAISON"}
        if c in "ZV": return "BB_PANDA_%s%s" % ("G" if c == "Z" else "D", "" if case(x + (-1 if c == "Z" else 1), y) == "=" else "H")
        if c in B_: return "BB_" + B_[c]
        if c == "T": return "BB_EAU_H" if dessus != "T" else "BB_EAU"
        if c == "%": return "BB_BRUME_1" if variante(x, y, 3) else "BB_BRUME_2"
        if c == "~": return "BB_BORD" if (y > 0 and dessus not in "~=") else ("BB_VIDE_1" if variante(x, y, 5) else "BB_VIDE_2")
        if c == ",": return "BB_SOL_1" if variante(x, y, 4) else "BB_SOL_2"
        if c == "#": return "BB_MUR_DESSUS" if dessous == "#" else "BB_MUR_2" if x % 5 == 2 else "BB_MUR_1" if variante(x, y, 6) else "BB_MUR_3"
    if theme == "mine":                           # v0.47 : chapitre 4, monde 4
        B_ = {".": "GRAVIER", "f": "GRAVIER", ":": "PLANCHES", "=": "PONT", "m": "TERRE", "A": "CRISTAL", "a": "ROCHE", "r": "TONNEAU", "l": "LAMPE", "{": "GRANDE_LAMPE", "^": "GRANDE_LAMPE_ON",
              "}": "ETABLI", "n": "CANARI", "G": "ETAI", "p": "ETAI", "W": "MINERAI", "Z": "WAGONNET", "z": "CHAMPI", "v": "VIOLET", "<": "PANNEAU", "u": "LEVIER_1_M", "o": "LEVIER_2_M"}
        if c == "T":
            at = lambda a, b: 0 <= b < len(g) and 0 <= a < len(g[b]) and g[b][a] == "T"      # noqa: E731
            d = "".join(k for k, (a, b) in zip("HBGD", ((0, -1), (0, 1), (-1, 0), (1, 0))) if at(x + a, y + b))
            return "MI_BUTOIR_" + (d or "B") if len(d) < 2 else "MI_RAIL_" + (d if len(d) == 2 else "GD" if "GD" in d else "HB")
        if c in B_: return "MI_" + B_[c]
        if c == "~": return "MI_BORD" if (y > 0 and dessus not in "~=T") else ("MI_VIDE_1" if variante(x, y, 7) else "MI_VIDE_2")
        if c == ",": return "MI_SOL_1" if variante(x, y, 4) else "MI_SOL_2"
        if c == "#": return "MI_MUR_DESSUS" if dessous == "#" else "MI_MUR_2" if x % 5 == 2 else "MI_MUR_1" if variante(x, y, 6) else "MI_MUR_3"
    if theme == "livres":                         # v0.46 : chapitre 4, monde 3
        B_ = {".": "PAGES", "f": "PAGES", ":": "TAPIS", "=": "PONT", "m": "PARQUET", "A": "PILE", "a": "PETITE_PILE", "r": "GLOBE", "l": "LAMPE", "p": "ECHELLE",
              "{": "PUPITRE", "}": "BUREAU", "n": "BUSTE", "G": "COLONNE", "W": "VITRINE", "Z": "FAUTEUIL", "v": "VIOLET", "<": "PANNEAU", "u": "LIVRE", "?": "CHOUETTE"}
        if c in B_: return "BI_" + B_[c]
        if c == "~": return "BI_BORD" if (y > 0 and dessus not in "~=") else ("BI_VIDE_1" if variante(x, y, 5) else "BI_VIDE_2")
        if c == ",": return "BI_SOL_1" if variante(x, y, 4) else "BI_SOL_2"
        if c == "#": return "BI_MUR_DESSUS" if dessous == "#" else ("BI_MUR_1" if variante(x, y, 2) else "BI_MUR_2") if variante(x, y, 3) else "BI_MUR_3"
    if theme == "masques":                        # v0.45 : chapitre 4, monde 2
        Q_ = {".": "CONFETTIS", "f": "CONFETTIS", ":": "TAPIS", "=": "PONT", "m": "PARQUET", "A": "ARBRE", "a": "BAC", "r": "MALLE", "l": "LAMPION",
              "h": "MAISON", "{": "SOCLE", "}": "ETAL", "p": "GONDOLE", "n": "STATUE", "G": "COLONNE", "W": "MIROIR", "Z": "MANNEQUIN", "v": "VIOLET",
              "<": "AFFICHE", "1": "PORTANT_1", "2": "PORTANT_2", "3": "PORTANT_3", "u": "TENTURE_1", "o": "TENTURE_2", "T": "TENTURE_3"}
        if c in Q_ and not (c in "123" and any("4" in l for l in g)): return "MQ_" + Q_[c]
        if c == "~": return "MQ_BORD" if (y > 0 and dessus not in "~=") else ("MQ_CANAL_1" if variante(x, y, 3) else "MQ_CANAL_2")
        if c == ",": return "MQ_PAVE_1" if variante(x, y, 4) else "MQ_PAVE_2"
        if c == "#": return "MQ_MUR_DESSUS" if dessous == "#" else "MQ_MUR_FACE" if variante(x, y, 3) else "MQ_MUR_FENETRE"
    if theme == "moisson":                        # v0.44 : chapitre 4, monde 1
        Z_ = {".": "FEUILLES", "f": "FEUILLES", ":": "CHEMIN", "=": "PONT", "m": "PLANCHER", "k": "CHAUME", "A": "POMMIER", "a": "HERBES",
              "r": "MEULE", "l": "LANTERNE", "h": "MAISON", "{": "SOCLE", "}": "ETAL", "p": "CHARRETTE", "n": "COURGE", "G": "MOULIN",
              "W": "RUCHE", "Z": "EPOUVANTAIL", "v": "VIOLET", "<": "STELE", "0": "PANTIN", "9": "MARQUE", "!": "MARQUE_PLEINE"}
        if c in Z_: return "Z_" + Z_[c]
        if c in "Bx": return "Z_BLE_1" if variante(x, y, 5) else "Z_BLE_2"
        if c == "~": return "Z_BORD" if (y > 0 and dessus not in "~=") else ("Z_MER_1" if variante(x, y, 3) else "Z_MER_2")
        if c == ",": return "Z_PRE_1" if variante(x, y, 4) else "Z_PRE_2"
        if c == "#": return "Z_MUR_DESSUS" if dessous == "#" else "Z_MUR_FACE"
    if theme == "geole":                          # v0.43 : la Geôle d'Obsidienne
        P_ = {".": "P_FISSURE", "f": "P_FISSURE", ":": "P_ALLEE", "=": "P_PONT", "m": "P_DAMIER", "A": "P_COLONNE",
              "a": "P_ECLATS", "r": "P_BLOC_BRISE", "l": "P_LANTERNE", "{": "P_SOCLE", "}": "P_SERRURE", "n": "P_CHAINES",
              "G": "P_CAGE", "W": "P_FERS", "Z": "P_STATUE", "v": "P_VIOLET", "<": "P_STELE", "h": "P_CELLULE", "?": "P_OEIL",
              "0": "P_BLOC", "9": "P_MARQUE", "!": "P_MARQUE_PLEINE", "N": "P_VENT_N", "R": "P_VENT_S", "C": "P_VENT_E", "P": "P_VENT_O"}
        if c in P_: return P_[c]
        if c == "~":
            return "P_BORD" if (y > 0 and dessus not in "~=NRCP") else ("P_VIDE_1" if variante(x, y, 3) else "P_VIDE_2")
        if c == ",":
            return "P_SOL_1" if variante(x, y, 5) else "P_SOL_2"
        if c == "#":
            return "P_MUR_DESSUS" if dessous == "#" else "P_MUR_FACE"
    if theme == "canyon":                         # v0.41 : chapitre 3, monde 6
        D_ = {".": "CAILLOUX", "f": "CAILLOUX", ":": "PISTE", "=": "PONT", "m": "DALLE", "N": "VENT_N", "R": "VENT_S",
              "C": "VENT_E", "P": "VENT_O", "A": "CACTUS", "a": "HERBES", "r": "ROCHER", "h": "TENTE", "l": "FANION",
              "{": "SOCLE", "}": "ETAL", "p": "CHARIOT", "n": "CERF_VOLANT", "G": "GIROUETTE", "W": "OS",
              "Z": "TOTEM", "v": "VIOLET", "<": "CLOCHE"}
        if c in D_: return "D_" + D_[c]
        if c == "~":
            return "D_BORD" if (y > 0 and dessus not in "~=NRCP") else ("D_RAVIN_1" if variante(x, y, 3) else "D_RAVIN_2")
        if c == ",":
            return "D_SOL_1" if variante(x, y, 4) else "D_SOL_2"
        if c == "#":
            return "D_MUR_DESSUS" if dessous == "#" else "D_MUR_FACE"
    if theme == "jungle":                         # v0.40 : chapitre 3, monde 5
        I_ = {".": "I_FEUILLES", "f": "I_FEUILLES", ":": "I_DALLES", "=": "I_PONT", "m": "I_TEMPLE",
              "A": "I_ARBRE", "a": "I_FOUGERE", "r": "I_ROCHER", "h": "I_HUTTE", "l": "I_TORCHE",
              "{": "I_SOCLE", "}": "I_ETAL", "p": "I_TETE", "n": "I_FLEUR", "G": "I_COLONNE",
              "W": "I_BUISSON", "Z": "I_STATUE", "v": "I_VIOLET", "<": "I_FRESQUE", "0": "I_BLOC",
              "9": "I_MARQUE", "!": "I_MARQUE_PLEINE"}
        if c in I_: return I_[c]
        if c == "~":
            return "I_BORD" if (y > 0 and dessus not in "~=") else ("I_EAU_1" if variante(x, y, 3) else "I_EAU_2")
        if c == ",":
            return "I_HERBE_1" if variante(x, y, 4) else "I_HERBE_2"
        if c == "#":
            return "I_MUR_DESSUS" if dessous == "#" else "I_MUR_FACE"
    if theme == "lucioles":                       # v0.39 : chapitre 3, monde 4
        L_ = {".": "L_VASE", "f": "L_VASE", ":": "L_PLANCHES", "=": "L_PONT", "m": "L_PLANCHER",
              "A": "L_SAULE", "a": "L_ROSEAUX", "r": "L_SOUCHE", "h": "L_CABANE", "l": "L_LANTERNE",
              "{": "L_SOCLE", "}": "L_ETAL", "p": "L_BARQUE", "n": "L_NENUPHAR", "G": "L_CHAMPI",
              "W": "L_LUCIOLES", "Z": "L_TOTEM", "v": "L_VIOLET", "<": "L_LANTERNE_PIERRE", "0": "L_TRONC",
              "9": "L_MARQUE", "!": "L_MARQUE_PLEINE"}
        if c in L_: return L_[c]
        if c == "~":
            return "L_BORD" if (y > 0 and dessus not in "~=") else ("L_EAU_1" if variante(x, y, 3) else "L_EAU_2")
        if c == ",":
            return "L_MOUSSE_1" if variante(x, y, 4) else "L_MOUSSE_2"
        if c == "#":
            return "L_MUR_DESSUS" if dessous == "#" else "L_MUR_FACE"
    if theme == "rouages":                        # v0.38 : chapitre 3, monde 3
        H_ = {".": "H_GRILLE", "f": "H_GRILLE", ":": "H_RAIL", "=": "H_PASSERELLE", "m": "H_PARQUET",
              "A": "H_ENGRENAGE", "a": "H_TUYAUX", "r": "H_CAISSE_DECOR", "h": "H_ATELIER", "l": "H_LAMPADAIRE",
              "{": "H_CHAUDIERE", "}": "H_ETABLI", "p": "H_AUTOMATE", "n": "H_EVENT", "G": "H_PENDULE",
              "W": "H_RESSORT", "Z": "H_STATUE", "v": "H_VIOLET", "<": "H_CADRAN", "0": "H_CAISSE",
              "9": "H_MARQUE", "!": "H_MARQUE_PLEINE"}
        if c in H_: return H_[c]
        if c == "~":
            return "H_BORD" if (y > 0 and dessus not in "~=") else ("H_FOSSE_1" if variante(x, y, 3) else "H_FOSSE_2")
        if c == ",":
            return "H_TOLE_1" if variante(x, y, 4) else "H_TOLE_2"
        if c == "#":
            return "H_MUR_DESSUS" if dessous == "#" else "H_MUR_FACE"
    if theme == "glace":                          # v0.37 : chapitre 3, monde 2
        W_ = {".": "W_NEIGE_TRACES", "f": "W_NEIGE_TRACES", ":": "W_CHEMIN", "=": "W_PONT", "m": "W_GLACE",
              "A": "W_SAPIN", "a": "W_SAPIN_PETIT", "r": "W_ROCHER", "h": "W_CHALET", "l": "W_LANTERNE",
              "{": "W_SOCLE", "}": "W_ETAL", "p": "W_TRAINEAU", "n": "W_CAIRN", "G": "W_GLACON", "W": "W_BUISSON",
              "Z": "W_STATUE", "v": "W_VIOLET", "<": "W_TOTEM", "0": "W_BLOC", "9": "W_MARQUE", "!": "W_MARQUE_PLEINE"}
        if c in W_: return W_[c]
        if c == "~":
            return "W_BORD" if (y > 0 and dessus not in "~=") else ("W_EAU_1" if variante(x, y, 3) else "W_EAU_2")
        if c == ",":
            return "W_NEIGE_1" if variante(x, y, 4) else "W_NEIGE_2"
        if c == "#":
            return "W_MUR_DESSUS" if dessous == "#" else "W_MUR_FACE"
    if theme == "abysses":                        # v0.36 : chapitre 3, monde 1
        Q = {".": "Q_SABLE_COQUILLES", "f": "Q_SABLE_COQUILLES", ":": "Q_CHEMIN", "=": "Q_PONT", "m": "Q_DALLE",
             "A": "Q_CORAIL", "a": "Q_ALGUE", "r": "Q_ROCHER", "h": "Q_MAISON", "l": "Q_MEDUSE", "{": "Q_SOCLE",
             "}": "Q_ETAL", "p": "Q_EPAVE", "n": "Q_BULLES", "G": "Q_ANCRE", "W": "Q_OURSIN", "Z": "Q_STATUE",
             "v": "Q_VIOLET", "<": "Q_CONQUE", "0": "Q_PERLE", "9": "Q_MARQUE", "!": "Q_MARQUE_PLEINE"}
        if c in Q: return Q[c]
        if c == "~":
            return "Q_BORD" if (y > 0 and dessus not in "~=") else ("Q_EAU_1" if variante(x, y, 3) else "Q_EAU_2")
        if c == ",":
            return "Q_SABLE_1" if variante(x, y, 4) else "Q_SABLE_2"
        if c == "#":
            return "Q_MUR_DESSUS" if dessous == "#" else "Q_MUR_FACE"
    if theme == "seuil":                          # v0.35 : dimension 5
        U = {".": "U_SOL_FISSURE", "f": "U_SOL_FISSURE", ":": "U_CHEMIN", "=": "U_PONT", "m": "U_DALLE",
             "A": "U_COLONNE", "a": "U_FRAGMENT", "r": "U_ROCHER", "p": "U_STELE", "l": "U_LAMPE", "{": "U_SOCLE",
             "n": "U_MIROIR", "h": "U_ARBRE", "Z": "U_PORTE", "v": "U_VIOLET", "0": "U_POUSSE", "9": "U_MARQUE",
             "!": "U_MARQUE_PLEINE"}
        if c in U: return U[c]
        if c == "~":
            return "U_BORD" if (y > 0 and dessus not in "~=") else ("U_VIDE_1" if variante(x, y, 3) else "U_VIDE_2")
        if c == "#": return "U_MUR_DESSUS" if dessous == "#" else "U_MUR_FACE"
        if c == ",": return "U_SOL_1" if variante(x, y, 4) else "U_SOL_2"
    if theme == "geant":                          # v0.34 : dimension 4
        G = {".": "G_TISSU", "f": "G_TISSU", "m": "G_CARRELAGE", ":": "G_CHEMIN", "=": "G_PONT", "A": "G_BOBINE",
             "a": "G_DE_COUDRE", "r": "G_BOUTON", "h": "G_MAISON", "l": "G_BOUGIE", "{": "G_SOCLE", "}": "G_ETAL",
             "p": "G_CRAYON", "n": "G_TASSE", "G": "G_DE_JEU", "v": "G_LIVRES", "Z": "G_MONTRE", "W": "G_EPINGLE",
             "0": "G_SUCRE", "9": "G_MARQUE", "!": "G_MARQUE_PLEINE"}
        if c in G: return G[c]
        if c == "~":
            return "G_BORD" if (y > 0 and dessus not in "~=") else ("G_VIDE_1" if variante(x, y, 3) else "G_VIDE_2")
        if c == "#": return "G_MUR_DESSUS" if dessous == "#" else "G_MUR_FACE"
        if c == ",": return "G_BOIS_1" if variante(x, y, 4) else "G_BOIS_2"
    if theme == "etoiles":                        # v0.33 : dimension 3
        X = {".": "X_SABLE_ETOILES", "f": "X_SABLE_ETOILES", ":": "X_CHEMIN", "=": "X_PASSAGE", "A": "X_CACTUS",
             "a": "X_DUNE", "r": "X_ROCHER", "h": "X_TENTE", "l": "X_LANTERNE", "{": "X_SOCLE", "}": "X_ETAL",
             "p": "X_OBELISQUE", "n": "X_ASTROLABE", "G": "X_TELESCOPE", "m": "X_DALLE", "v": "X_ETOILE",
             "Z": "X_CARTE_CIEL", "0": "X_ETOILE_TOMBEE", "9": "X_SOCLE_VIDE", "!": "X_SOCLE_ALLUME"}
        if c in X: return X[c]
        if c == "~":
            return "X_BORD" if (y > 0 and dessus not in "~=") else ("X_ABIME_1" if variante(x, y, 3) else "X_ABIME_2")
        if c == "#": return "X_MUR_DESSUS" if dessous == "#" else "X_MUR_FACE"
        if c == ",": return "X_SABLE_1" if variante(x, y, 4) else "X_SABLE_2"
    if theme == "verre":                          # v0.32 : dimension 2
        J = {".": "J_SOL_FLEURS", "f": "J_SOL_FLEURS", ":": "J_CHEMIN", "=": "J_PASSAGE", "A": "J_ARBRE",
             "a": "J_ARBUSTE", "r": "J_ROCHER", "n": "J_CLOCHE", "h": "J_HUTTE", "l": "J_LANTERNE", "{": "J_SOCLE",
             "}": "J_ETAL", "p": "J_RACINE", "!": "J_EMETTEUR", "0": "J_CIBLE", "9": "J_CIBLE_ON", "/": "J_MIROIR_SL",
             "\\": "J_MIROIR_BS", "v": "J_FISSURE", "Z": "J_GRANDE_CLOCHE"}
        if c in J: return J[c]
        if c == "~": return "J_FOURRE_1" if variante(x, y, 3) else "J_FOURRE_2"
        if c == "#": return "J_MUR_DESSUS" if dessous == "#" else "J_MUR_FACE"
        if c == ",": return "J_SOL_1" if variante(x, y, 4) else "J_SOL_2"
    if theme == "archipel":                       # v0.31 : dimension 1
        K = {"%": "K_COURANT", ".": "K_HERBE_FLEURS", "f": "K_FLEURS", ":": "K_CHEMIN", "=": "K_PONT_NUAGE",
             "x": "K_PONT_BOIS", "A": "K_ARBRE", "a": "K_ARBUSTE", "r": "K_ROCHER", "h": "K_HUTTE", "W": "K_MOULIN",
             "n": "K_NID", "l": "K_LANTERNE", "p": "K_POTEAU", "{": "K_SOCLE", "}": "K_ETAL", "G": "K_GIROUETTE",
             "m": "K_DALLE"}
        if c in K: return K[c]
        if c == "~":
            return "K_FALAISE" if (y > 0 and dessus not in "~%=x") else ("K_CIEL_1" if variante(x, y, 5) else "K_CIEL_2")
        if c == "#":
            return "K_MUR_DESSUS" if dessous == "#" else "K_MUR_FACE"
        if c == ",":
            return "K_HERBE_1" if variante(x, y, 4) else "K_HERBE_2"
    if theme == "labo":
        Y = {"?": "Y_CUVE", "{": "Y_MACHINE", "}": "Y_FIOLES", "!": "Y_EMETTEUR", "0": "Y_RECEPTEUR",
             "9": "Y_RECEPTEUR_ON", "/": "Y_MIROIR_SL", "\\": "Y_MIROIR_BS", ";": "Y_CRISTAL", ")": "Y_PLANTE",
             "~": "Y_VIDE", "%": "R_EAU_1", "m": "Y_GRILLE", "k": "Y_CABLES", "J": "Y_MUR_TABLEAU",
             "t": "Y_MUR_TUYAUX", "y": "Y_MUR_ECRAN", "j": "Y_MUR_HUBLOT", "h": "Y_MUR_HORLOGE",
             "T": "Y_PAILLASSE", "d": "Y_BUREAU", "l": "Y_LIVRES", "b": "Y_CAISSES", "v": "Y_BONBONNE",
             "r": "Y_ARMOIRE", "g": "Y_CONSOLE", "n": "Y_LAMPE", "|": "Y_TESLA", "Z": "Y_SABLIER",
             "u": "Y_ENGRENAGES", "z": "Y_TUYAU_SOL", "o": "Y_TABOURET"}
        if c in Y: return Y[c]
        if c in MUR:
            if dessous in MUR or dessous in PORTES: return "Y_MUR_DESSUS"
            return "PLAQUE" if c == "q" else "Y_MUR_FACE"
        if c == ",":
            return "Y_SOL_1" if variante(x, y, 3) else "Y_SOL_2"
    if theme == "chateau":
        N = {"*": "N_PIQUES_HAUT", "+": "N_PIQUES_BAS", "|": "N_TORCHE", ";": "N_STATUE", '"': "N_BARRIERE",
             "?": "N_ORBE", "{": "N_TRONE", "}": "N_CHANDELIER", ")": "N_RIDEAU", "'": "N_FORME", ".": "N_FELURE",
             "0": "S_ROCHER", "9": "S_PLAQUE", "!": "S_PLAQUE_ROCHER"}
        if c == "~": return "N_VIDE_1" if variante(x, y, 2) else "N_VIDE_2"
        if c in N: return N[c]
        if c in MUR:
            if dessous in MUR or dessous in PORTES: return "N_MUR_DESSUS"
            return "PLAQUE" if c == "q" else "N_MUR_FACE"
        if c == ",":
            return "N_DALLE_1" if variante(x, y, 3) else "N_DALLE_2"
    if theme == "remparts":
        V = {'"': "V_BORNE", "?": "V_BORNE_ON", "[": "V_HERSE", ";": "V_BRECHE", "'": "V_ETENDARD",
             ")": "V_TENTE", "L": "V_LIT_SOIN", "l": "V_LIT_SOIN", "|": "V_SOLDAT",
             "{": "V_CHARRETTE", "v": "V_BAC_FLEURS", "0": "S_ROCHER",
             "9": "S_PLAQUE", "!": "S_PLAQUE_ROCHER"}
        if c == "~": return "R_EAU_1" if variante(x, y, 3) else "R_EAU_2"
        if c in V: return V[c]
        if c == "U": return "V_TOIT_BAS" if dessous in "ZIDO" else "V_TOIT"
        if c in MUR:
            if dessous in MUR or dessous in PORTES:
                return "V_MUR_DESSUS" if (y > 0 and dessus in MUR) else "V_CRENEAU"
            return "PLAQUE" if c == "q" else "V_MUR_FACE"
        if c == ",":
            return "V_PAVE_2" if variante(x, y, 2) else "V_PAVE_1"
    if theme == "sablier":
        A = {'"': "A_SCEAU", "[": "A_SABLIER", "?": "A_SABLIER_ON", ";": "A_COLONNE", "'": "A_RIDEAU",
             "|": "A_FIGE", "A": "A_PALMIER", "a": "A_PALMIER",
             "o": "A_JARRE", "}": "A_OBELISQUE", ")": "A_AUVENT", "0": "S_ROCHER", "9": "S_PLAQUE",
             "!": "S_PLAQUE_ROCHER"}
        if c == "~": return "A_MOUVANT_1" if variante(x, y, 2) else "A_MOUVANT_2"
        if c == "%": return "R_EAU_1" if variante(x, y, 3) else "R_EAU_2"
        if c == ".": return "A_SABLE_1" if variante(x, y, 2) else "A_SABLE_2"
        if c in A: return A[c]
        if c in MUR:
            if dessous in MUR or dessous in PORTES: return "A_MUR_DESSUS"
            return "PLAQUE" if c == "q" else "A_MUR_FACE"
        if c == ",":
            return "A_DALLE_1" if variante(x, y, 3) else "A_DALLE_2"
    if theme == "orages":
        O = {"/": "O_DEFLECT_SL", "\\": "O_DEFLECT_BS", "!": "O_PYLONE", "0": "O_TOUR", "9": "O_TOUR_ON",
             '"': "O_SENTINELLE", ".": "O_BLE"}
        if c == "~": return "O_NUAGES" if variante(x, y, 2) else "O_NUAGES_2"
        if c in O: return O[c]
        if c in MUR:
            if dessous in MUR or dessous in PORTES: return "O_MUR_DESSUS"
            return "PLAQUE" if c == "q" else "O_MUR_FACE"
        if c == ",":
            return "O_SOL_2" if variante(x, y, 2) else "O_SOL_1"
    if theme == "basalte":
        F = {";": "F_LAVE_FIGEE", '"': "F_ROC_FELE", "[": "F_MINERAI", "0": "S_ROCHER", "9": "S_PLAQUE",
             "!": "S_PLAQUE_ROCHER"}
        if c == "~": return "F_LAVE_1" if variante(x, y, 3) else "F_LAVE_2"
        if c == "'": return "F_COULEE_1" if y & 1 else "F_COULEE_2"
        if c in F: return F[c]
        if c == "U": return "F_TOIT_BAS" if dessous in "ZIDO" else "F_TOIT"
        if c in MUR:
            if dessous in MUR or dessous in PORTES: return "F_MUR_DESSUS"
            return "PLAQUE" if c == "q" else "F_MUR_FACE"
        if c == ",":
            return "F_SOL_2" if variante(x, y, 2) else "F_SOL_1"
    if theme == "sources":
        S = {";": "S_EAU_GRISE", '"': "S_SOURCE_TARIE", "?": "S_SOURCE_VIVE", "0": "S_ROCHER",
             "9": "S_PLAQUE", "!": "S_PLAQUE_ROCHER", "[": "S_ROSEAUX", "<": "S_CERF"}
        if c == "~": return "R_EAU_1" if variante(x, y, 3) else "R_EAU_2"
        if c == "'": return "S_CASCADE_1" if y & 1 else "S_CASCADE_2"
        if c in S: return S[c]
        if c == "U": return "S_TOIT_BAS" if dessous in "ZIDO" else "S_TOIT"
        if c in MUR:
            if dessous in MUR or dessous in PORTES: return "S_MUR_DESSUS"
            return "PLAQUE" if c == "q" else "S_MUR_FACE"
        if c == ",":
            return "S_SOL_2" if variante(x, y, 2) else "S_SOL_1"
    if theme == "reflets":
        R = {"/": "R_MIROIR_SL", "\\": "R_MIROIR_BS", "!": "R_PRISME", "0": "R_CIBLE", "9": "R_CIBLE_ON",
             "'": "R_VOILE", '"': "R_OMBRE_PERDUE", "|": "R_REVERBERE", "Z": "R_MAISON", "I": "R_MAISON_FEN"}
        if c == "~": return "R_EAU_1" if variante(x, y, 3) else "R_EAU_2"
        if c in R: return R[c]
        if c == "U": return "R_TOIT_BAS" if dessous in "ZIDO" else "R_TOIT"
        if c in MUR:
            if dessous in MUR or dessous in PORTES: return "R_MUR_DESSUS"
            return {"t": "R_MUR_MIROIR", "y": "R_MUR_MIROIR", "j": "R_MUR_FENETRE", "q": "PLAQUE", "h": "HORLOGE"}.get(c, "R_MUR_FACE")
        if c == ",":
            if y > 0 and (dessus in MUR or dessus in PORTES): return "R_PAVE_OMBRE"
            return "R_PAVE_2" if (x + y) & 1 else "R_PAVE_1"
    if nuit:
        if c == "~": return "C_MARAIS"
        if c in NUIT_C: return NUIT_C[c]
        if c == ",": return "C_SOL_2" if variante(x, y, 2) else "C_SOL_1"
        if c in ".NP": return ["C_HERBE_1", "C_HERBE_2", "C_HERBE_3"][variante(x, y, 3)]
        brume = brume or c in MUR
    if c == "~" and brume:
        if y > 0 and dessus not in "~%_=:":
            return "FALAISE_2" if variante(x, y, 2) else "FALAISE"
        return "NUAGE_2" if variante(x, y, 3) == 0 else "NUAGE_3" if variante(x, y, 5) == 0 else "NUAGE_1"
    if c in BRUME:
        return BRUME[c]
    if c == "U":
        return "TOIT_BAS" if dessous in "ZIDO" else "TOIT"
    if c in "WV":
        gg, hh = case(x - 1, y) == c, case(x, y - 1) == c
        q = ("BD" if gg else "BG") if hh else ("HD" if gg else "HG")
        return ("MOULIN_T_" if c == "V" else "MOULIN_") + q
    if c in FIXES:
        return FIXES[c]
    if c == "k" and brume:
        return "B_TAPIS"
    if c == "k":
        return "M_TAPIS" if manoir else "E_TAPIS" if ecole else "TAPIS"
    if c == "f":
        return "HERBE_FLEURS_2" if variante(x, y, 2) else "HERBE_FLEURS"
    if c == "e":
        return "E_ETAGERE" if ecole else "ETAGERE"
    if c == "F":
        gg, hh = case(x - 1, y) == "F", case(x, y - 1) == "F"
        return ("FONTAINE_BD" if gg else "FONTAINE_BG") if hh else ("FONTAINE_HD" if gg else "FONTAINE_HG")
    if c == "p":
        return "PILIER_HERBE" if case(x - 1, y) in HERBE or case(x + 1, y) in HERBE else "PILIER_SOL"
    if c in MUR:
        face = dessous not in MUR and dessous not in PORTES
        if not face and brume:
            return "B_MUR_DESSUS"
        if face and brume:
            return {"j": "MUR_BOIS_FENETRE", "t": "B_MUR_LANTERNE", "q": "PLAQUE", "h": "HORLOGE"}.get(c, "MUR_BOIS")
        if not face:
            return "M_MUR_DESSUS" if manoir else "E_MUR_DESSUS" if ecole else "MUR_DESSUS"
        if c == "i": return "CHEMINEE"
        if c == "y": return "MIROIR"
        if c == "Q": return "TABLEAU_PEINT"
        if manoir:
            return {"t": "M_MUR_APPLIQUE", "j": "M_MUR_FENETRE", "q": "PLAQUE",
                    "h": "HORLOGE"}.get(c, "M_MUR_FACE")
        if c == "t": return "E_MUR_APPLIQUE" if ecole else "MUR_TORCHE"
        if c == "q": return "PLAQUE"
        if c == "h": return "HORLOGE"
        if c == "j": return "E_MUR_FENETRE" if ecole else "MUR_FENETRE"
        if c == "J": return "E_MUR_TABLEAU"
        if ecole: return "E_MUR_FACE"
        return "MUR_FACE_2" if variante(x, y, 4) == 0 else "MUR_FACE"
    ombre = y > 0 and (dessus in MUR or dessus in PORTES)
    if c == "m":
        return "PARQUET_OMBRE" if ombre else "PARQUET_2" if variante(x, y, 2) else "PARQUET_1"
    if c == "M":
        return "MARBRE_OMBRE" if ombre else "MARBRE_2" if (x + y) & 1 else "MARBRE_1"
    if c in SOL:
        if brume and c == ",":
            return "B_SOL_2" if variante(x, y, 2) else "B_SOL_1"
        if ecole or manoir:
            return "E_DALLE_OMBRE" if ombre else "E_DALLE_2" if variante(x, y, 2) else "E_DALLE_1"
        if dessus == "t": return "SOL_LUMIERE"
        if ombre: return "SOL_OMBRE"
        h, b = dessus in HERBEUX, dessous in HERBEUX
        gg, d = case(x - 1, y) in HERBEUX, case(x + 1, y) in HERBEUX
        n = h + b + gg + d
        if n == 1:
            return "SOL_BORD_H" if h else "SOL_BORD_B" if b else "SOL_BORD_G" if gg else "SOL_BORD_D"
        if n == 2:
            if h and gg: return "SOL_COIN_HG"
            if h and d: return "SOL_COIN_HD"
            if b and gg: return "SOL_COIN_BG"
            if b and d: return "SOL_COIN_BD"
        return ["SOL_1", "SOL_1", "SOL_2", "SOL_3", "SOL_2", "SOL_FISSURE"][variante(x, y, 6)]
    if ombre:
        return "HERBE_OMBRE"
    return ["HERBE_1", "HERBE_2", "HERBE_3", "HERBE_4"][variante(x, y, 4)]


def lire(chemin):
    txt = open(chemin, encoding="utf-8").read()
    tete, grille = txt.split("== grille\n")
    g = [l for l in grille.split("\n") if l]
    info = {"nom": os.path.basename(chemin)[:-4], "grille": g, "theme": None, "pieces": [],
            "cachettes": [], "sorties": [], "lieu": "", "titre": ""}
    for l in tete.split("\n"):
        if (l.startswith("# Maison d'Angel —") or l.startswith("# Monde ") or l.startswith("# Chapitre 2") or l.startswith("# Chapitre 3") or l.startswith("# Chapitre 4")) and not info["titre"]:
            t = l[2:].replace("Maison d'Angel — ", "")
            t = re.sub(r"^(?:Monde \d+|Château de Nox|Chapitre [234]) — [^:]+: ", "", t)
            if mn := re.match(r"^(\d+)\. ", t):
                info["num"] = int(mn[1])
            info["titre"] = re.sub(r"^\d+\. ", "", t.split(" : ")[0] if "Maison" in l else t)
        if m := re.match(r"# piece: (.+?) ; (\d+) ; (\d+)", l):
            info["pieces"].append((m[1], int(m[2]), int(m[3])))
        if m := re.match(r"# cachette: (\d+) ; (\d+) ; (\d+) ; (.+)", l):
            info["cachettes"].append((int(m[1]), int(m[2]), int(m[3]), m[4]))
        if m := re.match(r"theme (\w+)", l):
            info["theme"] = m[1]
        if m := re.match(r"(?:si(?:_pas)? \w+ )*(portail|moulin|brasero|ombre|prisme|cible|source|roc|provoc|egide|sceau) (\w+) (\d+) (\d+)", l):
            info.setdefault("objets", []).append((m[1], m[2], int(m[3]), int(m[4])))
        if m := re.match(r"(?:si(?:_pas)? \w+ )*(?:ennemi|rencontre) (\d+) (\d+)", l):
            info.setdefault("objets", []).append(("ennemi", "", int(m[1]), int(m[2])))
        if (m := re.match(r"(?:si \w+ )?sortie (\d+) (\d+) (\w+)", l)) and m[3] != "demo":
            info["sorties"].append((int(m[1]), int(m[2]), m[3]))
        if l.startswith("lieu: "):
            info["lieu"] = l[6:]
    return info


def rendre(info):
    g = info["grille"]
    w, h = len(g[0]), len(g)
    im = Image.new("RGB", (w * T, h * T))
    for y in range(h):
        for x in range(w):
            im.paste(tuile(bloc_a(g, info["theme"], x, y)), (x * T, y * T))
    return im


def texte_contour(d, xy, s, police, coul=(255, 255, 255), contour=(20, 10, 30), centre=True):
    if centre:
        bb = d.textbbox((0, 0), s, font=police)
        tw = bb[2] - bb[0]
        x = min(max(xy[0] - tw // 2, 4), d.im.size[0] - tw - 4)
        xy = (x, xy[1] - (bb[3] - bb[1]) // 2)
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            if dx or dy:
                d.text((xy[0] + dx, xy[1] + dy), s, font=police, fill=contour)
    d.text(xy, s, font=police, fill=coul)


def main():
    prefixe, sortie = sys.argv[1], sys.argv[2]
    ordre = ["lisiere", "lueurval", "sous_bois", "marais", "maison_doyen", "forge", "herboristerie", "clairiere_lune", "ruines", "grotte_lucioles", "lac", "arbre_racines", "arbre_coeur", "arbre_branches", "arbre_cime",
             "quai", "village", "ilots", "falaises", "temple", "temple_courants", "temple_passerelles",
             "temple_sommet", "auberge", "maison_pecheur", "phare", "jardins", "grotte", "recif", "nid", "domaine", "hall", "aile_ouest", "aile_est", "bureau", "serre", "etage", "grenier", "cave",
             "bibliotheque", "salle_bal", "service", "remise", "labyrinthe", "observatoire",
             "salle_armes", "terrasse", "entrainement",
             "esplanade", "grand_place", "lanternes", "canaux", "atelier", "maison_lison", "bibliotheque",
             "auberge", "jardins", "galerie", "palais_hall", "palais_doubles",
             "palais_ombres", "palais_coupole"]
    cartes = {}
    for f in sorted(glob.glob(os.path.join(RACINE, "cartes", prefixe + "_*.txt"))):
        i = lire(f)
        cartes[i["nom"][len(prefixe) + 1:]] = i
    if prefixe in ("remparts", "sablier", "chateau", "labo1", "labo2", "labo3", "labo4", "labo5", "dim1", "dim2", "dim3", "dim4", "dim5", "abysses", "glacebrume", "rouages", "lucioles", "jungle", "canyons", "geole", "moisson", "masques", "livres", "mine", "bambou", "echo", "ronce", "lame", "astre", "forge", "loi", "ame", "omb", "sng", "jad", "mtl", "tsl", "gtr", "fet", "pqt", "thc", "bla", "riv", "epi"):
        ordre = sorted(cartes, key=lambda k: cartes[k].get("num", 99))
    if prefixe == "orages":
        ordre = ["cercle", "haut_tonnerre", "guetteurs", "atelier", "auberge", "champs", "canyon", "mesa",
                 "puits", "paratonnerres", "route", "tour_bobines", "tour_sentinelles", "tour_engrenages",
                 "tour_sommet"]
    if prefixe == "basalte":
        ordre = ["col", "hautefonte", "halle", "forge_tobias", "auberge", "mines", "ponts", "fumerolles",
                 "lac_lave", "belvedere", "bouche", "forge_soufflets", "forge_moules", "forge_enclumes", "forge_coeur"]
    if prefixe == "sources":
        ordre = ["cercle", "clairefont", "infirmerie", "maison_ondine", "auberge", "riviere", "pres", "lac",
                 "grotte", "bois", "gorges", "temple_bassins", "temple_vasiere", "temple_ecluses",
                 "temple_source_mere"]
    if prefixe == "reflets":
        ordre = ["esplanade", "grand_place", "lanternes", "canaux", "atelier", "maison_lison", "bibliotheque",
                 "auberge", "jardins", "lac", "galerie", "palais_hall", "palais_doubles", "palais_ombres",
                 "palais_coupole"]
    ordre = list(dict.fromkeys(ordre))
    ordre = [o for o in ordre if o in cartes] + [k for k in cartes if k not in ordre]
    titres = {k: "%d. %s" % (n + 1, cartes[k]["titre"]) for n, k in enumerate(ordre)}
    numero = {prefixe + "_" + k: n + 1 for n, k in enumerate(ordre)}

    p_piece = ImageFont.truetype(POLICE_G, 15)
    p_titre = ImageFont.truetype(POLICE_G, 22)
    p_petit = ImageFont.truetype(POLICE, 13)
    p_grand = ImageFont.truetype(POLICE_G, 34)

    vignettes = []
    toutes_cachettes = []
    for k in ordre:
        info = cartes[k]
        im = rendre(info)
        d = ImageDraw.Draw(im)
        # sorties : flèche + numéro de la carte d'arrivée
        vues = set()
        for (x, y, dest) in info["sorties"]:
            if dest in vues:
                continue
            vues.add(dest)
            d.rectangle((x * T, y * T, x * T + T - 1, y * T + T - 1), outline=(80, 255, 120), width=2)
            texte_contour(d, (x * T + 8, y * T + 8), "→%d" % numero.get(dest, 0), p_petit,
                          coul=(140, 255, 160))
        # laboratoire
        for y, l in enumerate(info["grille"]):
            for x, c in enumerate(l):
                if c == "H":
                    d.rectangle((x * T - 2, y * T - 2, x * T + T + 1, y * T + T + 1),
                                outline=(255, 60, 60), width=3)
                    texte_contour(d, (x * T + 8 - 40, y * T + 28), "LABORATOIRE", p_piece,
                                  coul=(255, 120, 120))
                    texte_contour(d, (x * T + 8 - 40, y * T + 44), "(scellé, plus tard)", p_petit,
                                  coul=(255, 170, 170))
        for (genre, ident, x, y) in info.get("objets", []):
            cx, cy = x * T + 8, y * T + 8
            if genre == "portail":
                d.rectangle((x * T, y * T, x * T + T - 1, y * T + T - 1), outline=(120, 230, 255), width=2)
                texte_contour(d, (cx, cy - 16), ident.upper(), p_petit, coul=(160, 240, 255))
            elif genre == "brasero":
                texte_contour(d, (cx, cy - 18), "ronces" if ident.startswith("ronces") else "brasero",
                              p_petit, coul=(255, 200, 120))
            elif genre == "ombre":
                texte_contour(d, (cx, cy - 18), "Noam" if ident.startswith("voile") else "ombre perdue",
                              p_petit, coul=(170, 190, 255))
            elif genre == "egide":
                texte_contour(d, (cx, cy - 18), "Elior", p_petit, coul=(150, 240, 170))
            elif genre == "sceau":
                texte_contour(d, (cx, cy - 18), "Angel", p_petit, coul=(255, 170, 120))
            elif genre == "provoc":
                texte_contour(d, (cx, cy - 18), "Provocation", p_petit, coul=(170, 200, 255))
            elif genre == "roc":
                texte_contour(d, (cx, cy - 18), "Soren", p_petit, coul=(255, 170, 90))
            elif genre == "source":
                texte_contour(d, (cx, cy - 18), "Élina", p_petit, coul=(140, 255, 170))
            elif genre in ("prisme", "cible"):
                d.rectangle((x * T, y * T, x * T + T - 1, y * T + T - 1), outline=(255, 230, 120), width=2)
            elif genre == "moulin":
                texte_contour(d, (cx + 8, cy - 26), "moulin", p_petit, coul=(255, 240, 200))
            else:
                d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), outline=(255, 80, 80), width=3)
                texte_contour(d, (cx, cy + 16), "combat", p_petit, coul=(255, 150, 150))
        for (nom, x, y) in info["pieces"]:
            if "laboratoire" in nom.lower():
                continue
            texte_contour(d, (x * T + 8, y * T + 8), nom, p_piece, coul=(255, 236, 160))
        for (n, x, y, desc) in info["cachettes"]:
            cx, cy = x * T + 8, y * T + 8
            d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=(240, 70, 170), outline=(255, 255, 255), width=2)
            texte_contour(d, (cx, cy - 1), str(n), p_piece, contour=(120, 0, 70))
            toutes_cachettes.append((n, cartes[k]["titre"], desc))
        vignettes.append((titres[k], im))

    marge, entre, bandeau = 30, 26, 34
    col_w = [max(vignettes[i][1].width for i in range(c, len(vignettes), 3)) for c in range(3)]
    lignes = [vignettes[i:i + 3] for i in range(0, len(vignettes), 3)]
    lig_h = [max(v[1].height for v in l) for l in lignes]
    legende_h = 70 + 22 * ((len(toutes_cachettes) + 1) // 2 + 6)
    W = marge * 2 + sum(col_w) + entre * 2
    H = 90 + sum(lig_h) + len(lignes) * (bandeau + entre) + legende_h
    plan = Image.new("RGB", (W, H), (26, 20, 36))
    d = ImageDraw.Draw(plan)
    titre_plan = {"manoir": "Maison d'Angel", "brumevent": "Monde 1 — Archipel de Brumevent",
                  "cendrelune": "Monde 2 — Forêt de Cendrelune",
                  "reflets": "Monde 3 — Cité des Reflets",
                  "sources": "Monde 4 — Vallée des Sources",
                  "basalte": "Monde 5 — Forges de Basalte",
                  "orages": "Monde 6 — Plateau des Orages",
                  "remparts": "Monde 7 — Bastion des Remparts",
                  "sablier": "Monde 8 — Ruines du Sablier",
                  "chateau": "Le château de Nox (70 cartes)",
                  "labo1": "Chapitre 2 — Laboratoire 1 : sous la maison d'Angel",
                  "labo2": "Chapitre 2 — Laboratoire 2 : sous le Lac-Miroir",
                  "labo3": "Chapitre 2 — Laboratoire 3 : sous la Bouche du volcan",
                  "labo4": "Chapitre 2 — Laboratoire 4 : sous le Champ des Paratonnerres",
                  "labo5": "Chapitre 2 — Laboratoire 5 : sous la Place des Cadrans",
                  "dim1": "Chapitre 2 — Dimension 1 : l'Archipel Suspendu (30 cartes)",
                  "dim2": "Chapitre 2 — Dimension 2 : la Forêt de Verre (30 cartes)",
                  "dim3": "Chapitre 2 — Dimension 3 : le Désert des Étoiles (30 cartes)",
                  "dim4": "Chapitre 2 — Dimension 4 : le Pays Géant (30 cartes)",
                  "dim5": "Chapitre 2 — Dimension 5 : le Seuil Blanc (30 cartes)",
                  "abysses": "Chapitre 3 — Monde 1 : les Abysses de Corail (30 cartes)",
                  "glacebrume": "Chapitre 3 — Monde 2 : Glacebrume (30 cartes)",
                  "rouages": "Chapitre 3 — Monde 3 : Rouages (30 cartes)",
                  "lucioles": "Chapitre 3 — Monde 4 : le Marais des Lucioles (30 cartes)",
                  "jungle": "Chapitre 3 — Monde 5 : la Jungle des Titans (30 cartes)",
                  "canyons": "Chapitre 3 — Monde 6 : les Canyons Rouges (30 cartes)",
                  "geole": "Chapitre 3 — la Geôle d'Obsidienne (70 cartes)",
                  "moisson": "Chapitre 4 — Monde 1 : les Moissons d'Or (30 cartes)",
                  "masques": "Chapitre 4 — Monde 2 : la Cité des Masques (30 cartes)",
                  "livres": "Chapitre 4 — Monde 3 : la Grande Bibliothèque (30 cartes)",
                  "mine": "Chapitre 4 — Monde 4 : Profonde-Veine (30 cartes)",
                  "bambou": "Chapitre 4 — Monde 5 : les Monts des Bambous (30 cartes)",
                  "echo": "Chapitre 4 — Monde 6 : le Vallon des Échos (30 cartes)",
                  "ronce": "Chapitre 4 — Monde 7 : le Royaume des Ronces (30 cartes)",
                  "lame": "Chapitre 4 — Monde 8 : le Champ des Lames (30 cartes)",
                  "astre": "Chapitre 4 — La Forge des Étoiles, première moitié : la montée (35 cartes)",
                  "forge": "Chapitre 4 — La Forge des Étoiles, deuxième moitié (35 cartes)",
                  "loi": "Chapitre 5 — Monde 1 : la Cité des Balances (30 cartes)",
                  "ame": "Chapitre 5 — Monde 2 : la Prison des âmes (30 cartes)",
                  "omb": "Chapitre 5 — Monde 3 : le Quartier des Ombres volées (30 cartes)",
                  "sng": "Chapitre 5 — Monde 4 : la Maison des Songes (30 cartes)",
                  "epi": "Chapitre 6 — Épilogue : la maison d'Angel (16 cartes)",
                  "riv": "Chapitre 6 — Monde 5 : le Rivage (60 cartes)",
                  "bla": "Chapitre 6 — Monde 4 : la Forêt Blanche (30 cartes)",
                  "thc": "Chapitre 6 — Monde 3 : le Théâtre du Ciel (30 cartes)",
                  "pqt": "Chapitre 6 — Monde 2 : le Paquebot des Nuages (30 cartes)",
                  "fet": "Chapitre 6 — Monde 1 : le Pays des Mille Fêtes (30 cartes)",
                  "gtr": "Chapitre 5 — Le Grand Tribunal (70 cartes)",
                  "tsl": "Chapitre 5 — Monde 7 : les Terres sans Loi (30 cartes)",
                  "mtl": "Chapitre 5 — Monde 6 : la Montagne des Lampes (30 cartes)",
                  "jad": "Chapitre 5 — Monde 5 : l'École de Magie, aujourd'hui et autrefois (60 cartes)"}.get(prefixe, prefixe)
    titre_long = titre_plan + " — cartographie (PROPOSITION à valider)"
    taille = getattr(p_grand, "size", 0)
    while taille > 18 and d.textlength(titre_long, font=p_grand) > W - 60:      # v0.41 : le titre tient en largeur
        taille -= 2
        p_grand = p_grand.font_variant(size=taille)
    texte_contour(d, (W // 2, 40), titre_long, p_grand,
                  coul=(255, 220, 140))
    y = 90
    for li, l in enumerate(lignes):
        x = marge
        for ci, (titre, im) in enumerate(l):
            d.text((x, y), titre, font=p_titre, fill=(230, 210, 255))
            plan.paste(im, (x, y + bandeau))
            d.rectangle((x - 2, y + bandeau - 2, x + im.width + 1, y + bandeau + im.height + 1),
                        outline=(120, 90, 160), width=2)
            x += col_w[ci] + entre
        y += bandeau + lig_h[li] + entre
    # légende
    d.text((marge, y), "Légende", font=p_titre, fill=(230, 210, 255))
    y += 34
    d.rectangle((marge, y + 2, marge + 14, y + 16), outline=(80, 255, 120), width=2)
    d.text((marge + 24, y), "→N : sortie vers la carte numéro N", font=p_petit, fill=(220, 220, 230))
    y += 22
    if prefixe == "brumevent":
        for (coul, txt) in (((120, 230, 255), "P1, P2, P3 : pierres de passage — Kaël relie les deux pierres de même nom (tracé au stylet)"),
                            ((255, 240, 200), "Moulins : souffler dans le micro ou frotter avec le stylet ; chaque moulin abaisse un pont"),
                            ((255, 80, 80), "Combat : groupes d'ennemis ; donjon du temple (cartes 5 à 8) : Sentinelle de brume puis Gardien d'ombre")):
            d.rectangle((marge, y + 2, marge + 14, y + 16), outline=coul, width=2)
            d.text((marge + 24, y), txt, font=p_petit, fill=(220, 220, 230))
            y += 22
    if prefixe == "cendrelune":
        for (coul, txt) in (((255, 240, 200), "Braseros et ronces : Léo les allume (maintenir le stylet, lâcher dans le vert) ; un brasero dissipe la brume noire"),
                            ((255, 80, 80), "Combat : groupes d'ennemis ; donjon de l'Arbre-Cendre (Racines, Cœur, Cime) : Gardien d'écorce puis Dévoreuse de lumière")):
            d.rectangle((marge, y + 2, marge + 14, y + 16), outline=coul, width=2)
            d.text((marge + 24, y), txt, font=p_petit, fill=(220, 220, 230))
            y += 22
    if prefixe == "remparts":
        for (coul, txt) in (((150, 240, 170), "Bornes d'égide : Elior les relève (placer le bouclier sous le trait d'ombre) ; 6 bornes"),
                            ((170, 200, 255), "Soldats d'ombre : Seth les provoque ; éboulis : Soren ; feux de guet : Léo ; portails : Kaël"),
                            ((255, 80, 80), "Combat : groupes d'ennemis ; la Citadelle (cartes 27 à 32) : le Bélier noir puis le Briseur d'égides")):
            d.rectangle((marge, y + 2, marge + 14, y + 16), outline=coul, width=2)
            d.text((marge + 24, y), txt, font=p_petit, fill=(220, 220, 230))
            y += 22
    if prefixe == "sablier":
        for (coul, txt) in (((255, 170, 120), "Sceaux du temps : Angel les brise (magie rouge ou orange selon l'anneau)"),
                            ((255, 220, 110), "Grands sabliers : les remettre en marche réveille un quartier figé"),
                            ((255, 80, 80), "Combat : groupes d'ennemis ; le Palais du Sablier (cartes 27 à 32) : le Colosse des Heures puis l'Horloge noire")):
            d.rectangle((marge, y + 2, marge + 14, y + 16), outline=coul, width=2)
            d.text((marge + 24, y), txt, font=p_petit, fill=(220, 220, 230))
            y += 22
    if prefixe == "orages":
        for (coul, txt) in (((170, 200, 255), "Sentinelles d'orage : Seth les provoque (esquiver les éclairs en changeant de couloir)"),
                            ((255, 230, 120), "Pylônes et tours : faire pivoter les déflecteurs de cuivre ( / et \\ ) pour guider l'arc jusqu'à la tour"),
                            ((255, 80, 80), "Combat : groupes d'ennemis ; la Tour des Pluies (cartes 12 à 15) : le Colosse de cuivre puis l'Œil de l'Orage")):
            d.rectangle((marge, y + 2, marge + 14, y + 16), outline=coul, width=2)
            d.text((marge + 24, y), txt, font=p_petit, fill=(220, 220, 230))
            y += 22
    if prefixe == "basalte":
        for (coul, txt) in (((255, 170, 90), "Rocs fêlés : Soren les brise (frapper, écran ou A, quand le marteau passe sur la fissure)"),
                            ((255, 120, 40), "Foyers : Léo les rallume ; portails : Kaël ; rochers et plaques dorées : à pousser"),
                            ((255, 80, 80), "Combat : groupes d'ennemis ; la Grande Forge (cartes 12 à 15) : le Golem fêlé puis le Givrenoir")):
            d.rectangle((marge, y + 2, marge + 14, y + 16), outline=coul, width=2)
            d.text((marge + 24, y), txt, font=p_petit, fill=(220, 220, 230))
            y += 22
    if prefixe == "sources":
        for (coul, txt) in (((140, 255, 170), "Sources taries : Élina les soigne (toucher l'écran, ou A, quand l'anneau passe sur le cercle vert)"),
                            ((230, 200, 90), "Rochers et plaques dorées : pousser les rochers (en marchant, ou avec « Agir ») sur toutes les plaques"),
                            ((255, 80, 80), "Combat : groupes d'ennemis ; Temple de la Cascade (cartes 12 à 15) : la Vasière puis le Buveur de sources")):
            d.rectangle((marge, y + 2, marge + 14, y + 16), outline=coul, width=2)
            d.text((marge + 24, y), txt, font=p_petit, fill=(220, 220, 230))
            y += 22
    if prefixe == "reflets":
        for (coul, txt) in (((170, 190, 255), "Voiles d'ombre et ombres perdues : Noam les apaise (garder le stylet sur l'ombre, ou la rejoindre avec la croix)"),
                            ((255, 230, 120), "Prisme et œil de cristal : faire pivoter les miroirs ( / et \\ ) pour guider le rayon jusqu'à l'œil"),
                            ((255, 80, 80), "Combat : groupes d'ennemis ; Palais des Glaces (cartes 12 à 15) : le Double puis la Psyché noire")):
            d.rectangle((marge, y + 2, marge + 14, y + 16), outline=coul, width=2)
            d.text((marge + 24, y), txt, font=p_petit, fill=(220, 220, 230))
            y += 22
    if prefixe != "manoir":
        plan.save(os.path.join(RACINE, sortie))
        print("cartographie : %s (%d x %d)" % (sortie, W, H))
        return
    d.rectangle((marge, y + 2, marge + 14, y + 16), outline=(255, 60, 60), width=3)
    d.text((marge + 24, y), "Porte scellée du laboratoire (accessible plus tard dans l'histoire)",
           font=p_petit, fill=(220, 220, 230))
    y += 22
    d.ellipse((marge, y + 1, marge + 16, y + 17), fill=(240, 70, 170))
    d.text((marge + 24, y), "Cachettes : au début de chaque session, Angel se cache dans l'une d'elles, "
           "tirée au hasard. Une phrase d'indice s'affiche dans le lieu où il se trouve.", font=p_petit,
           fill=(220, 220, 230))
    y += 24
    moitie = (len(toutes_cachettes) + 1) // 2
    for i, (n, lieu, desc) in enumerate(sorted(toutes_cachettes)):
        cx = marge + 24 + (W // 2 - marge) * (i >= moitie)
        d.text((cx, y + 22 * (i % moitie)), "%d — %s : %s" % (n, lieu, desc), font=p_petit,
               fill=(255, 200, 230))
    y += 22 * moitie
    plan.save(os.path.join(RACINE, sortie))
    print("cartographie : %s (%d x %d)" % (sortie, W, H))


if __name__ == "__main__":
    main()

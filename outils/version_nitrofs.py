#!/usr/bin/env python3
"""v0.38 : écrit nitrofs/version.txt avec la version du jeu (source/jeu.h).

Quand le lanceur ne donne pas le chemin du jeu (argv), le jeu cherche lui-même son fichier .nds
sur la carte SD ; il vérifie avec ce fichier qu'il a bien ouvert la même version que celle qui
tourne, et pas une ancienne version restée sur la carte.
"""
import os
import re

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
v = re.search(r'#define VERSION_JEU "([^"]*)"', open(os.path.join(RACINE, "source", "jeu.h"), encoding="utf-8").read()).group(1)
chemin = os.path.join(RACINE, "nitrofs", "version.txt")
os.makedirs(os.path.dirname(chemin), exist_ok=True)
if not os.path.exists(chemin) or open(chemin, encoding="utf-8").read() != v:
    open(chemin, "w", encoding="utf-8").write(v)

# v0.42 : le total des coffres et passages secrets, compté ici (le menu relisait toutes les cartes : 10 s)
import glob, re
coffres = passages = 0
for f in sorted(glob.glob(os.path.join(RACINE, "cartes", "*.txt"))):
    t = open(f, encoding="utf-8").read()
    if "== grille" not in t or os.path.basename(f).startswith("demo"): continue
    tete, g = t.split("== grille", 1)
    coffres += len(re.findall(r"^(?:si\S* \S+ )*coffre ", tete, re.M)); passages += g.count("w")
t = "// Généré par outils/version_nitrofs.py\n#pragma once\n#define TOTAL_COFFRES %d\n#define TOTAL_PASSAGES %d\n" % (coffres, passages)
h = os.path.join(RACINE, "source", "gen", "totaux.h")
if not os.path.exists(h) or open(h, encoding="utf-8").read() != t:
    open(h, "w", encoding="utf-8").write(t)

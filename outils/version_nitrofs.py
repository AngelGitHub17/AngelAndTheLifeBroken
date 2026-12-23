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

# v0.53 : l'index des scènes et des événements, préparé ici (au démarrage, le jeu relisait tous les textes : 13 s)
import struct


def hache(b):
    n = 2166136261
    for c in b: n = ((n ^ c) * 16777619) & 0xffffffff
    return n


def blocs(chemin):
    """Les blocs « == nom » d'un texte, comme texte_bloc (source/histoire.c) : (nom, début, taille)."""
    b = open(chemin, "rb").read(); d = []; p = 0
    for l in b.splitlines(keepends=True):
        if l.startswith(b"=="): d.append((l[2:].lstrip(b" ").rstrip(b" \t\r\n"), p))
        p += len(l)
    return [(n, a, (d[i + 1][1] if i + 1 < len(d) else len(b)) - a) for i, (n, a) in enumerate(d)]


noms = re.findall(r'\{ "([^"]+)"', open(os.path.join(RACINE, "source", "gen", "textes.c"), encoding="utf-8").read().split("textes_cartes[]")[0])
S = b"".join(struct.pack("<IIHBB", hache(n), a, t, f, 0) for f, nom in enumerate(noms) for n, a, t in blocs(os.path.join(RACINE, "histoire", nom + ".txt")))
E = b"".join(struct.pack("<III", hache(n), a, t) for n, a, t in blocs(os.path.join(RACINE, "cartes", "evenements.txt")))
t = struct.pack("<II", len(S) // 12, len(E) // 12) + S + E
x = os.path.join(RACINE, "nitrofs", "index.bin")
if not os.path.exists(x) or open(x, "rb").read() != t: open(x, "wb").write(t)

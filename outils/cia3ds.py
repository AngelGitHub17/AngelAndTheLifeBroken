#!/usr/bin/env python3
"""Version 3DS : la bannière du menu HOME, puis le paquet à publier. Il faut bannertool et makerom dans le PATH, et le jeu déjà compilé (make -C 3ds).

  python3 outils/cia3ds.py base   le jeu complet  : AngelAndTheLifeBroken-X.YY.cia, et base-X.YY.json à garder dans le dépôt
  python3 outils/cia3ds.py maj    une mise à jour : AngelAndTheLifeBroken-X.YY-maj.cia, avec seulement ce qui a changé depuis la dernière base

Le numéro vient de source/jeu.h. Les paquets sont faits par outils/paquet3ds.py, l'outil commun aux jeux de NounoursStore."""
import os
import re
import subprocess
import sys

from PIL import Image

import banniere_animee
import verifie_banniere

if len(sys.argv) != 2 or sys.argv[1] not in ("base", "maj"): sys.exit(__doc__)
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = R + "/3ds/"; B = D + "build/"
Image.new("RGBA", (256, 128)).save(B + "vide.png"); banniere_animee.cgfx()
f = open(B + "banniere.cgfx", "rb").read()             # une bannière animée mal faite plante le menu HOME (v0.73) : on la refuse
if b"CANM" in f and (fautes := verifie_banniere.verifie(f)): sys.exit("Bannière refusée : " + " ; ".join(fautes))
subprocess.check_call(["bannertool", "makebanner", "-ci", B + "banniere.cgfx", "-a", D + "banniere.wav", "-o", B + "banniere.bnr"])
version = re.search(r'"Version (\d+\.\d+(?:\.\d)?)"', open(R + "/source/jeu.h", encoding="utf-8").read())[1]
subprocess.check_call([sys.executable, R + "/outils/paquet3ds.py", sys.argv[1], version, R + "/paquet.json"])

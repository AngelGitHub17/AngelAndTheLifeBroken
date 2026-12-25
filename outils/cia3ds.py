#!/usr/bin/env python3
"""Version 3DS : la bannière du menu HOME, puis les .cia. Il faut bannertool et makerom dans le PATH, et le jeu déjà compilé (make -C 3ds).

  AngelAndTheLifeBroken.cia      le jeu complet
  AngelAndTheLifeBroken-maj.cia  la mise à jour légère : sans les musiques de référence (outils/musiques_base.txt), que le jeu garde
                                 sur la carte SD. À publier dans la même release ; le jeu choisit tout seul le bon fichier.
« base » réécrit la liste de référence : à ne faire que si toutes les musiques changent.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys

from PIL import Image

import banniere3ds

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = R + "/3ds/"; B = D + "build/"; LISTE = R + "/outils/musiques_base.txt"
musiques = {f: hashlib.sha256(open(D + "romfs/musique/" + f, "rb").read()).hexdigest() for f in sorted(os.listdir(D + "romfs/musique"))}
if "base" in sys.argv or not os.path.exists(LISTE): open(LISTE, "w").write("".join("%s %s\n" % x for x in musiques.items()))
base = dict(x.split() for x in open(LISTE))

Image.new("RGBA", (256, 128)).save(B + "vide.png"); banniere3ds.cgfx()
subprocess.check_call(["bannertool", "makebanner", "-ci", B + "banniere.cgfx", "-a", D + "banniere.wav", "-o", B + "banniere.bnr"])
shutil.rmtree(D + "romfs_maj", ignore_errors=True)                       # les mêmes fichiers (liens), sans les musiques inchangées
shutil.copytree(D + "romfs", D + "romfs_maj", copy_function=os.link, ignore=lambda d, n: [f for f in n if d.endswith("musique") and base.get(f) == musiques.get(f)])
V = re.search(r'"Version (\d+)\.(\d+)"', open(R + "/source/jeu.h", encoding="utf-8").read()); version = (int(V[1]) * 100 + int(V[2])) * 16      # toujours croissant : la console compare ce nombre
for nom, romfs in (("AngelAndTheLifeBroken.cia", "romfs"), ("AngelAndTheLifeBroken-maj.cia", "romfs_maj")):
    subprocess.check_call(["makerom", "-f", "cia", "-target", "t", "-exefslogo", "-o", nom, "-elf", "build/AngelAndTheLifeBroken.elf", "-rsf", "jeu.rsf", "-DROMFS=" + romfs,
                           "-icon", "AngelAndTheLifeBroken.smdh", "-banner", "build/banniere.bnr", "-ver", str(version)], cwd=D)
    print("%s : %d Mo, version %d" % (nom, os.path.getsize(D + nom) >> 20, version))

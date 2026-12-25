#!/usr/bin/env python3
"""Version 3DS : prépare 3ds/romfs (les mêmes fichiers que sur DS, plus les tuiles en volume, les cinématiques en grand et les bruitages)."""
import os
import re
import shutil
import struct
import subprocess
import sys
import wave

import numpy as np
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = R + "/3ds/romfs"; os.makedirs(D, exist_ok=True)
subprocess.check_call([sys.executable, R + "/outils/tuiles3d.py"]); subprocess.check_call([sys.executable, "-W", "ignore", R + "/outils/cine3ds.py"])
for d in ("cartes", "histoire", "musique"):
    os.makedirs(D + "/" + d, exist_ok=True); vus = set(os.listdir(R + "/nitrofs/" + d))
    for f in set(os.listdir(D + "/" + d)) - vus: os.remove(D + "/" + d + "/" + f)
    for f in vus:
        a, b = R + "/nitrofs/%s/%s" % (d, f), D + "/%s/%s" % (d, f)
        if not os.path.exists(b) or os.path.getsize(a) != os.path.getsize(b) or os.path.getmtime(a) > os.path.getmtime(b): shutil.copy2(a, b)
for f in ("index.bin", "portraits.bin", "verification.bin", "version.txt"): shutil.copy2(R + "/nitrofs/" + f, D + "/" + f)
ids = sorted((int(n), x.lower()) for x, n in re.findall(r"#define SFX_(\w+)\s+(\d+)", open(R + "/3ds/include/soundbank.h").read())); T, E = [], []; deb = 0
for _n, nom in ids:
    w = wave.open(R + "/sons/%s.wav" % nom); b = w.readframes(w.getnframes())
    a = ((np.frombuffer(b, np.uint8).astype(np.int16) - 128) * 256).astype("<i2") if w.getsampwidth() == 1 else np.frombuffer(b, "<i2")
    T.append(struct.pack("<3I", deb, len(a), w.getframerate())); E.append(a.tobytes()); deb += len(a)
open(D + "/effets.bin", "wb").write(struct.pack("<I", len(T)) + b"".join(T) + b"".join(E))
# les mises à jour : la liste des musiques (nom, taille) et les autorités qui signent les sites de GitHub
open(D + "/musiques.txt", "w").write("".join("%s %d\n" % (f, os.path.getsize(D + "/musique/" + f)) for f in sorted(os.listdir(D + "/musique"))))
shutil.copy2(R + "/3ds/certificats.pem", D + "/certificats.pem")
im = Image.open(R + "/graphismes/logo_icone.png").convert("RGBA"); f = Image.new("RGBA", im.size, (24, 18, 46, 255)); f.alpha_composite(im); f.convert("RGB").resize((48, 48), Image.LANCZOS).save(R + "/3ds/icone.png")
print("romfs 3DS :", sum(os.path.getsize(os.path.join(a, x)) for a, _b, c in os.walk(D) for x in c) >> 20, "Mo,", len(T), "bruitages")

#!/usr/bin/env python3
"""Version 3DS : les cinématiques en 400 x 240, refaites à partir des dessins (outils/cinematiques.py), pas agrandies.

Les images larges (320 x 192) remplissent l'écran. Les autres (256 x 192) sont montrées entières, et leurs bords se prolongent dans un flou.
Écrit 3ds/romfs/cine3ds/NOM.565 (RGB565, déjà rangé par blocs de 8 x 8 pour la carte graphique).
"""
import hashlib
import multiprocessing as mp
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + "/outils"); os.chdir(R)
import cinematiques as K  # noqa: E402

S = R + "/3ds/romfs/cine3ds/"
M = [0] * 64
for y in range(8):
    for x in range(8): M[sum(((x >> b & 1) << (2 * b)) | ((y >> b & 1) << (2 * b + 1)) for b in range(3))] = y * 8 + x
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47


def faire(i):
    nom, f, _l = K.CINEMATIQUES[i]; sc, _p = f(); im = sc.t.img.convert("RGB"); w, h = im.size
    if w / h > 1.5: o = im.resize((400, 240), Image.LANCZOS)
    else:
        c = im.resize((320, 240), Image.LANCZOS); fond = im.resize((400, 300), Image.BILINEAR).crop((0, 30, 400, 270)).filter(ImageFilter.GaussianBlur(9))
        fond = Image.fromarray((np.asarray(fond) * .8).astype(np.uint8)); a = np.zeros((240, 320)); r = np.minimum(np.arange(320), np.arange(319, -1, -1)); a[:] = np.clip(r / 16, 0, 1) ** 1.3 * 255
        fond.paste(c, (40, 0), Image.fromarray(a.astype(np.uint8))); o = fond
    a = np.asarray(o).astype(np.float32); d = np.tile(BAYER, (60, 100))[..., None]
    v = np.clip(a + d * np.array([8, 4, 8]), 0, 255).astype(np.uint16); q = (v[..., 0] >> 3) << 11 | (v[..., 1] >> 2) << 5 | v[..., 2] >> 3
    b = q.reshape(30, 8, 50, 8).transpose(0, 2, 1, 3).reshape(30 * 50, 64)[:, M]; b.astype("<u2").tofile(S + nom + ".565")
    if "apercu" in sys.argv: o.save("/tmp/c3_%s.png" % nom)
    return nom


if __name__ == "__main__":
    os.makedirs(S, exist_ok=True); h = hashlib.sha1(b"".join(open(R + "/outils/" + f, "rb").read() for f in ("cinematiques.py", "dessin.py", "portraits.py", "personnages.py", "cine3ds.py"))).hexdigest()
    m = R + "/3ds/build/cine.empreinte"; N = range(len(K.CINEMATIQUES)); ch = [x for x in sys.argv[1:] if x != "apercu"]
    if ch: N = [i for i in N if K.CINEMATIQUES[i][0] in ch]
    elif os.path.exists(m) and open(m).read() == h and len(os.listdir(S)) == len(N): sys.exit(0)
    with mp.Pool(2) as p:
        for k, n in enumerate(p.imap_unordered(faire, N)): k % 20 == 0 and print("cinématiques 3DS :", k, n, flush=True)
    if not ch: open(m, "w").write(h)

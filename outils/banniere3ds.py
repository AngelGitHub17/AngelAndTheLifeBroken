#!/usr/bin/env python3
"""Version 3DS : la bannière du menu HOME, une petite scène en volume (format CGFX).

Le squelette du fichier vient de bannertool (une bannière plate) ; on remplace sa géométrie et son image par les nôtres.
Le volume est fait de tranches : la même découpe, plus sombre, répétée derrière la face avant. Tout est trié du fond vers l'avant.
« apercu » dessine la scène vue par chaque œil dans /tmp/banniere_apercu.png.
"""
import math
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = R + "/3ds/build/"; os.makedirs(B, exist_ok=True)
atlas = Image.new("RGBA", (256, 256)); place = {}; pris = []; quads = []


def ranger(nom, im):
    """Pose une image dans l'atlas, avec un pixel vide autour."""
    w, h = im.size
    for y in range(1, 256 - h):
        for x in range(1, 256 - w):
            if all(x + w + 1 <= a or a + c + 1 <= x or y + h + 1 <= b or b + d + 1 <= y for a, b, c, d in pris):
                pris.append((x, y, w, h)); atlas.paste(im, (x, y)); place[nom] = (x, y, w, h); return
    raise SystemExit("atlas plein : " + nom)


def ombre(im, f):
    a = np.array(im); a[..., :3] = (a[..., :3] * f).astype(np.uint8); return Image.fromarray(a)


def quad(nom, coins):
    """coins : haut gauche, haut droite, bas gauche, bas droite."""
    x, y, w, h = place[nom]; u0, u1, v0, v1 = (x) / 256, (x + w) / 256, 1 - y / 256, 1 - (y + h) / 256
    quads.append([(*coins[2], u0, v1), (*coins[3], u1, v1), (*coins[0], u0, v0), (*coins[1], u1, v0)])


def plan(nom, cx, y, z, l, h): quad(nom, [(cx - l / 2, y + h, z), (cx + l / 2, y + h, z), (cx - l / 2, y, z), (cx + l / 2, y, z)])


def epais(nom, cx, y, z, l, h, prof, n):
    """Une découpe épaisse : n tranches sombres, puis la face."""
    for k in range(n): plan(nom + "_ombre", cx, y, z - prof + prof * k / n, l, h)
    plan(nom, cx, y, z, l, h)


def rogner(im): return im.crop(im.getbbox())


# --- les images, toutes tirées du jeu ---
vues = Image.open(R + "/graphismes/personnages48.png").convert("RGBA")
def perso(i): return rogner(vues.crop((i * 24, 0, i * 24 + 24, 48)))


a = np.array(Image.open(R + "/graphismes/logo_icone.png").convert("RGBA")).astype(int); h, w = a.shape[:2]          # le cœur et ses ailes, sans le cadre
r, g, b = a[..., 0], a[..., 1], a[..., 2]; garde = ((r > 110) | (b > 130)) & ~((r > 150) & (g > 110) & (b < 110)); garde[:2] = garde[-2:] = False; garde[:, :2] = garde[:, -2:] = False
dehors = ~garde; vu = np.zeros_like(garde); p = [(0, 0)]; vu[0, 0] = True                    # les trous fermés (la fêlure) restent, le reste s'en va
while p:
    y, x = p.pop()
    for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
        if 0 <= v < h and 0 <= u < w and dehors[v, u] and not vu[v, u]: vu[v, u] = True; p.append((v, u))
trou = dehors & ~vu; bord = np.zeros_like(garde); m = garde | trou
for v, u in ((0, 1), (0, -1), (1, 0), (-1, 0)): bord |= np.roll(m, (v, u), (0, 1))
bord &= ~m; a[bord] = (34, 20, 52, 255); trou |= bord
a[~(garde | trou)] = 0; coeur = rogner(Image.fromarray(a.astype(np.uint8))); coeur = coeur.resize((coeur.width * 2, coeur.height * 2), Image.NEAREST)

POLICE = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def lettres(t, taille, haut, bas, bord):
    f = ImageFont.truetype(POLICE, taille * 4); x0, y0, x1, y1 = f.getbbox(t, stroke_width=6); m = Image.new("L", (x1 - x0, y1 - y0)); ImageDraw.Draw(m).text((-x0, -y0), t, font=f, fill=255, stroke_width=0)
    c = Image.new("L", m.size); ImageDraw.Draw(c).text((-x0, -y0), t, font=f, fill=255, stroke_width=6); H = m.height; k = np.linspace(0, 1, H)[:, None, None]
    d = np.array(haut)[None, None] * (1 - k) + np.array(bas)[None, None] * k; im = Image.fromarray(np.dstack([np.broadcast_to(d, (H, m.width, 3)), np.full((H, m.width), 255)]).astype(np.uint8)); o = Image.new("RGBA", m.size, (*bord, 0)); o.paste(Image.new("RGBA", m.size, (*bord, 255)), (0, 0), c); o.paste(im, (0, 0), m)
    return o.resize((m.width // 4, m.height // 4), Image.LANCZOS)


ligne1 = lettres("Angel and The", 17, (235, 245, 255), (120, 175, 250), (22, 18, 52)); ligne2 = lettres("Life Broken", 34, (255, 240, 180), (226, 150, 50), (60, 26, 16))
herbe = Image.new("RGBA", (120, 60)); d = ImageDraw.Draw(herbe); d.ellipse([0, 0, 119, 59], fill=(62, 138, 62, 255)); d.ellipse([2, 1, 117, 55], fill=(92, 178, 78, 255)); q = np.random.RandomState(3)
for _ in range(150):
    t, s = q.rand() * 6.283, q.rand() ** .5 * .93; x, y = 60 + math.cos(t) * s * 57, 28 + math.sin(t) * s * 26; d.line([x, y, x, y - 2], fill=[(120, 206, 96, 255), (70, 150, 66, 255), (250, 240, 160, 255), (240, 170, 200, 255)][q.choice(4, p=[.45, .45, .06, .04])])
terre = Image.new("RGBA", (120, 40)); d = ImageDraw.Draw(terre)            # le dessous de l'île : de la roche qui s'amincit
for x in range(120):
    e = 1 - abs(x - 59.5) / 60; p = max(2, 38 * e ** .75 * (.72 + .28 * math.sin(x * .55) * math.sin(x * .21 + 1)))
    for y in range(int(p)): c = [(122, 84, 56), (98, 66, 46), (76, 50, 40), (54, 36, 34)][min(3, int(y / 9 + ((x // 5 + y // 6) % 2) * .6))]; terre.putpixel((x, y), (*c, 255))
lueur = Image.new("RGBA", (64, 64)); yy, xx = np.mgrid[:64, :64]; f = np.clip(1 - np.hypot(xx - 31.5, yy - 31.5) / 31.5, 0, 1); lueur = Image.fromarray(np.dstack([np.full((64, 64), v) for v in (255, 150, 190)] + [f ** 1.4 * 190]).astype(np.uint8))
E = []
for i, n in ((6, "angel"), (0, "xavier"), (1, "kael"), (2, "leo"), (3, "noam"), (4, "elina"), (5, "soren")): im = perso(i); E.append((n, im))
for n, im in [("ligne2", ligne2), ("coeur", coeur), ("ligne1", ligne1), ("terre", terre), ("herbe", herbe)] + E:
    ranger(n, im)
    if n != "herbe": ranger(n + "_ombre", ombre(im, .45 if n.startswith("ligne") else .55))
ranger("lueur", lueur.resize((32, 32), Image.LANCZOS))

# --- la scène (26 unités de large environ, comme la bannière d'origine) ---
SOL, PENTE = -1.9, .36                           # l'île penche vers nous : on voit l'herbe
def y_sol(z): return SOL + (.6 - z) * PENTE


plan("lueur", 0, -3, -9, 27, 16)
epais("coeur", 0, 2.6, -6, coeur.width * .17, coeur.height * .17, 2, 14)
for k in range(9): t = k / 8; f = math.sin(math.pi * (.12 + .5 * (1 - abs(2 * t - 1.25) / 1.25 * .8))); plan("terre" if k == 8 else "terre_ombre", 0, y_sol(-5 + 5.6 * t) - 3.3, -5 + 5.6 * t, 21 * (f if k < 8 else .97), 3.5)
quad("herbe", [(-10.9, y_sol(-6.2), -6.2), (10.9, y_sol(-6.2), -6.2), (-10.9, y_sol(1.4), 1.4), (10.9, y_sol(1.4), 1.4)])
P = .13
def heros(n, x, z): w, h = place[n][2:]; epais(n, x, y_sol(z), z, w * P, h * P, .7, 6)


for n, x, z in (("noam", -8, -3.4), ("elina", 8, -3.4), ("leo", -5.4, -2.3), ("soren", 5.4, -2.3), ("kael", -2.7, -1.4), ("xavier", 2.8, -1.4), ("angel", 0, -.3)): heros(n, x, z)
def titre(n, y, z, l, prof, k): w, h = place[n][2:]; epais(n, 0, y, z, l, l * h / w, prof, k)


titre("ligne1", -4.35, 3.4, 11, .8, 7); titre("ligne2", -8.2, 4.4, 22, 1.5, 11)


def cgfx():
    subprocess.check_call(["bannertool", "makebanner", "-i", B + "vide.png", "-a", B + "../banniere.wav", "-o", B + "plat.bnr"], stdout=subprocess.DEVNULL)
    d = open(B + "plat.bnr", "rb").read(); p = struct.unpack("<I", d[8:12])[0]; assert d[p] == 0x11; n = d[p + 1] | d[p + 2] << 8 | d[p + 3] << 16; p += 4; o = bytearray()     # LZ11
    while len(o) < n:
        f = d[p]; p += 1
        for k in range(7, -1, -1):
            if len(o) >= n: break
            if not f >> k & 1: o.append(d[p]); p += 1; continue
            t = d[p] >> 4
            if t == 0: l = (d[p] << 4 | d[p + 1] >> 4) + 0x11; s = ((d[p + 1] & 15) << 8 | d[p + 2]) + 1; p += 3
            elif t == 1: l = ((d[p] & 15) << 12 | d[p + 1] << 4 | d[p + 2] >> 4) + 0x111; s = ((d[p + 2] & 15) << 8 | d[p + 3]) + 1; p += 4
            else: l = t + 1; s = ((d[p] & 15) << 8 | d[p + 1]) + 1; p += 2
            for _ in range(l): o.append(o[-s])
    g = lambda q: struct.unpack_from("<I", o, q)[0]; s = lambda q, v: struct.pack_into("<I", o, q, v)          # noqa: E731
    # le squelette attendu : si bannertool change, on s'arrête plutôt que de fabriquer un fichier faux
    assert o[:4] == b"CGFX" and o[0x14F8:0x14FC] == b"IMAG" and g(0xE08) == 0x1401 and g(0xE10) == 6 and 0xE14 + g(0xE14) == 0x1500 and g(0xE48) == 0x50 and 0xE4C + g(0xE4C) == 0x1508 and g(0x1024) == 128 and g(0x1028) == 256 and g(0x1048) == 128 and 0x1054 + g(0x1054) == 0x1580 and g(0xDC8) == 0x41D00000
    som, ind = [], []
    for q in quads: i = len(som); som += q; ind += [i, i + 1, i + 2, i + 1, i + 3, i + 2]
    I = struct.pack("<%dH" % len(ind), *ind); I += b"\0" * (-len(I) % 8); V = b"".join(struct.pack("<5f", *v) for v in som); px = np.array(atlas).astype(int); px = (px[..., 0] >> 4) << 12 | (px[..., 1] >> 4) << 8 | (px[..., 2] >> 4) << 4 | px[..., 3] >> 4
    T = b"".join(struct.pack("<H", px[by + (m >> 1 & 1 | m >> 2 & 2 | m >> 3 & 4), bx + (m & 1 | m >> 1 & 2 | m >> 2 & 4)]) for by in range(0, 256, 8) for bx in range(0, 256, 8) for m in range(64))
    e = bytearray(o[:0x1500]); pi = len(e); e += I; pv = len(e); e += V; e += b"\0" * (-len(e) % 0x80); pt = len(e); e += T; o = e
    s(0xC, len(o)); s(0x14FC, len(o) - 0x14F8); s(0xE08, 0x1403); s(0xE10, len(ind) * 2); s(0xE14, pi - 0xE14); s(0xE48, len(V)); s(0xE4C, pv - 0xE4C)
    s(0x1024, 256); s(0x1048, 256); s(0x1050, len(T)); s(0x1054, pt - 0x1054)
    X = np.array(som)[:, :3]; mi, ma = X.min(0), X.max(0); struct.pack_into("<3f", o, 0xD98, *((ma + mi) / 2)); struct.pack_into("<3f", o, 0xDC8, *(ma - mi)); assert len(o) < 0x80000 and len(som) < 65536
    open(B + "banniere.cgfx", "wb").write(o); print("bannière 3D :", len(quads), "faces,", len(o) >> 10, "Ko, de", mi.round(1), "à", ma.round(1))


def apercu():
    A = np.array(atlas).astype(float) / 255; vues_ = []
    for oeil in (-1, 1):
        W, H = 800, 480; im = np.zeros((H, W, 3)); im[:] = (.86, .88, .92); D, e = 60., 1.6 * oeil; f = H / 24.4 * D
        for q in quads:
            P2 = [((x - e) * f / (D - z) + e * f / D + W / 2, H / 2 - (y + 1) * f / (D - z)) for x, y, z, _u, _v in q]
            for t in ((0, 1, 2), (1, 3, 2)):
                (x0, y0), (x1, y1), (x2, y2) = (P2[k] for k in t); d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
                if abs(d) < 1e-6: continue
                a0, b0, a1, b1 = max(0, int(min(x0, x1, x2))), max(0, int(min(y0, y1, y2))), min(W, int(max(x0, x1, x2)) + 2), min(H, int(max(y0, y1, y2)) + 2)
                if a1 <= a0 or b1 <= b0: continue
                yy, xx = np.mgrid[b0:b1, a0:a1] + .5; s = ((xx - x0) * (y2 - y0) - (x2 - x0) * (yy - y0)) / d; r = ((x1 - x0) * (yy - y0) - (xx - x0) * (y1 - y0)) / d; ok = (s >= 0) & (r >= 0) & (s + r <= 1)
                u = q[t[0]][3] * (1 - s - r) + q[t[1]][3] * s + q[t[2]][3] * r; v = q[t[0]][4] * (1 - s - r) + q[t[1]][4] * s + q[t[2]][4] * r; c = A[np.clip(((1 - v) * 256).astype(int), 0, 255), np.clip((u * 256).astype(int), 0, 255)]; al = (c[..., 3] * ok)[..., None]
                im[b0:b1, a0:a1] = im[b0:b1, a0:a1] * (1 - al) + c[..., :3] * al
        vues_.append(Image.fromarray((im * 255).astype(np.uint8)))
    o = Image.new("RGB", (1610, 480)); o.paste(vues_[0], (0, 0)); o.paste(vues_[1], (810, 0)); o.save("/tmp/banniere_apercu.png"); atlas.save("/tmp/atlas.png")


if __name__ == "__main__":
    Image.new("RGBA", (256, 128)).save(B + "vide.png"); cgfx()
    if "apercu" in sys.argv: apercu()

#!/usr/bin/env python3
"""Version 3DS : la bannière du menu HOME, une petite scène en volume (format CGFX).

Le squelette du fichier vient de bannertool (une bannière plate) ; on remplace sa géométrie et son image par les nôtres.
Le volume est fait de tranches : la même découpe, plus sombre, répétée derrière la face avant. Tout est trié du fond vers l'avant.
v0.72 : trois morceaux animés (le cœur, l'île, le titre), chacun accroché à un os ; l'animation « COMMON » est celle que joue le menu HOME.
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
atlas = Image.new("RGBA", (256, 256)); place = {}; pris = []; quads = []; morceau = ["coeur"]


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
    quads.append((morceau[0], [(*coins[2], u0, v1), (*coins[3], u1, v1), (*coins[0], u0, v0), (*coins[1], u1, v0)]))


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
morceau[0] = "ile"
for k in range(9): t = k / 8; f = math.sin(math.pi * (.12 + .5 * (1 - abs(2 * t - 1.25) / 1.25 * .8))); plan("terre" if k == 8 else "terre_ombre", 0, y_sol(-5 + 5.6 * t) - 3.3, -5 + 5.6 * t, 21 * (f if k < 8 else .97), 3.5)
quad("herbe", [(-10.9, y_sol(-6.2), -6.2), (10.9, y_sol(-6.2), -6.2), (-10.9, y_sol(1.4), 1.4), (10.9, y_sol(1.4), 1.4)])
P = .13
def heros(n, x, z): w, h = place[n][2:]; epais(n, x, y_sol(z), z, w * P, h * P, .7, 6)


for n, x, z in (("noam", -8, -3.4), ("elina", 8, -3.4), ("leo", -5.4, -2.3), ("soren", 5.4, -2.3), ("kael", -2.7, -1.4), ("xavier", 2.8, -1.4), ("angel", 0, -.3)): heros(n, x, z)
def titre(n, y, z, l, prof, k): w, h = place[n][2:]; epais(n, 0, y, z, l, l * h / w, prof, k)


morceau[0] = "titre"
titre("ligne1", -4.35, 3.4, 11, .8, 7); titre("ligne2", -8.2, 4.4, 22, 1.5, 11)


# --- l'animation : 4 secondes en boucle, à 60 images par seconde ---
IMAGES = 240
#            pivot (y, z), hauteur du flottement, son avance, angle, son avance
MOUVEMENT = {"coeur": ((6.2, -7), .55, 0, .42, .25), "ile": ((0, -2), .28, .5, .10, 0), "titre": ((-6, 3.6), .10, .25, .07, .5)}


def pose(nom, t):
    """(rotation Y, translation x, y, z) à l'instant t, de 0 à 1 : on tourne autour du pivot du morceau."""
    (py, pz), h, a, r, b = MOUVEMENT[nom]; an = r * math.sin(2 * math.pi * (t + b)); return an, -pz * math.sin(an), h * math.sin(2 * math.pi * (t + a)), pz * (1 - math.cos(an))


def dico(noms):
    """L'arbre de recherche des dictionnaires CGFX (« Patricia ») : [bit, gauche, droite] par nœud."""
    bit = lambda n, b: bool(n) and b >> 3 < len(n) and ord(n[b >> 3]) >> (b & 7) & 1 == 1          # noqa: E731
    N = [[0xFFFFFFFF, 0, 0, None]]; mx = max(map(len, noms)) * 8 - 1

    def aller(n, jusque=0):
        r = 0; o = N[0][1]
        while N[r][0] > N[o][0] > jusque: r, o = o, N[o][2 if bit(n, N[o][0]) else 1]
        return o, r
    for n in noms:
        b = mx; o, _ = aller(n)
        while bit(N[o][3], b) == bit(n, b): b -= 1
        o, r = aller(n, b); N.append([b, o, len(N), n] if bit(n, b) else [b, len(N), o, n]); N[r][2 if bit(n, N[r][0]) else 1] = len(N) - 1
    return N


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
    noms = list(MOUVEMENT); e = bytearray(o[:0x14F8]); W = lambda q, v: struct.pack_into("<I", e, q, v & 0xFFFFFFFF); P = lambda q, v: W(q, v - q)          # noqa: E731
    G = lambda q: struct.unpack_from("<I", e, q)[0]          # noqa: E731

    def ajouter(b):
        q = len(e); e.extend(b); e.extend(b"\0" * (-len(e) % 4)); return q
    mots = lambda *v: ajouter(b"".join(struct.pack("<f", x) if isinstance(x, float) else struct.pack("<I", x & 0xFFFFFFFF) for x in v))          # noqa: E731
    textes = {}

    def texte(t):
        if t not in textes: textes[t] = ajouter(t.encode() + b"\0")
        return textes[t]

    def dictionnaire(L):
        """L : [(nom, adresse)]"""
        N = dico([n for n, _ in L]); q = ajouter(b"DICT" + struct.pack("<2I", 12 + 16 * len(N), len(L)) + b"".join(struct.pack("<I2H2I", b & 0xFFFFFFFF, g_, d_, 0, 0) for b, g_, d_, _ in N))
        for k, (n, a) in enumerate(L): P(q + 28 + 16 * k + 8, texte(n)); P(q + 28 + 16 * k + 12, a)
        return q
    # l'arbre refait doit être celui de l'original (17 noms)
    q = 0x3C8; vus = [struct.unpack_from("<I2H", e, q + 12 + 16 * k) for k in range(18)]; lus = []
    for k in range(17): a = q + 28 + 16 * k + 8; a += G(a); lus.append(bytes(e[a:e.index(0, a)]).decode())
    assert [tuple(n[:3]) for n in dico(lus)] == vus, "dictionnaire"
    # le squelette attendu
    assert G(0x9C + 0) and G(0x838) == 0x01000000 and G(0x1A0) == 1 and 0x1A4 + G(0x1A4) == 0x1D0 and G(0xD74) == 1 and 0xD78 + G(0xD78) == 0xD8C and G(0xEEC) == 1 and 0xEF0 + G(0xEF0) == 0xF00 and 0xEF4 + G(0xEF4) == 0xF2C and G(0x260) == 1 and 0x264 + G(0x264) == 0x278 and G(0x2A4) == 0x40000000
    # les os : l'ancien reste la racine, avec trois enfants
    racine = 0xF2C; nom_r = racine + G(racine); nom_r = bytes(e[nom_r:e.index(0, nom_r)]).decode(); os_ = [ajouter(e[racine:0x100C]) for _ in noms]; tous = [racine] + os_
    for k, q in enumerate(tous):
        P(q, texte(([nom_r] + noms)[k])); W(q + 8, k); W(q + 12, 0 if k else -1)
        if k: P(q + 16, racine)
        if k > 1: P(q + 24, tous[k - 1])
        if 0 < k < len(tous) - 1: P(q + 28, tous[k + 1])
    P(racine + 20, os_[0]); W(0xEEC, len(tous)); P(0xEF0, dictionnaire(list(zip([nom_r] + noms, tous))))
    grp = [0x2A4]
    for n in noms:
        q = ajouter(e[0x2A4:0x2D4]); grp.append(q)
        for d_ in (4, 8, 0x28): P(q + d_, texte(n))
    W(0x260, len(grp)); P(0x264, dictionnaire(list(zip([nom_r] + noms, grp))))
    # un maillage par morceau, dessinés dans l'ordre
    mail = []
    for k in range(3):
        q = 0x838 if k == 0 else ajouter(e[0x838:0x8B8]); mail.append(q)
        if k:
            for d_ in (0xC, 0x20, 0x70): v = 0x838 + d_ + struct.unpack_from("<i", e, 0x838 + d_)[0]; P(q + d_, v)
        e[q + 0x25] = k; W(q + 0x28, k)
    q = mots(0, 0, 0); W(0x1A0, 3); P(0x1A4, q)
    for k in range(3): P(q + 4 * k, mail[k])
    # les triangles de chaque morceau
    som, ind, desc = [], {n: [] for n in noms}, {}
    for n, q in quads: i = len(som); som += q; ind[n] += [i, i + 1, i + 2, i + 1, i + 3, i + 2]
    sm = mots(0, 0, 0); W(0xD74, 3); P(0xD78, sm)
    for k, n in enumerate(noms):
        d_ = ajouter(e[0xE08:0xE34]); W(d_, 0x1403); W(d_ + 8, len(ind[n]) * 2); desc[n] = d_; pd = mots(0); P(pd, d_); bo = mots(0); fa = mots(1, 0, 1, 0, 0, 0); P(fa + 4, pd); P(fa + 12, bo); pf = mots(0); P(pf, fa); bi = mots(k + 1)
        a = mots(1, 0, 0, 1, 0); P(a + 4, bi); P(a + 16, pf); P(sm + 4 * k, a)
    # l'animation
    el = []
    for n in noms:
        q = mots(0, 0, 0, 0, 5, 1., 1., 1., 0., 0, 0., 0, 0, 0, 0); P(q + 4, texte(n)); P(q + 8, texte(n)); W(q, sum(1 << b for b in (6, 7, 8, 9, 11, 22))); K = 16
        for place_, c_ in ((9, 0), (12, 1), (13, 2), (14, 3)):                  # rotation Y, puis translation
            v = [pose(n, k / K)[c_] for k in range(K + 1)]; dt = 1e-4; w = [(pose(n, k / K + dt)[c_] - pose(n, k / K - dt)[c_]) / (2 * dt * IMAGES) for k in range(K + 1)]
            c = mots(0., float(IMAGES), 0x0101, 4, 1, 4, 0., float(IMAGES), 8, K + 1, 1 / IMAGES, *[x for k in range(K + 1) for x in (k * IMAGES / K, float(v[k]), float(w[k]), float(w[k]))]); P(q + 4 * (5 + (place_ - 5)), c)
        el.append((n, q))
    an = ajouter(b"CANM" + struct.pack("<7I", 0x05000000, 0, 0, 1, 0, len(el), 0) + bytes(8)); struct.pack_into("<f", e, an + 20, float(IMAGES)); P(an + 8, texte("COMMON")); a = bytes(e).index(b"SkeletalAnimation\0"); P(an + 12, a); P(an + 28, dictionnaire(el))
    W(0x1C + 9 * 8, 1); P(0x1C + 9 * 8 + 4, dictionnaire([("COMMON", an)]))
    # la fin : les données brutes (triangles, sommets, image)
    e.extend(b"\0" * ((-len(e) - 8) % 0x80)); im = len(e); W(0x18, im - 0x14); e.extend(b"IMAG" + bytes(4))
    for n in noms: q = ajouter(struct.pack("<%dH" % len(ind[n]), *ind[n])); P(desc[n] + 12, q); e.extend(b"\0" * (-len(e) % 8))
    V = b"".join(struct.pack("<5f", *v) for v in som); q = ajouter(V); W(0xE48, len(V)); P(0xE4C, q)
    px = np.array(atlas).astype(int); px = (px[..., 0] >> 4) << 12 | (px[..., 1] >> 4) << 8 | (px[..., 2] >> 4) << 4 | px[..., 3] >> 4
    T = b"".join(struct.pack("<H", px[by + (m >> 1 & 1 | m >> 2 & 2 | m >> 3 & 4), bx + (m & 1 | m >> 1 & 2 | m >> 2 & 4)]) for by in range(0, 256, 8) for bx in range(0, 256, 8) for m in range(64))
    e.extend(b"\0" * (-len(e) % 0x80)); q = len(e); e.extend(T); W(0x1024, 256); W(0x1048, 256); W(0x1050, len(T)); P(0x1054, q); W(0xC, len(e)); W(im + 4, len(e) - im)
    X = np.array(som)[:, :3]; mi, ma = X.min(0) - 1, X.max(0) + 1; struct.pack_into("<3f", e, 0xD98, *((ma + mi) / 2)); struct.pack_into("<3f", e, 0xDC8, *(ma - mi)); assert len(e) < 0x80000 and len(som) < 65536
    open(B + "banniere.cgfx", "wb").write(e); print("bannière 3D animée :", len(quads), "faces,", len(e) >> 10, "Ko")


def apercu():
    A = np.array(atlas).astype(float) / 255; vues_ = []
    for oeil in (-1, 1):
        W, H = 800, 480; im = np.zeros((H, W, 3)); im[:] = (.86, .88, .92); D, e = 60., 1.6 * oeil; f = H / 24.4 * D
        for _n, q in quads:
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

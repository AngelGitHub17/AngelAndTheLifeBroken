#!/usr/bin/env python3
"""Version 3DS : la bannière animée du menu HOME, une petite scène en volume (format CGFX).

Le squelette du fichier vient de bannertool (une bannière plate) ; on y met nos triangles, notre image et une animation de 4 secondes en boucle.
v0.75 : méthode corrigée, celle d'Angel and the Freezing Memory (outils/banniere3d.py), dont l'essai a réussi sur une vraie 3DS.
Dans la v0.73, un numéro mal rempli (maillage + 0x28) faisait lire le menu HOME au mauvais endroit, et il plantait.
outils/verifie_banniere.py relit le fichier et refuse cette erreur. Une bannière ne se publie qu'après un essai sur console (outils/essai_banniere.sh, qui fait une mini-application).

Le menu fait tourner la scène : tout est donc fermé, dos compris. Le titre et la lueur restent toujours face à nous.
« apercu » relit le fichier fabriqué et dessine un tour complet dans 3ds/build/apercu_banniere.png."""
import math
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = R + "/3ds/build/"; os.makedirs(B, exist_ok=True); BT = "bannertool"
IMAGES = 240                                                       # 4 secondes, à 60 images par seconde
PIECES = ["lueur", "ile", "coeur", "titre"]; FACE = {"lueur", "titre"}          # FACE : toujours tournés vers nous
atlas = Image.new("RGBA", (256, 256)); place = {}; pris = []; tris = []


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


def carre(piece, nom, c, u0=0., v0=0., u1=1., v1=1.):
    """c : haut gauche, haut droite, bas gauche, bas droite ; u, v : la partie de l'image, de 0 à 1."""
    x, y, w, h = place[nom]; q = [(*p, (x + a * w) / 256, 1 - (y + b * h) / 256) for p, (a, b) in zip(c, ((u0, v0), (u1, v0), (u0, v1), (u1, v1)))]; tris.extend([(piece, [q[2], q[3], q[1]]), (piece, [q[2], q[1], q[0]])])


def plan(piece, nom, cx, y, z, l, h): carre(piece, nom, [(cx - l / 2, y + h, z), (cx + l / 2, y + h, z), (cx - l / 2, y, z), (cx + l / 2, y, z)])


def figurine(piece, nom, dos, cotes, im, cx, y, z, l, h, prof):
    """Une image découpée en volume : la face, le dos, et une tranche tout autour (la couleur est prise un peu à l'intérieur : le contour est presque noir)."""
    a, b = z + prof / 2, z - prof / 2; plan(piece, nom, cx, y, a, l, h); X = lambda i: cx - l / 2 + l * i / W; Y = lambda j: y + h - h * j / H          # noqa: E731
    m = np.pad(np.array(im)[..., 3] > 127, 1); H, W = m.shape[0] - 2, m.shape[1] - 2; carre(piece, dos, [(cx + l / 2, y + h, b), (cx - l / 2, y + h, b), (cx + l / 2, y, b), (cx - l / 2, y, b)], *((1, 0, 0, 1) if dos == nom else (0, 0, 1, 1)))      # sans image de dos : la face, en miroir
    for d in (-1, 1):
        for i in range(W):                                         # gauche et droite
            j = 0
            while j < H:
                if not (m[j + 1, i + 1] and not m[j + 1, i + 1 + d]): j += 1; continue
                k = j
                while k < H and m[k + 1, i + 1] and not m[k + 1, i + 1 + d]: k += 1
                x = X(i + (d > 0)); g, r = (a, b) if d > 0 else (b, a); t = next((t for t in (3, 2, 1) if all(m[(j + k) // 2 + 1, max(0, min(W + 1, i + 1 - d * e))] for e in range(t + 1))), 0); u = (i - d * t + .5) / W; carre(piece, cotes, [(x, Y(j), g), (x, Y(j), r), (x, Y(k), g), (x, Y(k), r)], u, j / H, u, k / H); j = k
        for j in range(H):                                         # dessus et dessous
            i = 0
            while i < W:
                if not (m[j + 1, i + 1] and not m[j + 1 + d, i + 1]): i += 1; continue
                k = i
                while k < W and m[j + 1, k + 1] and not m[j + 1 + d, k + 1]: k += 1
                t = Y(j + (d > 0)); g, r = (b, a) if d < 0 else (a, b); e = next((t for t in (3, 2, 1) if all(m[max(0, min(H + 1, j + 1 - d * q)), (i + k) // 2 + 1] for q in range(t + 1))), 0); v = (j - d * e + .5) / H; carre(piece, cotes, [(X(i), t, g), (X(k), t, g), (X(i), t, r), (X(k), t, r)], i / W, v, k / W, v); i = k


def rogner(im): return im.crop(im.getbbox())


# --- les images, toutes tirées du jeu ---
vues = Image.open(R + "/graphismes/personnages_vues.png").convert("RGBA")
def perso(i):
    """La face, et le dos ajusté à la même silhouette."""
    f, d = (vues.crop((c * 24, i * 48, c * 24 + 24, i * 48 + 48)) for c in (0, 7)); q = f.getbbox(); f = f.crop(q); d = d.transpose(Image.FLIP_LEFT_RIGHT).crop(q); F, D = np.array(f), np.array(d); vide = D[..., 3] < 128; D[vide] = F[vide]; D[vide, :3] = (D[vide, :3] * .6).astype(np.uint8); D[F[..., 3] < 128] = 0
    return f, Image.fromarray(D).transpose(Image.FLIP_LEFT_RIGHT)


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
lueur = Image.new("RGBA", (64, 64)); yy, xx = np.mgrid[:64, :64]; f = np.clip(1 - np.hypot(xx - 31.5, yy - 31.5) / 31.5, 0, 1); lueur = Image.fromarray(np.dstack([np.full((64, 64), v) for v in (255, 150, 190)] + [f ** 1.4 * 190]).astype(np.uint8))
roche = Image.new("RGBA", (48, 32)); q = np.random.RandomState(5)             # le dessous de l'île
for y in range(32):
    for x in range(48): c = [(126, 88, 60), (102, 70, 50), (80, 54, 42), (58, 38, 36)][min(3, int(y / 9 + ((x // 6 + y // 5) % 2) * .7))]; k = 1 + .08 * (q.rand() - .5); roche.putpixel((x, y), (*(int(v * k) for v in c), 255))
E = {n: perso(i) for i, n in ((6, "angel"), (0, "xavier"), (1, "kael"), (2, "leo"), (3, "noam"), (4, "elina"), (5, "soren"))}
for n, im in [("ligne2", ligne2), ("ligne2_ombre", ombre(ligne2, .45)), ("coeur", coeur), ("coeur_ombre", ombre(coeur, .6)), ("ligne1", ligne1), ("ligne1_ombre", ombre(ligne1, .45)), ("herbe", herbe), ("roche", roche)] + [(n + s, im) for n, p in E.items() for s, im in zip(("", "_dos"), p)] + [("lueur", lueur.resize((32, 32), Image.LANCZOS))]: ranger(n, im)

# --- la scène (26 unités de large environ, comme la bannière d'origine) : une butte d'herbe que l'on voit de tous les côtés ---
RX, RZ, HAUT, SOL = 10.9, 6.0, 1.7, -.9
def y_sol(x, z): return SOL - HAUT * min(1, math.hypot(x / RX, (z + 1.6) / RZ)) ** 1.7


plan("lueur", "lueur", 0, -4, -12.5, 30, 18)
N = 28; bord = lambda i, k: (RX * k * math.sin(i * 2 * math.pi / N), -1.6 + RZ * k * math.cos(i * 2 * math.pi / N))          # noqa: E731
def sommet_herbe(i, k): x, z = bord(i, k); X, Y, w, h = place["herbe"]; return (x, y_sol(x, z), z, (X + w / 2 + x / RX * (w / 2 - 1.5)) / 256, 1 - (Y + h / 2 + (z + 1.6) / RZ * (h / 2 - 1.5)) / 256)


for i in range(N):
    A_ = [0, .35, .68, 1]
    for k0, k1 in zip(A_, A_[1:]):
        a, b, c, d = sommet_herbe(i, k0), sommet_herbe(i + 1, k0), sommet_herbe(i, k1), sommet_herbe(i + 1, k1); tris.append(("ile", [c, d, b]))
        if k0: tris.append(("ile", [c, b, a]))
    C = [(1, SOL - HAUT), (.93, SOL - HAUT - .8), (.62, SOL - HAUT - 2.1), (.30, SOL - HAUT - 3.4), (0, SOL - HAUT - 4.4)]             # la roche s'amincit vers le bas, de façon irrégulière
    def r_(j, n):
        k, y = C[n]; e = 0 if n in (0, 4) else 1; x, z = bord(j, k * (1 + e * .10 * math.sin(j % N * 2.2 + n))); return x, y + e * .35 * math.sin(j % N * 3.7 + n * 2), z
    for n in range(4): u = (i % 7) / 7; carre("ile", "roche", [r_(i, n), r_(i + 1, n), r_(i, n + 1), r_(i + 1, n + 1)], u, n / 4, u + 1 / 7, (n + 1) / 4)
P = .13
for n, x, z in (("noam", -8, -2.6), ("elina", 8, -2.6), ("leo", -5.4, -1.9), ("soren", 5.4, -1.9), ("kael", -2.7, -1.3), ("xavier", 2.8, -1.3), ("angel", 0, -.5)): w, h = E[n][0].size; figurine("ile", n, n + "_dos", n, E[n][0], x, y_sol(x, z) - .12, z, w * P, h * P, .9)
figurine("coeur", "coeur", "coeur", "coeur_ombre", coeur, 0, 4.1, -1.6, coeur.width * .145, coeur.height * .145, 1.6)
for n, y, l, z, prof, k in (("ligne1", -3.9, 9.6, 11.3, .8, 6), ("ligne2", -7.3, 19.4, 12.2, 1.3, 9)):                     # le titre passe devant l'île, même quand elle est de profil
    h = l * place[n][3] / place[n][2]
    for j in range(k): plan("titre", n + "_ombre", 0, y, z - prof + prof * j / k, l, h)
    plan("titre", n, 0, y, z, l, h)


# --- l'animation ---
#            pivot (y, z), hauteur du flottement, son avance, angle, son avance
MOUVEMENT = {"coeur": ((7, -1.6), .45, 0, .42, .25), "ile": ((0, -1.6), .28, .5, .10, 0)}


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
    subprocess.check_call([BT, "makebanner", "-i", B + "vide.png", "-a", B + "../banniere.wav", "-o", B + "plat.bnr"], stdout=subprocess.DEVNULL)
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
    noms = list(PIECES); e = bytearray(o[:0x14F8]); W = lambda q, v: struct.pack_into("<I", e, q, v & 0xFFFFFFFF); P = lambda q, v: W(q, v - q)          # noqa: E731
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
        if k:                                                                             # os neutre, tout est recalculé à chaque image
            W(q + 4, 64 | 128 | 256); struct.pack_into("<9f", e, q + 32, 1, 1, 1, 0, 0, 0, 0, 0, 0); W(q + 0xD4, 5 if noms[k - 1] in FACE else 0)          # 5 : toujours face à la caméra, comme la bannière plate
            for m in range(3): struct.pack_into("<12f", e, q + 0x44 + 48 * m, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0)
        if k > 1: P(q + 24, tous[k - 1])
        if 0 < k < len(tous) - 1: P(q + 28, tous[k + 1])
    W(racine + 0xD4, 0); P(racine + 20, os_[0]); W(0xEEC, len(tous)); P(0xEF0, dictionnaire(list(zip([nom_r] + noms, tous))))
    grp = [0x2A4]
    for n in noms:
        q = ajouter(e[0x2A4:0x2D4]); grp.append(q)
        for d_ in (4, 8, 0x28): P(q + d_, texte(n))
    W(0x260, len(grp)); P(0x264, dictionnaire(list(zip([nom_r] + noms, grp))))
    # un maillage par morceau, dessinés dans l'ordre
    mail = []
    for k in range(len(noms)):
        q = 0x838 if k == 0 else ajouter(e[0x838:0x8B8]); mail.append(q)
        if k:
            for d_ in (0xC, 0x20, 0x70): v = 0x838 + d_ + struct.unpack_from("<i", e, 0x838 + d_)[0]; P(q + d_, v)
        W(q + 0x18, k); e[q + 0x25] = k; assert G(q + 0x28) == 0              # sa forme, son rang ; +0x28 reste à zéro (sinon : plantage du menu HOME)
    q = mots(*[0] * len(noms)); W(0x1A0, len(noms)); P(0x1A4, q)
    for k in range(len(noms)): P(q + 4 * k, mail[k])
    # la matière : profondeur lue et écrite, pixels transparents ignorés. Les deux empreintes changent aussi :
    # le menu saute les réglages dont l'empreinte est la même que celle du logiciel affiché juste avant.
    M = 0x8B8; assert G(M + 0x118) == 1 and G(M + 0x11C) == 0x41 and G(M + 0x110) == 2 and G(M + 0x458) == 0x10 and G(M + 0x45C) == 0xF0104 and G(M + 0x2CC) == 0x640102F8 and G(M + 0x2D0) == 0xCDF201A2
    W(M + 0x118, 3); W(M + 0x458, 1 | 6 << 4 | 24 << 8); W(M + 0x2CC, 0x5A1E0D31); W(M + 0x2D0, 0x5A1E0D32)
    # une forme par morceau : ses sommets, un seul groupe de triangles, un seul os
    som, ind = {n: [] for n in noms}, {n: [] for n in noms}; deja = {n: {} for n in noms}
    for n, tri in tris:
        for v in tri:
            v = tuple(round(float(x), 4) for x in v)
            if v not in deja[n]: deja[n][v] = len(som[n]); som[n].append(v)
            ind[n].append(deja[n][v])
    assert G(0x1B0) == 1 and 0x1B4 + G(0x1B4) == 0x1D4 and 0x1D4 + G(0x1D4) == 0xD48 and G(0xD48) == 0x10000001 and G(0xE34) == 0x40000002 and 0xD64 + G(0xD64) == 0xD94 and G(0xD80) == 1 and 0xD90 + G(0xD90) == 0xE34
    desc, flux, formes = {}, {}, []
    for k, n in enumerate(noms):
        f = ajouter(e[0xD48:0xD8C]); formes.append(f); P(f + 12, 0xD54 + G(0xD54)); X = np.array(som[n])[:, :3]; mi, ma = X.min(0) - 1, X.max(0) + 1
        bo = ajouter(e[0xD94:0xDD4]); P(f + 0x1C, bo); struct.pack_into("<3f", e, bo + 4, *((ma + mi) / 2)); struct.pack_into("<3f", e, bo + 0x34, *(ma - mi))
        d_ = ajouter(e[0xE08:0xE34]); W(d_, 0x1403); W(d_ + 8, len(ind[n]) * 2); desc[n] = d_; pd = mots(0); P(pd, d_); tp = mots(0); fa = mots(1, 0, 1, 0, 0, 0); P(fa + 4, pd); P(fa + 12, tp); pf = mots(0); P(pf, fa); bi = mots(k + 1)
        a = mots(1, 0, 0, 1, 0); P(a + 4, bi); P(a + 16, pf); la = mots(0); P(la, a); W(f + 0x2C, 1); P(f + 0x30, la)
        fx = ajouter(e[0xE34:0xED4]); flux[n] = fx; lf = mots(0); P(lf, fx); W(f + 0x38, 1); P(f + 0x3C, lf)
    q = mots(*[0] * len(noms)); W(0x1B0, len(noms)); P(0x1B4, q)
    for k, f in enumerate(formes): P(q + 4 * k, f)
    # l'animation
    el = []
    for n in noms:
        if n in FACE: continue
        q = mots(0, 0, 0, 0, 5, 1., 1., 1., 0., 0, 0., 0, 0, 0, 0); P(q + 4, texte(n)); P(q + 8, texte("")); P(q + 12, texte("")); W(q, sum(1 << b for b in (6, 7, 8, 9, 11))); K = 16
        for place_, c_ in ((9, 0), (12, 1), (13, 2), (14, 3)):                  # rotation Y, puis translation
            v = [pose(n, k / K)[c_] for k in range(K + 1)]; dt = 1e-4; w = [(pose(n, k / K + dt)[c_] - pose(n, k / K - dt)[c_]) / (2 * dt * IMAGES) for k in range(K + 1)]
            c = mots(0., float(IMAGES), 0x0101, 0, 1, 4, 0., float(IMAGES), 8, K + 1, 1 / IMAGES, *[x for k in range(K + 1) for x in (k * IMAGES / K, float(v[k]), float(w[k]), float(w[k]))]); P(q + 4 * (5 + (place_ - 5)), c)
        el.append((n, q))
    an = ajouter(b"CANM" + struct.pack("<7I", 0x05000000, 0, 0, 1, 0, len(el), 0) + bytes(8)); struct.pack_into("<f", e, an + 20, float(IMAGES)); P(an + 8, texte("COMMON")); a = bytes(e).index(b"SkeletalAnimation\0"); P(an + 12, a); P(an + 28, dictionnaire(el))
    W(0x1C + 9 * 8, 1); P(0x1C + 9 * 8 + 4, dictionnaire([("COMMON", an)]))
    # la fin : les données brutes (triangles, sommets, image)
    e.extend(b"\0" * ((-len(e) - 8) % 0x80)); im = len(e); W(0x18, im - 0x14); e.extend(b"IMAG" + bytes(4))
    for n in noms: q = ajouter(struct.pack("<%dH" % len(ind[n]), *ind[n])); P(desc[n] + 12, q); e.extend(b"\0" * (-len(e) % 8))
    for n in noms: V = b"".join(struct.pack("<5f", *v) for v in som[n]); q = ajouter(V); W(flux[n] + 0x14, len(V)); P(flux[n] + 0x18, q)
    px = np.array(atlas).astype(int); px = (px[..., 0] >> 4) << 12 | (px[..., 1] >> 4) << 8 | (px[..., 2] >> 4) << 4 | px[..., 3] >> 4
    T = b"".join(struct.pack("<H", px[by + (m >> 1 & 1 | m >> 2 & 2 | m >> 3 & 4), bx + (m & 1 | m >> 1 & 2 | m >> 2 & 4)]) for by in range(0, 256, 8) for bx in range(0, 256, 8) for m in range(64))
    e.extend(b"\0" * (-len(e) % 0x80)); q = len(e); e.extend(T); W(0x1024, 256); W(0x1048, 256); W(0x1050, len(T)); P(0x1054, q); W(0xC, len(e)); W(im + 4, len(e) - im)
    assert len(e) < 0x80000 and max(map(len, som.values())) < 65536
    open(B + "banniere.cgfx", "wb").write(e); print("bannière 3D animée :", len(tris), "triangles,", sum(map(len, som.values())), "sommets,", len(e) >> 10, "Ko")


def apercu():
    """Relit banniere.cgfx comme le ferait la console : morceaux, os, courbes et image, puis dessine un tour complet."""
    e = open(B + "banniere.cgfx", "rb").read(); g = lambda q: struct.unpack_from("<I", e, q)[0]; rel = lambda q: q + struct.unpack_from("<i", e, q)[0] if g(q) else 0          # noqa: E731
    mot = lambda q: e[q:e.index(0, q)].decode()          # noqa: E731
    def liste(q): assert e[q:q + 4] == b"DICT"; return {mot(rel(q + 28 + 16 * k + 8)): rel(q + 28 + 16 * k + 12) for k in range(g(q + 8))}
    px = rel(0x1054); A = np.zeros((256, 256, 4)); os_ = sorted(((g(a + 8), n) for n, a in liste(rel(0xEF0)).items())); fixe = {n: g(a + 0xD4) == 5 for n, a in liste(rel(0xEF0)).items()}; lots = []
    for m in range(g(0x1A0)):
        me = rel(rel(0x1A4) + 4 * m); f = rel(rel(0x1B4) + 4 * g(me + 0x18)); a = rel(rel(f + 0x30)); d = rel(rel(rel(rel(a + 16)) + 4)); fx = rel(rel(f + 0x3C))
        S = np.frombuffer(e, "<f4", g(fx + 0x14) // 4, rel(fx + 0x18)).reshape(-1, 5); lots.append((os_[g(rel(a + 4))][1], np.frombuffer(e, "<u2", g(d + 8) // 2, rel(d + 12)).reshape(-1, 3), S))
    i = 0
    for by in range(0, 256, 8):
        for bx in range(0, 256, 8):
            for m in range(64): v = struct.unpack_from("<H", e, px + 2 * i)[0]; i += 1; A[by + (m >> 1 & 1 | m >> 2 & 2 | m >> 3 & 4), bx + (m & 1 | m >> 1 & 2 | m >> 2 & 4)] = [(v >> 12) / 15, (v >> 8 & 15) / 15, (v >> 4 & 15) / 15, (v & 15) / 15]
    an = liste(rel(0x1C + 9 * 8 + 4))["COMMON"]; mv = liste(rel(an + 28)); duree = struct.unpack_from("<f", e, an + 20)[0]
    def courbe(q, t):
        n = g(q + 36); K_ = np.frombuffer(e, "<f4", n * 4, q + 44).reshape(-1, 4); k = min(n - 2, max(0, int(np.searchsorted(K_[:, 0], t, "right")) - 1)); a, b = K_[k], K_[k + 1]; h = b[0] - a[0]; u = (t - a[0]) / h
        return (2 * u ** 3 - 3 * u * u + 1) * a[1] + (u ** 3 - 2 * u * u + u) * h * a[3] + (3 * u * u - 2 * u ** 3) * b[1] + (u ** 3 - u * u) * h * b[2]
    def dessine(t, tour, H=240, W=400):
        im = np.full((H, W, 3), (.90, .91, .94)); zb = np.full((H, W), -1e9); De = 60.; f = H / 24.4 * De
        for n, tr_, S in lots:
            ry, x, y, z = (courbe(rel(mv[n] + 4 * k), t) if n in mv else 0. for k in (9, 12, 13, 14)); C, Z = (1., 0.) if fixe[n] else (math.cos(tour), math.sin(tour)); c, s = math.cos(ry), math.sin(ry); P = S[:, :3]; Q = np.stack([P[:, 0] * c + P[:, 2] * s + x, P[:, 1] + y, -P[:, 0] * s + P[:, 2] * c + z], 1)
            Q = np.stack([Q[:, 0] * C + Q[:, 2] * Z, Q[:, 1], -Q[:, 0] * Z + Q[:, 2] * C], 1); w = f / (De - Q[:, 2]); X, Y = Q[:, 0] * w + W / 2, H / 2 - (Q[:, 1] + 1) * w
            for a in tr_:
                (x0, x1, x2), (y0, y1, y2) = X[a], Y[a]; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
                if d > -1e-6: continue                                                    # face arrière
                a0, b0, a1, b1 = max(0, int(min(x0, x1, x2))), max(0, int(min(y0, y1, y2))), min(W, int(max(x0, x1, x2)) + 2), min(H, int(max(y0, y1, y2)) + 2)
                if a1 <= a0 or b1 <= b0: continue
                yy, xx = np.mgrid[b0:b1, a0:a1] + .5; s_ = ((xx - x0) * (y2 - y0) - (x2 - x0) * (yy - y0)) / d; r_ = ((x1 - x0) * (yy - y0) - (xx - x0) * (y1 - y0)) / d; o_ = 1 - s_ - r_; zz = o_ * w[a[0]] + s_ * w[a[1]] + r_ * w[a[2]]
                U = S[a, 3:]; u = U[0, 0] * o_ + U[1, 0] * s_ + U[2, 0] * r_; v = U[0, 1] * o_ + U[1, 1] * s_ + U[2, 1] * r_; q = A[np.clip(((1 - v) * 256).astype(int), 0, 255), np.clip((u * 256).astype(int), 0, 255)]
                ok = (s_ >= -1e-6) & (r_ >= -1e-6) & (o_ >= -1e-6) & (q[..., 3] > 24 / 255) & (zz > zb[b0:b1, a0:a1]); zb[b0:b1, a0:a1][ok] = zz[ok]; al = (q[..., 3] * ok)[..., None]
                im[b0:b1, a0:a1] = im[b0:b1, a0:a1] * (1 - al) + q[..., :3] * al
        return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
    if "tour" in sys.argv:
        os.makedirs(B + "tour", exist_ok=True); [dessine(duree * j / 48, 2 * math.pi * j / 48).resize((800, 480), Image.NEAREST).save(B + f"tour/{j:02}.png") for j in range(48)]
    vues = [dessine(duree * j / 8, 2 * math.pi * j / 8) for j in range(8)]; o = Image.new("RGB", (404 * 4, 244 * 2))
    for j, v in enumerate(vues): o.paste(v, (j % 4 * 404, j // 4 * 244))
    o.save(B + "apercu_banniere.png"); atlas.save(B + "atlas_banniere.png")


if __name__ == "__main__":
    Image.new("RGBA", (256, 128)).save(B + "vide.png"); cgfx()
    if "apercu" in sys.argv: apercu()

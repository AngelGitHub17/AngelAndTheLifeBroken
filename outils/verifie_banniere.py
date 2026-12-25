#!/usr/bin/env python3
"""Relit une bannière (.cgfx) comme le fait le menu HOME et refuse ce qui l'a fait planter ou pourrait le faire.
Le menu dessine, pour chaque maillage : forme -> tous ses groupes -> la liste n° (maillage + 0x28) -> ses triangles."""
import struct, sys
def verifie(e):
    fautes = []; N = len(e)
    def g(q):
        if q % 4 or not 0 <= q <= N - 4: raise ValueError(f"lecture impossible en {q:#x}")
        return struct.unpack_from("<I", e, q)[0]
    def rel(q, vide=False):
        v = g(q); r = q + (v - (1 << 32) if v >> 31 else v)
        if not v and not vide: raise ValueError(f"adresse vide en {q:#x}")
        if v and not 0 <= r < N: raise ValueError(f"adresse {r:#x} hors du fichier, lue en {q:#x}")
        return r if v else None
    mot = lambda q: e[q:e.index(0, q)].decode()          # noqa: E731
    def dico(q):
        n = g(q); a = rel(q + 4); assert e[a:a + 4] == b"DICT" and g(a + 8) == n, f"dictionnaire {q:#x}"; r = [(mot(rel(a + 28 + 16 * k + 8)), rel(a + 28 + 16 * k + 12)) for k in range(n)]
        for nom, but in r:                                                                # la recherche par nom, comme sur console
            bit = lambda i: i // 8 < len(nom) and nom.encode()[i // 8] >> (i & 7) & 1          # noqa: E731
            p, c = a + 12, a + 12 + 16 * struct.unpack_from("<H", e, a + 16)[0]
            while g(p) > g(c): p, c = c, a + 12 + 16 * struct.unpack_from("<H", e, c + (6 if bit(g(c)) else 4))[0]
            assert mot(rel(c + 8)) == nom and rel(c + 12) == but, f"« {nom} » introuvable dans le dictionnaire"
        return r
    try:
        assert e[:4] == b"CGFX" and g(0xC) == N <= 0x80000, "taille"
        modeles = dico(0x1C); assert modeles[0][0] == "COMMON"; m = modeles[0][1]; assert e[m + 4:m + 8] == b"CMDL"
        sq = rel(m + 0xE0); os_ = dico(sq + 0x18); assert sorted(g(b + 8) for _, b in os_) == list(range(len(os_))), "numéros des os"
        for n, b in os_:
            assert mot(rel(b)) == n; pa = rel(b + 16, True)
            if pa: assert g(pa + 8) == g(b + 12), "parent"
            for d in (20, 24, 28): rel(b + d, True)
        nm, lm, nmat, nf, lf = g(m + 0xB4), rel(m + 0xB8), g(m + 0xBC), g(m + 0xC4), rel(m + 0xC8); tri = 0
        for k in range(nm):
            q = rel(lm + 4 * k); assert e[q + 4:q + 8] == b"SOBJ" and rel(q + 0x20) == m and g(q + 0x1C) < nmat and g(q + 0x18) < nf, f"maillage {k}"; f = rel(lf + 4 * g(q + 0x18)); rang = g(q + 0x28); rel(q + 0xC); rel(q + 0x70)
            assert g(f + 0x38) == 1; v = rel(rel(f + 0x3C)); assert g(v) == 0x40000002 and g(v + 0x24) == 20; ns = g(v + 0x14) // 20; assert rel(v + 0x18) + g(v + 0x14) <= N
            for a_ in range(g(v + 0x28)): assert g(rel(rel(v + 0x2C) + 4 * a_)) == 0x40000001
            for s in range(g(f + 0x2C)):
                s = rel(rel(f + 0x30) + 4 * s); assert all(g(rel(s + 4) + 4 * i) < len(os_) for i in range(g(s))) and g(s + 8) == 0, "os du groupe"
                if rang >= g(s + 12): raise ValueError(f"maillage {k} : liste n° {rang} demandée, il n'y en a que {g(s + 12)} (le plantage de la 0.13)")
                r = rel(rel(s + 16) + 4 * rang)
                for i in range(g(r)):
                    d = rel(rel(r + 4) + 4 * i); assert g(d) == 0x1403; n = g(d + 8) // 2; ix = struct.unpack_from(f"<{n}H", e, rel(d + 12)); assert n % 3 == 0 and max(ix) < ns, "numéro de sommet"; tri += n // 3
        gr = dict(dico(m + 0x28)); membres = dico(gr["SkeletalAnimation"] + 0x10); assert {n for n, _ in membres} == {n for n, _ in os_}, "os animables"
        a = dict(dico(0x1C + 72))["COMMON"]; assert e[a:a + 4] == b"CANM" and mot(rel(a + 12)) == "SkeletalAnimation"; nb = 0
        for n, b in dico(a + 24):
            assert n in dict(os_) and mot(rel(b + 4)) == n and g(b + 16) == 5; fl = g(b)
            for i, (mot_, bit) in enumerate(zip((5, 6, 7, 8, 9, 10, 12, 13, 14), (6, 7, 8, 9, 10, 11, 13, 14, 15))):
                if fl >> bit & 1 or fl >> bit + 10 & 1: continue
                c = rel(b + 4 * mot_); assert g(c + 16) == 1; s = rel(c + 20); assert g(s + 8) == 8; K = [struct.unpack_from("<4f", e, s + 20 + 16 * j) for j in range(g(s + 12))]; assert all(x[0] < y[0] for x, y in zip(K, K[1:])) and K[0][0] == 0 and K[-1][0] == struct.unpack_from("<f", e, s + 4)[0]; nb += 1
        print(f"bannière vérifiée : {nm} morceaux, {tri} triangles, {len(os_)} os, {nb} courbes, {N >> 10} Ko")
    except (AssertionError, ValueError, KeyError, struct.error) as x: fautes.append(f"{type(x).__name__} {x}")
    return fautes
if __name__ == "__main__":
    f = verifie(open(sys.argv[1], "rb").read()); print("\n".join(f)); sys.exit(bool(f))

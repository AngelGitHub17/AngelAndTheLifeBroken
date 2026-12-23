#!/usr/bin/env python3
"""v0.42 : place les souvenirs (histoire/souvenirs.txt) dans les cartes et écrit source/souvenirs.h.

Un souvenir est une petite étoile posée sur une case libre : marcher dessus joue la scène « sv_ID » et
lève le drapeau « sv_ID ». La ligne ajoutée à la carte : « si_pas sv_ID souvenir ID X Y ».
Les souvenirs suivent l'ordre du jeu. À relancer après un constructeur ou sculpter.py.
"""
import glob, hashlib, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, "outils")
from monde import BLOQUANT  # noqa: E402
LIEUX = [l.split() for l in """regles ecole_couloir|prison_nox prison_archives|grimoire brumevent_falaises|kael_famille brumevent_village|xavier_age brumevent_phare
leo_flammes cendrelune_sous_bois|noam_silence reflets_canaux|elina_choix sources_pres|soren_famille basalte_ponts|ange_ne basalte_belvedere
seth_foudre orages_champs|seth_etiquette orages_mesa|elior_protecteur remparts_ruelles|elior_absorber remparts_ronde_ouest|angel_elior_veste remparts_faubourg
nox_titre sablier_dunes|angel_petits_sorts sablier_oasis|angel_deux sablier_jardins|nox_ecole chateau_jardins|nox_liberte chateau_galerie_portraits
angel_ecrivain labo1_carnets|xavier_angel labo2_ponton|elior_defi labo3_hall|temps labo5_hall|nox_concentration dim1_port
elior_controle dim2_grande_clairiere|xavier_jugement dim3_champ|elior_cicatrices dim3_oasis_place|elior_ange_surnom dim4_chambre_tapis|elior_mere dim5_souvenir_hall
chaos_regen abysses_port_epaves|chaos_xavier glacebrume_sapiniere|freres glacebrume_foret_blanche|chaos_nox rouages_quartier_ateliers|leo_esprit lucioles_roseaux
noam_seth jungle_ruines|elior_leo jungle_riviere|leo_sourire canyons_mesa_basse|interdit canyons_os_geants|xavier_nox moisson_etang_saules|xavier_seth moisson_bois_roux|karia_dossiers masques_pont_lanternes|karia_cuisine masques_fontaine_masquee|kael_soren livres_rayon_droit|noam_leo livres_jardin_lecture""".replace("\n", "|").split("|")]
titres = dict(re.findall(r"^== svt_(\w+)\n(.+)$", open("histoire/souvenirs.txt", encoding="utf-8").read(), re.M))
assert set(titres) == {a for a, _ in LIEUX}, set(titres) ^ {a for a, _ in LIEUX}
for f in glob.glob("cartes/*.txt"):
    s = open(f, encoding="utf-8").read()
    t = re.sub(r"^si_pas sv_\w+ souvenir .*\n", "", s, flags=re.M)
    if t != s: open(f, "w", encoding="utf-8").write(t)
for ident, carte in LIEUX:
    f = "cartes/%s.txt" % carte
    if not os.path.exists(f):
        sys.exit("carte inconnue : %s — essayer : %s" % (carte, " ".join(sorted(os.path.basename(x)[:-4] for x in glob.glob("cartes/%s_*.txt" % carte.split("_")[0])))))
    s = open(f, encoding="utf-8").read()
    tete, g = s.split("== grille\n")
    g = [list(l) for l in g.rstrip("\n").split("\n")]
    pris, dep = set(), None
    for l in tete.split("\n"):
        n = [int(x) for x in re.findall(r"(?<=\s)\d+(?=\s|$)", l)] if l and l[0] != "#" else []
        for a, b in zip(n, n[1:]): pris |= {(a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
        m = re.match(r"entree \S+ (\d+) (\d+)", l)
        if m and not dep: dep = (int(m[1]), int(m[2]))
    vus, file = {dep: 0}, [dep]
    for (x, y) in file:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in vus and 0 <= q[1] < len(g) and 0 <= q[0] < len(g[q[1]]) and g[q[1]][q[0]] not in BLOQUANT: vus[q] = vus[x, y] + 1; file.append(q)
    cand = sorted(q for q in vus if q not in pris and g[q[1]][q[0]] in ",.f:mMk" and vus[q] > 5 and 0 < q[0] < len(g[0]) - 1 and 0 < q[1] < len(g) - 1)
    assert cand, carte
    loin = sorted(cand, key=lambda q: -vus[q])[:max(6, len(cand) // 3)]
    x, y = loin[int(hashlib.md5(ident.encode()).hexdigest(), 16) % len(loin)]
    open(f, "w", encoding="utf-8").write(tete.rstrip("\n") + "\nsi_pas sv_%s souvenir %s %d %d\n\n== grille\n" % (ident, ident, x, y) + "\n".join("".join(l) for l in g) + "\n")
with open("source/souvenirs.h", "w", encoding="utf-8") as h:
    h.write("// Généré par outils/souvenirs.py : les souvenirs, dans l'ordre du jeu\n#pragma once\n#define NB_SOUVENIRS %d\nstatic const struct { const char *id, *titre; } SOUVENIRS[NB_SOUVENIRS] = {\n" % len(LIEUX))
    for i, _ in LIEUX: h.write('    { "%s", "%s" },\n' % (i, titres[i]))
    h.write("};\n")
print("souvenirs :", len(LIEUX))

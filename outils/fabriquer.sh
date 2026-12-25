#!/bin/bash
# Fabrique tout ce que l'on publie, depuis une copie neuve du dépôt, et le range dans sortie/ :
#   AngelAndTheLifeBroken.nds, AngelAndTheLifeBroken.3dsx, et le .cia de NounoursStore.
# Le .cia est le jeu complet si « maj_natives » est à false dans paquet.json ou si base-<version>.json est dans le dépôt, sinon une mise à jour (seulement ce qui a changé).
set -euo pipefail
cd "$(dirname "$0")/.."
DEVKITARM=devkitpro/devkitarm@sha256:116afba8df8453961de2936ffab20dd441edf4d682856c1ec8b0e53d7ed0bbf5
V=$(sed -n 's/.*"Version \([0-9.]*\)".*/\1/p' source/jeu.h); N=AngelAndTheLifeBroken; [ -n "$V" ]
B=0; [ ! -f "base-$V.json" ] || B=1
rm -rf sortie "$N.nds"; mkdir -p sortie 3ds/build source/gen; rm -f 3ds/*.cia
echo "== Version $V"

echo "== DS"; make; [ -s "$N.nds" ]
[ "$(ls nitrofs/musique | wc -l)" -ge 70 ] || { echo "Il manque des musiques."; exit 1; }
echo "== 3DS"; python3 outils/romfs3ds.py
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/jeu" -w /jeu/3ds "$DEVKITARM" bash -c 'export PATH=$PATH:/opt/devkitpro/tools/bin:/opt/devkitpro/devkitARM/bin; make -j4'
if [ $B = 1 ]; then
    cp "base-$V.json" /tmp/base_voulue.json; python3 outils/cia3ds.py base
    # les fichiers doivent être exactement ceux notés dans le dépôt : les mises à jour s'appuieront dessus
    cmp "base-$V.json" /tmp/base_voulue.json || { python3 - "base-$V.json" <<'P'
import json, sys
a, b = (json.load(open(f))["fichiers"] for f in (sys.argv[1], "/tmp/base_voulue.json")); d = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)); print(len(d), "fichier(s) différent(s) :", *d[:40])
P
        cp /tmp/base_voulue.json "base-$V.json"; exit 1; }
else
    # une étape ratée laisserait des fichiers manquants : on ne publie pas un jeu à trous
    python3 - <<'P'
import glob, json, os, sys
b = max((json.load(open(f)) for f in glob.glob("base-*.json")), key=lambda x: x["numero"]); m = [f for f in b["fichiers"] if not os.path.exists("3ds/romfs/" + f)]
if m: sys.exit("Il manque %d fichier(s) du jeu : %s" % (len(m), ", ".join(m[:20])))
P
    # « maj_natives » à false dans paquet.json : toujours le jeu complet. Sur la vraie 3DS, une petite mise à jour s'installe mais la console lance encore l'ancien jeu.
    if ! python3 -c 'import json,sys; sys.exit(not json.load(open("paquet.json")).get("maj_natives", True))'; then python3 outils/cia3ds.py base
    else
    python3 outils/cia3ds.py maj; t=$(stat -c %s 3ds/$N-$V-maj.cia)
    [ $((t * 2)) -lt "$(du -sb 3ds/romfs | cut -f1)" ] || { echo "Cette mise à jour dépasse la moitié du jeu ($((t >> 20)) Mo) : il faut un nouveau jeu complet (python3 outils/cia3ds.py base, puis ajouter base-$V.json au dépôt)."; exit 1; }
    fi
fi
mv 3ds/$N-$V*.cia sortie/; cp "$N.nds" "3ds/$N.3dsx" sortie/; ls -l sortie

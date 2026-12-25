#!/bin/bash
# Prépare une machine Ubuntu 24.04 neuve (celle de GitHub) pour fabriquer le jeu. Toutes les versions sont figées :
# les musiques et les images doivent sortir identiques à l'octet près, sinon une petite mise à jour ferait 200 Mo.
# Déjà installés à part : Python 3.12 et Docker.
set -euo pipefail
S=${SUDO-sudo}; T=$(mktemp -d)
$S apt-get update -q
$S apt-get install -yq fluidsynth libfluidsynth3 musescore-general-soundfont ffmpeg fonts-dejavu cmake g++ make git gcc-arm-none-eabi binutils-arm-none-eabi xz-utils
python3 -m pip install -q numpy==2.5.3 pillow==13.0.0 scipy==1.18.1
# makerom et bannertool : les paquets et la bannière de la 3DS, compilés depuis une version précise de leurs sources
source_de() { git init -q "$T/$1"; git -C "$T/$1" fetch -q --depth 1 "https://github.com/$2" "$3"; git -C "$T/$1" checkout -q FETCH_HEAD; }
source_de ctr 3DSGuy/Project_CTR e8f5f529c54ff9b22a2491a480ffa69206bf7b19
make -s -C "$T/ctr/makerom" deps program >/dev/null 2>&1
source_de ban carstene1ns/3ds-bannertool 734d33be79fd3f8c29c6296158f06ac7c5ca9dcb
cmake -S "$T/ban" -B "$T/ban/b" -DCMAKE_BUILD_TYPE=Release >/dev/null; cmake --build "$T/ban/b" >/dev/null
$S install -m755 "$T/ctr/makerom/bin/makerom" "$(find "$T/ban/b" -type f -name bannertool | head -1)" "${OUTILS:-/usr/local/bin}/"
# BlocksDS 1.25.0 : la version DS, avec les réglages et la bibliothèque C qui ont servi aux essais sur console (voir opt/blocksds/LISEZMOI.txt)
[ -d /opt/blocksds/core ] || $S tar x -J -C / -f "$(dirname "$0")/blocksds-1.25.0.tar.xz"
$S ln -sf /opt/picolibc/picolibc.specs "$(dirname "$(arm-none-eabi-gcc -print-libgcc-file-name)")/picolibc.specs"
rm -rf "$T"

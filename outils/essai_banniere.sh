#!/bin/bash
# Mini-application « Test bannière » : pour essayer la bannière animée dans le vrai menu HOME sans toucher au jeu.
# Son identifiant est à part (0xA7E41). Résultat : 3ds/build/essai/TestBanniereLifeBroken-<version>.cia
set -euo pipefail
cd "$(dirname "$0")/.."; E=3ds/build/essai; mkdir -p $E/romfs; V=${1:-1.0}
python3 outils/banniere_animee.py apercu tour; python3 outils/verifie_banniere.py 3ds/build/banniere.cgfx
cat > $E/essai.c <<'C'
#include <3ds.h>
#include <stdio.h>
int main(void)
{
    PrintConsole h, b; gfxInitDefault(); consoleInit(GFX_TOP, &h); consoleInit(GFX_BOTTOM, &b);
    consoleSelect(&h); printf("\x1b[10;8HTest de la banniere animee\x1b[12;8HAngel and The Life Broken\x1b[15;8HLe menu HOME n'a pas plante !");
    consoleSelect(&b); printf("\x1b[14;6HSTART : revenir au menu HOME");
    while (aptMainLoop()) { hidScanInput(); if (hidKeysDown() & KEY_START) break; gfxFlushBuffers(); gfxSwapBuffers(); gspWaitForVBlank(); }
    gfxExit(); return 0;
}
C
echo essai > $E/romfs/essai.txt; sed -e 's/0xA7E1B/0xA7E41/' -e 's/AngelLifeBroken/TestBanniereLB/' -e 's/CTR-P-ANGL/CTR-P-ALBT/' 3ds/jeu.rsf > $E/essai.rsf; grep -q 0xA7E41 $E/essai.rsf
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/jeu" -w /jeu/$E devkitpro/devkitarm bash -c 'D=/opt/devkitpro; $D/devkitARM/bin/arm-none-eabi-gcc -march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft -O2 -D__3DS__ -I$D/libctru/include essai.c -specs=3dsx.specs -L$D/libctru/lib -lctru -lm -o essai.elf; $D/tools/bin/smdhtool --create "Test banniere LB" "Test de la banniere animee - Life Broken" "NounoursCorp - DidiKaria" ../../icone.png essai.smdh'
bannertool makebanner -ci 3ds/build/banniere.cgfx -a 3ds/banniere.wav -o $E/essai.bnr
echo '{"nom": "TestBanniereLifeBroken", "elf": "essai.elf", "rsf": "essai.rsf", "romfs": "romfs", "icone": "essai.smdh", "banniere": "essai.bnr", "sortie": "."}' > $E/paquet.json
python3 outils/paquet3ds.py base "$V" $E/paquet.json

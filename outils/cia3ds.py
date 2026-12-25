#!/usr/bin/env python3
"""Version 3DS : la bannière du menu HOME (scène en volume et son, tirés du jeu) puis le .cia. Il faut bannertool et makerom dans le PATH, et le jeu déjà compilé (make -C 3ds)."""
import os
import re
import struct
import subprocess
import wave

from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = R + "/3ds/"; B = D + "build/"
MUSIQUE = "titre"


def decoder(nom, secondes):
    """Le début d'une musique du jeu (ADPCM par blocs de 1024 octets, 24000 Hz)."""
    pas = [int(x) for x in re.search(r"PAS\[89\] = \{([^}]*)", open(R + "/source/flux.arm.c").read())[1].split(",") if x.strip()]
    d = open(R + "/nitrofs/musique/%s.son" % nom, "rb").read(); o = []
    for p in range(0, len(d) - 1023, 1024):
        b = d[p:p + 1024]; x = struct.unpack("<h", b[:2])[0]; i = min(88, b[2]); o.append(x)
        for k in range(127):
            for y in b[8 + k * 8:12 + k * 8]:
                for q in (y & 15, y >> 4):
                    s = pas[i]; e = (s >> 3) + (s if q & 4 else 0) + (s >> 1 if q & 2 else 0) + (s >> 2 if q & 1 else 0)
                    x = max(-32768, min(32767, x - e if q & 8 else x + e)); i = max(0, min(88, i + (-1 if q & 7 < 4 else ((q & 7) - 3) * 2))); o.append(x)
        if len(o) > secondes * 24000: break
    return o[:int(secondes * 24000)]


son = decoder(MUSIQUE, 2.9); n = len(son); f = 12000
son = [int(v * min(1, k / 600, (n - k) / f)) for k, v in enumerate(son)]
w = wave.open(B + "banniere.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(struct.pack("<%dh" % n, *son)); w.close()

import banniere3ds                                    # noqa: E402 (la scène en volume)

Image.new("RGBA", (256, 128)).save(B + "vide.png"); banniere3ds.cgfx()
V = re.search(r'"Version (\d+)\.(\d+)"', open(R + "/source/jeu.h", encoding="utf-8").read())
subprocess.check_call(["bannertool", "makebanner", "-ci", B + "banniere.cgfx", "-a", B + "banniere.wav", "-o", B + "banniere.bnr"])
subprocess.check_call(["makerom", "-f", "cia", "-target", "t", "-exefslogo", "-o", "AngelAndTheLifeBroken.cia", "-elf", "build/AngelAndTheLifeBroken.elf", "-rsf", "jeu.rsf",
                       "-icon", "AngelAndTheLifeBroken.smdh", "-banner", "build/banniere.bnr", "-major", V[1], "-minor", str(int(V[2]) // 10), "-micro", str(int(V[2]) % 10)], cwd=D)
print("cia :", os.path.getsize(D + "AngelAndTheLifeBroken.cia") >> 20, "Mo")

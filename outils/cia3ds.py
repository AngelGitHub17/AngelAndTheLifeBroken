#!/usr/bin/env python3
"""Version 3DS : la bannière du menu HOME (image et son, tirés du jeu) puis le .cia. Il faut bannertool et makerom dans le PATH, et le jeu déjà compilé (make -C 3ds)."""
import os
import re
import struct
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFont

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

G = 4; im = Image.new("RGBA", (256 * G, 128 * G)); d = ImageDraw.Draw(im)
d.rounded_rectangle([2 * G, 2 * G, 254 * G, 126 * G], 14 * G, fill=(24, 18, 46, 255), outline=(236, 200, 110, 255), width=2 * G)
logo = Image.open(R + "/graphismes/logo_icone.png").convert("RGBA").resize((84 * G, 84 * G), Image.NEAREST); im.alpha_composite(logo, (12 * G, 22 * G))
P = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
for t, y, c, h in (("Angel", 26, (150, 200, 255, 255), 30), ("and The", 60, (240, 236, 250, 255), 13), ("Life Broken", 78, (236, 200, 110, 255), 20)):
    d.text((174 * G, y * G), t, font=ImageFont.truetype(P, h * G), fill=c, anchor="ma")
im.resize((256, 128), Image.LANCZOS).save(B + "banniere.png")
V = re.search(r'"Version (\d+)\.(\d+)"', open(R + "/source/jeu.h", encoding="utf-8").read())
subprocess.check_call(["bannertool", "makebanner", "-i", B + "banniere.png", "-a", B + "banniere.wav", "-o", B + "banniere.bnr"])
subprocess.check_call(["makerom", "-f", "cia", "-target", "t", "-exefslogo", "-o", "AngelAndTheLifeBroken.cia", "-elf", "build/AngelAndTheLifeBroken.elf", "-rsf", "jeu.rsf",
                       "-icon", "AngelAndTheLifeBroken.smdh", "-banner", "build/banniere.bnr", "-major", V[1], "-minor", str(int(V[2]) // 10), "-micro", str(int(V[2]) % 10)], cwd=D)
print("cia :", os.path.getsize(D + "AngelAndTheLifeBroken.cia") >> 20, "Mo")

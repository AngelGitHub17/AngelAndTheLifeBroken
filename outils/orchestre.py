#!/usr/bin/env python3
"""v0.46 : joue les partitions de musiques.py avec de vrais instruments enregistrés (banque libre
« MuseScore General », licence MIT, lue par FluidSynth), ajoute la salle de concert, puis écrit le
fichier compressé que la console lit en continu (nitrofs/musique/NOM.son).

Il faut : apt install fluidsynth musescore-general-soundfont ffmpeg ; pip install numpy scipy
"""
import ctypes
import ctypes.util
import os
import subprocess
import tempfile
import wave

import numpy as np

BANQUES = ("/usr/share/sounds/sf3/MuseScore_General_Full.sf3", "/usr/share/sounds/sf3/MuseScore_General.sf3")
FS = 48000                     # calcul
TAUX = 24000                   # console
BLOC, ECH = 1024, 1017         # un bloc compressé (deux voies) et le nombre d'échantillons qu'il contient

# nom : (banque, instrument, place gauche-droite 0..127, force, genre, octave)
#   genre : « tenu » (souffle et archet, le son enfle), « bref » (archet court), « sonne » (résonne jusqu'à l'accord suivant), « libre »
INSTRUMENTS = dict(
    piano=(8, 0, 58, 1.0, "sonne"), boite=(0, 10, 70, .95, "libre"), celesta=(0, 8, 76, .9, "libre"), glock=(0, 9, 80, .55, "libre"),
    glas=(8, 14, 50, .7, "libre"), cloches=(0, 14, 84, .6, "libre"), harpe=(0, 46, 84, 1.0, "sonne"), guitare=(0, 24, 42, 1.0, "sonne"), guitare2=(0, 25, 88, .75, "sonne"),
    pizz=(0, 45, 74, 1.05, "libre"), marimba=(0, 12, 48, 1.1, "libre"), xylophone=(0, 13, 80, .6, "libre"), vibraphone=(0, 11, 50, .9, "sonne"), kalimba=(0, 108, 84, 1.0, "libre"),
    flute=(0, 73, 56, 1.0, "tenu"), piccolo=(0, 72, 60, .6, "tenu"), clarinette=(0, 71, 74, .95, "tenu"), hautbois=(0, 68, 66, .85, "tenu"), basson=(0, 70, 78, .9, "tenu"), coranglais=(0, 69, 70, .9, "tenu"),
    flutepan=(0, 75, 54, .95, "tenu"), violon=(20, 49, 46, 1.0, "tenu"), violonseul=(8, 40, 52, .95, "tenu"), violons2=(25, 49, 54, .85, "tenu"), alto=(0, 41, 72, .8, "tenu"), violoncelle=(0, 42, 80, 1.0, "tenu"),
    cordes=(0, 49, 64, .9, "tenu"), vives=(0, 48, 60, 1.0, "bref"), violonsvifs=(20, 48, 44, 1.0, "bref"), tremolo=(0, 44, 64, .7, "tenu"),
    choeur=(0, 52, 64, .95, "tenu"), ouh=(0, 53, 64, .9, "tenu"), orgue=(0, 19, 64, .75, "tenu"), clavecin=(0, 6, 60, .6, "libre"), accordeon=(8, 21, 56, .75, "tenu"),
    cor=(0, 60, 44, .95, "tenu"), trompette=(0, 56, 76, .78, "tenu"), trombone=(0, 57, 84, .8, "tenu"), cuivres=(0, 61, 74, .75, "tenu"), tuba=(0, 58, 80, .8, "tenu"),
    basse=(0, 32, 64, 1.0, "libre"), contrebasse=(50, 49, 80, 1.05, "tenu"), bassepizz=(50, 45, 78, 1.1, "libre"), nappe=(0, 89, 64, .6, "tenu"),
    koto=(0, 107, 74, 1.0, "sonne"), souffle=(0, 77, 54, .95, "tenu"),      # v0.48
    taiko=(0, 116, 60, .9, "coup"), timbale=(0, 47, 70, 1.0, "coup"), grossecaisse=(8, 116, 64, 1.0, "coup"),
)
# batterie et petites percussions : (jeu, note, place, force)
FRAPPES = dict(kick=(0, 36, .9), snare=(0, 38, .75), hat=(0, 42, .5), ouvert=(0, 46, .45), shaker=(0, 82, .5), tambourin=(0, 54, .5), bois=(0, 76, .5), tom=(0, 45, .8),
               cymbale=(0, 49, .6), triangle=(0, 81, .5), balai=(40, 40, .55), caisse=(48, 40, .7), claves=(0, 75, .45), conga=(0, 63, .7), conga2=(0, 64, .75), castagnettes=(0, 85, .55))


def disponible():
    return next((b for b in BANQUES if os.path.exists(b)), None) if ctypes.util.find_library("fluidsynth") else None


class Synthe:
    def __init__(self, canaux):
        L = self.L = ctypes.CDLL(ctypes.util.find_library("fluidsynth"))
        for f in ("new_fluid_settings", "new_fluid_synth"): getattr(L, f).restype = ctypes.c_void_p
        P, I, C, D = ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_double
        L.new_fluid_synth.argtypes = [P]; L.fluid_settings_setnum.argtypes = [P, C, D]; L.fluid_settings_setint.argtypes = [P, C, I]
        L.fluid_synth_sfload.argtypes = [P, C, I]; L.fluid_synth_program_select.argtypes = [P, I, I, I, I]
        L.fluid_synth_cc.argtypes = [P, I, I, I]; L.fluid_synth_noteon.argtypes = [P, I, I, I]; L.fluid_synth_noteoff.argtypes = [P, I, I]
        L.fluid_synth_write_float.argtypes = [P, I, P, I, I, P, I, I]; L.delete_fluid_synth.argtypes = [P]; L.delete_fluid_settings.argtypes = [P]
        L.fluid_synth_set_channel_type.argtypes = [P, I, I]; L.fluid_synth_system_reset.argtypes = [P]
        L.fluid_set_log_function(2, None, None); L.fluid_set_log_function(3, None, None)
        s = self.s = L.new_fluid_settings()
        L.fluid_settings_setnum(s, b"synth.sample-rate", FS); L.fluid_settings_setnum(s, b"synth.gain", .35)
        for k, v in ((b"synth.midi-channels", (canaux + 15) // 16 * 16), (b"synth.polyphony", 1024), (b"synth.reverb.active", 0), (b"synth.chorus.active", 0), (b"synth.cpu-cores", 2)): L.fluid_settings_setint(s, k, v)
        self.f = L.new_fluid_synth(s)
        self.sf = L.fluid_synth_sfload(self.f, disponible().encode(), 1)

    def choisir(self, c, banque, prog, place):
        self.L.fluid_synth_set_channel_type(self.f, c, 1 if banque == 128 else 0)
        assert self.L.fluid_synth_program_select(self.f, c, self.sf, banque, prog) == 0, (banque, prog)
        self.L.fluid_synth_cc(self.f, c, 10, place); self.L.fluid_synth_cc(self.f, c, 7, 100)

    def jouer(self, ev, n):
        """ev : [(instant en échantillons, ordre, fonction, arguments)]"""
        x = np.zeros((n, 2), np.float32); p = 0; b = x.ctypes.data
        def avance(q):
            nonlocal p
            if q > p: self.L.fluid_synth_write_float(self.f, q - p, b + p * 8, 0, 2, b + p * 8, 1, 2); p = q
        for t, _, quoi, a in sorted(ev, key=lambda e: e[:2]):
            t = min(n, max(0, t)) // 64 * 64
            avance(t)
            getattr(self.L, "fluid_synth_" + quoi)(self.f, *a)
        avance(n)
        return x

    def fermer(self): self.L.delete_fluid_synth(self.f); self.L.delete_fluid_settings(self.s)


def salle(x, duree, dose):
    """La résonance d'une salle : deux réponses de bruit différentes à gauche et à droite, qui s'assombrissent."""
    from scipy.signal import fftconvolve, butter, sosfilt
    r = np.random.default_rng(7); n = int(duree * 1.1 * FS); t = np.arange(n) / FS
    ir = np.zeros((n, 2))
    for bas, haut, d in ((120, 700, 1.0), (700, 2800, .8), (2800, 9000, .42)):
        sos = butter(2, (bas, haut), "band", fs=FS, output="sos")
        ir += sosfilt(sos, r.standard_normal((n, 2)), axis=0) * np.exp(-6.9 * t / (duree * d))[:, None]
    ir *= np.minimum(1, t / .012)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
    ir = np.concatenate([np.zeros((int(.018 * FS), 2)), ir])
    m = x.mean(1, keepdims=True); e = .55 * x + .45 * m
    return x + dose * np.stack([fftconvolve(e[:, k], ir[:, k])[:len(x)] for k in (0, 1)], 1)


# équilibre, en décibels par rapport au chant
ROLES = dict(chant=0, tierce=-1, nappe=-1, arpege=-5, accords=-5, basse=-3, rythme=-7)


def puissance(y, fs):
    """Force perçue (graves et aigus extrêmes comptent moins), mesurée seulement quand ça joue."""
    from scipy.signal import butter, sosfilt
    k = (sosfilt(butter(1, (110, 6000), "band", fs=fs, output="sos"), y, axis=0) ** 2).mean(1)
    q = fs // 10; e = k[:len(k) // q * q].reshape(-1, q).mean(1)
    return float(np.sqrt(e[e > np.percentile(e, 98) * .12].mean()) + 1e-9)


def rendre(morceau, rng):
    """Interprète un morceau : phrasé, nuances, petites imprécisions humaines ; renvoie une boucle parfaite à 24 kHz."""
    from scipy.signal import resample_poly, butter, sosfilt
    M = morceau; L = M.tours * M.nb * M.m
    pas = 60 / M.bpm / 4
    dur = np.full(L, pas)                                                    # on respire à la fin des phrases
    if M.souple:
        for k in range(8 * M.m, L + 1, 8 * M.m):
            for i in range(M.m // 2): dur[k - M.m // 2 + i] *= 1 + M.souple * (i + 1) / (M.m // 2)
    T = dur.sum(); nblocs = max(1, round(T * TAUX / ECH)); dur *= nblocs * ECH / TAUX / T
    temps = np.concatenate([[0], np.cumsum(dur)]); T = temps[-1]
    inst = lambda l: float(np.interp(l, np.arange(L + 1), temps))            # noqa: E731
    parties = M.parties
    n = int(round(T * FS)); x = np.zeros((2 * n, 2))
    S = Synthe(16)                                                           # la banque n'est lue qu'une fois
    for P in parties:
        if not P["notes"]: continue
        S.L.fluid_synth_system_reset(S.f); c = 0; ev = []; ev_c = []
        if P["ins"] in FRAPPES:
            jeu, note, force = FRAPPES[P["ins"]]; S.choisir(c, 128, jeu, 64)
            for (l, d, h, v) in P["notes"]:
                t = inst(l) + rng.normal(0, .003)
                ev_c += [(t, 1, "noteon", (c, note + (h if h < 12 else 0), int(np.clip(v * 1.9 * force + rng.normal(0, 4), 8, 127)))), (t + .4, 0, "noteoff", (c, note + (h if h < 12 else 0)))]
        else:
            bq, pr, place, force, genre = INSTRUMENTS[P["ins"]]; S.choisir(c, bq, pr, place)
            N = sorted(P["notes"]); fins = sorted({n[0] for n in N}) + [L]
            hs = [n[2] for n in N]; bas, haut = min(hs), max(hs) + 1
            for (l, d, h, v) in N:
                t = max(0, inst(l) + rng.normal(0, .007) + P["retard"]); f = inst(min(L, l + d))
                vel = v * 1.55 * force * (.9 + .2 * (h - bas) / (haut - bas)) + rng.normal(0, 3)
                if genre == "tenu": f += .05 if d < 8 else .02
                elif genre == "bref": f = t + min(f - t, .16) * .9; vel += 12 if l % 4 == 0 else 0
                elif genre == "sonne": f = inst(min(L, (l // M.m + 1) * M.m)) + .08
                elif genre == "libre": f = max(f, t + .5)
                else: f = t + 1.5
                ev_c += [(t, 1, "noteon", (c, h, int(np.clip(vel, 12, 127)))), (f, 0, "noteoff", (c, h))]
            if genre == "tenu":                                              # l'archet et le souffle enflent puis retombent
                debut = {}
                for (l, d, h, v) in N: debut[l] = max(d, debut.get(l, 0))
                for l, d in debut.items():
                    a, b = inst(l), inst(min(L, l + d)); r = b - a
                    if r < .35: ev_c.append((a - .001, 0, "cc", (c, 11, 112))); continue
                    for q, e in ((0, 96), (.15, 104), (.35, 116), (.55, 122), (.75, 114), (.92, 100)): ev_c.append((a + q * r, 0, "cc", (c, 11, e)))
                if len(debut) and M.vibre: ev_c.append((0, 0, "cc", (c, 1, 18)))
        for (t, o, q, a) in ev_c:                                             # deux passages : on garde le second
            ev += [(int(t * FS), o, q, a), (int((t + T) * FS), o, q, a)]
        y = S.jouer(ev, 2 * n + 64)[:2 * n].astype(np.float64)
        force = np.mean([q[3] for q in P["notes"]])                          # chaque pupitre au niveau voulu par la partition
        x += y * 10 ** ((32 * np.log10(force / 58) + ROLES[P["role"]]) / 20) * .1 / puissance(y[n:], FS)
    S.fermer(); f = int(.03 * FS)
    x = sosfilt(butter(2, 45, "high", fs=FS, output="sos"), x, axis=0)
    x = salle(x, M.salle[0], M.salle[1])
    y = x[n:2 * n].copy(); g = np.linspace(0, 1, f)[:, None]
    y[-f:] = y[-f:] * (1 - g) + x[n - f:n] * g                                # raccord exact avec le début
    y = resample_poly(np.concatenate([y[-4800:], y, y[:4800]]), 1, 2, axis=0)[2400:-2400]
    e = puissance(y, TAUX)
    y *= M.niveau / e
    s = .7; a = np.abs(y); y = np.where(a > s, np.sign(y) * (s + (.97 - s) * np.tanh((a - s) / (.97 - s))), y)   # crêtes adoucies
    assert len(y) == nblocs * ECH, (len(y), nblocs * ECH)
    return y


def ecrire_wav(chemin, y, taux=TAUX):
    with wave.open(chemin, "wb") as w:
        w.setnchannels(y.shape[1]); w.setsampwidth(2); w.setframerate(taux)
        w.writeframes((np.clip(y, -1, 1) * 32700).astype("<i2").tobytes())


def ecrire_son(chemin, y):
    """Blocs ADPCM IMA de 1024 octets : chaque bloc se lit seul (reprise après un combat, retour au début)."""
    with tempfile.TemporaryDirectory() as d:
        ecrire_wav(d + "/a.wav", y)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", d + "/a.wav", "-c:a", "adpcm_ima_wav", "-block_size", str(BLOC), d + "/b.wav"], check=True)
        b = open(d + "/b.wav", "rb").read()
    p = 12
    while b[p:p + 4] != b"data": p += 8 + int.from_bytes(b[p + 4:p + 8], "little") + (int.from_bytes(b[p + 4:p + 8], "little") & 1)
    t = len(y) // ECH * BLOC; data = b[p + 8:p + 8 + t]
    assert len(data) == t, (len(data), t)
    open(chemin, "wb").write(data)
    return t

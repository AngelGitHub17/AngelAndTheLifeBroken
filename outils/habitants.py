#!/usr/bin/env python3
"""v0.42 : donne à chaque habitant des cartes le personnage qui va avec son nom.

Les listes de noms sont dans source/ui.c (H_ENFANT, H_ANCIEN...) ; le nom est celui qui parle dans la
scène du personnage. À relancer après un constructeur. Les personnages non génériques ne changent pas.
"""
import glob, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ui = open("source/ui.c", encoding="utf-8").read()
L = {k: [m for m in re.search(r'H_%s = "([^"]+)"' % k, ui)[1].split("|") if m] for k in ("ENFANT", "ANCIENNE", "ANCIEN", "FEMME", "HOMME")}
P = {"ENFANT": "P_ENFANT", "ANCIENNE": "P_ANCIENNE", "ANCIEN": "P_ANCIEN", "FEMME": "P_HABITANTE", "HOMME": "P_HOMME"}
connus = set(re.findall(r'\{ "([^"]+)", P_HABITANT \}', ui))
scenes = {}
for f in glob.glob("histoire/*.txt"):
    for b in re.split(r"^== ", open(f, encoding="utf-8").read(), flags=re.M)[1:]:
        t, _, corps = b.partition("\n")
        scenes[t.strip()] = [n.split("|")[0] for n in re.findall(r"^\[([^\]]+)\]", corps, re.M)]
ev = {}
for b in re.split(r"^== ", open("cartes/evenements.txt", encoding="utf-8").read(), flags=re.M)[1:]:
    t, _, corps = b.partition("\n")
    ev[t.strip()] = re.findall(r"^dialogue(?:_selon \S+)? (\S+)", corps, re.M)
n = 0
for f in glob.glob("cartes/*.txt"):
    s = open(f, encoding="utf-8").read()
    def r(m):
        global n
        ss = [m[4]] if m[3] == "parler" else ev.get(m[4], [])
        for sc in ss:
            for nom in scenes.get(sc, []):
                if nom not in connus: continue
                for k in ("ENFANT", "ANCIENNE", "ANCIEN", "FEMME", "HOMME"):
                    if any(nom.startswith(x) for x in L[k]):
                        n += 1
                        return m[1] + P[k] + m[2] + m[3] + " " + m[4]
                return m[0]
        return m[0]
    t = re.sub(r"^((?:si\S* \S+ )*pnj \S+ )P_\w*(?:HABITANT|HABITANTE|HOMME|ANCIEN|ANCIENNE|ENFANT)( \d+ \d+ \w+ )(parler|evenement) (\S+)", r, s, flags=re.M)
    if t != s: open(f, "w", encoding="utf-8").write(t)
print("habitants :", n, "personnages")

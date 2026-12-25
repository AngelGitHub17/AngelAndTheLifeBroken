#!/usr/bin/env python3
"""paquet3ds.py : fabrique le jeu complet et ses mises à jour natives pour Nintendo 3DS (homebrew).

  python3 paquet3ds.py base 1.0 paquet.json     -> MonJeu-1.0.cia, et base-1.0.json à garder dans le dépôt
  python3 paquet3ds.py maj  1.1 paquet.json     -> MonJeu-1.1-maj.cia, avec seulement les fichiers changés depuis la base

paquet.json : {"nom":"MonJeu", "elf":"build/jeu.elf", "rsf":"cia/jeu.rsf", "romfs":"romfs",
               "icone":"build/icone.icn", "banniere":"build/banniere.bnr", "sortie":"build"}
Il faut makerom dans le PATH (ou MAKEROM=/chemin/makerom)."""
import glob, hashlib, json, os, re, shutil, struct, subprocess, sys, tempfile

def numero(version):
    """1.2 ou 1.2.3 -> 10000 + 1000*majeur + 10*mineur + correctif. Toujours plus grand que les anciens paquets."""
    m = re.fullmatch(r'(\d+)\.(\d+)(?:\.(\d))?', version)
    if not m or int(m[1]) > 54 or int(m[2]) > 99: sys.exit('Version attendue : 1.2 ou 1.2.3 (mineur 99 maximum, correctif 9 maximum).')
    return 10000 + 1000 * int(m[1]) + 10 * int(m[2]) + int(m[3] or 0)

def fichiers(d):
    r = {}
    for b, _, fs in os.walk(d):
        for f in fs: p = os.path.join(b, f); r[os.path.relpath(p, d).replace(os.sep, '/')] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return r

def remplacer(texte, bloc, cle, valeur):
    """Pose « cle: valeur » dans un bloc du .rsf, qu'elle existe déjà ou non."""
    lignes, dans, fait, o = texte.splitlines(), False, False, []
    for l in lignes:
        if re.match(r'\S', l):
            if dans and not fait: o.append(f'  {cle}: {valeur}'); fait = True
            dans = l.strip().startswith(bloc + ':')
        elif dans and re.match(rf'\s+{cle}\s*:', l):
            if fait: continue
            l = re.match(r'\s+', l)[0] + f'{cle}: {valeur}'; fait = True
        o.append(l)
    if not fait: o += ([] if dans else [bloc + ':']) + [f'  {cle}: {valeur}']
    return '\n'.join(o) + '\n'

def position(b):
    al = lambda x: (x + 63) & ~63; h, = struct.unpack_from('<I', b, 0); c, t, m = struct.unpack_from('<III', b, 8)
    ticket = al(h) + al(c); tmd = ticket + al(t); return ticket, tmd, tmd + al(m)

def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ('base', 'maj'): sys.exit(__doc__)
    genre, version, conf = sys.argv[1:]; n = numero(version); P = json.load(open(conf)); os.chdir(os.path.dirname(os.path.abspath(conf)))
    rsf = open(P['rsf']).read(); u = re.search(r'^\s+UniqueId\s*:\s*(\S+)', rsf, re.M)
    if not u: sys.exit('UniqueId introuvable dans le .rsf.')
    bas = int(u[1], 0) << 8; actuels = fichiers(P['romfs']); tmp = tempfile.mkdtemp(); romfs = os.path.abspath(P['romfs']); sortie = P.get('sortie', '.')
    if genre == 'maj':
        bases = [json.load(open(f)) for f in glob.glob('base-*.json')]
        if not bases: sys.exit("Aucun base-*.json : fabrique d'abord le jeu complet avec « base ».")
        base = max(bases, key=lambda x: x['numero'])
        if base['id'] != f'{bas:08X}': sys.exit("L'UniqueId du .rsf n'est plus celui du jeu de base : une mise à jour doit garder le même.")
        if n <= base['numero']: sys.exit(f"La version doit être supérieure à la base ({base['version']}).")
        romfs = os.path.join(tmp, 'romfs'); os.makedirs(romfs); change = [f for f, h in actuels.items() if base['fichiers'].get(f) != h]; perdus = sorted(set(base['fichiers']) - set(actuels))
        for f in change: d = os.path.join(romfs, f); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(os.path.join(P['romfs'], f), d)
        open(os.path.join(romfs, 'version-maj.txt'), 'w').write(version)                       # le romfs d'une mise à jour n'est jamais vide
        print(f"Depuis la base {base['version']} : {len(change)} fichier(s) sur {len(actuels)}, plus le programme."); [print('  +', f) for f in sorted(change)[:40]]
        if perdus: print('  Note : retirés du projet, mais toujours lisibles dans le jeu de base :', ', '.join(perdus[:10]))
        rsf = remplacer(rsf, 'TitleInfo', 'Category', 'Patch')
        rsf = remplacer(rsf, 'TitleInfo', 'TargetCategory', 'Application')                     # le programme garde l'identité du jeu
        rsf = remplacer(rsf, 'SystemControlInfo', 'JumpId', f'0x00040000{bas:08X}')
    rsf = remplacer(rsf, 'RomFs', 'RootPath', json.dumps(romfs)); r = os.path.join(tmp, 'p.rsf'); open(r, 'w').write(rsf)
    cia = os.path.join(sortie, f"{P['nom']}-{version}{'-maj' if genre == 'maj' else ''}.cia"); os.makedirs(sortie, exist_ok=True)
    subprocess.run([os.environ.get('MAKEROM', 'makerom'), '-f', 'cia', '-target', 't', '-exefslogo', '-o', cia, '-elf', P['elf'], '-rsf', r, '-icon', P['icone'], '-banner', P['banniere']], check=True)
    b = bytearray(open(cia, 'rb').read()); ticket, tmd, contenu = position(b)
    struct.pack_into('>H', b, ticket + 0x1E6, n); struct.pack_into('>H', b, tmd + 0x1DC, n); open(cia, 'wb').write(b)      # makerom perd le numéro mineur : on l'écrit nous-mêmes
    # relecture : c'est ce que la console verra
    haut = 0x0004000E if genre == 'maj' else 0x00040000; veut = haut << 32 | bas; jeu = 0x00040000 << 32 | bas
    lu = dict(ticket=struct.unpack_from('>Q', b, ticket + 0x1DC)[0], tmd=struct.unpack_from('>Q', b, tmd + 0x18C)[0], ncch=struct.unpack_from('<Q', b, contenu + 0x118)[0])
    prog = struct.unpack_from('<Q', b, contenu + 0x400)[0]
    if any(v != veut for v in lu.values()) or prog != jeu: sys.exit(f'Paquet incorrect : {lu} programme {prog:016X}')
    if genre == 'base': json.dump({'version': version, 'numero': n, 'id': f'{bas:08X}', 'fichiers': actuels}, open(f'base-{version}.json', 'w'), indent=1, sort_keys=True); print(f'base-{version}.json : à garder dans le dépôt, il servira aux mises à jour.')
    shutil.rmtree(tmp); print(f'{cia} : {len(b) / 1e6:.1f} Mo, identifiant {veut:016X}, numéro {n}')
main()

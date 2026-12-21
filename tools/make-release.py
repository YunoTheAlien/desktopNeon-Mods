"""Lays out release/ for a capri-mods release from index.json and tree.json: each mod file under its own name, every
other file as <folder>-<name>, and mods-tree.json (the tree with the release's tag) and mods-index.json beside them.
Capri's Browse mods reads the latest release's two lists and fetches each file from the release they name.
mods-trusted.txt lists our own mods (the folders named in OURS) by id and hash; signed with our key, Capri runs them
without asking. Give the key to sign it; unsigned, Capri trusts none of it.

python -I tools/make-release.py <tag> [<key>]      (run from the folder's top after make-index.py and make-tree.py)
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

# Ours by folder, never by a mod's own author line, which anyone sending one in can write.
OURS = {'block-placer', 'neoni-house', 'neoni-town', 'dragon-story', 'circuit-designer', 'capri-screensaver', 'capri-tamagotchi', 'grammar', 'mapmaker', 'neoni', 'screensaver', 'tamagotchi'}
# Others' mods DesktopNeon's makers checked and a new install lays as starters: signed too, so they go in without asking,
# as they did when DesktopNeon carried them.
CHECKED = {'startup-intros'}


def main(argv):
    if len(argv) not in (2, 3) or not re.match(r'^v\d{1,6}(\.\d{1,6}){1,3}$', argv[1]):
        print(__doc__)
        return 2
    tag = argv[1]
    index = json.load(open('index.json', encoding='utf-8'))
    tree = json.load(open('tree.json', encoding='utf-8'))
    files = {row['folder']: row['file'] for row in index['mods']}
    out = 'release'
    if os.path.exists(out):
        raise SystemExit('Use a fresh staging folder without an existing release/')
    paths = {row['path'] for row in tree['tree']}
    for folder, name in files.items():
        if 'mods/' + folder + '/' + name not in paths:
            raise SystemExit('Missing listing in tree for ' + folder)
    for row in tree['tree']:
        path = row['path']
        parts = path.split('/')
        if len(parts) != 3 or parts[0] != 'mods' or any(
                p in ('', '.', '..') or '\\' in p or ':' in p for p in parts):
            raise SystemExit('Invalid mod path ' + path)
        if not os.path.isfile(path) or os.path.getsize(path) != row['size']:
            raise SystemExit('Missing or changed release file ' + path)
        blob = hashlib.sha1(b'blob ' + str(row['size']).encode() + b'\0')
        with open(path, 'rb') as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                blob.update(chunk)
        if blob.hexdigest() != row['sha']:
            raise SystemExit('Hash mismatch for ' + path)
    os.makedirs(out)
    names = set()
    for row in tree['tree']:
        parts = row['path'].split('/')
        if len(parts) != 3 or parts[0] != 'mods': continue
        folder, name = parts[1], parts[2]
        asset = name if files.get(folder) == name else folder + '-' + name
        if asset in names: raise SystemExit('two files would share the name ' + asset)
        names.add(asset)
        shutil.copyfile(os.path.join('mods', folder, name), os.path.join(out, asset))
    with open(os.path.join(out, 'mods-tree.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'tag': tag, 'tree': tree['tree']}, f, separators=(',', ':'))
    with open(os.path.join(out, 'mods-index.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'format': 1, 'mods': index['mods']}, f, separators=(',', ':'), ensure_ascii=False)
    trusted = []
    for row in index['mods']:
        if row.get('folder') not in OURS | CHECKED: continue
        body = open(os.path.join('mods', row['folder'], row['file']), 'rb').read().replace(b'\r\n', b'\n')
        trusted.append(os.path.splitext(row['file'])[0] + ' ' + hashlib.sha256(body).hexdigest())
    listed = os.path.join(out, 'mods-trusted.txt')
    with open(listed, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(trusted) + '\n')
    if len(argv) == 3:
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(os.path.dirname(__file__), 'sign-trusted.ps1'),
                        '-List', listed, '-Key', argv[2]], check=True)
    else:
        print('mods-trusted.txt is unsigned: Capri trusts none of it')
    print('release/: %d files, the two lists and %d of ours trusted, tagged %s' % (len(names), len(trusted), tag))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))

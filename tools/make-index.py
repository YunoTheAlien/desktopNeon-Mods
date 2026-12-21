"""Writes index.json for a capri-mods folder: each mod's name, author, kind and a line about it, for her Browse mods.

It reads them from each mod file itself: a code mod's header lines (// name:, // author:, // description:), or a
settings mod's or skill's JSON (name, author, description), or a skin's skin.json inside its zip. A mod file it can't
read is listed by its folder alone, and Capri shows its file name. Run it from the folder's top before each push:
python -I tools/make-index.py
"""
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = {'.capri-mod': 'settings', '.capri-code': 'code', '.capri-skin': 'skin', '.capri-skill': 'skill', '.neon-mod': 'settings', '.neon-code': 'code', '.neon-skin': 'skin', '.neon-skill': 'skill'}


def code_details(text):
    found = {}
    for line in text.splitlines()[:40]:
        match = re.match(r'^\s*//\s*(name|author|description)\s*:\s*(.+?)\s*$', line)
        if match: found[match.group(1)] = match.group(2)
    return found


def json_details(text):
    try:
        body = json.loads(text.lstrip('﻿'))
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def details(path, kind):
    try:
        if kind == 'skin':
            with zipfile.ZipFile(path) as skin:
                return json_details(skin.read('skin.json').decode('utf-8', 'replace'))
        text = open(path, 'r', encoding='utf-8', errors='replace').read()
        return code_details(text) if kind == 'code' else json_details(text)
    except (OSError, KeyError, zipfile.BadZipFile):
        return {}


def main():
    mods = []
    root = os.path.join(ROOT, 'mods')
    for folder in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        here = os.path.join(root, folder)
        if not os.path.isdir(here): continue
        for name in sorted(os.listdir(here)):
            kind = KINDS.get(os.path.splitext(name)[1].lower())
            if kind is None: continue
            got = details(os.path.join(here, name), kind)
            # A settings mod that only changes her colours shows under Skins, as Capri files colour sets.
            if kind == 'settings' and set(k for k in got if k not in ('format', 'id', 'name', 'version', 'author', 'description')) == {'colors'}:
                kind = 'skin'
            mods.append({'folder': folder, 'file': name, 'name': str(got.get('name', '')).strip(), 'kind': kind,
                         'author': str(got.get('author', '')).strip(), 'about': str(got.get('description', '')).strip()})
    previous = os.path.join(ROOT, 'index.json')
    if os.path.isfile(previous):
        with open(previous, encoding='utf-8') as stream:
            prior = json.load(stream)['mods']
        missing = {('mods/' + row['folder'] + '/' + row['file']) for row in prior} - {('mods/' + row['folder'] + '/' + row['file']) for row in mods}
        if missing:
            raise SystemExit('Incomplete source. Restore the release files first. Missing ' + sorted(missing)[0])
    with open(os.path.join(ROOT, 'index.json'), 'w', encoding='utf-8', newline='\n') as out:
        json.dump({'format': 1, 'mods': mods}, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print('index.json: ' + str(len(mods)) + ' mods')
    return 0


if __name__ == '__main__':
    sys.exit(main())

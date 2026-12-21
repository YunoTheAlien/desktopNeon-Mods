"""Writes tree.json for a capri-mods folder: every file under mods/ with its git blob hash and size.

Capri reads tree.json before GitHub's API, which allows only sixty asks an hour without a login. The hash is git's
blob hash, the same one GitHub's tree API gives, so she checks each download against it. Run it from the folder's
top before each push:  python -I tools/make-tree.py
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def blob_sha(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def main():
    entries = []
    mods = os.path.join(ROOT, 'mods')
    for folder, dirs, files in os.walk(mods):
        dirs.sort()
        for name in sorted(files):
            if name.startswith('.'): continue
            full = os.path.join(folder, name)
            data = open(full, 'rb').read()
            path = os.path.relpath(full, ROOT).replace(os.sep, '/')
            entries.append({'path': path, 'type': 'blob', 'sha': blob_sha(data), 'size': len(data)})
    entries.sort(key=lambda one: one['path'])
    previous = os.path.join(ROOT, 'tree.json')
    if os.path.isfile(previous):
        with open(previous, encoding='utf-8') as stream:
            prior = json.load(stream)['tree']
        missing = {row['path'] for row in prior} - {row['path'] for row in entries}
        if missing:
            raise SystemExit('Incomplete source. Restore the release files first. Missing ' + sorted(missing)[0])
    # No commit: files are fetched from the newest one, and the hash above is what keeps a changed file out.
    body = {'format': 1, 'tree': entries}
    with open(os.path.join(ROOT, 'tree.json'), 'w', encoding='utf-8', newline='\n') as out:
        out.write('{\n  "format": 1,\n  "tree": [\n')
        out.write(',\n'.join('    ' + json.dumps(one, ensure_ascii=False) for one in body['tree']))
        out.write('\n  ]\n}\n')
    print('tree.json: ' + str(len(entries)) + ' files')
    return 0


if __name__ == '__main__':
    sys.exit(main())

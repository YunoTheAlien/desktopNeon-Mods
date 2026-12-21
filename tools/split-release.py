"""Create a separate upload folder from a complete make-release.py build."""
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

# Match ModDirectory. Only a supported native game archive gets the larger game limit.
LARGEST = 96 * 1024 * 1024
LARGEST_GAME = 192 * 1024 * 1024
LARGEST_ART = 1024 * 1024 * 1024
LARGEST_PART = 45_000_000
# A mod's zip beside its file, published as <folder>-<name> by make-release.py.
EXTRA = re.compile(r'^mods/([A-Za-z0-9][A-Za-z0-9._-]{0,63})/(web|art|game)\.zip$')


def split(source, output, part_size, keep_whole):
    tree = json.loads((source / 'mods-tree.json').read_bytes())
    index = json.loads((source / 'mods-index.json').read_bytes())
    primary = {'mods/{folder}/{file}'.format(**row) for row in index['mods']}
    if not tree.get('tag') or not 1 <= part_size <= LARGEST_PART:
        raise ValueError('Expected a tagged release and a part size of at most %d bytes' % LARGEST_PART)
    output.mkdir(parents=True, exist_ok=False)
    excluded = {'mods-tree.json'}
    manifests = 0
    for row in tree['tree']:
        extra = EXTRA.match(row['path'])
        if (row['path'] not in primary and not extra) or row['size'] <= part_size:
            continue
        name = extra.group(1) + '-' + extra.group(2) + '.zip' if extra else row['path'].split('/')[-1]
        if '/' in name or '\\' in name or ':' in name or name in ('', '.', '..'):
            raise ValueError('Invalid asset name')
        size = row['size']
        most = LARGEST_ART if extra and extra.group(2) == 'art' else LARGEST
        if row['path'] in ('mods/block-placer/game.zip', 'mods/neoni-town/game.zip', 'mods/neoni-house/game.zip'):
            most = LARGEST_GAME
        if row['type'] != 'blob' or size > most or size > 128 * part_size:
            raise ValueError('Invalid size or too many parts for ' + name)
        hashes = []
        blob = hashlib.sha1(b'blob ' + str(size).encode('ascii') + b'\0')
        total = 0
        with (source / name).open('rb') as stream:
            while True:
                data = stream.read(part_size)
                if not data:
                    break
                total += len(data)
                blob.update(data)
                hashes.append(hashlib.sha256(data).hexdigest())
                with (output / (name + '.part%03d' % len(hashes))).open('xb') as part:
                    part.write(data)
        if total != size or blob.hexdigest() != row['sha']:
            raise ValueError('Source differs from release tree for ' + name)
        manifest = dict(format=1, file=name, size=size, partSize=part_size, parts=hashes)
        raw = json.dumps(manifest, separators=(',', ':')).encode('utf-8')
        if len(raw) > 10000:
            raise ValueError('Manifest exceeds 10000 bytes for ' + name)
        with (output / (name + '.manifest.json')).open('xb') as descriptor:
            descriptor.write(raw)
        row['manifest'] = hashlib.sha256(raw).hexdigest()
        # A legacy copy must still fit in a single upload.
        if not keep_whole or size > LARGEST_PART:
            row['type'] = 'multipart'
            excluded.add(name)
        manifests += 1
    for asset in source.iterdir():
        if asset.is_file() and asset.name not in excluded:
            if asset.stat().st_size > LARGEST_PART:
                raise ValueError('Asset exceeds 45 MB without a manifest: ' + asset.name)
            if (output / asset.name).exists():
                raise ValueError('Duplicate asset ' + asset.name)
            shutil.copyfile(asset, output / asset.name)
    (output / 'mods-tree.json').write_bytes(json.dumps(tree, separators=(',', ':')).encode('utf-8'))
    print('%d manifests, %d assets in %s' % (manifests, len(list(output.iterdir())), output))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new folder, separate from release/')
    sizes = parser.add_mutually_exclusive_group()
    sizes.add_argument('--part-mb', type=int, default=45, help='maximum part size in decimal MB (default 45)')
    sizes.add_argument('--part-mib', type=int, help='maximum part size in binary MiB')
    parser.add_argument('--keep-whole', action='store_true', help='also serve full archives up to 45 MB to older clients')
    args = parser.parse_args()
    size = args.part_mb * 1000000 if args.part_mib is None else args.part_mib * 1024 * 1024
    split(Path(__file__).resolve().parents[1] / 'release', args.output, size, args.keep_whole)

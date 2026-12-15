# DesktopNeon mods

Mods for DesktopNeon, the desktop companion. Find one you like, or send in your own.

Only mods that work with DesktopNeon as it is now are listed here, each one checked before it goes in. DesktopNeon's
Browse mods reads this directory. As the new mods design moves on, older mods come off the list.

## Kinds of mod

1. **Model packs** (`.neon-skin`): a whole character. One is worn at a time and replaces her look completely: her
   animations, the points items hang from, her walker in Neoni's house and her personality.
2. **Wearables** (`.neon-wear`): items laid over a model pack, such as a hat, a tail or shoes. Many can be worn at
   once, layered, and what is worn is kept for each model pack.
3. **Settings mods and drop-in packs** (`.neon-mod`): names, colours, her lines and numbers taken over or added to.
4. **Code mods** (`.neon-code`): C# that DesktopNeon compiles and runs. It always asks before running one, and one that
   reaches for more (starting programs, reading the keyboard, saved secrets) shows its warnings in its cog panel too.
5. **Skills** (`.neon-skill`): know-how for a game, which she follows when she plays it.

Older files named `.capri-*` still load; DesktopNeon reads them as the kinds above.

A plug-in is a whole module that could be used on its own, with its own window (Neoni, Tamagotchi): a code mod marked
`// kind: app`, listed under Plug-ins and off until you turn it on.

How to make each is in MODDING.md, in DesktopNeon under Mainframe > Mods > Make a mod.

## Sending in a mod

1. Fork this repository.
2. Add a folder under `mods/` named after your mod, holding the mod file and a short `README.md` saying what it does.
3. Add a picture called `preview.png`, about 16:9, if you have one. It's what people see in Browse mods.
4. Open a pull request. It's checked by hand before it's merged, and merging lists it.

## For whoever merges

Before each push, from this folder's top:

```
python -I tools/make-index.py
python -I tools/make-tree.py
```

`index.json` gives Browse mods each mod's name, author and description; `tree.json` is the list she reads, with each
file's git hash, so she checks every download against it. A release is laid out by `tools/make-release.py`.

## Optional multipart downloads

After building a complete signed release, run `python -I tools/split-release.py ../multipart-output`.
The default maximum is 25 MB (25,000,000 bytes). A file at or below that size stays in one piece.
Use a new output directory. The command splits large mods and copies smaller mods and supporting assets unchanged.
The original release and source mods stay intact.

A split mod has one row in `mods-tree.json` with its original name, byte count and Git blob hash.
The row's `manifest` field holds the SHA-256 of `<filename>.manifest.json`. Its fields are `format` (1), `file`,
`size`, `partSize` in bytes and `parts`, an ordered array of SHA-256 hashes for `.part001`, `.part002` and so on.
Only the last part may be shorter. The limits are 10,000 bytes per manifest, 128 parts and 96 MiB per complete mod.

Older clients skip entries of type `multipart`. To support them, use `--keep-whole` to keep a copy of the complete
file and type `blob`. Upload the selected output folder and verify every asset before publishing.

## Licences

Each mod keeps its author's own licence; say yours in your mod's README. The tools in `tools/` are free to use.

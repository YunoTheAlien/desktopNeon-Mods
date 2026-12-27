# DesktopNeon mods

Mods for DesktopNeon, the desktop companion. Find one you like, or send in your own.

Only mods that work with DesktopNeon as it is now are listed here, each one checked before it goes in. DesktopNeon's
Browse mods reads this directory. As the new mods design moves on, older mods come off the list.

## Installing the current games

Update DesktopNeon on Windows first, then choose **Update mods**.

- **DragonStory 0.2.4** keeps track of your campaign goals between encounters. Install **MapMaker 0.5.2** alongside it for battle maps.
- **BlockPlacer 0.10.045** requires the x64 .NET 10 Desktop Runtime. DesktopNeon downloads and checks all three parts automatically. Browser saves stay separate.
- **Neoni House 2.117.8** uses mod API 39. Install the listing called Neoni House to get the home, Tamagotchi mode and dreams together. Town and Dive have retired. Your existing saves stay on your PC.
- **Circuit designer 0.2.2** is a Windows preview. Enable it in Mods and open it from Learning to simulate circuits and lay out PCBs. Hardware flashing is unavailable.

The **Senka** and **Yuno** model updates are both version 1.0.3. Update mods to install the new versions of the models you already have.

Download from the latest GitHub release. The checked-in release folder is a snapshot of v1.9.
The catalogue lists all release assets, including artwork, game archives and model packs distributed separately.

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

Use a fresh staging directory with the tools and both JSON lists. Restore all files from the same
release under their paths in tree.json, joining multipart downloads in order. Check each Git blob hash
before editing. Running the following commands on a partial checkout will stop to protect missing listings.
Use a separate reviewed catalogue change for intentional removals.


```
python -I tools/make-index.py
python -I tools/make-tree.py
```

`index.json` gives Browse mods each mod's name, author and description; `tree.json` is the list she reads, with each
file's git hash, so she checks every download against it. A release is laid out by `tools/make-release.py`.

## Optional multipart downloads

After building a complete signed release, run `python -I tools/split-release.py ../multipart-output`.
The default maximum is 45 MB (45,000,000 bytes). A file at or below that size stays in one piece.
Existing 25 MB manifests still work. Use `--part-mb 25` to produce smaller parts.
Use a new output directory. The command splits large mods and copies smaller mods and supporting assets unchanged.
The original release and source mods stay intact.

A split mod has one row in `mods-tree.json` with its original name, byte count and Git blob hash.
The row's `manifest` field holds the SHA-256 of `<filename>.manifest.json`. Its fields are `format` (1), `file`,
`size`, `partSize` in bytes and `parts`, an ordered array of SHA-256 hashes for `.part001`, `.part002` and so on.
Only the last part may be shorter. The limits are 10,000 bytes per manifest, 128 parts, 45 MB per part and 96 MiB per
ordinary mod or page. The BlockPlacer game archive can reach 192 MiB. Artwork can reach 1 GiB and uses the filename
`<folder>-art.zip` like every file beside a mod.

The DesktopNeon build creates the Neoni House art archive. Place it in the Neoni mod folder before building the tree so the directory records the matching hash and size. Keep the archive out of Git.

Older clients skip entries of type `multipart`. When choosing smaller parts, `--keep-whole` can also keep a copy
of the complete file with type `blob` up to 45 MB. Larger files always ship as parts. Upload the selected output
folder and verify every asset before publishing.

## Licences

Each mod keeps its author's own licence; say yours in your mod's README. The tools in `tools/` are free to use.

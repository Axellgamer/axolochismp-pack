# AxolochiSMP

Modpack for Axell's SMP. Minecraft **26.3**, **Fabric**, Java **25**.

- **119 mod files** downloaded by the pack: 114 from Modrinth and 5 from CurseForge.
- **1 data mod** made for this pack: `axolochismp-data-1.0.0.jar` (LevelZ gating only).
- **Configs**: `config/levelz.json5`, `config/waybound/quests/pack.json`.
- **Quest book**: 9 chapters, 68 quests, 16 End Remastered eye entries.

| Item | Value |
| --- | --- |
| Minecraft | 26.3 |
| Fabric Loader | 0.20.1 (the newest stable for 26.3; Waybound 3.3 needs 0.20.1 or newer) |
| Java | 25 |
| Pack version | 1.0.0 |
| Pack format | packwiz (`pack.toml`) and Modrinth `.mrpack` |

## Install

> Repo name note: `Axellgamer/axolochismp` already exists as the old server repo (`AXOLOCHISMP`, `bungee/` and `server/`). GitHub names are not case-sensitive, so this pack lives in **`Axellgamer/axolochismp-pack`** instead. Rename either repo if you want the short name for the pack.

### Option A: Modrinth App or Prism (`.mrpack`)

1. Download `axolochismp-1.0.0.mrpack` from the [Releases page](../../releases).
2. In the Modrinth App: **Create profile > Import from file** and pick the `.mrpack`.
   In Prism Launcher: **Add Instance > Import** and pick the `.mrpack`.
3. Set the instance Java to **Java 25** and give it **6 to 8 GB** of RAM.
4. Start the game.

The five CurseForge mods download from the CurseForge CDN (`edge.forgecdn.net`).
Modrinth's `.mrpack` rule only lists Modrinth, GitHub, and GitLab as upload hosts, so this file cannot be uploaded to Modrinth.
If your launcher refuses CurseForge links, use Option B.

### Option B: packwiz installer (all launchers, also for the server)

```
java -jar packwiz-installer-bootstrap.jar https://raw.githubusercontent.com/Axellgamer/axolochismp-pack/main/pack.toml
```

Get the installer from [packwiz-installer-bootstrap releases](https://github.com/packwiz/packwiz-installer-bootstrap/releases).
Put it in an empty 26.3 Fabric instance folder and run it with Java 25. It installs the mods, the data mod, and the configs.

### Manual install

Copy everything the pack lists into a **Fabric 26.3** instance with **Loader 0.20.1** and **Java 25**:

- every jar from `mods/*.pw.toml` (URL and hash in each file),
- `data-mod/axolochismp-data-1.0.0.jar` into `mods/`,
- `config/` into the instance folder (client and server).

## RAM and world size

No performance mods are in this pack. The worldgen and boss mods are heavy.

- Give the client **6 to 8 GB of RAM**.
- Give the server RAM based on player count, and test with a small world first.
- Check chunk load times and TPS before you invite players to the live SMP.

## Compatibility launch test: Cinematic Delight + Cinematic Interactions + Farmer's Delight

Do this on the first boot of a clean test instance, before the live SMP:

1. Craft a Cooking Pot, a Skillet, and a Cutting Board. Cook one meal in the pot and fry one in the skillet.
2. Eat a Farmer's Delight meal.
3. Place a 3D Placeable Food item.
4. Check `logs/latest.log` for animation or interaction errors from `cinematic`, `cinematic_delight`, and `farmersdelight`.
5. Try one melee hit with Better Combat, Punchy!, and Runes active.

## Keybind cleanup (Controls > Key Binds)

Several mods use `J`, `K`, `C`, `V`, `B`, `R`, `G`, and `Z` by default. Resolve overlaps in one pass:

| Mod | Default key or action to check | Notes |
| --- | --- | --- |
| Waybound Quests | `J` - Journal | Keep. This is the main quest key. |
| LevelZ | `K` - Skill screen | Keep. Players need it to spend points. |
| Punchy! Moves | ability keys | Move away from Waybound and LevelZ keys. |
| Do a Barrel Roll | roll keys | Check they do not clash with Punchy! Moves. |
| VeinMiner | vein mine key | Set to a key you do not use for combat. |
| BetterF3 | F3 tool keys | Check the mod's own hotkeys. |
| Zoomify | zoom key | Default is `C`. Move if Punchy! or Runes use it. |
| Immersive Aircraft | aircraft controls | Check they do not clash with Create: Fly or Do a Barrel Roll. |
| Create: Fly | contraption controls | Check they do not clash with Immersive Aircraft. |

Paragliders is not in the pack (no 26.3 Fabric build), so it has no keys to clean up.

## LevelZ gating

LevelZ 26.3 restrictions use **skill levels**, not one overall player level.
The pack maps your bands onto the skill that matches the item:

| Band | Skill level | Gear |
| --- | --- | --- |
| Early | 1 to 20 | Compasses, Traveler's Backpack, Warp Stone, Rune Crafting Altar, Arcane Stone, all 16 End Remastered eyes (Magic 10) |
| Mid | 20 to 40 | MedievalWeapons, Epic Knights, Wizards, Paladins & Priests, Archers, Rogues & Warriors, Jewelry, Rune stones, AdventureZ gilded netherite |
| High | 40 to 60 | Advanced Netherite (40 to 55), Mythic Upgrades (45 to 55), Better End aeternium gear (55) |
| Endgame | 60+ | Ice and Fire dragonbone (60), dragonscale armor (60), dragonsteel (65) |

- Skills used: `melee` (swords, axes, maces), `archery` (bows, crossbows), `defense` (armor, shields), `mining` (pickaxes, shovels, hoes), `magic` (staves, wands, spell books, jewelry, runes, eyes), `constitution` and `agility` (travel items).
- The default LevelZ skill cap is 20. The data mod overrides all 12 skills to a cap of **100**, so the 60+ tier is reachable.
- Vanilla restrictions from LevelZ stay on. Every pack entry uses `"replace": false`.
- 1,192 items in 67 groups. Full table: [docs/LEVELZ_GATING.md](docs/LEVELZ_GATING.md).
- Item ids were taken from the downloaded jars, not from memory.

## Waybound Guild Journal

`config/waybound/quests/pack.json` is the ship-with-the-pack book for Waybound 3.3 (book schema 1).

- One chapter per blueprint chapter: First Steps, Hearth & Harvest, Sky & Motion, Steel & Combat, Runes & Spellcraft, Delving & Discovery, Monster Hunts, The Sixteen Eyes Ledger, Beyond the Rift.
- One ledger entry for each of the 16 End Remastered eyes, with its lore hint, source, or recipe.
- Quest format comes from the example book and validator in the Waybound 3.3 jar and the Waybound wiki. Full list: [docs/WAYBOUND_BOOK.md](docs/WAYBOUND_BOOK.md).
- New worlds load this book automatically. Existing worlds keep their old book: import the file in **Pack Creator > Import** if you want it there.
- Two blueprint quests are not in the book: Silent Gear (4.4, 4.5) and Paragliders (3.2). Those mods have no 26.3 Fabric build.
- Blueprint text that named Terralith or Tectonic was changed to Biomes O' Plenty.

## CurseForge picks (exact files)

| Mod | File | File ID | Forge project ID |
| --- | --- | --- | --- |
| Cinematic Interactions | `Cinematic Interaction-Fabric-26.3-0.18.30.jar` (beta, 0.18.x, newest 26.3 Fabric) | 9345442 | 1743441 |
| Cinematic Delight | `cinematic-delight-0.3.0-fabric26.3.jar` (client only) | 9971166 | 1776645 |
| Waybound [Quests & Story] | `waybound-3.3-mc26.3-neoforge-fabric.jar` (3.3, 26.3) | 10647603 | 1844249 |
| Bosses of Mass Destruction Reforged | `bosses_of_mass_destruction-26.3-fabric-1.3.0.jar` | 10266931 | 1809432 |
| Ice and Fire Fabric (britoandaur) | `IceAndFire-Fabric-26.3-1.0.13-beta.jar` | 10324557 | 1757205 |

All five were fetched through the CurseForge proxy worker. Each `mods/*.pw.toml` has the download URL, SHA-1 hash, file ID, and project ID.

## Not in the pack

No 26.3 Fabric build exists for these approved mods, so they are left out (no substitutes):

| Mod | Why |
| --- | --- |
| Silent Gear | 26.3 and 26.4 files on Modrinth are NeoForge only. No Fabric build. |
| Paragliders | The 26.3 file on Modrinth is NeoForge only. No Fabric build. |

Excluded on purpose, as requested: performance mods (Sodium, Lithium, FerriteCore, ImmediatelyFast, Iris, and others), Immersive Melodies, Explosive Enhancement, Simple Voice Chat, minimaps and world maps, Jade, The Lost Cities, Terralith, Tectonic, Beserk Craft, Iron's Spells 'n Spellbooks.
Biomes O' Plenty is the only biome mod.

Notes:

- `MoogsVoyagerStructures-universal-1.21-5.2.1.jar` keeps "1.21" in its filename. It is the official newest Modrinth release listed for 26.3 Fabric, so it stays.
- Modrinth lists "Fluid & Foolish" as a required project for Punchy! Moves. It is a datapack, not a mod, and Punchy! Moves does not depend on it in `fabric.mod.json`. It is not in the pack.
- Libraries in the mod list that nothing requires on 26.3 (Curios, SmartBrainLib, Fzzy Config, and others) are not added. The pack check confirms every `depends` entry of every jar is satisfied by a jar in the pack or by a jar bundled inside it.

## Pack check

```
python3 tools/pack_check.py --cache /tmp/mods --online
```

Last run on 2026-12-29: **no failures**.

- 119/119 mod files present, SHA-1, SHA-512, and size match, every jar is a Fabric mod.
- All 119 download URLs answered.
- No missing required dependency.
- No duplicate top-level mod id.
- No 1.21 or NeoForge file. One warning: the universal MVS filename above.
- `.mrpack`, `index.toml`, and `pack.toml` hashes match.
- Waybound book: 9 chapters, 68 quests, 16/16 eyes, all ids resolve.
- LevelZ: 1,192 items, known skills only, real item ids, no item in two groups, skill cap raised to 100.

Without `--cache` and `--online` the check reads only files in this repo.

## Rebuild

```
python3 tools/build_data.py   # LevelZ data + data-mod/axolochismp-data-1.0.0.jar
python3 tools/build_book.py   # config/waybound/quests/pack.json
python3 tools/build_pack.py   # pack.toml, mods/*.pw.toml, index.toml, dist/*.mrpack
python3 tools/pack_check.py --cache /tmp/mods --online
```

`tools/build_pack.py` reads `/tmp/all_mods.json`, `/tmp/analysis.json`, and `/tmp/mods/` (the download cache). `tools/mods.lock.json` is the committed lock file with every mod, URL, hash, id, and dependency.

## Files

```
pack.toml                     packwiz pack (MC 26.3, Fabric 0.20.1, Java 25)
index.toml                    packwiz file index
mods/*.pw.toml                119 mod files + the data mod
config/levelz.json5           LevelZ config
config/waybound/quests/pack.json   Waybound Guild Journal
data-mod/                     source and jar of axolochismp-data (LevelZ data pack)
dist/axolochismp-1.0.0.mrpack Modrinth pack file (release asset)
docs/                         LevelZ gating table and full quest list
tools/                        build and pack check scripts, mod lock, item index
```

# AxolochiSMP

Modpack for Axell's SMP. Minecraft **26.3**, **Fabric**, Java **25**. Version **1.4.0** removes AmbientSounds and Mutant Monsters and lowers extra mob spawns with config only (no performance mods).

- **110 mod files** downloaded by the pack: 104 from Modrinth and 6 from CurseForge.
- **1 data mod** made for this pack: `axolochismp-data-1.3.0.jar` (LevelZ gating + The Illusioner Lost Eye drop).
- **Configs**: `config/levelz.json5`, `config/waybound/quests/pack.json`, plus spawn configs for Naturalist, The Graveyard, AdventureZ, Friends & Foes, and Ice and Fire.
- **Quest book**: 9 chapters, 202 quests, 16 End Remastered eye entries.

| Item | Value |
| --- | --- |
| Minecraft | 26.3 |
| Fabric Loader | 0.20.1 (the newest stable for 26.3; Waybound 3.3 needs 0.20.1 or newer) |
| Java | 25 |
| Pack version | 1.4.0 |
| Pack format | packwiz (`pack.toml`) and Modrinth `.mrpack` |

## What changed in 1.4.0

- **Removed for phone lag:** AmbientSounds (`AmbientSounds_FABRIC_v6.3.11_mc26.3.jar`), Mutant Monsters (`mutantmonsters-v26.3.4-mc26.3.x+fabric.jar`), and CreativeCore (`CreativeCore_FABRIC_v2.14.25_mc26.3.jar`), which only AmbientSounds needed. No other mod is removed. PuzzlesLib and ForgeConfigAPIPort stay because Easy Anvils and Traveler's Backpack need them.
- **Waybound book:** the 3 Mutant quests (`ch7_mutant_outbreak`, `ch7_mutant_hunter`, `ch7_mutant_creeper`) are gone. The 8 later chapter 7 quests now need `ch4_knight_of_the_realm` instead. The book has **202 quests** in all 9 chapters, revision **6**. Chapter 7 still has 23 quests. The 16-eye ledger, The Illusioner, and the Lost Eye drop are unchanged. Every objective keeps a valid `data.count` (checkmark `count: 1`).
- **LevelZ:** Mutant Monsters had no LevelZ gating entries, so the data mod and its item list stay unchanged.
- **Spawn config (config only, no performance mods):**
  - Naturalist `config/naturalist-server.properties`: `remove_all_bugs=true` (default `false`). Bugs and snails stop spawning; bears, lions, and other animals stay for the quests. Naturalist has no spawn rate or weight key.
  - The Graveyard `config/graveyard.json5`: `general.structuresOnly=true` (default `false`). Graveyard mobs spawn only in Graveyard structures; the Reaper still spawns in crypts for the quest.
  - AdventureZ `config/adventurez.toml`: `nightmare_spawn_weight`, `mini_blackstone_golem_spawn_weight`, `fungus_spawn_weight`, `orc_spawn_weight`, `ender_whale_spawn_weight`, `iguana_spawn_weight`, `deer_spawn_weight`, `skunk_spawn_weight`, and `crystal_beetle_spawn_weight` set to `1` (they were 5, 5, 8, 30, 5, 10, 6, 6, and 2). Blackstone Golem summoning is unchanged.
  - Friends & Foes `config/friendsandfoes.json`: spawn weights set to `1` for barnacle (4), crab (14), glare (4), mauler desert/badlands/savanna (8/16/32), moobloom (4), penguin (4), and rascal (4). Crab, moobloom, and penguin group sizes set to 1-1 (were 2-4, 2-4, and 4-8). Iceologer, Wildfire, and Illusioner settings stay on.
  - Ice and Fire `config/iceandfire_fabric.json`: biome spawn weights set to `1` for hippogryph (2), cockatrice (4), amphithere (50), troll (60), and dread lich (4). Rarer checks: `spawnPixiesChance` 60 to 180, `spawnWanderingCyclopsChance` 900 to 2700, `spawnCyclopsCaveChance` 170 to 510, `hippocampusSpawnChance` 40 to 120, `deathWormSpawnRate` 30 to 90, `deathWormSpawnCheckChance` 3 to 9, `stymphalianBirdSpawnChance` 80 to 240, `trollSpawnCheckChance` 2 to 6, `seaSerpentSpawnChance` 250 to 750, `lichSpawnChance` 30 to 90. Dragons stay possible but rarer: `generateDragonRoostChance` 480 to 1440, `generateDragonDenChance` 260 to 780, `generateDragonSkeletonChance` 300 to 900, `skyDragonMinutes` 12 to 36, `dragonWaveKills` 2 to 4. All spawn toggles stay on.
  - Biomes O' Plenty: no mob spawn rate or natural spawn key exists in `biomesoplenty/gameplay.toml`; its config only has biome toggles and generation weights. It stays unchanged. For more spawn cuts, the next step is to cut whole spawn-heavy mods (Naturalist or The Graveyard) or lower vanilla mob caps with a mod.
- **Simulation distance:** the pack does not ship a default `options.txt`, so no default simulation distance is set. Players on phones should lower it in video settings (4 to 6 chunks).
- **Unchanged:** The Illusioner, the Lost Eye drop, LevelZ gating, and the rest of the mod set.

## What changed in 1.3.1

- **Objective count fixed.** Waybound 3.3 `ObjectiveTypes.validate()` requires an integer `data.count` (1 to 2147483647) on every objective. In 1.3.0 the 67 `waybound:checkmark` objectives had `"data": {}`, so the journal showed `$.quests[0].objectives[0].data count must be an integer from 1 to 2147483647`. All 446 objectives now have a valid `count`, and the 67 checkmark objectives have `count: 1`. The book revision is 5.
- **Pack check tightened.** `tools/pack_check.py` no longer defaults a missing count to 1. It now requires a real integer `count` in 1..2147483647 on every objective, requires `count == 1` for checkmark, and checks objective data keys, duplicate objective/reward ids, and prerequisite cycles.
- **Unchanged:** the 205 quests, mod set, LevelZ gating, The Illusioner, and the Lost Eye drop.

## What changed in 1.3.0

- **Waybound book fixed.** The 1.2.0 file put `icon` on chapters and quests. Waybound 3.3 does not accept that field. The validator error was `chapters[0].icon (chapters[0].icon) unknown field; original value retained`. Icons now live in `appearance.icon` as `{"kind":"item","resource":"<item id>"}` on every chapter and quest. Every quest also has a `position: {"x":..,"y":..}` and the book enables `journals.story` and `journals.quests`. Every field was checked against the `PackValidator$Check` and `ObjectiveTypes` classes inside the Waybound 3.3 Fabric jar. The pack check now rejects any unknown field at every level.
- **Backpacks.** Traveler's Backpack is in the pack (`travelersbackpack-fabric-26.3-11.4.8.jar`, 26.3 Fabric) and its recipe is not blocked at the start. It needs Agility 5, which equals the start points. The new early quest **Backpack Bound** (`ch1_backpack_bound`) asks you to craft and equip the Standard backpack, with follow-up quests for the Backpack Tank and Iron Tier Upgrade.
- **More quests.** The book now has **205 quests** in 9 chapters (was 65): 30 in First Steps, 34 in Hearth & Harvest, 15 in Sky, Saddle & Motion, 17 in Steel & Combat, 22 in Runes, Relics & Spellcraft, 26 in Delving & World Discovery, 26 in Monster Hunts & Apex Bosses, 20 in The Sixteen Eyes Ledger, 15 in Beyond the Rift. Every item, block, and mob id was checked against the installed jars.
- **Better Nether in chapter 9 dropped.** The old `ch9_depths_of_better_nether` quest is gone. Chapter 9 now covers VoidZ, Mythic Upgrades, Advanced Netherite, the End, the Ender Dragon, the Elytra, and netherite. Chapter 6 still has Better Nether biome quests.
- **Unchanged:** the mod set from 1.2.0, LevelZ gating (1,183 items in 65 groups), The Illusioner, and the Lost Eye drop. No performance mods were added; the 5 big cuts stay out.

| | 1.0.0 | 1.1.0 | 1.2.0 | 1.3.0 | 1.4.0 | Change 1.3.0 to 1.4.0 |
| --- | --- | --- | --- | --- | --- | --- |
| Mod files | 119 | 104 | 113 | 113 | 110 | -3 |
| Total download size | 655.5 MiB | 453.0 MiB | 459.4 MiB | 459.4 MiB | 375.8 MiB | -83.6 MiB |
| Modrinth files | 114 | 98 | 107 | 107 | 104 | -3 |
| CurseForge files | 5 | 6 | 6 | 6 | 6 | 0 |
| Waybound quests | 68 | 62 | 65 | 205 | 202 | -3 |
| LevelZ gated items | 1,192 | 1,033 | 1,183 | 1,183 | 1,183 | 0 |
| LevelZ groups | 64 | 60 | 65 | 65 | 65 | 0 |

### 1.2.0 addon restore (kept)

The six addons cut in 1.1.0 are back with the newest 26.3 Fabric files. The 5 big cuts stay out. The Illusioner and the Lost Eye are unchanged.

#### Restored in 1.2.0

| Mod | File | Size | Why it is back |
| --- | --- | --- | --- |
| Storage Delight | `storagedelight-26.10.05-26.3-fabric.jar` | 1.0 MiB | Addon |
| Crate Delight | `cratedelight-26.12.22-26.3-fabric.jar` | 0.2 MiB | Addon |
| Rustic Delight | `rusticdelight-fabric-26.3-1.7.0.jar` | 1.0 MiB | Addon |
| Archers (RPG Series) | `archers-fabric-3.1.4+26.3.jar` | 0.9 MiB | Addon |
| Rogues & Warriors (RPG Series) | `rogues-fabric-3.1.4.1+26.3.jar` | 1.7 MiB | Addon |
| Jewelry (RPG Series) | `jewelry-fabric-2.5.2+26.3.jar` | 0.6 MiB | Addon |
| Ranged Weapon API | `ranged_weapon_api-fabric-4.0.0+26.3.jar` | 0.2 MiB | Archers and Jewelry declare it as a required dependency |
| Bundle API | `bundle-api-fabric-5.0.0+26.3.jar` | 0.1 MiB | Archers declares `bundleapi` as a required dependency |
| Trinkets Updated | `trinkets-4.2.1+26.3.jar` | 0.6 MiB | Jewelry recommends it for its trinket compat; Archers uses it for the quiver |

Not restored: **CodxLib** and **Cristel Lib**. Only the big cuts (Alex's Caves Continued and Towns and Towers) need them. Every other library from 1.1.0 stays.

#### Still cut (the 5 big cuts)

| Mod | File | Size | Why |
| --- | --- | --- | --- |
| Alex's Caves Continued | `alexscaves-1.1.3-fabric+26.3.jar` | 72.4 MiB | Content cut for RAM |
| BetterEnd | `better-end-26.303.0-fabric.jar` | 90.9 MiB | Content cut for RAM (Better Nether stays) |
| Create Fly | `create-fly-26.3-6.0.9-3.jar` | 20.6 MiB | Content cut for RAM |
| Repurposed Structures | `repurposed_structures-7.8.6+26.3-fabric.jar` | 8.5 MiB | Content cut for RAM (Dungeons and Taverns, ATi Structures, MVS stay) |
| Towns and Towers | `t_and_t-fabric-neoforge-1.13.13.jar` | 3.0 MiB | Content cut for RAM |

The full 1.1.0 cut list stays in `tools/mods.lock.json` under `removed_in_1_1`. The 1.2.0 cut list is under `removed_in_1_2`. The 1.4.0 cut list (AmbientSounds, CreativeCore, Mutant Monsters) is under `removed_in_1_4`.

## The Illusioner and the Lost Eye (new in 1.1.0, unchanged in 1.2.0 and 1.3.0)

**The Illusioner** by Fqkeh is added from CurseForge (file ID 10602238, `the-illusioner-1.6.1-26.3.jar`).
Every woodland mansion has a new hidden basement with sculk. Right-click the note block under the sculk to start the boss fight.
The boss has 15 attacks, 2 phases, and 2 new enchantments (Hallucinate and Wingbeat).

The **Lost Eye** is now a boss drop only. How it works, exactly:

- **Chest loot removed.** End Remastered adds the Lost Eye to `minecraft:chests/abandoned_mineshaft` through a loot modifier (`data/endrem/loot_modifiers/lost_eye.json`), which injects its own table `endrem:minecraft/chests/abandoned_mineshaft`. The data mod ships `data/endrem/loot_table/minecraft/chests/abandoned_mineshaft.json` as an empty table (`"pools": []`). It loads after End Remastered (`fabric:resource_load_order` -> `after: ["endrem"]`), so the empty table wins. No mineshaft chest gives the Lost Eye.
- **Boss drop added.** The Illusioner mod has no loot table file: its drops come from code (`BossLoot` / `EncounterLoot`, which drop only enchantment pages). So the data mod adds an advancement `data/axolochismp_data/advancement/lost_eye_illusioner.json` with the trigger `minecraft:player_killed_entity` for the entity `illusioner:illusioner`. It runs the function `axolochismp_data:lost_eye_drop` (`give @s endrem:lost_eye 1`).
- **What the player sees.** The player who lands the last hit gets the Lost Eye straight into their inventory when The Illusioner dies, with a short gold message. It is not a world item, so another player cannot pick it up from the floor.
- **Limits.** If the boss dies without a player kill (for example from a command or a non-player source), no eye drops. Players who already took the Lost Eye from a mineshaft chest in an old world keep it.
- **Entity id check.** `illusioner:illusioner` was read from The Illusioner jar (`ModEntities`, entity lang key `entity.illusioner.illusioner`). The loot table path was read from the End Remastered jar.

The LevelZ requirement for the Lost Eye is now **Magic 20** (mid tier), up from Magic 10, because it is a chapter 7 boss drop. The Illusioner itself is a boss, not gear, so it has no LevelZ entry (LevelZ 26.3 only gates items).

## RAM

No performance mods are in this pack. The worldgen, biome, sound, and boss mods still do the heavy work.

- The target for the client is **2 to 4 GB**.
- **2 GB is not realistic** for this pack without performance mods. 26.3 with Biomes O' Plenty, Better Nether, Ice and Fire, and the boss mods will stutter or crash on 2 GB.
- **4 GB is the safe minimum.** Use 4 GB for a low view distance (8 to 10 chunks) and 6 GB if you keep the default view distance or play near several bosses.
- Give the server RAM based on player count, and test with a small world first. Check chunk load times and TPS before you invite players to the live SMP.

## Install

> Repo name note: `Axellgamer/axolochismp` already exists as the old server repo (`AXOLOCHISMP`, `bungee/` and `server/`). GitHub names are not case-sensitive, so this pack lives in **`Axellgamer/axolochismp-pack`** instead. Rename either repo if you want the short name for the pack.

### Option A: Modrinth App or Prism (`.mrpack`)

1. Download `axolochismp-1.4.0.mrpack` from the [Releases page](../../releases).
2. In the Modrinth App: **Create profile > Import from file** and pick the `.mrpack`.
   In Prism Launcher: **Add Instance > Import** and pick the `.mrpack`.
3. Set the instance Java to **Java 25** and give it **4 GB** of RAM (6 GB is better).
4. Start the game.

The six CurseForge mods download from the CurseForge CDN (`edge.forgecdn.net`).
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
- `data-mod/axolochismp-data-1.3.0.jar` into `mods/`,
- `config/` into the instance folder (client and server).

The old `data-mod/axolochismp-data-1.0.0.jar`, `1.1.0.jar`, and `1.2.0.jar` stay in the repo only so the old releases still install.

## Compatibility launch test: Cinematic Delight + Cinematic Interactions + Farmer's Delight

Do this on the first boot of a clean test instance, before the live SMP:

1. Craft a Cooking Pot, a Skillet, and a Cutting Board. Cook one meal in the pot and fry one in the skillet.
2. Eat a Farmer's Delight meal.
3. Place a 3D Placeable Food item.
4. Check `logs/latest.log` for animation or interaction errors from `cinematic`, `cinematic_delight`, and `farmersdelight`.
5. Try one melee hit with Better Combat, Punchy!, and Runes active.
6. Go to a woodland mansion, right-click the note block under the sculk in the basement, and test the boss fight. Check that the Lost Eye arrives in your inventory when The Illusioner dies, and that a mineshaft chest no longer gives it.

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
| Immersive Aircraft | aircraft controls | Check they do not clash with Do a Barrel Roll. |

Paragliders and Create: Fly are not in the pack, so they have no keys to clean up.

## LevelZ gating

LevelZ 26.3 restrictions use **skill levels**, not one overall player level.
The pack maps your bands onto the skill that matches the item:

| Band | Skill level | Gear |
| --- | --- | --- |
| Early | 1 to 20 | Compasses, Traveler's Backpack, Warp Stone, Rune Crafting Altar, Arcane Stone, 15 End Remastered eyes (Magic 10), Lost Eye (Magic 20, The Illusioner drop) |
| Mid | 20 to 40 | MedievalWeapons, Epic Knights, Wizards, Paladins & Priests, Archers, Rogues & Warriors, Jewelry, Rune stones, AdventureZ gilded netherite |
| High | 40 to 60 | Advanced Netherite (40 to 55), Mythic Upgrades (45 to 55) |
| Endgame | 60+ | Ice and Fire dragonbone (60), dragonscale armor (60), dragonsteel (65) |

- Skills used: `melee` (swords, axes, maces), `archery` (bows, crossbows), `defense` (armor, shields), `mining` (pickaxes, shovels, hoes), `magic` (staves, wands, spell books, runes, eyes), `constitution` and `agility` (travel items).
- The default LevelZ skill cap is 20. The data mod overrides all 12 skills to a cap of **100**, so the 60+ tier is reachable.
- Vanilla restrictions from LevelZ stay on. Every pack entry uses `"replace": false`.
- 1,183 items in 65 groups. Full table: [docs/LEVELZ_GATING.md](docs/LEVELZ_GATING.md).
- Item ids were taken from the downloaded jars, not from memory.
- Archers, Rogues & Warriors, and Jewelry gear is gated again at the same mid-tier levels as in 1.0.0: Archery 20 to 30 for quivers and bows, Melee and Defense 25 to 40 for rogue gear, and Magic 25 or 35 for rings and necklaces.
- Gating for Better End was removed with that mod. The Lost Eye entry stays at Magic 20 and was not touched.

## Waybound Guild Journal

`config/waybound/quests/pack.json` is the ship-with-the-pack book for Waybound 3.3 (book schema 1, revision 5).

- **Schema fixed in 1.3.0.** Chapter and quest icons are no longer top-level fields. They are `appearance.icon` -> `{"kind":"item","resource":"<item id>"}`. Every quest has `position` -> `{"x": int, "y": int}`. The book enables `journals.story` and `journals.quests`. Chapters have no icon, position, or other unknown fields. This was read from the classes inside the Waybound 3.3 Fabric jar, not guessed.
- **202 quests in 9 chapters** (First Steps 30, Hearth & Harvest 34, Sky, Saddle & Motion 15, Steel & Combat 17, Runes, Relics & Spellcraft 22, Delving & World Discovery 26, Monster Hunts & Apex Bosses 23, The Sixteen Eyes Ledger 20, Beyond the Rift 15).
- One ledger entry for each of the 16 End Remastered eyes, with its lore hint, source, or recipe. The Lost Eye entry points at the woodland mansion and The Illusioner.
- **The Illusioner** in chapter 7 (kill `illusioner:illusioner`, reward 600 XP) and **The Lost Eye** claim quest (`ch7_lost_eye_claimed`) stay.
- **Backpack Bound** (`ch1_backpack_bound`) is an early chapter 1 quest: craft and equip `travelersbackpack:standard`, then craft a Backpack Tank and Iron Tier Upgrade.
- New early game quests cover wood, stone, iron, gold, and diamond tools and armor, first bed, first furnace, first diamond, first Nether trip, first enchant, first trade, Waystone, compasses, Carry On, VeinMiner, RightClickHarvest, Easy Anvils, Zoomify, and Falling Leaves.
- New cooking and storage quests cover Farmer's Delight meals, Chef's Delight trading, More Delight, Ube's Delight, Rustic Delight, Storage Delight, Crate Delight, and 3D Placeable Food.
- New mid and late quests cover Icy's Better Horses, Immersive Aircraft, Do a Barrel Roll, Punchy! and Punchy! Moves, Better Combat, MedievalWeapons, Epic Knights, Axes Are Weapons, Runes, Wizards, Paladins & Priests, Archers, Rogues & Warriors, Jewelry, Biomes O' Plenty biomes, ATi Structures, MVS, Dungeons and Taverns, Better Nether biomes, cave exploration, The Graveyard, Ice and Fire dragons, Bosses of Mass Destruction, AdventureZ, VoidZ, Friends&Foes, Naturalist, Boss Checklist, VoidZ, Mythic Upgrades, Advanced Netherite, and the End.
- Full list: [docs/WAYBOUND_BOOK.md](docs/WAYBOUND_BOOK.md).
- New worlds load this book automatically. **Existing worlds keep their old book:** import `config/waybound/quests/pack.json` in **Pack Creator > Import**, or set it as the starter book. The old broken file does not update by itself.
- Two blueprint quests are not in the book: Silent Gear (4.4, 4.5) and Paragliders (3.2). Those mods have no 26.3 Fabric build.
- Blueprint text that named Terralith or Tectonic was changed to Biomes O' Plenty.

### Quests changed in 1.1.0, 1.2.0, 1.3.0, and 1.4.0

Quests that stay out because their mods stay cut:

| Quest id | Title | Mod cut |
| --- | --- | --- |
| `ch3_skyward_engineering` | Skyward Engineering | Create: Fly |
| `ch6_towers_and_towns` | Towers & Towns | Towns and Towers, Repurposed Structures |
| `ch6_into_the_abyss` | Into the Abyss | Alex's Caves Continued |
| `ch9_horizons_of_better_end` | Horizons of Better End | Better End |
| `ch9_depths_of_better_nether` | Depths of Better Nether | Dropped in 1.3.0 by request (Better Nether stays installed; chapter 6 has its biome quests) |

Quests back in 1.2.0:

| Quest id | Title | Items checked |
| --- | --- | --- |
| `ch2_rustic_pantry` | Rustic Pantry | `cratedelight:apple_crate`, `storagedelight:acacia_drawer`, plus 3 meals from Rustic Delight or More Delight |
| `ch5_keen_eye` | Keen Eye | `archers:composite_longbow`, `archers:heavy_crossbow` |
| `ch5_shadow_step` | Shadow Step | `rogues:iron_dagger`, `rogues:assassin_armor_chest` |
| `ch5_jewelers_touch` | Jeweler's Touch | `jewelry:citrine_ring`, `jewelry:citrine_necklace` |

Also:

- The temporary `ch2_delightful_pantry` quest from 1.1.0 is gone. `ch2_rustic_pantry` replaces it.
- `ch3_ace_pilot`, `ch9_rift_walker`, and `ch9_mythic_ascension` keep the prerequisites they got in 1.1.0.
- Chapter 5 intro names Archers, Rogues & Warriors, and magical jewelry again.
- *The Illusioner* quest and the Lost Eye ledger entry are unchanged in 1.2.0 and 1.3.0.
- 1.3.0 fixes the Waybound schema (icons moved into `appearance.icon`, positions added, journals enabled), adds the backpack quest, drops the chapter 9 Better Nether quest, and expands the book to 205 quests.
- 1.3.1 adds the required `count` to every objective (`count: 1` for checkmark) and bumps the book revision to 5. Quest content is unchanged.
- 1.4.0 drops the 3 Mutant Monsters quests and points the 8 later chapter 7 prerequisites at `ch4_knight_of_the_realm`. The book revision is 6.
- Quest count: 68 in 1.0.0, 62 in 1.1.0, 65 in 1.2.0, 205 in 1.3.0 and 1.3.1, 202 in 1.4.0.

## CurseForge picks (exact files)

| Mod | File | File ID | Forge project ID |
| --- | --- | --- | --- |
| Cinematic Interactions | `Cinematic Interaction-Fabric-26.3-0.18.30.jar` (beta, 0.18.x, newest 26.3 Fabric) | 9345442 | 1743441 |
| Cinematic Delight | `cinematic-delight-0.3.0-fabric26.3.jar` (client only) | 9971166 | 1776645 |
| Waybound [Quests & Story] | `waybound-3.3-mc26.3-neoforge-fabric.jar` (3.3, 26.3) | 10647603 | 1844249 |
| Bosses of Mass Destruction Reforged | `bosses_of_mass_destruction-26.3-fabric-1.3.0.jar` | 10266931 | 1809432 |
| Ice and Fire Fabric (britoandaur) | `IceAndFire-Fabric-26.3-1.0.13-beta.jar` | 10324557 | 1757205 |
| The Illusioner (Fqkeh) | `the-illusioner-1.6.1-26.3.jar` (1.6.1+26.3) | 10602238 | 1805888 |

All six were fetched through the CurseForge proxy worker. Each `mods/*.pw.toml` has the download URL, SHA-1 hash, file ID, and project ID.

## Not in the pack

No 26.3 Fabric build exists for these approved mods, so they are left out (no substitutes):

| Mod | Why |
| --- | --- |
| Silent Gear | 26.3 and 26.4 files on Modrinth are NeoForge only. No Fabric build. |
| Paragliders | The 26.3 file on Modrinth is NeoForge only. No Fabric build. |

Excluded on purpose, as requested: performance mods (Sodium, Lithium, FerriteCore, ImmediatelyFast, Iris, Krypton, C2ME, Dynamic FPS, and others), Immersive Melodies, Explosive Enhancement, Simple Voice Chat, minimaps and world maps, Jade, The Lost Cities, Terralith, Tectonic, Beserk Craft, Iron's Spells 'n Spellbooks.
Biomes O' Plenty is the only biome mod.

Notes:

- `MoogsVoyagerStructures-universal-1.21-5.2.1.jar` keeps "1.21" in its filename. It is the official newest Modrinth release listed for 26.3 Fabric, so it stays.
- Modrinth lists "Fluid & Foolish" as a required project for Punchy! Moves. It is a datapack, not a mod, and Punchy! Moves does not depend on it in `fabric.mod.json`. It is not in the pack.
- Libraries in the mod list that nothing requires on 26.3 are not added. The pack check confirms every `depends` entry of every jar is satisfied by a jar in the pack or by a jar bundled inside it.

## Pack check

```
python3 tools/pack_check.py --cache /tmp/mods --online
```

Last run on 2026-12-30: **no failures**.

- 110/110 mod files present, SHA-1, SHA-512, and size match, every jar is a Fabric mod.
- All 110 download URLs answered.
- No missing required dependency.
- No duplicate top-level mod id.
- No 1.21 or NeoForge file. Three warnings: the universal MVS filename above, and nested `bundleapi` and `midnightlib` copies bundled by other jars while a top-level jar also ships them (Fabric Loader keeps one copy).
- `.mrpack`, `index.toml`, and `pack.toml` hashes match.
- Waybound book: 9 chapters, 202 quests, icons in `appearance.icon`, quest positions, zero unknown fields per the Waybound 3.3 validator, objective `data.count` present and valid (`count: 1` for checkmark), 16/16 eyes, Illusioner boss quest, backpack quest, the 4 restored addon quests, removed-mod quests absent, no mutantmonsters content, all ids resolve.
- Addons and their libraries are in; the 5 big cuts and the 3 mods cut in 1.4.0 stay out.
- `.mrpack` carries all config overrides: LevelZ, Waybound, Naturalist, Graveyard, AdventureZ, Friends & Foes, and Ice and Fire.
- LevelZ: 1,183 items, 65 groups, known skills only, real item ids, no item in two groups, Archers/Rogues/Jewelry gating in the 20 to 40 band, Lost Eye at Magic 20, Traveler's Backpack at Agility 5 (not blocked at start), skill cap raised to 100.
- Lost Eye: End Remastered still injects `endrem:lost_eye` into `minecraft:chests/abandoned_mineshaft` at the exact table the data mod overrides with an empty table; the data jar has the empty loot table, the `illusioner:illusioner` kill advancement, the drop function, and loads after `endrem`.

Without `--cache` and `--online` the check reads only files in this repo.

## Rebuild

```
python3 tools/build_index.py  # tools/item_index.json from /tmp/analysis.json
python3 tools/build_data.py   # LevelZ data + Lost Eye data + data-mod/axolochismp-data-1.3.0.jar
python3 tools/build_book.py   # config/waybound/quests/pack.json
python3 tools/build_pack.py   # pack.toml, mods/*.pw.toml, index.toml, dist/*.mrpack
python3 tools/build_docs.py   # docs/LEVELZ_GATING.md, docs/WAYBOUND_BOOK.md
python3 tools/pack_check.py --cache /tmp/mods --online
```

`tools/build_pack.py` reads `/tmp/all_mods.json`, `/tmp/analysis.json`, and `/tmp/mods/` (the download cache). `tools/mods.lock.json` is the committed lock file with every mod, URL, hash, id, and dependency.

## Files

```
pack.toml                     packwiz pack (MC 26.3, Fabric 0.20.1, Java 25)
index.toml                    packwiz file index
mods/*.pw.toml                110 mod files + the data mod
config/levelz.json5           LevelZ config
config/waybound/quests/pack.json   Waybound Guild Journal
config/naturalist-server.properties, config/graveyard.json5, config/adventurez.toml, config/friendsandfoes.json, config/iceandfire_fabric.json   spawn configs (1.4.0)
data-mod/                     source and jars of axolochismp-data (1.3.0, plus 1.2.0, 1.1.0, and 1.0.0 for the old releases)
dist/axolochismp-1.4.0.mrpack Modrinth pack file (release asset)
docs/                         LevelZ gating table and full quest list
tools/                        build and pack check scripts, mod lock, item index
```

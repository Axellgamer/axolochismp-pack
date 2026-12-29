# Waybound Guild Journal

`config/waybound/quests/pack.json` is the ship-with-the-pack quest book (Waybound 3.3, book schema 1).
Waybound writes this same file when a creator picks *Publish > This world and new worlds*.

Format notes:
- Waybound 3.3 is closed source. The format comes from the example book inside the 26.3 jar (`waybound/examples/first_frontier.json`), the jar's own validator classes, and the Waybound wiki pages *Publish a book & set defaults* and *Portable packs & artwork*.
- The book uses only objective types `waybound:have`, `waybound:kill`, and `waybound:checkmark`, and rewards `waybound:item` and `waybound:xp`.
- Every item and entity id was checked against the downloaded jars (`tools/item_index.json`).

## The Lost Eye and The Illusioner (added in 1.1.0)

- The Lost Eye is no longer found in chests. `data/endrem/loot_table/minecraft/chests/abandoned_mineshaft.json` in the data mod replaces the table that End Remastered injects into `minecraft:chests/abandoned_mineshaft` with an empty table.
- The Illusioner drops its loot from code, not from a loot table. So the data mod uses an advancement (`data/axolochismp_data/advancement/lost_eye_illusioner.json`) that fires when a player kills `illusioner:illusioner`. It runs `axolochismp_data:lost_eye_drop` (`give @s endrem:lost_eye 1`).
- Result: when the player who lands the last hit defeats The Illusioner, the Lost Eye goes straight into that player's inventory. It is not a world item, and another player cannot pick it up.
- The data mod loads after End Remastered (`fabric:resource_load_order` -> `after: ["endrem"]`) so the empty loot table wins.

## Changed in 1.1.0 and 1.2.0

- 1.1.0 removed quests for Create: Fly, Towns and Towers, Repurposed Structures, Alex's Caves Continued, and Better End. Those 4 quests stay out. It also added *The Illusioner* in chapter 7.
- 1.2.0 brought back the storage, food, and RPG addons, so their 4 quests return: *Rustic Pantry* (`ch2_rustic_pantry`), *Keen Eye* (`ch5_keen_eye`), *Shadow Step* (`ch5_shadow_step`), and *Jeweler's Touch* (`ch5_jewelers_touch`). The Lost Eye and The Illusioner are unchanged.

## How to use it

- New worlds get the book automatically from `config/waybound/quests/pack.json`.
- Existing worlds keep their own book. To load it there: enable editing in-game, open *Pack Creator > Import* and import `config/waybound/quests/pack.json`, or set it as the starter book.
- To change quests, edit in-game in *Pack Creator* and publish to *This world and new worlds*, or edit the JSON and run `python3 tools/build_book.py` / `tools/pack_check.py`.

Chapters: **9**. Quests: **65**.

## First Steps & Homestead

`axolochismp:first_steps` - Survive, settle down, and learn to navigate without a minimap. Then take your first Guild contract.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Open the Ledger** (`ch1_open_the_ledger`) | checkmark (press Mark Done) | `minecraft:bread` x8, 50 XP | - |
| **Roots & Shelter** (`ch1_roots_and_shelter`) | have `minecraft:crafting_table` x1; have `minecraft:red_bed` x1 | `minecraft:oak_planks` x32, `minecraft:torch` x16, 75 XP | `ch1_open_the_ledger` |
| **The Waystone Network** (`ch1_waystone_network`) | checkmark (press Mark Done) | `waystones:warp_stone` x1, 75 XP | `ch1_roots_and_shelter` |
| **Wayfarer's Instinct** (`ch1_wayfarers_instinct`) | have `naturescompass:naturescompass` x1; have `explorerscompass:explorerscompass` x1 | `minecraft:leather` x4, `minecraft:paper` x8, 75 XP | `ch1_roots_and_shelter` |
| **First Guild Contract** (`ch1_first_guild_contract`) | checkmark (press Mark Done) | `minecraft:emerald` x8, 100 XP | `ch1_waystone_network` |
| **Backpack Bound** (`ch1_backpack_bound`) | have `travelersbackpack:standard` x1 | `minecraft:leather` x6, `minecraft:iron_ingot` x2, 75 XP | `ch1_roots_and_shelter` |
| **Lift & Carry** (`ch1_lift_and_carry`) | checkmark (press Mark Done) | `minecraft:lead` x2, `minecraft:name_tag` x1, 75 XP | `ch1_roots_and_shelter` |
| **Lumber & Vein** (`ch1_lumber_and_vein`) | checkmark (press Mark Done) | `minecraft:iron_ingot` x8, `minecraft:wheat_seeds` x8, 75 XP | `ch1_roots_and_shelter` |

## Hearth, Harvest & Taverns

`axolochismp:hearth_harvest` - Build a kitchen that feeds the SMP. Farmer's Delight and its add-ons are the heart of every tavern.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **The Cooking Pot** (`ch2_the_cooking_pot`) | have `farmersdelight:cooking_pot` x1; have `farmersdelight:skillet` x1; have `farmersdelight:stove` x1 | `minecraft:bone_meal` x16, `minecraft:wheat_seeds` x8, 100 XP | `ch1_lumber_and_vein` |
| **Cutting Board Mastery** (`ch2_cutting_board_mastery`) | have `farmersdelight:cutting_board` x1; have `farmersdelight:iron_knife` x1 | `minecraft:cooked_beef` x4, 75 XP | `ch2_the_cooking_pot` |
| **Chef's Apprentice** (`ch2_chefs_apprentice`) | checkmark (press Mark Done) | `minecraft:emerald` x6, 100 XP | `ch2_cutting_board_mastery` |
| **Tropical Tastes** (`ch2_tropical_tastes`) | have `ubesdelight:halo_halo` x1; have `ubesdelight:milk_tea_ube` x1 | `ubesdelight:pandesal` x4, `ubesdelight:cookie_ube` x4, 100 XP | `ch2_the_cooking_pot` |
| **Rustic Pantry** (`ch2_rustic_pantry`) | have `cratedelight:apple_crate` x1; have `storagedelight:acacia_drawer` x1; checkmark (press Mark Done) | `minecraft:golden_apple` x2, 150 XP | `ch2_cutting_board_mastery` |
| **Feast on the Table** (`ch2_feast_on_the_table`) | have `placeable_food:big_hamburger` x1; have `placeable_food:bread` x1 | `minecraft:lantern` x8, 150 XP | `ch2_cutting_board_mastery` |
| **Supply the Guild** (`ch2_supply_the_guild`) | checkmark (press Mark Done) | `minecraft:emerald` x12, 200 XP | `ch2_feast_on_the_table` |

## Sky, Saddle & Motion

`axolochismp:sky_saddle_motion` - Master ground, air, and Create travel across Biomes O' Plenty and the deep caves.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Saddle Up** (`ch3_saddle_up`) | checkmark (press Mark Done) | `minecraft:golden_carrot` x8, 100 XP | `ch2_the_cooking_pot` |
| **Wings of Timber** (`ch3_wings_of_timber`) | have `immersive_aircraft:airship` x1 | `minecraft:coal` x32, `minecraft:iron_ingot` x8, 150 XP | `ch3_saddle_up` |
| **Ace Pilot** (`ch3_ace_pilot`) | have `minecraft:elytra` x1; checkmark (press Mark Done) | `minecraft:firework_rocket` x32, 250 XP | `ch3_wings_of_timber` |

## Steel & Combat

`axolochismp:steel_silent_forging` - Master melee weapons, shields, and anvil work with Better Combat, MedievalWeapons, and Epic Knights.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Feel the Impact** (`ch4_feel_the_impact`) | kill `minecraft:zombie` x3; checkmark (press Mark Done) | `minecraft:cooked_beef` x8, 100 XP | `ch1_lumber_and_vein` |
| **Better Than Vanilla** (`ch4_better_than_vanilla`) | have `medievalweapons:iron_long_sword` x1; have `medievalweapons:iron_big_axe` x1 | `minecraft:iron_ingot` x8, 150 XP | `ch4_feel_the_impact` |
| **Knight of the Realm** (`ch4_knight_of_the_realm`) | have `magistuarmory:knight_chestplate` x1; have `magistuarmory:steel_heatershield` x1 | `minecraft:iron_ingot` x16, 200 XP | `ch4_better_than_vanilla` |
| **Easy Maintenance** (`ch4_easy_maintenance`) | checkmark (press Mark Done) | `minecraft:experience_bottle` x8, 150 XP | `ch4_knight_of_the_realm` |

## Runes, Relics & Spellcraft

`axolochismp:runes_relics_spellcraft` - Unlock Spell Engine classes (Wizards, Paladins & Priests, Archers, Rogues & Warriors), Runes, and magical jewelry.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Awakening the Craft** (`ch5_awakening_the_craft`) | have `runes:crafting_altar` x1; have `runes:arcane_stone` x1 | `minecraft:lapis_lazuli` x16, 150 XP | `ch4_feel_the_impact` |
| **Path of the Wizard** (`ch5_path_of_the_wizard`) | have `wizards:staff_fire` x1; have `wizards:spell_book_arcane` x1 | `minecraft:lapis_lazuli` x8, 200 XP | `ch5_awakening_the_craft` |
| **Oath of the Light** (`ch5_oath_of_the_light`) | have `paladins:holy_staff` x1; have `paladins:spell_book_paladin` x1 | `minecraft:gold_ingot` x8, 200 XP | `ch5_awakening_the_craft` |
| **Keen Eye** (`ch5_keen_eye`) | have `archers:composite_longbow` x1; have `archers:heavy_crossbow` x1 | `minecraft:arrow` x64, `minecraft:feather` x16, 200 XP | `ch5_awakening_the_craft` |
| **Shadow Step** (`ch5_shadow_step`) | have `rogues:iron_dagger` x1; have `rogues:assassin_armor_chest` x1 | `minecraft:golden_apple` x2, 200 XP | `ch5_awakening_the_craft` |
| **Jeweler's Touch** (`ch5_jewelers_touch`) | have `jewelry:citrine_ring` x1; have `jewelry:citrine_necklace` x1 | `jewelry:citrine` x2, `jewelry:jade` x2, 200 XP | `ch5_awakening_the_craft` |

## Delving & World Discovery

`axolochismp:delving_world_discovery` - Explore overworld biomes, structures, and the deep caves.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Cartographer's Tour** (`ch6_cartographers_tour`) | checkmark (press Mark Done) | `minecraft:spyglass` x1, 150 XP | `ch1_wayfarers_instinct` |
| **Ruins of the Past** (`ch6_ruins_of_the_past`) | checkmark (press Mark Done) | `minecraft:cooked_beef` x8, `minecraft:torch` x16, 150 XP | `ch6_cartographers_tour` |
| **Tavern Crawler** (`ch6_tavern_crawler`) | checkmark (press Mark Done) | `minecraft:emerald` x8, 150 XP | `ch6_ruins_of_the_past` |
| **Wild Encounters** (`ch6_wild_encounters`) | checkmark (press Mark Done) | `minecraft:golden_apple` x2, `minecraft:lead` x2, 150 XP | `ch6_cartographers_tour` |

## Monster Hunts & Apex Bosses

`axolochismp:monster_hunts_apex_bosses` - Check off threats from Boss Checklist and bring down every major boss.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Mutant Outbreak** (`ch7_mutant_outbreak`) | checkmark (press Mark Done) | `mutantmonsters:chemical_x` x1, 300 XP | `ch4_knight_of_the_realm` |
| **The Illusioner** (`ch7_the_illusioner`) | kill `illusioner:illusioner` x1 | 600 XP | `ch7_mutant_outbreak` |
| **Whispers in the Crypt** (`ch7_whispers_in_the_crypt`) | kill `graveyard:reaper` x1 | `minecraft:iron_ingot` x16, `minecraft:gold_ingot` x8, 300 XP | `ch7_mutant_outbreak` |
| **Dragon Slayer** (`ch7_dragon_slayer`) | checkmark (press Mark Done); kill `iceandfire_fabric:pixie` x1 | `minecraft:diamond` x4, 500 XP | `ch7_whispers_in_the_crypt` |
| **The Night Lich** (`ch7_the_night_lich`) | kill `bosses_of_mass_destruction:lich` x1 | `bosses_of_mass_destruction:soul_star` x1, 500 XP | `ch7_mutant_outbreak` |
| **The Nether Gauntlet** (`ch7_nether_gauntlet`) | kill `bosses_of_mass_destruction:gauntlet` x1 | `minecraft:netherite_scrap` x2, 500 XP | `ch7_the_night_lich` |
| **The Void Blossom** (`ch7_void_blossom`) | kill `bosses_of_mass_destruction:void_blossom` x1 | `minecraft:experience_bottle` x8, 500 XP | `ch7_nether_gauntlet` |
| **The Obsidilith** (`ch7_obsidilith`) | kill `bosses_of_mass_destruction:obsidilith` x1 | `bosses_of_mass_destruction:obsidian_heart` x1, 600 XP | `ch7_void_blossom` |
| **Trials of AdventureZ** (`ch7_trials_of_adventurez`) | kill `adventurez:blackstone_golem` x1 | `adventurez:gilded_netherite_fragment` x2, 300 XP | `ch7_mutant_outbreak` |

## The Sixteen Eyes Ledger

`axolochismp:sixteen_eyes_ledger` - Track all 16 End Remastered eyes. Each entry gives a lore hint for its biome, structure, boss, or recipe.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Gather 4/16 Eyes: The First Glimmers** (`ch8_first_glimmers`) | checkmark (press Mark Done) | `waystones:warp_stone` x1, `minecraft:enchanted_golden_apple` x1, 200 XP | - |
| **Gather 8/16 Eyes: Halfway to the Void** (`ch8_halfway_to_the_void`) | checkmark (press Mark Done) | `minecraft:diamond` x6, 300 XP | `ch8_first_glimmers` |
| **Gather 12/16 Eyes: The Portal Calls** (`ch8_portal_calls`) | checkmark (press Mark Done) | `minecraft:netherite_upgrade_smithing_template` x1, `minecraft:experience_bottle` x8, 400 XP | `ch8_halfway_to_the_void` |
| **Gather 16/16 Eyes: The Eye Ledger Complete** (`ch8_eye_ledger_complete`) | checkmark (press Mark Done) | `minecraft:diamond` x8, 1000 XP | `ch8_portal_calls` |
| **Old Eye** (`eye_old_eye`) | have `endrem:old_eye` x1 | 150 XP | - |
| **Rogue Eye** (`eye_rogue_eye`) | have `endrem:rogue_eye` x1 | 150 XP | - |
| **Nether Eye** (`eye_nether_eye`) | have `endrem:nether_eye` x1 | 150 XP | - |
| **Cold Eye** (`eye_cold_eye`) | have `endrem:cold_eye` x1 | 150 XP | - |
| **Corrupted Eye** (`eye_corrupted_eye`) | have `endrem:corrupted_eye` x1 | 150 XP | - |
| **Magical Eye** (`eye_magical_eye`) | have `endrem:magical_eye` x1 | 150 XP | - |
| **Black Eye** (`eye_black_eye`) | have `endrem:black_eye` x1 | 150 XP | - |
| **Lost Eye** (`eye_lost_eye`) | have `endrem:lost_eye` x1 | 150 XP | - |
| **Cursed Eye** (`eye_cursed_eye`) | have `endrem:cursed_eye` x1 | 150 XP | - |
| **Guardian Eye** (`eye_guardian_eye`) | have `endrem:guardian_eye` x1 | 150 XP | - |
| **Wither Eye** (`eye_wither_eye`) | have `endrem:wither_eye` x1 | 150 XP | - |
| **Exotic Eye** (`eye_exotic_eye`) | have `endrem:exotic_eye` x1 | 150 XP | - |
| **Undead Eye** (`eye_undead_eye`) | have `endrem:undead_eye` x1 | 150 XP | - |
| **Witch Eye** (`eye_witch_eye`) | have `endrem:witch_eye` x1 | 150 XP | - |
| **Evil Eye** (`eye_evil_eye`) | have `endrem:evil_eye` x1 | 150 XP | - |
| **Cryptic Eye** (`eye_cryptic_eye`) | have `endrem:cryptic_eye` x1 | 150 XP | - |

### Eye ledger hints

| Eye | Item | Lore hint |
| --- | --- | --- |
| Old Eye | `endrem:old_eye` | Lore: it once belonged to one of the great Sandworms. Found in desert pyramid chests. |
| Rogue Eye | `endrem:rogue_eye` | Lore: it is said to have taught our ancestors redstone. Found in jungle temple chests. |
| Nether Eye | `endrem:nether_eye` | Lore: lost by a demon in the battle between the Aether and the Nether. Found in Nether fortress chests. |
| Cold Eye | `endrem:cold_eye` | Lore: left behind by the Iceologers before they vanished. Found in igloo basement chests. |
| Corrupted Eye | `endrem:corrupted_eye` | Lore: the eye of a greedy king. Found in pillager outpost chests. |
| Magical Eye | `endrem:magical_eye` | Lore: without this eye, the Evoker has no power. Found in woodland mansion chests or dropped by an Evoker. |
| Black Eye | `endrem:black_eye` | Lore: pirates say it gave sight to the Black Pearl. Found in buried treasure chests. |
| Lost Eye | `endrem:lost_eye` | Lore: forged by the first blacksmiths of time. Lost in the hidden basement under a woodland mansion. Defeat The Illusioner to claim it. |
| Cursed Eye | `endrem:cursed_eye` | Lore: the Piglins swore to protect it with their lives. Found in bastion treasure room chests. |
| Guardian Eye | `endrem:guardian_eye` | Lore: it has seen many warriors drown in the deep sea. Dropped by an Elder Guardian. |
| Wither Eye | `endrem:wither_eye` | Lore: it has witnessed destruction. Dropped by the Wither. |
| Exotic Eye | `endrem:exotic_eye` | Lore: rumors say it leads to Atlantis. Craft it from 1 conduit, 1 each of bubble, fire, horn, and tube coral, 2 glow ink sacs, and 1 Eye of Ender. |
| Undead Eye | `endrem:undead_eye` | Lore: a memory of past lives. Craft it from an Undead Soul (skeleton horse drop), a bone, rotten flesh, a ghast tear, and a phantom membrane. |
| Witch Eye | `endrem:witch_eye` | Lore: it has seen ancient brewing recipes. Craft it from 1 Eye of Ender and 1 Witch Pupil (witch drop). |
| Evil Eye | `endrem:evil_eye` | Lore: a holy talisman against bad luck. Buy it from a master-level Cleric villager for emeralds and a rabbit's foot. |
| Cryptic Eye | `endrem:cryptic_eye` | Lore: patience is the road to wisdom. It has a small chance to appear when you enchant an item at an enchanting table. |

## Beyond the Rift

`axolochismp:beyond_the_rift` - Conquer Better Nether, VoidZ, and the endgame gear tiers.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Depths of Better Nether** (`ch9_depths_of_better_nether`) | checkmark (press Mark Done) | `minecraft:netherite_scrap` x2, `minecraft:blaze_rod` x4, 300 XP | `ch7_nether_gauntlet` |
| **Rift Walker** (`ch9_rift_walker`) | have `voidz:void_stone` x1; kill `adventurez:void_shadow` x1 | 1000 XP | `ch8_eye_ledger_complete`, `ch9_depths_of_better_nether` |
| **Mythic Ascension** (`ch9_mythic_ascension`) | checkmark (press Mark Done) | `minecraft:diamond` x8, 500 XP | `ch9_depths_of_better_nether` |
| **Beyond Netherite** (`ch9_beyond_netherite`) | checkmark (press Mark Done) | `minecraft:firework_rocket` x16, 1000 XP | `ch9_mythic_ascension` |


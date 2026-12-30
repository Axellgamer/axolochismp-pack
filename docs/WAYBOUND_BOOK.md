# Waybound Guild Journal

`config/waybound/quests/pack.json` is the ship-with-the-pack quest book (Waybound 3.3, book schema 1).
Waybound writes this same file when a creator picks *Publish > This world and new worlds*.

Format notes:
- Waybound 3.3 is closed source. The format was read from the Fabric jar inside the Waybound bundle: `waybound/examples/first_frontier.json`, `waybound/defaults/empty.json`, and the bytecode of `dev/muted/waybound/content/PackValidator$Check` plus `ObjectiveTypes`.
- `tools/pack_check.py` now mirrors the Waybound 3.3 validator field lists and fails on any unknown field.
- Top-level fields: `schema`, `id`, `revision`, `title`, `chapters`, `types`, `quests`, `journals`, `reputation_groups`, `chapter_text`, `features`, `settings`.
- Chapter fields: `id`, `title`, `subtitle`, `ownership`, `introduction`, `completion`, `tree`, `quest_groups`, `chapter_group`, `journey`, `appearance`, `hidden_from_journal`, `ftb_source_visibility`, `ftb_source`. A chapter has no `icon` or `position` field.
- Quest fields include `id`, `title`, `description`, `hint`, `chapter`, `ownership`, `prerequisites`, `objectives`, `rewards`, `appearance`, `position` and the other validator fields. A quest has no top-level `icon` field.
- Icons are `appearance.icon` -> `{"kind": "item", "resource": "<item id>"}` on both chapters and quests.
- Positions are `position` -> `{"x": <int>, "y": <int>}` on quests, in the -8192..8192 range.
- `journals` is `{"story": true, "quests": true}` so the book shows in the Story Journal.
- The book uses only objective types `waybound:have`, `waybound:craft`, `waybound:kill`, and `waybound:checkmark`, and rewards `waybound:item` and `waybound:xp`.
- Every item and entity id was checked against the downloaded jars (`tools/item_index.json`).

## The Lost Eye and The Illusioner (added in 1.1.0)

- The Lost Eye is no longer found in chests. `data/endrem/loot_table/minecraft/chests/abandoned_mineshaft.json` in the data mod replaces the table that End Remastered injects into `minecraft:chests/abandoned_mineshaft` with an empty table.
- The Illusioner drops its loot from code, not from a loot table. So the data mod uses an advancement (`data/axolochismp_data/advancement/lost_eye_illusioner.json`) that fires when a player kills `illusioner:illusioner`. It runs `axolochismp_data:lost_eye_drop` (`give @s endrem:lost_eye 1`).
- Result: when the player who lands the last hit defeats The Illusioner, the Lost Eye goes straight into that player's inventory. It is not a world item, and another player cannot pick it up.
- The data mod loads after End Remastered (`fabric:resource_load_order` -> `after: ["endrem"]`) so the empty loot table wins.

## Changed in 1.1.0, 1.2.0, 1.3.0 and 1.3.1

- 1.1.0 removed quests for Create: Fly, Towns and Towers, Repurposed Structures, Alex's Caves Continued, and Better End. Those 4 quests stay out. It also added *The Illusioner* in chapter 7.
- 1.2.0 brought back the storage, food, and RPG addons, so their 4 quests return: *Rustic Pantry* (`ch2_rustic_pantry`), *Keen Eye* (`ch5_keen_eye`), *Shadow Step* (`ch5_shadow_step`), and *Jeweler's Touch* (`ch5_jewelers_touch`). The Lost Eye and The Illusioner are unchanged.
- 1.3.0 fixes the Waybound schema bug from 1.2.0: chapter `icon` and quest `icon` are no longer top-level fields. Icons moved to `appearance.icon`, every quest got a `position`, and `journals.story` is enabled. The book now has 205 quests across all 9 chapters, adds the early Traveler's Backpack quest, and drops the old better-nether chapter 9 quest. The Lost Eye, The Illusioner, and LevelZ gating are unchanged.
- 1.3.1 fixes the remaining objective `count` schema error. `ObjectiveTypes.validate()` requires `data.count` for every objective; the 67 `waybound:checkmark` objectives in 1.3.0 had `data: {}`. All 446 objectives now have an integer `count`, and checkmark objectives have `count: 1`. The book revision is 5. Quest content is unchanged.

## How to use it

- New worlds get the book automatically from `config/waybound/quests/pack.json`.
- Existing worlds keep their own book. To load it there: enable editing in-game, open *Pack Creator > Import* and import `config/waybound/quests/pack.json`, or set it as the starter book.
- To change quests, edit in-game in *Pack Creator* and publish to *This world and new worlds*, or edit the JSON and run `python3 tools/build_book.py` / `tools/pack_check.py`.

Chapters: **9**. Quests: **205**.

## First Steps & Homestead

`axolochismp:first_steps` - Survive, settle down, and learn to navigate without a minimap. Then take your first Guild contract.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Open the Ledger** (`ch1_open_the_ledger`) | checkmark (press Mark Done) | `minecraft:bread` x8, 50 XP | - |
| **Roots & Shelter** (`ch1_roots_and_shelter`) | have `minecraft:crafting_table` x1; have `minecraft:oak_planks` x16 | `minecraft:torch` x16, 75 XP | `ch1_open_the_ledger` |
| **A Place to Sleep** (`ch1_first_bed`) | have `minecraft:red_bed` x1; have `minecraft:torch` x8 | `minecraft:bread` x4, 75 XP | `ch1_roots_and_shelter` |
| **First Furnace** (`ch1_first_furnace`) | have `minecraft:furnace` x1; have `minecraft:coal` x8 | `minecraft:cooked_beef` x4, 75 XP | `ch1_roots_and_shelter` |
| **Wooden Beginnings** (`ch1_wooden_tools`) | have `minecraft:wooden_pickaxe` x1; have `minecraft:wooden_axe` x1; have `minecraft:wooden_sword` x1 | `minecraft:oak_planks` x16, 75 XP | `ch1_roots_and_shelter` |
| **Stone Age** (`ch1_stone_tools`) | have `minecraft:stone_pickaxe` x1; have `minecraft:stone_axe` x1; have `minecraft:stone_sword` x1 | `minecraft:iron_ingot` x4, 100 XP | `ch1_wooden_tools` |
| **Iron Standard** (`ch1_iron_tools`) | have `minecraft:iron_pickaxe` x1; have `minecraft:iron_axe` x1; have `minecraft:iron_sword` x1 | `minecraft:iron_ingot` x8, 150 XP | `ch1_stone_tools` |
| **Gilded Tools** (`ch1_golden_tools`) | have `minecraft:golden_pickaxe` x1; have `minecraft:golden_sword` x1 | `minecraft:gold_ingot` x4, 100 XP | `ch1_iron_tools` |
| **Diamond Edge** (`ch1_diamond_tools`) | have `minecraft:diamond_pickaxe` x1; have `minecraft:diamond_sword` x1 | `minecraft:diamond` x3, 250 XP | `ch1_iron_tools` |
| **Leather Kit** (`ch1_leather_armor`) | have `minecraft:leather_helmet` x1; have `minecraft:leather_chestplate` x1; have `minecraft:leather_boots` x1 | `minecraft:leather` x4, 100 XP | `ch1_roots_and_shelter` |
| **Iron Guard** (`ch1_iron_armor`) | have `minecraft:iron_helmet` x1; have `minecraft:iron_chestplate` x1; have `minecraft:iron_leggings` x1; have `minecraft:iron_boots` x1 | `minecraft:iron_ingot` x8, 150 XP | `ch1_leather_armor` |
| **Diamond Guard** (`ch1_diamond_armor`) | have `minecraft:diamond_helmet` x1; have `minecraft:diamond_chestplate` x1; have `minecraft:diamond_leggings` x1; have `minecraft:diamond_boots` x1 | `minecraft:diamond` x4, 300 XP | `ch1_iron_armor` |
| **First Diamond** (`ch1_first_diamond`) | have `minecraft:diamond` x1 | `minecraft:iron_pickaxe` x1, 150 XP | `ch1_stone_tools` |
| **Into the Nether** (`ch1_first_nether_trip`) | have `minecraft:obsidian` x10; checkmark (press Mark Done) | `minecraft:gold_ingot` x4, 200 XP | `ch1_diamond_tools` |
| **First Enchantment** (`ch1_first_enchant`) | have `minecraft:enchanting_table` x1; have `minecraft:lapis_lazuli` x8; checkmark (press Mark Done) | `minecraft:experience_bottle` x4, 200 XP | `ch1_diamond_tools` |
| **First Trade** (`ch1_first_trade`) | checkmark (press Mark Done) | `minecraft:emerald` x4, 100 XP | `ch1_roots_and_shelter` |
| **The Waystone Network** (`ch1_waystone_network`) | checkmark (press Mark Done) | `waystones:warp_stone` x1, 100 XP | `ch1_roots_and_shelter` |
| **Wayfarer's Instinct** (`ch1_wayfarers_instinct`) | have `naturescompass:naturescompass` x1; have `explorerscompass:explorerscompass` x1 | `minecraft:leather` x4, `minecraft:paper` x8, 100 XP | `ch1_roots_and_shelter` |
| **Backpack Bound** (`ch1_backpack_bound`) | have `travelersbackpack:standard` x1; checkmark (press Mark Done) | `minecraft:leather` x6, `minecraft:iron_ingot` x2, 100 XP | `ch1_roots_and_shelter` |
| **Backpack Tank** (`ch1_backpack_tank`) | have `travelersbackpack:backpack_tank` x1 | `minecraft:iron_ingot` x4, 75 XP | `ch1_backpack_bound` |
| **Upgrade Your Pack** (`ch1_backpack_upgrade`) | have `travelersbackpack:iron_tier_upgrade` x1 | `minecraft:leather` x4, 100 XP | `ch1_backpack_tank` |
| **Lift & Carry** (`ch1_lift_and_carry`) | checkmark (press Mark Done) | `minecraft:lead` x2, `minecraft:name_tag` x1, 75 XP | `ch1_roots_and_shelter` |
| **Vein Miner** (`ch1_veinminer`) | checkmark (press Mark Done) | `minecraft:coal` x16, 100 XP | `ch1_roots_and_shelter` |
| **RightClick Harvest** (`ch1_rightclick_harvest`) | have `minecraft:wheat` x8; checkmark (press Mark Done) | `minecraft:wheat_seeds` x8, 75 XP | `ch1_roots_and_shelter` |
| **Easy Anvils** (`ch1_easy_anvils`) | have `minecraft:anvil` x1; checkmark (press Mark Done) | `minecraft:experience_bottle` x6, 150 XP | `ch1_iron_tools` |
| **Zoom In** (`ch1_zoomify`) | checkmark (press Mark Done) | `minecraft:spyglass` x1, 75 XP | `ch1_roots_and_shelter` |
| **Falling Leaves** (`ch1_falling_leaves`) | checkmark (press Mark Done) | `biomesoplenty:jacaranda_sapling` x2, 75 XP | `ch1_roots_and_shelter` |
| **Grindstone Tuning** (`ch1_grindstone`) | have `minecraft:grindstone` x1; checkmark (press Mark Done) | `minecraft:experience_bottle` x3, 100 XP | `ch1_iron_tools` |
| **Smithing Table** (`ch1_smithing_table`) | have `minecraft:smithing_table` x1 | `minecraft:iron_ingot` x4, 100 XP | `ch1_iron_tools` |
| **First Guild Contract** (`ch1_first_guild_contract`) | checkmark (press Mark Done) | `minecraft:emerald` x8, 150 XP | `ch1_waystone_network` |

## Hearth, Harvest & Taverns

`axolochismp:hearth_harvest` - Build a kitchen that feeds the SMP. Farmer's Delight and its add-ons are the heart of every tavern.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **The Cooking Pot** (`ch2_the_cooking_pot`) | have `farmersdelight:cooking_pot` x1; have `farmersdelight:skillet` x1; have `farmersdelight:stove` x1 | `minecraft:bone_meal` x16, `minecraft:wheat_seeds` x8, 100 XP | `ch1_first_furnace` |
| **Cutting Board Mastery** (`ch2_cutting_board_mastery`) | have `farmersdelight:cutting_board` x1; have `farmersdelight:iron_knife` x1 | `minecraft:cooked_beef` x4, 75 XP | `ch2_the_cooking_pot` |
| **Kitchen Decor** (`ch2_kitchen_decor`) | have `farmersdelight:oak_cabinet` x1; have `farmersdelight:canvas_rug` x1 | `minecraft:oak_planks` x16, 75 XP | `ch2_the_cooking_pot` |
| **Breakfast Plate** (`ch2_breakfast_plate`) | have `farmersdelight:bacon_and_eggs` x1; have `farmersdelight:fried_egg` x1; have `farmersdelight:hamburger` x1 | `minecraft:bread` x4, 100 XP | `ch2_the_cooking_pot` |
| **Soups & Stews** (`ch2_soups_and_stews`) | have `farmersdelight:beef_stew` x1; have `farmersdelight:chicken_soup` x1; have `farmersdelight:vegetable_soup` x1; have `farmersdelight:bone_broth` x1 | `minecraft:bowl` x8, 100 XP | `ch2_the_cooking_pot` |
| **Grilled & Roast** (`ch2_grilled_and_roast`) | have `farmersdelight:grilled_salmon` x1; have `farmersdelight:roast_chicken` x1; have `farmersdelight:shepherds_pie` x1; have `farmersdelight:stuffed_pumpkin` x1 | `minecraft:coal` x16, 120 XP | `ch2_the_cooking_pot` |
| **Salads & Sides** (`ch2_salads_and_sides`) | have `farmersdelight:fruit_salad` x1; have `farmersdelight:mixed_salad` x1; have `farmersdelight:ratatouille` x1; have `farmersdelight:stuffed_potato` x1 | `minecraft:carrot` x8, 100 XP | `ch2_cutting_board_mastery` |
| **Sweets & Drinks** (`ch2_sweets_and_drinks`) | have `farmersdelight:apple_cider` x1; have `farmersdelight:hot_cocoa` x1; have `farmersdelight:chocolate_pie` x1; have `farmersdelight:sweet_berry_cheesecake` x1 | `minecraft:sugar` x8, 120 XP | `ch2_the_cooking_pot` |
| **Rice & Rolls** (`ch2_rice_and_rolls`) | have `farmersdelight:cooked_rice` x1; have `farmersdelight:kelp_roll` x1; have `farmersdelight:salmon_roll` x1; have `farmersdelight:cabbage_rolls` x1 | `farmersdelight:rice` x8, 100 XP | `ch2_cutting_board_mastery` |
| **Chef's Own Table** (`ch2_chefs_own`) | have `farmersdelight:pasta_with_meatballs` x1; have `farmersdelight:dumplings` x1; have `farmersdelight:honey_glazed_ham` x1; have `farmersdelight:steak_and_potatoes` x1 | `minecraft:emerald` x4, 150 XP | `ch2_the_cooking_pot` |
| **Chef's Apprentice** (`ch2_chefs_apprentice`) | checkmark (press Mark Done) | `minecraft:emerald` x6, 100 XP | `ch2_cutting_board_mastery` |
| **More Delight Breakfast** (`ch2_more_breakfast`) | have `moredelight:toast_with_egg` x1; have `moredelight:omelette` x1; have `moredelight:egg_with_bacon_sandwich` x1 | `minecraft:egg` x8, 100 XP | `ch2_the_cooking_pot` |
| **Sandwich Board** (`ch2_more_sandwiches`) | have `moredelight:chicken_sandwich_with_egg_and_tomato` x1; have `moredelight:steak_sandwich` x1; have `moredelight:porkchop_sandwich` x1; have `moredelight:tomato_sandwich` x1 | `minecraft:bread` x8, 120 XP | `ch2_more_breakfast` |
| **More Delight Dinners** (`ch2_more_dinners`) | have `moredelight:creamy_pasta_with_chicken_cuts` x1; have `moredelight:cooked_rice_with_beef` x1; have `moredelight:diced_potatoes_with_porkchop` x1; have `moredelight:loaded_hamburger` x1 | `minecraft:cooked_beef` x4, 120 XP | `ch2_the_cooking_pot` |
| **More Delight Sides** (`ch2_more_sides`) | have `moredelight:mashed_potatoes` x1; have `moredelight:potato_salad` x1; have `moredelight:carrot_soup` x1; have `moredelight:chicken_salad` x1 | `minecraft:potato` x8, 100 XP | `ch2_cutting_board_mastery` |
| **More Delight Sweets** (`ch2_more_sweets`) | have `moredelight:toast_with_chocolate` x1; have `moredelight:toast_with_honey` x1; have `moredelight:chocolate_popsicle` x1 | `minecraft:cocoa_beans` x4, 100 XP | `ch2_more_breakfast` |
| **Tropical Tastes** (`ch2_tropical_tastes`) | have `ubesdelight:halo_halo` x1; have `ubesdelight:milk_tea_ube` x1 | `ubesdelight:pandesal` x4, `ubesdelight:cookie_ube` x4, 100 XP | `ch2_the_cooking_pot` |
| **Ube Bakery** (`ch2_ube_bakery`) | have `ubesdelight:pandesal` x1; have `ubesdelight:ensaymada` x1; have `ubesdelight:hopia_ube` x1; have `ubesdelight:ube_cake` x1 | `ubesdelight:ube` x4, 150 XP | `ch2_tropical_tastes` |
| **Ube Feast** (`ch2_ube_feast`) | have `ubesdelight:leche_flan` x1; have `ubesdelight:lumpia` x1; have `ubesdelight:sisig` x1; have `ubesdelight:arroz_caldo` x1 | `ubesdelight:garlic` x4, 150 XP | `ch2_tropical_tastes` |
| **Ube Pantry** (`ch2_ube_pantry`) | have `ubesdelight:ube` x1; have `ubesdelight:ube_crate` x1; have `ubesdelight:baking_mat_bamboo` x1; have `ubesdelight:rolling_pin_wood` x1 | `ubesdelight:halo_halo` x2, 100 XP | `ch2_tropical_tastes` |
| **Rustic Pantry** (`ch2_rustic_pantry`) | have `cratedelight:apple_crate` x1; have `storagedelight:acacia_drawer` x1; checkmark (press Mark Done) | `minecraft:golden_apple` x2, 150 XP | `ch2_cutting_board_mastery` |
| **Bell Pepper Harvest** (`ch2_rustic_bell_peppers`) | have `rusticdelight:bell_pepper_red` x1; have `rusticdelight:bell_pepper_green` x1; have `rusticdelight:bell_pepper_soup` x1; have `rusticdelight:bell_pepper_medley` x1 | `rusticdelight:bell_pepper_seeds` x4, 120 XP | `ch2_rustic_pantry` |
| **Rustic Coffee House** (`ch2_rustic_coffee`) | have `rusticdelight:coffee` x1; have `rusticdelight:coffee_beans` x1; have `rusticdelight:coffee_pancakes` x1; have `rusticdelight:coffee_cheesecake` x1 | `rusticdelight:cooking_oil` x2, 150 XP | `ch2_rustic_pantry` |
| **Rustic Fried Favorites** (`ch2_rustic_fried_favorites`) | have `rusticdelight:fried_chicken` x1; have `rusticdelight:fried_fish` x1; have `rusticdelight:fried_dumplings` x1; have `rusticdelight:calamari_roll` x1 | `rusticdelight:cooking_oil` x2, 150 XP | `ch2_rustic_pantry` |
| **Rustic Sweets** (`ch2_rustic_sweets`) | have `rusticdelight:cherry_blossom_pancakes` x1; have `rusticdelight:fruit_beignet` x1; have `rusticdelight:honey_pancake` x1; have `rusticdelight:coffee_cookie` x1 | `minecraft:honey_bottle` x4, 120 XP | `ch2_rustic_coffee` |
| **Rustic Breakfast** (`ch2_rustic_breakfast`) | have `rusticdelight:baked_potato_slices` x1; have `rusticdelight:potato_salad` x1; have `rusticdelight:pumpkin_pancake` x1; have `rusticdelight:chocolate_pancake` x1 | `minecraft:potato` x8, 120 XP | `ch2_rustic_pantry` |
| **Drawer Organization** (`ch2_storage_drawers`) | have `storagedelight:acacia_drawer` x1; have `storagedelight:small_acacia_drawers` x1; have `storagedelight:acacia_single_door_cabinet` x1 | `minecraft:oak_planks` x16, 100 XP | `ch2_cutting_board_mastery` |
| **Glass Cabinet Kitchen** (`ch2_storage_kitchen`) | have `storagedelight:glass_oak_cabinet` x1; have `storagedelight:acacia_cabinet_with_glass_doors` x1; have `storagedelight:acacia_drawer_with_books` x1; have `storagedelight:acacia_bookshelf_with_door` x1 | `minecraft:glass` x8, 120 XP | `ch2_storage_drawers` |
| **Crate Delight** (`ch2_crate_delight`) | have `cratedelight:apple_crate` x1; have `cratedelight:bread_bag` x1; have `cratedelight:egg_crate` x1; have `cratedelight:sugar_bag` x1 | `minecraft:apple` x8, 100 XP | `ch2_cutting_board_mastery` |
| **Crate Market** (`ch2_crate_market`) | have `cratedelight:golden_apple_crate` x1; have `cratedelight:salmon_crate` x1; have `cratedelight:pufferfish_crate` x1; have `cratedelight:gunpowder_bag` x1 | `minecraft:emerald` x8, 150 XP | `ch2_crate_delight` |
| **Feast on the Table** (`ch2_feast_on_the_table`) | have `placeable_food:big_hamburger` x1; have `placeable_food:bread` x1 | `minecraft:lantern` x8, 150 XP | `ch2_cutting_board_mastery` |
| **Set the Table** (`ch2_placeable_table`) | have `placeable_food:placeable_mutton_roast` x1; have `placeable_food:apple_basket` x1; have `placeable_food:cupcakes` x1; have `placeable_food:veggie_burger` x1 | `minecraft:lantern` x4, 150 XP | `ch2_feast_on_the_table` |
| **Supply the Guild** (`ch2_supply_the_guild`) | checkmark (press Mark Done) | `minecraft:emerald` x12, 200 XP | `ch2_feast_on_the_table` |
| **Tavern Night** (`ch2_tavern_night`) | checkmark (press Mark Done) | `minecraft:emerald` x8, 200 XP | `ch2_placeable_table`, `ch2_supply_the_guild` |

## Sky, Saddle & Motion

`axolochismp:sky_saddle_motion` - Master horses, aircraft, and elytra travel across Biomes O' Plenty and the deep caves.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Saddle Up** (`ch3_saddle_up`) | checkmark (press Mark Done) | `minecraft:golden_carrot` x8, 100 XP | `ch2_the_cooking_pot` |
| **Horse Gear** (`ch3_horse_gear`) | have `icys-better-horses:upgraded_saddle` x1; have `icys-better-horses:saddle_rack` x1; have `icys-better-horses:stable_handbook` x1; have `icys-better-horses:horse_medkit_gear` x1 | `minecraft:leather` x6, 150 XP | `ch3_saddle_up` |
| **Cowboy Kit** (`ch3_cowboy_kit`) | have `icys-better-horses:cowboy_hat` x1; have `icys-better-horses:chaps` x1; have `icys-better-horses:cowboy_boots` x1; have `icys-better-horses:poncho` x1 | `minecraft:leather` x8, 120 XP | `ch3_saddle_up` |
| **Horse Cart** (`ch3_horse_cart`) | have `icys-better-horses:horse_cart_gear` x1; have `icys-better-horses:horse_hooves_gear` x1; have `icys-better-horses:horse_stabilizer_gear` x1 | `minecraft:iron_ingot` x8, 150 XP | `ch3_horse_gear` |
| **Horse Bond** (`ch3_horse_bond`) | checkmark (press Mark Done) | `minecraft:golden_carrot` x8, 120 XP | `ch3_saddle_up` |
| **Wings of Timber** (`ch3_wings_of_timber`) | have `immersive_aircraft:airship` x1 | `minecraft:coal` x32, `minecraft:iron_ingot` x8, 150 XP | `ch3_saddle_up` |
| **Biplane** (`ch3_biplane`) | have `immersive_aircraft:biplane` x1 | `minecraft:iron_ingot` x8, 150 XP | `ch3_wings_of_timber` |
| **Gyrodyne** (`ch3_gyrodyne`) | have `immersive_aircraft:gyrodyne` x1; have `immersive_aircraft:quadrocopter` x1 | `minecraft:iron_ingot` x8, 200 XP | `ch3_biplane` |
| **Aircraft Parts** (`ch3_aircraft_parts`) | have `immersive_aircraft:engine` x1; have `immersive_aircraft:propeller` x1; have `immersive_aircraft:hull` x1; have `immersive_aircraft:sail` x1 | `minecraft:iron_ingot` x8, 120 XP | `ch3_saddle_up` |
| **Air Combat** (`ch3_air_combat`) | have `immersive_aircraft:rotary_cannon` x1; have `immersive_aircraft:heavy_crossbow` x1; have `immersive_aircraft:bomb_bay` x1 | `minecraft:arrow` x64, 200 XP | `ch3_biplane` |
| **Ace Pilot** (`ch3_ace_pilot`) | have `minecraft:elytra` x1; checkmark (press Mark Done) | `minecraft:firework_rocket` x32, 250 XP | `ch3_wings_of_timber` |
| **Do a Barrel Roll** (`ch3_do_a_barrel_roll`) | checkmark (press Mark Done) | `minecraft:firework_rocket` x16, 150 XP | `ch3_ace_pilot` |
| **Waystone Tour** (`ch3_waystone_tour`) | have `waystones:warp_stone` x1; have `waystones:bound_scroll` x1; have `waystones:portstone` x1 | `waystones:warp_stone` x1, 150 XP | `ch1_waystone_network` |
| **Waystone Hop** (`ch3_waystone_hop`) | checkmark (press Mark Done) | `waystones:diamond_portstone` x1, 150 XP | `ch3_waystone_tour` |
| **Sky High** (`ch3_sky_high`) | checkmark (press Mark Done) | `minecraft:firework_rocket` x8, 150 XP | `ch3_wings_of_timber` |

## Steel & Combat

`axolochismp:steel_silent_forging` - Master melee weapons, shields, and anvil work with Better Combat, Punchy!, MedievalWeapons, and Epic Knights.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Feel the Impact** (`ch4_feel_the_impact`) | kill `minecraft:zombie` x3; checkmark (press Mark Done) | `minecraft:cooked_beef` x8, 100 XP | `ch1_iron_tools` |
| **Punchy Combos** (`ch4_punchy_combos`) | kill `minecraft:zombie` x5; kill `minecraft:skeleton` x3 | `minecraft:cooked_beef` x8, 150 XP | `ch4_feel_the_impact` |
| **Punchy! Moves** (`ch4_punchy_moves`) | checkmark (press Mark Done) | `minecraft:cooked_beef` x4, 150 XP | `ch4_feel_the_impact` |
| **First Duel** (`ch4_first_duel`) | kill `minecraft:skeleton` x5 | `minecraft:arrow` x32, 120 XP | `ch4_feel_the_impact` |
| **Better Than Vanilla** (`ch4_better_than_vanilla`) | have `medievalweapons:iron_long_sword` x1; have `medievalweapons:iron_big_axe` x1 | `minecraft:iron_ingot` x8, 150 XP | `ch4_feel_the_impact` |
| **Medieval Arsenal** (`ch4_medieval_arsenal`) | have `medievalweapons:iron_dagger` x1; have `medievalweapons:iron_mace` x1; have `medievalweapons:iron_rapier` x1; have `medievalweapons:iron_lance` x1 | `minecraft:iron_ingot` x8, 200 XP | `ch4_better_than_vanilla` |
| **Medieval Bows** (`ch4_medieval_bows`) | have `medievalweapons:long_bow` x1; have `medievalweapons:recurve_bow` x1 | `minecraft:arrow` x64, 150 XP | `ch4_better_than_vanilla` |
| **Medieval Staves** (`ch4_medieval_staves`) | have `medievalweapons:iron_healing_staff` x1; have `medievalweapons:diamond_healing_staff` x1 | `minecraft:gold_ingot` x4, 200 XP | `ch4_better_than_vanilla` |
| **Knight of the Realm** (`ch4_knight_of_the_realm`) | have `magistuarmory:knight_chestplate` x1; have `magistuarmory:steel_heatershield` x1 | `minecraft:iron_ingot` x16, 200 XP | `ch4_better_than_vanilla` |
| **Knight Armor** (`ch4_squire_armor`) | have `magistuarmory:knight_chestplate` x1; have `magistuarmory:knight_leggings` x1; have `magistuarmory:knight_boots` x1 | `minecraft:iron_ingot` x8, 150 XP | `ch4_knight_of_the_realm` |
| **Heavy Blades** (`ch4_heavy_blades`) | have `magistuarmory:iron_claymore` x1; have `magistuarmory:iron_zweihander` x1; have `magistuarmory:iron_flamebladedsword` x1 | `minecraft:iron_ingot` x8, 200 XP | `ch4_knight_of_the_realm` |
| **Polearms** (`ch4_polearms`) | have `magistuarmory:iron_guisarme` x1; have `magistuarmory:iron_pike` x1; have `magistuarmory:iron_concavehalberd` x1; have `magistuarmory:iron_ahlspiess` x1 | `minecraft:iron_ingot` x8, 200 XP | `ch4_knight_of_the_realm` |
| **Shield Wall** (`ch4_shields`) | have `magistuarmory:iron_buckler` x1; have `magistuarmory:iron_rondache` x1; have `magistuarmory:iron_tartsche` x1; have `magistuarmory:iron_pavese` x1 | `minecraft:iron_ingot` x8, 200 XP | `ch4_knight_of_the_realm` |
| **Axes Are Weapons** (`ch4_axes_are_weapons`) | have `minecraft:iron_axe` x1; have `minecraft:diamond_axe` x1; checkmark (press Mark Done) | `minecraft:iron_ingot` x8, 150 XP | `ch4_feel_the_impact` |
| **Easy Maintenance** (`ch4_easy_maintenance`) | have `minecraft:anvil` x1; checkmark (press Mark Done) | `minecraft:experience_bottle` x8, 150 XP | `ch4_knight_of_the_realm` |
| **Grindstone Tuning** (`ch4_grindstone`) | have `minecraft:grindstone` x1; checkmark (press Mark Done) | `minecraft:experience_bottle` x4, 120 XP | `ch4_feel_the_impact` |
| **Smithing Table** (`ch4_smithing_table`) | have `minecraft:smithing_table` x1; checkmark (press Mark Done) | `minecraft:iron_ingot` x4, 120 XP | `ch4_knight_of_the_realm` |

## Runes, Relics & Spellcraft

`axolochismp:runes_relics_spellcraft` - Unlock Spell Engine classes (Wizards, Paladins & Priests, Archers, Rogues & Warriors), Runes, and magical jewelry.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Awakening the Craft** (`ch5_awakening_the_craft`) | have `runes:crafting_altar` x1; have `runes:arcane_stone` x1 | `minecraft:lapis_lazuli` x16, 150 XP | `ch4_feel_the_impact` |
| **First Rune** (`ch5_first_rune`) | have `runes:fire_stone` x1; checkmark (press Mark Done) | `runes:small_rune_pouch` x1, 150 XP | `ch5_awakening_the_craft` |
| **Rune Pouches** (`ch5_rune_pouch`) | have `runes:small_rune_pouch` x1; have `runes:medium_rune_pouch` x1; have `runes:large_rune_pouch` x1 | `minecraft:lapis_lazuli` x8, 120 XP | `ch5_first_rune` |
| **Elemental Runes** (`ch5_elemental_runes`) | have `runes:fire_stone` x1; have `runes:frost_stone` x1; have `runes:lightning_stone` x1; have `runes:healing_stone` x1 | `minecraft:lapis_lazuli` x16, 200 XP | `ch5_awakening_the_craft` |
| **Soul and Light** (`ch5_soul_and_light`) | have `runes:soul_stone` x1; have `runes:healing_stone` x1 | `minecraft:soul_lantern` x4, 150 XP | `ch5_elemental_runes` |
| **Path of the Wizard** (`ch5_path_of_the_wizard`) | have `wizards:staff_fire` x1; have `wizards:spell_book_arcane` x1 | `minecraft:lapis_lazuli` x8, 200 XP | `ch5_awakening_the_craft` |
| **Wizard Robes** (`ch5_wizard_robes`) | have `wizards:fire_robe_head` x1; have `wizards:fire_robe_chest` x1; have `wizards:fire_robe_legs` x1; have `wizards:fire_robe_feet` x1 | `minecraft:lapis_lazuli` x8, 180 XP | `ch5_path_of_the_wizard` |
| **Wizard Arsenal** (`ch5_wizard_arsenal`) | have `wizards:staff_frost` x1; have `wizards:staff_arcane` x1; have `wizards:wand_fire` x1 | `minecraft:lapis_lazuli` x8, 200 XP | `ch5_path_of_the_wizard` |
| **Cast Ten Spells** (`ch5_cast_ten_spells`) | have `wizards:spell_book_fire` x1; checkmark (press Mark Done) | `minecraft:lapis_lazuli` x8, 200 XP | `ch5_path_of_the_wizard` |
| **Oath of the Light** (`ch5_oath_of_the_light`) | have `paladins:holy_staff` x1; have `paladins:spell_book_paladin` x1 | `minecraft:gold_ingot` x8, 200 XP | `ch5_awakening_the_craft` |
| **Paladin Armor** (`ch5_paladin_armor`) | have `paladins:paladin_armor_head` x1; have `paladins:paladin_armor_chest` x1; have `paladins:paladin_armor_legs` x1; have `paladins:paladin_armor_feet` x1 | `minecraft:gold_ingot` x8, 200 XP | `ch5_oath_of_the_light` |
| **Priest Robes** (`ch5_priest_robes`) | have `paladins:priest_robe_head` x1; have `paladins:priest_robe_chest` x1; have `paladins:priest_robe_legs` x1; have `paladins:priest_robe_feet` x1 | `minecraft:gold_ingot` x4, 200 XP | `ch5_oath_of_the_light` |
| **Keen Eye** (`ch5_keen_eye`) | have `archers:composite_longbow` x1; have `archers:heavy_crossbow` x1 | `minecraft:arrow` x64, `minecraft:feather` x16, 200 XP | `ch5_awakening_the_craft` |
| **Archer Armor** (`ch5_archer_armor`) | have `archers:archer_armor_head` x1; have `archers:archer_armor_chest` x1; have `archers:archer_armor_legs` x1; have `archers:archer_armor_feet` x1 | `minecraft:leather` x8, 180 XP | `ch5_keen_eye` |
| **Quiver** (`ch5_quiver`) | have `archers:small_quiver` x1; have `archers:medium_quiver` x1; have `archers:large_quiver` x1 | `minecraft:arrow` x64, 180 XP | `ch5_keen_eye` |
| **Shadow Step** (`ch5_shadow_step`) | have `rogues:iron_dagger` x1; have `rogues:assassin_armor_chest` x1 | `minecraft:golden_apple` x2, 200 XP | `ch5_awakening_the_craft` |
| **Rogue Kit** (`ch5_rogue_kit`) | have `rogues:iron_sickle` x1; have `rogues:iron_glaive` x1; have `rogues:rogue_armor_head` x1; have `rogues:rogue_armor_feet` x1 | `minecraft:feather` x16, 200 XP | `ch5_shadow_step` |
| **Warrior Kit** (`ch5_warrior_kit`) | have `rogues:warrior_armor_chest` x1; have `rogues:iron_double_axe` x1; have `rogues:spell_book_warrior` x1 | `minecraft:iron_ingot` x8, 200 XP | `ch5_shadow_step` |
| **Jeweler's Touch** (`ch5_jewelers_touch`) | have `jewelry:citrine_ring` x1; have `jewelry:citrine_necklace` x1 | `jewelry:citrine` x2, `jewelry:jade` x2, 200 XP | `ch5_awakening_the_craft` |
| **Jeweler's Kit** (`ch5_jeweler_kit`) | have `jewelry:jewelers_kit` x1; have `jewelry:gem_cut_ruby` x1; have `jewelry:ruby_ring` x1; have `jewelry:sapphire_necklace` x1 | `jewelry:citrine` x2, 220 XP | `ch5_jewelers_touch` |
| **Enchant the Gear** (`ch5_enchant_gear`) | have `minecraft:enchanting_table` x1; have `minecraft:lapis_lazuli` x16; checkmark (press Mark Done) | `minecraft:experience_bottle` x6, 180 XP | `ch5_awakening_the_craft` |
| **Spellcaster Workbenches** (`ch5_spellcaster_workbenches`) | have `archers:archers_workbench` x1; have `rogues:arms_workbench` x1; have `paladins:monk_workbench` x1 | `minecraft:iron_ingot` x8, 180 XP | `ch5_awakening_the_craft` |

## Delving & World Discovery

`axolochismp:delving_world_discovery` - Explore overworld biomes, structures, and the deep caves.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Cartographer's Tour** (`ch6_cartographers_tour`) | checkmark (press Mark Done) | `minecraft:spyglass` x1, 150 XP | `ch1_wayfarers_instinct` |
| **Ten Biomes** (`ch6_ten_biomes`) | checkmark (press Mark Done) | `minecraft:spyglass` x1, 250 XP | `ch6_cartographers_tour` |
| **Twenty Biomes** (`ch6_twenty_biomes`) | checkmark (press Mark Done) | `minecraft:spyglass` x1, 400 XP | `ch6_ten_biomes` |
| **Biomes O' Plenty Trees** (`ch6_bop_trees`) | have `biomesoplenty:redwood_sapling` x1; have `biomesoplenty:jacaranda_sapling` x1; have `biomesoplenty:palm_sapling` x1; have `biomesoplenty:pine_sapling` x1 | `minecraft:bone_meal` x16, 150 XP | `ch6_cartographers_tour` |
| **Biomes O' Plenty Wood** (`ch6_bop_wood`) | have `biomesoplenty:jacaranda_log` x1; have `biomesoplenty:palm_log` x1; have `biomesoplenty:redwood_log` x1; have `biomesoplenty:mahogany_log` x1 | `biomesoplenty:jacaranda_planks` x16, 150 XP | `ch6_bop_trees` |
| **Biomes O' Plenty Planks** (`ch6_bop_planks`) | have `biomesoplenty:jacaranda_planks` x1; have `biomesoplenty:palm_planks` x1; have `biomesoplenty:redwood_planks` x1; have `biomesoplenty:mahogany_planks` x1 | `minecraft:stick` x16, 120 XP | `ch6_bop_wood` |
| **Ruins of the Past** (`ch6_ruins_of_the_past`) | checkmark (press Mark Done) | `minecraft:cooked_beef` x8, `minecraft:torch` x16, 150 XP | `ch6_cartographers_tour` |
| **ATi Structures** (`ch6_ati_structures`) | checkmark (press Mark Done) | `minecraft:torch` x16, 180 XP | `ch6_ruins_of_the_past` |
| **Moog's Voyage** (`ch6_mvs_voyage`) | checkmark (press Mark Done) | `minecraft:cooked_beef` x8, 180 XP | `ch6_ruins_of_the_past` |
| **Tavern Crawler** (`ch6_tavern_crawler`) | checkmark (press Mark Done) | `minecraft:emerald` x8, 150 XP | `ch6_ruins_of_the_past` |
| **Dungeon Delver** (`ch6_dungeons_deep`) | checkmark (press Mark Done) | `minecraft:cooked_beef` x8, 220 XP | `ch6_tavern_crawler` |
| **Explorer's Compass** (`ch6_explorers_compass`) | have `explorerscompass:explorerscompass` x1; checkmark (press Mark Done) | `minecraft:compass` x1, 120 XP | `ch1_wayfarers_instinct` |
| **Nature's Compass** (`ch6_natures_compass`) | have `naturescompass:naturescompass` x1; checkmark (press Mark Done) | `minecraft:apple` x8, 120 XP | `ch1_wayfarers_instinct` |
| **Nether Biomes** (`ch6_nether_biomes`) | checkmark (press Mark Done) | `minecraft:blaze_rod` x4, 220 XP | `ch6_cartographers_tour` |
| **Nether Flora** (`ch6_nether_flora`) | have `betternether:nether_reed_planks` x1; have `betternether:mushroom_fir_planks` x1; have `betternether:anchor_tree_planks` x1; have `betternether:nether_sakura_planks` x1 | `minecraft:torch` x16, 200 XP | `ch6_nether_biomes` |
| **Cincinnasite** (`ch6_cincinnasite`) | have `betternether:cincinnasite_ore` x1; have `betternether:cincinnasite_ingot` x1; have `betternether:cincinnasite_block` x1; have `betternether:cincinnasite_bricks` x1 | `minecraft:gold_ingot` x4, 200 XP | `ch6_nether_biomes` |
| **Cave Dweller** (`ch6_cave_dweller`) | checkmark (press Mark Done) | `minecraft:torch` x32, 150 XP | `ch6_cartographers_tour` |
| **Lush Caves** (`ch6_lush_caves`) | checkmark (press Mark Done) | `minecraft:bone_meal` x16, 180 XP | `ch6_cave_dweller` |
| **Ancient City** (`ch6_ancient_city`) | checkmark (press Mark Done) | `minecraft:torch` x16, 300 XP | `ch6_cave_dweller` |
| **Woodland Mansion** (`ch6_woodland_mansion`) | checkmark (press Mark Done) | `minecraft:emerald` x8, 220 XP | `ch6_explorers_compass` |
| **Village Visit** (`ch6_village_visit`) | checkmark (press Mark Done) | `minecraft:bread` x8, 120 XP | `ch1_first_trade` |
| **Buried Treasure** (`ch6_shipwreck_treasure`) | have `minecraft:buried_treasure_map` x1; checkmark (press Mark Done) | `minecraft:heart_of_the_sea` x1, 180 XP | `ch6_cartographers_tour` |
| **Wild Encounters** (`ch6_wild_encounters`) | checkmark (press Mark Done) | `minecraft:golden_apple` x2, `minecraft:lead` x2, 150 XP | `ch6_cartographers_tour` |
| **Naturalist Safari** (`ch6_naturalist_safari`) | checkmark (press Mark Done) | `minecraft:lead` x4, 220 XP | `ch6_wild_encounters` |
| **Friends & Foes** (`ch6_friends_and_foes`) | have `friendsandfoes:crab_claw` x1; have `friendsandfoes:penguin_feather` x1; have `friendsandfoes:barnacle_tooth` x1; have `friendsandfoes:wildfire_crown_fragment` x1 | `minecraft:emerald` x4, 220 XP | `ch6_wild_encounters` |
| **Structure Hunter** (`ch6_wild_structure`) | checkmark (press Mark Done) | `minecraft:cooked_beef` x8, 250 XP | `ch6_ruins_of_the_past`, `ch6_dungeons_deep` |

## Monster Hunts & Apex Bosses

`axolochismp:monster_hunts_apex_bosses` - Check off threats from Boss Checklist and bring down every major boss.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Mutant Outbreak** (`ch7_mutant_outbreak`) | checkmark (press Mark Done) | `mutantmonsters:chemical_x` x1, 300 XP | `ch4_knight_of_the_realm` |
| **Mutant Hunter** (`ch7_mutant_hunter`) | kill `mutantmonsters:mutant_zombie` x1; kill `mutantmonsters:mutant_skeleton` x1 | `mutantmonsters:chemical_x` x2, 350 XP | `ch7_mutant_outbreak` |
| **Mutant Creeper** (`ch7_mutant_creeper`) | kill `mutantmonsters:mutant_creeper` x1 | `mutantmonsters:chemical_x` x2, 350 XP | `ch7_mutant_outbreak` |
| **The Illusioner** (`ch7_the_illusioner`) | kill `illusioner:illusioner` x1 | 600 XP | `ch7_mutant_outbreak` |
| **The Lost Eye** (`ch7_lost_eye_claimed`) | have `endrem:lost_eye` x1 | `minecraft:experience_bottle` x8, 400 XP | `ch7_the_illusioner` |
| **Whispers in the Crypt** (`ch7_whispers_in_the_crypt`) | kill `graveyard:reaper` x1 | `minecraft:iron_ingot` x16, `minecraft:gold_ingot` x8, 300 XP | `ch7_mutant_outbreak` |
| **Crypt Lich** (`ch7_graveyard_lich`) | kill `graveyard:lich` x1 | `graveyard:dark_iron_ingot` x4, 450 XP | `ch7_whispers_in_the_crypt` |
| **Graveyard Gear** (`ch7_graveyard_gear`) | have `graveyard:dark_iron_ingot` x1; have `graveyard:corruption` x1; have `graveyard:bone_dagger` x1 | `minecraft:iron_ingot` x8, 250 XP | `ch7_whispers_in_the_crypt` |
| **Dragon Slayer** (`ch7_dragon_slayer`) | checkmark (press Mark Done); kill `iceandfire_fabric:pixie` x1 | `minecraft:diamond` x4, 500 XP | `ch7_whispers_in_the_crypt` |
| **Fire Dragon** (`ch7_fire_dragon`) | kill `iceandfire_fabric:fire_dragon` x1 | `iceandfire_fabric:fire_dragon_blood` x1, 600 XP | `ch7_dragon_slayer` |
| **Ice Dragon** (`ch7_ice_dragon`) | kill `iceandfire_fabric:ice_dragon` x1 | `iceandfire_fabric:ice_dragon_blood` x1, 600 XP | `ch7_dragon_slayer` |
| **Lightning Dragon** (`ch7_lightning_dragon`) | kill `iceandfire_fabric:lightning_dragon` x1 | `iceandfire_fabric:lightning_dragon_blood` x1, 700 XP | `ch7_dragon_slayer` |
| **Dragonbone Gear** (`ch7_dragonbone_gear`) | have `iceandfire_fabric:dragonbone` x1; have `iceandfire_fabric:dragonbone_sword` x1; have `iceandfire_fabric:dragonbone_pickaxe` x1 | `iceandfire_fabric:fire_dragon_blood` x1, 500 XP | `ch7_fire_dragon` |
| **The Night Lich** (`ch7_the_night_lich`) | kill `bosses_of_mass_destruction:lich` x1 | `bosses_of_mass_destruction:soul_star` x1, 500 XP | `ch7_mutant_outbreak` |
| **The Nether Gauntlet** (`ch7_nether_gauntlet`) | kill `bosses_of_mass_destruction:gauntlet` x1 | `minecraft:netherite_scrap` x2, 500 XP | `ch7_the_night_lich` |
| **The Void Blossom** (`ch7_void_blossom`) | kill `bosses_of_mass_destruction:void_blossom` x1 | `minecraft:experience_bottle` x8, 500 XP | `ch7_nether_gauntlet` |
| **The Obsidilith** (`ch7_obsidilith`) | kill `bosses_of_mass_destruction:obsidilith` x1 | `bosses_of_mass_destruction:obsidian_heart` x1, 600 XP | `ch7_void_blossom` |
| **Relics of Mass Destruction** (`ch7_bomd_relics`) | have `bosses_of_mass_destruction:soul_star` x1; have `bosses_of_mass_destruction:obsidian_heart` x1; have `bosses_of_mass_destruction:void_blossom` x1; have `bosses_of_mass_destruction:ancient_anima` x1 | `minecraft:experience_bottle` x8, 500 XP | `ch7_obsidilith` |
| **Trials of AdventureZ** (`ch7_trials_of_adventurez`) | kill `adventurez:blackstone_golem` x1 | `adventurez:gilded_netherite_fragment` x2, 300 XP | `ch7_mutant_outbreak` |
| **Soul Reaper** (`ch7_adventurez_soul_reaper`) | kill `adventurez:soul_reaper` x1 | `adventurez:source_stone` x2, 400 XP | `ch7_trials_of_adventurez` |
| **Blaze Guardian** (`ch7_adventurez_blaze_guardian`) | kill `adventurez:blaze_guardian` x1 | `minecraft:blaze_rod` x8, 450 XP | `ch7_trials_of_adventurez` |
| **VoidZ Preparation** (`ch7_voidz_prep`) | have `voidz:void_stone` x1; have `voidz:infested_void_stone` x1; have `voidz:void_portal` x1 | `minecraft:obsidian` x8, 400 XP | `ch7_obsidilith` |
| **Friends & Foes Hunt** (`ch7_friends_foes_hunt`) | kill `friendsandfoes:iceologer` x1; kill `friendsandfoes:wildfire` x1 | `friendsandfoes:totem_of_freezing` x1, 400 XP | `ch7_mutant_outbreak` |
| **Naturalist Hunt** (`ch7_naturalist_hunt`) | kill `naturalist:bear` x1; kill `naturalist:lion` x1 | `minecraft:cooked_beef` x8, 350 XP | `ch7_mutant_outbreak` |
| **Boss Checklist** (`ch7_boss_checklist`) | checkmark (press Mark Done) | `minecraft:experience_bottle` x8, 500 XP | `ch7_the_night_lich` |
| **Apex Gauntlet** (`ch7_apex_gauntlet`) | checkmark (press Mark Done) | `minecraft:enchanted_golden_apple` x2, 700 XP | `ch7_the_illusioner`, `ch7_obsidilith`, `ch7_lost_eye_claimed` |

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

`axolochismp:beyond_the_rift` - Conquer VoidZ, Mythic Upgrades, Advanced Netherite, and the End.

| Quest | Objectives | Rewards | Prerequisite |
| --- | --- | --- | --- |
| **Rift Walker** (`ch9_rift_walker`) | have `voidz:void_stone` x1; kill `adventurez:void_shadow` x1 | 1000 XP | `ch8_eye_ledger_complete` |
| **Void Portal** (`ch9_void_portal`) | have `voidz:void_portal` x1; have `voidz:infested_void_stone` x1 | `voidz:void_stone` x1, 250 XP | `ch8_eye_ledger_complete` |
| **Mythic Ascension** (`ch9_mythic_ascension`) | checkmark (press Mark Done) | `minecraft:diamond` x8, 500 XP | `ch8_eye_ledger_complete` |
| **Mythic Materials** (`ch9_mythic_materials`) | have `mythicupgrades:ametrine_crystal_shard` x1; have `mythicupgrades:ametrine_ingot` x1; have `mythicupgrades:ruby_ingot` x1; have `mythicupgrades:sapphire_ingot` x1 | `mythicupgrades:ruby_crystal_shard` x1, 400 XP | `ch9_mythic_ascension` |
| **Mythic Tools** (`ch9_mythic_tools`) | have `mythicupgrades:ametrine_pickaxe` x1; checkmark (press Mark Done) | `minecraft:diamond` x4, 450 XP | `ch9_mythic_ascension` |
| **Beyond Netherite** (`ch9_beyond_netherite`) | checkmark (press Mark Done) | `minecraft:firework_rocket` x16, 1000 XP | `ch9_mythic_ascension` |
| **Advanced Netherite Ingots** (`ch9_netherite_ingots`) | have `advancednetherite:netherite_iron_ingot` x1; have `advancednetherite:netherite_gold_ingot` x1; have `advancednetherite:netherite_emerald_ingot` x1; have `advancednetherite:netherite_diamond_ingot` x1 | `minecraft:netherite_ingot` x1, 600 XP | `ch9_beyond_netherite` |
| **Netherite Gear** (`ch9_netherite_gear`) | have `minecraft:netherite_ingot` x1; have `minecraft:netherite_scrap` x4; have `minecraft:netherite_chestplate` x1 | `minecraft:diamond` x4, 500 XP | `ch8_eye_ledger_complete` |
| **Stronghold** (`ch9_stronghold`) | have `minecraft:ender_pearl` x12; have `minecraft:blaze_rod` x8; have `minecraft:ender_eye` x12 | `minecraft:experience_bottle` x8, 400 XP | `ch9_netherite_gear` |
| **Find the Stronghold** (`ch9_find_the_stronghold`) | checkmark (press Mark Done) | `minecraft:ender_eye` x4, 300 XP | `ch9_stronghold` |
| **Enter the End** (`ch9_enter_the_end`) | have `minecraft:end_stone` x1; checkmark (press Mark Done) | `minecraft:ender_pearl` x8, 500 XP | `ch9_find_the_stronghold` |
| **The Ender Dragon** (`ch9_dragon_slayer`) | kill `minecraft:ender_dragon` x1 | `minecraft:elytra` x1, 1000 XP | `ch9_enter_the_end` |
| **Wings of the End** (`ch9_elytra`) | have `minecraft:elytra` x1; checkmark (press Mark Done) | `minecraft:firework_rocket` x32, 700 XP | `ch9_dragon_slayer` |
| **End City Loot** (`ch9_end_city_loot`) | have `minecraft:shulker_shell` x1; have `minecraft:dragon_head` x1; have `minecraft:end_crystal` x1 | `minecraft:shulker_shell` x2, 600 XP | `ch9_elytra` |
| **Void Conqueror** (`ch9_void_conqueror`) | kill `adventurez:void_shade` x1; kill `adventurez:void_shadow` x1 | `voidz:void_stone` x2, 1000 XP | `ch9_rift_walker` |


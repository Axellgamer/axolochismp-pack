#!/usr/bin/env python3
"""Build config/waybound/quests/pack.json for Waybound 3.3 (book schema 1).

Format source: Waybound 3.3 jar, waybound/examples/first_frontier.json and
waybound/defaults/empty.json, plus the Waybound wiki (publishing / portable packs).
Top-level keys: schema, id, revision, title, chapters, types, quests.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NS = "axolochismp"
BOOK_ID = f"{NS}:guild_journal"

def qid(q):
    return f"{NS}:{q}"

def have(item, count=1):
    return {"type": "waybound:have", "version": 1, "data": {"item": item, "count": count}}

def craft(item, count=1):
    return {"type": "waybound:craft", "version": 1, "data": {"item": item, "count": count}}

def kill(entity, count=1):
    return {"type": "waybound:kill", "version": 1, "data": {"entity": entity, "count": count}}

def check():
    return {"type": "waybound:checkmark", "version": 1, "data": {}}

def item_reward(item, count=1):
    return {"type": "waybound:item", "version": 1, "data": {"item": item, "count": count}}

def xp(points):
    return {"type": "waybound:xp", "version": 1, "data": {"points": points}}

def quest(qid_local, title, icon, chapter, objectives, rewards, description="", hint="", prereqs=None, ownership="party"):
    q = {
        "id": qid(qid_local),
        "title": title,
        "description": description,
        "hint": hint,
        "icon": icon,
        "chapter": qid(chapter),
        "ownership": ownership,
    }
    if prereqs:
        q["prerequisites"] = {"mode": "all", "quests": [qid(p) for p in prereqs]}
    q["objectives"] = []
    for i, (kind, args) in enumerate(objectives, 1):
        oid = f"{qid_local}_{i}"
        if kind == "have":
            o = have(*args)
        elif kind == "craft":
            o = craft(*args)
        elif kind == "kill":
            o = kill(*args)
        elif kind == "check":
            o = check()
        else:
            raise ValueError(kind)
        o = {"id": qid(oid), **o}
        q["objectives"].append(o)
    q["rewards"] = []
    for i, (kind, args) in enumerate(rewards, 1):
        rid = f"{qid_local}_reward_{i}"
        if kind == "item":
            r = item_reward(*args)
        elif kind == "xp":
            r = xp(*args)
        else:
            raise ValueError(kind)
        r = {"id": qid(rid), **r}
        q["rewards"].append(r)
    return q

chapters = [
    {
        "id": qid("first_steps"),
        "title": "First Steps & Homestead",
        "ownership": "party",
        "introduction": "Survive, settle down, and learn to navigate without a minimap. Then take your first Guild contract.",
        "completion": "Your homestead stands and the Guild knows your name.",
    },
    {
        "id": qid("hearth_harvest"),
        "title": "Hearth, Harvest & Taverns",
        "ownership": "party",
        "introduction": "Build a kitchen that feeds the SMP. Farmer's Delight and its add-ons are the heart of every tavern.",
        "completion": "Your tavern table is full and the Guild is fed.",
    },
    {
        "id": qid("sky_saddle_motion"),
        "title": "Sky, Saddle & Motion",
        "ownership": "party",
        "introduction": "Master ground, air, and Create: Fly travel across Biomes O' Plenty and the deep caves.",
        "completion": "No horizon is too far now.",
    },
    {
        "id": qid("steel_silent_forging"),
        "title": "Steel & Combat",
        "ownership": "party",
        "introduction": "Master melee weapons, shields, and anvil work with Better Combat, MedievalWeapons, and Epic Knights.",
        "completion": "You hold the line in steel.",
    },
    {
        "id": qid("runes_relics_spellcraft"),
        "title": "Runes, Relics & Spellcraft",
        "ownership": "party",
        "introduction": "Unlock Spell Engine classes, Runes, and magical jewelry.",
        "completion": "Every school of magic answers to you.",
    },
    {
        "id": qid("delving_world_discovery"),
        "title": "Delving & World Discovery",
        "ownership": "party",
        "introduction": "Explore overworld biomes, structures, and the deep caves of Alex's Caves Continued.",
        "completion": "The map in your journal is full of stories.",
    },
    {
        "id": qid("monster_hunts_apex_bosses"),
        "title": "Monster Hunts & Apex Bosses",
        "ownership": "party",
        "introduction": "Check off threats from Boss Checklist and bring down every major boss.",
        "completion": "The apex threats are gone. The SMP is safe.",
    },
    {
        "id": qid("sixteen_eyes_ledger"),
        "title": "The Sixteen Eyes Ledger",
        "ownership": "party",
        "introduction": "Track all 16 End Remastered eyes. Each entry gives a lore hint for its biome, structure, boss, or recipe.",
        "completion": "The ledger is complete. The End portal awaits.",
    },
    {
        "id": qid("beyond_the_rift"),
        "title": "Beyond the Rift",
        "ownership": "party",
        "introduction": "Conquer Better Nether, Better End, VoidZ, and the endgame gear tiers.",
        "completion": "You have gone beyond the rift and returned.",
    },
]

Q = []
def add(*a, **k):
    Q.append(quest(*a, **k))

# ---------------------------------------------------------------- Chapter 1
add("ch1_open_the_ledger", "Open the Ledger", "minecraft:written_book", "first_steps",
    [("check", ())],
    [("item", ("minecraft:bread", 8)), ("xp", (50,))],
    "Open the Waybound Journal (default key: J) and pin your first quest.",
    "Press J, open this chapter, and pin a quest. Then press Mark Done here.")
add("ch1_roots_and_shelter", "Roots & Shelter", "minecraft:crafting_table", "first_steps",
    [("have", ("minecraft:crafting_table", 1)), ("have", ("minecraft:red_bed", 1))],
    [("item", ("minecraft:oak_planks", 32)), ("item", ("minecraft:torch", 16)), ("xp", (75,))],
    "Build a starter base and set your spawn point.",
    "Place a crafting table and a bed. Sleep once to set your spawn.", ["ch1_open_the_ledger"])
add("ch1_waystone_network", "The Waystone Network", "waystones:andesite_waystone", "first_steps",
    [("check", ())],
    [("item", ("waystones:warp_stone", 1)), ("xp", (75,))],
    "Craft or activate your first Waystone.",
    "Craft any Waystone, place it, and activate it. Waystones become your fast-travel network.", ["ch1_roots_and_shelter"])
add("ch1_wayfarers_instinct", "Wayfarer's Instinct", "explorerscompass:explorerscompass", "first_steps",
    [("have", ("naturescompass:naturescompass", 1)), ("have", ("explorerscompass:explorerscompass", 1))],
    [("item", ("minecraft:leather", 4)), ("item", ("minecraft:paper", 8)), ("xp", (75,))],
    "Craft a Nature's Compass and an Explorer's Compass.",
    "These two compasses replace the removed minimap and Jade. Keep both in your backpack.", ["ch1_roots_and_shelter"])
add("ch1_first_guild_contract", "First Guild Contract", "minecraft:emerald", "first_steps",
    [("check", ())],
    [("item", ("minecraft:emerald", 8)), ("xp", (100,))],
    "Visit a village Quest Board and complete 1 Community Job.",
    "Find a Waybound Quest Board in a village. Take a request or a Community job and deliver it.", ["ch1_waystone_network"])
add("ch1_backpack_bound", "Backpack Bound", "travelersbackpack:standard", "first_steps",
    [("have", ("travelersbackpack:standard", 1))],
    [("item", ("minecraft:leather", 6)), ("item", ("minecraft:iron_ingot", 2)), ("xp", (75,))],
    "Craft and equip a Traveler's Backpack.",
    "Craft the Standard backpack and place it to wear it. It keeps your supplies safe on long trips.", ["ch1_roots_and_shelter"])
add("ch1_lift_and_carry", "Lift & Carry", "minecraft:chest", "first_steps",
    [("check", ())],
    [("item", ("minecraft:lead", 2)), ("item", ("minecraft:name_tag", 1)), ("xp", (75,))],
    "Use Carry On to move a chest or an animal into your base.",
    "Empty your hands except for one item, then right-click a chest or a mob while sneaking.", ["ch1_roots_and_shelter"])
add("ch1_lumber_and_vein", "Lumber & Vein", "minecraft:iron_pickaxe", "first_steps",
    [("check", ())],
    [("item", ("minecraft:iron_ingot", 8)), ("item", ("minecraft:wheat_seeds", 8)), ("xp", (75,))],
    "Harvest ore or logs using VeinMiner and RightClickHarvest.",
    "Hold the VeinMiner key while mining a vein or a tree. Right-click a crop to harvest and replant it.", ["ch1_roots_and_shelter"])

# ---------------------------------------------------------------- Chapter 2
add("ch2_the_cooking_pot", "The Cooking Pot", "farmersdelight:cooking_pot", "hearth_harvest",
    [("have", ("farmersdelight:cooking_pot", 1)), ("have", ("farmersdelight:skillet", 1)), ("have", ("farmersdelight:stove", 1))],
    [("item", ("minecraft:bone_meal", 16)), ("item", ("minecraft:wheat_seeds", 8)), ("xp", (100,))],
    "Craft a Stove, a Cooking Pot, and a Skillet (Farmer's Delight).",
    "Cook a meal in the pot and fry one in the skillet to test the kitchen.", ["ch1_lumber_and_vein"])
add("ch2_cutting_board_mastery", "Cutting Board Mastery", "farmersdelight:cutting_board", "hearth_harvest",
    [("have", ("farmersdelight:cutting_board", 1)), ("have", ("farmersdelight:iron_knife", 1))],
    [("item", ("minecraft:cooked_beef", 4)), ("xp", (75,))],
    "Craft a Cutting Board and an Iron Knife.",
    "Use the knife and board to cut ingredients into new ones.", ["ch2_the_cooking_pot"])
add("ch2_chefs_apprentice", "Chef's Apprentice", "minecraft:emerald", "hearth_harvest",
    [("check", ())],
    [("item", ("minecraft:emerald", 6)), ("xp", (100,))],
    "Trade with a Chef or Cook villager, or trade for Chef's Delight food.",
    "Chef's Delight adds Chef and Cook villagers. Trade any meal from them.", ["ch2_cutting_board_mastery"])
add("ch2_tropical_tastes", "Tropical Tastes", "ubesdelight:halo_halo", "hearth_harvest",
    [("have", ("ubesdelight:halo_halo", 1)), ("have", ("ubesdelight:milk_tea_ube", 1))],
    [("item", ("ubesdelight:pandesal", 4)), ("item", ("ubesdelight:cookie_ube", 4)), ("xp", (100,))],
    "Harvest Ube and cook dishes from Ube's Delight.",
    "Halo-halo and Ube milk tea are two of the dishes you can make.", ["ch2_the_cooking_pot"])
add("ch2_rustic_pantry", "Rustic Pantry", "cratedelight:apple_crate", "hearth_harvest",
    [("have", ("cratedelight:apple_crate", 1)), ("have", ("storagedelight:acacia_drawer", 1)), ("check", ())],
    [("item", ("minecraft:golden_apple", 2)), ("xp", (150,))],
    "Craft storage crates and cook 3 different meals from Rustic Delight or More Delight.",
    "The crate and the drawer are the first objectives. Then cook 3 distinct meals and press Mark Done.", ["ch2_cutting_board_mastery"])
add("ch2_feast_on_the_table", "Feast on the Table", "placeable_food:big_hamburger", "hearth_harvest",
    [("have", ("placeable_food:big_hamburger", 1)), ("have", ("placeable_food:bread", 1))],
    [("item", ("minecraft:lantern", 8)), ("xp", (150,))],
    "Place a feast or 3D food item down inside a tavern or your base.",
    "3D Placeable Food turns meals into placeable decoration. Put one on a table.", ["ch2_cutting_board_mastery"])
add("ch2_supply_the_guild", "Supply the Guild", "minecraft:emerald", "hearth_harvest",
    [("check", ())],
    [("item", ("minecraft:emerald", 12)), ("xp", (200,))],
    "Deliver cooked meals to a Quest Board community job.",
    "Post or take a Community job for cooked food at any Quest Board. Repeat this job as often as you like.", ["ch2_feast_on_the_table"])

# ---------------------------------------------------------------- Chapter 3
add("ch3_saddle_up", "Saddle Up", "minecraft:saddle", "sky_saddle_motion",
    [("check", ())],
    [("item", ("minecraft:golden_carrot", 8)), ("xp", (100,))],
    "Tame a horse and inspect its stats (Icy's Better Horses).",
    "Tame a horse, then check its breed, speed, and jump with the mod's info key or item.", ["ch2_the_cooking_pot"])
add("ch3_wings_of_timber", "Wings of Timber", "immersive_aircraft:airship", "sky_saddle_motion",
    [("have", ("immersive_aircraft:airship", 1))],
    [("item", ("minecraft:coal", 32)), ("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Build your first airship or biplane.",
    "Craft the Airship or the Biplane from Immersive Aircraft and take off.", ["ch3_saddle_up"])
add("ch3_skyward_engineering", "Skyward Engineering", "create:propeller", "sky_saddle_motion",
    [("have", ("create:propeller", 1)), ("have", ("create:andesite_casing", 4)), ("have", ("create:mechanical_bearing", 1))],
    [("item", ("minecraft:iron_ingot", 16)), ("xp", (200,))],
    "Build and launch a working Create: Fly contraption.",
    "Propellers, andesite casings, and a mechanical bearing are the core of your first flying machine.", ["ch3_wings_of_timber"])
add("ch3_ace_pilot", "Ace Pilot", "minecraft:elytra", "sky_saddle_motion",
    [("have", ("minecraft:elytra", 1)), ("check", ())],
    [("item", ("minecraft:firework_rocket", 32)), ("xp", (250,))],
    "Equip an Elytra and complete an aerial flight challenge with Do a Barrel Roll enabled.",
    "Take off with a firework, then roll, pitch, and land. Press Mark Done after your flight.", ["ch3_skyward_engineering"])

# ---------------------------------------------------------------- Chapter 4
add("ch4_feel_the_impact", "Feel the Impact", "minecraft:iron_sword", "steel_silent_forging",
    [("kill", ("minecraft:zombie", 3)), ("check", ())],
    [("item", ("minecraft:cooked_beef", 8)), ("xp", (100,))],
    "Test Punchy! combat combos and Punchy! Moves on hostile mobs.",
    "Hit mobs with Punchy! attacks, then try a Punchy! Moves ability (check Controls for its keys).", ["ch1_lumber_and_vein"])
add("ch4_better_than_vanilla", "Better Than Vanilla", "medievalweapons:iron_long_sword", "steel_silent_forging",
    [("have", ("medievalweapons:iron_long_sword", 1)), ("have", ("medievalweapons:iron_big_axe", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Craft a weapon from MedievalWeapons and a heavy battle axe.",
    "MedievalWeapons needs level 20 in Melee. Axes Are Weapons lets axes work with Better Combat.", ["ch4_feel_the_impact"])
add("ch4_knight_of_the_realm", "Knight of the Realm", "magistuarmory:knight_chestplate", "steel_silent_forging",
    [("have", ("magistuarmory:knight_chestplate", 1)), ("have", ("magistuarmory:steel_heatershield", 1))],
    [("item", ("minecraft:iron_ingot", 16)), ("xp", (200,))],
    "Forge a piece of Epic Knights armor or a shield.",
    "Epic Knights armor and shields need level 20 to 40 in Defense. Check the LevelZ skill screen (K).", ["ch4_better_than_vanilla"])
add("ch4_easy_maintenance", "Easy Maintenance", "minecraft:anvil", "steel_silent_forging",
    [("check", ())],
    [("item", ("minecraft:experience_bottle", 8)), ("xp", (150,))],
    "Repair or combine enchanted gear on an anvil.",
    "Easy Anvils removes the too-expensive limit and keeps enchantments. Repair one item, then press Mark Done.", ["ch4_knight_of_the_realm"])

# ---------------------------------------------------------------- Chapter 5
add("ch5_awakening_the_craft", "Awakening the Craft", "runes:crafting_altar", "runes_relics_spellcraft",
    [("have", ("runes:crafting_altar", 1)), ("have", ("runes:arcane_stone", 1))],
    [("item", ("minecraft:lapis_lazuli", 16)), ("xp", (150,))],
    "Craft a Rune Crafting Altar and etch your first Rune.",
    "Runes needs Magic 10 for the altar and arcane stone, and Magic 25 for elemental rune stones.", ["ch4_feel_the_impact"])
add("ch5_path_of_the_wizard", "Path of the Wizard", "wizards:staff_fire", "runes_relics_spellcraft",
    [("have", ("wizards:staff_fire", 1)), ("have", ("wizards:spell_book_arcane", 1))],
    [("item", ("minecraft:lapis_lazuli", 8)), ("xp", (200,))],
    "Craft a Wizard staff and spell book, then cast 10 spells.",
    "Spell gear needs Magic 25 (Magic 30 to 40 for ruby, aether, and netherite gear).", ["ch5_awakening_the_craft"])
add("ch5_oath_of_the_light", "Oath of the Light", "paladins:holy_staff", "runes_relics_spellcraft",
    [("have", ("paladins:holy_staff", 1)), ("have", ("paladins:spell_book_paladin", 1))],
    [("item", ("minecraft:gold_ingot", 8)), ("xp", (200,))],
    "Craft a Paladin or Priest weapon or spell book.",
    "Paladins & Priests gear needs level 25 to 40 in the matching skill.", ["ch5_awakening_the_craft"])
add("ch5_keen_eye", "Keen Eye", "archers:heavy_crossbow", "runes_relics_spellcraft",
    [("have", ("archers:composite_longbow", 1)), ("have", ("archers:heavy_crossbow", 1))],
    [("item", ("minecraft:arrow", 64)), ("item", ("minecraft:feather", 16)), ("xp", (200,))],
    "Craft an Archer bow or crossbow and clear a skeleton camp.",
    "Archers gear needs Archery 25 (netherite, ruby, aether, aeternium: 30 to 40).", ["ch5_awakening_the_craft"])
add("ch5_shadow_step", "Shadow Step", "rogues:iron_dagger", "runes_relics_spellcraft",
    [("have", ("rogues:iron_dagger", 1)), ("have", ("rogues:assassin_armor_chest", 1))],
    [("item", ("minecraft:golden_apple", 2)), ("xp", (200,))],
    "Craft daggers or warrior gear and win a close-quarters duel.",
    "Rogues & Warriors gear needs Melee 25 (higher tiers: 30 to 40).", ["ch5_awakening_the_craft"])
add("ch5_jewelers_touch", "Jeweler's Touch", "jewelry:citrine_ring", "runes_relics_spellcraft",
    [("have", ("jewelry:citrine_ring", 1)), ("have", ("jewelry:citrine_necklace", 1))],
    [("item", ("jewelry:citrine", 2)), ("item", ("jewelry:jade", 2)), ("xp", (200,))],
    "Craft and equip a magical ring or necklace in Curios.",
    "Jewelry needs Magic 25 (unique and netherite jewelry: 35).", ["ch5_awakening_the_craft"])

# ---------------------------------------------------------------- Chapter 6
add("ch6_cartographers_tour", "Cartographer's Tour", "naturescompass:naturescompass", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:spyglass", 1)), ("xp", (150,))],
    "Discover 5 distinct Biomes O' Plenty biomes using Nature's Compass.",
    "Biomes O' Plenty is the only biome mod in this pack. Use Nature's Compass to find each biome.", ["ch1_wayfarers_instinct"])
add("ch6_ruins_of_the_past", "Ruins of the Past", "explorerscompass:explorerscompass", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:cooked_beef", 8)), ("item", ("minecraft:torch", 16)), ("xp", (150,))],
    "Locate and loot an ATi structure or a Moog's Voyager ruin.",
    "Use Explorer's Compass and search for an ATi Structures or MVS structure.", ["ch6_cartographers_tour"])
add("ch6_tavern_crawler", "Tavern Crawler", "minecraft:emerald", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:emerald", 8)), ("xp", (150,))],
    "Clear a Dungeons and Taverns dungeon or visit a tavern.",
    "Dungeons and Taverns adds new dungeons and taverns to the overworld.", ["ch6_ruins_of_the_past"])
add("ch6_towers_and_towns", "Towers & Towns", "waystones:andesite_waystone", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:emerald", 8)), ("xp", (150,))],
    "Visit a Towns and Towers or Repurposed Structures village or tower, then activate its Waystone.",
    "Look for the new village and tower variants, then claim the Waystone there.", ["ch6_tavern_crawler"])
add("ch6_into_the_abyss", "Into the Abyss", "alexscaves:abyssal_altar", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:golden_apple", 2)), ("xp", (200,))],
    "Discover a cave biome from Alex's Caves Continued.",
    "Look for the mod's rare cave biomes underground. They are deep and hard to find without a compass.", ["ch6_towers_and_towns"])
add("ch6_wild_encounters", "Wild Encounters", "minecraft:lead", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:golden_apple", 2)), ("item", ("minecraft:lead", 2)), ("xp", (150,))],
    "Observe or befriend a mob from Naturalist or Friends&Foes.",
    "Naturalist adds animals; Friends&Foes adds new mobs. A Capture Net from Naturalist helps.", ["ch6_cartographers_tour"])

# ---------------------------------------------------------------- Chapter 7
add("ch7_mutant_outbreak", "Mutant Outbreak", "mutantmonsters:chemical_x", "monster_hunts_apex_bosses",
    [("check", ())],
    [("item", ("mutantmonsters:chemical_x", 1)), ("xp", (300,))],
    "Defeat a Mutant Zombie, Mutant Skeleton, or Mutant Creeper.",
    "Mutant Monsters spawn from Chemical X. Craft some, then defeat any Mutant.", ["ch4_knight_of_the_realm"])
add("ch7_whispers_in_the_crypt", "Whispers in the Crypt", "graveyard:bone_dagger", "monster_hunts_apex_bosses",
    [("kill", ("graveyard:reaper", 1))],
    [("item", ("minecraft:iron_ingot", 16)), ("item", ("minecraft:gold_ingot", 8)), ("xp", (300,))],
    "Clear a Graveyard structure and defeat its undead guardian.",
    "The Graveyard adds crypts, catacombs, and altars. Defeat the Reaper that guards them.", ["ch7_mutant_outbreak"])
add("ch7_dragon_slayer", "Dragon Slayer", "iceandfire_fabric:dragonbone", "monster_hunts_apex_bosses",
    [("check", ()), ("kill", ("iceandfire_fabric:pixie", 1))],
    [("item", ("minecraft:diamond", 4)), ("xp", (500,))],
    "Find a Dragon roost, slay a Fire, Ice, or Lightning Dragon, and finish the pixie story encounter.",
    "Ice and Fire adds dragons in roosts across the world. The second objective is the pixie encounter; press Mark Done after you slay a dragon.", ["ch7_whispers_in_the_crypt"])
add("ch7_the_night_lich", "The Night Lich", "minecraft:wither_skeleton_skull", "monster_hunts_apex_bosses",
    [("kill", ("bosses_of_mass_destruction:lich", 1))],
    [("item", ("bosses_of_mass_destruction:soul_star", 1)), ("xp", (500,))],
    "Track down the Lich Tower and defeat the Night Lich.",
    "Bosses of Mass Destruction Reforged boss. Look for the Lich Tower in the overworld.", ["ch7_mutant_outbreak"])
add("ch7_nether_gauntlet", "The Nether Gauntlet", "minecraft:netherite_scrap", "monster_hunts_apex_bosses",
    [("kill", ("bosses_of_mass_destruction:gauntlet", 1))],
    [("item", ("minecraft:netherite_scrap", 2)), ("xp", (500,))],
    "Enter the Nether arena and defeat the Nether Gauntlet.",
    "Find the Gauntlet arena in the Nether. Bring fire resistance.", ["ch7_the_night_lich"])
add("ch7_void_blossom", "The Void Blossom", "bosses_of_mass_destruction:void_blossom", "monster_hunts_apex_bosses",
    [("kill", ("bosses_of_mass_destruction:void_blossom", 1))],
    [("item", ("minecraft:experience_bottle", 8)), ("xp", (500,))],
    "Descend to the Void Blossom's cave and defeat it.",
    "The Void Blossom waits in a deep cave. Bring a light source and a way back up.", ["ch7_nether_gauntlet"])
add("ch7_obsidilith", "The Obsidilith", "bosses_of_mass_destruction:obsidian_heart", "monster_hunts_apex_bosses",
    [("kill", ("bosses_of_mass_destruction:obsidilith", 1))],
    [("item", ("bosses_of_mass_destruction:obsidian_heart", 1)), ("xp", (600,))],
    "Defeat the Obsidilith in the End.",
    "The Obsidilith is an End boss. Its arena is built from obsidian.", ["ch7_void_blossom"])
add("ch7_trials_of_adventurez", "Trials of AdventureZ", "adventurez:gilded_netherite_fragment", "monster_hunts_apex_bosses",
    [("kill", ("adventurez:blackstone_golem", 1))],
    [("item", ("adventurez:gilded_netherite_fragment", 2)), ("xp", (300,))],
    "Hunt down a Blackstone Golem or another AdventureZ mini-boss.",
    "Blackstone Golems roam the Nether. Gilded netherite gear needs level 35 in its skill.", ["ch7_mutant_outbreak"])

# ---------------------------------------------------------------- Chapter 8 (milestones + 16-eye ledger)
add("ch8_first_glimmers", "Gather 4/16 Eyes: The First Glimmers", "endrem:old_eye", "sixteen_eyes_ledger",
    [("check", ())],
    [("item", ("waystones:warp_stone", 1)), ("item", ("minecraft:enchanted_golden_apple", 1)), ("xp", (200,))],
    "Track and hold any 4 of the 16 End Remastered eyes. Then press Mark Done.",
    "Use the ledger entries in this chapter. Any 4 different eyes count.")
add("ch8_halfway_to_the_void", "Gather 8/16 Eyes: Halfway to the Void", "endrem:guardian_eye", "sixteen_eyes_ledger",
    [("check", ())],
    [("item", ("minecraft:diamond", 6)), ("xp", (300,))],
    "Track and hold any 8 of the 16 End Remastered eyes. Then press Mark Done.",
    "Half of the ledger done. Keep a spare eye for the stronghold search.", ["ch8_first_glimmers"])
add("ch8_portal_calls", "Gather 12/16 Eyes: The Portal Calls", "endrem:wither_eye", "sixteen_eyes_ledger",
    [("check", ())],
    [("item", ("minecraft:netherite_upgrade_smithing_template", 1)), ("item", ("minecraft:experience_bottle", 8)), ("xp", (400,))],
    "Track and hold any 12 of the 16 End Remastered eyes. Then press Mark Done.",
    "12 different eyes open an End portal. The other 4 are optional.", ["ch8_halfway_to_the_void"])
add("ch8_eye_ledger_complete", "Gather 16/16 Eyes: The Eye Ledger Complete", "endrem:ancient_portal_frame", "sixteen_eyes_ledger",
    [("check", ())],
    [("item", ("minecraft:diamond", 8)), ("xp", (1000,))],
    "Track and hold all 16 End Remastered eyes. Then press Mark Done.",
    "The ledger is complete. Unlock the End Portal expedition and claim the Guild Master title.", ["ch8_portal_calls"])

EYES = [
    ("old_eye", "Old Eye", "desert", "Lore: it once belonged to one of the great Sandworms. Found in desert pyramid chests."),
    ("rogue_eye", "Rogue Eye", "jungle", "Lore: it is said to have taught our ancestors redstone. Found in jungle temple chests."),
    ("nether_eye", "Nether Eye", "nether", "Lore: lost by a demon in the battle between the Aether and the Nether. Found in Nether fortress chests."),
    ("cold_eye", "Cold Eye", "igloo", "Lore: left behind by the Iceologers before they vanished. Found in igloo basement chests."),
    ("corrupted_eye", "Corrupted Eye", "pillager", "Lore: the eye of a greedy king. Found in pillager outpost chests."),
    ("magical_eye", "Magical Eye", "mansion", "Lore: without this eye, the Evoker has no power. Found in woodland mansion chests or dropped by an Evoker."),
    ("black_eye", "Black Eye", "treasure", "Lore: pirates say it gave sight to the Black Pearl. Found in buried treasure chests."),
    ("lost_eye", "Lost Eye", "mineshaft", "Lore: forged by the first blacksmiths of time. Found in abandoned mineshaft chests."),
    ("cursed_eye", "Cursed Eye", "bastion", "Lore: the Piglins swore to protect it with their lives. Found in bastion treasure room chests."),
    ("guardian_eye", "Guardian Eye", "ocean", "Lore: it has seen many warriors drown in the deep sea. Dropped by an Elder Guardian."),
    ("wither_eye", "Wither Eye", "wither", "Lore: it has witnessed destruction. Dropped by the Wither."),
    ("exotic_eye", "Exotic Eye", "craft", "Lore: rumors say it leads to Atlantis. Craft it from 1 conduit, 1 each of bubble, fire, horn, and tube coral, 2 glow ink sacs, and 1 Eye of Ender."),
    ("undead_eye", "Undead Eye", "craft", "Lore: a memory of past lives. Craft it from an Undead Soul (skeleton horse drop), a bone, rotten flesh, a ghast tear, and a phantom membrane."),
    ("witch_eye", "Witch Eye", "craft", "Lore: it has seen ancient brewing recipes. Craft it from 1 Eye of Ender and 1 Witch Pupil (witch drop)."),
    ("evil_eye", "Evil Eye", "trade", "Lore: a holy talisman against bad luck. Buy it from a master-level Cleric villager for emeralds and a rabbit's foot."),
    ("cryptic_eye", "Cryptic Eye", "enchant", "Lore: patience is the road to wisdom. It has a small chance to appear when you enchant an item at an enchanting table."),
]
for key, name, tag, hint in EYES:
    add(f"eye_{key}", name, f"endrem:{key}", "sixteen_eyes_ledger",
        [("have", (f"endrem:{key}", 1))],
        [("xp", (150,))],
        f"{name} from End Remastered. Hold it in your inventory to mark the ledger entry. {hint}",
        hint)

# ---------------------------------------------------------------- Chapter 9
add("ch9_depths_of_better_nether", "Depths of Better Nether", "minecraft:netherite_scrap", "beyond_the_rift",
    [("check", ())],
    [("item", ("minecraft:netherite_scrap", 2)), ("item", ("minecraft:blaze_rod", 4)), ("xp", (300,))],
    "Explore 3 Better Nether biomes and place a Waystone there.",
    "BetterNether adds many Nether biomes, blocks, and structures. Place and activate a Waystone in the Nether.", ["ch7_nether_gauntlet"])
add("ch9_horizons_of_better_end", "Horizons of Better End", "minecraft:ender_pearl", "beyond_the_rift",
    [("check", ())],
    [("item", ("minecraft:ender_pearl", 8)), ("item", ("minecraft:shulker_shell", 4)), ("xp", (400,))],
    "Explore 3 Better End biomes and collect their End materials.",
    "BetterEnd adds new End biomes, plants, and gear. Collect materials from three different biomes.", ["ch8_eye_ledger_complete", "ch9_depths_of_better_nether"])
add("ch9_rift_walker", "Rift Walker", "voidz:void_stone", "beyond_the_rift",
    [("have", ("voidz:void_stone", 1)), ("kill", ("adventurez:void_shadow", 1))],
    [("xp", (1000,))],
    "Enter the VoidZ dimension through a Void Portal and defeat the Void Shadow.",
    "Craft Void Stone, build and light a Void Portal, then defeat the Void Shadow inside.", ["ch9_horizons_of_better_end"])
add("ch9_mythic_ascension", "Mythic Ascension", "mythicupgrades:ruby_sword", "beyond_the_rift",
    [("check", ())],
    [("item", ("minecraft:diamond", 8)), ("xp", (500,))],
    "Forge a piece of Mythic Upgrades gear.",
    "Mythic Upgrades gear needs level 45 to 60 in Melee, Defense, or Mining. Press Mark Done once you forge any piece.", ["ch9_horizons_of_better_end"])
add("ch9_beyond_netherite", "Beyond Netherite", "advancednetherite:netherite_diamond_chestplate", "beyond_the_rift",
    [("check", ())],
    [("item", ("minecraft:firework_rocket", 16)), ("xp", (1000,))],
    "Upgrade your armor or main weapon to Advanced Netherite.",
    "Advanced Netherite gear needs level 40 to 55 in Defense, Melee, or Mining. Press Mark Done once you upgrade any piece.", ["ch9_mythic_ascension"])

# ---------------------------------------------------------------- assemble
book = {
    "schema": 1,
    "id": BOOK_ID,
    "revision": 1,
    "title": "AxolochiSMP Guild Journal",
    "chapters": chapters,
    "types": [],
    "quests": Q,
}

# sanity
ids = [q["id"] for q in Q]
assert len(ids) == len(set(ids)), "duplicate quest id"
chs = {c["id"] for c in chapters}
for q in Q:
    assert q["chapter"] in chs, q["id"]
    for p in q.get("prerequisites", {}).get("quests", []):
        assert p in ids, (q["id"], p)

out = os.path.join(ROOT, "config", "waybound", "quests", "pack.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(book, open(out, "w"), indent=2)
print("book:", out, "chapters:", len(chapters), "quests:", len(Q))

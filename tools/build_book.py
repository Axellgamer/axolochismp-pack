#!/usr/bin/env python3
"""Build config/waybound/quests/pack.json for Waybound 3.3 (book schema 1).

Schema source: Waybound 3.3 Fabric jar (dev/muted/waybound/content/PackValidator$Check).
Top-level fields: schema, id, revision, title, chapters, types, quests, journals,
reputation_groups, chapter_text, features, settings.
Chapter fields: id, title, subtitle, ownership, introduction, completion, tree,
quest_groups, chapter_group, journey, appearance, hidden_from_journal,
ftb_source_visibility, ftb_source. There is NO chapter icon/position field.
Quest fields: id, title, subtitle, description, hint, chapter, type, guide_page,
ponder_item, ownership, optional, archived, visibility, dependency_visibility,
reveal_after_tasks, repeat_on_claim, latch_tasks, sequential_tasks,
max_completable_dependants, progression, prerequisites, objectives, rewards,
artwork, appearance, position, text_styles, quest_group, chapter_links,
difficulty, length, recommended_level, recommended_item, announce_completion,
time_limit_seconds, repeat_seconds, max_repeats, streak_period, fail_on_death,
retry_delay_seconds, minimum_objectives, quest_points, guild_points, season_week,
map, dialogue, journey, ignore_reward_blocking, disable_toast,
hide_text_until_complete, individual_rewards, tags and ftb_* fields.
Icons live in appearance.icon -> {kind:"item", resource:"<item id>"}.
Positions live on quests as position -> {x:int, y:int} (-8192..8192).
Prerequisites: {mode: all|any|at_least, minimum, quests:[...], objectives:[...]}.
Objectives: {id, type, version, data}; fields only id/type/version/data/stage/
bonus_rewards/entity_display/appearance/optional/label.
Rewards: {id, type, version, data}; fields only id/type/version/data/
exclude_from_claim_all/auto_claim/team_reward/claim_group/label/appearance.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NS = "axolochismp"
BOOK_ID = f"{NS}:guild_journal"

def qid(q):
    return f"{NS}:{q}"

def icon_obj(item):
    return {"kind": "item", "resource": item}

def have(item, count=1):
    return {"type": "waybound:have", "version": 1, "data": {"item": item, "count": count}}
def craft(item, count=1):
    return {"type": "waybound:craft", "version": 1, "data": {"item": item, "count": count}}
def kill(entity, count=1):
    return {"type": "waybound:kill", "version": 1, "data": {"entity": entity, "count": count}}
def check():
    # ObjectiveTypes.validate always requires data.count (1..2147483647), and
    # checkmark is an event objective whose count must be exactly 1.
    return {"type": "waybound:checkmark", "version": 1, "data": {"count": 1}}
def item_reward(item, count=1):
    return {"type": "waybound:item", "version": 1, "data": {"item": item, "count": count}}
def xp(points):
    return {"type": "waybound:xp", "version": 1, "data": {"points": points}}

chapters = [
    ("first_steps", "First Steps & Homestead", "minecraft:crafting_table",
     "Survive, settle down, and learn to navigate without a minimap. Then take your first Guild contract.",
     "Your homestead stands and the Guild knows your name."),
    ("hearth_harvest", "Hearth, Harvest & Taverns", "farmersdelight:cooking_pot",
     "Build a kitchen that feeds the SMP. Farmer's Delight and its add-ons are the heart of every tavern.",
     "Your tavern table is full and the Guild is fed."),
    ("sky_saddle_motion", "Sky, Saddle & Motion", "minecraft:saddle",
     "Master horses, aircraft, and elytra travel across Biomes O' Plenty and the deep caves.",
     "No horizon is too far now."),
    ("steel_silent_forging", "Steel & Combat", "minecraft:iron_sword",
     "Master melee weapons, shields, and anvil work with Better Combat, Punchy!, MedievalWeapons, and Epic Knights.",
     "You hold the line in steel."),
    ("runes_relics_spellcraft", "Runes, Relics & Spellcraft", "runes:crafting_altar",
     "Unlock Spell Engine classes (Wizards, Paladins & Priests, Archers, Rogues & Warriors), Runes, and magical jewelry.",
     "Every school of magic answers to you."),
    ("delving_world_discovery", "Delving & World Discovery", "naturescompass:naturescompass",
     "Explore overworld biomes, structures, and the deep caves.",
     "The map in your journal is full of stories."),
    ("monster_hunts_apex_bosses", "Monster Hunts & Apex Bosses", "bosses_of_mass_destruction:obsidian_heart",
     "Check off threats from Boss Checklist and bring down every major boss.",
     "The apex threats are gone. The SMP is safe."),
    ("sixteen_eyes_ledger", "The Sixteen Eyes Ledger", "endrem:ancient_portal_frame",
     "Track all 16 End Remastered eyes. Each entry gives a lore hint for its biome, structure, boss, or recipe.",
     "The ledger is complete. The End portal awaits."),
    ("beyond_the_rift", "Beyond the Rift", "voidz:void_stone",
     "Conquer VoidZ, Mythic Upgrades, Advanced Netherite, and the End.",
     "You have gone beyond the rift and returned."),
]

CHAPTER_IDS = [c[0] for c in chapters]
chapter_order = []
chapter_count = {}

Q = []
def add(qid_local, title, icon, chapter, objectives, rewards, description="", hint="", prereqs=None, ownership="party"):
    if chapter not in chapter_order:
        chapter_order.append(chapter)
        chapter_count[chapter] = 0
    i = chapter_count[chapter]
    chapter_count[chapter] += 1
    q = {
        "id": qid(qid_local),
        "title": title,
        "description": description,
        "hint": hint,
        "chapter": qid(chapter),
        "ownership": ownership,
        "position": {"x": (i % 5) * 240 - 480, "y": (i // 5) * 160 - 480},
        "appearance": {"icon": icon_obj(icon)},
    }
    if prereqs:
        q["prerequisites"] = {"mode": "all", "quests": [qid(p) for p in prereqs]}
    q["objectives"] = []
    for n, (kind, args) in enumerate(objectives, 1):
        oid = f"{qid_local}_{n}"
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
        q["objectives"].append({"id": qid(oid), **o})
    q["rewards"] = []
    for n, (kind, args) in enumerate(rewards, 1):
        rid = f"{qid_local}_reward_{n}"
        if kind == "item":
            r = item_reward(*args)
        elif kind == "xp":
            r = xp(*args)
        else:
            raise ValueError(kind)
        q["rewards"].append({"id": qid(rid), **r})
    Q.append(q)

# ---------------------------------------------------------------- Chapter 1
add("ch1_open_the_ledger", "Open the Ledger", "minecraft:written_book", "first_steps",
    [("check", ())],
    [("item", ("minecraft:bread", 8)), ("xp", (50,))],
    "Open the Waybound Journal (default key: J) and pin your first quest.",
    "Press J, open this chapter, and pin a quest. Then press Mark Done here.")
add("ch1_roots_and_shelter", "Roots & Shelter", "minecraft:crafting_table", "first_steps",
    [("have", ("minecraft:crafting_table", 1)), ("have", ("minecraft:oak_planks", 16))],
    [("item", ("minecraft:torch", 16)), ("xp", (75,))],
    "Place a crafting table and stock up on planks for your starter base.",
    "Punch one tree, craft planks, then place a crafting table.", ["ch1_open_the_ledger"])
add("ch1_first_bed", "A Place to Sleep", "minecraft:red_bed", "first_steps",
    [("have", ("minecraft:red_bed", 1)), ("have", ("minecraft:torch", 8))],
    [("item", ("minecraft:bread", 4)), ("xp", (75,))],
    "Craft a bed and light your base with torches. Sleep once to set your spawn.",
    "Three wool and three planks make a bed. Use the bed at night.", ["ch1_roots_and_shelter"])
add("ch1_first_furnace", "First Furnace", "minecraft:furnace", "first_steps",
    [("have", ("minecraft:furnace", 1)), ("have", ("minecraft:coal", 8))],
    [("item", ("minecraft:cooked_beef", 4)), ("xp", (75,))],
    "Craft a furnace and gather fuel for your first smelt.",
    "Cobblestone makes a furnace. Coal or charcoal is fuel.", ["ch1_roots_and_shelter"])
add("ch1_wooden_tools", "Wooden Beginnings", "minecraft:wooden_pickaxe", "first_steps",
    [("have", ("minecraft:wooden_pickaxe", 1)), ("have", ("minecraft:wooden_axe", 1)), ("have", ("minecraft:wooden_sword", 1))],
    [("item", ("minecraft:oak_planks", 16)), ("xp", (75,))],
    "Craft a wooden pickaxe, axe, and sword.",
    "Planks and sticks are enough to start the tool tier chain.", ["ch1_roots_and_shelter"])
add("ch1_stone_tools", "Stone Age", "minecraft:stone_pickaxe", "first_steps",
    [("have", ("minecraft:stone_pickaxe", 1)), ("have", ("minecraft:stone_axe", 1)), ("have", ("minecraft:stone_sword", 1))],
    [("item", ("minecraft:iron_ingot", 4)), ("xp", (100,))],
    "Upgrade to stone tools.",
    "Mine cobblestone with your wooden pickaxe, then craft the stone set.", ["ch1_wooden_tools"])
add("ch1_iron_tools", "Iron Standard", "minecraft:iron_pickaxe", "first_steps",
    [("have", ("minecraft:iron_pickaxe", 1)), ("have", ("minecraft:iron_axe", 1)), ("have", ("minecraft:iron_sword", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Smelt iron and craft the iron tool set.",
    "Iron ore needs a stone pickaxe or better.", ["ch1_stone_tools"])
add("ch1_golden_tools", "Gilded Tools", "minecraft:golden_pickaxe", "first_steps",
    [("have", ("minecraft:golden_pickaxe", 1)), ("have", ("minecraft:golden_sword", 1))],
    [("item", ("minecraft:gold_ingot", 4)), ("xp", (100,))],
    "Craft a golden pickaxe and golden sword.",
    "Gold tools are fast, even if they are fragile.", ["ch1_iron_tools"])
add("ch1_diamond_tools", "Diamond Edge", "minecraft:diamond_pickaxe", "first_steps",
    [("have", ("minecraft:diamond_pickaxe", 1)), ("have", ("minecraft:diamond_sword", 1))],
    [("item", ("minecraft:diamond", 3)), ("xp", (250,))],
    "Craft a diamond pickaxe and diamond sword.",
    "Diamonds spawn deep underground. Bring torches and food.", ["ch1_iron_tools"])
add("ch1_leather_armor", "Leather Kit", "minecraft:leather_chestplate", "first_steps",
    [("have", ("minecraft:leather_helmet", 1)), ("have", ("minecraft:leather_chestplate", 1)), ("have", ("minecraft:leather_boots", 1))],
    [("item", ("minecraft:leather", 4)), ("xp", (100,))],
    "Craft a basic leather armor set.",
    "Cow leather makes the first armor tier.", ["ch1_roots_and_shelter"])
add("ch1_iron_armor", "Iron Guard", "minecraft:iron_chestplate", "first_steps",
    [("have", ("minecraft:iron_helmet", 1)), ("have", ("minecraft:iron_chestplate", 1)), ("have", ("minecraft:iron_leggings", 1)), ("have", ("minecraft:iron_boots", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Forge a full iron armor set.",
    "Iron armor needs 24 iron ingots in total.", ["ch1_leather_armor"])
add("ch1_diamond_armor", "Diamond Guard", "minecraft:diamond_chestplate", "first_steps",
    [("have", ("minecraft:diamond_helmet", 1)), ("have", ("minecraft:diamond_chestplate", 1)), ("have", ("minecraft:diamond_leggings", 1)), ("have", ("minecraft:diamond_boots", 1))],
    [("item", ("minecraft:diamond", 4)), ("xp", (300,))],
    "Forge a full diamond armor set.",
    "Diamond armor takes 24 diamonds. Mine with Fortune if you can.", ["ch1_iron_armor"])
add("ch1_first_diamond", "First Diamond", "minecraft:diamond", "first_steps",
    [("have", ("minecraft:diamond", 1))],
    [("item", ("minecraft:iron_pickaxe", 1)), ("xp", (150,))],
    "Find and mine your first diamond.",
    "Diamonds sit near bedrock. Dig down safely and watch for lava.", ["ch1_stone_tools"])
add("ch1_first_nether_trip", "Into the Nether", "minecraft:flint_and_steel", "first_steps",
    [("have", ("minecraft:obsidian", 10)), ("check", ())],
    [("item", ("minecraft:gold_ingot", 4)), ("xp", (200,))],
    "Build a Nether portal, light it, and step through.",
    "Mine obsidian with a diamond pickaxe. Flint and steel lights the frame. Press Mark Done after you enter.", ["ch1_diamond_tools"])
add("ch1_first_enchant", "First Enchantment", "minecraft:enchanting_table", "first_steps",
    [("have", ("minecraft:enchanting_table", 1)), ("have", ("minecraft:lapis_lazuli", 8)), ("check", ())],
    [("item", ("minecraft:experience_bottle", 4)), ("xp", (200,))],
    "Craft an enchanting table and enchant one item.",
    "Obsidian, diamonds, and a book make the table. Place bookshelves around it and press Mark Done after one enchant.", ["ch1_diamond_tools"])
add("ch1_first_trade", "First Trade", "minecraft:emerald", "first_steps",
    [("check", ())],
    [("item", ("minecraft:emerald", 4)), ("xp", (100,))],
    "Trade with a villager for the first time.",
    "Find a village and swap any item for an emerald or buy a tool. Then press Mark Done.", ["ch1_roots_and_shelter"])
add("ch1_waystone_network", "The Waystone Network", "waystones:andesite_waystone", "first_steps",
    [("check", ())],
    [("item", ("waystones:warp_stone", 1)), ("xp", (100,))],
    "Craft or activate your first Waystone.",
    "Craft any Waystone, place it, and activate it. Waystones become your fast-travel network.", ["ch1_roots_and_shelter"])
add("ch1_wayfarers_instinct", "Wayfarer's Instinct", "explorerscompass:explorerscompass", "first_steps",
    [("have", ("naturescompass:naturescompass", 1)), ("have", ("explorerscompass:explorerscompass", 1))],
    [("item", ("minecraft:leather", 4)), ("item", ("minecraft:paper", 8)), ("xp", (100,))],
    "Craft a Nature's Compass and an Explorer's Compass.",
    "These two compasses replace the removed minimap and Jade. Keep both in your backpack.", ["ch1_roots_and_shelter"])
add("ch1_backpack_bound", "Backpack Bound", "travelersbackpack:standard", "first_steps",
    [("have", ("travelersbackpack:standard", 1)), ("check", ())],
    [("item", ("minecraft:leather", 6)), ("item", ("minecraft:iron_ingot", 2)), ("xp", (100,))],
    "Craft the Standard Traveler's Backpack and equip it.",
    "Craft the Standard backpack with leather, strings, chests, sleeping bags, and a backpack tank. Place it down or use the backpack key to wear it. Then press Mark Done.", ["ch1_roots_and_shelter"])
add("ch1_backpack_tank", "Backpack Tank", "travelersbackpack:backpack_tank", "first_steps",
    [("have", ("travelersbackpack:backpack_tank", 1))],
    [("item", ("minecraft:iron_ingot", 4)), ("xp", (75,))],
    "Craft a Backpack Tank, the core part of every Traveler's Backpack.",
    "The Standard backpack recipe also needs one Backpack Tank.", ["ch1_backpack_bound"])
add("ch1_backpack_upgrade", "Upgrade Your Pack", "travelersbackpack:iron_tier_upgrade", "first_steps",
    [("have", ("travelersbackpack:iron_tier_upgrade", 1))],
    [("item", ("minecraft:leather", 4)), ("xp", (100,))],
    "Craft an Iron Tier Upgrade for your Traveler's Backpack.",
    "Use the upgrade in the backpack upgrade screen to raise its storage tier.", ["ch1_backpack_tank"])
add("ch1_lift_and_carry", "Lift & Carry", "minecraft:chest", "first_steps",
    [("check", ())],
    [("item", ("minecraft:lead", 2)), ("item", ("minecraft:name_tag", 1)), ("xp", (75,))],
    "Use Carry On to move a chest or an animal into your base.",
    "Empty your hands except for one item, then right-click a chest or a mob while sneaking.", ["ch1_roots_and_shelter"])
add("ch1_veinminer", "Vein Miner", "minecraft:iron_pickaxe", "first_steps",
    [("check", ())],
    [("item", ("minecraft:coal", 16)), ("xp", (100,))],
    "Mine a whole ore vein or tree with VeinMiner.",
    "Hold the VeinMiner key while mining an ore or log block.", ["ch1_roots_and_shelter"])
add("ch1_rightclick_harvest", "RightClick Harvest", "minecraft:wheat", "first_steps",
    [("have", ("minecraft:wheat", 8)), ("check", ())],
    [("item", ("minecraft:wheat_seeds", 8)), ("xp", (75,))],
    "Harvest a crop with RightClickHarvest.",
    "Right-click a mature crop to harvest and replant it in one click. Then press Mark Done.", ["ch1_roots_and_shelter"])
add("ch1_easy_anvils", "Easy Anvils", "minecraft:anvil", "first_steps",
    [("have", ("minecraft:anvil", 1)), ("check", ())],
    [("item", ("minecraft:experience_bottle", 6)), ("xp", (150,))],
    "Repair or combine gear on an anvil.",
    "Easy Anvils removes the too-expensive limit and keeps enchantments. Repair one item, then press Mark Done.", ["ch1_iron_tools"])
add("ch1_zoomify", "Zoom In", "minecraft:spyglass", "first_steps",
    [("check", ())],
    [("item", ("minecraft:spyglass", 1)), ("xp", (75,))],
    "Use the Zoomify key to look far away.",
    "Hold the Zoomify key while looking at the horizon. Press Mark Done after you try it.", ["ch1_roots_and_shelter"])
add("ch1_falling_leaves", "Falling Leaves", "biomesoplenty:jacaranda_leaves", "first_steps",
    [("check", ())],
    [("item", ("biomesoplenty:jacaranda_sapling", 2)), ("xp", (75,))],
    "Watch the falling leaves in a Biomes O' Plenty forest.",
    "Walk under a Jacaranda, Redwood, or Maple tree and press Mark Done when leaves fall.", ["ch1_roots_and_shelter"])
add("ch1_grindstone", "Grindstone Tuning", "minecraft:grindstone", "first_steps",
    [("have", ("minecraft:grindstone", 1)), ("check", ())],
    [("item", ("minecraft:experience_bottle", 3)), ("xp", (100,))],
    "Craft a grindstone and rework an enchanted item.",
    "Place a grindstone and use it to remove or repair enchantments. Press Mark Done.", ["ch1_iron_tools"])
add("ch1_smithing_table", "Smithing Table", "minecraft:smithing_table", "first_steps",
    [("have", ("minecraft:smithing_table", 1))],
    [("item", ("minecraft:iron_ingot", 4)), ("xp", (100,))],
    "Craft a smithing table for armor trims and upgrades.",
    "Four planks and two iron ingots make a smithing table.", ["ch1_iron_tools"])
add("ch1_first_guild_contract", "First Guild Contract", "minecraft:emerald", "first_steps",
    [("check", ())],
    [("item", ("minecraft:emerald", 8)), ("xp", (150,))],
    "Visit a village Quest Board and complete 1 Community Job.",
    "Find a Waybound Quest Board in a village. Take a request or a Community job and deliver it.", ["ch1_waystone_network"])

# ---------------------------------------------------------------- Chapter 2
add("ch2_the_cooking_pot", "The Cooking Pot", "farmersdelight:cooking_pot", "hearth_harvest",
    [("have", ("farmersdelight:cooking_pot", 1)), ("have", ("farmersdelight:skillet", 1)), ("have", ("farmersdelight:stove", 1))],
    [("item", ("minecraft:bone_meal", 16)), ("item", ("minecraft:wheat_seeds", 8)), ("xp", (100,))],
    "Craft a Stove, a Cooking Pot, and a Skillet (Farmer's Delight).",
    "Cook a meal in the pot and fry one in the skillet to test the kitchen.", ["ch1_first_furnace"])
add("ch2_cutting_board_mastery", "Cutting Board Mastery", "farmersdelight:cutting_board", "hearth_harvest",
    [("have", ("farmersdelight:cutting_board", 1)), ("have", ("farmersdelight:iron_knife", 1))],
    [("item", ("minecraft:cooked_beef", 4)), ("xp", (75,))],
    "Craft a Cutting Board and an Iron Knife.",
    "Use the knife and board to cut ingredients into new ones.", ["ch2_the_cooking_pot"])
add("ch2_kitchen_decor", "Kitchen Decor", "farmersdelight:canvas_rug", "hearth_harvest",
    [("have", ("farmersdelight:oak_cabinet", 1)), ("have", ("farmersdelight:canvas_rug", 1))],
    [("item", ("minecraft:oak_planks", 16)), ("xp", (75,))],
    "Craft an Oak Cabinet and a Canvas Rug for your kitchen.",
    "Farmer's Delight cabinets and rugs make a tavern feel lived in.", ["ch2_the_cooking_pot"])
add("ch2_breakfast_plate", "Breakfast Plate", "farmersdelight:bacon_and_eggs", "hearth_harvest",
    [("have", ("farmersdelight:bacon_and_eggs", 1)), ("have", ("farmersdelight:fried_egg", 1)), ("have", ("farmersdelight:hamburger", 1))],
    [("item", ("minecraft:bread", 4)), ("xp", (100,))],
    "Cook a Farmer's Delight breakfast: Bacon and Eggs, Fried Egg, and a Hamburger.",
    "Eggs, bacon, and a cutting board start the morning right.", ["ch2_the_cooking_pot"])
add("ch2_soups_and_stews", "Soups & Stews", "farmersdelight:beef_stew", "hearth_harvest",
    [("have", ("farmersdelight:beef_stew", 1)), ("have", ("farmersdelight:chicken_soup", 1)), ("have", ("farmersdelight:vegetable_soup", 1)), ("have", ("farmersdelight:bone_broth", 1))],
    [("item", ("minecraft:bowl", 8)), ("xp", (100,))],
    "Cook four soups and stews from Farmer's Delight.",
    "Bowls, vegetables, and a Cooking Pot are all you need.", ["ch2_the_cooking_pot"])
add("ch2_grilled_and_roast", "Grilled & Roast", "farmersdelight:roast_chicken", "hearth_harvest",
    [("have", ("farmersdelight:grilled_salmon", 1)), ("have", ("farmersdelight:roast_chicken", 1)), ("have", ("farmersdelight:shepherds_pie", 1)), ("have", ("farmersdelight:stuffed_pumpkin", 1))],
    [("item", ("minecraft:coal", 16)), ("xp", (120,))],
    "Roast a chicken, grill salmon, and bake a shepherd's pie and stuffed pumpkin.",
    "Roast Chicken and Stuffed Pumpkin are feast blocks you can place on the table.", ["ch2_the_cooking_pot"])
add("ch2_salads_and_sides", "Salads & Sides", "farmersdelight:mixed_salad", "hearth_harvest",
    [("have", ("farmersdelight:fruit_salad", 1)), ("have", ("farmersdelight:mixed_salad", 1)), ("have", ("farmersdelight:ratatouille", 1)), ("have", ("farmersdelight:stuffed_potato", 1))],
    [("item", ("minecraft:carrot", 8)), ("xp", (100,))],
    "Make four fresh Farmer's Delight sides.",
    "Use the Cutting Board for salads and the Cooking Pot for ratatouille.", ["ch2_cutting_board_mastery"])
add("ch2_sweets_and_drinks", "Sweets & Drinks", "farmersdelight:apple_cider", "hearth_harvest",
    [("have", ("farmersdelight:apple_cider", 1)), ("have", ("farmersdelight:hot_cocoa", 1)), ("have", ("farmersdelight:chocolate_pie", 1)), ("have", ("farmersdelight:sweet_berry_cheesecake", 1))],
    [("item", ("minecraft:sugar", 8)), ("xp", (120,))],
    "Brew drinks and bake pies for the tavern dessert table.",
    "Apple Cider and Hot Cocoa come from the Cooking Pot.", ["ch2_the_cooking_pot"])
add("ch2_rice_and_rolls", "Rice & Rolls", "farmersdelight:kelp_roll", "hearth_harvest",
    [("have", ("farmersdelight:cooked_rice", 1)), ("have", ("farmersdelight:kelp_roll", 1)), ("have", ("farmersdelight:salmon_roll", 1)), ("have", ("farmersdelight:cabbage_rolls", 1))],
    [("item", ("farmersdelight:rice", 8)), ("xp", (100,))],
    "Cook rice and roll kelp, salmon, and cabbage.",
    "Rice grows from Rice Panicles near water.", ["ch2_cutting_board_mastery"])
add("ch2_chefs_own", "Chef's Own Table", "farmersdelight:pasta_with_meatballs", "hearth_harvest",
    [("have", ("farmersdelight:pasta_with_meatballs", 1)), ("have", ("farmersdelight:dumplings", 1)), ("have", ("farmersdelight:honey_glazed_ham", 1)), ("have", ("farmersdelight:steak_and_potatoes", 1))],
    [("item", ("minecraft:emerald", 4)), ("xp", (150,))],
    "Cook four showpiece meals from Farmer's Delight.",
    "Pasta, dumplings, glazed ham, and steak: the full chef's table.", ["ch2_the_cooking_pot"])
add("ch2_chefs_apprentice", "Chef's Apprentice", "minecraft:emerald", "hearth_harvest",
    [("check", ())],
    [("item", ("minecraft:emerald", 6)), ("xp", (100,))],
    "Trade with a Chef or Cook villager from Chef's Delight.",
    "Chef's Delight adds Chef and Cook villagers. Trade any meal from them, then press Mark Done.", ["ch2_cutting_board_mastery"])
add("ch2_more_breakfast", "More Delight Breakfast", "moredelight:toast_with_egg", "hearth_harvest",
    [("have", ("moredelight:toast_with_egg", 1)), ("have", ("moredelight:omelette", 1)), ("have", ("moredelight:egg_with_bacon_sandwich", 1))],
    [("item", ("minecraft:egg", 8)), ("xp", (100,))],
    "Cook three breakfast dishes from More Delight.",
    "Toast, eggs, and bacon make the More Delight morning menu.", ["ch2_the_cooking_pot"])
add("ch2_more_sandwiches", "Sandwich Board", "moredelight:steak_sandwich", "hearth_harvest",
    [("have", ("moredelight:chicken_sandwich_with_egg_and_tomato", 1)), ("have", ("moredelight:steak_sandwich", 1)), ("have", ("moredelight:porkchop_sandwich", 1)), ("have", ("moredelight:tomato_sandwich", 1))],
    [("item", ("minecraft:bread", 8)), ("xp", (120,))],
    "Make four sandwiches from More Delight.",
    "Bread plus a filling makes a sandwich on the Cutting Board.", ["ch2_more_breakfast"])
add("ch2_more_dinners", "More Delight Dinners", "moredelight:loaded_hamburger", "hearth_harvest",
    [("have", ("moredelight:creamy_pasta_with_chicken_cuts", 1)), ("have", ("moredelight:cooked_rice_with_beef", 1)), ("have", ("moredelight:diced_potatoes_with_porkchop", 1)), ("have", ("moredelight:loaded_hamburger", 1))],
    [("item", ("minecraft:cooked_beef", 4)), ("xp", (120,))],
    "Cook four dinner plates from More Delight.",
    "More Delight extends Farmer's Delight with rice bowls, pasta, and loaded burgers.", ["ch2_the_cooking_pot"])
add("ch2_more_sides", "More Delight Sides", "moredelight:mashed_potatoes", "hearth_harvest",
    [("have", ("moredelight:mashed_potatoes", 1)), ("have", ("moredelight:potato_salad", 1)), ("have", ("moredelight:carrot_soup", 1)), ("have", ("moredelight:chicken_salad", 1))],
    [("item", ("minecraft:potato", 8)), ("xp", (100,))],
    "Make four More Delight sides.",
    "Potatoes and carrots are the base of these sides.", ["ch2_cutting_board_mastery"])
add("ch2_more_sweets", "More Delight Sweets", "moredelight:chocolate_popsicle", "hearth_harvest",
    [("have", ("moredelight:toast_with_chocolate", 1)), ("have", ("moredelight:toast_with_honey", 1)), ("have", ("moredelight:chocolate_popsicle", 1))],
    [("item", ("minecraft:cocoa_beans", 4)), ("xp", (100,))],
    "Make three sweet treats from More Delight.",
    "Toast with chocolate, toast with honey, and a chocolate popsicle.", ["ch2_more_breakfast"])
add("ch2_tropical_tastes", "Tropical Tastes", "ubesdelight:halo_halo", "hearth_harvest",
    [("have", ("ubesdelight:halo_halo", 1)), ("have", ("ubesdelight:milk_tea_ube", 1))],
    [("item", ("ubesdelight:pandesal", 4)), ("item", ("ubesdelight:cookie_ube", 4)), ("xp", (100,))],
    "Harvest Ube and cook dishes from Ube's Delight.",
    "Halo-halo and Ube milk tea are two of the dishes you can make.", ["ch2_the_cooking_pot"])
add("ch2_ube_bakery", "Ube Bakery", "ubesdelight:pandesal", "hearth_harvest",
    [("have", ("ubesdelight:pandesal", 1)), ("have", ("ubesdelight:ensaymada", 1)), ("have", ("ubesdelight:hopia_ube", 1)), ("have", ("ubesdelight:ube_cake", 1))],
    [("item", ("ubesdelight:ube", 4)), ("xp", (150,))],
    "Bake a Filipino bakery case from Ube's Delight.",
    "Pandesal, ensaymada, hopia, and ube cake are all baked in a Kalan or oven.", ["ch2_tropical_tastes"])
add("ch2_ube_feast", "Ube Feast", "ubesdelight:leche_flan", "hearth_harvest",
    [("have", ("ubesdelight:leche_flan", 1)), ("have", ("ubesdelight:lumpia", 1)), ("have", ("ubesdelight:sisig", 1)), ("have", ("ubesdelight:arroz_caldo", 1))],
    [("item", ("ubesdelight:garlic", 4)), ("xp", (150,))],
    "Cook four main dishes from Ube's Delight.",
    "Arroz Caldo, Sisig, Lumpia, and Leche Flan fill a feast table.", ["ch2_tropical_tastes"])
add("ch2_ube_pantry", "Ube Pantry", "ubesdelight:ube_crate", "hearth_harvest",
    [("have", ("ubesdelight:ube", 1)), ("have", ("ubesdelight:ube_crate", 1)), ("have", ("ubesdelight:baking_mat_bamboo", 1)), ("have", ("ubesdelight:rolling_pin_wood", 1))],
    [("item", ("ubesdelight:halo_halo", 2)), ("xp", (100,))],
    "Set up an Ube's Delight pantry with a crate, baking mat, and rolling pin.",
    "Ube grows from wild Ube or Ube seeds. Crates store the harvest.", ["ch2_tropical_tastes"])
add("ch2_rustic_pantry", "Rustic Pantry", "cratedelight:apple_crate", "hearth_harvest",
    [("have", ("cratedelight:apple_crate", 1)), ("have", ("storagedelight:acacia_drawer", 1)), ("check", ())],
    [("item", ("minecraft:golden_apple", 2)), ("xp", (150,))],
    "Craft storage crates and cook 3 different meals from Rustic Delight or More Delight.",
    "The crate and the drawer are the first objectives. Then cook 3 distinct meals and press Mark Done.", ["ch2_cutting_board_mastery"])
add("ch2_rustic_bell_peppers", "Bell Pepper Harvest", "rusticdelight:bell_pepper_red", "hearth_harvest",
    [("have", ("rusticdelight:bell_pepper_red", 1)), ("have", ("rusticdelight:bell_pepper_green", 1)), ("have", ("rusticdelight:bell_pepper_soup", 1)), ("have", ("rusticdelight:bell_pepper_medley", 1))],
    [("item", ("rusticdelight:bell_pepper_seeds", 4)), ("xp", (120,))],
    "Grow bell peppers and cook them from Rustic Delight.",
    "Bell peppers come in many colors. Roast them or make soup.", ["ch2_rustic_pantry"])
add("ch2_rustic_coffee", "Rustic Coffee House", "rusticdelight:coffee", "hearth_harvest",
    [("have", ("rusticdelight:coffee", 1)), ("have", ("rusticdelight:coffee_beans", 1)), ("have", ("rusticdelight:coffee_pancakes", 1)), ("have", ("rusticdelight:coffee_cheesecake", 1))],
    [("item", ("rusticdelight:cooking_oil", 2)), ("xp", (150,))],
    "Brew coffee and bake coffee desserts from Rustic Delight.",
    "Harvest coffee beans, roast them, and brew a cup.", ["ch2_rustic_pantry"])
add("ch2_rustic_fried_favorites", "Rustic Fried Favorites", "rusticdelight:fried_chicken", "hearth_harvest",
    [("have", ("rusticdelight:fried_chicken", 1)), ("have", ("rusticdelight:fried_fish", 1)), ("have", ("rusticdelight:fried_dumplings", 1)), ("have", ("rusticdelight:calamari_roll", 1))],
    [("item", ("rusticdelight:cooking_oil", 2)), ("xp", (150,))],
    "Fry four favorites from Rustic Delight.",
    "Cooking oil and a skillet or fryer do the work.", ["ch2_rustic_pantry"])
add("ch2_rustic_sweets", "Rustic Sweets", "rusticdelight:cherry_blossom_pancakes", "hearth_harvest",
    [("have", ("rusticdelight:cherry_blossom_pancakes", 1)), ("have", ("rusticdelight:fruit_beignet", 1)), ("have", ("rusticdelight:honey_pancake", 1)), ("have", ("rusticdelight:coffee_cookie", 1))],
    [("item", ("minecraft:honey_bottle", 4)), ("xp", (120,))],
    "Make four sweet bakes from Rustic Delight.",
    "Pancakes, beignets, and cookies go well with coffee.", ["ch2_rustic_coffee"])
add("ch2_rustic_breakfast", "Rustic Breakfast", "rusticdelight:baked_potato_slices", "hearth_harvest",
    [("have", ("rusticdelight:baked_potato_slices", 1)), ("have", ("rusticdelight:potato_salad", 1)), ("have", ("rusticdelight:pumpkin_pancake", 1)), ("have", ("rusticdelight:chocolate_pancake", 1))],
    [("item", ("minecraft:potato", 8)), ("xp", (120,))],
    "Cook four breakfast plates from Rustic Delight.",
    "Potato slices, potato salad, and pancakes start the day.", ["ch2_rustic_pantry"])
add("ch2_storage_drawers", "Drawer Organization", "storagedelight:acacia_drawer", "hearth_harvest",
    [("have", ("storagedelight:acacia_drawer", 1)), ("have", ("storagedelight:small_acacia_drawers", 1)), ("have", ("storagedelight:acacia_single_door_cabinet", 1))],
    [("item", ("minecraft:oak_planks", 16)), ("xp", (100,))],
    "Set up Storage Delight drawers and cabinets.",
    "Drawers hold one item type in bulk. Cabinets hide the clutter.", ["ch2_cutting_board_mastery"])
add("ch2_storage_kitchen", "Glass Cabinet Kitchen", "storagedelight:glass_oak_cabinet", "hearth_harvest",
    [("have", ("storagedelight:glass_oak_cabinet", 1)), ("have", ("storagedelight:acacia_cabinet_with_glass_doors", 1)), ("have", ("storagedelight:acacia_drawer_with_books", 1)), ("have", ("storagedelight:acacia_bookshelf_with_door", 1))],
    [("item", ("minecraft:glass", 8)), ("xp", (120,))],
    "Build a display kitchen with glass cabinets and bookshelf storage.",
    "Storage Delight adds glass-front cabinets in many wood types.", ["ch2_storage_drawers"])
add("ch2_crate_delight", "Crate Delight", "cratedelight:apple_crate", "hearth_harvest",
    [("have", ("cratedelight:apple_crate", 1)), ("have", ("cratedelight:bread_bag", 1)), ("have", ("cratedelight:egg_crate", 1)), ("have", ("cratedelight:sugar_bag", 1))],
    [("item", ("minecraft:apple", 8)), ("xp", (100,))],
    "Craft four storage containers from Crate Delight.",
    "Crates and bags hold farm goods and kitchen staples.", ["ch2_cutting_board_mastery"])
add("ch2_crate_market", "Crate Market", "cratedelight:golden_apple_crate", "hearth_harvest",
    [("have", ("cratedelight:golden_apple_crate", 1)), ("have", ("cratedelight:salmon_crate", 1)), ("have", ("cratedelight:pufferfish_crate", 1)), ("have", ("cratedelight:gunpowder_bag", 1))],
    [("item", ("minecraft:emerald", 8)), ("xp", (150,))],
    "Stock a market stall with Crate Delight goods.",
    "Golden apples, fish, and gunpowder all get their own crate or bag.", ["ch2_crate_delight"])
add("ch2_feast_on_the_table", "Feast on the Table", "placeable_food:big_hamburger", "hearth_harvest",
    [("have", ("placeable_food:big_hamburger", 1)), ("have", ("placeable_food:bread", 1))],
    [("item", ("minecraft:lantern", 8)), ("xp", (150,))],
    "Place a feast or 3D food item down inside a tavern or your base.",
    "3D Placeable Food turns meals into placeable decoration. Put one on a table.", ["ch2_cutting_board_mastery"])
add("ch2_placeable_table", "Set the Table", "placeable_food:placeable_mutton_roast", "hearth_harvest",
    [("have", ("placeable_food:placeable_mutton_roast", 1)), ("have", ("placeable_food:apple_basket", 1)), ("have", ("placeable_food:cupcakes", 1)), ("have", ("placeable_food:veggie_burger", 1))],
    [("item", ("minecraft:lantern", 4)), ("xp", (150,))],
    "Decorate a table with four 3D Placeable Food items.",
    "Roast, fruit basket, cupcakes, and a veggie burger make a full spread.", ["ch2_feast_on_the_table"])
add("ch2_supply_the_guild", "Supply the Guild", "minecraft:emerald", "hearth_harvest",
    [("check", ())],
    [("item", ("minecraft:emerald", 12)), ("xp", (200,))],
    "Deliver cooked meals to a Quest Board community job.",
    "Post or take a Community job for cooked food at any Quest Board. Repeat this job as often as you like.", ["ch2_feast_on_the_table"])
add("ch2_tavern_night", "Tavern Night", "minecraft:emerald", "hearth_harvest",
    [("check", ())],
    [("item", ("minecraft:emerald", 8)), ("xp", (200,))],
    "Host a tavern night: place 3D food and cooked meals for other players.",
    "Set the table, light the lanterns, and invite the SMP. Press Mark Done after the feast.", ["ch2_placeable_table", "ch2_supply_the_guild"])

# ---------------------------------------------------------------- Chapter 3
add("ch3_saddle_up", "Saddle Up", "minecraft:saddle", "sky_saddle_motion",
    [("check", ())],
    [("item", ("minecraft:golden_carrot", 8)), ("xp", (100,))],
    "Tame a horse and inspect its stats (Icy's Better Horses).",
    "Tame a horse, then check its breed, speed, and jump with the mod's info key or item.", ["ch2_the_cooking_pot"])
add("ch3_horse_gear", "Horse Gear", "icys-better-horses:upgraded_saddle", "sky_saddle_motion",
    [("have", ("icys-better-horses:upgraded_saddle", 1)), ("have", ("icys-better-horses:saddle_rack", 1)), ("have", ("icys-better-horses:stable_handbook", 1)), ("have", ("icys-better-horses:horse_medkit_gear", 1))],
    [("item", ("minecraft:leather", 6)), ("xp", (150,))],
    "Craft Icy's Better Horses tack: an Upgraded Saddle, Saddle Rack, Stable Handbook, and Horse Medkit Gear.",
    "Better horses have breeds and stats. Gear them up before long rides.", ["ch3_saddle_up"])
add("ch3_cowboy_kit", "Cowboy Kit", "icys-better-horses:cowboy_hat", "sky_saddle_motion",
    [("have", ("icys-better-horses:cowboy_hat", 1)), ("have", ("icys-better-horses:chaps", 1)), ("have", ("icys-better-horses:cowboy_boots", 1)), ("have", ("icys-better-horses:poncho", 1))],
    [("item", ("minecraft:leather", 8)), ("xp", (120,))],
    "Craft the full cowboy outfit from Icy's Better Horses.",
    "Hat, chaps, boots, and poncho are all leatherwork.", ["ch3_saddle_up"])
add("ch3_horse_cart", "Horse Cart", "icys-better-horses:horse_cart_gear", "sky_saddle_motion",
    [("have", ("icys-better-horses:horse_cart_gear", 1)), ("have", ("icys-better-horses:horse_hooves_gear", 1)), ("have", ("icys-better-horses:horse_stabilizer_gear", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Craft a Horse Cart Gear, Hooves Gear, and Stabilizer Gear.",
    "These gears let your horse carry cargo and stay steady on rough ground.", ["ch3_horse_gear"])
add("ch3_horse_bond", "Horse Bond", "icys-better-horses:stable_handbook", "sky_saddle_motion",
    [("check", ())],
    [("item", ("minecraft:golden_carrot", 8)), ("xp", (120,))],
    "Ride or breed a horse from Icy's Better Horses.",
    "Ride a tamed horse across a biome, or breed two horses and press Mark Done.", ["ch3_saddle_up"])
add("ch3_wings_of_timber", "Wings of Timber", "immersive_aircraft:airship", "sky_saddle_motion",
    [("have", ("immersive_aircraft:airship", 1))],
    [("item", ("minecraft:coal", 32)), ("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Build your first Airship from Immersive Aircraft.",
    "Craft the Airship and take off. Bring coal or another fuel.", ["ch3_saddle_up"])
add("ch3_biplane", "Biplane", "immersive_aircraft:biplane", "sky_saddle_motion",
    [("have", ("immersive_aircraft:biplane", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Build a Biplane from Immersive Aircraft.",
    "The Biplane is fast and nimble. Craft one and take it for a spin.", ["ch3_wings_of_timber"])
add("ch3_gyrodyne", "Gyrodyne", "immersive_aircraft:gyrodyne", "sky_saddle_motion",
    [("have", ("immersive_aircraft:gyrodyne", 1)), ("have", ("immersive_aircraft:quadrocopter", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (200,))],
    "Craft a Gyrodyne and a Quadrocopter.",
    "These two aircraft handle vertical takeoff well.", ["ch3_biplane"])
add("ch3_aircraft_parts", "Aircraft Parts", "immersive_aircraft:engine", "sky_saddle_motion",
    [("have", ("immersive_aircraft:engine", 1)), ("have", ("immersive_aircraft:propeller", 1)), ("have", ("immersive_aircraft:hull", 1)), ("have", ("immersive_aircraft:sail", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (120,))],
    "Craft the core parts for Immersive Aircraft: Engine, Propeller, Hull, and Sail.",
    "Aircraft are built in the Engineer's Crafting Table from parts.", ["ch3_saddle_up"])
add("ch3_air_combat", "Air Combat", "immersive_aircraft:rotary_cannon", "sky_saddle_motion",
    [("have", ("immersive_aircraft:rotary_cannon", 1)), ("have", ("immersive_aircraft:heavy_crossbow", 1)), ("have", ("immersive_aircraft:bomb_bay", 1))],
    [("item", ("minecraft:arrow", 64)), ("xp", (200,))],
    "Mount weapons on an aircraft: Rotary Cannon, Heavy Crossbow, and Bomb Bay.",
    "Fit these to your airship or biplane before a raid.", ["ch3_biplane"])
add("ch3_ace_pilot", "Ace Pilot", "minecraft:elytra", "sky_saddle_motion",
    [("have", ("minecraft:elytra", 1)), ("check", ())],
    [("item", ("minecraft:firework_rocket", 32)), ("xp", (250,))],
    "Equip an Elytra and complete an aerial flight challenge with Do a Barrel Roll enabled.",
    "Take off with a firework, then roll, pitch, and land. Press Mark Done after your flight.", ["ch3_wings_of_timber"])
add("ch3_do_a_barrel_roll", "Do a Barrel Roll", "minecraft:firework_rocket", "sky_saddle_motion",
    [("check", ())],
    [("item", ("minecraft:firework_rocket", 16)), ("xp", (150,))],
    "Perform a roll and a pitch move with Do a Barrel Roll.",
    "While gliding, use the roll and pitch keys from Do a Barrel Roll. Press Mark Done after both moves.", ["ch3_ace_pilot"])
add("ch3_waystone_tour", "Waystone Tour", "waystones:warp_stone", "sky_saddle_motion",
    [("have", ("waystones:warp_stone", 1)), ("have", ("waystones:bound_scroll", 1)), ("have", ("waystones:portstone", 1))],
    [("item", ("waystones:warp_stone", 1)), ("xp", (150,))],
    "Upgrade your Waystone network with a Warp Stone, Bound Scroll, and Portstone.",
    "Warp Stones link waystones. Bound Scrolls return you to the last one you used.", ["ch1_waystone_network"])
add("ch3_waystone_hop", "Waystone Hop", "waystones:portstone", "sky_saddle_motion",
    [("check", ())],
    [("item", ("waystones:diamond_portstone", 1)), ("xp", (150,))],
    "Teleport between two waystones or with a Portstone.",
    "Activate two waystones in different places and travel between them. Press Mark Done after a jump.", ["ch3_waystone_tour"])
add("ch3_sky_high", "Sky High", "immersive_aircraft:airship", "sky_saddle_motion",
    [("check", ())],
    [("item", ("minecraft:firework_rocket", 8)), ("xp", (150,))],
    "Fly above the clouds in an aircraft or with an Elytra.",
    "Climb high with your Airship or Elytra and press Mark Done.", ["ch3_wings_of_timber"])

# ---------------------------------------------------------------- Chapter 4
add("ch4_feel_the_impact", "Feel the Impact", "minecraft:iron_sword", "steel_silent_forging",
    [("kill", ("minecraft:zombie", 3)), ("check", ())],
    [("item", ("minecraft:cooked_beef", 8)), ("xp", (100,))],
    "Test Punchy! combat combos and Punchy! Moves on hostile mobs.",
    "Hit mobs with Punchy! attacks, then try a Punchy! Moves ability (check Controls for its keys).", ["ch1_iron_tools"])
add("ch4_punchy_combos", "Punchy Combos", "minecraft:iron_sword", "steel_silent_forging",
    [("kill", ("minecraft:zombie", 5)), ("kill", ("minecraft:skeleton", 3))],
    [("item", ("minecraft:cooked_beef", 8)), ("xp", (150,))],
    "Land a full Punchy! combo chain on zombies and skeletons.",
    "Punchy! rewards timed light and heavy hits. Check the combo counter in combat.", ["ch4_feel_the_impact"])
add("ch4_punchy_moves", "Punchy! Moves", "minecraft:iron_sword", "steel_silent_forging",
    [("check", ())],
    [("item", ("minecraft:cooked_beef", 4)), ("xp", (150,))],
    "Use a Punchy! Moves ability in combat.",
    "Punchy! Moves adds special attacks with their own keybinds. Press Mark Done after one.", ["ch4_feel_the_impact"])
add("ch4_first_duel", "First Duel", "minecraft:skeleton_skull", "steel_silent_forging",
    [("kill", ("minecraft:skeleton", 5))],
    [("item", ("minecraft:arrow", 32)), ("xp", (120,))],
    "Defeat five skeletons in melee with Better Combat.",
    "Better Combat changes attack timing and reach. Keep your shield up.", ["ch4_feel_the_impact"])
add("ch4_better_than_vanilla", "Better Than Vanilla", "medievalweapons:iron_long_sword", "steel_silent_forging",
    [("have", ("medievalweapons:iron_long_sword", 1)), ("have", ("medievalweapons:iron_big_axe", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Craft a weapon from MedievalWeapons and a heavy battle axe.",
    "MedievalWeapons needs level 20 in Melee. Axes Are Weapons lets axes work with Better Combat.", ["ch4_feel_the_impact"])
add("ch4_medieval_arsenal", "Medieval Arsenal", "medievalweapons:iron_mace", "steel_silent_forging",
    [("have", ("medievalweapons:iron_dagger", 1)), ("have", ("medievalweapons:iron_mace", 1)), ("have", ("medievalweapons:iron_rapier", 1)), ("have", ("medievalweapons:iron_lance", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (200,))],
    "Craft four MedievalWeapons: Dagger, Mace, Rapier, and Lance.",
    "Each MedievalWeapons style has its own reach and speed.", ["ch4_better_than_vanilla"])
add("ch4_medieval_bows", "Medieval Bows", "medievalweapons:long_bow", "steel_silent_forging",
    [("have", ("medievalweapons:long_bow", 1)), ("have", ("medievalweapons:recurve_bow", 1))],
    [("item", ("minecraft:arrow", 64)), ("xp", (150,))],
    "Craft the Long Bow and Recurve Bow from MedievalWeapons.",
    "Both bows need Archery level 20.", ["ch4_better_than_vanilla"])
add("ch4_medieval_staves", "Medieval Staves", "medievalweapons:diamond_healing_staff", "steel_silent_forging",
    [("have", ("medievalweapons:iron_healing_staff", 1)), ("have", ("medievalweapons:diamond_healing_staff", 1))],
    [("item", ("minecraft:gold_ingot", 4)), ("xp", (200,))],
    "Craft an Iron Healing Staff and a Diamond Healing Staff.",
    "Healing staves need Magic in the 20 to 30 band.", ["ch4_better_than_vanilla"])
add("ch4_knight_of_the_realm", "Knight of the Realm", "magistuarmory:knight_chestplate", "steel_silent_forging",
    [("have", ("magistuarmory:knight_chestplate", 1)), ("have", ("magistuarmory:steel_heatershield", 1))],
    [("item", ("minecraft:iron_ingot", 16)), ("xp", (200,))],
    "Forge a piece of Epic Knights armor or a shield.",
    "Epic Knights armor and shields need level 20 to 40 in Defense. Check the LevelZ skill screen (K).", ["ch4_better_than_vanilla"])
add("ch4_squire_armor", "Knight Armor", "magistuarmory:knight_chestplate", "steel_silent_forging",
    [("have", ("magistuarmory:knight_chestplate", 1)), ("have", ("magistuarmory:knight_leggings", 1)), ("have", ("magistuarmory:knight_boots", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Complete the Epic Knights Knight set with chestplate, leggings, and boots.",
    "Epic Knights pieces use steel and iron plates.", ["ch4_knight_of_the_realm"])
add("ch4_heavy_blades", "Heavy Blades", "magistuarmory:iron_claymore", "steel_silent_forging",
    [("have", ("magistuarmory:iron_claymore", 1)), ("have", ("magistuarmory:iron_zweihander", 1)), ("have", ("magistuarmory:iron_flamebladedsword", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (200,))],
    "Forge three heavy Epic Knights blades: Claymore, Zweihander, and Flamberge.",
    "Heavy blades hit hard and slow. Pair them with a shield.", ["ch4_knight_of_the_realm"])
add("ch4_polearms", "Polearms", "magistuarmory:iron_concavehalberd", "steel_silent_forging",
    [("have", ("magistuarmory:iron_guisarme", 1)), ("have", ("magistuarmory:iron_pike", 1)), ("have", ("magistuarmory:iron_concavehalberd", 1)), ("have", ("magistuarmory:iron_ahlspiess", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (200,))],
    "Forge four Epic Knights polearms.",
    "Halberds, pikes, and ahlspiesses give you extra reach.", ["ch4_knight_of_the_realm"])
add("ch4_shields", "Shield Wall", "magistuarmory:iron_heatershield", "steel_silent_forging",
    [("have", ("magistuarmory:iron_buckler", 1)), ("have", ("magistuarmory:iron_rondache", 1)), ("have", ("magistuarmory:iron_tartsche", 1)), ("have", ("magistuarmory:iron_pavese", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (200,))],
    "Forge four Epic Knights shields: Buckler, Rondache, Tartsche, and Pavese.",
    "Different shields trade mobility for protection.", ["ch4_knight_of_the_realm"])
add("ch4_axes_are_weapons", "Axes Are Weapons", "minecraft:iron_axe", "steel_silent_forging",
    [("have", ("minecraft:iron_axe", 1)), ("have", ("minecraft:diamond_axe", 1)), ("check", ())],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (150,))],
    "Use an axe in Better Combat and win a fight with it.",
    "Axes Are Weapons makes axes work with Better Combat swings. Press Mark Done after an axe kill.", ["ch4_feel_the_impact"])
add("ch4_easy_maintenance", "Easy Maintenance", "minecraft:anvil", "steel_silent_forging",
    [("have", ("minecraft:anvil", 1)), ("check", ())],
    [("item", ("minecraft:experience_bottle", 8)), ("xp", (150,))],
    "Repair or combine enchanted gear on an anvil with Easy Anvils.",
    "Easy Anvils removes the too-expensive limit and keeps enchantments. Repair one item, then press Mark Done.", ["ch4_knight_of_the_realm"])
add("ch4_grindstone", "Grindstone Tuning", "minecraft:grindstone", "steel_silent_forging",
    [("have", ("minecraft:grindstone", 1)), ("check", ())],
    [("item", ("minecraft:experience_bottle", 4)), ("xp", (120,))],
    "Rework an enchanted weapon on a grindstone.",
    "Place a grindstone and use it to remove or repair enchantments. Press Mark Done.", ["ch4_feel_the_impact"])
add("ch4_smithing_table", "Smithing Table", "minecraft:smithing_table", "steel_silent_forging",
    [("have", ("minecraft:smithing_table", 1)), ("check", ())],
    [("item", ("minecraft:iron_ingot", 4)), ("xp", (120,))],
    "Apply a smithing template or upgrade a piece of gear.",
    "Use the smithing table with a template, base item, and addition. Press Mark Done after one upgrade.", ["ch4_knight_of_the_realm"])

# ---------------------------------------------------------------- Chapter 5
add("ch5_awakening_the_craft", "Awakening the Craft", "runes:crafting_altar", "runes_relics_spellcraft",
    [("have", ("runes:crafting_altar", 1)), ("have", ("runes:arcane_stone", 1))],
    [("item", ("minecraft:lapis_lazuli", 16)), ("xp", (150,))],
    "Craft a Rune Crafting Altar and etch your first Rune.",
    "Runes needs Magic 10 for the altar and arcane stone, and Magic 25 for elemental rune stones.", ["ch4_feel_the_impact"])
add("ch5_first_rune", "First Rune", "runes:fire_stone", "runes_relics_spellcraft",
    [("have", ("runes:fire_stone", 1)), ("check", ())],
    [("item", ("runes:small_rune_pouch", 1)), ("xp", (150,))],
    "Etch and use your first elemental Rune.",
    "Rune stones need Magic 25. Right-click with the stone to use its spell, then press Mark Done.", ["ch5_awakening_the_craft"])
add("ch5_rune_pouch", "Rune Pouches", "runes:small_rune_pouch", "runes_relics_spellcraft",
    [("have", ("runes:small_rune_pouch", 1)), ("have", ("runes:medium_rune_pouch", 1)), ("have", ("runes:large_rune_pouch", 1))],
    [("item", ("minecraft:lapis_lazuli", 8)), ("xp", (120,))],
    "Craft all three Rune Pouches.",
    "Pouches carry more rune stones in one slot.", ["ch5_first_rune"])
add("ch5_elemental_runes", "Elemental Runes", "runes:frost_stone", "runes_relics_spellcraft",
    [("have", ("runes:fire_stone", 1)), ("have", ("runes:frost_stone", 1)), ("have", ("runes:lightning_stone", 1)), ("have", ("runes:healing_stone", 1))],
    [("item", ("minecraft:lapis_lazuli", 16)), ("xp", (200,))],
    "Etch four elemental rune stones: Fire, Frost, Lightning, and Healing.",
    "Each stone needs Magic 25 and its own recipe at the Rune Crafting Altar.", ["ch5_awakening_the_craft"])
add("ch5_soul_and_light", "Soul and Light", "runes:soul_stone", "runes_relics_spellcraft",
    [("have", ("runes:soul_stone", 1)), ("have", ("runes:healing_stone", 1))],
    [("item", ("minecraft:soul_lantern", 4)), ("xp", (150,))],
    "Craft a Soul Stone and a Healing Stone.",
    "Soul Stones draw on souls. Healing Stones mend you and your party.", ["ch5_elemental_runes"])
add("ch5_path_of_the_wizard", "Path of the Wizard", "wizards:staff_fire", "runes_relics_spellcraft",
    [("have", ("wizards:staff_fire", 1)), ("have", ("wizards:spell_book_arcane", 1))],
    [("item", ("minecraft:lapis_lazuli", 8)), ("xp", (200,))],
    "Craft a Wizard staff and spell book, then cast 10 spells.",
    "Spell gear needs Magic 25 (Magic 30 to 40 for ruby, aether, and netherite gear).", ["ch5_awakening_the_craft"])
add("ch5_wizard_robes", "Wizard Robes", "wizards:fire_robe_chest", "runes_relics_spellcraft",
    [("have", ("wizards:fire_robe_head", 1)), ("have", ("wizards:fire_robe_chest", 1)), ("have", ("wizards:fire_robe_legs", 1)), ("have", ("wizards:fire_robe_feet", 1))],
    [("item", ("minecraft:lapis_lazuli", 8)), ("xp", (180,))],
    "Craft a full set of Fire Wizard Robes.",
    "Robes use Defense in the 20 to 30 band.", ["ch5_path_of_the_wizard"])
add("ch5_wizard_arsenal", "Wizard Arsenal", "wizards:staff_arcane", "runes_relics_spellcraft",
    [("have", ("wizards:staff_frost", 1)), ("have", ("wizards:staff_arcane", 1)), ("have", ("wizards:wand_fire", 1))],
    [("item", ("minecraft:lapis_lazuli", 8)), ("xp", (200,))],
    "Craft a Frost Staff, an Arcane Staff, and a Fire Wand.",
    "Wizards add three schools: Fire, Frost, and Arcane.", ["ch5_path_of_the_wizard"])
add("ch5_cast_ten_spells", "Cast Ten Spells", "wizards:spell_book_fire", "runes_relics_spellcraft",
    [("have", ("wizards:spell_book_fire", 1)), ("check", ())],
    [("item", ("minecraft:lapis_lazuli", 8)), ("xp", (200,))],
    "Cast 10 spells with Wizards, Paladins & Priests, Archers, or Rogues & Warriors gear.",
    "Pick a spell book and staff, then cast in combat or at the training dummy. Press Mark Done after 10 casts.", ["ch5_path_of_the_wizard"])
add("ch5_oath_of_the_light", "Oath of the Light", "paladins:holy_staff", "runes_relics_spellcraft",
    [("have", ("paladins:holy_staff", 1)), ("have", ("paladins:spell_book_paladin", 1))],
    [("item", ("minecraft:gold_ingot", 8)), ("xp", (200,))],
    "Craft a Paladin staff and spell book.",
    "Paladins & Priests gear needs level 25 to 40 in the matching skill.", ["ch5_awakening_the_craft"])
add("ch5_paladin_armor", "Paladin Armor", "paladins:paladin_armor_chest", "runes_relics_spellcraft",
    [("have", ("paladins:paladin_armor_head", 1)), ("have", ("paladins:paladin_armor_chest", 1)), ("have", ("paladins:paladin_armor_legs", 1)), ("have", ("paladins:paladin_armor_feet", 1))],
    [("item", ("minecraft:gold_ingot", 8)), ("xp", (200,))],
    "Forge a full Paladin Armor set.",
    "Paladin armor needs Defense level 25.", ["ch5_oath_of_the_light"])
add("ch5_priest_robes", "Priest Robes", "paladins:priest_robe_chest", "runes_relics_spellcraft",
    [("have", ("paladins:priest_robe_head", 1)), ("have", ("paladins:priest_robe_chest", 1)), ("have", ("paladins:priest_robe_legs", 1)), ("have", ("paladins:priest_robe_feet", 1))],
    [("item", ("minecraft:gold_ingot", 4)), ("xp", (200,))],
    "Craft a full set of Priest Robes.",
    "Priests heal and support. Robes need Defense level 25.", ["ch5_oath_of_the_light"])
add("ch5_keen_eye", "Keen Eye", "archers:heavy_crossbow", "runes_relics_spellcraft",
    [("have", ("archers:composite_longbow", 1)), ("have", ("archers:heavy_crossbow", 1))],
    [("item", ("minecraft:arrow", 64)), ("item", ("minecraft:feather", 16)), ("xp", (200,))],
    "Craft an Archer bow or crossbow and clear a skeleton camp.",
    "Archers gear needs Archery 25 (netherite, ruby, aether, aeternium: 30 to 40).", ["ch5_awakening_the_craft"])
add("ch5_archer_armor", "Archer Armor", "archers:archer_armor_chest", "runes_relics_spellcraft",
    [("have", ("archers:archer_armor_head", 1)), ("have", ("archers:archer_armor_chest", 1)), ("have", ("archers:archer_armor_legs", 1)), ("have", ("archers:archer_armor_feet", 1))],
    [("item", ("minecraft:leather", 8)), ("xp", (180,))],
    "Craft a full set of Archer Armor.",
    "Archer armor needs Defense level 25.", ["ch5_keen_eye"])
add("ch5_quiver", "Quiver", "archers:medium_quiver", "runes_relics_spellcraft",
    [("have", ("archers:small_quiver", 1)), ("have", ("archers:medium_quiver", 1)), ("have", ("archers:large_quiver", 1))],
    [("item", ("minecraft:arrow", 64)), ("xp", (180,))],
    "Craft all three Archer quivers.",
    "Quivers store arrows and work with Trinkets slots.", ["ch5_keen_eye"])
add("ch5_shadow_step", "Shadow Step", "rogues:iron_dagger", "runes_relics_spellcraft",
    [("have", ("rogues:iron_dagger", 1)), ("have", ("rogues:assassin_armor_chest", 1))],
    [("item", ("minecraft:golden_apple", 2)), ("xp", (200,))],
    "Craft daggers or warrior gear and win a close-quarters duel.",
    "Rogues & Warriors gear needs Melee 25 (higher tiers: 30 to 40).", ["ch5_awakening_the_craft"])
add("ch5_rogue_kit", "Rogue Kit", "rogues:iron_sickle", "runes_relics_spellcraft",
    [("have", ("rogues:iron_sickle", 1)), ("have", ("rogues:iron_glaive", 1)), ("have", ("rogues:rogue_armor_head", 1)), ("have", ("rogues:rogue_armor_feet", 1))],
    [("item", ("minecraft:feather", 16)), ("xp", (200,))],
    "Craft Rogue weapons and armor: Sickle, Glaive, Hood, and Boots.",
    "Rogues use fast strikes. Bring a dagger to finish the job.", ["ch5_shadow_step"])
add("ch5_warrior_kit", "Warrior Kit", "rogues:warrior_armor_chest", "runes_relics_spellcraft",
    [("have", ("rogues:warrior_armor_chest", 1)), ("have", ("rogues:iron_double_axe", 1)), ("have", ("rogues:spell_book_warrior", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (200,))],
    "Build a Warrior loadout: armor, double axe, and Warrior spell book.",
    "Warriors use Melee and Defense in the 25 to 40 band.", ["ch5_shadow_step"])
add("ch5_jewelers_touch", "Jeweler's Touch", "jewelry:citrine_ring", "runes_relics_spellcraft",
    [("have", ("jewelry:citrine_ring", 1)), ("have", ("jewelry:citrine_necklace", 1))],
    [("item", ("jewelry:citrine", 2)), ("item", ("jewelry:jade", 2)), ("xp", (200,))],
    "Craft and equip a magical ring or necklace in a Trinkets slot.",
    "Jewelry needs Magic 25 (unique and netherite jewelry: 35).", ["ch5_awakening_the_craft"])
add("ch5_jeweler_kit", "Jeweler's Kit", "jewelry:jewelers_kit", "runes_relics_spellcraft",
    [("have", ("jewelry:jewelers_kit", 1)), ("have", ("jewelry:gem_cut_ruby", 1)), ("have", ("jewelry:ruby_ring", 1)), ("have", ("jewelry:sapphire_necklace", 1))],
    [("item", ("jewelry:citrine", 2)), ("xp", (220,))],
    "Set up a Jeweler's Kit and craft gem jewelry.",
    "Cut gems at the Jeweler's Kit, then set them into rings and necklaces.", ["ch5_jewelers_touch"])
add("ch5_enchant_gear", "Enchant the Gear", "minecraft:enchanting_table", "runes_relics_spellcraft",
    [("have", ("minecraft:enchanting_table", 1)), ("have", ("minecraft:lapis_lazuli", 16)), ("check", ())],
    [("item", ("minecraft:experience_bottle", 6)), ("xp", (180,))],
    "Enchant a piece of combat or spell gear at level 30.",
    "Build a 15-bookshelf enchanting room and press Mark Done after one level-30 enchant.", ["ch5_awakening_the_craft"])
add("ch5_spellcaster_workbenches", "Spellcaster Workbenches", "archers:archers_workbench", "runes_relics_spellcraft",
    [("have", ("archers:archers_workbench", 1)), ("have", ("rogues:arms_workbench", 1)), ("have", ("paladins:monk_workbench", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (180,))],
    "Craft the Archer, Rogue, and Paladin workbenches.",
    "Each workbench unlocks that class's weapons and armor recipes.", ["ch5_awakening_the_craft"])

# ---------------------------------------------------------------- Chapter 6
add("ch6_cartographers_tour", "Cartographer's Tour", "naturescompass:naturescompass", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:spyglass", 1)), ("xp", (150,))],
    "Discover 5 distinct Biomes O' Plenty biomes using Nature's Compass.",
    "Biomes O' Plenty is the only biome mod in this pack. Use Nature's Compass to find each biome.", ["ch1_wayfarers_instinct"])
add("ch6_ten_biomes", "Ten Biomes", "biomesoplenty:redwood_sapling", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:spyglass", 1)), ("xp", (250,))],
    "Discover 10 distinct Biomes O' Plenty biomes.",
    "Keep track in your journal. Each biome has its own trees, flowers, and terrain.", ["ch6_cartographers_tour"])
add("ch6_twenty_biomes", "Twenty Biomes", "biomesoplenty:jacaranda_sapling", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:spyglass", 1)), ("xp", (400,))],
    "Discover 20 distinct Biomes O' Plenty biomes.",
    "The Overworld has many Biomes O' Plenty regions. Use Nature's Compass and Waystones to reach them.", ["ch6_ten_biomes"])
add("ch6_bop_trees", "Biomes O' Plenty Trees", "biomesoplenty:redwood_sapling", "delving_world_discovery",
    [("have", ("biomesoplenty:redwood_sapling", 1)), ("have", ("biomesoplenty:jacaranda_sapling", 1)), ("have", ("biomesoplenty:palm_sapling", 1)), ("have", ("biomesoplenty:pine_sapling", 1))],
    [("item", ("minecraft:bone_meal", 16)), ("xp", (150,))],
    "Collect saplings from four Biomes O' Plenty trees.",
    "Redwood, Jacaranda, Palm, and Pine grow in different Biomes O' Plenty biomes.", ["ch6_cartographers_tour"])
add("ch6_bop_wood", "Biomes O' Plenty Wood", "biomesoplenty:jacaranda_log", "delving_world_discovery",
    [("have", ("biomesoplenty:jacaranda_log", 1)), ("have", ("biomesoplenty:palm_log", 1)), ("have", ("biomesoplenty:redwood_log", 1)), ("have", ("biomesoplenty:mahogany_log", 1))],
    [("item", ("biomesoplenty:jacaranda_planks", 16)), ("xp", (150,))],
    "Chop logs from four Biomes O' Plenty tree types.",
    "Bring them home for building. Each wood has its own planks and furniture.", ["ch6_bop_trees"])
add("ch6_bop_planks", "Biomes O' Plenty Planks", "biomesoplenty:jacaranda_planks", "delving_world_discovery",
    [("have", ("biomesoplenty:jacaranda_planks", 1)), ("have", ("biomesoplenty:palm_planks", 1)), ("have", ("biomesoplenty:redwood_planks", 1)), ("have", ("biomesoplenty:mahogany_planks", 1))],
    [("item", ("minecraft:stick", 16)), ("xp", (120,))],
    "Craft planks from four Biomes O' Plenty woods.",
    "Use them for a base that matches the local biome.", ["ch6_bop_wood"])
add("ch6_ruins_of_the_past", "Ruins of the Past", "explorerscompass:explorerscompass", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:cooked_beef", 8)), ("item", ("minecraft:torch", 16)), ("xp", (150,))],
    "Locate and loot an ATi structure or a Moog's Voyager ruin.",
    "Use Explorer's Compass and search for an ATi Structures or MVS structure.", ["ch6_cartographers_tour"])
add("ch6_ati_structures", "ATi Structures", "explorerscompass:explorerscompass", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:torch", 16)), ("xp", (180,))],
    "Find and explore an ATi Structures Vanilla Edition build.",
    "ATi adds many overworld ruins and villages. Press Mark Done after you enter one.", ["ch6_ruins_of_the_past"])
add("ch6_mvs_voyage", "Moog's Voyage", "minecraft:oak_boat", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:cooked_beef", 8)), ("xp", (180,))],
    "Find a structure from MVS - Moog's Voyager Structures.",
    "MVS adds large structures across the Overworld and Nether. Press Mark Done after you find one.", ["ch6_ruins_of_the_past"])
add("ch6_tavern_crawler", "Tavern Crawler", "minecraft:emerald", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:emerald", 8)), ("xp", (150,))],
    "Clear a Dungeons and Taverns dungeon or visit a tavern.",
    "Dungeons and Taverns adds new dungeons and taverns to the overworld.", ["ch6_ruins_of_the_past"])
add("ch6_dungeons_deep", "Dungeon Delver", "minecraft:iron_sword", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:cooked_beef", 8)), ("xp", (220,))],
    "Clear 3 Dungeons and Taverns dungeons.",
    "Look for Dungeons and Taverns structures underground or near villages. Press Mark Done after three.", ["ch6_tavern_crawler"])
add("ch6_explorers_compass", "Explorer's Compass", "explorerscompass:explorerscompass", "delving_world_discovery",
    [("have", ("explorerscompass:explorerscompass", 1)), ("check", ())],
    [("item", ("minecraft:compass", 1)), ("xp", (120,))],
    "Use Explorer's Compass to locate two structures.",
    "Right-click the compass, pick a structure, and follow it. Press Mark Done after two finds.", ["ch1_wayfarers_instinct"])
add("ch6_natures_compass", "Nature's Compass", "naturescompass:naturescompass", "delving_world_discovery",
    [("have", ("naturescompass:naturescompass", 1)), ("check", ())],
    [("item", ("minecraft:apple", 8)), ("xp", (120,))],
    "Use Nature's Compass to find a Biomes O' Plenty biome.",
    "Right-click Nature's Compass and search for a Biomes O' Plenty biome. Press Mark Done after one trip.", ["ch1_wayfarers_instinct"])
add("ch6_nether_biomes", "Nether Biomes", "betternether:nether_reed_planks", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:blaze_rod", 4)), ("xp", (220,))],
    "Visit 3 Better Nether biomes.",
    "Better Nether adds many Nether biomes. Explore and press Mark Done after three.", ["ch6_cartographers_tour"])
add("ch6_nether_flora", "Nether Flora", "betternether:mushroom_fir_planks", "delving_world_discovery",
    [("have", ("betternether:nether_reed_planks", 1)), ("have", ("betternether:mushroom_fir_planks", 1)), ("have", ("betternether:anchor_tree_planks", 1)), ("have", ("betternether:nether_sakura_planks", 1))],
    [("item", ("minecraft:torch", 16)), ("xp", (200,))],
    "Craft planks from four Better Nether woods.",
    "Nether Reed, Mushroom Fir, Anchor Tree, and Nether Sakura all make planks.", ["ch6_nether_biomes"])
add("ch6_cincinnasite", "Cincinnasite", "betternether:cincinnasite_ingot", "delving_world_discovery",
    [("have", ("betternether:cincinnasite_ore", 1)), ("have", ("betternether:cincinnasite_ingot", 1)), ("have", ("betternether:cincinnasite_block", 1)), ("have", ("betternether:cincinnasite_bricks", 1))],
    [("item", ("minecraft:gold_ingot", 4)), ("xp", (200,))],
    "Mine Cincinnasite ore and craft its ingot, block, and bricks.",
    "Cincinnasite is Better Nether's main metal. It needs a diamond pickaxe.", ["ch6_nether_biomes"])
add("ch6_cave_dweller", "Cave Dweller", "minecraft:spyglass", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:torch", 32)), ("xp", (150,))],
    "Explore a deep cave or ravine.",
    "Go below Y=0 and explore a cave system. Press Mark Done when you return.", ["ch6_cartographers_tour"])
add("ch6_lush_caves", "Lush Caves", "minecraft:glow_berries", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:bone_meal", 16)), ("xp", (180,))],
    "Find a Lush Cave and a Dripstone Cave.",
    "Look for spore blossoms or pointed dripstone underground. Press Mark Done after both.", ["ch6_cave_dweller"])
add("ch6_ancient_city", "Ancient City", "minecraft:sculk", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:torch", 16)), ("xp", (300,))],
    "Find an Ancient City deep underground.",
    "Ancient Cities sit under mountain biomes. Bring wool or silence. Press Mark Done after you enter.", ["ch6_cave_dweller"])
add("ch6_woodland_mansion", "Woodland Mansion", "endrem:magical_eye", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:emerald", 8)), ("xp", (220,))],
    "Find a Woodland Mansion.",
    "Use Explorer's Compass to find a mansion. The hidden basement holds The Illusioner.", ["ch6_explorers_compass"])
add("ch6_village_visit", "Village Visit", "minecraft:emerald", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:bread", 8)), ("xp", (120,))],
    "Visit 3 villages.",
    "Trade with villagers along the way. Press Mark Done after three villages.", ["ch1_first_trade"])
add("ch6_shipwreck_treasure", "Buried Treasure", "minecraft:buried_treasure_map", "delving_world_discovery",
    [("have", ("minecraft:buried_treasure_map", 1)), ("check", ())],
    [("item", ("minecraft:heart_of_the_sea", 1)), ("xp", (180,))],
    "Find a Buried Treasure Map and dig up the chest.",
    "Shipwrecks and ocean ruins hold treasure maps. Press Mark Done after the dig.", ["ch6_cartographers_tour"])
add("ch6_wild_encounters", "Wild Encounters", "minecraft:lead", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:golden_apple", 2)), ("item", ("minecraft:lead", 2)), ("xp", (150,))],
    "Observe or befriend a mob from Naturalist or Friends&Foes.",
    "Naturalist adds animals; Friends&Foes adds new mobs. A Capture Net from Naturalist helps.", ["ch6_cartographers_tour"])
add("ch6_naturalist_safari", "Naturalist Safari", "minecraft:lead", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:lead", 4)), ("xp", (220,))],
    "Observe 5 different Naturalist animals.",
    "Naturalist adds bears, lions, elephants, capybaras, penguins, and more. Press Mark Done after five.", ["ch6_wild_encounters"])
add("ch6_friends_and_foes", "Friends & Foes", "friendsandfoes:crab_claw", "delving_world_discovery",
    [("have", ("friendsandfoes:crab_claw", 1)), ("have", ("friendsandfoes:penguin_feather", 1)), ("have", ("friendsandfoes:barnacle_tooth", 1)), ("have", ("friendsandfoes:wildfire_crown_fragment", 1))],
    [("item", ("minecraft:emerald", 4)), ("xp", (220,))],
    "Collect drops from four Friends&Foes mobs.",
    "Crabs, penguins, barnacles, and Wildfires drop these. Wildfires live in Nether fortresses.", ["ch6_wild_encounters"])
add("ch6_wild_structure", "Structure Hunter", "minecraft:spyglass", "delving_world_discovery",
    [("check", ())],
    [("item", ("minecraft:cooked_beef", 8)), ("xp", (250,))],
    "Find and open 10 different structures.",
    "Count every village, ruin, dungeon, and tower you explore. Press Mark Done at ten.", ["ch6_ruins_of_the_past", "ch6_dungeons_deep"])

# ---------------------------------------------------------------- Chapter 7
add("ch7_mutant_outbreak", "Mutant Outbreak", "mutantmonsters:chemical_x", "monster_hunts_apex_bosses",
    [("check", ())],
    [("item", ("mutantmonsters:chemical_x", 1)), ("xp", (300,))],
    "Defeat a Mutant Zombie, Mutant Skeleton, or Mutant Creeper.",
    "Mutant Monsters spawn from Chemical X. Craft some, then defeat any Mutant.", ["ch4_knight_of_the_realm"])
add("ch7_mutant_hunter", "Mutant Hunter", "mutantmonsters:chemical_x", "monster_hunts_apex_bosses",
    [("kill", ("mutantmonsters:mutant_zombie", 1)), ("kill", ("mutantmonsters:mutant_skeleton", 1))],
    [("item", ("mutantmonsters:chemical_x", 2)), ("xp", (350,))],
    "Defeat a Mutant Zombie and a Mutant Skeleton.",
    "Use Chemical X to spawn them. Mutants hit hard, so bring good armor.", ["ch7_mutant_outbreak"])
add("ch7_mutant_creeper", "Mutant Creeper", "mutantmonsters:chemical_x", "monster_hunts_apex_bosses",
    [("kill", ("mutantmonsters:mutant_creeper", 1))],
    [("item", ("mutantmonsters:chemical_x", 2)), ("xp", (350,))],
    "Defeat a Mutant Creeper.",
    "Keep your distance. A Mutant Creeper explodes in a wide area.", ["ch7_mutant_outbreak"])
add("ch7_the_illusioner", "The Illusioner", "endrem:lost_eye", "monster_hunts_apex_bosses",
    [("kill", ("illusioner:illusioner", 1))],
    [("xp", (600,))],
    "Find the hidden basement under a woodland mansion, start the boss fight, and defeat The Illusioner. He drops the Lost Eye.",
    "Go to a woodland mansion. Find the room with sculk and right-click the note block under it to start the fight. The Illusioner has 2 phases and 15 attacks. The Lost Eye is yours when he dies.", ["ch7_mutant_outbreak"])
add("ch7_lost_eye_claimed", "The Lost Eye", "endrem:lost_eye", "monster_hunts_apex_bosses",
    [("have", ("endrem:lost_eye", 1))],
    [("item", ("minecraft:experience_bottle", 8)), ("xp", (400,))],
    "Claim the Lost Eye from The Illusioner.",
    "The Lost Eye goes straight into the inventory of the player who lands the final hit on The Illusioner.", ["ch7_the_illusioner"])
add("ch7_whispers_in_the_crypt", "Whispers in the Crypt", "graveyard:bone_dagger", "monster_hunts_apex_bosses",
    [("kill", ("graveyard:reaper", 1))],
    [("item", ("minecraft:iron_ingot", 16)), ("item", ("minecraft:gold_ingot", 8)), ("xp", (300,))],
    "Clear a Graveyard structure and defeat its undead guardian.",
    "The Graveyard adds crypts, catacombs, and altars. Defeat the Reaper that guards them.", ["ch7_mutant_outbreak"])
add("ch7_graveyard_lich", "Crypt Lich", "graveyard:bone_dagger", "monster_hunts_apex_bosses",
    [("kill", ("graveyard:lich", 1))],
    [("item", ("graveyard:dark_iron_ingot", 4)), ("xp", (450,))],
    "Defeat the Lich from The Graveyard.",
    "Liches guard the deeper crypts. Bring silver or strong gear.", ["ch7_whispers_in_the_crypt"])
add("ch7_graveyard_gear", "Graveyard Gear", "graveyard:dark_iron_ingot", "monster_hunts_apex_bosses",
    [("have", ("graveyard:dark_iron_ingot", 1)), ("have", ("graveyard:corruption", 1)), ("have", ("graveyard:bone_dagger", 1))],
    [("item", ("minecraft:iron_ingot", 8)), ("xp", (250,))],
    "Collect Dark Iron, Corruption, and a Bone Dagger from The Graveyard.",
    "Loot crypts, urns, and altars. Dark Iron comes from Graveyard ore and mobs.", ["ch7_whispers_in_the_crypt"])
add("ch7_dragon_slayer", "Dragon Slayer", "iceandfire_fabric:dragonbone", "monster_hunts_apex_bosses",
    [("check", ()), ("kill", ("iceandfire_fabric:pixie", 1))],
    [("item", ("minecraft:diamond", 4)), ("xp", (500,))],
    "Find a Dragon roost, slay a Fire, Ice, or Lightning Dragon, and finish the pixie story encounter.",
    "Ice and Fire adds dragons in roosts across the world. The second objective is the pixie encounter; press Mark Done after you slay a dragon.", ["ch7_whispers_in_the_crypt"])
add("ch7_fire_dragon", "Fire Dragon", "iceandfire_fabric:dragon_skull_fire", "monster_hunts_apex_bosses",
    [("kill", ("iceandfire_fabric:fire_dragon", 1))],
    [("item", ("iceandfire_fabric:fire_dragon_blood", 1)), ("xp", (600,))],
    "Slay a Fire Dragon.",
    "Fire Dragons live in hot biomes and breathe fire. Bring fire resistance and a dragonbow.", ["ch7_dragon_slayer"])
add("ch7_ice_dragon", "Ice Dragon", "iceandfire_fabric:dragon_skull_ice", "monster_hunts_apex_bosses",
    [("kill", ("iceandfire_fabric:ice_dragon", 1))],
    [("item", ("iceandfire_fabric:ice_dragon_blood", 1)), ("xp", (600,))],
    "Slay an Ice Dragon.",
    "Ice Dragons live in frozen biomes and breathe frost. Bring warm gear.", ["ch7_dragon_slayer"])
add("ch7_lightning_dragon", "Lightning Dragon", "iceandfire_fabric:dragon_skull_lightning", "monster_hunts_apex_bosses",
    [("kill", ("iceandfire_fabric:lightning_dragon", 1))],
    [("item", ("iceandfire_fabric:lightning_dragon_blood", 1)), ("xp", (700,))],
    "Slay a Lightning Dragon.",
    "Lightning Dragons are the rarest. They hit hard and fast.", ["ch7_dragon_slayer"])
add("ch7_dragonbone_gear", "Dragonbone Gear", "iceandfire_fabric:dragonbone_sword", "monster_hunts_apex_bosses",
    [("have", ("iceandfire_fabric:dragonbone", 1)), ("have", ("iceandfire_fabric:dragonbone_sword", 1)), ("have", ("iceandfire_fabric:dragonbone_pickaxe", 1))],
    [("item", ("iceandfire_fabric:fire_dragon_blood", 1)), ("xp", (500,))],
    "Forge Dragonbone weapons and tools.",
    "Dragonbone gear needs level 60 in Melee, Archery, or Mining.", ["ch7_fire_dragon"])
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
add("ch7_bomd_relics", "Relics of Mass Destruction", "bosses_of_mass_destruction:soul_star", "monster_hunts_apex_bosses",
    [("have", ("bosses_of_mass_destruction:soul_star", 1)), ("have", ("bosses_of_mass_destruction:obsidian_heart", 1)), ("have", ("bosses_of_mass_destruction:void_blossom", 1)), ("have", ("bosses_of_mass_destruction:ancient_anima", 1))],
    [("item", ("minecraft:experience_bottle", 8)), ("xp", (500,))],
    "Collect the relics of four Bosses of Mass Destruction.",
    "Soul Star, Obsidian Heart, Void Blossom, and Ancient Anima come from the four bosses.", ["ch7_obsidilith"])
add("ch7_trials_of_adventurez", "Trials of AdventureZ", "adventurez:gilded_netherite_fragment", "monster_hunts_apex_bosses",
    [("kill", ("adventurez:blackstone_golem", 1))],
    [("item", ("adventurez:gilded_netherite_fragment", 2)), ("xp", (300,))],
    "Hunt down a Blackstone Golem or another AdventureZ mini-boss.",
    "Blackstone Golems roam the Nether. Gilded netherite gear needs level 35 in its skill.", ["ch7_mutant_outbreak"])
add("ch7_adventurez_soul_reaper", "Soul Reaper", "adventurez:source_stone", "monster_hunts_apex_bosses",
    [("kill", ("adventurez:soul_reaper", 1))],
    [("item", ("adventurez:source_stone", 2)), ("xp", (400,))],
    "Defeat the Soul Reaper from AdventureZ.",
    "Soul Reapers appear in dark places. Bring a strong weapon.", ["ch7_trials_of_adventurez"])
add("ch7_adventurez_blaze_guardian", "Blaze Guardian", "adventurez:blackstone_golem_heart", "monster_hunts_apex_bosses",
    [("kill", ("adventurez:blaze_guardian", 1))],
    [("item", ("minecraft:blaze_rod", 8)), ("xp", (450,))],
    "Defeat a Blaze Guardian in the Nether.",
    "Blaze Guardians protect Nether fortresses. Bring fire protection.", ["ch7_trials_of_adventurez"])
add("ch7_voidz_prep", "VoidZ Preparation", "voidz:void_stone", "monster_hunts_apex_bosses",
    [("have", ("voidz:void_stone", 1)), ("have", ("voidz:infested_void_stone", 1)), ("have", ("voidz:void_portal", 1))],
    [("item", ("minecraft:obsidian", 8)), ("xp", (400,))],
    "Prepare for VoidZ: Void Stone, Infested Void Stone, and a Void Portal.",
    "VoidZ opens in chapter 9. Craft the portal frame now.", ["ch7_obsidilith"])
add("ch7_friends_foes_hunt", "Friends & Foes Hunt", "friendsandfoes:totem_of_freezing", "monster_hunts_apex_bosses",
    [("kill", ("friendsandfoes:iceologer", 1)), ("kill", ("friendsandfoes:wildfire", 1))],
    [("item", ("friendsandfoes:totem_of_freezing", 1)), ("xp", (400,))],
    "Defeat an Iceologer and a Wildfire from Friends&Foes.",
    "Iceologers appear on mountains; Wildfires guard Nether fortresses.", ["ch7_mutant_outbreak"])
add("ch7_naturalist_hunt", "Naturalist Hunt", "minecraft:lead", "monster_hunts_apex_bosses",
    [("kill", ("naturalist:bear", 1)), ("kill", ("naturalist:lion", 1))],
    [("item", ("minecraft:cooked_beef", 8)), ("xp", (350,))],
    "Defeat a bear and a lion from Naturalist.",
    "Bears live in forests and taiga. Lions live in savannas. Bring a shield.", ["ch7_mutant_outbreak"])
add("ch7_boss_checklist", "Boss Checklist", "bosses_of_mass_destruction:soul_star", "monster_hunts_apex_bosses",
    [("check", ())],
    [("item", ("minecraft:experience_bottle", 8)), ("xp", (500,))],
    "Defeat 3 bosses listed in Boss Checklist.",
    "Open Boss Checklist to see targets. Press Mark Done after three boss kills.", ["ch7_the_night_lich"])
add("ch7_apex_gauntlet", "Apex Gauntlet", "bosses_of_mass_destruction:obsidian_heart", "monster_hunts_apex_bosses",
    [("check", ())],
    [("item", ("minecraft:enchanted_golden_apple", 2)), ("xp", (700,))],
    "Defeat every apex boss: Night Lich, Nether Gauntlet, Void Blossom, Obsidilith, and The Illusioner.",
    "Finish The Illusioner and the four Bosses of Mass Destruction, then press Mark Done.", ["ch7_the_illusioner", "ch7_obsidilith", "ch7_lost_eye_claimed"])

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
    ("lost_eye", "Lost Eye", "mansion", "Lore: forged by the first blacksmiths of time. Lost in the hidden basement under a woodland mansion. Defeat The Illusioner to claim it."),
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
add("ch9_rift_walker", "Rift Walker", "voidz:void_stone", "beyond_the_rift",
    [("have", ("voidz:void_stone", 1)), ("kill", ("adventurez:void_shadow", 1))],
    [("xp", (1000,))],
    "Enter the VoidZ dimension through a Void Portal and defeat the Void Shadow.",
    "Craft Void Stone, build and light a Void Portal, then defeat the Void Shadow inside.", ["ch8_eye_ledger_complete"])
add("ch9_void_portal", "Void Portal", "voidz:void_portal", "beyond_the_rift",
    [("have", ("voidz:void_portal", 1)), ("have", ("voidz:infested_void_stone", 1))],
    [("item", ("voidz:void_stone", 1)), ("xp", (250,))],
    "Craft a Void Portal and Infested Void Stone.",
    "VoidZ gear and the portal frame both use Void Stone.", ["ch8_eye_ledger_complete"])
add("ch9_mythic_ascension", "Mythic Ascension", "mythicupgrades:ruby_sword", "beyond_the_rift",
    [("check", ())],
    [("item", ("minecraft:diamond", 8)), ("xp", (500,))],
    "Forge a piece of Mythic Upgrades gear.",
    "Mythic Upgrades gear needs level 45 to 60 in Melee, Defense, or Mining. Press Mark Done once you forge any piece.", ["ch8_eye_ledger_complete"])
add("ch9_mythic_materials", "Mythic Materials", "mythicupgrades:ametrine_ingot", "beyond_the_rift",
    [("have", ("mythicupgrades:ametrine_crystal_shard", 1)), ("have", ("mythicupgrades:ametrine_ingot", 1)), ("have", ("mythicupgrades:ruby_ingot", 1)), ("have", ("mythicupgrades:sapphire_ingot", 1))],
    [("item", ("mythicupgrades:ruby_crystal_shard", 1)), ("xp", (400,))],
    "Mine Mythic Upgrades crystals and smelt their ingots.",
    "Ametrine, Ruby, and Sapphire are the high-tier Mythic Upgrades materials.", ["ch9_mythic_ascension"])
add("ch9_mythic_tools", "Mythic Tools", "mythicupgrades:ametrine_pickaxe", "beyond_the_rift",
    [("have", ("mythicupgrades:ametrine_pickaxe", 1)), ("check", ())],
    [("item", ("minecraft:diamond", 4)), ("xp", (450,))],
    "Forge a Mythic Upgrades pickaxe and mine with it.",
    "Mythic tools need Mining level 45 to 60. Press Mark Done after you mine with one.", ["ch9_mythic_ascension"])
add("ch9_beyond_netherite", "Beyond Netherite", "advancednetherite:netherite_diamond_chestplate", "beyond_the_rift",
    [("check", ())],
    [("item", ("minecraft:firework_rocket", 16)), ("xp", (1000,))],
    "Upgrade your armor or main weapon to Advanced Netherite.",
    "Advanced Netherite gear needs level 40 to 55 in Defense, Melee, or Mining. Press Mark Done once you upgrade any piece.", ["ch9_mythic_ascension"])
add("ch9_netherite_ingots", "Advanced Netherite Ingots", "advancednetherite:netherite_iron_ingot", "beyond_the_rift",
    [("have", ("advancednetherite:netherite_iron_ingot", 1)), ("have", ("advancednetherite:netherite_gold_ingot", 1)), ("have", ("advancednetherite:netherite_emerald_ingot", 1)), ("have", ("advancednetherite:netherite_diamond_ingot", 1))],
    [("item", ("minecraft:netherite_ingot", 1)), ("xp", (600,))],
    "Craft all four Advanced Netherite ingots.",
    "Each tier combines a netherite ingot with iron, gold, emerald, or diamond.", ["ch9_beyond_netherite"])
add("ch9_netherite_gear", "Netherite Gear", "minecraft:netherite_ingot", "beyond_the_rift",
    [("have", ("minecraft:netherite_ingot", 1)), ("have", ("minecraft:netherite_scrap", 4)), ("have", ("minecraft:netherite_chestplate", 1))],
    [("item", ("minecraft:diamond", 4)), ("xp", (500,))],
    "Forge a Netherite Chestplate.",
    "Ancient debris turns into netherite scrap. Combine four scrap and four gold ingots for one netherite ingot.", ["ch8_eye_ledger_complete"])
add("ch9_stronghold", "Stronghold", "minecraft:ender_eye", "beyond_the_rift",
    [("have", ("minecraft:ender_pearl", 12)), ("have", ("minecraft:blaze_rod", 8)), ("have", ("minecraft:ender_eye", 12))],
    [("item", ("minecraft:experience_bottle", 8)), ("xp", (400,))],
    "Craft a full stack of Eyes of Ender for the stronghold search.",
    "Throw Eyes of Ender to find the stronghold. Bring at least 12.", ["ch9_netherite_gear"])
add("ch9_find_the_stronghold", "Find the Stronghold", "minecraft:filled_map", "beyond_the_rift",
    [("check", ())],
    [("item", ("minecraft:ender_eye", 4)), ("xp", (300,))],
    "Follow the Eyes of Ender and find a Stronghold.",
    "Use Eyes of Ender and dig into the stronghold. Press Mark Done when you find the portal room.", ["ch9_stronghold"])
add("ch9_enter_the_end", "Enter the End", "minecraft:end_stone", "beyond_the_rift",
    [("have", ("minecraft:end_stone", 1)), ("check", ())],
    [("item", ("minecraft:ender_pearl", 8)), ("xp", (500,))],
    "Fill the End Portal and step into The End.",
    "Place an Eye in each portal frame, jump in, and press Mark Done.", ["ch9_find_the_stronghold"])
add("ch9_dragon_slayer", "The Ender Dragon", "minecraft:dragon_egg", "beyond_the_rift",
    [("kill", ("minecraft:ender_dragon", 1))],
    [("item", ("minecraft:elytra", 1)), ("xp", (1000,))],
    "Defeat the Ender Dragon.",
    "Destroy the End Crystals, then bring the dragon down. An Elytra waits in the End City.", ["ch9_enter_the_end"])
add("ch9_elytra", "Wings of the End", "minecraft:elytra", "beyond_the_rift",
    [("have", ("minecraft:elytra", 1)), ("check", ())],
    [("item", ("minecraft:firework_rocket", 32)), ("xp", (700,))],
    "Find an End City, claim an Elytra, and glide through The End.",
    "Use an End Gateway to reach the outer islands. Press Mark Done after your first glide in The End.", ["ch9_dragon_slayer"])
add("ch9_end_city_loot", "End City Loot", "minecraft:shulker_shell", "beyond_the_rift",
    [("have", ("minecraft:shulker_shell", 1)), ("have", ("minecraft:dragon_head", 1)), ("have", ("minecraft:end_crystal", 1))],
    [("item", ("minecraft:shulker_shell", 2)), ("xp", (600,))],
    "Loot an End City and bring home Shulker Shells and a Dragon Head.",
    "End Cities hold shulker shells and Dragon Heads. End Crystals can be crafted or found.", ["ch9_elytra"])
add("ch9_void_conqueror", "Void Conqueror", "voidz:void_stone", "beyond_the_rift",
    [("kill", ("adventurez:void_shade", 1)), ("kill", ("adventurez:void_shadow", 1))],
    [("item", ("voidz:void_stone", 2)), ("xp", (1000,))],
    "Defeat a Void Shade and a Void Shadow in VoidZ.",
    "The VoidZ dimension holds the strongest void creatures. Bring endgame gear.", ["ch9_rift_walker"])

# END_QUESTS

# ---------------------------------------------------------------- assemble
book = {
    "schema": 1,
    "id": BOOK_ID,
    "revision": 5,
    "title": "AxolochiSMP Guild Journal",
    "journals": {"story": True, "quests": True},
    "chapters": [
        {
            "id": qid(cid),
            "title": title,
            "ownership": "party",
            "introduction": intro,
            "completion": done,
            "appearance": {"icon": icon_obj(icon)},
        }
        for cid, title, icon, intro, done in chapters
    ],
    "types": [],
    "quests": Q,
}

# sanity
ids = [q["id"] for q in Q]
assert len(ids) == len(set(ids)), "duplicate quest id"
chs = {c["id"] for c in book["chapters"]}
all_qids = set(ids)
for q in Q:
    assert q["chapter"] in chs, q["id"]
    for p in q.get("prerequisites", {}).get("quests", []):
        assert p in all_qids, (q["id"], p)
    for o in q["objectives"]:
        for k in o["data"]:
            assert k in ("item", "count", "entity"), (q["id"], k)
        c = o["data"].get("count")
        assert type(c) is int and 1 <= c <= 2147483647, (q["id"], c)
        if o["type"] == "waybound:checkmark":
            assert set(o["data"]) == {"count"} and c == 1, (q["id"], o["data"])

out = os.path.join(ROOT, "config", "waybound", "quests", "pack.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(book, open(out, "w"), indent=2)
print("book:", out, "chapters:", len(book["chapters"]), "quests:", len(Q))

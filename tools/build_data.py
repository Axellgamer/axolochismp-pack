#!/usr/bin/env python3
"""Build the axolochismp-data companion mod source + jar.

The jar is a data-only Fabric mod. It carries:
  data/levelz/restriction/axolochismp.json  - LevelZ item requirements (26.3 format)
  data/levelz/skill/axolochismp_skills.json - LevelZ skill max levels raised to 100
  data/endrem/loot_table/minecraft/chests/abandoned_mineshaft.json
      - empty table: removes the Lost Eye from abandoned mineshaft chest loot
  data/axolochismp_data/advancement/lost_eye_illusioner.json
      - fires when a player kills illusioner:illusioner (The Illusioner)
  data/axolochismp_data/function/lost_eye_drop.mcfunction
      - gives endrem:lost_eye to that player

fabric.mod.json sets fabric:resource_load_order "after": ["endrem"] so the loot table
override loads above End Remastered's injected loot table.

Usage: python3 tools/build_data.py   (needs tools/item_index.json and /tmp/levelz-default-skill.json or downloads it)
"""
import json, os, re, sys, zipfile, urllib.request, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = json.load(open(os.path.join(ROOT, "tools", "item_index.json")))
ITEMS = {ns: set(v) for ns, v in INDEX["items"].items()}
MOD_VERSION = "1.3.0"
SKILL_MAX_LEVEL = 100

def has(item):
    ns, _ = item.split(":", 1)
    return item in ITEMS.get(ns, set())

missing_used = []

def all_items(ns):
    return sorted(f"{ns}:{x}" if ":" not in x else x for x in ITEMS.get(ns, set()))

AXE_SHIELD = ("shield", "buckler", "pavese", "rondache", "tartsche", "phalanx")
WEAPON_SUFFIX = (
    "ahlspiess", "bastardsword", "claymore", "halberd", "concavehalberd", "estoc", "flamebladedsword",
    "guisarme", "mace", "heavymace", "warhammer", "heavywarhammer", "katzbalger", "lochaberaxe",
    "lucernhammer", "morgenstern", "chainmorgenstern", "pike", "ranseur", "shortsword", "stylet",
    "zweihander", "club", "barbedclub", "messer", "pitchfork", "pole", "longbow", "sword", "axe",
    "hammer", "halberd", "lance", "dagger", "bow", "crossbow", "staff", "flail",
)
ARMOR_WORDS = (
    "helmet", "chestplate", "leggings", "boots", "barding", "horseshoe", "armet", "barbute",
    "bascinet", "greathelm", "kettlehat", "sallet", "stechhelm", "shishak", "coif", "brigandine",
    "gambeson", "cuirassier", "crusader", "gothic", "kastenbrust", "lamellar", "maximilian", "norman",
    "platemail", "wingedhussar", "xivcenturyknight", "halfarmor", "jousting", "pantyhose", "woolen",
    "leather", "chainmail", "knight", "ceremonial", "noble", "grand", "medieval", "crown", "hood",
    "robe", "greaves", "pauldrons", "cuirass", "hauberk", "tunic", "cap", "cowl", "mask",
)

def strip_suffix(name):
    n = name
    for s in ("_blocking", "_raised", "_with_plume"):
        if n.endswith(s):
            n = n[: -len(s)]
    return n

def epic_knight_kind(name):
    """Return 'weapon', 'shield', 'armor' or None for a magistuarmory item."""
    if re.search(r"(template|ingot|nugget|_block$|decoration|pattern|plume|hilt|blacksmith)", name):
        return None
    base = strip_suffix(name)
    parts = base.split("_")
    last = parts[-1]
    if last in ("helmet", "chestplate", "leggings", "boots", "barding", "horseshoe"):
        return "armor"
    if any(w in base for w in AXE_SHIELD):
        return "shield"
    if last in WEAPON_SUFFIX or last + parts[-2] if len(parts) > 1 else last:
        if last in WEAPON_SUFFIX:
            return "weapon"
        if len(parts) > 1 and parts[-2] + last in ("heavy", ""):
            pass
    if any(w in base for w in ARMOR_WORDS):
        return "armor"
    if last in ("club", "barbedclub", "messer", "pitchfork"):
        return "weapon"
    return None

MATERIAL_TIER = {
    # Epic Knights material prefixes: low band of the mid tier (20) up to 40
    "wood": 20, "stone": 20, "copper": 20, "tin": 20, "bronze": 20, "iron": 20, "steel": 20,
    "silver": 25, "gold": 25, "chainmail": 20, "leather": 20, "woolen": 20,
    "diamond": 30, "netherite": 40,
}

def epic_knight_level(name):
    first = name.split("_")[0]
    if first in MATERIAL_TIER:
        return MATERIAL_TIER[first]
    # Epic Knights special sets (crusader, gothic, maximilian, ...)
    if "netherite" in name:
        return 40
    if "diamond" in name:
        return 30
    return 25

# pick(item, skill, level) registry. First write wins; later lower-priority calls are ignored.
chosen = {}
def put(item, skill, level, group):
    if not has(item):
        missing_used.append(item)
        return
    if item not in chosen:
        chosen[item] = (skill, level, group)

# ---------------------------------------------------------------- EARLY 1-20
# Key progression utility (Waybound chapter 1) and the Eye Ledger (chapter 8).
for it in ("explorerscompass:explorerscompass", "naturescompass:naturescompass"):
    put(it, "constitution", 5, "early_travel")
put("travelersbackpack:standard", "agility", 5, "early_travel")
put("waystones:warp_stone", "constitution", 5, "early_travel")
put("runes:crafting_altar", "magic", 10, "early_runes")
put("runes:arcane_stone", "magic", 10, "early_runes")
EYES = ["old_eye", "rogue_eye", "nether_eye", "cold_eye", "corrupted_eye", "magical_eye", "black_eye",
        "lost_eye", "cursed_eye", "guardian_eye", "wither_eye", "exotic_eye", "undead_eye", "witch_eye",
        "evil_eye", "cryptic_eye"]
# The Lost Eye is a chapter 7 boss drop (The Illusioner), so it needs the mid tier: Magic 20.
put("endrem:lost_eye", "magic", 20, "eye_ledger_boss")
for e in EYES:
    if e == "lost_eye":
        continue
    put(f"endrem:{e}", "magic", 10, "eye_ledger")

# ---------------------------------------------------------------- MID 20-40
# MedievalWeapons (20 wood/stone/gold/iron, 30 diamond, 40 netherite; bows use archery)
for it in all_items("medievalweapons"):
    name = it.split(":")[1]
    lvl = 20
    if name.startswith("netherite_"):
        lvl = 40
    elif name.startswith("diamond_"):
        lvl = 30
    elif name in ("deathsinger_sword", "thalleous_sword", "tidesinger_staff"):
        lvl = 40
    if name.endswith("_bow"):
        put(it, "archery", lvl, "medievalweapons")
    elif name.endswith("_staff"):
        put(it, "magic", lvl, "medievalweapons")
    else:
        put(it, "melee", lvl, "medievalweapons")

# Epic Knights (magistuarmory)
for it in all_items("magistuarmory"):
    name = it.split(":")[1]
    kind = epic_knight_kind(name)
    if kind is None:
        continue
    lvl = epic_knight_level(name)
    if kind == "weapon":
        put(it, "melee", lvl, "epic_knights")
    elif kind == "shield":
        put(it, "defense", max(20, lvl - (5 if lvl == 40 else 0)), "epic_knights")
    else:
        put(it, "defense", lvl, "epic_knights")

# Spell gear: Wizards, Paladins & Priests, and Runes stones
def spell_level(name):
    if name.startswith(("aeternium_", "aether_", "netherite_", "ruby_", "smaragdant_")) or "aether_" in name:
        return 40
    if name.startswith("diamond_"):
        return 30
    return 20

for ns, armor_hint in (("wizards", "robe"), ("paladins", "armor"), ("archers", "armor"), ("rogues", "armor")):
    for it in all_items(ns):
        name = it.split(":")[1]
        lvl = spell_level(name)
        if name.endswith("_workbench"):
            continue
        if ns == "wizards":
            if "robe" in name:
                put(it, "defense", lvl, "spell_gear")
            elif name.startswith(("staff_", "wand_", "spell_", "aether_")):
                put(it, "magic", 30 if lvl == 40 else 25, "spell_gear")
            else:
                put(it, "magic", 40, "spell_gear")
            continue
        if ns == "paladins":
            if "robe" in name or "armor" in name:
                put(it, "defense", lvl, "spell_gear")
            elif "staff" in name or "wand" in name or name.startswith("spell_"):
                put(it, "magic", 30 if lvl == 40 else 25, "spell_gear")
            elif "shield" in name:
                put(it, "defense", 30 if lvl == 40 else 25, "spell_gear")
            else:
                put(it, "melee", 30 if lvl == 40 else 25, "spell_gear")
            continue
        if ns == "archers":
            if "armor" in name:
                put(it, "defense", lvl, "spell_gear")
            elif name.endswith(("_bow", "_crossbow", "_hook")) or "bow" in name or "crossbow" in name:
                put(it, "archery", 30 if lvl == 40 else 25, "spell_gear")
            elif "spear" in name:
                put(it, "melee", 30 if lvl == 40 else 25, "spell_gear")
            elif "quiver" in name:
                put(it, "archery", 20, "spell_gear")
            else:
                put(it, "archery", 25, "spell_gear")
            continue
        if ns == "rogues":
            if "armor" in name:
                put(it, "defense", lvl, "spell_gear")
            elif name.startswith("spell_"):
                put(it, "magic", 25, "spell_gear")
            else:
                put(it, "melee", 30 if lvl == 40 else 25, "spell_gear")

for it in all_items("jewelry"):
    name = it.split(":")[1]
    if name.endswith(("_ring", "_necklace")):
        lvl = 35 if name.startswith("unique_") or name.startswith("netherite_") else 25
        put(it, "magic", lvl, "jewelry")

for it in all_items("runes"):
    name = it.split(":")[1]
    if name.endswith("_stone") or name.endswith("_pouch"):
        put(it, "magic", 25, "runes")

# AdventureZ gilded netherite (chapter 7.8 reward tier)
for it in all_items("adventurez"):
    name = it.split(":")[1]
    if not name.startswith("gilded_netherite_"):
        continue
    if name.endswith(("helmet", "chestplate", "leggings", "boots")):
        put(it, "defense", 35, "gilded_netherite")
    elif name.endswith(("pickaxe", "shovel", "hoe")):
        put(it, "mining", 35, "gilded_netherite")
    elif name.endswith(("sword", "axe")):
        put(it, "melee", 35, "gilded_netherite")

# ---------------------------------------------------------------- HIGH 40-60
# Advanced Netherite (40 / 45 / 50 / 55)
for it in all_items("advancednetherite"):
    name = it.split(":")[1]
    tier = None
    for mat, lvl in (("netherite_iron_", 40), ("netherite_gold_", 45), ("netherite_emerald_", 50), ("netherite_diamond_", 55)):
        if name.startswith(mat):
            tier = lvl
    if tier is None:
        continue
    if name.endswith(("helmet", "chestplate", "leggings", "boots")):
        put(it, "defense", tier, "advanced_netherite")
    elif name.endswith(("pickaxe", "shovel", "hoe")):
        put(it, "mining", tier, "advanced_netherite")
    elif name.endswith(("sword", "axe")):
        put(it, "melee", tier, "advanced_netherite")

# Mythic Upgrades (45 / 50 / 55)
MYTHIC = {"ametrine": 45, "citrine": 45, "topaz": 45, "peridot": 50, "aquamarine": 50, "jade": 55, "ruby": 55, "sapphire": 55}
for it in all_items("mythicupgrades"):
    name = it.split(":")[1]
    mat = name.split("_")[0]
    if mat not in MYTHIC or "_block" in name or "_ore" in name:
        continue
    lvl = MYTHIC[mat]
    if name.endswith(("helmet", "chestplate", "leggings", "boots")):
        put(it, "defense", lvl, "mythic_upgrades")
    elif name.endswith(("pickaxe", "shovel", "hoe")):
        put(it, "mining", lvl, "mythic_upgrades")
    elif name.endswith(("sword", "axe")):
        put(it, "melee", lvl, "mythic_upgrades")

# ---------------------------------------------------------------- ENDGAME 60+
# Ice and Fire: dragon gear
for it in all_items("iceandfire_fabric"):
    name = it.split(":")[1]
    if name.startswith("dragonbone_"):
        lvl = 60
        if name.endswith("_bow"):
            put(it, "archery", lvl, "dragonbone")
        elif name.endswith(("pickaxe", "shovel", "hoe")):
            put(it, "mining", lvl, "dragonbone")
        elif name.endswith(("sword", "axe")) or "_sword_" in name:
            put(it, "melee", lvl, "dragonbone")
    elif name.startswith("dragonsteel_"):
        if name.endswith("_ingot") or name.endswith("_block"):
            continue
        lvl = 65
        if name.endswith(("helmet", "chestplate", "leggings", "boots")):
            put(it, "defense", lvl, "dragonsteel")
        elif name.endswith(("pickaxe", "shovel", "hoe")):
            put(it, "mining", lvl, "dragonsteel")
        elif name.endswith(("sword", "axe")):
            put(it, "melee", lvl, "dragonsteel")
    elif name.startswith("armor_"):
        put(it, "defense", 60, "dragonscale")

if missing_used:
    print("WARNING: ids not found in item index:", missing_used)

# ---------------------------------------------------------------- emit restriction json
groups = collections.defaultdict(list)
for item, (skill, level, group) in chosen.items():
    groups[(skill, level, group)].append(item)

restriction = {}
for (skill, level, group), items in sorted(groups.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][2])):
    key = f"{skill}_{level}_{group}"
    assert key not in restriction
    restriction[key] = {
        "replace": False,
        "skills": {skill: level},
        "items": sorted(items),
    }

# ---------------------------------------------------------------- skill override (max level 100)
DEFAULT_SKILLS_URL = "https://raw.githubusercontent.com/Globox1997/LevelZ/26.3/common/src/main/resources/data/levelz/skill/default.json"
cache = "/tmp/levelz-default-skill.json"
if not os.path.exists(cache):
    req = urllib.request.Request(DEFAULT_SKILLS_URL, headers={"User-Agent": "AxolochiSMP-pack-builder/1.0"})
    open(cache, "wb").write(urllib.request.urlopen(req, timeout=40).read())
default_skills = json.load(open(cache))
skills = collections.OrderedDict()
for key, data in default_skills.items():
    d = dict(data)
    d["replace"] = True
    d["level"] = SKILL_MAX_LEVEL
    skills[key] = d

src = os.path.join(ROOT, "data-mod", "src")
for d in ("data/levelz/restriction", "data/levelz/skill", "data/endrem/loot_table/minecraft/chests",
          "data/axolochismp_data/advancement", "data/axolochismp_data/function"):
    os.makedirs(os.path.join(src, *d.split("/")), exist_ok=True)
json.dump(restriction, open(os.path.join(src, "data", "levelz", "restriction", "axolochismp.json"), "w"), indent=1)
json.dump(skills, open(os.path.join(src, "data", "levelz", "skill", "axolochismp_skills.json"), "w"), indent=1)

# ---------------------------------------------------------------- Lost Eye: Illusioner boss drop only
# End Remastered injects data/endrem/loot_table/minecraft/chests/abandoned_mineshaft.json into
# minecraft:chests/abandoned_mineshaft through a loot modifier (data/endrem/loot_modifiers/lost_eye.json).
# The file below replaces that table with an empty table, so the eye never generates in chest loot.
json.dump({"pools": []}, open(os.path.join(src, "data", "endrem", "loot_table", "minecraft", "chests", "abandoned_mineshaft.json"), "w"), indent=1)

# The Illusioner drops its loot from code (BossLoot / EncounterLoot), not from a loot table.
# So the data mod watches player_killed_entity for illusioner:illusioner and gives the eye to the killer.
advancement = {
    "criteria": {
        "killed_illusioner": {
            "trigger": "minecraft:player_killed_entity",
            "conditions": {
                "entity": {
                    "type": "minecraft:entity_properties",
                    "entity": "this",
                    "predicate": {"minecraft:entity_type": "illusioner:illusioner"},
                }
            },
        }
    },
    "rewards": {"function": "axolochismp_data:lost_eye_drop"},
}
json.dump(advancement, open(os.path.join(src, "data", "axolochismp_data", "advancement", "lost_eye_illusioner.json"), "w"), indent=1)
open(os.path.join(src, "data", "axolochismp_data", "function", "lost_eye_drop.mcfunction"), "w").write(
    "give @s endrem:lost_eye 1\n"
    'tellraw @s {"text":"The Illusioner fades. The Lost Eye is yours.","color":"gold"}\n'
)

fabric_mod = {
    "schemaVersion": 1,
    "id": "axolochismp_data",
    "version": MOD_VERSION,
    "name": "AxolochiSMP Data (LevelZ gating + Lost Eye drop)",
    "description": "Data-only companion for the AxolochiSMP pack. Adds LevelZ item requirements, raises the LevelZ skill cap to 100, removes the Lost Eye from mineshaft chests, and makes The Illusioner drop it.",
    "authors": ["Axellgamer"],
    "license": "MIT",
    "environment": "*",
    "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25", "fabric-api": "*"},
    "custom": {"fabric:resource_load_order": {"after": ["endrem"]}},
}
json.dump(fabric_mod, open(os.path.join(src, "fabric.mod.json"), "w"), indent=1)

# ---------------------------------------------------------------- jar
jar_path = os.path.join(ROOT, "data-mod", f"axolochismp-data-{MOD_VERSION}.jar")
if os.path.exists(jar_path):
    os.remove(jar_path)
with zipfile.ZipFile(jar_path, "w", zipfile.ZIP_DEFLATED) as z:
    for base, _, files in os.walk(src):
        for f in sorted(files):
            full = os.path.join(base, f)
            z.write(full, os.path.relpath(full, src))

# ---------------------------------------------------------------- report
summary = collections.Counter()
for item, (skill, level, group) in chosen.items():
    if level <= 20:
        band = "early (1-20)"
    elif level <= 40:
        band = "mid (20-40)"
    elif level <= 60:
        band = "high (40-60)"
    else:
        band = "endgame (60+)"
    summary[band] += 1
print("gated items:", len(chosen))
for k in ("early (1-20)", "mid (20-40)", "high (40-60)", "endgame (60+)"):
    print(f"  {k}: {summary[k]}")
print("restriction groups:", len(restriction))
print("jar:", jar_path, os.path.getsize(jar_path), "bytes")

# machine-readable gating summary for README/docs
out = {
    "gated_items": len(chosen),
    "bands": dict(summary),
    "restriction_groups": len(restriction),
    "groups": [
        {"key": k, "skill": v["skills"], "level": list(v["skills"].values())[0], "count": len(v["items"]), "items": v["items"]}
        for k, v in restriction.items()
    ],
}
json.dump(out, open(os.path.join(ROOT, "tools", "gating_summary.json"), "w"), indent=1)

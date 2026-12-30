#!/usr/bin/env python3
"""AxolochiSMP pack check.

Checks (always):
  1. every mod in tools/mods.lock.json has a real download URL, hash, and size
  2. no required dependency is missing (fabric.mod.json depends closure)
  3. no 1.21 / 1.20 or NeoForge-only file in the list; MC 26.3 + Fabric only
  4. no duplicate top-level mod ids
  5. no banned mod (performance mods, maps, Jade, Terralith, Tectonic, etc.)
  6. packwiz files (mods/*.pw.toml, config/*, index.toml, pack.toml) agree with the lock
  7. dist/axolochismp-<ver>.mrpack matches the lock and holds the overrides
  8. Waybound book (config/waybound/quests/pack.json): schema, 9 chapters, 16 eyes, ids resolve
  9. LevelZ gating data (data-mod): format, known skills, real item ids, no duplicates, level cap raised
 10. companion data jar contains the data files

Extra with --cache DIR:
 11. every mod file is present in DIR and re-hashed (sha1, sha512, size) and opened as a jar
 12. every jar has a Fabric mod json (or a nested Fabric jar)

Extra with --online:
 13. every download URL answers 200/206

Exit code 0 only when there are no failures.
"""
import argparse, hashlib, io, json, os, re, sys, zipfile, urllib.request, urllib.error, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCK = json.load(open(os.path.join(ROOT, "tools", "mods.lock.json")))
INDEX = json.load(open(os.path.join(ROOT, "tools", "item_index.json")))

fails, warns, passes = [], [], []
def fail(msg): fails.append(msg)
def warn(msg): warns.append(msg)
def ok(msg): passes.append(msg)

SKILLS = {"constitution", "melee", "defense", "archery", "agility", "magic", "mining", "smithing", "farming", "cooking", "bartering", "luck"}
IGNORE_DEPS = {"minecraft", "fabricloader", "java", "quilt_loader"}
BANNED = ["sodium", "lithium", "ferritecore", "ferrite-core", "immediatelyfast", "iris", "indium", "embeddium",
          "rubidium", "caffeinemc", "immersive-melodies", "immersive_melodies", "explosive-enhancement",
          "explosiveenhancement", "simple-voice-chat", "simplevoicechat", "voicechat", "xaero", "minimap", "worldmap",
          "jade", "lost-cities", "lostcities", "terralith", "tectonic", "berserk", "berserker-craft", "irons-spells",
          "irons_spellbooks", "irons-spellbooks", "krypton", "c2me", "dynamic_fps", "dynamic-fps", "dynamicfps"]
VANILLA_ITEMS = {
    "written_book", "bread", "crafting_table", "red_bed", "oak_planks", "torch", "leather", "paper", "emerald",
    "iron_ingot", "lead", "name_tag", "wheat_seeds", "iron_sword", "cooked_beef", "bone_meal", "anvil",
    "experience_bottle", "saddle", "golden_carrot", "coal", "elytra", "firework_rocket", "lapis_lazuli", "gold_ingot",
    "arrow", "feather", "spyglass", "golden_apple", "diamond", "wither_skeleton_skull", "netherite_scrap",
    "enchanted_golden_apple", "netherite_upgrade_smithing_template", "blaze_rod", "ender_pearl", "shulker_shell", "chest",
    "zombie", "netherite_ingot", "iron_pickaxe", "lantern",
    "anvil", "apple", "blaze_rod", "bowl", "buried_treasure_map", "carrot", "coal", "cocoa_beans", "compass",
    "crafting_table", "diamond_axe", "diamond_boots", "diamond_chestplate", "diamond_helmet", "diamond_leggings",
    "diamond_pickaxe", "diamond_sword", "dragon_egg", "dragon_head", "egg", "enchanting_table", "end_crystal",
    "end_stone", "ender_eye", "flint_and_steel", "furnace", "glass", "glow_berries", "golden_pickaxe", "golden_sword",
    "grindstone", "heart_of_the_sea", "honey_bottle", "iron_axe", "iron_boots", "iron_chestplate", "iron_helmet",
    "iron_leggings", "leather_boots", "leather_chestplate", "leather_helmet", "netherite_chestplate", "oak_boat",
    "obsidian", "potato", "sculk", "skeleton_skull", "smithing_table", "soul_lantern", "stick", "stone_axe",
    "filled_map",
    "stone_pickaxe", "stone_sword", "sugar", "wheat", "wooden_axe", "wooden_pickaxe", "wooden_sword",
}

def item_exists(item):
    if not isinstance(item, str) or ":" not in item:
        return False
    ns, _ = item.split(":", 1)
    if ns == "minecraft":
        return item.split(":", 1)[1] in VANILLA_ITEMS
    return item in set(INDEX["items"].get(ns, []))

def entity_exists(ent):
    if not isinstance(ent, str) or ":" not in ent:
        return False
    ns, _ = ent.split(":", 1)
    if ns == "minecraft":
        return True
    return ent.split(":", 1)[1] in set(INDEX["entities"].get(ns, []))

# Waybound 3.3 PackValidator$Check allowed fields (read from the 3.3 Fabric jar).
BOOK_FIELDS = {"schema", "id", "revision", "title", "chapters", "types", "quests", "journals",
               "reputation_groups", "chapter_text", "features", "settings"}
CHAPTER_FIELDS = {"id", "title", "subtitle", "ownership", "introduction", "completion", "tree",
                  "quest_groups", "chapter_group", "journey", "appearance", "hidden_from_journal",
                  "ftb_source_visibility", "ftb_source"}
QUEST_FIELDS = {"id", "title", "subtitle", "description", "hint", "chapter", "type", "guide_page",
                "ponder_item", "ownership", "optional", "archived", "visibility", "dependency_visibility",
                "reveal_after_tasks", "repeat_on_claim", "latch_tasks", "sequential_tasks",
                "max_completable_dependants", "progression", "prerequisites", "objectives", "rewards",
                "artwork", "appearance", "position", "text_styles", "quest_group", "chapter_links",
                "difficulty", "length", "recommended_level", "recommended_item", "announce_completion",
                "time_limit_seconds", "repeat_seconds", "max_repeats", "streak_period", "fail_on_death",
                "retry_delay_seconds", "minimum_objectives", "quest_points", "guild_points", "season_week",
                "map", "dialogue", "journey", "ignore_reward_blocking", "disable_toast",
                "hide_text_until_complete", "individual_rewards", "tags", "ftb_missing_item_tags",
                "ftb_missing_items", "ftb_missing_namespaces", "ftb_missing_scripts",
                "ftb_missing_targets", "ftb_item_repair", "ftb_preset_applied", "ftb_source",
                "ftb_original", "ftb_locked", "ftb_simplified", "ftb_prior_gate", "ftb_placeholder"}
APPEARANCE_FIELDS = {"icon", "shape", "frame", "frame_overlay", "size", "icon_scale",
                      "entity_icon_scale", "hide_dependency_lines", "hide_dependent_lines", "role"}
ICON_FIELDS = {"kind", "resource", "components"}
POSITION_FIELDS = {"x", "y"}
PREREQ_FIELDS = {"mode", "minimum", "quests", "objectives"}
OBJ_FIELDS = {"id", "type", "version", "data", "stage", "bonus_rewards", "entity_display",
              "appearance", "optional", "label"}
REWARD_FIELDS = {"id", "type", "version", "data", "exclude_from_claim_all", "auto_claim",
                 "team_reward", "claim_group", "label", "appearance"}

MAX_COUNT = 2147483647
# ObjectiveTypes.validate() always calls integer(data, "count", 1, maxCount, errors).
# Event objectives (checkmark, item_use, dimension_transition, ...) must also use count 1.
OBJECTIVE_COUNT_ONE = {"waybound:checkmark"}

HEX = re.compile(r"^[0-9a-f]+$")

# ------------------------------------------------------------------ 1,3,4,5: lock sanity
mods = LOCK["mods"]
allids = collections.defaultdict(set)
for m in mods:
    f = m.get("file") or m["name"]
    if not f.endswith(".jar"):
        fail(f"not a jar: {f}")
    if not str(m.get("url", "")).startswith("https://"):
        fail(f"bad url: {f}")
    s1, s5 = m.get("sha1", ""), m.get("sha512", "")
    if not (len(s1) == 40 and HEX.match(s1)) or not (len(s5) == 128 and HEX.match(s5)):
        fail(f"bad hashes: {f}")
    if not m.get("size", 0) > 0:
        fail(f"bad size: {f}")
    for mid in m.get("top_ids", m.get("modids", [])):
        allids[mid].add(f)
    text = " ".join([m["title"], m.get("slug", ""), f, " ".join(m.get("modids", []))]).lower()
    for b in BANNED:
        if b in text:
            fail(f"banned mod present ({b}): {m['title']} / {f}")
    if m["src"] == "modrinth":
        gv = m.get("game_versions", [])
        if "26.3" not in gv:
            fail(f"Modrinth file not for 26.3: {f} ({gv})")
        if "fabric" not in m.get("loaders", []):
            fail(f"Modrinth file not Fabric: {f} ({m.get('loaders')})")
    else:
        # CurseForge: check loader and version from the lock
        gv = m.get("game_versions", ["26.3", "Fabric"])
        if "26.3" not in gv or "Fabric" not in gv:
            fail(f"CurseForge file not 26.3 Fabric: {f} ({gv})")
        if "neoforge" in f.lower() and "fabric" not in f.lower():
            fail(f"NeoForge-only file: {f}")
    # Legacy-version tokens in the filename. A Modrinth "universal" jar that is listed for
    # 26.3 Fabric can keep an old version token in its name (e.g. MVS universal-1.21-5.2.1).
    legacy = [b for b in ("1.21", "1.20", "1.19", "1.18") if b in f]
    if legacy:
        if ("universal" in f.lower() and m["src"] == "modrinth" and "26.3" in m.get("game_versions", [])
                and "fabric" in m.get("loaders", [])):
            warn(f"legacy token {legacy[0]} in filename {f}: official Modrinth universal jar, listed for 26.3 Fabric")
        else:
            fail(f"{legacy[0]} file in list: {f}")
    if "neoforge" in f.lower() and "fabric" not in f.lower():
        fail(f"NeoForge file in list: {f}")
    if "forge" in f.lower() and "fabric" not in f.lower() and "neoforge" not in f.lower():
        fail(f"Forge-only file in list: {f}")
if not any(x.startswith("banned") or x.startswith("1.2") or x.startswith("NeoForge") or x.startswith("Forge") for x in fails):
    ok(f"{len(mods)} mod files: all have HTTPS URL, sha1 + sha512, size; all 26.3 Fabric")
for mid, fs in sorted(allids.items()):
    if len(fs) > 1:
        fail(f"duplicate mod id {mid} in top-level files: {sorted(fs)}")
nested_dups = collections.defaultdict(set)
for m in mods:
    for mid in m.get("nested_ids", []):
        nested_dups[mid].add(m.get("file") or m["name"])
shipped_nested = [mid for mid in nested_dups if mid in allids]
for mid in sorted(shipped_nested):
    warn(f"nested library {mid} is bundled by several jars (Fabric Loader keeps one copy)")
if not any(x.startswith("duplicate mod id") for x in fails):
    ok("no duplicate mod ids")

# ------------------------------------------------------------------ 2: dependency closure
provided = set()
for m in mods:
    provided.update(m.get("modids", []))
missing = collections.defaultdict(list)
for m in mods:
    for dep in m.get("depends", {}):
        if dep in provided or dep in IGNORE_DEPS:
            continue
        missing[dep].append(m["title"])
if missing:
    for dep, who in sorted(missing.items()):
        fail(f"missing required dependency {dep} (needed by {', '.join(who)})")
else:
    ok("no missing required dependency (fabric.mod.json depends closure)")

# ------------------------------------------------------------------ 6: packwiz files
pw_files = sorted(f for f in os.listdir(os.path.join(ROOT, "mods")) if f.endswith(".pw.toml"))
if len(pw_files) != len(mods) + 1:
    fail(f"expected {len(mods) + 1} mods/*.pw.toml, found {len(pw_files)}")
for m in mods:
    f = m.get("file") or m["name"]
    p = os.path.join(ROOT, "mods", f + ".pw.toml")
    if not os.path.exists(p):
        fail(f"missing {os.path.relpath(p, ROOT)}")
        continue
    t = open(p).read()
    for needle in (f'filename = "{f}"', m["url"], f'side = "{m["side"]}"'):
        if needle not in t:
            fail(f"{f}.pw.toml missing {needle}")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

index_toml = open(os.path.join(ROOT, "index.toml")).read()
pack_toml = open(os.path.join(ROOT, "pack.toml")).read()
for needle in ('minecraft = "26.3"', f'fabric = "{LOCK["fabric_loader"]}"', f'java = "{LOCK["java"]}"'):
    if needle not in pack_toml:
        fail(f"pack.toml missing {needle}")
m = re.search(r'\[index\][^\[]*hash = "([0-9a-f]{64})"', pack_toml)
if not m or m.group(1) != sha256_file(os.path.join(ROOT, "index.toml")):
    fail("pack.toml index hash does not match index.toml")
entries = re.findall(r'\[\[files\]\]\nfile = "([^"]+)"\nhash = "([0-9a-f]+)"(?:\nmetafile = true)?', index_toml)
indexed = {f: h for f, h in entries}
for f, h in indexed.items():
    full = os.path.join(ROOT, f)
    if not os.path.exists(full):
        fail(f"index.toml lists missing file {f}")
    elif sha256_file(full) != h:
        fail(f"index.toml hash mismatch for {f}")
for need in [f"mods/{x}" for x in pw_files] + ["config/levelz.json5", "config/waybound/quests/pack.json"]:
    if need not in indexed:
        fail(f"index.toml does not list {need}")
if not any("index.toml" in x for x in fails) and not any("pack.toml" in x for x in fails):
    ok(f"packwiz: pack.toml + index.toml coherent ({len(indexed)} indexed files, {len(pw_files)} mod metafiles)")

# ------------------------------------------------------------------ 7: mrpack
mr_path = os.path.join(ROOT, "dist", f"axolochismp-{LOCK['version']}.mrpack")
if not os.path.exists(mr_path):
    fail("dist mrpack missing")
else:
    with zipfile.ZipFile(mr_path) as z:
        names = z.namelist()
        mi = json.loads(z.read("modrinth.index.json"))
        if mi.get("formatVersion") != 1 or mi.get("game") != "minecraft":
            fail("mrpack header invalid")
        if mi.get("dependencies") != {"minecraft": "26.3", "fabric-loader": LOCK["fabric_loader"]}:
            fail(f"mrpack dependencies invalid: {mi.get('dependencies')}")
        by_path = {f["path"]: f for f in mi["files"]}
        if len(by_path) != len(mods):
            fail(f"mrpack file count {len(by_path)} != {len(mods)}")
        for m in mods:
            f = m.get("file") or m["name"]
            e = by_path.get(f"mods/{f}")
            if not e:
                fail(f"mrpack missing mods/{f}")
                continue
            if e["hashes"].get("sha512") != m["sha512"] or e["hashes"].get("sha1") != m["sha1"]:
                fail(f"mrpack hash mismatch for {f}")
            if e["downloads"] != [m["url"]] or e["fileSize"] != m["size"]:
                fail(f"mrpack url/size mismatch for {f}")
            if e["env"] != ({"client": "required", "server": "unsupported"} if m["side"] == "client" else {"client": "required", "server": "required"}):
                fail(f"mrpack env mismatch for {f}")
        repo_configs = []
        for base, _, files in os.walk(os.path.join(ROOT, "config")):
            for f in files:
                full = os.path.join(base, f)
                repo_configs.append(("overrides/" + os.path.relpath(full, ROOT).replace(os.sep, "/"), os.path.relpath(full, ROOT).replace(os.sep, "/")))
        for arc, repo_rel in sorted(repo_configs) + [(f"overrides/mods/{LOCK['data_mod']['file']}", LOCK["data_mod"]["path"])]:
            if arc not in names:
                fail(f"mrpack missing {arc}")
            elif z.read(arc) != open(os.path.join(ROOT, repo_rel), "rb").read():
                fail(f"mrpack {arc} differs from repo file")
        extra = [n for n in names if n.startswith("mods/") or n.startswith("overrides/mods/") and n != f"overrides/mods/{LOCK['data_mod']['file']}"]
        if extra:
            fail(f"mrpack carries unexpected mod jars: {extra[:3]}")
    if not any("mrpack" in x for x in fails):
        ok(f"mrpack: dist/axolochismp-{LOCK['version']}.mrpack ({len(mods)} remote files + {len(repo_configs) + 1} overrides) matches lock")

# ------------------------------------------------------------------ 8: Waybound book
book_path = os.path.join(ROOT, "config", "waybound", "quests", "pack.json")
try:
    book = json.load(open(book_path))
except Exception as e:
    fail(f"book json invalid: {e}")
    book = None
if book:
    for k in ("schema", "id", "revision", "title", "chapters", "types", "quests"):
        if k not in book:
            fail(f"book missing top-level key {k}")
    for k in book:
        if k not in BOOK_FIELDS:
            fail(f"book has unknown Waybound field {k}")
    if "journals" in book:
        for k in book["journals"]:
            if k not in ("story", "quests"):
                fail(f"book journals has unknown Waybound field {k}")
    if book.get("schema") != 1:
        fail("book schema is not 1")
    chs = book.get("chapters", [])
    if len(chs) != 9:
        fail(f"book has {len(chs)} chapters, expected 9")
    for c in chs:
        for k in c:
            if k not in CHAPTER_FIELDS:
                fail(f"chapter {c.get('id')} has unknown Waybound field {k} (icon and position are not chapter fields)")
        ap = c.get("appearance")
        if not isinstance(ap, dict):
            fail(f"chapter {c.get('id')} has no appearance object")
        else:
            for k in ap:
                if k not in APPEARANCE_FIELDS:
                    fail(f"chapter {c.get('id')} appearance has unknown Waybound field {k}")
            ic = ap.get("icon")
            if not isinstance(ic, dict) or ic.get("kind") != "item" or not item_exists(ic.get("resource", "")):
                fail(f"chapter {c.get('id')} appearance.icon is not a valid item icon: {ic}")
            elif any(k not in ICON_FIELDS for k in ic):
                fail(f"chapter {c.get('id')} icon has unknown Waybound field")
        if not c.get("title") or not c.get("ownership"):
            fail(f"chapter {c.get('id')} missing title or ownership")
    qids = [q["id"] for q in book.get("quests", [])]
    if len(qids) != len(set(qids)):
        fail("book has duplicate quest ids")
    if len(qids) < 150:
        fail(f"book has {len(qids)} quests, expected 150 or more")
    cids = {c["id"] for c in chs}
    book_fails_before = len(fails)
    eye_quests = []
    per_chapter = collections.Counter()
    for q in book.get("quests", []):
        for k in q:
            if k not in QUEST_FIELDS:
                fail(f"quest {q['id']} has unknown Waybound field {k} (icon must be in appearance and position must be {{x,y}})")
        if q.get("chapter") not in cids:
            fail(f"quest {q['id']} has unknown chapter")
        per_chapter[q.get("chapter")] += 1
        ap = q.get("appearance")
        if not isinstance(ap, dict):
            fail(f"quest {q['id']} has no appearance object")
        else:
            for k in ap:
                if k not in APPEARANCE_FIELDS:
                    fail(f"quest {q['id']} appearance has unknown Waybound field {k}")
            ic = ap.get("icon")
            if not isinstance(ic, dict) or ic.get("kind") != "item" or not item_exists(ic.get("resource", "")):
                fail(f"quest {q['id']} appearance.icon is not a valid item icon: {ic}")
        pos = q.get("position")
        if not isinstance(pos, dict) or set(pos) - POSITION_FIELDS:
            fail(f"quest {q['id']} position must be an object with only x and y")
        elif not all(isinstance(pos.get(a), int) and -8192 <= pos.get(a) <= 8192 for a in ("x", "y")):
            fail(f"quest {q['id']} position x/y must be integers in -8192..8192")
        pre = q.get("prerequisites")
        if pre is not None:
            if not isinstance(pre, dict):
                fail(f"quest {q['id']} prerequisites must be an object")
            else:
                for k in pre:
                    if k not in PREREQ_FIELDS:
                        fail(f"quest {q['id']} prerequisites has unknown Waybound field {k}")
                if pre.get("mode", "all") not in ("all", "any", "at_least"):
                    fail(f"quest {q['id']} prerequisites mode invalid")
                if "minimum" in pre and pre.get("mode") != "at_least":
                    fail(f"quest {q['id']} prerequisites minimum needs mode at_least")
            for p in q.get("prerequisites", {}).get("quests", []):
                if p not in qids:
                    fail(f"quest {q['id']} has unknown prerequisite {p}")
        if not q.get("objectives"):
            fail(f"quest {q['id']} has no objectives")
        obj_ids = [o.get("id") for o in q.get("objectives", [])]
        if len(obj_ids) != len(set(obj_ids)):
            fail(f"quest {q['id']} has duplicate objective ids")
        for o in q.get("objectives", []):
            for k in o:
                if k not in OBJ_FIELDS:
                    fail(f"quest {q['id']} objective has unknown Waybound field {k}")
            t = o.get("type")
            d = o.get("data")
            if not isinstance(d, dict):
                fail(f"quest {q['id']} objective {o.get('id')} data must be an object")
                d = {}
            # The real validator defaults nothing: data.count must be present and a real integer.
            c = d.get("count")
            if type(c) is not int or not (1 <= c <= MAX_COUNT):
                fail(f"quest {q['id']} objective {o.get('id')} data.count must be an integer from 1 to {MAX_COUNT} (found {c!r})")
            elif t in OBJECTIVE_COUNT_ONE and c != 1:
                fail(f"quest {q['id']} objective {o.get('id')} count must be 1 for {t}")
            if t == "waybound:have" or t == "waybound:craft":
                if not item_exists(d.get("item", "")):
                    fail(f"quest {q['id']} objective uses unknown item {d.get('item')}")
                if type(c) is int and c > 1000000:
                    fail(f"quest {q['id']} objective {o.get('id')} item count must be at most 1000000")
                allowed = {"item", "count"}
            elif t == "waybound:kill":
                if not entity_exists(d.get("entity", "")):
                    fail(f"quest {q['id']} objective uses unknown entity {d.get('entity')}")
                allowed = {"entity", "count"}
            elif t == "waybound:checkmark":
                allowed = {"count"}
            else:
                fail(f"quest {q['id']} uses unsupported objective type {t}")
                allowed = {"item", "count", "entity"}
            for key in d:
                if key not in allowed:
                    fail(f"quest {q['id']} objective {o.get('id')} has unexpected data key {key} for {t}")
        rew_ids = [r.get("id") for r in q.get("rewards", [])]
        if len(rew_ids) != len(set(rew_ids)):
            fail(f"quest {q['id']} has duplicate reward ids")
        for r in q.get("rewards", []):
            for k in r:
                if k not in REWARD_FIELDS:
                    fail(f"quest {q['id']} reward has unknown Waybound field {k}")
            t = r.get("type")
            d = r.get("data")
            if not isinstance(d, dict):
                fail(f"quest {q['id']} reward {r.get('id')} data must be an object")
                d = {}
            if t == "waybound:item":
                if not item_exists(d.get("item", "")):
                    fail(f"quest {q['id']} reward uses unknown item {d.get('item')}")
            elif t == "waybound:xp":
                if not isinstance(d.get("points"), int):
                    fail(f"quest {q['id']} xp reward invalid")
            else:
                fail(f"quest {q['id']} uses unsupported reward type {t}")
            for key in d:
                if key not in ("item", "count", "points"):
                    fail(f"quest {q['id']} reward has unexpected data key {key}")
        if q["chapter"] == "axolochismp:sixteen_eyes_ledger" and q["id"].startswith("axolochismp:eye_"):
            eye_quests.append(q)
    # PackValidator.validateLinks(): prerequisites must exist, no self link, no cycles.
    prereq_map = {q["id"]: list(q.get("prerequisites", {}).get("quests", [])) for q in book.get("quests", [])}
    visiting, done = set(), set()
    def has_prereq_cycle(n):
        if n in done:
            return False
        if n in visiting:
            return True
        visiting.add(n)
        for p in prereq_map.get(n, []):
            if has_prereq_cycle(p):
                return True
        visiting.remove(n)
        done.add(n)
        return False
    cyclic = sorted(n for n in prereq_map if has_prereq_cycle(n))
    if cyclic:
        fail(f"book prerequisites have a cycle: {cyclic[:5]}")
    empty_ch = [c for c in cids if per_chapter[c] == 0]
    if empty_ch:
        fail(f"chapters with no quests: {sorted(empty_ch)}")
    eyes_seen = sorted(q["objectives"][0]["data"]["item"] for q in eye_quests)
    expected = sorted(f"endrem:{e}" for e in ["old_eye", "rogue_eye", "nether_eye", "cold_eye", "corrupted_eye", "magical_eye",
                                               "black_eye", "lost_eye", "cursed_eye", "guardian_eye", "wither_eye", "exotic_eye",
                                               "undead_eye", "witch_eye", "evil_eye", "cryptic_eye"])
    if len(eye_quests) != 16 or eyes_seen != expected:
        fail(f"eye ledger: expected 16 entries for the 16 End Remastered eyes, found {len(eye_quests)}")
    lost = next((q for q in eye_quests if q["id"] == "axolochismp:eye_lost_eye"), None)
    if not lost or "Illusioner" not in lost.get("hint", "") or "woodland mansion" not in lost.get("hint", ""):
        fail("Lost Eye ledger entry must hint at the woodland mansion and The Illusioner")
    boss = next((q for q in book.get("quests", []) if q["id"] == "axolochismp:ch7_the_illusioner"), None)
    if not boss:
        fail("book is missing the ch7_the_illusioner quest")
    elif not any(o.get("type") == "waybound:kill" and o.get("data", {}).get("entity") == "illusioner:illusioner" for o in boss["objectives"]):
        fail("ch7_the_illusioner must have a kill objective for illusioner:illusioner")
    gone = {"ch3_skyward_engineering", "ch6_towers_and_towns", "ch6_into_the_abyss",
            "ch9_horizons_of_better_end", "ch9_depths_of_better_nether",
            "ch7_mutant_outbreak", "ch7_mutant_hunter", "ch7_mutant_creeper"}
    still = [q for q in qids if q.split(":", 1)[1] in gone]
    if still:
        fail(f"book still has quests for removed mods: {still}")
    backpack_q = next((q for q in book.get("quests", []) if q["id"] == "axolochismp:ch1_backpack_bound"), None)
    if not backpack_q or not any(o.get("type") == "waybound:have" and o.get("data", {}).get("item") == "travelersbackpack:standard" for o in backpack_q["objectives"]):
        fail("book is missing the early backpack quest for travelersbackpack:standard")
    elif backpack_q.get("chapter") != "axolochismp:first_steps":
        fail("backpack quest must be in chapter 1 (first_steps)")
    if "mutantmonsters:" in json.dumps(book):
        fail("book still references mutantmonsters content")
    if "axolochismp:ch2_delightful_pantry" in qids:
        fail("book still has the temporary ch2_delightful_pantry quest")
    restored = {"ch2_rustic_pantry": ["cratedelight:apple_crate", "storagedelight:acacia_drawer"],
                "ch5_keen_eye": ["archers:composite_longbow", "archers:heavy_crossbow"],
                "ch5_shadow_step": ["rogues:iron_dagger", "rogues:assassin_armor_chest"],
                "ch5_jewelers_touch": ["jewelry:citrine_ring", "jewelry:citrine_necklace"]}
    for local, need_items in restored.items():
        q = next((x for x in book.get("quests", []) if x["id"] == "axolochismp:" + local), None)
        if not q:
            fail(f"book is missing the restored quest {local}")
            continue
        obj_items = [o.get("data", {}).get("item") for o in q["objectives"]]
        for it in need_items:
            if it not in obj_items:
                fail(f"restored quest {local} must have an objective for {it}")
    if len(fails) == book_fails_before:
        ok(f"Waybound book: 9 chapters, {len(qids)} quests, icons in appearance.icon, quest positions, zero unknown fields per Waybound 3.3 validator, objective data.count present and valid (checkmark count 1), 16/16 eye ledger entries, Illusioner boss quest, backpack quest, restored addon quests, all item ids and prerequisites resolve")

# ------------------------------------------------------------------ 8b: big cuts stay out, addons are back
present_files = {m.get("file") or m["name"] for m in mods}
present_titles = {m["title"] for m in mods}
for title, fname in [("Alex's Caves Continued", "alexscaves-1.1.3-fabric+26.3.jar"),
                     ("BetterEnd", "better-end-26.303.0-fabric.jar"),
                     ("Create Fly", "create-fly-26.3-6.0.9-3.jar"),
                     ("Repurposed Structures - Fabric", "repurposed_structures-7.8.6+26.3-fabric.jar"),
                     ("Towns and Towers", "t_and_t-fabric-neoforge-1.13.13.jar")]:
    if fname in present_files or title in present_titles:
        fail(f"big cut mod is still in the pack: {title} ({fname})")
for title in ("Storage Delight", "Crate Delight", "Rustic Delight", "Archers (RPG Series)",
              "Rogues & Warriors (RPG Series)", "Jewelry (RPG Series)"):
    if title not in present_titles:
        fail(f"addon missing from the pack: {title}")
for title in ("Ranged Weapon API", "Bundle API", "Trinkets Updated"):
    if title not in present_titles:
        fail(f"restored library missing from the pack: {title}")
for title in ("CodxLib", "Cristel Lib"):
    if title in present_titles:
        warn(f"{title} is in the pack but only the big cuts need it")
for title, fname in [("AmbientSounds", "AmbientSounds_FABRIC_v6.3.11_mc26.3.jar"),
                     ("CreativeCore", "CreativeCore_FABRIC_v2.14.25_mc26.3.jar"),
                     ("Mutant Monsters", "mutantmonsters-v26.3.4-mc26.3.x+fabric.jar")]:
    if fname in present_files or title in present_titles:
        fail(f"1.4.0 removed mod is still in the pack: {title} ({fname})")
if not any(("addon" in x or "library" in x or "big cut" in x) for x in fails):
    ok("addons and their libraries are back; the 5 big cuts and the 3 mods cut in 1.4.0 stay out")

# ------------------------------------------------------------------ 9/10: LevelZ data + data mod jar
src = os.path.join(ROOT, "data-mod", "src")
rest = json.load(open(os.path.join(src, "data", "levelz", "restriction", "axolochismp.json")))
skills = json.load(open(os.path.join(src, "data", "levelz", "skill", "axolochismp_skills.json")))
seen_items = {}
bands = collections.Counter()
for key, entry in rest.items():
    if not isinstance(entry, dict) or "skills" not in entry or "items" not in entry:
        fail(f"restriction {key} missing skills/items")
        continue
    if not isinstance(entry.get("replace"), bool):
        fail(f"restriction {key} missing replace flag")
    if not entry["skills"]:
        fail(f"restriction {key} has no skill requirement")
    for sk, lvl in entry["skills"].items():
        if sk not in SKILLS:
            fail(f"restriction {key} uses unknown LevelZ skill {sk}")
        if not isinstance(lvl, int) or lvl < 1 or lvl > 100:
            fail(f"restriction {key} has invalid level {lvl}")
        bands["early (1-20)" if lvl <= 20 else "mid (20-40)" if lvl <= 40 else "high (40-60)" if lvl <= 60 else "endgame (60+)"] += 1
    for it in entry["items"]:
        if not item_exists(it):
            fail(f"restriction {key} uses unknown item {it}")
        if it in seen_items:
            fail(f"item {it} is in two restrictions ({seen_items[it]} and {key})")
        seen_items[it] = key
    if len(entry["items"]) != len(set(entry["items"])):
        fail(f"restriction {key} lists an item twice")
if set(skills) != SKILLS:
    fail("skill override does not cover the 12 default skills")
if any(v.get("level") != 100 or not v.get("replace") for v in skills.values()):
    fail("skill override must set replace=true and level=100")
if "endrem:cryptic_eye" not in seen_items or "iceandfire_fabric:dragonsteel_fire_sword" not in seen_items:
    fail("expected key items missing from gating")
for ns, expect in (("archers", {"archery", "defense", "melee"}), ("rogues", {"melee", "defense", "magic"}), ("jewelry", {"magic"})):
    sk = {list(e["skills"])[0] for e in rest.values() for it in e["items"] if it.startswith(ns + ":")}
    lvls = {l for e in rest.values() for sk2, l in e["skills"].items() for it in e["items"] if it.startswith(ns + ":")}
    if not sk or not sk <= expect or not lvls or min(lvls) < 20 or max(lvls) > 40:
        fail(f"LevelZ gating for {ns} items must sit in the 20-40 band on {sorted(expect)}, found skills {sorted(sk)} levels {sorted(lvls)}")
if rest.get("magic_20_eye_ledger_boss", {}).get("items") != ["endrem:lost_eye"]:
    fail("Lost Eye must be gated at Magic 20 (group magic_20_eye_ledger_boss)")
bp_group = next((v for v in rest.values() if "travelersbackpack:standard" in v.get("items", [])), None)
if not bp_group:
    fail("Traveler's Backpack is not gated at all")
else:
    bp_lvl = list(bp_group["skills"].values())[0]
    if bp_lvl > 5:
        fail(f"Traveler's Backpack gating at level {bp_lvl} blocks the early backpack recipe (start points = 5)")
    if bp_group.get("items") != ["travelersbackpack:standard"]:
        fail("Traveler's Backpack gating must only cover travelersbackpack:standard")
if not any("restriction" in x or "skill" in x or "item" in x for x in fails):
    ok(f"LevelZ gating: {len(seen_items)} items in {len(rest)} restriction groups; bands {dict(bands)}; skill cap 100")

# Lost Eye loot + boss drop data (v1.1.0)
LOOT_OVERRIDE = "data/endrem/loot_table/minecraft/chests/abandoned_mineshaft.json"
ADV = "data/axolochismp_data/advancement/lost_eye_illusioner.json"
FUNC = "data/axolochismp_data/function/lost_eye_drop.mcfunction"
try:
    lt = json.load(open(os.path.join(src, *LOOT_OVERRIDE.split("/"))))
    if lt.get("pools") != []:
        fail("End Remastered chest loot override must be an empty table (pools: [])")
except Exception as e:
    fail(f"loot override missing or invalid: {e}")
try:
    adv = json.load(open(os.path.join(src, *ADV.split("/"))))
    crit = adv["criteria"]["killed_illusioner"]
    cond = crit["conditions"]["entity"]
    if crit.get("trigger") != "minecraft:player_killed_entity":
        fail("Lost Eye advancement trigger is not player_killed_entity")
    if cond.get("predicate", {}).get("minecraft:entity_type") != "illusioner:illusioner":
        fail("Lost Eye advancement does not target illusioner:illusioner")
    if adv.get("rewards", {}).get("function") != "axolochismp_data:lost_eye_drop":
        fail("Lost Eye advancement does not run axolochismp_data:lost_eye_drop")
except Exception as e:
    fail(f"Lost Eye advancement missing or invalid: {e}")
func_txt = open(os.path.join(src, *FUNC.split("/"))).read() if os.path.exists(os.path.join(src, *FUNC.split("/"))) else ""
if "give @s endrem:lost_eye 1" not in func_txt:
    fail("Lost Eye function does not give endrem:lost_eye to the killer")
if not entity_exists("illusioner:illusioner"):
    fail("illusioner:illusioner is not in the entity index")

jar = os.path.join(ROOT, LOCK["data_mod"]["path"])
if not os.path.exists(jar):
    fail(f"missing {LOCK['data_mod']['path']}")
else:
    with zipfile.ZipFile(jar) as z:
        names = set(z.namelist())
        for need in ("fabric.mod.json", "data/levelz/restriction/axolochismp.json", "data/levelz/skill/axolochismp_skills.json",
                     LOOT_OVERRIDE, ADV, FUNC):
            if need not in names:
                fail(f"data jar missing {need}")
        fm = json.loads(z.read("fabric.mod.json"))
        if fm.get("id") != "axolochismp_data" or fm.get("depends", {}).get("minecraft") != "26.3":
            fail("data jar fabric.mod.json invalid")
        if fm.get("version") != LOCK["data_mod"]["version"]:
            fail("data jar version does not match the lock")
        if "endrem" not in fm.get("custom", {}).get("fabric:resource_load_order", {}).get("after", []):
            fail("data jar must load its resources after endrem (fabric:resource_load_order)")
        for base, _, files in os.walk(src):
            for f in files:
                full = os.path.join(base, f)
                rel = os.path.relpath(full, src).replace(os.sep, "/")
                if rel not in names:
                    fail(f"data jar missing {rel}")
                elif z.read(rel) != open(full, "rb").read():
                    fail(f"data jar file differs from source: {rel}")
    if not any("data jar" in x for x in fails):
        ok(f"data mod jar: {LOCK['data_mod']['file']} has LevelZ data, the Lost Eye loot override, the Illusioner kill advancement + function, and loads after endrem")
dm = os.path.join(ROOT, "mods", LOCK["data_mod"]["file"] + ".pw.toml")
if os.path.exists(dm):
    h = hashlib.sha512(open(jar, "rb").read()).hexdigest()
    if h not in open(dm).read():
        fail("data mod metafile hash does not match the jar")
    if f"raw.githubusercontent.com/{LOCK['repo']}/main/data-mod/" not in open(dm).read():
        fail("data mod metafile URL is not the repo raw URL")
else:
    fail("data mod metafile missing")
if not any("data mod" in x for x in fails):
    ok("data mod metafile: hash matches jar, URL points to the repo")

# ------------------------------------------------------------------ 11/12: cache (real files)
ap = argparse.ArgumentParser()
ap.add_argument("--cache", help="folder with downloaded mod jars")
ap.add_argument("--online", action="store_true", help="probe every download URL")
args = ap.parse_args()
if args.cache:
    bad = 0
    for m in mods:
        f = m.get("file") or m["name"]
        p = os.path.join(args.cache, f)
        if not os.path.exists(p):
            fail(f"cache missing {f}")
            bad += 1
            continue
        data = open(p, "rb").read()
        if len(data) != m["size"] or hashlib.sha1(data).hexdigest() != m["sha1"] or hashlib.sha512(data).hexdigest() != m["sha512"]:
            fail(f"cache file hash/size mismatch: {f}")
            bad += 1
            continue
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                names = z.namelist()
                has_fabric = "fabric.mod.json" in names or any(n.startswith("META-INF/jars/") and n.endswith(".jar") for n in names)
                if not has_fabric:
                    fail(f"no Fabric mod json (or nested Fabric jar) in {f}")
                    bad += 1
        except zipfile.BadZipFile:
            fail(f"not a valid jar: {f}")
            bad += 1
    if not bad:
        ok(f"cache: {len(mods)}/{len(mods)} files present, sha1+sha512+size match, every jar is a Fabric mod")
    # End Remastered loot injection must target the table our data mod overrides
    er = next((m for m in mods if "endrem" in (m.get("file") or m["name"]).lower()), None)
    if er:
        with zipfile.ZipFile(os.path.join(args.cache, er.get("file") or er["name"])) as ez:
            try:
                lm = json.loads(ez.read("data/endrem/loot_modifiers/lost_eye.json"))
                injected = "data/" + lm["loot_to_inject_id"].replace(":", "/loot_table/") + ".json"
                src_tbl = json.loads(ez.read(injected))
                if injected != LOOT_OVERRIDE:
                    fail(f"Lost Eye loot injection table {injected} does not match our override {LOOT_OVERRIDE}")
                if "endrem:lost_eye" not in json.dumps(src_tbl):
                    fail("End Remastered Lost Eye table does not contain endrem:lost_eye (source changed)")
                if lm.get("loot_table_id") != "minecraft:chests/abandoned_mineshaft":
                    fail(f"Lost Eye loot injection target changed: {lm.get('loot_table_id')}")
                if not any("Lost Eye loot" in x for x in fails):
                    ok(f"Lost Eye source check: End Remastered injects endrem:lost_eye into {lm['loot_table_id']} via {injected}; our data mod overrides that exact table with an empty table")
            except KeyError as e:
                fail(f"End Remastered loot modifier file changed: missing {e}")
if args.online:
    bad = 0
    for m in mods:
        f = m.get("file") or m["name"]
        req = urllib.request.Request(m["url"], headers={"User-Agent": "AxolochiSMP-pack-check/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                if r.status != 200 or not r.read(64):
                    fail(f"online: {f} returned HTTP {r.status}")
                    bad += 1
        except Exception as e:
            fail(f"online: {f} -> {e}")
            bad += 1
    if not bad:
        ok(f"online: all {len(mods)} download URLs answered")

# ------------------------------------------------------------------ report
print("PASS")
for p in passes:
    print("  +", p)
if warns:
    print("WARN")
    for w in warns:
        print("  !", w)
print("FAIL" if fails else "NO FAILURES")
for f in fails:
    print("  x", f)
sys.exit(1 if fails else 0)

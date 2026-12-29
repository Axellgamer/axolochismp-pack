#!/usr/bin/env python3
"""Resolve approved Modrinth mods to the newest 26.3 Fabric file, plus required dependencies."""
import json, sys, time, urllib.parse, urllib.request

UA = "AxolochiSMP-pack-builder/1.0 (github.com/Axellgamer)"
MC = "26.3"
LOADER = "fabric"

# slug -> display name from modlist.txt
PICKS = {
    "antarchy": "Antarchy",
    "create-fly": "Create Fly",
    "endrem": "End Remastered",
    "farmers-delight-refabricated": "Farmer's Delight Refabricated",
    "boss-checklist": "Boss Checklist",
    "punchy-fpa": "Punchy!",
    "punchymoves": "Punchy! Moves",
    "mutant-monsters": "Mutant Monsters",
    "the-graveyard-fabric": "The Graveyard",
    "adventurez": "AdventureZ",
    "voidz": "VoidZ",
    "friends-and-foes": "Friends&Foes",
    "naturalist": "Naturalist",
    "better-combat": "Better Combat",
    "medievalweapons": "MedievalWeapons",
    "epic-knights-shields-armor-and-weapons": "Epic Knights: Shields Armor and Weapons",
    "silent-gear": "Silent Gear",
    "axes-are-weapons": "Axes Are Weapons",
    "mythic-upgrades": "Mythic Upgrades",
    "advanced-netherite": "Advanced Netherite",
    "runes": "Runes",
    "wizards": "Wizards (RPG Series)",
    "paladins-and-priests": "Paladins & Priests (RPG Series)",
    "archers": "Archers (RPG Series)",
    "rogues-and-warriors": "Rogues & Warriors (RPG Series)",
    "jewelry": "Jewelry (RPG Series)",
    "levelz": "LevelZ",
    "jobsaddon": "JobsAddon",
    "partyaddon": "PartyAddon",
    "alexs-caves-continued": "Alex's Caves Continued",
    "ati-structures-vanilla-edition": "ATi Structures - Vanilla Edition",
    "biomes-o-plenty": "Biomes O' Plenty",
    "dungeons-and-taverns": "Dungeons and Taverns",
    "towns-and-towers": "Towns and Towers",
    "moogs-voyager-structures": "MVS - Moog's Voyager Structures",
    "repurposed-structures-fabric": "Repurposed Structures - Fabric",
    "betternether": "BetterNether",
    "betterend": "BetterEnd",
    "explorers-compass": "Explorer's Compass",
    "natures-compass": "Nature's Compass",
    "waystones": "Waystones",
    "travelersbackpack": "Traveler's Backpack",
    "immersive-aircraft": "Immersive Aircraft",
    "paragliders": "Paragliders",
    "do-a-barrel-roll": "Do a Barrel Roll",
    "icys-better-horses": "Icy's Better Horses",
    "jei": "Just Enough Items (JEI)",
    "mouse-tweaks": "Mouse Tweaks",
    "appleskin": "AppleSkin",
    "betterf3": "BetterF3",
    "inventoryhudplus": "InventoryHUD+",
    "crafting-tweaks": "Crafting Tweaks",
    "easy-anvils": "Easy Anvils",
    "carry-on": "Carry On",
    "rightclickharvest": "RightClickHarvest",
    "veinminer": "VeinMiner",
    "zoomify": "Zoomify (Zoom)",
    "advancement-plaques": "Advancement Plaques",
    "legendary-tooltips": "Legendary Tooltips",
    "item-highlighter": "Item Highlighter",
    "sound-physics-remastered": "Sound Physics Remastered",
    "presence-footsteps": "Presence Footsteps",
    "ambientsounds": "AmbientSounds",
    "fallingleaves": "Falling Leaves",
    "lambdynamiclights": "LambDynamicLights - Dynamic Lights",
    "continuity": "Continuity",
    "chat-heads": "Chat Heads",
    "chefs-delight": "Chef's Delight - Farmer's Delight Villagers",
    "more-delight": "More Delight (for Farmer's Delight)",
    "ubes-delight": "Ube's Delight",
    "crate-delight": "Crate Delight",
    "rustic-delight": "Rustic Delight",
    "storage-delight": "Storage Delight",
    "inventory-particles": "Inventory Particles",
    "3d-placeable-food": "3D Placeable Food",
}

_cache = {}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode())
        except Exception:
            if attempt == 2:
                raise
            time.sleep(1.5)


def project(slug):
    if ("p", slug) not in _cache:
        _cache[("p", slug)] = get(f"https://api.modrinth.com/v2/project/{slug}")
    return _cache[("p", slug)]


def versions(slug):
    if ("v", slug) not in _cache:
        q = urllib.parse.quote(json.dumps([MC]))
        l = urllib.parse.quote(json.dumps([LOADER]))
        _cache[("v", slug)] = get(f"https://api.modrinth.com/v2/project/{slug}/version?loaders={l}&game_versions={q}")
        time.sleep(0.1)
    return _cache[("v", slug)]


def pick_version(slug, want_id=None):
    vs = versions(slug)
    if want_id:
        for v in vs:
            if v["id"] == want_id:
                return v
    if not vs:
        return None
    vs = sorted(vs, key=lambda v: v["date_published"], reverse=True)
    return vs[0]


resolved = {}   # project_id -> record
missing = []
deps_missing = {}


def add(slug, required_by, want_id=None, label=None):
    p = project(slug)
    v = pick_version(slug, want_id)
    if v is None:
        missing.append({"slug": slug, "label": label, "required_by": required_by, "note": "no 26.3 Fabric version"})
        return False
    f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
    rec = resolved.get(p["id"])
    if rec is None:
        rec = {
            "slug": p["slug"], "title": p["title"], "project_id": p["id"],
            "version_id": v["id"], "version_number": v["version_number"], "name": v["name"],
            "date_published": v["date_published"], "game_versions": v["game_versions"],
            "loaders": v["loaders"], "version_type": v["version_type"],
            "file": f["filename"], "url": f["url"], "sha512": f["hashes"]["sha512"],
            "size": f["size"], "required_by": [required_by] if required_by else ["modlist"],
            "deps": [], "label": label or p["title"],
        }
        resolved[p["id"]] = rec
        for d in v.get("dependencies", []):
            if d.get("dependency_type") != "required":
                continue
            rec["deps"].append(d)
    else:
        if required_by and required_by not in rec["required_by"]:
            rec["required_by"].append(required_by)
    return True


queue = [(slug, None, None, name) for slug, name in PICKS.items()]
seen = set()
while queue:
    slug, want_id, parent, label = queue.pop(0)
    key = (slug, want_id)
    if key in seen:
        continue
    seen.add(key)
    try:
        ok = add(slug, parent, want_id, label)
    except Exception as e:
        missing.append({"slug": slug, "label": label, "required_by": parent, "note": f"error: {e}"})
        continue
    if not ok:
        continue
    p = _cache[("p", slug)]
    rec = resolved[p["id"]]
    if parent is None and label:
        rec["label"] = label
    for d in rec["deps"]:
        pid = d.get("project_id")
        vid = d.get("version_id")
        if not pid:
            continue
        try:
            dp = get(f"https://api.modrinth.com/v2/project/{pid}")
        except Exception as e:
            deps_missing.setdefault(parent or p["slug"], []).append(f"{pid}: {e}")
            continue
        if dp["id"] in resolved:
            if p["slug"] not in resolved[dp["id"]]["required_by"]:
                resolved[dp["id"]]["required_by"].append(p["slug"])
            continue
        queue.append((dp["slug"], vid, p["slug"], dp["title"]))

out = {
    "mc": MC,
    "resolved": list(resolved.values()),
    "missing": missing,
    "deps_missing": deps_missing,
}
json.dump(out, open("/tmp/mr_resolved.json", "w"), indent=1)
print(f"resolved {len(resolved)} files; missing picks {len(missing)}; dep errors {len(deps_missing)}")
for m in missing:
    print("MISSING", json.dumps(m))
for k, v in deps_missing.items():
    print("DEPERR", k, v)
print("\n-- direct picks without 26.3 Fabric --")
for slug, name in PICKS.items():
    rec = next((r for r in resolved.values() if r["slug"] == slug), None)
    if rec is None:
        print("  NO BUILD:", name, slug)
print("\n-- all resolved --")
for r in sorted(resolved.values(), key=lambda r: r["title"].lower()):
    print(f"  {r['title']} | {r['file']} | {r['version_number']} | {r['date_published'][:10]} | {r['version_type']} | {r['size']//1024} KB")
print("\n-- non-26.3 or non-fabric or non-mr risk --")
for r in resolved.values():
    if MC not in r["game_versions"] or "fabric" not in r["loaders"]:
        print("  BAD VERSION:", r["title"], r["game_versions"], r["loaders"])

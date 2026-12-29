#!/usr/bin/env python3
"""Search Modrinth for each approved mod name and report the best 26.3 Fabric match."""
import json, sys, time, urllib.parse, urllib.request

NAMES = """Antarchy
Create Fly
End Remastered
Farmer's Delight Refabricated
Boss Checklist
Punchy!
Bosses of Mass Destruction
Mutant Monsters
The Graveyard
AdventureZ
VoidZ
Friends&Foes
Naturalist
Better Combat
MedievalWeapons
Epic Knights
Silent Gear
Axes Are Weapons
Mythic Upgrades
Advanced Netherite
Runes
Wizards
Paladins & Priests
Archers
Rogues & Warriors
Jewelry
LevelZ
JobsAddon
PartyAddon
Alex's Caves Continued
ATi Structures
Biomes O' Plenty
Dungeons and Taverns
Towns and Towers
Moog's Voyager Structures
Repurposed Structures
Better Nether
Better End
Explorer's Compass
Nature's Compass
Waystones
Traveler's Backpack
Immersive Aircraft
Paragliders
Do a Barrel Roll
Icy's Better Horses
JEI
Mouse Tweaks
AppleSkin
BetterF3
Inventory HUD+
Crafting Tweaks
Easy Anvils
Carry On
RightClickHarvest
VeinMiner
Zoomify
Advancement Plaques
Legendary Tooltips
Item Highlighter
Sound Physics Remastered
Presence Footsteps
AmbientSounds
Falling Leaves
LambDynamicLights
Continuity
Chat Heads
Chef's Delight
More Delight
Ube's Delight
Crate Delight
Rustic Delight
Storage Delight
Inventory Particles
3D Placeable Food""".split("\n")

UA = "AxolochiSMP-pack-builder/1.0 (github.com/Axellgamer)"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


out = {}
for name in NAMES:
    q = urllib.parse.quote(name)
    facets = urllib.parse.quote(json.dumps([["versions:26.3"], ["categories:fabric"], ["project_type:mod"]]))
    url = f"https://api.modrinth.com/v2/search?query={q}&facets={facets}&limit=8&index=relevance"
    try:
        res = get(url)
    except Exception as e:
        print(f"ERR {name}: {e}")
        out[name] = []
        continue
    hits = [(h["slug"], h["title"], h["downloads"]) for h in res["hits"]]
    out[name] = hits
    print(f"## {name}")
    for slug, title, dl in hits[:5]:
        print(f"   {slug} | {title} | {dl}")
    time.sleep(0.15)

json.dump(out, open("/tmp/mr_search.json", "w"), indent=1)

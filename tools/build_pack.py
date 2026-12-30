#!/usr/bin/env python3
"""Build packwiz files (pack.toml, mods/*.pw.toml, index.toml) and dist/axolochismp-<ver>.mrpack.

Inputs:
  /tmp/all_mods.json   resolved Modrinth + CurseForge picks (see tools/mods.lock.json)
  /tmp/analysis.json   per-jar mod metadata (env, mod ids, depends)
  /tmp/mods/*.jar      downloaded jars (for sha1/sha512 and size)
"""
import json, os, hashlib, zipfile, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_VERSION = "1.4.0"
MC = "26.3"
FABRIC = "0.20.1"
JAVA = "25"
PACK_NAME = "AxolochiSMP"
AUTHOR = "Axellgamer"
REPO = "Axellgamer/axolochismp-pack"
DATA_MOD_VERSION = "1.3.0"
DATA_MOD_FILE = f"axolochismp-data-1.3.0.jar"

EXCLUDED = [
    {"name": "Silent Gear", "source": "Modrinth (silent-gear)", "reason": "No 26.3 Fabric build. The 26.3 and 26.4 files are NeoForge only."},
    {"name": "Paragliders", "source": "Modrinth (paragliders)", "reason": "No 26.3 Fabric build. The 26.3 file is NeoForge only."},
]

# Cut in 1.1.0 to make the pack lighter (no performance mods added).
REMOVED_IN_1_1 = [
    {"name": "Alex's Caves Continued", "file": "alexscaves-1.1.3-fabric+26.3.jar", "reason": "Content cut for RAM (72.4 MB of cave biomes and mobs)."},
    {"name": "BetterEnd", "file": "better-end-26.303.0-fabric.jar", "reason": "Content cut for RAM (90.9 MB of End biomes). Better Nether stays."},
    {"name": "Create Fly", "file": "create-fly-26.3-6.0.9-3.jar", "reason": "Content cut for RAM. Create is not needed by the rest of the pack."},
    {"name": "Repurposed Structures - Fabric", "file": "repurposed_structures-7.8.6+26.3-fabric.jar", "reason": "Content cut for RAM. Dungeons and Taverns, ATi Structures, and MVS stay."},
    {"name": "Towns and Towers", "file": "t_and_t-fabric-neoforge-1.13.13.jar", "reason": "Content cut for RAM (many extra village and tower pieces)."},
    {"name": "Storage Delight", "file": "storagedelight-26.10.05-26.3-fabric.jar", "reason": "Content cut for RAM. Farmer's Delight, Chef's Delight, More Delight, and Ube's Delight stay."},
    {"name": "Crate Delight", "file": "cratedelight-26.12.22-26.3-fabric.jar", "reason": "Content cut for RAM."},
    {"name": "Rustic Delight", "file": "rusticdelight-fabric-26.3-1.7.0.jar", "reason": "Content cut for RAM."},
    {"name": "Archers (RPG Series)", "file": "archers-fabric-3.1.4+26.3.jar", "reason": "Content cut for RAM. Wizards and Paladins & Priests stay."},
    {"name": "Rogues & Warriors (RPG Series)", "file": "rogues-fabric-3.1.4.1+26.3.jar", "reason": "Content cut for RAM. Wizards and Paladins & Priests stay."},
    {"name": "Jewelry (RPG Series)", "file": "jewelry-fabric-2.5.2+26.3.jar", "reason": "Content cut for RAM. Wizards and Paladins & Priests stay."},
    {"name": "Bundle API", "file": "bundle-api-fabric-5.0.0+26.3.jar", "reason": "Library: Runes bundles its own copy; no other mod needs the top-level jar."},
    {"name": "CodxLib", "file": "codxlib-1.6.1-fabric+26.3.jar", "reason": "Library: only Alex's Caves Continued needed it."},
    {"name": "Cristel Lib", "file": "cristellib-fabric-26.3-3.1.13.jar", "reason": "Library: only Towns and Towers needed it."},
    {"name": "Ranged Weapon API", "file": "ranged_weapon_api-fabric-4.0.0+26.3.jar", "reason": "Library: only Archers needed it."},
    {"name": "Trinkets Updated", "file": "trinkets-4.2.1+26.3.jar", "reason": "Library: only Jewelry needed it."},
]

# Restored in 1.2.0 with the addons. CodxLib and Cristel Lib stay out because only the big cuts need them.
RESTORED_IN_1_2 = [
    "Storage Delight", "Crate Delight", "Rustic Delight", "Archers (RPG Series)",
    "Rogues & Warriors (RPG Series)", "Jewelry (RPG Series)",
    "Bundle API", "Ranged Weapon API", "Trinkets Updated",
]
REMOVED_IN_1_2 = [x for x in REMOVED_IN_1_1 if x["name"] not in RESTORED_IN_1_2]

# Cut in 1.4.0 for phone lag: ambient sounds and Mutant Monsters.
REMOVED_IN_1_4 = [
    {"name": "AmbientSounds", "file": "AmbientSounds_FABRIC_v6.3.11_mc26.3.jar", "reason": "Ambient sound effects removed for phone performance."},
    {"name": "CreativeCore", "file": "CreativeCore_FABRIC_v2.14.25_mc26.3.jar", "reason": "Library: only AmbientSounds needed it."},
    {"name": "Mutant Monsters", "file": "mutantmonsters-v26.3.4-mc26.3.x+fabric.jar", "reason": "Heavy Mutant mobs removed for phone lag and mob spawn load."},
]

mods = json.load(open("/tmp/all_mods.json"))["mods"]
analysis = json.load(open("/tmp/analysis.json"))
index = analysis["index"]
CACHE = "/tmp/mods"

def hashes(path):
    out = {}
    for algo in ("sha1", "sha512"):
        h = hashlib.new(algo)
        with open(path, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        out[algo] = h.hexdigest()
    return out

records = []
for j in mods:
    path = os.path.join(CACHE, j["name"])
    hs = hashes(path)
    if j.get("sha512") and hs["sha512"] != j["sha512"]:
        raise SystemExit(f"sha512 mismatch for {j['name']}")
    if j.get("sha1") and hs["sha1"] != j["sha1"]:
        raise SystemExit(f"sha1 mismatch for {j['name']}")
    rec = dict(j)
    rec["sha512"] = hs["sha512"]
    rec["sha1"] = hs["sha1"]
    rec["size"] = os.path.getsize(path)
    ai = index.get(j["name"], {})
    rec["env"] = ai.get("env") or "*"
    rec["side"] = "client" if rec["env"] == "client" else ("server" if rec["env"] == "server" else "both")
    prov = sorted({m for m, places in analysis.get("provided", {}).items() if any(f == j["name"] for f, _ in places)})
    nested = sorted(set(ai.get("nested_ids", [])))
    top_ids = sorted(set(ai.get("modids", [])) - set(nested))
    rec["modids"] = sorted(set(ai.get("modids", [])) | set(prov))
    rec["top_ids"] = top_ids
    rec["nested_ids"] = nested
    rec["depends"] = ai.get("depends", {})
    records.append(rec)

# deterministic order: direct picks + libraries + CF by title
records.sort(key=lambda r: (r["title"].lower(), r["file"] if "file" in r else r["name"]))

lock = {
    "pack": PACK_NAME,
    "version": PACK_VERSION,
    "repo": REPO,
    "minecraft": MC,
    "fabric_loader": FABRIC,
    "java": JAVA,
    "data_mod": {"file": DATA_MOD_FILE, "version": DATA_MOD_VERSION,
                 "path": f"data-mod/{DATA_MOD_FILE}", "side": "both"},
    "excluded": EXCLUDED,
    "removed_in_1_1": REMOVED_IN_1_1,
    "restored_in_1_2": RESTORED_IN_1_2,
    "removed_in_1_2": REMOVED_IN_1_2,
    "removed_in_1_4": REMOVED_IN_1_4,
    "mods": records,
}
os.makedirs(os.path.join(ROOT, "tools"), exist_ok=True)
json.dump(lock, open(os.path.join(ROOT, "tools", "mods.lock.json"), "w"), indent=1)


def toml_str(s):
    return json.dumps(s)

def slugify(title, filename):
    base = filename
    for ext in (".jar", ".zip"):
        if base.endswith(ext):
            base = base[: -len(ext)]
    base = "".join(c if c.isalnum() or c in "-_." else "_" for c in base).lower()
    return base


# ---------------------------------------------------------------- mods/*.pw.toml
mods_dir = os.path.join(ROOT, "mods")
os.makedirs(mods_dir, exist_ok=True)
for f in os.listdir(mods_dir):
    if f.endswith(".pw.toml"):
        os.remove(os.path.join(mods_dir, f))

seen_names = set()
manifest_entries = []   # for mrpack files[]
for r in records:
    fname = r.get("file") or r["name"]
    if fname in seen_names:
        raise SystemExit(f"duplicate filename {fname}")
    seen_names.add(fname)
    pw = os.path.join(mods_dir, fname + ".pw.toml")
    mode = "metadata:curseforge" if r["src"] == "curseforge" else "metadata:modrinth"
    lines = [
        f"name = {toml_str(r['title'])}",
        f"filename = {toml_str(fname)}",
        f"side = {toml_str(r['side'])}",
        "",
        "[download]",
    ]
    if r["src"] == "curseforge":
        lines.append('hash-format = "sha1"')
        lines.append(f"hash = {toml_str(r['sha1'])}")
    else:
        lines.append('hash-format = "sha512"')
        lines.append(f"hash = {toml_str(r['sha512'])}")
    lines.append(f"url = {toml_str(r['url'])}")
    lines.append(f"mode = {toml_str(mode)}")
    lines.append("")
    if r["src"] == "curseforge":
        lines += ["[update.curseforge]", f"file-id = {r['file_id']}", f"project-id = {r['project']}"]
    else:
        lines += ["[update.modrinth]", f"mod-id = {toml_str(r['project_id'])}", f"version = {toml_str(r['version_id'])}"]
    open(pw, "w").write("\n".join(lines) + "\n")
    env = {"client": "required", "server": "unsupported"} if r["side"] == "client" else (
        {"client": "unsupported", "server": "required"} if r["side"] == "server" else
        {"client": "required", "server": "required"})
    manifest_entries.append({
        "path": f"mods/{fname}",
        "hashes": {"sha1": r["sha1"], "sha512": r["sha512"]},
        "env": env,
        "downloads": [r["url"]],
        "fileSize": r["size"],
    })

# ---------------------------------------------------------------- data mod metafile
data_jar = os.path.join(ROOT, "data-mod", DATA_MOD_FILE)
dh = hashes(data_jar)
data_raw_url = f"https://raw.githubusercontent.com/{REPO}/main/data-mod/{DATA_MOD_FILE}"
open(os.path.join(mods_dir, DATA_MOD_FILE + ".pw.toml"), "w").write("\n".join([
    'name = "AxolochiSMP Data (LevelZ gating)"',
    f"filename = {toml_str(DATA_MOD_FILE)}",
    'side = "both"',
    "",
    "[download]",
    'hash-format = "sha512"',
    f"hash = {toml_str(dh['sha512'])}",
    f"url = {toml_str(data_raw_url)}",
]) + "\n")

# ---------------------------------------------------------------- config/levelz.json5
os.makedirs(os.path.join(ROOT, "config"), exist_ok=True)
open(os.path.join(ROOT, "config", "levelz.json5"), "w").write("""{
  // LevelZ config for AxolochiSMP (Fabric 26.3).
  // Skill max levels are raised to 100 by the data pack in axolochismp-data-1.3.0.jar,
  // so the 60+ endgame requirements are reachable.

  // Keep the built-in vanilla restrictions and add the pack restrictions.
  "restrictions": true,
  "defaultRestrictions": true,

  // Level curve settings.
  "startPoints": 5,
  "pointsPerLevel": 3,
  "overallMaxLevel": 0,

  // Anti-farm settings stay on.
  "disableMobFarms": true,
  "mobKillCount": 6
}
""")

# ---------------------------------------------------------------- index.toml
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def sha256_text(data):
    return hashlib.sha256(data).hexdigest()

skip_dirs = {".git", "dist", "data-mod", "tools", "docs", ".github"}
index_files = []
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in skip_dirs]
    for f in files:
        full = os.path.join(base, f)
        rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
        if rel in ("pack.toml", "index.toml", "README.md") or rel.startswith("mods/") and not rel.endswith(".pw.toml"):
            continue
        if rel.endswith(".pw.toml"):
            index_files.append((rel, sha256_file(full), True))
        elif rel.startswith("config/"):
            index_files.append((rel, sha256_file(full), False))

idx_lines = ['hash-format = "sha256"', ""]
for rel, h, meta in sorted(index_files):
    idx_lines.append("[[files]]")
    idx_lines.append(f"file = {toml_str(rel)}")
    idx_lines.append(f"hash = {toml_str(h)}")
    if meta:
        idx_lines.append("metafile = true")
    idx_lines.append("")
index_content = "\n".join(idx_lines)
open(os.path.join(ROOT, "index.toml"), "w").write(index_content)

# ---------------------------------------------------------------- pack.toml
pack_toml = f"""name = {toml_str(PACK_NAME)}
author = {toml_str(AUTHOR)}
version = {toml_str(PACK_VERSION)}
pack-format = "packwiz:1.1.0"

[index]
file = "index.toml"
hash-format = "sha256"
hash = {toml_str(sha256_text(index_content.encode()))}

[versions]
minecraft = {toml_str(MC)}
fabric = {toml_str(FABRIC)}
java = {toml_str(JAVA)}
"""
open(os.path.join(ROOT, "pack.toml"), "w").write(pack_toml)

# ---------------------------------------------------------------- .mrpack
dist = os.path.join(ROOT, "dist")
os.makedirs(dist, exist_ok=True)
mrpack_path = os.path.join(dist, f"axolochismp-{PACK_VERSION}.mrpack")
mr_index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": PACK_VERSION,
    "name": PACK_NAME,
    "summary": f"AxolochiSMP modpack for Minecraft 26.3 (Fabric). {len(records) + 1} mods, LevelZ gating, The Illusioner, and the Waybound Guild Journal.",
    "files": manifest_entries,
    "dependencies": {"minecraft": MC, "fabric-loader": FABRIC},
}
overrides = []
for base, _, files in os.walk(os.path.join(ROOT, "config")):
    for f in sorted(files):
        full = os.path.join(base, f)
        rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
        overrides.append((rel, full))
overrides.sort()
overrides.append((f"mods/{DATA_MOD_FILE}", data_jar))
with zipfile.ZipFile(mrpack_path, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("modrinth.index.json", json.dumps(mr_index, indent=2))
    for arc, full in overrides:
        z.write(full, "overrides/" + arc)
    z.write(os.path.join(ROOT, "README.md"), "overrides/README-axolochismp.txt") if os.path.exists(os.path.join(ROOT, "README.md")) else None

print("packwiz mods:", len(records), "+ data mod 1")
print("index files:", len(index_files))
print("mrpack:", mrpack_path, os.path.getsize(mrpack_path), "bytes;", len(manifest_entries), "remote files")

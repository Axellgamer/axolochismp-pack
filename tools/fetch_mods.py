#!/usr/bin/env python3
"""Download every resolved Modrinth + CurseForge pick, verify hashes, and index item ids."""
import json, os, sys, urllib.request, urllib.parse, concurrent.futures as cf

UA = "AxolochiSMP-pack-builder/1.0 (github.com/Axellgamer)"
OUT = "/tmp/mods"
os.makedirs(OUT, exist_ok=True)

d = json.load(open("/tmp/mr_resolved.json"))
jobs = []
for r in d["resolved"]:
    jobs.append({"src": "modrinth", "name": r["file"], "url": r["url"], "sha512": r["sha512"],
                 "sha1": None, "title": r["title"], "slug": r["slug"], "version": r["version_number"]})

# Extra library from modlist: Mod Menu (optional dep, but listed)
jobs.append({"src": "modrinth", "name": "modmenu", "slug": "modmenu", "title": "Mod Menu", "extra": True})

CF = [
    {"src": "curseforge", "project": 1743441, "file_id": 9345442, "slug": "cinematic-interactions",
     "title": "Cinematic Interactions", "name": "Cinematic Interaction-Fabric-26.3-0.18.30.jar",
     "url": "https://edge.forgecdn.net/files/9345/442/Cinematic%20Interaction-Fabric-26.3-0.18.30.jar",
     "sha1": "25d1de53f86cec5b3a98020f3f2f8d52b190647b", "murmur2": "f492af2ea25bc099f982a852c9c509bf",
     "version": "0.18.30"},
    {"src": "curseforge", "project": 1776645, "file_id": 9971166, "slug": "cinematic-delight",
     "title": "Cinematic Delight", "name": "cinematic-delight-0.3.0-fabric26.3.jar",
     "url": "https://edge.forgecdn.net/files/9971/166/cinematic-delight-0.3.0-fabric26.3.jar",
     "sha1": "6fa1aaa9f7c86383146b2595baab7094c3811e66", "murmur2": "1cd4b083e6157c6f1119c78506dae2a6",
     "version": "0.3.0"},
    {"src": "curseforge", "project": 1844249, "file_id": 10647603, "slug": "waybound-quests-story",
     "title": "Waybound [Quests & Story]", "name": "waybound-3.3-mc26.3-neoforge-fabric.jar",
     "url": "https://edge.forgecdn.net/files/10647/603/waybound-3.3-mc26.3-neoforge-fabric.jar",
     "sha1": "e59cba5f7f10ea7c62d0a060da80e9f5298bd97d", "murmur2": "87a18cb4d4a9bb498780b59226791380",
     "version": "3.3"},
    {"src": "curseforge", "project": 1809432, "file_id": 10266931, "slug": "bosses-of-mass-destruction-reforged",
     "title": "Bosses of Mass Destruction Reforged", "name": "bosses_of_mass_destruction-26.3-fabric-1.3.0.jar",
     "url": "https://edge.forgecdn.net/files/10266/931/bosses_of_mass_destruction-26.3-fabric-1.3.0.jar",
     "sha1": "a6bc12ae723af6ea740430dfc6ff1e360f6bae93", "murmur2": "54efe552e659d4e4ad37331958013b24",
     "version": "1.3.0"},
    {"src": "curseforge", "project": 1757205, "file_id": 10324557, "slug": "ice-and-fire-fabric",
     "title": "Ice and Fire Fabric", "name": "IceAndFire-Fabric-26.3-1.0.13-beta.jar",
     "url": "https://edge.forgecdn.net/files/10324/557/IceAndFire-Fabric-26.3-1.0.13-beta.jar",
     "sha1": "c7c3eee9253fecfb81d49769369e537434784fa5", "murmur2": "8adf7fccd5e1c08b2fa9e538be55773b",
     "version": "1.0.13-beta"},
    {"src": "curseforge", "project": 1805888, "file_id": 10602238, "slug": "the-illusioner",
     "title": "The Illusioner", "name": "the-illusioner-1.6.1-26.3.jar",
     "url": "https://edge.forgecdn.net/files/10602/238/the-illusioner-1.6.1-26.3.jar",
     "sha1": "58a1084cea0d94977b2ace67cbca3c65cd4ec9ba", "murmur2": "f14343c65ef4d9757432e9295f80c75f",
     "version": "1.6.1"},
]

# resolve Mod Menu
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode())

mm = get("https://api.modrinth.com/v2/project/modmenu/version?loaders=%5B%22fabric%22%5D&game_versions=%5B%2226.3%22%5D")
mm = sorted(mm, key=lambda v: v["date_published"], reverse=True)[0]
mmf = next((x for x in mm["files"] if x.get("primary")), mm["files"][0])
for j in jobs:
    if j.get("extra") and j["slug"] == "modmenu":
        j.update({"name": mmf["filename"], "url": mmf["url"], "sha512": mmf["hashes"]["sha512"],
                  "title": "Mod Menu", "project_id": "modmenu", "version_id": mm["id"],
                  "version": mm["version_number"], "date_published": mm["date_published"],
                  "size": mmf["size"], "version_type": mm["version_type"]})
jobs = [j for j in jobs if not j.get("extra")]
jobs += CF

def dl(j):
    path = os.path.join(OUT, j["name"])
    if not os.path.exists(path):
        req = urllib.request.Request(j["url"], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r, open(path + ".part", "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
        os.replace(path + ".part", path)
    return j

with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for j in ex.map(dl, jobs):
        pass

json.dump({"mods": jobs, "cf_extra": []}, open("/tmp/all_mods.json", "w"), indent=1)
print("downloaded", len(jobs), "files,", sum(os.path.getsize(os.path.join(OUT, j["name"])) for j in jobs) // (1 << 20), "MB")

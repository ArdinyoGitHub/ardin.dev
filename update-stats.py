"""Refresh stats.json with public download counts. The daily workflow runs this before build.py.

A count that cannot be read keeps its old value and date; build.py hides it once it is a week old.
"""
import datetime
import json
import pathlib
import time
import urllib.request

HERE = pathlib.Path(__file__).parent
FILE = HERE / "stats.json"
UA = {"User-Agent": "ArdinyoGitHub/ardin.dev", "Content-Type": "application/json"}


def get(url, body=None):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA, data=body and json.dumps(body).encode())
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5)


def curseforge(project):
    try:
        return int(get(f"https://api.cfwidget.com/{project}")["downloads"]["total"])
    except Exception:
        # Backup source. It rounds from 1000 up ("1.2k").
        text = get(f"https://img.shields.io/curseforge/dt/{project}.json")["value"].lower()
        scale = {"k": 1_000, "m": 1_000_000}.get(text[-1], 1)
        return round(float(text.rstrip("km")) * scale)


def modrinth(project):
    return get(f"https://api.modrinth.com/v2/project/{project}")["downloads"]


def nexus(project):
    game, mod = project
    q = '{mods(filter:{uploader:{value:"Ardinyo",op:EQUALS}},count:50){nodes{modId downloads game{domainName}}}}'
    nodes = get("https://api.nexusmods.com/v2/graphql", {"query": q})["data"]["mods"]["nodes"]
    return next(m["downloads"] for m in nodes if str(m["modId"]) == mod and m["game"]["domainName"] == game)


SOURCES = {"curseforge": curseforge, "modrinth": modrinth, "nexus": nexus}
stats = json.loads(FILE.read_text()) if FILE.exists() else {}
today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
for p in json.loads((HERE / "projects.json").read_text()):
    if not p.get("stats"):
        continue
    try:
        stats[p["id"]] = {"downloads": sum(SOURCES[s](v) for s, v in p["stats"].items()), "date": today}
        print(p["id"], stats[p["id"]]["downloads"])
    except Exception as e:
        print(f"::warning::{p['id']}: count not refreshed ({e!r})")
FILE.write_text(json.dumps(stats, indent=1) + "\n")

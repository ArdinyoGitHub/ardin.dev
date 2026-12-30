"""Builds index.html and projects/<id>/index.html from projects.json, content/*.md and stats.json. No dependencies."""
import datetime
import json
import pathlib
import random
import re
import shutil
from html import escape as h

HERE = pathlib.Path(__file__).parent
projects = json.loads((HERE / "projects.json").read_text())
today = datetime.datetime.now(datetime.timezone.utc).date()
stats = {k: v["downloads"] for k, v in json.loads((HERE / "stats.json").read_text()).items()
         if (today - datetime.date.fromisoformat(v["date"])).days < 7}  # an old count is worse than none

# ---------- hero scene (same geometry for day and night, only the colors change) ----------
W, H = 1920, 900
rnd = random.Random(7)

FAR = [(0, 470), (90, 440), (190, 478), (330, 396), (440, 452), (560, 486), (700, 430), (820, 470), (960, 408),
       (1090, 474), (1210, 440), (1300, 480), (1440, 392), (1560, 462), (1680, 432), (1800, 476), (1920, 446)]
MID = [(0, 570), (120, 540), (260, 592), (400, 556), (560, 606), (720, 566), (880, 610), (1040, 578), (1200, 616),
       (1360, 560), (1500, 598), (1660, 552), (1800, 600), (1920, 570)]
NEAR = [(0, 664), (180, 690), (340, 656), (520, 706), (700, 716), (900, 722), (1080, 704), (1260, 716), (1440, 676),
        (1600, 700), (1760, 660), (1920, 684)]
FRONT = [(0, 790), (160, 806), (330, 780), (520, 826), (720, 838), (960, 844), (1180, 834), (1380, 812), (1560, 826),
         (1740, 786), (1920, 800)]


def y_at(line, x):
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def land(line, cls):
    return f'<path class="{cls}" d="M0 {H}' + "".join(f"L{x} {y}" for x, y in line) + f'L{W} {H}Z"/>'


def pine(x, base, s):
    """A three tier pine, like the ones in the reference."""
    d = ""
    for i, (w, top, bot) in enumerate([(0.20, 1.0, 0.62), (0.30, 0.76, 0.34), (0.40, 0.50, 0.06)]):
        d += f"M{x:.0f} {base - s * top:.0f}L{x + s * w:.0f} {base - s * bot:.0f}L{x - s * w:.0f} {base - s * bot:.0f}Z"
    return d + f"M{x - s * .05:.0f} {base - s * .1:.0f}h{s * .1:.0f}v{s * .2:.0f}h{-s * .1:.0f}Z"


def pines(line, cls, n, lo, hi, skip=()):
    d = ""
    for i in range(n):
        x = (i + rnd.uniform(0.1, 0.9)) * W / n
        if any(a < x < b for a, b in skip):
            continue
        d += pine(x, y_at(line, x) + 6, rnd.uniform(lo, hi))
    return f'<path class="{cls}" d="{d}"/>'


def block_tree(x, cls, u=12):
    """Square Minecraft tree in one of the biome colors."""
    y = round(y_at(NEAR, x)) + 4
    return (f'<g><path class="trunk" d="M{x - u / 2} {y - 4 * u}h{u}v{4 * u}h{-u}Z"/>'
            f'<path class="{cls}" d="M{x - 2.5 * u} {y - 5 * u}h{5 * u}v{2 * u}h{-5 * u}ZM{x - 1.5 * u} {y - 7 * u}h{3 * u}v{2 * u}h{-3 * u}Z"/></g>')


def sprite(name, label, target, x, size, line=NEAR, dy=0, extra=""):
    y = round(y_at(line, x)) - size + dy
    return (f'<a href="projects/{target}/" tabindex="-1"><title>{h(label)}</title>'
            f'<image href="sprites/{name}.png" x="{x - size // 2}" y="{y}" width="{size}" height="{size}" {extra}/></a>')


def city(x0, base):
    """Walled city silhouette from MCSTRAY with a few lit windows."""
    walls, lit = "", ""
    x = x0
    for w, t in [(44, 120), (36, 168), (52, 140), (40, 204), (56, 176), (36, 220), (48, 150), (44, 184), (52, 112)]:
        walls += f"M{x} {base - t}h{w}v{t + 60}h{-w}Z"
        for wy in range(base - t + 14, base - 24, 20):
            for wx in range(x + 8, x + w - 10, 14):
                if rnd.random() < 0.34:
                    lit += f"M{wx} {wy}h6v8h-6Z"
        x += w
    return f'<path class="city" d="{walls}"/><path class="lit" d="{lit}"/>'


def sign(file, label, target, x, y, size):
    """A clickable project logo on a city building."""
    return (f'<a href="projects/{target}/" tabindex="-1"><title>{h(label)}</title>'
            f'<image href="logos/{file}" x="{x}" y="{y}" width="{size}" height="{size}" style="image-rendering:auto"/></a>')


def cloud(x, y, u=16):
    return f"M{x} {y}h{9 * u}v{u}h{-9 * u}ZM{x + 2 * u} {y - u}h{5 * u}v{u}h{-5 * u}Z"


points = [(rnd.randrange(0, W), rnd.randrange(10, 420), s) for s in [2, 2, 3] * 32]
stars = "".join(f"M{x} {y}h{s}v{s}h-{s}Z" for x, y, s in points if not (640 < x < 1280 and y > 70))  # keep the text clear
ridge_pines = pines(MID, "mid", 46, 34, 62)
near_pines = pines(NEAR, "near", 40, 50, 92, skip=[(560, 1330)])
front_pines = pines(FRONT, "front", 30, 80, 150, skip=[(500, 1420)])
trees = "".join(block_tree(x, c) for x, c in [
    (236, "violet"), (300, "violet"), (420, "midas"), (486, "midas"), (610, "emerald"), (1256, "allay"),
    (1322, "allay"), (1500, "crimson"), (1566, "crimson"), (1690, "violet"), (1752, "midas")])


def scene(kind):
    day = kind == "day"
    sky = (f'<path class="sun" d="M276 130h108v108h-108Z"/><path class="cloud" d="{cloud(520, 130)}{cloud(1180, 90)}{cloud(1560, 210)}{cloud(60, 330, 12)}"/>'
           if day else f'<path class="star" d="{stars}"/><path class="moon" d="M1540 130h84v84h-84Z"/><path class="crater" d="M1561 151h21v21h-21ZM1592 182h14v14h-14Z"/>')
    behind = "" if day else (city(1290, 600) + sign("straycat.svg", "Straycat", "straycat", 1466, 436, 48)
                              + sign("displaytube.webp", "DisplayTube", "displaytube", 1374, 470, 44))
    if day:
        things = (sprite("sandwich", "Sandwich, from Ardinyo's Dishes", "dishes", 540, 56, dy=10)
                  + '<path class="lake" d="M690 752L760 734H930L990 752L930 776H750Z"/>'
                  + sprite("peeper", "Peeper, from MCNAUTICA", "mcnautica", 830, 60, dy=26)
                  + sprite("cake", "Carrot cake, from Ardinyo's Dishes", "dishes", 1120, 56, dy=20)
                  + sprite("receiver", "Distress receiver, from MCSTRAY", "mcstray", 1410, 56, dy=6))
    else:
        things = (sprite("green_crystal", "Time crystal, from The Artifacts", "artifacts", 1010, 64, dy=10)
                  + sprite("pink_crystal", "Charm crystal, from The Artifacts", "artifacts", 1080, 64, dy=10)
                  + sprite("portal", "Portal, from MCHOL", "mchol", 1190, 72, dy=8)
                  + sprite("argent", "Argent energy, from ARDOOM", "ardoom", 1430, 48, dy=8)
                  + sprite("ion_cube", "Ion cube, from MCNAUTICA", "mcnautica", 830, 48, dy=8)
                  + sprite("kyanite", "Kyanite, from MCNAUTICA", "mcnautica", 540, 56, dy=10))
    return (f'<svg class="scene" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
            f'{sky}{land(FAR, "far")}{behind}{ridge_pines}{land(MID, "mid")}{near_pines}{land(NEAR, "near")}'
            f'{trees}{things}{front_pines}{land(FRONT, "front")}</svg>')


# ---------- projects ----------
def meta(p):
    n = stats.get(p["id"])
    return h(p["kind"]) + (f" · {n:,} downloads" if n else "")


def art(p, root, wide=False):
    """Banner, logo or plain name on the project's scratch-paper background (see scratch.py)."""
    if p.get("logo"):
        kind, file = p["logo"]
        inner = f'<img class="{kind}" src="{root}logos/{file}" alt="">'
    else:
        inner = f'<span class="wordmark" aria-hidden="true">{h(p["name"])}</span>'
    size = "-wide" if wide else ""
    return f'<div class="art"><img class="paper" src="{root}bg/{p["id"]}{size}.webp" alt="">{inner}</div>'


def card(p, clone=False):
    extra = ' aria-hidden="true" data-clone' if clone else ""
    tab = ' tabindex="-1"' if clone else ""
    return (f'<li{extra}><a class="card" href="projects/{p["id"]}/"{tab}>{art(p, "")}<h3>{h(p["name"])}</h3>'
            f'<p class="meta">{meta(p)}</p><p class="text">{h(p["text"])}</p></a></li>')


def category(cid, title):
    ps = [p for p in projects if p["category"] == cid]
    # Each half of the strip must be wider than the screen, so short lists repeat.
    reps = -(-12 // len(ps))
    first = "".join(card(p) for p in ps)
    copies = "".join(card(p, True) for p in ps)
    return (f'<section id="{cid}" class="category"><h2><button type="button" aria-expanded="false" aria-controls="{cid}-list">'
            f'<span>{title}</span><span class="hint" data-open="Close" data-closed="Show all {len(ps)}">Show all {len(ps)}</span></button></h2>'
            f'<div class="strip"><ul id="{cid}-list" class="track" style="--n:{len(ps) * reps}">{first}{copies * (2 * reps - 1)}</ul></div></section>')


def inline(s):
    s = h(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)


def markdown(text):
    """The small subset used in content/: headings, lists, paragraphs."""
    out, para, items = [], [], []

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in text.splitlines():
        if m := re.match(r"(#{2,3}) (.+)", line):
            flush()
            out.append(f"<h{len(m[1])}>{inline(m[2])}</h{len(m[1])}>")
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:])
        elif not line.strip():
            flush()
        else:
            if items:
                flush()
            para.append(line.strip())
    flush()
    return "".join(out)


def project_page(p, prev, nxt):
    root = "../../"
    shots = "".join(f'<figure><img src="{root}img/{f}.webp" alt="{h(t)}" loading="lazy"><figcaption>{h(t)}</figcaption></figure>'
                    for f, t in p["shots"])
    items = "".join(f'<li><img src="{root}sprites/{s}.png" width="32" height="32" alt="">{h(t)}</li>' for s, t in p["items"])
    btns = "".join(f'<a class="btn{" primary" if i == 0 else ""}" href="{h(u)}">{h(k)}</a>' for i, (k, u) in enumerate(p["links"].items()))
    cat = {"software": "Software projects", "mods": "Game mods"}[p["category"]]
    body = (f'<main id="top" class="wrap project"><a class="back" href="{root}#{p["category"]}">{cat}</a>{art(p, root, True)}'
            f'<div class="intro"><div><h1>{h(p["name"])}</h1><p class="meta">{meta(p)}</p></div>'
            f'<p class="lead">{h(p["text"])}</p><p class="actions">{btns}</p></div>'
            + (f'<ul class="items">{items}</ul>' if items else "")
            + (f'<div class="shots n{min(len(p["shots"]), 2)}">{shots}</div>' if shots else "")
            + f'<div class="prose">{markdown((HERE / "content" / (p["id"] + ".md")).read_text())}</div>'
            f'<nav class="pager" aria-label="More projects"><a href="../{prev["id"]}/"><span>Previous</span>{h(prev["name"])}</a>'
            f'<a href="../{nxt["id"]}/"><span>Next</span>{h(nxt["name"])}</a></nav></main>')
    return layout(root, f'{p["name"]} · ardin.dev', p["text"], body)




def layout(root, title, description, body):
    page = (HERE / "template.html").read_text()
    for key, value in {"TITLE": h(title), "DESCRIPTION": h(description), "BODY": body,
                       "DATE": f"{today.day} {today:%B %Y}", "ROOT": root}.items():
        page = page.replace("{{" + key + "}}", value)
    return page


home = (HERE / "home.html").read_text()
for key, value in {"SCENE_DAY": scene("day"), "SCENE_NIGHT": scene("night"),
                   "SOFTWARE": category("software", "Software projects"), "MODS": category("mods", "Game mods")}.items():
    home = home.replace("{{" + key + "}}", value)
(HERE / "index.html").write_text(layout("", "ardin.dev: software and game mods by Ardinyo",
                                        "Software projects and game mods by Ardinyo.", home))

shutil.rmtree(HERE / "projects", ignore_errors=True)
for cid in ("software", "mods"):
    ps = [p for p in projects if p["category"] == cid]
    for i, p in enumerate(ps):
        out = HERE / "projects" / p["id"]
        out.mkdir(parents=True)
        (out / "index.html").write_text(project_page(p, ps[i - 1], ps[(i + 1) % len(ps)]))
print("index.html and", len(projects), "project pages")

#!/usr/bin/env python3
"""Decide which experiences stand on each place page, and write place_areas.json.

    python3 tools/place_areas.py            (then tools/add_experiences.py)

1. A place in one of the walking orders (guides/near/) gets that area.
2. A place within 1.2 km of one of those gets the same area.
3. Else the nearest town with experiences ("at" in place_experiences.json):
   up to 12 km "town", up to 50 km "town:trip" (the page then says "for
   another day of your trip", never "near"). Beyond 25 km only inside the same
   prefecture (a town in another one counts as 8 km farther), and never over the sea (SEA). Around Tokyo the towns Narita and
   Kawagoe count only when close; people there are staying in Tokyo.
4. Else nothing: the page keeps its one button.
Run again when a place page is added; the scheduled job does that too.
"""
import glob, html, json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
SEA = {"awa-jinja", "nihon-ji-nokogiriyama", "hashirimizu-jinja", "tanjoji"}
FIXED = {"chikubushima-hogon-ji": "biwa", "go-o-jinja-naoshima": "takamatsu", "fujisan-hongu-sengen-taisha": "fuji:trip",
         "nihon-ji-nokogiriyama": "tokyo:trip", "hashirimizu-jinja": "kamakura:trip", "aso-jinja": "kumamoto:trip",
         "kamikura-jinja": "kumano", "kumano-hayatama-taisha": "kumano", "kumano-hongu-taisha": "kumano"}
HOME = {"kyoto": "Kyoto", "uji": "Kyoto", "tokyo": "Tokyo", "osaka": "Osaka", "nara": "Nara", "kamakura": "Kanagawa", "yokohama": "Kanagawa", "hakone": "Kanagawa",
        "kawagoe": "Saitama", "nikko": "Tochigi", "kanazawa": "Ishikawa", "koyasan": "Wakayama", "kumano": "Wakayama", "ise": "Mie", "hakata": "Fukuoka", "dazaifu": "Fukuoka",
        "miyajima": "Hiroshima", "hiroshima": "Hiroshima", "kobe": "Hyogo", "himeji": "Hyogo", "nagoya": "Aichi", "sendai": "Miyagi", "matsushima": "Miyagi", "nagano": "Nagano",
        "matsumoto": "Nagano", "fuji": "Yamanashi", "sapporo": "Hokkaido", "hakodate": "Hokkaido", "takayama": "Gifu", "nagasaki": "Nagasaki", "otsu": "Shiga", "biwa": "Shiga",
        "okayama": "Okayama", "takamatsu": "Kagawa", "matsuyama": "Ehime", "kumamoto": "Kumamoto", "takachiho": "Miyazaki", "naha": "Okinawa", "shizuoka": "Shizuoka",
        "kagoshima": "Kagoshima", "yamaguchi": "Yamaguchi", "izumo": "Shimane", "matsue": "Shimane", "narita": "Chiba"}


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0])))


def choose(s, p, region, areas, walk, at):
    """The area for a place at p, or None. Also used for the app's places (scripts/site/app_experiences.py)."""
    if s in walk: return walk[s]
    if s in FIXED: return FIXED[s]
    if s in SEA: return None
    d, n = min((km(p, at[o]), o) for o in walk)
    if d <= 1.2: return walk[n]
    for d, k in sorted((km(p, areas[k]["at"]) + (HOME[k] != region) * 8, k) for k in HOME):
        if d > 50: return None
        if (d > 25 and HOME[k] != region and k != "tokyo") or (k in ("narita", "kawagoe") and d > 15 and region != "Ibaraki"): continue
        return k if d <= 12 else k + ":trip"
    return None


def load():
    areas = json.load(open(os.path.join(HERE, "place_experiences.json"), encoding="utf-8"))["areas"]
    walks, at, region = {}, {}, {}
    for f in glob.glob(os.path.join(ROOT, "guides", "near", "*.html")):
        key = os.path.basename(f)[:-5]
        if key in areas:
            for s in re.findall(r'href="(?:\.\./)+places/([a-z0-9-]+)\.html"', open(f, encoding="utf-8").read()):
                walks.setdefault(s, set()).add(key)
    old = json.load(open(os.path.join(HERE, "place_areas.json"), encoding="utf-8"))
    for f in glob.glob(os.path.join(ROOT, "places", "*.html")):
        s, t = os.path.basename(f)[:-5], open(f, encoding="utf-8").read()
        m = re.search(r'"latitude":\s*([\d.]+),\s*"longitude":\s*([\d.]+)', t); c = re.search(r'<p class="crumbs">.*?/ <a href="\./#[a-z-]+">([^<]+)</a>', t, re.S)
        if m and c:
            at[s], region[s] = (float(m[1]), float(m[2])), html.unescape(c[1])
    walk = {s: k for s, k in old.items() if k in walks.get(s, ())}
    walk.update({s: sorted(k)[0] for s, k in walks.items() if s not in walk and s in at})
    return areas, walk, at, region


def main():
    areas, walk, at, region = load()
    out = {s: k for s in at if (k := choose(s, at[s], region[s], areas, walk, at))}
    json.dump(dict(sorted(out.items())), open(os.path.join(HERE, "place_areas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(walk), "in a walking order;", len(out), "of", len(at), "places with experiences; one button:", " ".join(sorted(set(at) - set(out))))


if __name__ == "__main__":
    main()

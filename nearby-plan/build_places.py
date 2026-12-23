#!/usr/bin/env python3
"""Build the extra shrine and temple list for GosyuinMap from OpenStreetMap (+ Wikidata).

Run on a machine with normal internet (the Mac). Standard library only.

    python3 build_places.py --current current-places.json --out out/            # notable only (recommended)
    python3 build_places.py --current current-places.json --out out/ --tier all  # every named shrine/temple

What it does
  1. For each of the 47 prefectures, asks the Overpass API for
     amenity=place_of_worship + religion=shinto|buddhist (notable tier: only those with a
     wikidata tag). One query per prefecture keeps each query small and gives the prefecture.
  2. Looks the Wikidata ids up (English label, how many Wikipedia languages have an article).
     Wikidata is CC0.
  3. Drops places already in the app (the 460 curated ones) and merges duplicates
     (a node and a way for the same shrine).
  4. Writes out/places-extra.json (ODbL, keep it a separate file from the curated data),
     out/places-extra.LICENSE.txt and out/stats.json.

Licence: data from OpenStreetMap is (c) OpenStreetMap contributors, ODbL 1.0.
The app must show "© OpenStreetMap contributors" where the data is used (credits + map
attribution line), and the extract itself must be offered under ODbL (publishing
places-extra.json on the website does that). Keep it a separate file so the curated
guides are not mixed into the ODbL database.
"""
import argparse, json, math, os, sys, time, urllib.parse, urllib.request

UA = "GosyuinMap-data-build/1.0 (https://gosyuinmap.github.io/)"
OVERPASS = "https://overpass-api.de/api/interpreter"
WIKIDATA = "https://query.wikidata.org/sparql"

PREFS = ["Hokkaido","Aomori","Iwate","Miyagi","Akita","Yamagata","Fukushima","Ibaraki","Tochigi",
 "Gunma","Saitama","Chiba","Tokyo","Kanagawa","Niigata","Toyama","Ishikawa","Fukui","Yamanashi",
 "Nagano","Gifu","Shizuoka","Aichi","Mie","Shiga","Kyoto","Osaka","Hyogo","Nara","Wakayama",
 "Tottori","Shimane","Okayama","Hiroshima","Yamaguchi","Tokushima","Kagawa","Ehime","Kochi",
 "Fukuoka","Saga","Nagasaki","Kumamoto","Oita","Miyazaki","Kagoshima","Okinawa"]

# Words that mark a sub-shrine, a hall inside a temple, a grave etc. Those are not worth a
# notification even if they have a wikidata id.
# Looked at by hand (2026-12-22). Closed to visitors (inside the Imperial Palace):
SKIP_IDS = {"Q7797685"}
# The English name is a district, a gorge or another building, not this place:
WRONG_NAME = {"Q11528768", "Q9336171", "Q97162781", "Q131925937", "Q113364471"}
SKIP_WORDS = ["摂社", "末社", "境内社", "遥拝所", "墓", "御旅所", "社務所", "納骨", "御廟", "廟所", "霊廟", "御陵", "天皇陵", "霊園"]


def http(url, data=None, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=600) as r:
                return r.read()
        except Exception as e:  # Overpass 429/504 are common: back off and retry
            wait = 30 * (i + 1)
            print(f"  retry in {wait}s: {e}", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("giving up on " + url[:80])


def overpass_pref(idx, tier, cache):
    code = f"JP-{idx:02d}"
    path = os.path.join(cache, f"osm-{code}-{tier}.json")
    if os.path.exists(path):
        return json.load(open(path))
    filt = '["wikidata"]' if tier == "notable" else '["name"]'
    q = f"""[out:json][timeout:600];
area["ISO3166-2"="{code}"]["admin_level"="4"]->.p;
nwr["amenity"="place_of_worship"]["religion"~"^(shinto|buddhist)$"]{filt}(area.p);
out center tags;"""
    raw = http(OVERPASS, urllib.parse.urlencode({"data": q}).encode())
    js = json.loads(raw)
    json.dump(js, open(path, "w"), ensure_ascii=False)
    time.sleep(5)  # be polite to the public Overpass server
    return js


def wikidata_lookup(qids, cache):
    """English label, position, number of Wikipedia languages and whether it still exists,
    400 items a query."""
    path = os.path.join(cache, "wikidata-sparql.json")
    got = json.load(open(path)) if os.path.exists(path) else {}
    todo = [q for q in qids if q not in got]
    for i in range(0, len(todo), 400):
        batch = todo[i:i + 400]
        ids = " ".join("wd:" + q for q in batch)

        def ask(query):
            js = json.loads(http(WIKIDATA + "?format=json", urllib.parse.urlencode({"query": query}).encode()))
            for b in js["results"]["bindings"]:
                row = {k: x["value"] for k, x in b.items()}
                yield got[row["i"].rsplit("/", 1)[1]], row

        for q in batch:
            got[q] = {"en": None, "langs": 0, "enwiki": False, "at": None, "closed": False}
        for item, row in ask("""SELECT ?i ?en ?at ?closed WHERE { VALUES ?i { %s }
 OPTIONAL { ?i rdfs:label ?en. FILTER(LANG(?en) = "en") }
 OPTIONAL { ?i wdt:P625 ?at } OPTIONAL { ?i wdt:P576 ?closed } }""" % ids):
            item["en"] = row.get("en")
            item["closed"] = "closed" in row
            if row.get("at", "").startswith("Point("):
                lon, lat = row["at"][6:-1].split()
                item["at"] = [float(lat), float(lon)]
        for item, row in ask("""SELECT ?i ?site WHERE { hint:Query hint:optimizer "None". VALUES ?i { %s }
 ?a schema:about ?i; schema:isPartOf ?site. FILTER(CONTAINS(STR(?site), ".wikipedia.org")) }""" % ids):
            item["langs"] += 1
            item["enwiki"] = item["enwiki"] or row["site"] == "https://en.wikipedia.org/"
        json.dump(got, open(path, "w"), ensure_ascii=False)
        time.sleep(1)
    return got


def dist_m(a, b, c, d):
    r = 6371000
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = p2 - p1, math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def english_name(tags, wd):
    for k in ("name:en",):
        if tags.get(k):
            return tags[k], "osm:name:en"
    if wd and wd.get("en"):
        return wd["en"], "wikidata"
    for k in ("name:ja-Latn", "name:ja_rm"):
        if tags.get(k):
            return tags[k], "osm:" + k
    return None, None


def build(elements_by_pref, wd, current, tier):
    seen_qid, out, dropped = {}, [], {"no_name": 0, "sub_or_grave": 0, "in_app": 0, "dupe": 0}
    # Two places can carry the same wikidata id: the one nearest to its position keeps it.
    def off(e):
        at = (wd.get(e.get("tags", {}).get("wikidata", "").split(";")[0].strip()) or {}).get("at")
        c = e if e.get("lat") else e.get("center", {})
        return dist_m(c["lat"], c["lon"], *at) if at and c.get("lat") else 1e9
    rows = sorted(((pref, e) for pref, els in elements_by_pref for e in els), key=lambda r: off(r[1]))
    for pref, elements in ((pref, [e]) for pref, e in rows):
        for e in elements:
            t = e.get("tags", {})
            lat = e.get("lat") or e.get("center", {}).get("lat")
            lon = e.get("lon") or e.get("center", {}).get("lon")
            ja = t.get("name:ja") or t.get("name")
            if not ja or lat is None:
                dropped["no_name"] += 1
                continue
            if any(w in ja for w in SKIP_WORDS) or ja.endswith(("跡", "址")):
                dropped["sub_or_grave"] += 1
                continue
            qid = (t.get("wikidata") or "").split(";")[0].strip() or None
            if qid and not qid[1:].isdigit():
                qid = None
            # already one of the 460 curated places? (same Japanese name within 400 m, or anything within 60 m)
            hit = None
            for c in current:
                d = dist_m(lat, lon, c["lat"], c["lon"])
                if d < 60 or (d < 400 and c.get("name_ja") and (c["name_ja"] in ja or ja in c["name_ja"])):
                    hit = c["slug"]
                    break
            if hit:
                dropped["in_app"] += 1
                continue
            key = qid or f"{ja}@{round(lat, 3)},{round(lon, 3)}"
            if key in seen_qid:
                dropped["dupe"] += 1
                continue
            seen_qid[key] = True
            info = wd.get(qid) if qid else None
            en, en_src = english_name(t, info)
            out.append({
                "id": f"osm-{e['type'][0]}{e['id']}",
                "name": en, "name_source": en_src, "name_ja": ja,
                "kind": "shrine" if t.get("religion") == "shinto" else "temple",
                "lat": round(lat, 6), "lon": round(lon, 6), "region": pref,
                "wikidata": qid, "wiki_langs": info["langs"] if info else 0,
                "enwiki": bool(info and info["enwiki"]),
            })
    # A wikidata tag is sometimes a general item ("Hachiman shrine") or another place with the
    # same name. Trust its English name and languages only when its own position is within 1 km;
    # the same item on places far apart is a general one.
    for p in out:
        info = wd.get(p["wikidata"]) or {}
        at = info.get("at")
        p["checked"] = bool(at) and dist_m(p["lat"], p["lon"], at[0], at[1]) <= 1000
        if not p["checked"]:
            p["wiki_langs"], p["enwiki"] = 0, False
            if p["name_source"] == "wikidata":
                p["name"], p["name_source"] = None, None
    out = [p for p in out if not (wd.get(p["wikidata"]) or {}).get("closed")]
    for p in out:
        if p["name"]:
            p["name"] = " ".join(p["name"].split())
            japanese = any("\u3040" <= c <= "\u9fff" or "\uff00" <= c <= "\uffef" for c in p["name"])
            if japanese or p["wikidata"] in WRONG_NAME:
                p["name"], p["name_source"] = None, None
    out = [p for p in out if p["wikidata"] not in SKIP_IDS]
    # notify tier: an English name and an article in 2+ Wikipedia languages (or English Wikipedia)
    for p in out:
        p["notify"] = p.pop("checked") and bool(p["name"]) and (p["enwiki"] or p["wiki_langs"] >= 2)
    out.sort(key=lambda p: (-p["wiki_langs"], p["region"], p["name_ja"]))
    return out, dropped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--current", required=True, help="current-places.json (the 460 in the app)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tier", choices=["notable", "all"], default="notable")
    ap.add_argument("--from-files", nargs="*", help="test: Overpass JSON files instead of downloading")
    ap.add_argument("--wikidata-file", help="test: wikidata cache file instead of downloading")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cache = os.path.join(a.out, "cache")
    os.makedirs(cache, exist_ok=True)
    current = json.load(open(a.current))

    by_pref = []
    if a.from_files:
        for f in a.from_files:
            by_pref.append((os.path.basename(f).split("-")[0], json.load(open(f))["elements"]))
    else:
        for i, name in enumerate(PREFS, 1):
            js = overpass_pref(i, a.tier, cache)
            print(f"{name}: {len(js['elements'])}", file=sys.stderr)
            by_pref.append((name, js["elements"]))

    qids = sorted({e["tags"]["wikidata"] for _, els in by_pref for e in els if e.get("tags", {}).get("wikidata", "")[1:].isdigit()})
    wd = json.load(open(a.wikidata_file)) if a.wikidata_file else wikidata_lookup(qids, cache)
    places, dropped = build(by_pref, wd, current, a.tier)

    json.dump({"source": "OpenStreetMap (ODbL 1.0) + Wikidata (CC0)",
               "attribution": "© OpenStreetMap contributors",
               "built": time.strftime("%Y-%m-%d"), "tier": a.tier, "places": places},
              open(os.path.join(a.out, "places-extra.json"), "w"), ensure_ascii=False, indent=0)
    open(os.path.join(a.out, "places-extra.LICENSE.txt"), "w").write(
        "places-extra.json contains information from OpenStreetMap, which is made available\n"
        "under the Open Database License (ODbL) 1.0: https://opendatacommons.org/licenses/odbl/1-0/\n"
        "© OpenStreetMap contributors. English names partly from Wikidata (CC0).\n")
    stats = {"total": len(places), "notify": sum(p["notify"] for p in places),
             "shrines": sum(p["kind"] == "shrine" for p in places),
             "temples": sum(p["kind"] == "temple" for p in places),
             "no_english_name": sum(not p["name"] for p in places), "dropped": dropped,
             "by_region": {r: sum(p["region"] == r for p in places) for r in PREFS}}
    json.dump(stats, open(os.path.join(a.out, "stats.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in stats.items() if k != "by_region"}, indent=1))


if __name__ == "__main__":
    main()

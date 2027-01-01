#!/usr/bin/env python3
"""Add (or refresh) the "Book nearby experiences" block on every place page.

The place pages are generated elsewhere; until the generator writes this
block itself, run this after each regeneration:

    python3 tools/add_experiences.py --partner-id 1234567

The block goes right before "How to pray here" (h2#etiquette). It links to
GetYourGuide's page for the area around the place, with our partner id and a
campaign tag (cmp=place_<slug>, the same shape as the ct= on the App Store
links), so GetYourGuide's reports show which page a booking came from.
Running it again replaces the old block, so it is safe to repeat.

Places with picks in place_experiences.json (their own, or those of their
walking area in place_areas.json) get two or three experiences instead, each with its own link (cmp=place_<slug>_<key>) and button name
(place_experiences_1, _2, _3; the list under them is place_experiences_all).
Prices and ratings go out of date: 30 days after the day they were checked
the script leaves them out. It runs every week on GitHub for that
(.github/workflows/keep-experiences.yml).
"""
import argparse
import datetime
import glob
import html
import json
import os
import re
import sys
from urllib.parse import urlencode

START = "<!-- experiences:start -->"
END = "<!-- experiences:end -->"
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END) + r"\n?", re.S)
CRUMB_RE = re.compile(r'<p class="crumbs">.*?/ <a href="\./#[a-z-]+">([^<]+)</a>', re.S)
NAME_RE = re.compile(r"<h1>([^<]+)</h1>")
ANCHOR = '  <h2 id="etiquette">'


# GetYourGuide's own place page for each prefecture (its /s/?q= search ignores
# the words, so a search link would open an unrelated list). Prefectures with
# no page of their own go to the Japan page.
JAPAN = "japan-l169034"
LOCATIONS = {
    "Aichi": "nagoya-l32669", "Chiba": "chiba-prefecture-l32128",
    "Ehime": "matsuyama-l150261", "Fukuoka": "fukuoka-l32581",
    "Gifu": "takayama-l32150", "Gunma": "gunma-prefecture-l96793",
    "Hiroshima": "hiroshima-l32662", "Hokkaido": "sapporo-l32644",
    "Hyogo": "kobe-l32593", "Ibaraki": "ibaraki-l145885",
    "Ishikawa": "kanazawa-l32537", "Kagawa": "kagawa-prefecture-l107502",
    "Kagoshima": "kagoshima-l143231", "Kanagawa": "kamakura-l32206",
    "Kochi": "kochi-japan-l247149", "Kumamoto": "kumamoto-prefecture-l96766",
    "Kyoto": "kyoto-l96826", "Mie": "mie-prefecture-l32389",
    "Miyagi": "miyagi-prefecture-l95861", "Miyazaki": "miyazaki-prefecture-l255957",
    "Nagano": "nagano-l5079", "Nagasaki": "nagasaki-l32580", "Nara": "nara-l1707",
    "Niigata": "niigata-prefecture-l96703", "Okayama": "okayama-prefecture-l32378",
    "Okinawa": "naha-l147347", "Osaka": "osaka-l1204",
    "Saitama": "saitama-l145886", "Shiga": "shiga-prefecture-l188924",
    "Shimane": "shimane-prefecture-l96709", "Shizuoka": "shizuoka-prefecture-l94730",
    "Tochigi": "nikko-l89510", "Tokyo": "tokyo-l193",
    "Toyama": "toyama-prefecture-l96751", "Wakayama": "wakayama-prefecture-l96925",
    "Yamaguchi": "yamaguchi-prefecture-l96892", "Yamanashi": "fujikawaguchiko-l145166",
}
# A closer page where the place's own name says where it is.
BY_SLUG = {"hakone": "hakone-l1875", "yokohama": "yokohama-l2128", "himeji": "himeji-l88651"}


def location(region, slug):
    for word, loc in BY_SLUG.items():
        if word in slug:
            return loc
    return LOCATIONS.get(region, JAPAN)


def link(region, slug, partner_id):
    query = {"partner_id": partner_id, "cmp": "place_" + slug.replace("-", "_")}
    return f"https://www.getyourguide.com/{location(region, slug)}/?" + urlencode(query)


def block(name, region, slug, partner_id):
    r = html.escape(region)
    n = html.escape(name)
    href = html.escape(link(region, slug, partner_id))
    if location(region, slug) == JAPAN:
        heading = "Book experiences in Japan"
        text = f"Visiting {n}? This link opens tours and activities across Japan on GetYourGuide."
        button = "See experiences in Japan"
    else:
        heading = "Book nearby experiences"
        text = f"Visiting {n}? Tours and activities around {r} can be booked on GetYourGuide."
        button = "See experiences nearby"
    return (
        f"{START}\n"
        f'  <section class="experiences" aria-labelledby="experiences">\n'
        f'    <h2 id="experiences">{heading}</h2>\n'
        f"    <p>{text}</p>\n"
        f'    <a class="experiences-link" data-td-button="place_experiences" href="{href}" rel="sponsored noopener" target="_blank">{button}</a>\n'
        f'    <p class="fine">Affiliate link. If you book through it, GosyuinMap earns a commission from GetYourGuide; the price you pay is the same. No shrine, temple or tour company pays to be listed here.</p>\n'
        f"  </section>\n"
        f"{END}\n"
    )


PICKED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "place_experiences.json"), encoding="utf-8"))
NEAR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "place_areas.json"), encoding="utf-8"))
FRESH_DAYS = 30
TODAY = datetime.datetime.now(datetime.timezone.utc).date()


def picked_for_place(slug, name):
    """What a place page shows: its own picks, else those of its area, else None."""
    if slug in PICKED["places"]:
        p = PICKED["places"][slug]
        return {"title": p["title"], "intro": "things to do around your visit", "list": p["list"],
                "all": p.get("all") or "All experiences near " + name, "items": p["items"]}
    return picked_for_area(NEAR.get(slug))


def picked_for_area(key):
    key, _, trip = (key or "").partition(":")  # "kyoto:trip": a town too far away for the same walk
    a = PICKED["areas"].get(key)
    return a and {"title": a.get("title") or "Things to do around " + a["name"],
                  "intro": "ideas for another day of your trip" if trip else a.get("intro") or "ideas for the rest of your day",
                  "list": a["list"], "all": "All experiences in " + a["city"], "items": a["items"]}


def picked_block(pick, tag, button, partner_id, today):
    """tag: start of the cmp mark (place_<slug>, guide_<slug>); button: place_experiences or guide_experiences."""
    checked = datetime.date.fromisoformat(PICKED["checked"])
    fresh = (today - checked).days <= FRESH_DAYS
    e = html.escape

    def href(path, key):
        return e(f"https://www.getyourguide.com/{path}/?" + urlencode({"partner_id": partner_id, "cmp": tag.replace("-", "_") + "_" + key}))

    rows = []
    for i, key in enumerate(pick["items"], 1):
        x = PICKED["activities"][key]
        facts = []
        if fresh:
            facts.append(f'From about ${x["price"]}' + (f' {x["per"]}' if x.get("per") else ""))
            if x.get("reviews", 0) >= 10:
                facts.append(f'Rated {x["rating"]:.1f} of 5 ({x["reviews"]:,} reviews)')
        rows.append(
            f'      <li>\n        <div>\n          <h3>{e(x["name"])}</h3>\n          <p>{e(x["text"])}</p>\n'
            + (f'          <p class="experiences-facts">{"".join(f"<span>{e(f)}</span>" for f in facts)}</p>\n' if facts else "")
            + f'        </div>\n        <a class="experiences-link" data-td-button="{button}_{i}" href="{href(x["path"], key)}" rel="sponsored noopener" target="_blank" aria-label="See times: {e(x["name"])}">See times</a>\n      </li>\n')
    count = {1: "One", 2: "Two", 3: "Three"}[len(rows)]
    intro = pick["intro"] if len(rows) > 1 else pick["intro"].replace("ideas", "idea").replace("things", "thing")
    note = (f"Prices and ratings as shown on GetYourGuide on {checked:%B} {checked.day}, {checked.year}. They change, so please check there before you book."
            if fresh else "Please check prices and times on GetYourGuide before you book.")
    return (
        f"{START}\n"
        f'  <section class="experiences experiences-picked" aria-labelledby="experiences">\n'
        f'    <h2 id="experiences">{e(pick["title"])}</h2>\n'
        f'    <p>{count} {intro}, booked on GetYourGuide.</p>\n'
        f'    <ul class="experiences-list">\n{"".join(rows)}    </ul>\n'
        f'    <p><a data-td-button="{button}_all" href="{href(pick["list"], "all")}" rel="sponsored noopener" target="_blank">{e(pick["all"])}</a></p>\n'
        f'    <p class="fine">{note}</p>\n'
        f'    <p class="fine">Affiliate links. If you book through them, GosyuinMap earns a commission from GetYourGuide; the price you pay is the same. No shrine, temple or tour company pays to be listed here.</p>\n'
        f"  </section>\n"
        f"{END}\n"
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--partner-id", required=True)
    p.add_argument("--root", default=os.path.join(os.path.dirname(__file__), ".."))
    p.add_argument("--today", type=datetime.date.fromisoformat, default=TODAY, help="for a test")
    a = p.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9]{3,20}", a.partner_id):
        sys.exit("partner id looks wrong")
    done = skipped = 0
    for path in sorted(glob.glob(os.path.join(a.root, "places", "*.html"))):
        slug = os.path.basename(path)[:-5]
        if slug == "index":
            continue
        s = open(path, encoding="utf-8").read()
        crumb, name = CRUMB_RE.search(s), NAME_RE.search(s)
        s = BLOCK_RE.sub("", s)
        if not crumb or not name or ANCHOR not in s:
            print("skipped", slug)
            skipped += 1
            continue
        shown = html.unescape(name.group(1))
        pick = picked_for_place(slug, shown)
        new = picked_block(pick, "place_" + slug, "place_experiences", a.partner_id, a.today) if pick else block(shown, crumb.group(1), slug, a.partner_id)
        s = s.replace(ANCHOR, new + ANCHOR, 1)
        open(path, "w", encoding="utf-8").write(s)
        done += 1
    print(f"{done} pages updated, {skipped} skipped")


if __name__ == "__main__":
    main()

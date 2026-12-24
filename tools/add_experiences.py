#!/usr/bin/env python3
"""Add (or refresh) the "Book nearby experiences" block on every place page.

The place pages are generated elsewhere; until the generator writes this
block itself, run this after each regeneration:

    python3 tools/add_experiences.py --partner-id 1234567

The block goes right before "How to pray here" (h2#etiquette). It links to a
GetYourGuide search for the page's prefecture, with our partner id and a
campaign tag (cmp=place_<slug>, the same shape as the ct= on the App Store
links), so GetYourGuide's reports show which page a booking came from.
Running it again replaces the old block, so it is safe to repeat.
"""
import argparse
import glob
import html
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


def link(region, slug, partner_id):
    query = {"q": region, "partner_id": partner_id, "cmp": "place_" + slug.replace("-", "_")}
    return "https://www.getyourguide.com/s/?" + urlencode(query)


def block(name, region, slug, partner_id):
    r = html.escape(region)
    href = html.escape(link(region, slug, partner_id))
    return (
        f"{START}\n"
        f'  <section class="experiences" aria-labelledby="experiences">\n'
        f'    <h2 id="experiences">Book nearby experiences</h2>\n'
        f"    <p>Visiting {html.escape(name)}? Guided walks, tea ceremonies, kimono rental and day trips around {r} can be booked on GetYourGuide.</p>\n"
        f'    <a class="experiences-link" data-td-button="place_experiences" href="{href}" rel="sponsored noopener" target="_blank">See experiences around {r}</a>\n'
        f'    <p class="fine">Affiliate link. If you book through it, GosyuinMap earns a commission from GetYourGuide; the price you pay is the same. No shrine, temple or tour company pays to be listed here.</p>\n'
        f"  </section>\n"
        f"{END}\n"
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--partner-id", required=True)
    p.add_argument("--root", default=os.path.join(os.path.dirname(__file__), ".."))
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
        s = s.replace(ANCHOR, block(html.unescape(name.group(1)), crumb.group(1), slug, a.partner_id) + ANCHOR, 1)
        open(path, "w", encoding="utf-8").write(s)
        done += 1
    print(f"{done} pages updated, {skipped} skipped")


if __name__ == "__main__":
    main()

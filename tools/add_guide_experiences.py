#!/usr/bin/env python3
"""Add (or refresh) the booking block on guides about one destination.

    python3 tools/add_guide_experiences.py --partner-id PECMKMP

Same links and same affiliate sentence as the place pages
(add_experiences.py). Only guides whose address names one destination get
the block; general guides and past 2026 events do not. It stands after the
guide's own content, before "Related" / "Questions". Safe to repeat: run it
again after a new guide is added.

Where place_experiences.json has picks for the destination (PICKS below), the
guide shows those two or three experiences instead of the one button, right
after the part on getting around. The walking areas in guides/near/ get the
picks of their own area, after the walking order.
"""
import argparse, datetime, glob, html, os, re, sys
from urllib.parse import urlencode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_experiences import START, END, BLOCK_RE, LOCATIONS, PICKED, TODAY, picked_for_area, picked_for_place, picked_block

# first match wins: (word in the address, area name for readers, key in LOCATIONS)
AREAS = [
    ("kofukuji", "Nara", "Nara"),
    ("nihonbashi", "Tokyo", "Tokyo"),
    ("atsuta-jingu", "Nagoya", "Aichi"), ("matsushima", "Sendai and Miyagi", "Miyagi"), ("udo-jingu", "Miyazaki", "Miyazaki"), ("nagasaki", "Nagasaki", "Nagasaki"),
    ("kawagoe", "Kawagoe and Saitama", "Saitama"), ("mitsumine", "Chichibu and Saitama", "Saitama"), ("kashima-jingu", "Ibaraki", "Ibaraki"), ("zenko-ji", "Nagano", "Nagano"), ("kobe", "Kobe and Hyogo", "Hyogo"),
    ("sumiyoshi-taisha", "Osaka", "Osaka"), ("daigo-ji", "Kyoto", "Kyoto"), ("kitano-tenmangu", "Kyoto", "Kyoto"),
    ("yasaka-shrine", "Kyoto", "Kyoto"), ("kiyomizu-dera-goshuin", "Kyoto", "Kyoto"), ("zojoji", "Tokyo", "Tokyo"),
    ("gion-higashiyama", "Kyoto", "Kyoto"), ("nanzenji", "Kyoto", "Kyoto"), ("byodoin", "Kyoto and Uji", "Kyoto"), ("ohara", "Kyoto", "Kyoto"),
    ("kumano", "Kumano and Wakayama", "Wakayama"), ("katsuoji", "Osaka", "Osaka"), ("nezu", "Tokyo", "Tokyo"), ("enoshima", "Kamakura and Enoshima", "Kanagawa"),
    ("izumo", "Izumo and Shimane", "Shimane"), ("takachiho", "Takachiho and Miyazaki", "Miyazaki"),
    ("hakone", "Kanagawa", "Kanagawa"), ("takao", "Tokyo", "Tokyo"), ("chureito", "Mount Fuji and Yamanashi", "Yamanashi"),
    ("engyoji", "Kobe and Hyogo", "Hyogo"), ("itsukushima", "Miyajima and Hiroshima", "Hiroshima"), ("arashiyama", "Kyoto", "Kyoto"),
    ("kurama-", "Kyoto", "Kyoto"), ("horyuji", "Nara", "Nara"), ("gotokuji", "Tokyo", "Tokyo"),
    ("fushimi", "Kyoto", "Kyoto"), ("sanjusangendo", "Kyoto", "Kyoto"), ("saiho-ji", "Kyoto", "Kyoto"),
    ("kyoto", "Kyoto", "Kyoto"), ("kamakura", "Kamakura", "Kanagawa"), ("tsurugaoka", "Kamakura", "Kanagawa"),
    ("kasuga", "Nara", "Nara"), ("omizutori", "Nara", "Nara"), ("nara-new", "Nara", "Nara"), ("goshuin-nara", "Nara", "Nara"),
    ("wakakusa", "Nara", "Nara"), ("osaka", "Osaka", "Osaka"), ("toka-ebisu", "Osaka", "Osaka"),
    ("sensoji", "Tokyo", "Tokyo"), ("meiji-jingu", "Tokyo", "Tokyo"), ("kawasaki-daishi", "Tokyo", "Tokyo"),
    ("kanda", "Tokyo", "Tokyo"), ("sanja-", "Tokyo", "Tokyo"), ("tokyo", "Tokyo", "Tokyo"),
    ("naritasan", "Narita and Chiba", "Chiba"), ("dazaifu-tenmangu", "Fukuoka", "Fukuoka"), ("hakozaki", "Fukuoka", "Fukuoka"),
    ("ise-jingu", "Ise and Mie", "Mie"), ("koyasan", "Koyasan and Wakayama", "Wakayama"),
    ("kiyomizu-dera-hours", "Kyoto", "Kyoto"), ("kinkakuji", "Kyoto", "Kyoto"), ("todaiji", "Nara", "Nara"),
    ("nikko", "Nikko", "Tochigi"), ("goshuin-kanazawa", "Kanazawa", "Ishikawa"), ("goshuin-nagoya", "Nagoya", "Aichi"),
    ("gion-matsuri", "Kyoto", "Kyoto"), ("aoi-matsuri", "Kyoto", "Kyoto"), ("tenjin-matsuri", "Osaka", "Osaka"),
    ("ise-okihiki", "Ise and Mie", "Mie"), ("temple-stay", "Koyasan and Wakayama", "Wakayama"),
    ("goshuin-hokkaido", "Hokkaido", "Hokkaido"), ("goshuin-fukuoka", "Fukuoka", "Fukuoka"),
    ("miyajima", "Hiroshima and Miyajima", "Hiroshima"), ("zenkoji", "Nagano", "Nagano"),
]
# first match wins: (word in the address, key of an area in place_experiences.json,
# or "@" and a place that has its own picks). "" = keep the one button.
PICKS = [
    ("kofukuji", "nara-park"),
    ("nihonbashi", "nihonbashi-fukagawa"), ("suitcase", ""), ("hatsumode-kyoto-osaka", ""), ("temple-stay", "koyasan"), ("koyasan", "koyasan"),
    ("kyoto-december-markets", "kyoto-station"), ("near-kyoto-station", "kyoto-station"),
    ("kiyomizu-dera", "@kiyomizu-dera"), ("yasaka-shrine", "@yasaka-jinja"), ("gion", "gion-higashiyama"), ("nanzenji", "okazaki-nanzenji"),
    ("byodoin", "uji"), ("kitano-tenmangu", "kitano-kinkakuji"), ("kinkakuji", "kitano-kinkakuji"), ("arashiyama", "arashiyama"), ("saiho-ji", "arashiyama"),
    ("fushimi", "@fushimi-inari-taisha"), ("sanjusangendo", "kyoto-station"), ("aoi-matsuri", "kyoto"), ("daigo-ji", "kyoto"), ("kyoto", "kyoto"),
    ("gotokuji", "@gotoku-ji"), ("sensoji", "@senso-ji"), ("kanda-sanja", "asakusa"), ("nezu", "ueno-yanaka"), ("zojoji", "shiba-akasaka"),
    ("meiji-jingu", "harajuku"), ("tokyo-daijingu", "iidabashi-kagurazaka"), ("kashima-jingu", ""), ("takao", "tokyo"), ("year-end-oharae", "tokyo"), ("tokyo", "tokyo"),
    ("enoshima", "hase"), ("great-buddha", "hase"), ("kamakura", "kamakura"), ("tsurugaoka", "@tsurugaoka-hachimangu"),
    ("kawagoe", "kawagoe"), ("narita", "@naritasan-shinshoji"), ("nikko", "nikko"),
    ("todaiji", "@todai-ji"), ("kasuga", "nara-park"), ("omizutori", "@todai-ji"), ("nara", "nara"), ("horyuji", "nara"),
    ("toka-ebisu", "osaka"), ("katsuoji", "osaka"), ("sumiyoshi-taisha", "osaka"), ("tenjin-matsuri", "tenma-umeda"), ("osaka", "osaka"),
    ("ise-", "ise"), ("dazaifu-tenmangu", "dazaifu"), ("hakozaki", "hakata"), ("goshuin-fukuoka", "hakata"),
    ("goshuin-kanazawa", "kanazawa"), ("miyajima", "miyajima"), ("itsukushima", "miyajima"),
    ("atsuta-jingu", "nagoya"), ("goshuin-nagoya", "nagoya"), ("matsushima", "matsushima"), ("nagasaki", "nagasaki"), ("zenko-ji", "nagano"), ("zenkoji", "nagano"),
    ("engyoji", "himeji"), ("kobe", "kobe"), ("goshuin-hiroshima", "hiroshima"), ("goshuin-hokkaido", "sapporo"), ("chureito", "fuji"), ("hakone", "hakone"),
    ("izumo", "izumo"), ("kumano", "kumano"), ("takachiho", "takachiho"), ("ohara", "kyoto:trip"), ("kurama-", "kyoto:trip"), ("kawasaki-daishi", "yokohama:trip"),
]
GETTING_AROUND = ("getting-there", "getting", "way", "trains", "train", "bus", "route", "walk", "plan", "crowds", "queues")
PAST = {"kasuga-wakamiya-onmatsuri-2026", "kiyomizu-dera-kanji-of-the-year-2026", "okera-mairi-yasaka-2026",
        "hagoita-ichi-2026", "new-years-eve-trains-2026", "joya-no-kane-2026"}
ANCHORS = ('<h2 id="after">', '<h2 id="related">', '<h2 id="faq">', '<aside class="app-note"')


def area(slug):
    if slug in PAST or slug == "index" or slug.startswith("plum-blossom"):
        return None
    return next(((n, LOCATIONS[k]) for w, n, k in AREAS if w in slug), None)


def picks(slug):
    key = next((k for w, k in PICKS if w in slug), "")
    if not key:
        return None
    return picked_for_place(key[1:], "") if key[0] == "@" else picked_for_area(key)


def pick_place(slug):
    return next(k for w, k in PICKS if w in slug)[1:]


def place_for_picks(s, fallback):
    """After the last part on getting around; the usual place when there is none."""
    heads = [(m.start(), m.group(1)) for m in re.finditer(r'^[ \t]*<h2(?: id="([^"]*)")?[^>]*>', s, re.M)]
    heads = [h for h in heads if h[0] <= fallback]
    for n in range(len(heads) - 1, -1, -1):
        if heads[n][1] in GETTING_AROUND:
            return heads[n + 1][0] if n + 1 < len(heads) else fallback
    return fallback


def block(slug, name, loc, pid):
    href = html.escape(f"https://www.getyourguide.com/{loc}/?" + urlencode({"partner_id": pid, "cmp": "guide_" + slug.replace("-", "_")}))
    n = html.escape(name)
    return (f'{START}\n  <section class="experiences" aria-labelledby="experiences">\n'
            f'    <h2 id="experiences">Tours and activities around {n}</h2>\n'
            f"    <p>Planning the rest of your trip? Tours and activities around {n} can be booked on GetYourGuide.</p>\n"
            f'    <a class="experiences-link" data-td-button="guide_experiences" href="{href}" rel="sponsored noopener" target="_blank">See what you can book</a>\n'
            f'    <p class="fine">Affiliate link. If you book through it, GosyuinMap earns a commission from GetYourGuide; the price you pay is the same. No shrine, temple or tour company pays to be listed here.</p>\n'
            f"  </section>\n{END}\n")


def main():
    p = argparse.ArgumentParser(); p.add_argument("--partner-id", required=True)
    p.add_argument("--root", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); p.add_argument("--today", type=datetime.date.fromisoformat, default=TODAY, help="for a test"); a = p.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9]{3,20}", a.partner_id): sys.exit("partner id looks wrong")
    done, left, chosen, near = [], [], [], 0
    for path in sorted(glob.glob(os.path.join(a.root, "guides", "*.html"))):
        slug = os.path.basename(path)[:-5]; old = open(path, encoding="utf-8").read(); s = BLOCK_RE.sub("", old); w = area(slug)
        if not w: left.append(slug); new = s
        else:
            at = [i for i in (s.find(x) for x in ANCHORS) if i > 0]
            if not at: print("NO ANCHOR", slug); continue
            i = s.rfind("\n", 0, min(at)) + 1; pick = picks(slug)
            if pick and pick["all"].startswith("All experiences near"): pick["all"] = PICKED["places"][pick_place(slug)].get("all") or "All experiences nearby"
            if pick: i = place_for_picks(s, i); chosen.append(slug)
            new = s[:i] + (picked_block(pick, "guide_" + slug, "guide_experiences", a.partner_id, a.today) if pick else block(slug, *w, a.partner_id)) + s[i:]; done.append(slug)
        if new != old: open(path, "w", encoding="utf-8").write(new)
    for path in sorted(glob.glob(os.path.join(a.root, "guides", "near", "*.html"))):
        slug = os.path.basename(path)[:-5]; pick = picked_for_area(slug)
        if not pick: continue
        old = open(path, encoding="utf-8").read(); s = BLOCK_RE.sub("", old)
        at = [i for i in (s.find(x) for x in ('<h2 id="events">', '<h2 id="manners">', '<aside class="app-note"')) if i > 0]
        if not at: print("NO ANCHOR near/", slug); continue
        i = s.rfind("\n", 0, min(at)) + 1; near += 1
        new = s[:i] + picked_block(pick, "near_" + slug, "near_experiences", a.partner_id, a.today) + s[i:]
        if new != old: open(path, "w", encoding="utf-8").write(new)
    print(near, "walking areas with picks;", len(chosen), "guides with picks")
    print(len(done), "guides with the block:", " ".join(done)); print(len(left), "without:", " ".join(left))


if __name__ == "__main__": main()

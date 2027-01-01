#!/usr/bin/env python3
"""Add (or refresh) the booking block on guides about one destination.

    python3 tools/add_guide_experiences.py --partner-id PECMKMP

Same links and same affiliate sentence as the place pages
(add_experiences.py). Only guides whose address names one destination get
the block; general guides and past 2026 events do not. It stands after the
guide's own content, before "Related" / "Questions". Safe to repeat: run it
again after a new guide is added.
"""
import argparse, glob, html, os, re, sys
from urllib.parse import urlencode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_experiences import START, END, BLOCK_RE, LOCATIONS

# first match wins: (word in the address, area name for readers, key in LOCATIONS)
AREAS = [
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
PAST = {"kasuga-wakamiya-onmatsuri-2026", "kiyomizu-dera-kanji-of-the-year-2026", "okera-mairi-yasaka-2026",
        "hagoita-ichi-2026", "new-years-eve-trains-2026", "joya-no-kane-2026"}
ANCHORS = ('<h2 id="after">', '<h2 id="related">', '<h2 id="faq">', '<aside class="app-note"')


def area(slug):
    if slug in PAST or slug == "index" or slug.startswith("plum-blossom"):
        return None
    return next(((n, LOCATIONS[k]) for w, n, k in AREAS if w in slug), None)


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
    p.add_argument("--root", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); a = p.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9]{3,20}", a.partner_id): sys.exit("partner id looks wrong")
    done, left = [], []
    for path in sorted(glob.glob(os.path.join(a.root, "guides", "*.html"))):
        slug = os.path.basename(path)[:-5]; old = open(path, encoding="utf-8").read(); s = BLOCK_RE.sub("", old); w = area(slug)
        if not w: left.append(slug); new = s
        else:
            at = [i for i in (s.find(x) for x in ANCHORS) if i > 0]
            if not at: print("NO ANCHOR", slug); continue
            i = s.rfind("\n", 0, min(at)) + 1; new = s[:i] + block(slug, *w, a.partner_id) + s[i:]; done.append(slug)
        if new != old: open(path, "w", encoding="utf-8").write(new)
    print(len(done), "guides with the block:", " ".join(done)); print(len(left), "without:", " ".join(left))


if __name__ == "__main__": main()

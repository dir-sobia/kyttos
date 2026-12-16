#!/usr/bin/env python3
"""Writes guides/*.html from guides/pages/*.md, and the list of guides onto index.html.

Run build-check.py first (it makes the data), then this, then build-blog.py. Rows that start with "| " become the
tappable word list; every word there must get an answer from the checker. `own: yes` marks conditions with no proven
triggers: their demo shows a word the reader added. PUBLISHED and SITE are in parts.py.
"""
import json, re
from html import escape

from parts import APPLE, HERE, SITE, guides, html, inline, page, put

OUT = HERE / "guides"
CHECKED = "December 2026"
raw = (HERE / "check-data.js").read_text(encoding="utf-8")
DATA = json.loads(raw[raw.index("{"):raw.rindex(";")])
ORDER = [i["id"] for i in DATA["items"]]
ITEM = {i["id"]: i for i in DATA["items"]}
POSTS = {p.stem: re.match(r"title: (.*)", p.read_text(encoding="utf-8")).group(1) for p in (HERE / "blog/posts").glob("*.md")}

# The app's own choices for each kind of rule (concept-two spec, section 3)
CHOICE = {
    "allergy": ("Skip it", [("Skip it", "Any {it} on the label means skip."), ("Heads-up", "Show it, but let me decide.")]),
    "limit": ("Heads-up", [("Skip it", "Skip when it’s high in {it}."), ("Heads-up", "Warn me when it’s high in {it}."), ("Just show the number", "Show the amount. No warning.")]),
    "sensitivity": ("Heads-up", [("Skip it", "Skip when a common trigger is in the first three ingredients."), ("Heads-up", "Warn me about likely triggers."), ("Note it", "List it. No warning.")]),
    "own": ("Heads-up", [("Skip it", "Any of my words means skip."), ("Heads-up", "Warn me. I’ll decide."), ("Note it", "List it. No warning.")]),
}
KIND = {"celiac": ("allergy", "gluten"), "alpha_gal": ("allergy", "red meat"), "pku": ("allergy", "aspartame"), "diabetes": ("limit", "sugar"), "cardiovascular": ("limit", "salt or saturated fat")}

NEAR = {
    "celiac": "lactose ibs autoimmune fodmap", "lactose": "ibs fodmap celiac sibo", "ibs": "fodmap lactose sibo polyols", "fodmap": "ibs fructose polyols lactose",
    "sibo": "ibs fodmap lactose crohns", "fructose": "fodmap ibs polyols lactose", "polyols": "fodmap ibs fructose diabetes", "diabetes": "cardiovascular polyols gout celiac",
    "cardiovascular": "diabetes gout reflux alpha_gal", "migraine": "histamine reflux ibs mcas", "histamine": "mcas migraine ibs reflux", "mcas": "histamine migraine alpha_gal ibs",
    "reflux": "ibs migraine lactose cardiovascular", "gout": "cardiovascular diabetes nightshades autoimmune", "crohns": "uc ibs lactose sibo", "uc": "crohns ibs lactose autoimmune",
    "alpha_gal": "mcas lactose histamine cardiovascular", "pku": "diabetes polyols celiac fructose", "nightshades": "autoimmune gout uc reflux", "autoimmune": "nightshades celiac crohns uc",
}

ALLERGEN = {"peanuts": "peanuts", "tree_nuts": "tree nuts", "milk": "milk", "eggs": "eggs", "wheat": "wheat", "soy": "soy", "sesame": "sesame", "fish": "fish", "shellfish": "shellfish"}
DIET = {"vegan": "meat, fish, dairy, egg or honey", "vegetarian": "meat, fish or gelatin", "halal": "pork or alcohol", "kosher": "pork or shellfish", "gluten_free": "gluten", "dairy_free": "dairy"}
CHOICE["diet"] = ("Skip it", [("Skip it", "Any {it} means skip."), ("Heads-up", "Show it, but let me decide."), ("Note it", "List it. No warning.")])
KIND |= {k: ("allergy", v) for k, v in ALLERGEN.items()} | {k: ("diet", v) for k, v in DIET.items()}
NEAR |= {
    "peanuts": "tree_nuts sesame soy milk", "tree_nuts": "peanuts sesame milk eggs", "milk": "dairy_free lactose eggs soy", "eggs": "milk wheat peanuts vegan", "wheat": "celiac gluten_free soy eggs",
    "soy": "peanuts wheat milk sesame", "sesame": "peanuts tree_nuts soy wheat", "fish": "shellfish alpha_gal histamine eggs", "shellfish": "fish gout histamine kosher",
    "vegan": "vegetarian dairy_free milk eggs", "vegetarian": "vegan halal kosher dairy_free", "halal": "kosher vegetarian vegan gluten_free", "kosher": "halal vegetarian dairy_free milk",
    "gluten_free": "celiac wheat dairy_free ibs", "dairy_free": "milk lactose vegan gluten_free",
}
NEAR["celiac"] = "gluten_free wheat lactose ibs"; NEAR["lactose"] = "milk dairy_free ibs fodmap"
GROUPS = [("allergen", "Allergies"), ("condition", "Conditions"), ("diet", "Diets")]
HOME = ["peanuts", "tree_nuts", "milk", "eggs", "wheat", "shellfish", "celiac", "lactose", "ibs", "diabetes", "histamine", "migraine", "vegan", "vegetarian", "halal", "kosher", "gluten_free", "dairy_free"]
NOTE = {"halal": "This is general information, not a religious ruling. Follow the authority you trust.", "kosher": "This is general information, not a religious ruling. Follow the authority you trust.",
        "vegan": "Recipes change, so check the label each time.", "vegetarian": "Recipes change, so check the label each time."}

pages = sorted(guides(), key=lambda g: ORDER.index(g["id"]))
assert {i["id"] for i in DATA["items"] if i["cat"] == "condition"} | set(ALLERGEN) | set(DIET) == {g["id"] for g in pages}
assert set(NEAR) == {g["id"] for g in pages}
cap = lambda s: s[0].upper() + s[1:]
short = lambda g: g.get("short") or cap(g["name"])
cat = lambda g: ITEM[g["id"]]["cat"]
link = lambda g, base: f'<li><a class="s-{cat(g)}" href="{base}{g["slug"]}.html"><img src="{"" if base else "../"}media/icons/{g["id"]}.svg" width="32" height="32" alt="" loading="lazy">{inline(short(g))}</a></li>'

for old in OUT.glob("*.html"): old.unlink()
for n, g in enumerate(pages):
    own, h1 = g.get("own") == "yes", g.get("h1") or f"Reading labels with {g['name']}"
    intro, rest = g["body"].split("\n\n", 1)
    words, rest = ("", rest) if own else re.match(r"(## .*?)\n\n(.*)", rest, re.S).groups()
    if words:   # close the word list with how to use it
        words = re.sub(r"^(<h2>.*?</h2>)", r'\1<p class="hint">Tap one to see it on the phone.</p>', html(words))
    fam, it = ("own", "") if own else KIND.get(g["id"], ("sensitivity", ""))
    usual, rows = CHOICE[fam]
    choices = "".join(f'<li{" class=on" if a == usual else ""}><b>{a}</b><span>{b.format(it=it)}</span></li>' for a, b in rows)
    extra = ""
    if fam == "allergy" and g["id"] != "pku": extra = '<p>It also asks about “may contain”. Adults start on Heads-up, children on Skip.</p>'
    if g["id"] in ("vegan", "vegetarian", "halal", "kosher"): extra = '<p>It also asks about E471 and other ingredients with no stated source. Those start on Heads-up.</p>'
    if g["id"] in ALLERGEN: extra += '<p class="warn-note">With a serious allergy, read the label yourself every time. If it and Kyttos disagree, trust the label.</p>'
    if own: lead = "Add your own words and pick how firm the app should be. You can change it any time."
    elif fam in ("allergy", "diet"): lead = "You pick how firm the app should be. It starts strict."
    else: lead = "You pick how firm the app should be. It starts with a warning, not a ban."
    near = [q for i in NEAR[g["id"]].split() for q in pages if q["id"] == i]
    form = ("Type one of your own words", "Add") if own else ("Type an ingredient", "Check")
    post = g.get("post", "how-kyttos-decides")
    body = (f'<section class="check guide s-{cat(g)}" id="check" data-item="{g["id"]}"{" data-own" if own else ""} data-base="../"><div class="wrap checker"><div class="side">'
            f'<img class="cicon" src="../media/icons/{g["id"]}.svg" width="64" height="64" alt=""><h1>{inline(h1)}</h1><p class="lead">{inline(intro)}</p>'
            f'<form class="try" id="try"><label for="word">{form[0]}</label><div class="field"><input id="word" type="text" maxlength="80" autocomplete="off" autocapitalize="off" spellcheck="false" value="{escape(g["word"])}"><button class="btn" type="submit">{form[1]}</button></div>'
            f'<div class="hints" id="hints" aria-label="Suggestions" role="group"></div></form>'
            f'<p class="act"><a class="btn" href="../index.html#get" data-get="guide-{g["slug"]}">{APPLE}Get Kyttos for iPhone</a></p></div>'
            f'<div class="stagep"><div class="phone live"><div class="cam"></div><div class="sheet" id="sheet" tabindex="0" role="region" aria-label="The answer, as the app shows it"></div></div><p class="quiet">A small demo with {len(DATA["words"])} ingredients. The app reads the whole label.</p></div>'
            f'<p class="sr" id="said" aria-live="polite"></p></div></section>'
            + (f'<section class="wordsec"><div class="wrap">{words}</div></section>' if words else "")
            + f'<section class="read"><div class="wrap readgrid"><div class="prose">{html(rest)}</div>'
            f'<aside class="setting"><h2>In the app</h2><p>{lead}</p><ul class="choices">{choices}</ul>{extra}<p><a href="../blog/{post}.html">{inline(POSTS[post])}</a></p></aside></div>'
            f'<div class="wrap foots"><section class="sources"><h2>Sources</h2>{g["sources"]}</section><p class="quiet note">Last checked {CHECKED}. {NOTE.get(g["id"], "This is general information, not medical advice. Ask your doctor or dietitian about your own case.")}</p></div></section>'
            f'<section class="band"><div class="wrap"><h2>You don’t have to remember the words.</h2><p>Scan the label. Kyttos finds them, for you and everyone you feed.</p><a class="btn light" href="../index.html#get" data-get="guide-end-{g["slug"]}">{APPLE}Get Kyttos for iPhone</a></div></section>'
            f'<section class="next"><div class="wrap"><div class="row"><h2>More guides</h2><a class="more" href="index.html">All {len(pages)}</a></div><ul class="guides">{"".join(link(q, "") for q in near)}</ul></div></section>')
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": h1, "description": g["description"], "about": {"@type": "Thing" if g["id"] in DIET else "MedicalCondition", "name": g.get("about") or ITEM[g["id"]]["name"]}, "publisher": {"@type": "Organization", "name": "Kyttos"}}]
    if SITE: ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Guides", "item": f"{SITE}/guides/index.html"}, {"@type": "ListItem", "position": 2, "name": short(g), "item": f"{SITE}/guides/{g['slug']}.html"}]})
    (OUT / f"{g['slug']}.html").write_text(page(f"{h1} · Kyttos", g["description"], body, f"guides/{g['slug']}.html", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>',
        '<script src="../check-data.js"></script><script src="../check.js"></script>'), encoding="utf-8")

jump = " ".join(f'<a href="#{n.lower()}">{n}</a>' for _, n in GROUPS)
body = ('<div class="wrap blog"><h1>Find your label guide</h1><p class="lead">The words to look for, what a label can’t tell you, and an ingredient checker set up for you.</p>'
        f'<nav class="jump" aria-label="Guide types">{jump}</nav>'
        + "".join(f'<section id="{n.lower()}" class="group"><h2>{n}</h2><ul class="guides">{"".join(link(g, "") for g in pages if cat(g) == c)}</ul></section>' for c, n in GROUPS)
        + f'<p class="lead">Kyttos checks for more than these. <a href="../index.html#check">See the full list of {len(ITEM)}</a>.</p></div>')
(OUT / "index.html").write_text(page("Food label guides for allergies, conditions and diets · Kyttos", "Plain guides to reading food labels with a food allergy, celiac disease, IBS or diabetes, or on a vegan, halal, kosher or gluten-free diet.", body, "guides/index.html"), encoding="utf-8")
put("guides", "".join(f'<div><h3>{n}</h3><ul class="guides">{"".join(link(g, "guides/") for i in HOME for g in pages if g["id"] == i and cat(g) == c)}</ul></div>' for c, n in GROUPS))
if SITE:
    urls = ["index.html"] + [str(p.relative_to(HERE)) for d in ("guides", "blog", "words") for p in sorted((HERE / d).glob("*.html"))]
    (HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls) + "</urlset>\n")
print(len(pages), "guides")

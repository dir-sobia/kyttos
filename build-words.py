#!/usr/bin/env python3
"""Writes the static word pages (words/*.html) from the list below. Run: python3 build-words.py

Every entry needs a native speaker or source check before the pages are indexed (they carry noindex until then).
"""
import re
from html import escape
from pathlib import Path

HERE = Path(__file__).parent / "words"
WHEY = ("Whey is the liquid left over when milk is made into cheese. It’s dried into a powder and used in biscuits, "
        "protein bars, bread and sauces.")
MILK = [("Milk allergy", "Skip this", "It comes from milk."), ("Lactose intolerance", "Heads-up", "Whey contains lactose unless the pack says lactose-free."),
        ("Vegan", "Skip this", "It comes from an animal.")]
WHEAT = [("Celiac or gluten", "Skip this", "Wheat contains gluten, unless it’s a gluten-free wheat starch marked as such."), ("Wheat allergy", "Skip this", "It’s wheat.")]
GELATIN = [("Vegan or vegetarian", "Skip this", "It comes from an animal."), ("Halal or kosher", "Heads-up", "It can be pork, beef or fish. Look for a certificate or a stated source.")]

# slug, word, language, language code, short answer, background, verdicts
WORDS = [
    ("hera", "hera", "Finnish", "fi", "Hera is Finnish for whey, so yes: it comes from milk.", WHEY, MILK),
    ("vassle", "vassle", "Swedish", "sv", "Vassle is Swedish for whey, so yes: it comes from milk.", WHEY, MILK),
    ("valle", "valle", "Danish", "da", "Valle is Danish for whey, so yes: it comes from milk.", WHEY, MILK),
    ("myse", "myse", "Norwegian", "nb", "Myse is Norwegian for whey, so yes: it comes from milk.", WHEY, MILK),
    ("mysa", "mysa", "Icelandic", "is", "Mysa is Icelandic for whey, so yes: it comes from milk.", WHEY, MILK),
    ("vehnajauho", "vehnäjauho", "Finnish", "fi", "Vehnäjauho is Finnish for wheat flour. It contains gluten.", "Vehnä is wheat and jauho is flour. Vehnä on its own in a list still means wheat.", WHEAT),
    ("hveiti", "hveiti", "Icelandic", "is", "Hveiti is Icelandic for wheat or wheat flour. It contains gluten.", "Not to be confused with bókhveiti, which is buckwheat and isn’t wheat at all.", WHEAT),
    ("liivate", "liivate", "Finnish", "fi", "Liivate is Finnish for gelatin, which is made from animals.", "It sets sweets, mousses and some yogurts. Labels don’t always say which animal it came from.", GELATIN),
    ("matarlim", "matarlím", "Icelandic", "is", "Matarlím is Icelandic for gelatin, which is made from animals.", "It sets sweets, mousses and some yogurts. Labels don’t always say which animal it came from.", GELATIN),
    ("e120", "E120", "On any EU label", "en", "E120 is carmine, a red colour made from cochineal insects.", "It’s also written as carmine, carminic acid or cochineal. You’ll find it in pink sweets, yogurts and drinks.",
     [("Vegan or vegetarian", "Skip this", "It’s made from insects.")]),
    ("e471", "E471", "On any EU label", "en", "E471 can be made from plants or animals, and the number doesn’t say which.", "Its full name is mono- and diglycerides of fatty acids. It keeps bread soft and mixes oil with water. Some packs add “vegetable”, which settles it.",
     [("Vegan or vegetarian", "Heads-up", "Source not stated. Ask the maker, or look for a vegan mark."), ("Halal or kosher", "Heads-up", "Source not stated. Look for a certificate.")]),
    ("sodium-caseinate", "sodium caseinate", "English", "en", "Sodium caseinate is a milk protein. Most of the lactose is gone, but the milk protein isn’t.", "It thickens and whitens, so it turns up in coffee creamers, some of them sold as non-dairy, and in processed meat.",
     [("Milk allergy", "Skip this", "It’s a milk protein."), ("Vegan", "Skip this", "It comes from an animal.")]),
]

APPLE = re.search(r'id="apple".*? d="([^"]+)"', (Path(__file__).parent / "index.html").read_text(), re.S).group(1)
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="robots" content="noindex"><link rel="icon" href="../favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="../favicon-32x32.png"><link rel="icon" type="image/png" sizes="16x16" href="../favicon-16x16.png"><link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png"><link rel="manifest" href="../site.webmanifest"><link rel="stylesheet" href="../styles.css"></head>
<body><header class="bar"><a class="mark" href="../index.html">Kyttos</a><nav>{nav}</nav><a class="btn small" href="../index.html#get" data-get="words-header">APPLE_ICONGet the app</a></header>
<main class="doc">{body}</main><footer class="foot"><p>Kyttos reads packaging. It isn’t medical advice. Always check the label yourself.</p><p><a href="../guides/index.html">Guides</a> <a href="../blog/index.html">Blog</a> <a href="../words/index.html">Word list</a> <a href="/privacy/">Privacy</a> <a href="/terms/">Terms</a> <a href="/consumer-health-data/">Consumer Health Data</a></p></footer><script src="../link.js"></script></body></html>
""".replace("APPLE_ICON", '<svg class="apple" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="' + APPLE + '"/></svg>')
TONE = {"Skip this": "skip-t", "Heads-up": "heads-t"}


def page(entry):
    slug, word, lang, code, short, more, verdicts = entry
    rows = "".join(f'<tr><th scope="row">{escape(w)}</th><td><span class="badge {TONE[v]}">{v}</span></td><td>{escape(why)}</td></tr>' for w, v, why in verdicts)
    same = [e for e in WORDS if e[5] == more and e[0] != slug]
    also = ("<h2>The same thing elsewhere</h2><p>" + ", ".join(f'<a href="{e[0]}.html" lang="{e[3]}">{escape(e[1])}</a> ({e[2]})' for e in same) + "</p>") if same else ""
    body = (f'<p>{escape(lang)}</p><h1 lang="{code}">{escape(word)}</h1><p class="answer-line">{escape(short)}</p>'
            f'<table><caption>What it means for you</caption><tbody>{rows}</tbody></table><h2>What it is</h2><p>{escape(more)}</p>{also}'
            '<p class="quiet">Read the whole label before you decide. This isn’t medical advice.</p>'
            '<div class="callout"><p>You don’t have to look words up one by one.</p><a class="btn" href="../index.html">See Kyttos scan a label</a></div>')
    return PAGE.format(title=f"What is {escape(word)} on a food label? · Kyttos", desc=escape(short), nav='<a href="../guides/index.html">Guides</a><a href="index.html">Word list</a>', body=body)


HERE.mkdir(exist_ok=True)
for old in HERE.glob("*.html"):
    old.unlink()
for entry in WORDS:
    (HERE / f"{entry[0]}.html").write_text(page(entry), encoding="utf-8")
items = "".join(f'<li><a href="{e[0]}.html"><b lang="{e[3]}">{escape(e[1])}</b><span>{e[2]}</span></a></li>' for e in sorted(WORDS, key=lambda e: e[1].lower()))
(HERE / "index.html").write_text(PAGE.format(title="Confusing words on food labels · Kyttos", desc="What the hard words on a food label mean, by allergy and diet.", nav='<a href="../guides/index.html">Guides</a><a href="../blog/index.html">Blog</a>',
    body=f'<h1>Words that hide on labels</h1><p class="answer-line">What they mean, and who should skip them.</p><ul class="wordlist">{items}</ul>'), encoding="utf-8")
print(len(WORDS), "word pages")

#!/usr/bin/env python3
"""Writes blog/*.html from blog/posts/*.md, and the three newest onto index.html. Run: python3 build-blog.py

A post is a text file: a few "key: value" lines, an empty line, then the text. Put {braces} in `label` round the
word to highlight. `for` is what "Try it first" ticks in the checker. PUBLISHED and SITE are in parts.py.
"""
import json, re
from datetime import date
from html import escape

from parts import APPLE, HERE, SITE, guides, html, inline, page, put, read

BLOG = HERE / "blog"


def load(path):
    p = read(path); d = date.fromisoformat(p["date"])
    return p | dict(html=html(p["body"]), day=f"{d:%B} {d.day}, {d.year}", minutes=max(1, round(len(p["body"].split()) / 220)))


# The app's soft scene colours, one per topic. Backgrounds only: they carry no meaning.
SCENE = {"lactose": "sky", "celiac": "sand", "nuts": "blush", "ibs": "lilac", "sugar": "sky"}


def thumb(p):
    words = re.sub(r"\{(.+?)\}", lambda m: f'<span class="mk {p["tone"]}">{m.group(1)}</span>', escape(p["label"], quote=False))
    return f'<div class="thumb s-{SCENE.get(p["for"], "sage") if p["slug"] != "how-kyttos-decides" else "sage"}" aria-hidden="true"><p>{words}</p></div>'


def card(p, base, h):
    return (f'<li class="post"><a href="{base}{p["slug"]}.html">{thumb(p)}<p class="topic">{inline(p["topic"])}</p><{h}>{inline(p["title"])}</{h}>'
            f'<p>{inline(p["description"].split(". ")[0].rstrip("."))}.</p></a></li>')


posts = sorted((load(p) for p in (BLOG / "posts").glob("*.md")), key=lambda p: (p["date"], p["slug"]), reverse=True)
for old in BLOG.glob("*.html"): old.unlink()
for p in posts:
    more = [q for q in posts if q is not p][:3]
    related = [g for g in guides() if g.get("post") == p["slug"]]
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["description"], "datePublished": p["date"],
          "author": {"@type": "Organization", "name": "Kyttos"}}
    if SITE: ld["mainEntityOfPage"] = f"{SITE}/blog/{p['slug']}.html"
    body = (f'<article class="article"><header><p class="topic">{inline(p["topic"])}</p><h1>{inline(p["title"])}</h1><p class="quiet">The Kyttos team, {p["day"]}. {p["minutes"]} min read.</p></header>'
            f'{thumb(p)}<div class="prose">{p["html"]}</div>'
            + (f'<p class="guide-links"><b>Label guides:</b> {", ".join(f"""<a href="../guides/{g["slug"]}.html">{inline(g.get("short") or g["name"][0].upper() + g["name"][1:])}</a>""" for g in related)}</p>' if related else "")
            + f'<aside class="callout"><p>Don’t memorize the list. Scan the label.</p><p class="plain">Kyttos checks a packet for everyone you feed, and shows you the word that matters.</p>'
            f'<div class="act"><a class="btn" href="../index.html#get" data-get="blog-post">{APPLE}Get Kyttos for iPhone</a><a class="more" href="../index.html?pick={p["for"]}#check">Try it first</a></div></aside>'
            + (f'<section class="sources"><h2>Sources</h2>{p["sources"]}</section>' if p["sources"] else "")
            + '<p class="quiet note">This post is general information, not medical advice. Ask your doctor or dietitian about your own case.</p></article>'
            + f'<section class="next"><div class="wrap"><h2>Read next</h2><ul class="posts">{"".join(card(q, "", "h3") for q in more)}</ul></div></section>')
    (BLOG / f"{p['slug']}.html").write_text(page(p["title"] + " · Kyttos", p["description"], body, f"blog/{p['slug']}.html", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'), encoding="utf-8")
body = f'<div class="wrap blog"><h1>Labels, explained</h1><p class="lead">Short answers to the questions people ask with a packet in their hand.</p><ul class="posts">{"".join(card(p, "", "h2") for p in posts)}</ul></div>'
(BLOG / "index.html").write_text(page("Blog: food labels, explained · Kyttos", "Plain answers about allergens, gluten, lactose, FODMAPs and sugar on food labels.", body, "blog/index.html"), encoding="utf-8")
put("posts", "".join(card(p, "blog/", "h3") for p in posts[:3]))
print(len(posts), "posts")

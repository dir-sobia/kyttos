"""Shared by build-blog.py and build-guides.py: the page frame and a tiny Markdown."""
import re
from html import escape
from pathlib import Path

PUBLISHED = False   # True removes noindex from posts and guides
SITE = ""           # for example "https://example.com", with no slash at the end
HERE = Path(__file__).parent
APPLE = '<svg class="apple" viewBox="0 0 24 24" aria-hidden="true"><use href="#apple"/></svg>'
SYMBOL = re.search(r'<symbol id="apple".*?</symbol>', (HERE / "index.html").read_text(), re.S).group(0)


def curl(t):
    return re.sub(r'"([^"]+)"', r"“\1”", t)


def inline(t):
    t = re.sub(r"(?<=\w)'(?=\w)", "’", escape(curl(t), quote=False)).replace("s' ", "s’ ")
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)


def html(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        if lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:])}</h2>"); lines = lines[1:]
        if lines and all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "</ul>")
        elif lines and all(l.startswith("| ") for l in lines):
            rows = [[c.strip() for c in l.strip("| ").split(" | ")] for l in lines]
            out.append('<ul class="lookfor">' + "".join(f'<li><a href="#check" data-word="{escape(a.lower())}">{inline(a)}</a><p>{inline(b)}</p></li>' for a, b in rows) + "</ul>")
        elif lines:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def read(path):
    head, body = path.read_text(encoding="utf-8").split("\n\n", 1)
    text, _, sources = body.partition("\n## Sources\n")
    return dict(line.split(": ", 1) for line in head.splitlines()) | dict(slug=path.stem, body=text, sources=html(sources) if sources else "")


def page(title, desc, body, path, extra="", scripts=""):
    robots = "" if PUBLISHED else '<meta name="robots" content="noindex">'
    canon = f'<link rel="canonical" href="{SITE}/{path}">' if SITE else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{inline(title)}</title><meta name="description" content="{escape(curl(desc))}">{robots}{canon}
<meta property="og:title" content="{escape(curl(title))}"><meta property="og:description" content="{escape(curl(desc))}"><link rel="icon" href="../favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="../favicon-32x32.png"><link rel="icon" type="image/png" sizes="16x16" href="../favicon-16x16.png"><link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png"><link rel="manifest" href="../site.webmanifest"><link rel="stylesheet" href="../styles.css">{extra}</head>
<body><a class="skip" href="#main">Skip to content</a><svg width="0" height="0" style="position:absolute" aria-hidden="true">{SYMBOL}</svg>
<header class="bar"><a class="mark" href="../index.html">Kyttos</a><nav aria-label="Main"><a href="../guides/index.html">Guides</a><a href="../blog/index.html">Blog</a></nav><a class="btn small" href="../index.html#get" data-get="page-header">{APPLE}Get the app</a></header>
<main id="main">{body}</main>
<footer class="foot"><p>Kyttos reads packaging. It isn’t medical advice. Always check the label yourself.</p><p><a href="../guides/index.html">Guides</a> <a href="../blog/index.html">Blog</a> <a href="../words/index.html">Word list</a> <a href="/privacy/">Privacy</a> <a href="/terms/">Terms</a> <a href="/consumer-health-data/">Consumer Health Data</a></p></footer>
<script src="../link.js"></script>{scripts}</body></html>
"""


def put(name, block):
    """Fill <!-- name -->…<!-- /name --> on the home page."""
    home = HERE / "index.html"
    s, n = re.subn(rf"<!-- {name} -->.*?<!-- /{name} -->", lambda _: f"<!-- {name} -->{block}<!-- /{name} -->", home.read_text(encoding="utf-8"), flags=re.S)
    assert n == 1, f"index.html has no {name} block"
    home.write_text(s, encoding="utf-8")


def guides():
    """Every guide, by file name."""
    return [read(p) for p in sorted((HERE / "guides/pages").glob("*.md"))]

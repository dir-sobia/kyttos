#!/usr/bin/env python3
"""Writes privacy/, terms/ and consumer-health-data/ index.html from docs/legal/*.md, using the site's page frame."""
import re, sys
from html import escape
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from parts import APPLE, HERE, SYMBOL, inline

LINKS = {"privacy-policy.md": "/privacy/", "terms-of-use.md": "/terms/", "consumer-health-data-policy.md": "/consumer-health-data/"}
PAGES = [
    ("privacy-policy.md", "privacy", "Kyttos Privacy Policy", "How the Kyttos iPhone app collects, uses, stores and deletes your information, and the choices and rights you have."),
    ("terms-of-use.md", "terms", "Kyttos Terms of Use", "The terms for using the Kyttos iPhone app, including subscriptions and how disputes are handled."),
    ("consumer-health-data-policy.md", "consumer-health-data", "Kyttos Consumer Health Data Privacy Policy", "How Kyttos handles consumer health data for people in Washington, Nevada and other US states with consumer health data laws."),
]

def fix(t):
    for k, v in LINKS.items():
        t = t.replace(f"]({k})", f"]({v})")
    return t

def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]

def blocks(lines):
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1; continue
        if l.strip() == "---":
            out.append("<hr>"); i += 1; continue
        m = re.match(r"(#{1,3}) (.*)", l)
        if m:
            n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); i += 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i]); i += 1
            head = cells(rows[0]); body = [cells(r) for r in rows[2:]]
            t = "<table><thead><tr>" + "".join(f'<th scope="col">{inline(c)}</th>' for c in head) + "</tr></thead><tbody>"
            for r in body:
                t += f'<tr><th scope="row">{inline(r[0])}</th>' + "".join(f'<td data-label="{escape(head[j+1], quote=True)}">{inline(c)}</td>' for j, c in enumerate(r[1:])) + "</tr>"
            out.append(t + "</tbody></table>"); continue
        if l.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:]); i += 1
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>"); continue
        if re.match(r"\d+\. ", l):
            items = []
            while i < len(lines) and re.match(r"\d+\. ", lines[i]):
                items.append(re.sub(r"^\d+\. ", "", lines[i])); i += 1
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ol>"); continue
        if l.startswith(">"):
            q = []
            while i < len(lines) and lines[i].startswith(">"):
                q.append(lines[i][1:].lstrip(" ") if lines[i] != ">" else ""); i += 1
            out.append('<blockquote class="callout-legal">' + "\n".join(blocks(q)) + "</blockquote>"); continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|- |\d+\. |\||>|---$)", lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append("<p>" + "<br>".join(inline(x) for x in para) + "</p>")
    return out

FOOT = '<footer class="foot"><p>Kyttos reads packaging. It isn’t medical advice. Always check the label yourself.</p><p><a href="../guides/index.html">Guides</a> <a href="../blog/index.html">Blog</a> <a href="../words/index.html">Word list</a> <a href="/privacy/">Privacy</a> <a href="/terms/">Terms</a> <a href="/consumer-health-data/">Consumer Health Data</a></p></footer>'

for src, slug, title, desc in PAGES:
    md = fix((HERE / "docs/legal" / src).read_text(encoding="utf-8"))
    body = "\n".join(blocks(md.splitlines()))
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{escape(desc)}"><meta name="robots" content="noindex">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><link rel="icon" href="../favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="../favicon-32x32.png"><link rel="icon" type="image/png" sizes="16x16" href="../favicon-16x16.png"><link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png"><link rel="manifest" href="../site.webmanifest"><link rel="stylesheet" href="../styles.css"></head>
<body><a class="skip" href="#main">Skip to content</a><svg width="0" height="0" style="position:absolute" aria-hidden="true">{SYMBOL}</svg>
<header class="bar"><a class="mark" href="../index.html">Kyttos</a><nav aria-label="Main"><a href="../guides/index.html">Guides</a><a href="../blog/index.html">Blog</a></nav><a class="btn small" href="../index.html#get" data-get="page-header">{APPLE}Get the app</a></header>
<main id="main" class="doc legal">
{body}
</main>
{FOOT}
<script src="../link.js"><\/script></body></html>
"""
    (HERE / slug).mkdir(exist_ok=True)
    (HERE / slug / "index.html").write_text(html, encoding="utf-8")
    print("wrote", slug)

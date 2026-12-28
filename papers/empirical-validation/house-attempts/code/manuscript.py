"""Create the article and evidence supplement from editable, structured sources."""
from __future__ import annotations

import argparse
from base64 import b64encode
from decimal import Decimal, ROUND_HALF_UP
from html import escape
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import unicodedata as ud
from xml.etree import ElementTree as ET

from sources import STUDY, require, rows

PAPER = STUDY/"paper"
ARTICLE = "when-bills-return"
SUPP = "evidence"
FIG = "figures/effects.svg"


def percent(x):
    return (Decimal(x)*100).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


def label(x):
    return f"{percent(x):+.2f}".replace("-", "−")


def effects():
    return [r for r in rows(STUDY/"results/trial-effects.csv")
            if r["profile"] == "reference" and r["return_draws"] == "fresh"]


def figure():
    titles = {"T": "Threshold", "A": "Amendment", "R": "Return", "TA": "T × A",
              "TR": "T × R", "AR": "A × R", "TAR": "T × A × R"}
    data = effects()
    require([r["contrast"] for r in data] == list(titles), "Unexpected contrasts")
    s = ['<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" '
         'width="800" height="321" viewBox="0 0 800 321">',
         '<title id="title">Changes in passage per submitted proposal</title>',
         '<desc id="desc">Percentage points and simultaneous 95% intervals. '
         +". ".join(titles[r["contrast"]]+" "+label(r["effect"])+" ("+label(r["simultaneous_low"])+
                    " to "+label(r["simultaneous_high"])+")" for r in data)+'.</desc>',
         '<rect width="800" height="321" fill="white"/>',
         '<g font-family="Carlito, sans-serif" font-size="19" fill="#173439">']
    def x(v):
        return round(395+11.25*float(v), 2)
    for value in (-20, -10, 0, 10, 20):
        at = x(value)
        color = "#536969" if value==0 else "#c3d5d3"
        s.append(f'<path d="M{at},8 V274" stroke="{color}" stroke-width="1.5"/>')
        tick = str(value).replace("-", "−")
        s.append(f'<text x="{at}" y="303" text-anchor="middle">{tick}</text>')
    s += ['<path d="M4,122 H791" stroke="#c3d5d3" stroke-width="1.5"/>',
          '<text x="790" y="303" text-anchor="end">points</text>']
    for i, r in enumerate(data):
        y = 25 + 37*i + 10*(i>=3)
        a, m, b = [x(Decimal(r[k])*100) for k in ("simultaneous_low","effect","simultaneous_high")]
        color = "#8d3718" if m<x(0) else "#07665f"
        shape = (f'<rect x="{m-6}" y="{y-6}" width="12" height="12" fill="{color}"/>'
                 if m<x(0) else f'<circle cx="{m}" cy="{y}" r="7" fill="{color}"/>')
        s += [f'<text x="5" y="{y+6}">{titles[r["contrast"]]}</text>',
              f'<path d="M{a},{y-7} v14 m0,-7 H{b} m0,-7 v14" stroke="{color}" stroke-width="3" fill="none"/>',
              shape, f'<text x="790" y="{y+6}" text-anchor="end">{label(r["effect"])}</text>']
    return "\n".join(s+["</g></svg>\n"]).encode()


def run(*args, **kwargs):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, **kwargs).stdout


def compose(doc, css, svg):
    body = run("pandoc","--from=markdown-smart-implicit_figures","--to=html5",
               "--wrap=none", str(PAPER/(doc+".md"))).decode()
    head, = re.findall(r'<h1[^>]*>([^<]+)</h1>', body)
    titles = re.findall(r'<section id="([^"]+)" class="page">\s*<h2>([^<]+)</h2>', body)
    intro, = re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>', body)
    require(len(titles)+1 == body.count("<h2"), "Page titles")
    toc = "\n".join(f'<li><a href="#{i}">{n}</a></li>' for i,n in [intro]+titles)
    body = re.sub(r'<colgroup>.*?</colgroup>\s*', '', body, flags=re.S)
    def table(m):
        n, caption, contents = m.groups()
        contents = contents.replace("<th ", '<th scope="col" ')
        contents = re.sub(r'(<tbody>.*?</tbody>)',
                          lambda t: re.sub(r'(<tr[^>]*>\s*)<td\b([^>]*)>(.*?)</td>',
                                           r'\1<th scope="row"\2>\3</th>', t[1], flags=re.S),
                          contents, flags=re.S)
        return (f'<div class="table-wrap" role="region" aria-labelledby="table-{n}" tabindex="0">\n'
                f'<table><caption id="table-{n}">Table {n}. {caption}</caption>\n{contents}</table>\n</div>')
    body = re.sub(r'<p>Table ([A-Z]?\d+)\. ([^<]+)</p>\s*<table[^>]*>\s*(.*?)</table>',
                  table, body, flags=re.S)
    require(body.count("<table") == body.count("<caption"), "Uncaptioned table")
    if doc==ARTICLE:
        require(body.count(FIG)==1, "Missing figure")
        body = body.replace(FIG, "data:image/svg+xml;base64,"+b64encode(svg).decode())
    require(not re.search(r'(href|src)="(?!https://|#|data:image/svg\+xml;)', body),
            "Unexpected external resource or file link")
    category = "article" if doc==ARTICLE else "supplement"
    return f"""<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(head)}</title>
<style>
{css}</style>
</head>
<body class="{category}">
<nav class="skip" aria-label="Contents"><details><summary>Contents</summary><ol>{toc}</ol></details></nav>
<main>
{body}</main>
</body>
</html>
"""


def pdf_text(file):
    return ud.normalize("NFKC",run("pdftotext", str(file), "-").decode())


def pdf_checks(pdf, html, article):
    run("qpdf", "--check", str(pdf))
    data = run("pdfinfo",str(pdf)).decode()
    require(re.search(r"Tagged:\s+yes",data) and not re.search(r"^(Author|Subject|Keywords):",data,re.M)
            and re.search(r"JavaScript:\s+no",data), "Expected tagged, anonymous PDF without scripts")
    tags = run("pdfinfo","-struct",str(pdf)).decode()
    for tag, expected in [("H1",1), ("H2",12 if article else 13), ("Figure",int(article)),
                          ("Table",7 if article else 11), ("Caption",7 if article else 11)]:
        require(len(re.findall(r"^ *"+tag+r"\b",tags,re.M))==expected, f"{tag} in {pdf.name}")
    if article:
        require('Figure ["Figure 1.' in tags, "Missing figure alternative")
    urls = {t.split()[-1] for t in run("pdfinfo","-url",str(pdf)).decode().splitlines()[1:]}
    require(urls==set(re.findall(r'href="(https://[^"]+)"',html.read_text())), "PDF link set")
    fonts = run("pdffonts",str(pdf)).decode().splitlines()[2:]
    require(fonts and all(row.split()[-5:-2]==["yes"]*3 for row in fonts), "Font embedding and Unicode")
    boxes = ET.fromstring(run("pdftotext","-bbox",str(pdf),"-"))
    for p in boxes.findall(".//{*}page"):
        for w in p.findall(".//{*}word"):
            a,b,c,d = [float(w.get(k)) for k in ("xMin","yMin","xMax","yMax")]
            require(68<=a<c<=544 and 20<=b<d<=774,(a,b,c,d))


def render(doc, out, verify):
    svg = figure()
    if doc == ARTICLE:
        (out/FIG).parent.mkdir(exist_ok=True,parents=True)
        (out/FIG).write_bytes(svg)
    html = out/(doc+".html")
    pdf = out/(doc+".pdf")
    html.write_text(compose(doc, (PAPER/"print.css").read_text(), svg))
    run("weasyprint", "--pdf-tags", str(html), str(pdf))
    pdf_checks(pdf, html, doc==ARTICLE)
    text = pdf_text(pdf)
    pages = text.rstrip().split("\f")
    require(len(pages)==(12 if doc==ARTICLE else 13) and all(len(p.split())>200 for p in pages),
            "Check pagination or fonts")
    print(doc,len(pages),"pages, words by page", *(len(p.split()) for p in pages))
    if verify:
        pdf_checks(PAPER/pdf.name, PAPER/html.name, doc==ARTICLE)
        for f in [html]+([out/FIG] if doc==ARTICLE else []):
            require(f.read_bytes()==(PAPER/f.relative_to(out)).read_bytes(),"Different "+f.name)
        require(text==pdf_text(PAPER/pdf.name), "Different PDF text or pagination in "+doc)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    p.add_argument("--out",type=Path,default=PAPER)
    p.add_argument("documents",nargs="*")
    args = p.parse_args()
    with TemporaryDirectory() as scratch:
        out = Path(scratch) if args.check else args.out
        out.mkdir(parents=True,exist_ok=True)
        for doc in args.documents or (ARTICLE,SUPP):
            require(doc in (ARTICLE,SUPP), "Unknown document")
            render(doc,out,args.check)


if __name__=="__main__":
    main()

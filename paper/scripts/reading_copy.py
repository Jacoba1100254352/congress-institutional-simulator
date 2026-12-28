#!/usr/bin/env python3
"""Produce a reflowable alternative to the review PDF. Only writing needs Pandoc."""
import argparse
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess

PAPER = Path(__file__).resolve().parents[1]
SOURCE = PAPER / "acm-ci-framework/acm-ci-framework.tex"
TARGET = PAPER / "evidence/framework.html"
TABLES = ("framework_contrast", "framework_groups")


def fingerprint():
    h = sha256()
    for f in (SOURCE, PAPER / "references.bib", *(PAPER / "figures" / f"{k}.tex" for k in TABLES)):
        h.update(f.read_bytes())
    return h.hexdigest()


def convert(source):
    title = re.search(r"\\title\[.*?\]\{(.*?)\}", source)[1]
    subtitle = re.search(r"\\subtitle\{(.*?)\}", source)[1]
    start = source.index(r"\begin{abstract}")
    tex = source[start:source.index(r"\bibliographystyle")]
    tex = tex.replace(r"\begin{abstract}", r"\section*{Abstract}").replace(r"\end{abstract}", "")
    tex = re.sub(r"\\begin\{CCSXML\}.*?\\maketitle", "", tex, flags=re.S)
    tex = re.sub(r"\\begin\{figure\}.*?\\Description\{(.*?)\}.*?\\end\{figure\}",
                 r"\n\nFigure 1. \1\n", tex, flags=re.S)
    for k in TABLES:
        table = (PAPER / "figures" / f"{k}.tex").read_text()
        tex = tex.replace(r"\input{figures/" + k + "}", re.sub(r"\\Description\{.+\}", "", table))
    tex = tex.replace(r"\ref{tab:contrast}", "1").replace(r"\ref{tab:denominators}", "2")
    html = subprocess.run([
        "pandoc", "--from=latex", "--to=html5", "--math-method=mathml", "--citeproc",
        "--bibliography=" + str(PAPER / "references.bib"), "--shift-heading-level-by=1",
        "--wrap=none", "--fail-if-warnings"
    ], input=tex, text=True, check=True, stdout=subprocess.PIPE).stdout
    html = html.replace('<div id="refs"', '<h2>References</h2>\n<div id="refs"')
    html = html.replace("<th ", '<th scope="col" ')
    html = re.sub(r'(<tr>\s*)<td (.*?)>([^<]+)</td>', r'\1<th scope="row" \2>\3</th>', html)
    html = re.sub(r'<table id="(.*?)">', r'<div class="wide" role="region" tabindex="0" aria-labelledby="\1-caption"><table id="\1">', html)
    html = html.replace("</table>", "</table></div>")
    for n, key in enumerate(("contrast", "denominators"), 1):
        html = html.replace("<caption>", f'<caption id="tab:{key}-caption">Table {n}. ', 1)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="source-sha256" content="{fingerprint()}">
<title>{escape(title)}</title>
<style>
body {{margin: 2em auto 5em; max-width: 72ch; padding: 0 1em; color: #16252a; font: 1.16rem/1.55 Georgia,serif}}
h1,h2,h3,caption {{line-height: 1.2; text-wrap:balance}} h2 {{margin-top:1.75em}}
a {{color:#09526a}} a:focus-visible,.wide:focus-visible {{outline: 3px solid #974400; outline-offset:2px}}
math[display=block],.wide {{overflow:auto; margin: 1.2em 0}}
table {{border-collapse:collapse; font: .93rem/1.45 system-ui,sans-serif; width:100%; font-variant-numeric:tabular-nums}}
th,td {{border-bottom:1px solid #9caeaf; padding:.5em}} th[scope=col] {{border-bottom:2px solid #16252a}}
caption {{text-align:left; margin-bottom:.5em; font-weight:bold}} .csl-entry {{margin:1em 0}}
code,a {{overflow-wrap:anywhere}}
</style></head>
<body><main>
<h1>{escape(title)}</h1><p><strong>{escape(subtitle)}</strong></p>
{html}</main></body></html>
"""


class Structure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.tables, self.captions = set(), set(), 0, 0
        self.rows, self.cols, self.h1, self.math = 0, 0, 0, 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {"script", "iframe", "img"}:
            raise ValueError(tag)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError("Duplicate HTML ID")
            self.ids.add(attrs["id"])
        if attrs.get("href", "").startswith("#"):
            self.links.add(attrs["href"][1:])
        if "aria-labelledby" in attrs:
            self.links.add(attrs["aria-labelledby"])
        self.tables += tag == "table"
        self.captions += tag == "caption"
        self.rows += attrs.get("scope") == "row"
        self.cols += attrs.get("scope") == "col"
        self.h1 += tag == "h1"
        self.math += tag == "math"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    source = SOURCE.read_text()
    content = convert(source) if args.write else TARGET.read_text()
    doc = Structure()
    doc.feed(content)
    doc.close()
    cited = set(",".join(re.findall(r"\\cite[tp]\{([^}]+)\}", source)).split(","))
    if (doc.tables, doc.captions, doc.rows, doc.cols, doc.h1) != (2, 2, 11, 11, 1):
        raise ValueError(f"Check the HTML tables and headings: {doc.tables} {doc.captions} {doc.rows} {doc.cols} {doc.h1}")
    if doc.links - doc.ids or cited != {k[4:] for k in doc.ids if k.startswith("ref-")}:
        raise ValueError("Unresolved internal reference or cited work")
    if doc.math < 4 or fingerprint() not in content or any(s not in content for s in (
            'lang="en"', "Figure 1.", "0.11195", "OpenAI ChatGPT", "References")):
        raise ValueError("Stale or incomplete reading copy")
    if args.write:
        TARGET.write_text(content, encoding="utf-8")
    print(f"Reading copy verified with {len(cited)} references, {doc.tables} tables and MathML")


if __name__ == "__main__":
    main()

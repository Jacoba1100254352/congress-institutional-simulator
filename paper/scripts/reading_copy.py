#!/usr/bin/env python3
"""Produce a reflowable alternative to the review PDF. Only writing needs Pandoc."""
import argparse
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess

import odd_reading

PAPER = Path(__file__).resolve().parents[1]
SOURCE = PAPER / "acm-ci-framework/acm-ci-framework.tex"
TARGET = PAPER / "evidence/framework.html"
TABLES = ("framework_contrast", "framework_groups")


def fingerprint(appendix):
    h = sha256()
    files = odd_reading.inputs() if appendix else (
        SOURCE, PAPER / "references.bib", *(PAPER / "figures" / f"{k}.tex" for k in TABLES))
    for f in files:
        h.update(f.read_bytes())
    return h.hexdigest()


def article(tex):
    tex = re.sub(r"\\begin\{figure\}.*?\\Description\{(.*?)\}.*?\\end\{figure\}",
                 r"\n\nFigure 1. \1\n", tex, flags=re.S)
    for k in TABLES:
        table = (PAPER / "figures" / f"{k}.tex").read_text()
        tex = tex.replace(r"\input{figures/" + k + "}", re.sub(r"\\Description\{.+\}", "", table))
    tex = tex.replace(r"\ref{tab:contrast}", "1").replace(r"\ref{tab:denominators}", "2")
    return tex, {"tab:contrast": "Table 1.", "tab:denominators": "Table 2."}


def convert(source, appendix):
    title = re.search(r"\\title(?:\[.*?\])?\{(.*?)\}", source)[1]
    subtitle = re.search(r"\\subtitle\{(.*?)\}", source)
    subhead = f"<p><strong>{escape(subtitle[1])}</strong></p>" if subtitle else ""
    start = source.index(r"\begin{abstract}")
    tex = source[start:source.index(r"\bibliographystyle")]
    tex = tex.replace(r"\begin{abstract}", r"\section*{Abstract}").replace(r"\end{abstract}", "")
    tex = re.sub(r"\\begin\{CCSXML\}.*?\\maketitle", "", tex, flags=re.S)
    tex, labels = odd_reading.adapt(tex) if appendix else article(tex)
    html = subprocess.run([
        "pandoc", "--from=latex", "--to=html5", "--math-method=mathml", "--citeproc",
        "--bibliography=" + str(PAPER / "references.bib"), "--shift-heading-level-by=1",
        "--metadata=link-citations:true", "--wrap=none", "--fail-if-warnings"
    ], input=tex, text=True, check=True, stdout=subprocess.PIPE).stdout
    html = html.replace('<div id="refs"', '<h2>References</h2>\n<div id="refs"')
    # Display equations scroll independently on narrow screens.
    html = re.sub(r'(<math\b[^>]*\bdisplay="block")', r'\1 tabindex="0"', html)
    html = re.sub(r"<th(?=[ >])", '<th scope="col"', html)
    html = re.sub(r'(<tr>\s*)<td([^>]*)>(.*?)</td>', r'\1<th scope="row"\2>\3</th>', html)
    html = re.sub(r'<table id="(.*?)">', r'<div class="wide" role="region" tabindex="0" aria-labelledby="\1-caption"><table id="\1">', html)
    html = html.replace("</table>", "</table></div>")
    for key, label in labels.items():
        html = html.replace("<caption>", f'<caption id="{key}-caption">{label} ', 1)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="source-sha256" content="{fingerprint(appendix)}">
<title>{escape(title)}</title>
<style>
body {{margin: 2em auto 5em; max-width: 72ch; padding: 0 1em; color: #16252a; font: 1.16rem/1.55 Georgia,serif}}
h1,h2,h3,caption {{line-height: 1.2; text-wrap:balance}} h2 {{margin-top:1.75em}}
a {{color:#09526a}} a:focus-visible,.wide:focus-visible,math[display=block]:focus-visible {{outline: 3px solid #974400; outline-offset:2px}}
math[display=block],.wide {{overflow:auto; margin: 1.2em 0}}
table {{border-collapse:collapse; font: .93rem/1.45 system-ui,sans-serif; width:100%; font-variant-numeric:tabular-nums}}
th,td {{border-bottom:1px solid #9caeaf; padding:.5em}} th[scope=col] {{border-bottom:2px solid #16252a}}
caption {{text-align:left; margin-bottom:.5em; font-weight:bold}} .csl-entry {{margin:1em 0}}
p,h1,h2,h3,h4,li,.csl-entry,code,a {{overflow-wrap:anywhere}} math[display=block] {{max-width:100%;display:block}}
td {{vertical-align:top}} th[scope=row] {{vertical-align:top}}
@media(max-width:40em) {{body {{margin:1em auto;padding:0 .7em}} h1 {{font-size:1.6em}}}}
</style></head>
<body><main>
<h1>{escape(title)}</h1>{subhead}
{html}</main></body></html>
"""


class Structure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.tables, self.captions = set(), set(), 0, 0
        self.rows, self.cols, self.h1, self.math = 0, 0, 0, 0
        self.labels = set()
        self.figures = {}
        self.chart = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {"script", "iframe", "img"}:
            raise ValueError(tag)
        if tag == "math" and attrs.get("display") == "block" and attrs.get("tabindex") != "0":
            raise ValueError("Scrollable equation must be reachable by keyboard")
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError("Duplicate HTML ID")
            self.ids.add(attrs["id"])
        if attrs.get("href", "").startswith("#"):
            self.links.add(attrs["href"][1:])
        if "aria-labelledby" in attrs:
            self.links.add(attrs["aria-labelledby"])
            if attrs.get("tabindex") == "0" and attrs.get("role") == "region":
                self.labels.add(attrs["aria-labelledby"])
        if tag == "table":
            key = attrs["id"]
            if key.startswith("fig:"):
                self.chart = self.figures[key] = []
        if self.chart is not None:
            if tag == "tr":
                self.chart.append([])
            elif tag in {"td", "th"}:
                self.chart[-1].append("")
        self.tables += tag == "table"
        self.captions += tag == "caption"
        self.rows += attrs.get("scope") == "row"
        self.cols += attrs.get("scope") == "col"
        self.h1 += tag == "h1"
        self.math += tag == "math"

    def handle_endtag(self, tag):
        if tag == "table":
            self.chart = None

    def handle_data(self, data):
        if self.chart and self.chart[-1] and data.strip():
            self.chart[-1][-1] += data


def check(source, content, appendix):
    doc = Structure()
    doc.feed(content)
    doc.close()
    cited = set(",".join(re.findall(r"\\cite[tp]\{([^}]+)\}", source)).split(","))
    counts = (15, 15, 120, 74, 1) if appendix else (2, 2, 11, 11, 1)
    if (doc.tables, doc.captions, doc.rows, doc.cols, doc.h1) != counts or len(doc.labels) != doc.tables:
        raise ValueError(f"Check the HTML tables and headings: {doc.tables} {doc.captions} {doc.rows} {doc.cols} {doc.h1}")
    references = {"ref-" + k for k in cited}
    if doc.links - doc.ids or references - doc.links or references != {k for k in doc.ids if k.startswith("ref-")}:
        raise ValueError("Unresolved internal reference or cited work")
    if doc.math < 80 or fingerprint(appendix) not in content or any(s not in content for s in (
            'lang="en"', "Figure 1.", "134 of 135", "OpenAI ChatGPT", "References")):
        raise ValueError("Stale or incomplete reading copy")
    if appendix and (len(doc.figures) != 2 or content.count("Note:") != 6):
        raise ValueError("Missing appendix figure or note")
    for key, chart in doc.figures.items():
        if chart != list(odd_reading.chart_rows(key)):
            raise ValueError(f"Check the chart values for {key}")
    print(f"Reading copy verified with {len(cited)} references, {doc.tables} tables and {doc.math} MathML expressions")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    copies = {}
    for src, target in ((SOURCE, TARGET), (odd_reading.SOURCE, odd_reading.TARGET)):
        source, appendix = src.read_text(), src == odd_reading.SOURCE
        content = convert(source, appendix) if args.write else target.read_text()
        check(source, content, appendix)
        copies[target] = content
    if args.write:
        for target, content in copies.items():
            target.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()

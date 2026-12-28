"""Adapt the appendix's print tables and charts for Pandoc. No TeX build required."""
from pathlib import Path
import re

from generate_figures import PAPER_CSV_PATH, TIMELINE_SERIES, read_timeline


PAPER = Path(__file__).resolve().parents[1]
SOURCE = PAPER / "technical-appendix/odd-d-appendix.tex"
TARGET = PAPER / "evidence/odd-d-appendix.html"
CHAMPIONS = PAPER.parent / "reports/chamber-family-champions.md"
INPUT = re.compile(r"\\input\{(figures/[\w_]+)\}")


def inputs():
    yield from (SOURCE, PAPER / "references.bib", PAPER_CSV_PATH, CHAMPIONS,
                PAPER / "scripts/generate_figures.py")
    for name in INPUT.findall(SOURCE.read_text()):
        yield PAPER / (name + ".tex")


def chart_rows(key):
    if key == "fig:appendix-timeline-contention":
        eras, values = read_timeline(PAPER_CSV_PATH)
        yield ["System", *(f"E{i+1}" for i in range(len(eras)))]
        for scenario, label, *_ in TIMELINE_SERIES:
            yield [label, *(f"{values[e][scenario]['contention']:.3f}" for e in eras)]
    elif key == "fig:chamber-productivity-compromise":
        yield ["Family", "Selected system", "Productivity", "Revision moderation"]
        for line in CHAMPIONS.read_text().splitlines():
            if line.startswith("| ") and not line.startswith(("| Family |", "| ---")):
                family, system, _, prod, rev, *_ = line.strip("|").strip().split(" | ")
                yield [family, system, prod, rev]
    else:
        raise ValueError(f"Missing data equivalent for {key}")


def tabulate(block, key):
    """One header per table. Keep full notes and captions, drop only print decoration."""
    caption = re.search(r"\\caption\{(.+)\}", block)[1]
    note = re.search(r"\\par\\smallskip\\\w+ (.*)", block)
    note_text = note[1] if note else ""
    if key == "tab:scenario-averages":
        # Allow line wrapping at the addition signs in the long profile formula.
        note_text = re.sub(r"\$([^$]+)\$", lambda m: "$" + m[1].replace("+", "$ $+") + "$", note_text)
    if key.startswith("fig:"):
        rows = [" & ".join(row) + r" \\" for row in chart_rows(key)]
    else:
        block = re.sub(r"\\endfirsthead.*?\\endlastfoot", "", block, flags=re.S)
        grid = block.split(r"\toprule")[1].split(r"\bottomrule")[0].split(r"\end{longtable}")[0]
        grid = re.sub(r"\\colorbox\{black!\d+\}\{\\makebox\[[\d.]+mm\]\[c\]\{\\strut "
                      r"(?:\\color\{\w+\})?(\\textbf\{[^}]*\}|[^{}]*)\}\}", r"\1", grid)
        rows = [s.strip() for s in grid.splitlines() if s.strip() and s.strip() != r"\midrule"]
    width = rows[0].count(" & ") + 1
    if any(row.count(" & ") + 1 != width or not row.endswith(r"\\")
           or r"\colorbox" in row for row in rows):
        raise ValueError(f"Unrecognized row in {key}")
    return "\n".join(["", r"\begin{table}", r"\caption{" + caption + "}", r"\label{" + key + "}",
                      r"\begin{tabular}{" + "l" * width + "}", r"\toprule", rows[0], r"\midrule",
                      *rows[1:], r"\bottomrule", r"\end{tabular}", r"\end{table}", "",
                      note_text, ""])


def adapt(tex):
    numbers, labels = {}, {}
    section = subsection = 0
    for match in re.finditer(r"\\(section|subsection|label)\{(.*?)\}", tex):
        kind, value = match.groups()
        if kind == "section":
            section, subsection = section + 1, 0
        elif kind == "subsection":
            subsection += 1
        elif value.startswith("sec:"):
            numbers[value] = f"{section}.{subsection}" if subsection else str(section)

    def insert_file(match):
        if match[1].endswith(("timeline_contention", "chamber_productivity_compromise")):
            return match[0]
        return (PAPER / (match[1] + ".tex")).read_text()

    def table(match):
        block = match[0]
        key = re.search(r"\\label\{([^}]+)\}", block)[1]
        kind = "Figure" if key.startswith("fig:") else "Table"
        numbers[key] = str(1 + sum(k[:4] == key[:4] for k in labels))
        labels[key] = f"{kind} {numbers[key]}."
        return tabulate(block, key)

    tex = INPUT.sub(insert_file, tex)
    tex = re.sub(r"\\begin\{(table\*?|figure|longtable)\}.*?\\end\{\1\}", table, tex, flags=re.S)
    tex = re.sub(r"\\(begingroup|scriptsize|endgroup|clearpage)\b|\\setlength.*", "", tex)
    tex = re.sub(r"\\ref\{(.*?)\}", lambda m: r"\hyperref[" + m[1] + "]{" + numbers[m[1]] + "}", tex)
    tex = re.sub(r"\\path\{(.*?)\}", lambda m: r"\texttt{" + m[1].replace("_", r"\_") + "}", tex)
    tex = re.sub(r"\{\\rm (\w+)\}", r"{\\mathrm{\1}}", tex)
    return tex.replace(r"\paragraph", r"\subsubsection"), labels

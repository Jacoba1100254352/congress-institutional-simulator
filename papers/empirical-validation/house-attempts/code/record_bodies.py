"""Read individual and collective printings separately using the Record motion index."""

from __future__ import annotations

import argparse
import html
import re
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from inventory import COVERAGE
from primary import LOCATOR
from record_evidence import pages
from sources import DATA, digest, order, require, rows, write_jsonl

from corrected import CORRECTED

# These refer to the heading on the page, not the question put to the House.
HEADINGS = {
    "116-hr-925": ("H.R. 295", "wrong_number"),
    "117-hr-8982": ("H.. 8982", "missing_r"),
    "118-hr-9566": ("9566", "number_only"),
    "117-hr-8888": ("The text of the bill is as follows:", "missing_heading"),
}
START = {"116-hr-3349": "SEC. 2. AUTHORIZATION TO ESTABLISH", "117-hr-1281": "SECTION 1. NAME OF DEPARTMENT"}
# House pages are read in the order returned by pdftotext -raw. Retain
# a form feed for each page boundary even when a word is split there.
BREAK = re.compile(r"VerDate[^\f]+\fCONGRESSIONAL RECORD[^\n]*\n")
SPEAKER = re.compile(r"^The SPEAKER(?: pro tempore)?(?:\.| \()", re.M)
TITLE = re.compile(r"^Amend the title\b", re.M)
HEADING = re.compile(r"^(?:H\. ?R\.|S\.|H\. ?Res\.|H\. ?Con\. ?Res\.|H\. ?J\. ?Res\.) \d+\.?\s*$", re.M | re.I)
PRINTED = re.compile(r"\bH([1-9]\d{1,5})\b")
ENACT = "Be it enacted"
DEST = DATA / "printing"


def checksum(body):
    return sha256(body.encode()).hexdigest()


def group_boundary(body):
    # Legislative titles in the next heading appear on separate capitalized
    # lines and sometimes follow a one-character Record divider.
    lines = body.splitlines()
    while lines and (
        not lines[-1].strip()
        or lines[-1] == "f"
        or lines[-1].isnumeric()
        or (lines[-1].isupper() and not lines[-1].endswith("."))
    ):
        lines.pop()
    return "\n".join(lines).strip()


def index():
    keys = {r["linked_key"]: r for r in rows(COVERAGE / "phrase-index.csv") if r["linked_key"]}
    group = {r["record_day"][:4] + "-" + r["roll"]: r for r in rows(DATA / "collective-rolls.csv")}
    starts = defaultdict(list)
    for q in rows(CORRECTED / "ledger.csv"):
        if q["phase"] != "passage" or q["path"] != "suspension":
            continue
        vote = q["collective_roll"]
        loc = keys[vote or q["key"]]
        require(loc["source"].split("#")[0].endswith("-house.pdf"), q["key"])
        if vote:
            require(q["bill_id"] in group[vote]["focal_measures"].split("|"), q["key"])
        starts[loc["package"]].append(
            (q, int(loc["pdf_page"]), int(group[vote]["pdf_page"]) if vote else int(loc["pdf_page"]) + 1)
        )
    return starts


def heading(text, b):
    if b in HEADINGS:
        literal, kind = HEADINGS[b]
        return list(re.finditer("^" + re.escape(literal) + r"[ \t]*\n", text, re.M)), kind
    n = b.split("-")[-1]
    return list(re.finditer(r"^H\. ?R\. " + n + r"[ \t]*\n", text, re.M)), "numbered"


def printings(raw, meta, cases):
    paper = raw.split("\f")
    cleaned = BREAK.sub("\n\f\n", raw)
    breaks = [0] + [m.end() for m in re.finditer("\f", cleaned)]
    require(len(paper) == len(breaks), meta["package"])
    used = set()
    for q, left_page, right_page in sorted(cases, key=lambda x: (x[1], int(x[0]["display"]))):
        b, key, group = q["bill_id"], q["key"], q["collective_roll"]
        locs, kind = heading(cleaned, b)
        candidates = [
            m
            for m in locs
            if m.start() not in used
            and breaks[left_page - 1]
            <= m.start()
            < (breaks[right_page] if right_page < len(breaks) else len(cleaned))
        ]
        require(candidates, (key, left_page, right_page, kind))
        # A fresh motion can use the same bill heading on the same printed page.
        m = candidates[0]
        used.add(m.start())
        page = cleaned[: m.start()].count("\f") + 1
        number = PRINTED.search(paper[page - 1][:1000])
        start = m.end()
        if b == "118-hr-766":
            require(cleaned[start:].startswith("[REPORT NO."), key)
            start = cleaned.index(ENACT, start, start + 300)
            kind = "report_caption"
        require(cleaned[start:].lstrip().startswith(START.get(b, ENACT)), (key, cleaned[start : start + 120]))
        end = SPEAKER.search(cleaned, start)
        require(end is not None, key)
        stop, reason = end.start(), "chair"
        if group:
            nxt = HEADING.search(cleaned, start, stop)
            if nxt:
                stop, reason = nxt.start(), "next_heading"
        title = TITLE.search(cleaned, start, stop)
        if title:
            stop, reason = title.start(), "separate_title"
        text = cleaned[start:stop].strip()
        if reason == "next_heading":
            text = group_boundary(text)
        require("VerDate" not in text, (b, "break"))
        yield dict(
            key=key,
            bill_id=b,
            measure_header=m[0].strip(),
            heading_kind=kind,
            scope=q["scope"],
            outcome=q["outcome"],
            collective_roll=group,
            day=meta["package"],
            page=page,
            printed="H" + number[1] if number else "",
            pdf_sha256=meta["sha256"],
            source=meta["source"] + f"#page={page}",
            heading_line=1 + cleaned[breaks[page - 1] : m.start()].count("\n"),
            boundary=reason,
            body=text,
            publication=q["publication"],
            vote_day=q["end_day"],
        )


def collect(folder, cached):
    issues = {r["package"]: r for r in rows(COVERAGE / "issue-inventory.csv") if r["book"] == "house"}
    for pkg, cases in sorted(index().items()):
        meta = issues[pkg]
        file = folder / (pkg + "-house.pdf")
        require(digest(file) == meta["sha256"], pkg)
        raw = pages(file, False, cached)
        require(checksum(raw) == meta["text_sha256"], pkg)
        yield from printings(raw, meta, cases)


def engrossment_pdf(raw, n):
    text = raw[raw.index(ENACT) : raw.rindex("Passed the House")]
    lines, counts = [], []
    for p, block in enumerate(text.split("\f"), 1):
        body = block.strip().splitlines()
        if p > 1:
            require(body[:2] == [str(p), "•HR " + n + " EH"], (n, p, body[:2]))
            body = body[2:]
        number = 1
        for line in body:
            if line.startswith("VerDate "):
                break
            match = re.fullmatch(r"(.+) (\d{1,2})", line)
            if match and int(match[2]) == number:
                line = match[1]
                number += 1
            lines.append(line)
        counts.append(number - 1)
    return "\n".join(lines), counts


def output(folder, b):
    c, _, n = b.split("-")
    pkg = "BILLS-" + c + "hr" + n + "eh"
    file = folder / (pkg + ".htm")
    if not file.exists():
        return {}
    text = html.unescape(file.read_text())
    require(
        f"[Congressional Bills {c}th Congress]" in text and f"[H.R. {n} Engrossed in House (EH)]" in text, b
    )
    start = text.index(ENACT)
    if "Passed the House" not in text[start:]:
        # The web transcriptions of these codification bills end mid-sentence.
        # Keep the printed columns and repeated table headers as observed.
        pdf = file.with_suffix(".pdf")
        raw = pages(pdf, False, False)
        require(
            b in ("117-hr-5961", "117-hr-5982", "118-hr-7339") and "Passed the House of Representatives" in raw,
            (b, "truncated"),
        )
        body, counts = engrossment_pdf(raw, n)
        require(counts[0] == 2 and max(counts) <= 26 and "Schedule of Laws Repealed" in body, b)
        return dict(
            version=pkg,
            url=f"{LOCATOR}{pkg}/pdf/{pdf.name}",
            sha256=digest(pdf),
            body=body,
            partial_html_url=f"{LOCATOR}{pkg}/html/{file.name}",
            partial_html_sha256=digest(file),
        )
    end = text.rindex("Passed the House", start)
    return dict(
        version=pkg,
        url=f"{LOCATOR}{pkg}/html/{file.name}",
        sha256=digest(file),
        body=text[start:end].strip(),
        partial_html_url="",
        partial_html_sha256="",
    )


def snapshot(folder, dest, cached):
    texts = list(collect(folder, cached))
    require(len(texts) == len(set(i["key"] for i in texts)) == 1973, "Expected 1,801 plus 172")
    bundle = []
    for m in texts:
        b, text = m["bill_id"], m["body"]
        require(m["printed"] and len(text) > 70 and (ENACT in text or b in START), b)
        require(
            "\\" not in text
            and not re.search(r"^The SPEAKER|\bsuspend the rules|^M(?:r|s|rs)\. [A-Z]+\.", text, re.M),
            b,
        )
        if m["outcome"] == "passed":
            eh = output(folder, b)
            require(eh and m["publication"] in ("unlinked:Engrossed in House", eh["version"]), m["key"])
            check = re.sub(r"\\\d+/\s*\d+\\|</?(INF|SUP)>", "", eh["body"])
            require("\\" not in check and "<" not in check and ">" not in check, b)
            bundle.append(dict(bill_id=b, **eh))
    require(len(bundle) == len({e["bill_id"] for e in bundle}) == 1778, "Engrossment coverage")
    write_jsonl(
        dest / "motions.jsonl.gz", sorted(texts, key=lambda m: (order(m["bill_id"]), m["page"], m["key"]))
    )
    write_jsonl(dest / "engrossed.jsonl.gz", sorted(bundle, key=lambda m: order(m["bill_id"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path, help="Source of daily PDFs and published versions")
    parser.add_argument("--out", type=Path, default=DEST)
    parser.add_argument("--verified-text", action="store_true", help="Reuse .raw files after checking hashes")
    opt = parser.parse_args()
    snapshot(opt.directory, opt.out, opt.verified_text)

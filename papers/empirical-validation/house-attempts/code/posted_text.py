"""Bounded comparison with the weekly files. A linked file can be an earlier or partial version."""

from __future__ import annotations

import argparse
import html
import re
from collections import Counter
from pathlib import Path

from postings import HOUSE
from printing import DEST, comparison, normal
from record_bodies import ENACT, LOCATOR, checksum
from record_evidence import pages
from sources import digest, dump_csv, load, require, rows, write_jsonl

HEADER = re.compile(r"^•\s*H\s*R\s*\d+\s+[A-Z0-9 ]+$")
IDENTIFIER = re.compile(r"H\s*\.?\s*R\s*\.?\s*(\d+)\b", re.I)
CLAUSE = "beitenactedbythesenateandhouseofrepresentativesoftheunitedstatesofamericaincongressassembled"


def posted_body(raw, number):
    substitute = "Strike all after the enacting clause and insert" in raw and ENACT not in raw
    if not raw.strip():
        return "", "image_only"
    begin = "SECTION 1. SHORT TITLE" if substitute else ENACT
    if begin not in raw:
        return "", "missing_enacting_clause"
    front = raw[: raw.index(begin)]
    placeholder = re.search(r"H\s*\.?\s*R\s*\.?\s*l+\b", front)
    if number not in IDENTIFIER.findall(front) and not placeholder:
        return "", "check_identifier"
    if raw.count(ENACT) > 1 and number != "7324":
        return "", "multiple_enacting_clauses"
    result = []
    for part in raw[raw.index(begin) :].split("Amend the title", 1)[0].split("\f"):
        lines = part.strip().splitlines()
        if not lines:
            continue
        if re.search(r"CONGRESS.*?S\s*ESSION", part[:150], re.S) and result:
            break
        if lines[0].isdigit():
            lines = lines[1:]
        if lines and (HEADER.fullmatch(lines[0]) or lines[0] == "H.L.C."):
            lines = lines[1:]
        n = 1
        for line in lines:
            if "VerDate" in line or "\\" in line or line.startswith(("Æ", "Passed the House", "Attest:")):
                break
            loc = re.fullmatch(r"(.+) (\d{1,2})", line)
            if loc and int(loc[2]) == n:
                line = loc[1]
                n += 1
            result.append(line)
    text = "\n".join(result)
    if re.search(r"DSK|(?i:users[/\\])|XML|[a-z]\.m\.\)|:\d{2} |\d{9,} PO ", text):
        return "", "check_furniture"
    if substitute:
        return text, "after_enacting_clause"
    if not (normal(text).startswith(CLAUSE) and len(text) > 150):
        return "", "check_clause"
    if text.count(ENACT) > 1:
        require(normal(text).startswith(CLAUSE + CLAUSE), number)
        return text, "repeated_enacting_clause"
    return text, "unnumbered_draft" if placeholder else "numbered_pdf"


ALTERNATES = ("116-hr-4764", "117-hr-1877", "117-hr-2471", "117-hr-935")
INTRODUCED = ("117-hr-1877", "117-hr-8956", "116-hr-4713")


def supplemental(folder):
    from record_bodies import engrossment_pdf

    for b in ALTERNATES:
        pkg = "BILLS-" + b.replace("-", "") + "eh"
        path = folder / f"{pkg}.pdf"
        body, counts = engrossment_pdf(pages(path, False, False), b[7:])
        require(counts[0] == 2 and max(counts) <= 26 and "VerDate" not in body, b)
        yield b, "eh_pdf", f"{LOCATOR}{pkg}/pdf/{path.name}", digest(path), body
    for b in INTRODUCED:
        pkg = "BILLS-" + b.replace("-", "") + "ih"
        path = folder / f"{pkg}.htm"
        text = html.unescape(path.read_text())
        require(f"[H.R. {b[7:]} Introduced in House (IH)]" in text, b)
        body = text[text.index(ENACT) : text.index("<all>")].strip()
        yield b, "introduced", f"{LOCATOR}{pkg}/html/{path.name}", digest(path), body
    b = "116-hr-4764"
    path = folder / "BILLS-116hr4764-SUSv1.pdf"
    body, status = posted_body(pages(path, False, False), b[7:])
    require(status == "numbered_pdf", b)
    yield b, "suspension_v1", f"{HOUSE}/billsthisweek/20200928/{path.name}", digest(path), body


def capture(folder, data):
    for row in rows(data / "postings.csv"):
        path = folder / Path(row["document"]).name
        b = row["bill_id"]
        require(row["status"] == "available" and digest(path) == row["pdf_sha256"], b)
        body, mode = posted_body(pages(path, False, False), b[7:])
        require(
            mode in ("numbered_pdf", "unnumbered_draft", "after_enacting_clause", "repeated_enacting_clause")
            or (mode == "image_only" and b == "117-hr-8956"),
            (b, mode),
        )
        yield dict(
            bill_id=b,
            key=row["key"],
            role="weekly",
            mode=mode,
            url=row["document"],
            sha256=row["pdf_sha256"],
            body=body,
        )
    for bill, role, url, sha, body in supplemental(folder):
        (key,) = {r["key"] for r in rows(data / "postings.csv") if r["bill_id"] == bill}
        yield dict(bill_id=bill, key=key, role=role, mode=role, url=url, sha256=sha, body=body)


def verify(data, base):
    histories = {v["key"]: v for v in load(data / "motions.jsonl.gz")}
    batch = {v["bill_id"]: v for v in histories.values() if v["scope"] == "collective"}
    refs = {v["bill_id"]: v for v in load(data / "engrossed.jsonl.gz")}
    decisions = {r["key"]: r for r in rows(base / "ledger.csv")}
    selection = {r["key"]: r for r in rows(base / "text-flags.csv")}
    postings = rows(data / "postings.csv")
    pages_by_key = {(r["key"], r["document"]): r for r in postings}
    require(
        len(postings) == len(pages_by_key) and len({r["week"] for r in postings}) == 77, "Schedule inventory"
    )
    for r in postings:
        require(all(r[k] == v for k, v in selection[r["key"]].items()), r["key"])
        require(r["week"] <= r["record_date"] and r["added"][:10] <= r["record_date"], r["bill_id"])
    require({k for k, url in pages_by_key} == selection.keys(), "All flagged cases")
    copies = list(load(data / "posted-bodies.jsonl.gz"))
    by_url = {r["url"]: r for r in copies}
    require(
        len(copies) == len(by_url) and len(postings) + len(ALTERNATES) + len(INTRODUCED) + 1 == len(copies),
        "Distinct documents",
    )
    initials = {b: v for b, v in ((r["bill_id"], r) for r in copies if r["role"] == "introduced")}
    pdf = {r["bill_id"]: r for r in copies if r["role"] == "eh_pdf"}
    checks = []
    for doc in copies:
        b, key, url = doc["bill_id"], doc["key"], doc["url"]
        require(decisions[key]["bill_id"] == b, key)
        row = pages_by_key.get((key, url), {})
        require((doc["role"] == "weekly") == bool(row) and (not row or row["pdf_sha256"] == doc["sha256"]), b)
        direct = histories[key]
        renewal = (
            histories.get(decisions[key]["next_passage_key"]) if direct["outcome"] == "withdrawn" else None
        )

        def same(other, doc=doc):
            if not other or doc["url"] == other.get("url"):
                return ""
            if not doc["body"]:
                return "not_compared"
            text = other["body"]
            if doc["mode"] == "after_enacting_clause":
                text = text[text.index("SECTION 1.") :]
            return comparison(doc["body"], text)

        x = normal(doc["body"])
        checks.append(
            dict(
                key=key,
                bill_id=b,
                role=doc["role"],
                mode=doc["mode"],
                published=row.get("published", ""),
                added=row.get("added", ""),
                identifier=row.get("identifier", ""),
                characters=len(x) if x else "",
                normalized_sha256=checksum(x) if x else "",
                to_motion=same(direct),
                to_renewal=same(renewal),
                to_collective=same(batch.get(b)),
                to_eh=same(refs.get(b)),
                to_eh_pdf=same(pdf.get(b)),
                to_introduction=same(initials.get(b)),
                source=url,
                sha256=doc["sha256"],
            )
        )
    return checks


if __name__ == "__main__":
    from corrected import CORRECTED

    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", type=Path, help="Read local weekly PDFs and supporting files")
    parser.add_argument("--data", type=Path, default=DEST)
    parser.add_argument("--base", type=Path, default=CORRECTED, help="Directory of ledger and flags")
    parser.add_argument("--out", type=Path, default=CORRECTED)
    args = parser.parse_args()
    if args.folder:
        write_jsonl(args.data / "posted-bodies.jsonl.gz", list(capture(args.folder, args.data)))
    checks = verify(args.data, args.base)
    dump_csv(args.out / "posted-comparisons.csv", checks)
    weekly = [x for x in checks if x["role"] == "weekly"]
    print(
        len(set(r["key"] for r in weekly)),
        "motions",
        len(weekly),
        "files",
        Counter(v["mode"] for v in weekly),
        Counter(v["to_motion"] for v in weekly),
    )

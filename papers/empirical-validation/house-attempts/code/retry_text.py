"""Compare the operative text printed for each motion with the House engrossment.

Scope is the six development pairs and one previously exposed fixture. Keep
only official bill language between the enacting clause and the next speaker.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
import html
from pathlib import Path
import re
import subprocess
import unicodedata

from primary import LOCATOR
from sources import DATA, digest, dump_csv, load, order, require, rows, write_jsonl

AUTHORITY = {
    "116-hr-549": "Rules Committee Print 116-28",
    "117-hr-239": "bill as read",
    "117-hr-1443": "Rules Committee Print 117-7",
    "117-hr-1629": "bill as read",
    "117-hr-2116": "Rules Committee Print 117-36",
    "117-hr-6538": "Judiciary committee substitute",
    "118-hr-9495": "Ways and Means committee substitute",
}


def printed(path, n):
    raw = subprocess.run(["pdftotext", "-raw", str(path), "-"],
                         check=True, capture_output=True).stdout.decode()
    segments = re.split(r"^H\.R\. " + n + r"\s*\n", raw, flags=re.M)
    require(len(segments) == 2, ("Ambiguous heading", path, n))
    page = re.findall(r"CONGRESSIONAL RECORD[^\n]{0,32}?\b(H\d+)\b", segments[0])[-1]
    body, stop = re.split(r"^The SPEAKER(?: pro tempore)?\.", segments[1], maxsplit=1, flags=re.M)
    body = re.sub(r"VerDate[^\f]+\fCONGRESSIONAL RECORD[^\n]*\n", "", body)
    require(body.startswith("Be it enacted") and "VerDate" not in body and stop.strip(), path)
    return body.strip(), page


def normal(text):
    # Join words split at column boundaries. The result is a diagnostic of
    # alphanumeric agreement, not proof of semantic or legal equivalence.
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKC", text).lower())


def collect(evidence):
    grouped = defaultdict(list)
    for k in rows(DATA / "mixed-sources.csv"):
        if k["bill_id"] in AUTHORITY:
            grouped[k["bill_id"]].append(k)
    for bill in sorted(AUTHORITY, key=order):
        first, last = grouped[bill]
        require(first["outcome"] == "failed" and last["outcome"] == "passed" and
                first["rule"] == "suspension" and last["amendment_structure"] == "closed", bill)
        c, _, n = bill.split("-")
        # H.R. 6538 was printed June 21, before the June 22 disposition.
        day = "2022-06-21" if bill == "117-hr-6538" else first["decision_date"]
        item = dict(bill_id=bill, sample=first["sample"], first_roll=first["roll"],
                    second_roll=last["roll"], return_text_authority=AUTHORITY[bill])
        for name, date in (("first", day), ("second", last["decision_date"])):
            package = f"CREC-{date}"
            path = evidence / f"{package}-house.pdf"
            text, page = printed(path, n)
            item[name + "_page"] = page
            item[name + "_url"] = f"{LOCATOR}{package}/pdf/{path.name}"
            item[name + "_file_sha256"] = digest(path)
            item[name + "_text"] = text
        package = f"BILLS-{c}hr{n}eh"
        path = evidence / f"{package}.htm"
        text = html.unescape(path.read_text())
        bill_text = text[text.index("Be it enacted"):text.index("Passed the House")]
        item.update(engrossed_url=f"{LOCATOR}{package}/html/{path.name}",
                    engrossed_file_sha256=digest(path), engrossed_text=bill_text.strip())
        yield item


def compare(recs):
    result = []
    for rec in recs:
        key = rec["bill_id"]
        out = {k: v for k, v in rec.items() if not k.endswith("_text")}
        first, last, eh = texts = [normal(rec[k + "_text"]) for k in ("first", "second", "engrossed")]
        require(last == eh, ("Check engrossment", key))
        for name, text in zip(("first", "second", "engrossed"), texts):
            out[name + "_characters"] = len(text)
            out[name + "_normalized_sha256"] = sha256(text.encode("ascii")).hexdigest()
        out["equal_first_second"] = int(first == last)
        out["equal_second_engrossed"] = int(last == eh)
        if key == "118-hr-9495":
            start = first.index("cspecialruleforoverpayments")
            end = first.index("dmodificationoftreasurydatabases")
            revised = (first[:start] + "c" + first[end + 1:]).replace(
                "erefundandabatement", "drefundandabatement", 1)
            revised = revised.replace("newsubsectionf", "newsubsectione", 1)
            require(revised == last and "specialruleforoverpayments" not in last,
                    "Check differences beyond subsection (c) and renumbering")
        else:
            require(first == last, ("Reinspect retry text", key))
        result.append(out)
    require(set(r["bill_id"] for r in result) == set(AUTHORITY) and len(result) == len(AUTHORITY),
            "Review scope changed")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("--collect", type=Path, help="Folder of daily Record PDFs and engrossed bills")
    p.add_argument("--bodies", type=Path, default=DATA / "retry-bodies.jsonl.gz")
    args = p.parse_args()
    if args.collect:
        write_jsonl(args.bodies, collect(args.collect))
    dump_csv(args.output, compare(load(args.bodies)))

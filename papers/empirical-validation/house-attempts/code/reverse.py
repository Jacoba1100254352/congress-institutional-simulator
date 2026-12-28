"""Find roll-free floor leads from House proceedings first, then link dates and subjects."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re

from inventory import COVERAGE
from sources import STUDY, digest, load, require, rows, write_jsonl
from verbal import NUMBER, read_parts

# Terms target the act of placing the question before the House. Separate
# the initial motion, calls, consideration, consent, resumption and question
# text. Keep records of possible notices and procedural motions too.
SIGNALS = {
    "move": r"\bi move (?:that the house |to )?suspend the rules and (?:pass|concur|agree|adopt)\b",
    "call": r"\bi (?:call up\b|move that the house (?:concur|agree)\b|offer a motion\b)",
    "chair": r"\b(?:the chair (?:lays|will lay) before the house|the clerk (?:will call|called) the bill"
             r"|the house will now (?:resume|consider)|the house resumes? consideration"
             r"|the chair declares (?:the house|the committee)|the house (?:accordingly )?resolved itself"
             r"|the committee (?:of the whole )?(?:will now |shall )?(?:resume|proceed to) consideration)\b",
    "consent": r"\bi (?:ask|request) unanimous consent\b",
    "resumption": r"\b(?:unfinished|pending) business is (?:the |on )",
    "question": r"\b(?:(?:house )?suspend the rules and (?:pass|concur|agree)|the question is on passage)\b",
    "withdrawal": r"\b(?:withdraw(?:s|n)?|vacat(?:e|ed|ing)) (?:the |my |proceedings |further |a )",
}
LEAD = {k: re.compile(v + r".{0," + str(235 if k in ("chair", "consent") else 160) + r"}?$")
        for k, v in SIGNALS.items()}
PHRASES = {
    "withdraw": r"\b(?:(?:the |original |said )?motion (?:is |was |be |stands )(?:considered )?"
                r"(?:as )?(?:withdrawn|vacated)|(?:withdraw|withdrawing|withdraws) (?:the |my |his |her )?"
                r"motion|suspension motion (?:is |was |be )?(?:withdrawn|vacated))",
    "suspend": r"\b(?:i (?:now )?move (?:(?:that (?:the house|we) |to )?(?:suspend|suspending) the rules"
               r"|that the rules be suspended)|i ask (?:that )?the (?:house )?rules be suspended)\b",
}
EXPR = re.compile("|".join("(?P<"+k+">"+r+")" for k, r in PHRASES.items()))


def search(text, loc, congress, package):
    for m in NUMBER.finditer(text):
        pre = text[max(0, m.start()-300):m.start()]
        for flag, rx in LEAD.items():
            x = rx.search(pre)
            if not x or NUMBER.search(x[0]):
                continue
            url, _, page, printed = loc(m.start())
            body = url.rsplit("/", 1)[-1][len(package)+1:-4]
            yield dict(bill_id=f"{congress}-hr-{m[1]}", package=package, book=body, pdf_page=page,
                       printed=printed, offset=m.start(), flag=flag, prefix=x[0],
                       following=text[m.end():m.end()+950])
            break


def scan(evidence, inventory, cached, phrases):
    for entry in inventory:
        if cached:
            name = entry["package"]+"-"+entry["book"]
            path = evidence/entry["folder"]/(name+".pdf")
            require(digest(path) == entry["sha256"] and digest(path.with_suffix(".raw")) == entry["text_sha256"],
                    ("Source or cached text changed", name))
        if entry["book"] != "house":
            continue
        package = entry["package"]
        text, loc = read_parts(evidence / "records", package, cached)
        for m in EXPR.finditer(text):
            url, _, p, printed = loc(m.start())
            phrases.append(dict(pkg=package, congress=entry["congress"], tag=m.lastgroup,
                                text=text[m.start():m.start()+298], before=text[m.start()-130:m.start()],
                                offset=m.start(), pdf=p, printed=printed, source=url))
        yield from search(text, loc, entry["congress"], package)


def match(leads, ledger):
    by_id = defaultdict(list)
    for r in ledger:
        by_id[r["bill_id"]].append(r)
    for m in leads:
        rs = by_id[m["bill_id"]]
        date = m["package"][5:15]
        near = [r for r in rs if r["first_record"][5:15] <= date <=
                max(r["last_evidence_day"], r["end_day"], r["start_day"])]
        yield dict(**m, known=int(bool(rs)), links="|".join(r["key"] for r in near))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("evidence", type=Path)
    p.add_argument("--local-text", action="store_true")
    p.add_argument("--inventory", type=Path, default=COVERAGE / "issue-inventory.csv")
    p.add_argument("--scratch", type=Path, required=True)
    opts = p.parse_args()
    phrases = []
    scans = scan(opts.evidence, rows(opts.inventory), opts.local_text, phrases)
    write_jsonl(opts.scratch/"leads.jsonl.gz", scans)
    write_jsonl(opts.scratch/"phrase.jsonl.gz", phrases)
    raw = list(match(load(opts.scratch/"leads.jsonl.gz"), rows(STUDY / "results/ledger.csv")))
    print(len(raw), "leads", len(set(r["bill_id"] for r in raw)), "IDs", Counter(m["flag"] for m in raw))
    print("outside", Counter((m["flag"], m["known"]) for m in raw if not m["links"]))

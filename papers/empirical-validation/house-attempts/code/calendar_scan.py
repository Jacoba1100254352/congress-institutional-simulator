"""Extract the Clerk's final legislative-history entries independently of the action filter."""
from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

from record_evidence import pages
from sources import DATA, YEARS, digest, dump_csv, require


def section(raw, chamber):
    start = raw.index("\n"+chamber+" BILLS\n", raw.index("HISTORY OF BILLS AND RESOLUTIONS"))
    end = raw.index("\n"+chamber+" JOINT RESOLUTIONS\n",start)
    kind = "H.R." if chamber=="HOUSE" else "S."
    match = list(re.compile(r"^"+re.escape(kind)+r" (\d+)(?= \(|\.—)",re.M).finditer(raw,start,end))
    numbers = [int(m[1]) for m in match]
    breaks = [x.start() for x in re.finditer("\f",raw)]
    require(numbers and numbers==sorted(set(numbers)), "Check numerical sequence")
    for i,m in enumerate(match):
        text = raw[m.start():(match[i+1].start() if i+1<len(match) else end)]
        text = re.sub(r"VerDate [^\f]*\f", "\f", text)
        text = re.sub(r"\f[^\f]{0,230}?BILLS—Continued\n", "", text)
        text = re.sub(r"(?<=\w)-\n(?=[a-z])","",text)
        text = " ".join(text.split())
        yield m[1], text, bisect_right(breaks,m.start())+1


def calendars(folder, cached):
    for c in YEARS:
        f = folder / f"House-Calendar-{c}th-Congress.pdf"
        checksum = digest(f)
        raw = pages(f,False,cached)
        for chamber,prefix in (("HOUSE","hr"),("SENATE","s")):
            for n, t, page in section(raw,chamber):
                # Generate leads. These matches do not by themselves establish an attempt.
                yield (dict(bill_id=f"{c}-{prefix}-{n}", entry_sha256=sha256(t.encode()).hexdigest(),
                            suspended=int(bool(re.search(r"\b(?:suspension of (?:the )?rules|rules suspended|"
                                                          r"suspend the rules)\b",t,re.I))),
                            considered=int(bool(re.search(r"\bconsidered (?:under|pursuant|on |"
                                                           r"[A-Z][a-z]{2,8}\.?\s+\d+)",t,re.I))),
                            passage_signal=int(bool(re.search(r"\b(?:passed (?:the )?house|failed (?:of )?"
                                                              r"passage|rejected (?:in |by )?(?:the )?house)",t,re.I))),
                            source=f"https://clerk.house.gov/reference-files/{f.name}#page={page}",sha256=checksum),t)


def write(folder, out, cached):
    entries = list(calendars(folder, cached))
    print(Counter("-".join(r["bill_id"].split("-")[:2]) for r,t in entries),flush=True)
    dump_csv(out, [r for r,t in entries])


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--out",type=Path,default=DATA/"calendar-entries.csv")
    p.add_argument("--local-text",action="store_true")
    args=p.parse_args()
    if args.local_text:
        require(args.out.resolve()!=(DATA/"calendar-entries.csv").resolve(),"Use scratch output")
    write(args.folder,args.out,args.local_text)

"""Search only lower editions of selected versioned suspension files."""

from __future__ import annotations

import argparse
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from posted_text import posted_body
from postings import DEST, HOUSE, retrieve
from printing import CORRECTED, comparison, normal
from record_bodies import checksum
from record_evidence import pages
from sources import digest, dump_csv, load, require, rows, write_jsonl

VERSION = re.compile(r"v([1-9][0-9]*)(?=-SUS\.pdf|\.pdf)")
STAMP = re.compile(r"\b[A-Z][a-z]+ \d{1,2}, 20\d\d \(\d{1,2}:\d\d [ap]\.m\.\)")


def candidates(postings):
    for r in postings:
        url = r["document"]
        mark = VERSION.search(url)
        if not mark:
            continue
        require(url.startswith(HOUSE + "/billsthisweek/") and r["bill_id"].replace("-", "") in url, url)
        for v in range(int(mark[1])):
            yield r, VERSION.sub("v" + str(v) if v else "", url)


def stamp(raw):
    stamps = set(STAMP.findall(raw))
    if not stamps:
        return ""
    require(len(stamps) == 1, "Conflicting dates")
    return datetime.strptime(stamps.pop().replace(".", ""), "%B %d, %Y (%I:%M %p)").isoformat()


def capture(folder, postings, fetch):
    for current, url in candidates(postings):
        path = folder / Path(url).name
        listed = folder / Path(current["document"]).name
        require(digest(listed) == current["pdf_sha256"], listed.name)
        when = stamp(pages(listed, False, False))
        ok = retrieve(path, url, fetch)
        result = dict(
            key=current["key"],
            listed=current["document"],
            candidate=url,
            sha256="",
            listed_stamp=when,
            candidate_stamp="",
            mode="no_document",
            body="",
        )
        if ok:
            raw = pages(path, False, False)
            body, mode = posted_body(raw, current["bill_id"][7:])
            result.update(sha256=digest(path), candidate_stamp=stamp(raw), mode=mode, body=body)
        print(current["bill_id"], path.name, result["mode"], flush=True)
        yield result


def check(data):
    weekly = rows(data / "postings.csv")
    listed = {r["document"]: r for r in weekly}
    pairs = {(r["key"], url): r for r, url in candidates(weekly)}
    old = list(load(data / "earlier-files.jsonl.gz"))
    require(
        len(old) == len(pairs)
        and len({k for k, u in pairs}) == 39
        and {(r["key"], r["candidate"]) for r in old} == pairs.keys(),
        "Lower-edition scope",
    )
    posts = {r["url"]: r for r in load(data / "posted-bodies.jsonl.gz")}
    questions = {r["key"]: r for r in load(data / "motions.jsonl.gz")}
    ref = {r["bill_id"]: r for r in load(data / "engrossed.jsonl.gz")}
    for source in old:
        k, url = source["key"], source["candidate"]
        head = pairs[k, url]
        require(head["document"] == source["listed"], k)
        q, latest = questions[k], posts[head["document"]]
        b = q["bill_id"]
        body = source["body"]
        if url in posts:
            require(posts[url]["sha256"] == source["sha256"] and posts[url]["body"] == body, url)
        x, y = source["candidate_stamp"], source["listed_stamp"]

        def compare(a, body=body, source=source):
            if not body or not a:
                return ""
            text = a["body"]
            if source["mode"] == "after_enacting_clause":
                text = text[text.index("SECTION 1.") :]
            return comparison(body, text)

        yield dict(
            bill_id=b,
            **{k: v for k, v in source.items() if k != "body"},
            also_listed=int(url in listed),
            earlier_stamp=int(x < y) if x and y else "",
            normalized_sha256=checksum(normal(body)) if body else "",
            candidate_motion=compare(q),
            candidate_listed=compare(latest),
            candidate_engrossed=compare(ref[b]) if q["outcome"] in ("passed", "vacated") else "",
            listed_motion=comparison(latest["body"], q["body"]),
            listed_engrossed=comparison(latest["body"], ref[b]["body"])
            if q["outcome"] in ("passed", "vacated")
            else "",
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--folder", type=Path)
    cli.add_argument("--fetch", action="store_true")
    cli.add_argument("--data", type=Path, default=DEST)
    cli.add_argument("--out", type=Path, default=CORRECTED)
    arg = cli.parse_args()
    if arg.folder:
        write_jsonl(
            arg.data / "earlier-files.jsonl.gz",
            list(capture(arg.folder, rows(arg.data / "postings.csv"), arg.fetch)),
        )
    report = list(check(arg.data))
    dump_csv(arg.out / "earlier-editions.csv", report)
    print(len(report), "files", Counter(r["mode"] for r in report))

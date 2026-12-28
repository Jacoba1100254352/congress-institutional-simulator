"""Check unrecorded dispositions against the printed House section, beyond a number match."""
from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
import re

from primary import LOCATOR
from record_evidence import pages
from sources import DATA, STUDY, digest, dump_csv, require, rows

NUMBER = re.compile(r"\bH\s*\.?\s*R\s*\.?\s*(\d+)\b", re.I)
HEADER = re.compile(r"^CONGRESSIONAL RECORD.{1,6}HOUSE\s+H(\d+).*?\n", re.I)
OUTCOME = re.compile(r"(?:was read the third time,? and passed|was read a third time,? and passed|"
                     r"was read the third time,? and was passed|was read a third time,? and was passed|"
                     r"was engrossed, read a third time, and passed)", re.I)


def read_parts(folder, package, cached):
    text = ""
    starts, sections = [], []
    for book in ("house", "bk2", "bk3"):
        f = folder / f"{package}-{book}.pdf"
        if not f.is_file():
            break
        url = f"{LOCATOR}{package}/pdf/{f.name}"
        checksum = digest(f)
        for i, p in enumerate(pages(f, False, cached).split("\f"), 1):
            if not p.strip():
                continue
            head = re.search(r"\bH(\d+)\b", p[:800])
            if book != "house" and not HEADER.search(p) and i > 1:
                continue
            p = HEADER.sub("", p).split("VerDate ")[0].strip()
            p = " ".join(re.sub(r"(\w)-\s*\n(?=\w)", r"\1", p).split())
            if text.endswith("-") and p and p[0].islower():
                text = text[:-1]
            else:
                text += " "
            starts.append(len(text))
            sections.append((url, checksum, i, "H"+head[1] if head else ""))
            text += p
    require(sections, package)
    return text.lower(), lambda offset: sections[bisect_right(starts, offset)-1]


def voice_suspension(text, m, phase):
    before = text[max(0, m.start()-190):m.start()]
    after = text[m.end():m.end()+1150]
    question = "pass" if phase == "passage" else "concur"
    resumed = "unfinished business" in before and "suspending the rules" in before
    if ("suspend the rules" not in before and not resumed) or question not in before:
        return
    if phase != "passage" and "senate" not in before:
        return
    answer = re.search("was passed" if phase == "passage" else r"(?:were|was) concurred in", after)
    if not answer:
        return
    span = after[:answer.end()].replace("-", "")
    if all(x in span for x in ("question was taken", "twothirds", "affirmative", "rules were suspended")) \
            and not NUMBER.search(span) and not re.search(r"demand|postpon|roll no", span):
        kind = "suspension_resumed" if resumed else "suspension_de_novo" if "de novo" in span else "suspension_voice"
        return kind, m.start(), m.end()+answer.end()


def consent(text, m, phase):
    before = text[max(0, m.start()-400):m.start()]
    start = max(before.rfind(marker) for marker in
                ("unanimous consent", "the chair lays before", "the clerk called the bill"))
    if start < 0 or NUMBER.search(before[start:]):
        return
    chair = before[start:].startswith("the chair lays before")
    after = text[m.end():m.end()+150000]
    if phase == "passage":
        answer = OUTCOME.search(after)
    else:
        if chair and re.search(r"along with the senate amendment\b", after[:400]):
            answer = re.search(r"the amendment was agreed to\. a motion to reconsider", after[:700])
        else:
            if not re.search(r"(?:concur|agree) in (?:the )?senate|without objection, the senate "
                             r"amendments are agreed to", after[:2500]):
                return
            answer = re.search(r"there was no objection\. (?:a |the )?motion to reconsider", after)
    if not answer:
        return
    span = after[:answer.end()]
    if not re.search("there (?:being|was) no objection", span) or re.search(
            r"\bi object\b|proceedings .*?postponed", span[:2500]):
        return
    if any(n != m[1] for n in NUMBER.findall(span)):
        return
    return ("consent_passage" if phase == "passage" else "consent_concurrence"), m.start(), m.end()+answer.end()


def quorum_call(text, m):
    if "pursuant to house resolution 911, i call up the bill" not in text[m.start()-90:m.start()]:
        return
    answer = re.search(r"a quorum is present\. the motion to concur was agreed to", text[m.end():])
    if answer and "a recorded vote was refused" in text[m.end()+answer.start()-400:m.end()+answer.start()]:
        return "quorum_confirmed", m.start(), m.end()+answer.end()


def find_all(folder, ledger, cached):
    requests = defaultdict(list)
    for r in ledger:
        # The end descriptions on two divided motions summarize recorded
        # portions. They do not supply two additional bill decisions.
        if r["mode"] in ("voice", "consent") and r["scope"] != "completion":
            requests[r["decision_record"]].append(r)
    results = []
    for package, bills in sorted(requests.items()):
        if cached and not (folder / f"{package}-house.raw").exists():
            continue
        text, loc = read_parts(folder, package, cached)
        mentions = defaultdict(list)
        for m in NUMBER.finditer(text):
            mentions[m[1]].append(m)
        for r in bills:
            num = r["bill_id"].split("-")[-1]
            hits = []
            for m in mentions[num]:
                if r["path"] == "suspension":
                    hit = voice_suspension(text, m, r["phase"])
                elif r["path"] in ("consent", "private_calendar"):
                    hit = consent(text, m, r["phase"])
                elif r["key"] == "116-hr-748@14.10":
                    hit = quorum_call(text, m)
                else:
                    hit = None
                if hit:
                    hits.append(hit)
            if len(hits) != 1:
                print("CHECK", r["key"], r["phase"], r["path"], package, len(hits), flush=True)
                continue
            kind, start, end = hits[0]
            u, sh, a, p = loc(start)
            v, end_hash, b, q = loc(end)
            results.append(dict(key=r["key"], bill_id=r["bill_id"], procedure=r["path"], phase=r["phase"],
                                evidence=kind, subject_page=p, result_page=q, subject=f"{u}#page={a}",
                                result=f"{v}#page={b}", subject_sha256=sh, result_sha256=end_hash))
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--local-text", action="store_true")
    p.add_argument("--out", type=Path, default=DATA / "unrecorded-checks.csv")
    args = p.parse_args()
    if args.local_text:
        require(args.out.resolve() != (DATA / "unrecorded-checks.csv").resolve(),
                "Use a separate output for exploratory text caches")
    result = find_all(args.folder, rows(STUDY / "results/ledger.csv"), args.local_text)
    print("Matched", len(result), Counter(r["evidence"] for r in result))
    if not args.local_text:
        require(len(result) == 1126, "Recheck unrecorded questions")
    dump_csv(args.out, result)

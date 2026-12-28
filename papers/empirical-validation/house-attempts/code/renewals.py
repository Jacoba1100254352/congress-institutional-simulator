"""Verify withdrawals against successive printed bodies, publication versions and Journal entries."""
from __future__ import annotations

import argparse
from hashlib import sha256
import html
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from inventory import COVERAGE
from primary import LOCATOR
from record_evidence import pages
from retry_text import normal
from sources import CACHE, DATA, digest, dump_csv, load, parse_actions, require, write_jsonl
from verbal import read_parts

DAYS = {"116-hr-6092": "2020-09-22", "116-hr-6589": "2020-09-22",
        "117-hr-978": "2021-07-26", "118-hr-4259": "2024-09-24"}
ALONE = "117-hr-978"
END_DAY = "2021-09-29"
CHANGES = {"116-hr-6092": "funding_direction_removed",
           "116-hr-6589": "reporting_schedule_and_authority",
           "117-hr-978": "budget_clause_added_to_introduction",
           "118-hr-4259": "IEP_team_notice_provision"}
JOURNAL = (("2020-2-2", "116-hr-6589", "118.19", "118.20"),
           ("2020-2-2", "116-hr-6092", "118.21", "118.22"),
           ("2021", ALONE, "96.22", "96.23"), ("2021", ALONE, "124.25", "124.26"))


def bodies(raw, n):
    for m in re.finditer(r"^H\.R\. " + n + r"\s*\nBe it enacted", raw, re.M):
        tail = raw[m.end()-len("Be it enacted"):]
        body, stop = re.split(r"^The SPEAKER(?: pro tempore)?\.", tail, maxsplit=1, flags=re.M)
        body = re.sub(r"VerDate[^\f]+\fCONGRESSIONAL RECORD[^\n]*\n", "", body).strip()
        require("VerDate" not in body and stop.strip() and body.startswith("Be it enacted"), n)
        yield body, raw[:m.start()].count("\f")+1


def publication(folder, key, v):
    pkg = "BILLS-" + key.replace("-", "") + v
    file = folder/(pkg+".htm")
    text = html.unescape(file.read_text())
    body = text[text.index("Be it enacted"):text.index("Passed the House" if v == "eh" else "<all>")]
    return {"version": pkg, "source": f"{LOCATOR}{pkg}/html/{file.name}",
            "source_sha256": digest(file), "body": body.strip()}


def inspect(evidence, cached):
    folder = evidence/"records"
    for k, day in DAYS.items():
        n = k.split("-")[-1]
        pkg = "CREC-"+day
        file = folder/(pkg+"-house.pdf")
        raw = pages(file, False, cached)
        text, loc = read_parts(folder, pkg, cached)
        motions = list(re.finditer(r"i move to suspend the rules and pass the bill \(h\.r\. "+n+r"\)", text))
        parts = list(bodies(raw, n))
        require(len(motions) == len(parts) == (1 if k == ALONE else 2), k)
        first, last = motions[0], motions[-1]
        if k != ALONE:
            closure = text.index("the motion is withdrawn.", first.end(), last.start())
            require("as amended." in text[last.end():last.end()+340], k)
            disposition = loc(closure)
            require(closure < last.start(), "Renewal order")
        else:
            question = text.index("pass the bill, h.r. 978, as amended.", first.end())
            require("the yeas and nays are ordered" in text[question:question+450] and
                    "postponed" in text[question:question+450], "Ordered vote")
            end, endloc = read_parts(folder, "CREC-"+END_DAY, cached)
            closure = end.index("that the ordering of the yeas and nays on the motion that the house "
                                "suspend the rules and pass the bill (h.r. 978)")
            require("considered as withdrawn" in end[closure:closure+600] and
                    "there was no objection" in end[closure:closure+730], "Withdrawal by consent")
            disposition = endloc(closure)
        rec = dict(bill_id=k, start_day=day, first_url=loc(first.start())[0],
                   source_sha256=digest(file), first_page=loc(first.start())[3],
                   first_pdf=loc(first.start())[2], first_offset=first.start(),
                   first_body_pdf=parts[0][1], first_body=parts[0][0],
                   withdrawal_day=END_DAY if k==ALONE else day, withdrawal_url=disposition[0],
                   withdrawal_sha256=disposition[1], withdrawal_pdf=disposition[2],
                   withdrawal_page=disposition[3], withdrawal_offset=closure,
                   next_page=loc(last.start())[3] if k != ALONE else "",
                   next_pdf=loc(last.start())[2] if k != ALONE else "",
                   next_offset=last.start() if k != ALONE else "",
                   next_body_pdf=parts[-1][1] if k != ALONE else "",
                   next_body=parts[-1][0] if k != ALONE else "")
        for v in ("ih", "eh"):
            ref = publication(folder, k, v) if v == "ih" or k != ALONE else {}
            rec.update({v+"_"+f: ref.get(f, "") for f in ("version", "source", "source_sha256", "body")})
        yield rec


def compare(records):
    seen = set()
    for rec in records:
        k = rec["bill_id"]
        require(k not in seen, k)
        seen.add(k)
        row = {n: v for n, v in rec.items() if not n.endswith("_body")}
        a, b, i, e = [normal(rec[t+"_body"]) for t in ("first", "next", "ih", "eh")]
        for name, body in zip(("first", "next", "ih", "eh"), (a, b, i, e)):
            row[name+"_characters"] = len(body) if body else ""
            row[name+"_normalized_sha256"] = sha256(body.encode("ascii")).hexdigest() if body else ""
        if k == ALONE:
            require(not b and not e and a.startswith(i+"sec3determinationofbudgetaryeffects"), k)
        else:
            require(a == i and b == e and a != b and rec["first_offset"] < rec["withdrawal_offset"]
                    < rec["next_offset"], k)
            if k == "116-hr-6092":
                require("befundedappropriately" in a and "befundedappropriately" not in b, k)
            if k == "116-hr-6589":
                require("annuallythereafterforeachofthethreesubsequentyears" in b and
                        "annuallythereafterforeachofthethreesubsequentyears" not in a, k)
            if k == "118-hr-4259":
                require("614d1b" in b and "614d1b" not in a, k)
        yield dict(**row, initial_matches_ih=int(a == i), renewal_matches_eh=int(b == e) if b else "",
                   change=CHANGES[k])
    require(seen == set(DAYS), "Withdrawals")


def journals(folder, cached):
    copies = {}
    for pkg, k, label, after in JOURNAL:
        path = folder/("GPO-HJOURNAL-"+pkg+".pdf")
        if pkg not in copies:
            copies[pkg] = (pages(path, False, cached), digest(path))
        raw, checksum = copies[pkg]
        start = raw.index("\nT"+label+" ")
        end = raw.index("\nT"+after+" ", start)
        body = " ".join(re.sub(r"(\w)-\s*\n(?=\w)", r"\1", raw[start:end]).lower().split())
        n = k.split("-")[-1]
        require("h.r. "+n in body and "as amended" in body, k)
        if label == "96.22":
            require("norton moved" in body and "ordered" in body and "postponed" in body, k)
            status = "ordered_and_postponed"
        elif label == "124.25":
            require("vacated" in body and "withdrawn" in body, k)
            status = "withdrawn"
        else:
            require("takano moved" in body and "was passed" in body and "withdraw" not in body, k)
            status = "only_amended_passage_described"
        p = raw[:start].count("\f")+1
        yield dict(bill_id=k, journal=label, status=status, pdf_page=p,
                   source=f"{LOCATOR}GPO-HJOURNAL-{pkg[:4]}/pdf/{path.name}#page={p}", sha256=checksum)


def clock(cache):
    xml_hash = next(r["xml"] for r in load(DATA/"house-histories.jsonl.gz") if r["bill"] == ALONE)
    with ZipFile(cache/"BILLSTATUS-117-hr.zip") as z:
        xml = z.read("BILLSTATUS-117hr978.xml")
    actions = parse_actions(ET.fromstring(xml).find("bill"))
    require(sha256(xml).hexdigest() == xml_hash and len(actions) == 6 and
            actions[1].date == "2021-05-13" and "Ordered to be Reported" in actions[1].text and
            actions[0].date == END_DAY and "withdrawn" in actions[0].text and
            all(a.date != DAYS[ALONE] for a in actions), "Motion chronology")
    return [dict(bill_id=ALONE, item=i, date=a.date, time=a.time, code=a.code, source=a.source_name,
                 sha256=xml_hash, action=a.text) for i, a in enumerate(actions)]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--evidence", type=Path)
    p.add_argument("--cache", type=Path, default=CACHE)
    p.add_argument("--out", type=Path, default=COVERAGE)
    p.add_argument("--local-text", action="store_true")
    args = p.parse_args()
    if args.local_text:
        require(args.out.resolve() != COVERAGE.resolve(), "Scratch only")
    if args.evidence:
        checked = list(inspect(args.evidence, args.local_text))
        dump_csv(args.out/"journal-checks.csv", list(journals(args.evidence/"catalog", args.local_text)))
        dump_csv(args.out/"withdrawal-clock.csv", clock(args.cache))
        write_jsonl(args.out/"withdrawn-bodies.jsonl.gz", checked)
    dump_csv(args.out/"withdrawals.csv", list(compare(load(args.out/"withdrawn-bodies.jsonl.gz"))))

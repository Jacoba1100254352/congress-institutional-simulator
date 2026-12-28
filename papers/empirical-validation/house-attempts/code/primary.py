"""Independent checks against the Clerk, rule texts, the Record and Table 1a.

The reviewed key file records decisions selected from source reading. This
module never imports the event classifier or takes predicted routes as input.
"""
from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
from functools import lru_cache
import html
from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET

from sources import CACHE, DATA, RAW, ROOT, cohort, digest, dump_csv, frame, get_records, require, rows

SIZES = {2019: 701, 2020: 253, 2021: 449, 2022: 549, 2023: 724, 2024: 517}
SUBJECT = re.compile(r"^H\s*\.?\s*(RES|R)\s*\.?\s*(\d+)$", re.I)
LOCATOR = "https://www.govinfo.gov/content/pkg/"


def clerk_row(file):
    """Recount individuals, retaining only public aggregate results."""
    year, num = map(int, file.stem.split("-"))
    root = ET.fromstring(file.read_bytes())
    meta = root.find("vote-metadata")
    c = str(116 + (year - 2019)//2)
    get = lambda k: (meta.findtext(k) or "").strip()
    date = dt.datetime.strptime(get("action-date"), "%d-%b-%Y").date()
    body = get("chamber") or get("committee")
    require(date.year == year and get("congress") == c and int(get("rollcall-num")) == num and
            "house" in body.lower(), f"Unexpected Clerk key {file.name}")
    source = f"https://clerk.house.gov/evs/{year}/roll{num:03d}.xml"
    subj = SUBJECT.fullmatch(get("legis-num"))
    bill = c + "-h" + subj[1].lower() + "-" + str(int(subj[2])) if subj else ""
    totals = meta.find("./vote-totals/totals-by-vote")
    yes = no = present = ""
    if totals is not None:
        yes, no, present = (get("vote-totals/totals-by-vote/" + tag + "-total")
                            for tag in ("yea", "nay", "present"))
        votes = Counter((v.findtext("vote") or "").lower() for v in root.findall("./vote-data/recorded-vote"))
        if yes and no:
            require(int(yes) == votes["yea"] + votes["aye"] and
                    int(no) == votes["nay"] + votes["no"], f"Published totals disagree {source}")
    return dict(year=year, roll=num, subject=bill, source_subject=get("legis-num"), date=date.isoformat(),
                body_field="chamber" if get("chamber") else "committee",
                clerk_time=meta.find("action-time").get("time-etz", "") if meta.find("action-time") is not None else "",
                question=get("vote-question"), vote_type=get("vote-type"), result=get("vote-result"),
                yes=yes, no=no, present=present, source=source, sha256=digest(file))


def verify_clerk(row, decision):
    carrier = decision["phase"].startswith("deemed")
    c, _, n = decision["bill_id"].split("-")
    target = f"{c}-hres-{decision['rule']}" if carrier else f"{c}-hr-{n}"
    require(row["subject"] == target and row["date"] == decision["decision_date"], (target, row))
    q = row["question"].lower()
    require(("suspend" in q) == (decision["rule"] == "suspension" or
            (carrier and decision["rule"] == "1061")), (target, q))
    if not carrier and decision["phase"] == "passage":
        require("pass" in q, q)
    elif not carrier and decision["phase"].startswith("concur"):
        require("concur" in q or "agree" in q, q)
    require(row["result"].lower() == decision["outcome"], f"Check {target}: {row['result']}")
    yes, no = int(row["yes"]), int(row["no"])
    passed = yes >= 2*no if "suspend" in q else yes > no
    require(passed == (decision["outcome"] == "passed"), f"Bad threshold {target}")
    return target


def text_sections(path):
    text = html.unescape(path.read_text(encoding="utf-8"))
    body = re.split(r"\bResolved,\s*That\s+", text, maxsplit=1, flags=re.I)[-1]
    seq = re.split(r"(?im)^\s*Sec\.\s+(\d+)\.\s*", body)
    sections = {}
    # A substituted bill may start another section 1 inside the resolution.
    # Preserve the operative opening clause rather than an embedded short title.
    for key, v in zip(["1"] + seq[1::2], seq[::2]):
        sections.setdefault(key, " ".join(v.split()))
    return sections


def house_number(number):
    return re.compile(rf"\bH\s*\.\s*R\s*\.\s*{int(number)}\b", re.I)


def rule_evidence(item, folder, grants, records, survey_folder):
    c, _, n = item["bill_id"].split("-")
    rule = item["rule"]
    if not rule.isdigit():
        return {}
    key = f"{c}-hres-{rule}"
    pkg = f"BILLS-{c}hres{rule}eh"
    path = folder / (pkg + ".htm")
    sects = text_sections(path)
    clause = item["clause"]
    require(clause in sects and house_number(n).search(sects[clause]), f"Missing focal clause {key}, {n}")
    operative = sects[clause]
    if item["phase"].startswith("deemed"):
        require(re.search(r"considered to have|considered as|shall be considered|hereby", operative, re.I),
                f"Missing deemed language in {key}")
    if item["bill_id"] == "118-hr-4366" and rule == "1061":
        require("to have concurred in the Senate amendment with the following amendment" in operative,
                "H.Res.1061 operative language")
    rec = records[key]
    result = dict(rule_id=key, rule_clause=clause, rule_document=LOCATOR + pkg + "/html/" + path.name,
                  rule_sha256=digest(path), rule_xml_sha256=rec["xml"],
                  self_executing_amendment=int(bool(re.search(
                      r"shall be considered as adopted|shall be considered to be adopted", operative, re.I))))
    if item["phase"] == "passage":
        grant = grants.get((item["bill_id"], rule))
        require(grant and grant["rule_passed_house"] == "1", ("No adopted grant", item["bill_id"], rule))
        require(grant["rule_source_xml_sha256"] == rec["xml"] and
                grant["rule_actions_sha256"] == rec["history"], key)
        survey = survey_folder / (grant["survey_package"] + ".htm")
        require(digest(survey) == grant["survey_source_sha256"], "Survey changed")
        # Use a separate HTML/text pass, checking the literal indexed row.
        pre = re.search(r"<pre\b[^>]*>(.*?)</pre>", survey.read_text(), re.S | re.I)[1]
        lines = html.unescape(re.sub(r"<[^>]+>", "", pre)).splitlines()
        anchor = re.compile(rf"H\.\s*Res\.\s*{rule}\s+H\.\s*R\.\s*{n}\b", re.I)
        hits = [i for i, line in enumerate(lines, 1) if anchor.search(line)]
        require(hits and min(abs(i-int(grant["survey_row_number"])) for i in hits) <= 2,
                ("No survey anchor", item["bill_id"], hits, grant["survey_row_number"]))
        result.update(grant_id=grant["grant_id"], survey_row=grant["survey_row_number"],
                      survey_document=grant["survey_source_url"], survey_sha256=digest(survey),
                      amendment_structure=grant["amendment_structure"])
    return result


@lru_cache(maxsize=4)
def record_pages(path):
    import subprocess
    doc = subprocess.run(["pdftotext", "-layout", str(path), "-"],
                         capture_output=True, check=True).stdout.decode()
    return doc.split("\f")


def record_locator(folder, date, roll="", number=""):
    pkg = f"CREC-{date}"
    path = folder / f"{pkg}-house.pdf"
    pages = record_pages(path)
    key = re.compile(rf"\bRoll\s*(?:No\.?)?\s*0*{int(roll)}\b", re.I) if roll else house_number(number)
    hits = [i for i, page in enumerate(pages, 1) if key.search(page)]
    require(hits, ("Missing Record locator", date, roll, number))
    p = hits[0]
    printed = re.search(r"\bH\d{1,6}\b", pages[p-1][:850])
    return dict(record_url=f"{LOCATOR}{pkg}/pdf/{path.name}#page={p}", record_sha256=digest(path),
                record_page=printed[0] if printed else "", pdf_page=p,
                record_match="printed_roll" if roll else "measure_mention")


def review(scope, evidence, dest, cache=CACHE):
    panel = frame()
    group = cohort(panel)
    scope_set = {"original20", "known_fixture"}
    if scope != "pilot":
        scope_set.add("mixed_extra")
    if scope == "checks":
        scope_set.add("negative_holdback")
    keys = [k for k in rows(DATA / "review-keys.csv") if group[k["bill_id"]] in scope_set]
    require(set(k["bill_id"] for k in keys) == {k for k,v in group.items() if v in scope_set},
            "Reviewed bills differ from sample")
    grants = {(g["covered_measure_id"], g["rule_number"]):g
              for g in rows(RAW / "house_special_rule_grants.csv")}
    wanted = {k["bill_id"][:3] + "-hres-" + k["rule"] for k in keys if k["rule"].isdigit()}
    rules = {r["bill"]:r for c in ("116", "117", "118")
             for r in get_records(cache, c, "hres", wanted, panel)}
    result = []
    for k in keys:
        out = dict(k, sample=group[k["bill_id"]])
        if k["phase"] != "none":
            date, roll = k["decision_date"], k["roll"]
            if roll.isdigit():
                vote = clerk_row(evidence / "clerk" / f"{date[:4]}-{int(roll):03d}.xml")
                out["vote_subject"] = verify_clerk(vote, k)
                out.update({"clerk_" + f:v for f,v in vote.items()
                            if f in ("source","sha256","question","yes","no","present","vote_type")})
            out.update(rule_evidence(k, evidence / "records", grants, rules, cache.parent / "house-rules-surveys"))
            out.update(record_locator(evidence / "records", date, roll if roll.isdigit() else "",
                                      k["bill_id"].split("-")[-1]))
            if k["rule"] == "prior_order":
                order_day, page = k["clause"].split()
                order_source = record_locator(evidence / "records", order_day, number=k["bill_id"].split("-")[-1])
                require(page == order_source["record_page"], order_source)
                out.update({"order_" + field:v for field,v in order_source.items()})
        result.append(out)
    fields = list(dict.fromkeys(k for v in result for k in v))
    dump_csv(dest, result, fields)
    print(len(result), "questions or negative records", Counter(k["sample"] for k in result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scope", choices=["pilot", "mixed", "checks"])
    parser.add_argument("evidence", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--archive-dir", type=Path, default=CACHE)
    args = parser.parse_args()
    review(args.scope, args.evidence, args.dest, args.archive_dir)

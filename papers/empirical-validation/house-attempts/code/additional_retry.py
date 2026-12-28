"""Out-of-pilot source check for the one additional retry found by the census."""
import argparse
from hashlib import sha256
import html
from pathlib import Path

from primary import LOCATOR, clerk_row, text_sections
from retry_text import normal, printed
from sources import DATA, digest, dump_csv, load, require, write_jsonl


def collect(folder):
    out = dict(bill_id="117-hr-6531", sample="census_extension")
    for key, date in (("first", "2022-05-10"), ("second", "2022-05-17")):
        path = folder / "records" / f"CREC-{date}-house.pdf"
        text, page = printed(path, "6531")
        out[key + "_text"] = text
        out[key + "_page"] = page
        out[key + "_url"] = f"{LOCATOR}CREC-{date}/pdf/{path.name}"
        out[key + "_file_sha256"] = digest(path)
    pkg = "BILLS-117hr6531eh"
    doc = folder / "records" / f"{pkg}.htm"
    body = html.unescape(doc.read_text())
    out.update(engrossed_text=body[body.index("Be it enacted"):body.index("Passed the House")].strip(),
               engrossed_url=f"{LOCATOR}{pkg}/html/{doc.name}", engrossed_file_sha256=digest(doc))
    rule = folder / "records/BILLS-117hres1119eh.htm"
    clause = text_sections(rule)["1"]
    require("H.R. 6531" in clause and "Rules Committee Print 117-44" in clause and
            "shall be considered as adopted" in clause, "Check substitute")
    out.update(rule_document=LOCATOR + "BILLS-117hres1119eh/html/" + rule.name,
               rule_sha256=digest(rule), clause="1", return_text_authority="Print 117-44 modified by part A")
    for field, roll, subject in (("first", 163, "117-hr-6531"), ("rule", 187, "117-hres-1119"),
                                 ("second", 211, "117-hr-6531")):
        row = clerk_row(folder / "clerk" / f"2022-{roll}.xml")
        require(row["subject"] == subject and (int(row["yes"]) > int(row["no"])), subject)
        require((roll == 163) == ("suspend" in row["question"].lower()), subject)
        for name in ("roll", "source", "sha256", "date", "yes", "no", "result", "question"):
            out[field + "_vote_" + name] = row[name]
    yield out


def check(inputs):
    row, = inputs
    first, last, eh = [normal(row[name + "_text"]) for name in ("first", "second", "engrossed")]
    require(last == eh and last != first, "Unexpected returned text")
    added = "inthecaseofareaswherenosuchdataiscollectedfromtheamericancommunitysurvey"
    require(added in last and added not in first and "mostrecentdecennialcensusofpopulation" in last,
            "Check added decennial census provision")
    require(row["first_vote_result"] == "Failed" and row["second_vote_result"] == "Passed", "Recheck rolls")
    fields = {k: v for k, v in row.items() if not k.endswith("_text")}
    for role, norm in zip(("first", "second", "engrossed"), (first, last, eh)):
        fields[role + "_characters"] = len(norm)
        fields[role + "_normalized_sha256"] = sha256(norm.encode("ascii")).hexdigest()
    fields.update(equal_first_second=int(first == last), equal_second_engrossed=int(last == eh))
    return [fields]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("--collect", type=Path)
    p.add_argument("--bodies", type=Path, default=DATA / "additional-retry.jsonl.gz")
    args = p.parse_args()
    if args.collect:
        write_jsonl(args.bodies, collect(args.collect))
    dump_csv(args.output, check(load(args.bodies)))

"""Verify the consent orders, specified portions and four-bill condition in the ledger."""
import argparse
from hashlib import sha256
from pathlib import Path
import re

from ledger import CARRIED, PARTS
from primary import LOCATOR, text_sections
from record_evidence import pages
from sources import DATA, STUDY, digest, dump_csv, require, rows

ORDERS = {"116-hr-5430": ("2019-12-16", 1, "H10269"),
          "116-hr-6395": ("2020-12-03", 24, "H6072"),
          "117-hr-335": ("2021-01-21", 1, "H209"),
          "117-hr-5305": ("2021-09-29", 41, "H5549")}


def extract(folder, dest):
    cases = []
    for b, (date, page, printed) in ORDERS.items():
        pkg = "CREC-"+date
        path = folder / (pkg+"-house.pdf")
        text = pages(path, False).split("\f")[page-1]
        require(printed in text[:400], (b, printed))
        norm = " ".join(text.replace("-\n", "").split())
        rx = (r"I ask unanimous consent that it be in order at any time.{0,181}?H\.\s*R\.\s*"+
              b.split("-")[-1]+r"\b.{0,1000}?There was no objection\.")
        match = re.search(rx, norm, re.I)
        require(match and "previous question" in match[0].lower(), b)
        cases.append(dict(bill_id=b, order_date=date, printed_page=printed, pdf_page=page,
                          source=f"{LOCATOR}{pkg}/pdf/{path.name}#page={page}", source_sha256=digest(path),
                          readback_sha256=sha256(match[0].encode()).hexdigest(), order_as_read=match[0]))
    dump_csv(dest / "consent-orders.csv", cases)
    extra = []
    for n in ("811", "891"):
        key = f"BILLS-116hres{n}eh"
        doc = folder / (key+".htm")
        m = {k:v.split("</pre>")[0].strip() for k, v in text_sections(doc).items()}
        require("question of adoption of the motion shall be divided" in m["3"] and
                "If only one portion" in m["5"], key)
        extra.append(dict(rule_id="116-hres-"+n, source=f"{LOCATOR}{key}/html/{doc.name}",
                          sha256=digest(doc), section3=m["3"], section4=m["4"], section5=m["5"]))
    dump_csv(dest / "division-clauses.csv", extra)


def audit(data, out):
    ledger = rows(out / "ledger.csv")
    questions = {r["key"]:r for r in ledger}
    prior = {r["bill_id"]:r for r in rows(data / "consent-orders.csv")}
    clauses = {r["rule_id"]:r for r in rows(data / "division-clauses.csv")}
    require(set(prior) == set(ORDERS) == {r["bill_id"] for r in ledger if r["path"] == "prior_order"}, "Orders")
    for t in ledger:
        if t["path"] == "prior_order":
            row = prior[t["bill_id"]]
            require(t["prior_order_index_date"].endswith(row["order_date"]) and row["order_date"] <= t["start_day"]
                    and row["order_as_read"].endswith("There was no objection."), t["key"])
    for k, (part, text_id) in PARTS.items():
        t = questions[k]
        section = clauses[t["rule_ids"]]["section4"]
        require(part[1:]+" An amendment consisting of the text of Rules Committee Print "+text_id in section
                and part in t["rule_clauses"] and text_id == t["rule_print_mentions"], k)
    condition = questions["118-hr-815@24.24"]
    require(condition["authority_scope"] == "conditional_deeming" and not condition["bill_roll"], "H.R.815")
    seen = set()
    for t in ledger:
        if t["bill_id"] not in CARRIED:
            continue
        require(t["outcome"] == "passed" and t["bill_roll"] and t["rule_ids"] == "118-hres-1160" and
                t["end_day"] == condition["end_day"] and t["end_time"] < condition["end_time"] and
                t["publication"].endswith(condition["publication"]), t["key"])
        seen.add(t["bill_id"])
    require(seen == CARRIED, "Incomplete disposition of four predicates")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--collect", type=Path)
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--out", type=Path, default=STUDY / "results")
    args = p.parse_args()
    if args.collect:
        extract(args.collect, args.data)
    audit(args.data, args.out)

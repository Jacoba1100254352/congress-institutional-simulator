"""Retain the clock-only bounds and check the proceedings for their 33 ties."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unicodedata
from urllib.request import urlopen

from primary import LOCATOR
from record_evidence import pkg
from sources import DATA, STUDY, YEARS, digest, dump_csv, load, require, rows

C = STUDY/"corrected"
COVERAGE = DATA/"coverage"
FILE = COVERAGE/"same-day-anchors.csv"
# Keys are H.R. numbers, unique within the 33 bills. Other keys include Congress.
# House Journal paragraph, book suffix and PDF page containing the measure.
JOURNAL = {
    21: ("1.29", "2-1", 15), 1988: ("104.8", "2-1", 1352), 2454: ("123.14", "2-2", 422),
    2480: ("77.15", "2-1", 894), 2695: ("88.25", "2-1", 984), 2942: ("114.20", "2-2", 1152),
    3005: ("123.10", "2-2", 422), 3680: ("123.13", "2-2", 422), 3941: ("19.16", "2-1", 118),
    4104: ("118.36", "2-2", 261), 4725: ("123.11", "2-2", 422), 4983: ("119.12", "2-2", 267),
    4988: ("152.23", "2-2", 1460), 5023: ("119.7", "2-2", 266), 5123: ("152.24", "2-2", 1461),
    5277: ("174.24", "2-2", 1658), 6160: ("41.14", "2-1", 414), 6161: ("152.30", "2-2", 1461),
    6192: ("118.37", "2-2", 262), 6322: ("49.4", "2-1", 522), 7036: ("80.11", "2-1", 649),
    7347: ("119.9", "2-2", 267), 7440: ("84.22", "2-1", 1001), 7512: ("97.18", "2-2", 152),
    8089: ("105.15", "2-2", 188), 8276: ("118.34", "2-2", 259), 8472: ("125.10", "2-2", 871),
    8611: ("152.35", "2-2", 1462), 8906: ("152.20", "2-2", 1459),
    1318: ("66.8", "", 774), 5085: ("108.15", "", 1482),
}
# H. Rept. number, part, committee vote page, committee vote date, motion page in Record.
REPORT = {
    1988: (138, "-pt1", 3, "2019-05-08", 2),
    2480: (74, "", 30, "2019-05-08", 14),
    2942: (166, "-pt1", 4, "2019-07-11", 44),
    3941: (391, "", 11, "2019-12-19", 49),
}


@lru_cache(None)
def pdf_hash(path):
    return digest(path)


def page_text(file, start, end):
    raw = subprocess.run(["pdftotext", "-raw", "-f", str(start), "-l", str(end), str(file), "-"],
                         check=True, capture_output=True).stdout.decode()
    lines = []
    for page in raw.split("\f"):
        page = page.split("VerDate ")[0]
        page = re.sub(r"^CONGRESSIONAL RECORD.HOUSE[^\n]*\n", "", page)
        lines.append(page)
    text = unicodedata.normalize("NFKC", "\n".join(lines))
    return " ".join(re.sub(r"(\w)-\s*\n(?=\w)", r"\1", text).lower().split())


def consent(text, n):
    subjects = list(re.finditer(r"\(h\.r\. (\d+)\)", text))
    hits = [m for m in subjects if int(m[1]) == n]
    require(len(hits) == 1, ("Consent subject", n))
    mention = hits[0]
    before = text[:mention.start()]
    after = text[mention.end():]
    discharge = before.rfind("discharged from further consideration")
    if n == 6322:
        require("without objection, the chair lays before the house" in before[-120:], n)
        discharge = -1  # The Journal supplies this step.
    else:
        request = before.rfind("unanimous consent")
        require(request >= max(0, len(before)-400) and request < discharge and
                "(h.r. " not in before[request:], ("Discharge", n))
    grant = after.index("there was no objection")
    require(grant < 850 and (n == 6322 or "immediate consideration" in after[:grant]), ("Grant", n))
    # Wording in intervening bill text can itself contain the word "passed".
    passage = after.index("third time, and passed", grant)
    require("(h.r. " not in after[:passage], ("Another bill between grant and passage", n))
    return discharge, mention.start(), mention.end()+grant, mention.end()+passage


def journal_check(text, n, section, route):
    # A running header can repeat the paragraph number above unrelated text.
    parts = re.split(r"(?:^| )t(\d+\.\d+) ", text)
    blocks = [v for k,v in zip(parts[1::2],parts[2::2],strict=True)
              if k == section and f"(h.r. {n})" in v]
    require(len(blocks) == 1, ("Journal subject", n, section))
    before, after = blocks[0].split(f"(h.r. {n})", 1)
    if route == "consent":
        require("unanimous consent" in before and "discharged" in before and
                ("bill was considered" in after or "bill was ordered to be engrossed" in after),
                ("Journal sequence", n))
        return "discharged_then_considered" if "bill was considered" in after else "discharged_then_engrossed"
    elif route == "suspension":
        require("suspend" in before, ("Journal motion", n))
        return "motion_to_suspend"
    else:
        require("house resolution 5" in before and "bill was considered" in after and
                "discharged" not in before, "Journal rule")
        return "call_under_rule"


def report_check(text, n, day):
    d = date.fromisoformat(day)
    phrase = f"{d.strftime('%B').lower()} {d.day}, {d.year}"
    block = text.partition(phrase)[2][:430]
    require(re.search(rf"h\.r\. {n}\b", block) and "voice vote" in block and
            re.search(r"report(?:ed)? (?:it )?favorably", block), ("Committee action", n))


def discharge_basis(offsets, journal):
    discharge, subject, grant, decision = offsets
    require(0 <= subject < grant < decision, "Consent entry or later question missing")
    if 0 <= discharge < subject:
        return "consent_discharge"
    require(discharge == -1 and journal in {"discharged_then_considered","discharged_then_engrossed"},
            "Need an explicit discharge before a distinct later action")
    return "journal_discharge"


def anchor(source, item, history, clocks, issue, existing):
    """Verify document-level claims when files are present, and their joins offline."""
    key, route = item["bill_id"], item["path"]
    n = int(key.split("-")[-1])
    day = item["start_day"]
    require(day == item["end_day"] and item["start_time"] < item["end_time"] and
            item["outcome"] == "passed", key)
    roles = Counter(r["role"] for r in clocks if r["code"].startswith("H"))
    require(roles == Counter(r["role"] for r in clocks if not r["code"].startswith("H"))
            and all(r["date"] == day and not r["time"] for r in clocks), ("Clock sources", key))
    opening = {r["code"] for r in history["events"] if r["dt"] == day and r["tm"] == item["start_time"]}
    if route == "consent":
        require(roles["discharged"] and not roles["reported"]
                and ("H8D000" if n == 6322 else "H30200") in opening, key)
    elif route == "special":
        require(key == "116-hr-21" and "H30000" in opening and roles["discharged"] == 2 and
                item["rule_ids"] == "116-hres-5" and item["rule_clauses"] == "4", key)
        order = next(r for r in load(DATA/"adopted-orders.jsonl.gz") if r["rule_id"] == item["rule_ids"])
        clause = " ".join(order["html"].lower().split()).split("sec. 4.")[1].split("sec. 5.")[0]
        require("(h.r. 21)" in clause and "discharg" not in clause and
                order["source"] == item["authority_url"], key)
        basis = "rule_no_explicit_discharge"
    else:
        require(route == "suspension" and "H30300" in opening and n in REPORT and
                roles["reported"] == 1, key)
        basis = "filing_time_unknown"
    rec_url = issue["source"]
    if route == "special":
        first, last = 32, 32
    else:
        url, pn = item["question_source"].split("#page=")
        require(url == rec_url and item["decision_source"].startswith(url+"#page="), key)
        first = int(pn) - int(n == 8472)  # request crosses the page break
        last = int(item["decision_source"].split("#page=")[1])
        if n in REPORT:
            first = REPORT[n][-1]
    marks = ()
    if source:
        path = source/"records"/rec_url.split("/")[-1]
        require(pdf_hash(path) == issue["sha256"], key)
        block = page_text(path, first, last)
        if route == "consent":
            marks = consent(block, n)
        elif route == "special":
            require("pursuant to house resolution 5, i call up the bill (h.r. 21)" in block, key)
        else:
            require(f"suspend the rules and pass the bill (h.r. {n})" in block, key)
    elif route == "consent":
        marks = tuple(map(int,existing["record_offsets"].split("|")))
    entry = journal = journal_hash = finding = ""
    if n in JOURNAL:
        entry, suffix, page = JOURNAL[n]
        name = "GPO-HJOURNAL-"+day[:4]
        filename = name+("-"+suffix if suffix else "")+".pdf"
        journal = f"{LOCATOR}{name}/pdf/{filename}#page={page}"
        if source:
            path = source/"catalog"/filename
            journal_hash = pdf_hash(path)
            finding = journal_check(page_text(path, page-1, page+1), n, entry, route)
        else:
            journal_hash = existing["journal_sha256"]
            finding = existing["journal_action"]
    if route == "consent":
        basis = discharge_basis(marks, finding)
        require((basis == "journal_discharge") == (n == 6322), key)
        if entry:
            require(finding in {"discharged_then_considered","discharged_then_engrossed"}, key)
    earlier = report = report_hash = ""
    if n in REPORT:
        number, part, page, earlier, _ = REPORT[n]
        name = f"CRPT-116hrpt{number}"
        filename = name+part+".pdf"
        report = f"{LOCATOR}{name}/pdf/{filename}#page={page}"
        require(earlier < day, key)
        if source:
            path = source/"sameday"/filename
            report_hash = pdf_hash(path)
            report_check(page_text(path, page, page), n, earlier)
        else:
            report_hash = existing["report_sha256"]
    require(all(bool(re.fullmatch("[0-9a-f]{64}", h)) == bool(u) for u,h in
                ((journal,journal_hash),(report,report_hash))), key)
    return dict(bill_id=key, day=day, first_time=item["start_time"], end_time=item["end_time"],
                path=route, discharged=roles["discharged"], reported=roles["reported"],
                decision=basis, later_action=int(basis in {"consent_discharge","journal_discharge"}),
                record=rec_url+f"#page={first}", record_offsets="|".join(map(str,marks)),
                decision_source=item["decision_source"], record_sha256=issue["sha256"],
                journal_section=entry, journal_action=finding, journal=journal, journal_sha256=journal_hash,
                earlier_vote=earlier, report=report, report_sha256=report_hash,
                authority=item["authority_url"], xml_sha256=history["xml"])


def reconcile(source=None):
    chronology = rows(C/"chronology-by-bill.csv")
    ties = {r["bill_id"]: r for r in chronology if r["access_order"] == "unknown_order"}
    require(len(ties) == len({k.split("-")[-1] for k in ties}) == 33, "Unexpected tie population")
    visits = [r for r in rows(C/"reading.csv") if r["bill_id"] in ties]
    require(Counter(r["bill_id"] for r in visits) == Counter(ties.keys()), "Visit count")
    history = {x["bill"]:x for x in load(DATA/"house-histories.jsonl.gz") if x["bill"] in ties}
    clock = defaultdict(list)
    for row in rows(DATA/"committee-clocks.csv"):
        if row["bill_id"] in ties:
            clock[row["bill_id"]].append(row)
    issues = {r["package"]:r for r in rows(COVERAGE/"issue-inventory.csv") if r["book"] == "house"}
    old = {} if source else {r["bill_id"]:r for r in rows(FILE)}
    results = []
    for visit in visits:
        key = visit["bill_id"]
        require(visit["start_day"] == ties[key]["advance_date"] == ties[key]["first_floor_date"], key)
        issue = issues[pkg(visit["start_day"])]
        results.append(anchor(source, visit, history[key], clock[key], issue, old.get(key)))
    return results, chronology


def counts(data, chronology):
    by_id = {r["bill_id"]:r for r in data}
    total = Counter()
    for c in YEARS:
        group = [x for x in chronology if x["bill_id"].startswith(c+"-")]
        dates = Counter(x["access_order"] for x in group)
        focus = [r for key,r in by_id.items() if key.startswith(c+"-")]
        resolved = sum(int(r["later_action"]) for r in focus)
        prior_votes = sum(bool(r["earlier_vote"]) for r in focus)
        certain = dates["later_date"] + dates["same_day_later_time"] + resolved
        possible = certain + len(focus) - resolved
        require(possible + dates["no_subsequent_visit"] == len(group), c)
        print(c, len(group), "both,", certain, "to", possible, "later,",
              resolved, "ordered by text,", prior_votes, "separate earlier votes")
        total.update(certain=certain, possible=possible, resolved=resolved, prior_votes=prior_votes)
    return total


def acquire(folder):
    """Optional, explicit network pass for only the 31 pinned public PDFs."""
    queued = {}
    for row in rows(FILE):
        for column, subdir in (("record", "records"), ("journal", "catalog"), ("report", "sameday")):
            url = row[column].split("#")[0]
            if not url:
                continue
            require(url.startswith(LOCATOR) and url.endswith(".pdf"), url)
            dest = folder/subdir/url.rsplit("/", 1)[1]
            pin = (url, row[column+"_sha256"])
            require(queued.setdefault(dest, pin) == pin, dest.name)
    require(len(queued) == 31, "Source PDF inventory changed")
    for dest,(url, expected) in queued.items():
        if dest.exists():
            require(digest(dest) == expected, f"Existing file differs: {dest.name}")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dest.parent) as temp:
            pending = Path(temp)/dest.name
            with urlopen(url, timeout=120) as response, pending.open("wb") as output:
                shutil.copyfileobj(response, output)
            require(digest(pending) == expected, f"Source version differs: {dest.name}")
            dest.hardlink_to(pending)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="Check the primary PDFs with pdftotext")
    parser.add_argument("--fetch", action="store_true", help="Retrieve missing pinned PDFs from GovInfo")
    parser.add_argument("--out", type=Path, help="Write the PDF reconstruction to a scratch file")
    args = parser.parse_args()
    if args.fetch:
        require(args.sources, "Specify --sources for the PDF cache")
        acquire(args.sources)
    data, chronology = reconcile(args.sources)
    if args.out:
        require(args.sources and args.out.resolve() != FILE, "Use a separate path for a raw reconstruction")
        dump_csv(args.out, data)
    else:
        expected = [{k: str(v) for k,v in r.items()} for r in data]
        require(expected == rows(FILE), "Anchor mismatch")
    totals = counts(data, chronology)
    require(totals == Counter(certain=1670, possible=1675, resolved=28, prior_votes=4),
            "Same-day comparison changed")
    print("Checked", len(data), "orders using", "primary PDFs" if args.sources else "retained evidence")

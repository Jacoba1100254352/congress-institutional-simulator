"""Independent survey, operative resolution and House-use crosswalks."""
from __future__ import annotations

import argparse
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import html
from pathlib import Path
import re
import subprocess

from primary import LOCATOR, clerk_row, house_number, text_sections
from reconcile import DEEMED, episodes, gov_roll
from sources import CACHE, DATA, RAW, STUDY, digest, dump_csv, load, order, require, rows
from snapshot import BILL_MENTION

# Absent or inconsistent literal Table 1a entries, checked against enacted orders.
# H.Res.504 authorizes consideration. H.Res.508 supplies the later amendment list.
SUPPLEMENTAL = {
    ("116-hr-21", "5"): "closed",
    ("117-hr-3684", "504"): "subsequent_order",
    ("117-hr-3755", "667"): "closed",
    ("117-hr-4445", "900"): "structured",
    ("117-hr-6531", "1119"): "closed",
    ("117-hr-7309", "1119"): "structured",
}
EXCEPTIONS = {"116-hres-755": "rds", "116-hres-798": "rds", "118-hres-524": "rh"}
DEEM_RX = re.compile(r"(?:considered|deemed) (?:as |to have )?(?:passed|taken from|concurred|agreed to)", re.I)
AUTO_RX = re.compile(r"(?:shall be|is hereby|is) (?:considered (?:as |to be )?)?adopted", re.I)


def package(key):
    c, _, n = key.split("-")
    return f"BILLS-{c}hres{n}{EXCEPTIONS.get(key, 'eh')}"


@lru_cache(maxsize=4)
def survey_lines(file):
    raw = file.read_text()
    pre = re.search(r"<pre\b[^>]*>(.*?)</pre>", raw, re.S | re.I)[1]
    return html.unescape(re.sub(r"<[^>]+>", "", pre)).splitlines()


def verify_survey(cache, grants):
    verified = []
    for g in grants:
        file = cache / (g["survey_package"] + ".htm")
        lines = survey_lines(file)
        require(digest(file) == g["survey_source_sha256"], ("Incorrect survey", file))
        n, rule = g["covered_measure_number"], g["rule_number"]
        index = int(g["survey_row_number"]) - 1
        # Keep the literal identifier even if the order names another subject.
        rx = re.compile(rf"H\.\s*Res\.\s*{rule}\s+H\.\s*R\.\s*{n}\b", re.I)
        hits = [i for i in range(index-2, index+3) if 0 <= i < len(lines) and rx.search(lines[i])]
        require(len(hits) == 1, ("Check literal survey row", g["grant_id"], hits))
        verified.append(dict(grant_id=g["grant_id"], survey_source_url=g["survey_source_url"],
                             survey_source_sha256=digest(file), one_based_pre_line=hits[0]+1,
                             literal_line=" ".join(lines[hits[0]].split())))
    return verified


def targeted(value, section, c, rule, n):
    label = section
    body = value[section]
    if body.startswith("The bills referred to in the first section"):
        subsection = re.search(rf"\(([a-z])\) The bill \(H\.\s*R\.\s*{n}\)", body)
        label = f"1+2({subsection[1]})" if subsection else "1+2"
        body = value["1"] + " " + body
    elif c == "118" and rule == "5" and section == "5":
        if n == "21":
            body = body.split("(b) Upon adoption")[0]
            label = "5(a)"
        else:
            body = body[body.index("(b) Upon adoption"):]
            subsection = re.search(rf"\((\d+)\) The bill \(H\.\s*R\.\s*{n}\)", body)
            require(subsection, n)
            label = f"5(b)+5(c)({subsection[1]})"
    return label, body


def used_rules():
    sections = defaultdict(dict)
    for rec in load(DATA / "house-histories.jsonl.gz"):
        for t in episodes(rec):
            if t.outcome == "vacated":
                continue
            for rule in t.rules:
                key = f"{t.bill[:3]}-hres-{rule}"
                if t.scope == "collective":
                    clause = re.search(r"section (\d+)", t.end["text"], re.I)[1]
                    tag = ("collective", clause)
                else:
                    tag = ("deemed" if t.scope == "deemed" else "passage" if t.is_passage else "post", "")
                require(sections[key].get(t.bill, tag) == tag, (t.bill, rule, tag))
                sections[key][t.bill] = tag
    return sections


def roll_locator(e):
    roll = gov_roll(e)
    return f"{roll[0]}-{roll[1]:03d}" if roll else ""


def reported_check(folder):
    """The reported copy is usable only after checking the two operative sections as read."""
    pkg = "CREC-2023-06-21"
    record = folder / (pkg+"-house.pdf")
    text = subprocess.run(["pdftotext", "-f", "9", "-l", "9", "-raw", str(record), "-"],
                          capture_output=True, check=True).stdout.decode()
    require("H3003" in text and "H. RES. 524" in text, "Record locator for H.Res. 524")
    def norm(t):
        return re.sub("[^a-z0-9]", "", t.lower())
    read = norm(text).split("hres524resolvedthat", 1)[-1].split("sec3uponadoption")[0]
    path = folder / (package("118-hres-524") + ".htm")
    sections = text_sections(path)
    reported = norm(sections["1"]+"sec2"+sections["2"])
    require(len(read) == 4268 and read == reported, "H.Res.524 reported vs read")
    vote = clerk_row(folder.parent / "clerk/2023-275.xml")
    require(vote["subject"] == "118-hres-524" and vote["result"] == "Passed" and
            vote["question"] == "On Agreeing to the Resolution", "H.Res.524 final action")
    return dict(rule_id=vote["subject"], rule_sections="1|2", bills="118-hr-3564|118-hr-3799",
                reported_sha256=digest(path), normalized_length=len(read), read_sha256=sha256(read.encode()).hexdigest(),
                record=f"{LOCATOR}{pkg}/pdf/{record.name}#page=9", printed_page="H3003",
                record_sha256=digest(record), adoption_roll=vote["source"], roll_sha256=vote["sha256"])


def extract(folder, dest, survey):
    grants = [g for g in rows(RAW / "house_special_rule_grants.csv") if g["covered_measure_type"] == "hr"]
    dump_csv(dest / "survey-checks.csv", verify_survey(survey, grants))
    dump_csv(dest / "rule-readback.csv", [reported_check(folder)])
    extract_orders(folder, dest)


def extract_orders(folder, dest):
    """Replay the text scan separately from survey and Record PDF collection."""
    uses = used_rules()
    inventory, authority, candidates, missing = [], [], [], []
    recs = {r["bill"]: r for r in load(DATA / "resolution-histories.jsonl.gz") if r["adoption_indices"]}
    for key, rec in recs.items():
        c, _, rule = key.split("-")
        pkg = package(key)
        path = folder / (pkg + ".htm")
        if not path.exists():
            missing.append(key)
            continue
        file_hash = digest(path)
        section_map = {s:v.split("</pre>")[0].strip() for s, v in text_sections(path).items()}
        enacted = [e for e in rec["events"] if e["i"] in rec["adoption_indices"]]
        action = next((e for e in enacted if e["src"] == "2"), enacted[0])
        # Search entire retained sections, recording every named H.R.
        # H.Res.1160 section 6 lists the subject and four predicates.
        for name, text in section_map.items():
            signal = DEEM_RX.search(text)
            named = list(dict.fromkeys(c+"-hr-"+i for i in BILL_MENTION.findall(text)))
            if signal and named:
                if len(named) > 1:
                    require(key == "118-hres-1160" and name == "6" and named[0] == "118-hr-815" and
                            set(named[1:]) == {f"118-hr-{n}" for n in (8034, 8035, 8036, 8038)} and
                            "Upon disposition of the bills specified in subsection (d)" in text, (key, name, named))
                candidates.append(dict(rule_id=key, clause=name, first_hr=named[0], other_hr="|".join(named[1:]),
                                       signal=signal[0], source_sha256=file_hash))
        inv = dict(rule_id=key, source=f"{LOCATOR}{pkg}/html/{path.name}", file_sha256=file_hash,
                   version=EXCEPTIONS.get(key, "eh"), xml_sha256=rec["xml"], actions_sha256=rec["history"],
                   adoption_index=action["i"], adoption_date=action["dt"], adoption_code=action["code"],
                   adoption_roll=roll_locator(action), assigned_bills=len(uses.get(key, {})))
        inventory.append(inv)
        for b, (purpose, selected) in uses.get(key, {}).items():
            n = b.split("-")[-1]
            match = [k for k,v in section_map.items() if house_number(n).search(v)]
            if purpose == "collective":
                clause, language = selected, section_map[selected]
                require(re.search("multiple measures", language, re.I) and
                        re.search("withdrawn", language, re.I) and
                        re.search("vacated", language, re.I), ("missing vacatur", key))
            else:
                require(match, ("No focal bill", b, key))
                clause, language = targeted(section_map, match[0], c, rule, n)
                require(house_number(n).search(language), (key, b, clause))
                if purpose == "deemed":
                    require(DEEM_RX.search(language) and re.search("concurred|agreed to", language, re.I),
                            ("No operative concurrence", key, b))
                if purpose == "passage":
                    require(re.search("in order to consider|committee of the whole|consideration of|Speaker may"
                                      "|bills referred|orders of business", language, re.I),
                            ("No authority", key, b))
            # A short excerpt of operative language keeps the evidence auditable offline.
            trimmed = language[:2500]
            automatic = bool(AUTO_RX.search(language) and re.search("amendment|substitute", language, re.I))
            authority.append(dict(rule_id=key, bill_id=b, purpose=purpose, clause=clause,
                                  other_sections="|".join(match[1:]), automatic_text_signal=int(automatic),
                                  language_sha256=sha256(language.encode()).hexdigest(),
                                  language_characters=len(language), operative_excerpt=trimmed))
    print("Reviewed resolution files", len(inventory), "uses", len(authority), "missing", len(missing), missing[:6])
    print("Deeming leads", [(v["rule_id"], v["first_hr"]) for v in candidates])
    require(set(uses) <= set(recs)-set(missing), ("Missing operative rule", set(uses)-set(recs), set(uses)&set(missing)))
    dump_csv(dest / "resolution-files.csv", inventory)
    dump_csv(dest / "verified-authorities.csv", authority)
    dump_csv(dest / "reverse-mentions.csv", candidates)
    require(not missing, ("Incomplete reverse scan", missing))


def audit(data, out):
    entries = rows(data / "verified-authorities.csv")
    verified = {(k["bill_id"], k["rule_id"].split("-")[-1]):k for k in entries if k["purpose"] == "passage"}
    survey = {(k["covered_measure_id"], k["rule_number"]):k
              for k in rows(RAW / "house_special_rule_grants.csv") if k["covered_measure_type"] == "hr"}
    files = {v["rule_id"]:v for v in rows(data / "resolution-files.csv")}
    literal = {r["grant_id"]:r for r in rows(data / "survey-checks.csv")}
    require(len(files) == 618 and len(survey) == len(literal) == 354, "Audit inventory")
    require(set(verified)-set(survey) == set(SUPPLEMENTAL), "Check missing Table 1a locations")
    require({(r["first_hr"], r["rule_id"].split("-")[-1]) for r in rows(data / "reverse-mentions.csv")} ==
            {(b, n) for (b, i), n in DEEMED.items()}, "Check unmatched reverse deeming leads")
    crosswalk = []
    for b, rule in sorted(set(survey) | set(verified), key=lambda v: (order(v[0]), int(v[1]))):
        g, a = survey.get((b, rule), {}), verified.get((b, rule), {})
        key = f"{b[:3]}-hres-{rule}"
        if g:
            require(g["grant_id"] in literal and int(g["rule_passed_house"]) == int(key in files), key)
            if key in files:
                require(g["rule_source_xml_sha256"] == files[key]["xml_sha256"] and
                        g["rule_actions_sha256"] == files[key]["actions_sha256"], key)
        if a:
            status = "agreement" if g else "additional_operative_link"
        elif key not in files:
            status = "not_adopted"
        elif b == "117-hr-3775" and rule == "667":
            status = "wrong_measure_in_table"
        else:
            status = "authority_without_direct_use"
        rights = g.get("amendment_structure") or SUPPLEMENTAL.get((b, rule), "")
        crosswalk.append(dict(bill_id=b, rule_id=key, status=status, observed_rights=rights if a else "",
                              grant_id=g.get("grant_id", ""), clause=a.get("clause", ""),
                              text_signal=a.get("automatic_text_signal", "")))
    dump_csv(out / "grant-audit.csv", crosswalk)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--collect", type=Path)
    p.add_argument("--survey", type=Path, default=CACHE.parent / "house-rules-surveys")
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--out", type=Path, default=STUDY / "results")
    args = p.parse_args()
    if args.collect:
        extract(args.collect, args.data, args.survey)
    audit(args.data, args.out)

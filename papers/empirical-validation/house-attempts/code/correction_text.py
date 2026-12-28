"""Distinguish a correction order from a later bill vote or an unexplained text discrepancy."""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

from printing import CORRECTED, DATA, DEST, checksum, normal, segments
from sources import digest, dump_csv, load, require, rows, write_jsonl
from verbal import read_parts

LARGE, SMALL, RES = "116-hr-6201", "117-hr-5763", "116-hres-904"
ORDERS = [
    (
        LARGE,
        "CREC-2020-03-13",
        "ment of the bill, h.r. 6201, the clerk",
        "there was no objection",
        "consent_general",
    ),
    (
        LARGE,
        "CREC-2020-03-16",
        "directing the clerk of the house of representatives to make corrections",
        "the resolution was agreed to",
        RES,
    ),
    (
        SMALL,
        "CREC-2021-10-28",
        "ment of h.r. 5763, the clerk be directed",
        "there was no objection",
        "consent_specific",
    ),
]


def primary(folder):
    file = folder / "BILLS-116hres904eh.htm"
    (reference,) = [r for r in rows(DATA / "resolution-files.csv") if r["rule_id"] == RES]
    require(digest(file) == reference["file_sha256"] and reference["adoption_date"] == "2020-03-16", RES)
    text = html.unescape(file.read_text())
    rule = text[text.index("Resolved,") : text.index("Attest:")].strip()
    for b, pkg, begin, end, kind in ORDERS:
        content, offset = read_parts(folder, pkg, True)
        i = content.index(begin)
        j = content.index(end, i)
        x, y = offset(i), offset(j)
        yield dict(
            bill_id=b,
            authority=kind,
            date=pkg[5:],
            first=x[3],
            last=y[3],
            pdf_sha256=x[1],
            opening=x[0] + "#page=" + str(x[2]),
            decision=y[0] + "#page=" + str(y[2]),
            rule_file=reference["source"] if kind == RES else "",
            rule_sha256=digest(file) if kind == RES else "",
            text=rule if kind == RES else content[i : j + len(end)],
        )


def verify(data):
    copies = list(load(data / "correction-sources.jsonl.gz"))
    require([r["authority"] for r in copies] == [x[-1] for x in ORDERS], "Correction order")
    rule = copies[1]["text"]
    require(
        "technical corrections and conforming changes" in copies[0]["text"]
        and "hr6201makethefollowingcorrections" in normal(rule),
        LARGE,
    )
    require("insert of this section after c".replace(" ", "") in normal(copies[2]["text"]), SMALL)
    inputs = {
        r["bill_id"]: normal(r["body"])
        for r in load(data / "motions.jsonl.gz")
        if r["bill_id"] in (LARGE, SMALL)
    }
    outputs = {
        r["bill_id"]: normal(r["body"])
        for r in load(data / "engrossed.jsonl.gz")
        if r["bill_id"] in (LARGE, SMALL)
    }
    parts = re.split(r"^\(\d\) Amend division ([A-G]) to read as follows:\s*", rule, flags=re.M)
    require(parts[1::2] == list("ACEFG"), RES)
    headings = [
        "division" + d + start
        for d, start in zip(
            "abcdefgh",
            (
                "secondcorona",
                "nutritionwaivers",
                "emergencyfamily",
                "emergencyunemploy",
                "emergencypaidsick",
                "healthprovisions",
                "taxcreditsfor",
                "budgetaryeffects",
            ),
            strict=True,
        )
    ]

    def divisions(s):
        require(all(s.count(t) == 2 for t in headings), "Contents and division headings")
        offsets = [s.rindex(t) for t in headings]
        require(offsets == sorted(offsets), "Division order")
        return {letter: s[i:j] for letter, i, j in zip("ABCDEFG", offsets[:-1], offsets[1:], strict=True)}

    initial, final = divisions(inputs[LARGE]), divisions(outputs[LARGE])
    for division, body in zip(parts[1::2], parts[2::2], strict=True):
        exact = normal(body)
        earlier = initial[division]
        later = final[division]
        change = list(segments(exact, later))
        require(
            exact != earlier
            and (
                not change
                if division != "F"
                else [p[2:] for p in change] == [("", "tion"), ("", "tion"), ("", "and")]
            ),
            division,
        )
        yield dict(
            bill_id=LARGE,
            provision=division,
            rule_id=RES,
            motion_sha256=checksum(earlier),
            corrected_sha256=checksum(exact),
            engrossed_sha256=checksum(later),
            matches_engr=int(not change),
            residual="section_labels_and_conjunction" if change else "",
        )
    a, z = inputs[SMALL], outputs[SMALL]
    edited = a.replace("subsectionsabandctheamendments", "subsectionsabandcofthissectiontheamendments")
    require(edited == z and a != z, SMALL)
    yield dict(
        bill_id=SMALL,
        provision="page_3_line_17",
        rule_id="unanimous_consent",
        motion_sha256=checksum(a),
        corrected_sha256=checksum(edited),
        engrossed_sha256=checksum(z),
        matches_engr=1,
        residual="",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--folder", type=Path)
    p.add_argument("--data", type=Path, default=DEST)
    p.add_argument("--out", type=Path, default=CORRECTED)
    opt = p.parse_args()
    if opt.folder:
        write_jsonl(opt.data / "correction-sources.jsonl.gz", list(primary(opt.folder)))
    index = [
        {k: v for k, v in r.items() if k != "text"} for r in load(opt.data / "correction-sources.jsonl.gz")
    ]
    dump_csv(opt.out / "correction-locators.csv", index)
    dump_csv(opt.out / "correction-comparisons.csv", list(verify(opt.data)))

#!/usr/bin/env python3
"""Select the House floor pilot and summarize two checks on the frozen labels."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict

from write_house_procedure_source_audit import ACTIONS, PANEL, ROOT, chamber, csv_text, read_rows


REPORT = ROOT / "reports/house-floor-attempt-pilot.md"
SAMPLE = ROOT / "reports/house-floor-attempt-pilot-sample.csv"
DEVELOPMENT = ("116", "117")
MIXED = "mixed_special_rule_and_suspension"
STRATA = {
    MIXED: 6,
    "adopted_special_rule": 1,
    "suspension": 1,
    "no_floor_committee_advanced": 1,
    "no_floor_no_committee_advance": 1,
}
SAMPLE_FIELDS = (
    "bill_id", "cohort", "stratum", "rank_in_stratum", "stratum_size",
    "source_url", "source_xml_sha256", "actions_sha256",
)


def pilot_sample(panel):
    strata = defaultdict(list)
    for row in panel:
        if row["congress"] not in DEVELOPMENT:
            continue
        stratum = row["floor_path"]
        if row["floor_considered"] == "0":
            stratum = ("no_floor_committee_advanced" if row["committee_advanced"] == "1"
                       else "no_floor_no_committee_advance")
        strata[row["congress"], stratum].append(row)

    sample = []
    for congress in DEVELOPMENT:
        for stratum, count in STRATA.items():
            pool = sorted(strata[congress, stratum], key=lambda row: hashlib.sha256(
                f"house-floor-pilot-v1:{row['bill_id']}".encode("utf-8")
            ).digest())
            if len(pool) < count:
                raise ValueError(f"Too few {congress} bills in {stratum}: {len(pool)}")
            for rank, row in enumerate(pool[:count], 1):
                sample.append({
                    "cohort": congress, "stratum": stratum, "rank_in_stratum": rank,
                    "stratum_size": len(pool),
                    **{key: row[key] for key in ("bill_id", "source_url", "source_xml_sha256", "actions_sha256")},
                })
    if len({row["bill_id"] for row in sample}) != len(sample):
        raise ValueError("Pilot must contain unique bills")
    return sample


def direct_suspension_start(row):
    return (
        row["evidence_kind"] == "suspension"
        and chamber(row) == "house"
        and row["action_code"] == "H30000"
        and row["text"].casefold().startswith("considered under suspension of the rules")
    )


def first_stage_order(panel, congresses):
    counts = Counter()
    for row in panel:
        if (row["congress"] not in congresses or row["committee_advanced"] != "1"
                or row["floor_considered"] != "1"):
            continue
        advance, floor = row["committee_advanced_date"], row["floor_considered_date"]
        if not advance or not floor:
            counts["missing"] += 1
        elif advance < floor:
            counts["advance_first"] += 1
        elif advance > floor:
            counts["floor_first"] += 1
        else:
            counts["same_day"] += 1
    return counts


def render_report(panel, sample, actions):
    directly_considered = {row["bill_id"] for row in actions if direct_suspension_start(row)}
    lines = [
        "# House Floor Attempt Pilot",
        "",
        "The registered sample contains 20 development bills. This report records the selection",
        "and two checks on the original labels. Review of the individual attempts is in progress.",
        "",
        "[Sample with source records](house-floor-attempt-pilot-sample.csv) · "
        "[Study protocol](../papers/empirical-validation/house-floor-attempt-study-protocol.md)",
        "",
        "## First recorded dates",
        "",
        "The original committee-to-floor statistic counts bills observed at both stages. The",
        "first recorded dates establish the order when they differ. A floor visit before committee",
        "advancement can coexist with a later floor visit. The counts below concern first dates.",
        "",
        "| Congress | Both stages | Advancement first | Floor first | Same day, unresolved | Missing date |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, cohort in (("116th–117th", DEVELOPMENT), ("118th", ("118",))):
        counts = first_stage_order(panel, cohort)
        lines.append(
            f"| {label} | {sum(counts.values())} | {counts['advance_first']} | "
            f"{counts['floor_first']} | {counts['same_day']} | {counts['missing']} |"
        )

    lines.extend((
        "",
        "## Suspension evidence in the original mixed-route category",
        "",
        "A direct start requires a House floor action explicitly saying the bill was considered",
        "under suspension. Rule descriptions that mention suspension do not meet that criterion.",
        "The extract covers selected Floor actions. A missing direct start leaves other",
        "procedural evidence to review, including motions on Senate amendments recorded under",
        "Resolving Differences. The counts are a source diagnostic and do not recode the panel.",
        "",
        "| Cohort | Originally mixed | Direct House suspension start |",
        "| --- | ---: | ---: |",
    ))
    for label, rows, field in (("Development", panel, "floor_path"), ("Pilot", sample, "stratum")):
        for congress in DEVELOPMENT:
            ids = {row["bill_id"] for row in rows
                   if row["bill_id"].startswith(f"{congress}-hr-") and row[field] == MIXED}
            lines.append(f"| {label}, {congress}th | {len(ids)} | {len(ids & directly_considered)} |")
    lines.extend((
        "",
        "Sources are the [frozen bill panel](../data/validation/raw/house_agenda_control.csv)",
        "and [House procedure action extract](../data/validation/raw/house_procedure_audit_actions.csv).",
        "",
        "Run `make house-floor-attempt-pilot` to regenerate both files from committed inputs.",
        "",
    ))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    panel = read_rows(PANEL)
    sample = pilot_sample(panel)
    for path, content in (
        (SAMPLE, csv_text(sample, SAMPLE_FIELDS)),
        (REPORT, render_report(panel, sample, read_rows(ACTIONS))),
    ):
        expected = content.encode("utf-8")
        if args.check:
            if not path.is_file() or path.read_bytes() != expected:
                raise SystemExit(f"Stale House floor attempt pilot output: {path.relative_to(ROOT)}")
        else:
            path.write_bytes(expected)


if __name__ == "__main__":
    main()

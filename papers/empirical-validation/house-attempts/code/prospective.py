"""Version 1 first-procedure test for a future closed cohort. Accept local, adjudicated files only."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

from forecast import FIRST, Sequence, counts, dist, error, one_reassignment
from sources import STUDY, digest, load, require, rows

TRAINING = STUDY / "results/bill-outcomes.jsonl.gz"
SEAL = "01dd4cdeeb3fe676d45648d14872411efa12d602f3041645efdf2613fe15a664"
CLOSE = date(2029, 1, 3)
FIRST_SNAPSHOT = date(2029, 4, 3)
MARGIN = 0.01
LIMIT = 0.05


def profiles(introductions, majority):
    require(majority in ("D", "R"), "Opening House majority required")
    units = {}
    for r in introductions:
        b = r["bill_id"]
        require(re.fullmatch(r"120-hr-[1-9]\d*", b) and b not in units, b)
        dt = date.fromisoformat(r["introduced_date"])
        require(date(2027, 1, 3) <= dt <= CLOSE, dt)
        half = min(4, 1+2*(dt.year-2027)+int(dt.month >= 7))
        p = r["sponsor_party"]
        status = ("majority" if p == majority else "minority" if p in ("R", "D")
                  else "missing" if p in ("", "unknown") else "other")
        units[b] = dict(bill_id=b, cell=f"{status}.{half}")
    return units


def run(units, outcomes, train):
    seen = set()
    matched = []
    for row in outcomes:
        b, value = row["bill_id"], row["first"]
        require(b in units and b not in seen, ("Roster mismatch", b))
        require(value in FIRST+("no_direct",), ("Adjudication incomplete", b, value))
        seen.add(b)
        if value != "no_direct":
            matched.append(dict(**units[b], first=value))
    require(matched and seen == set(units), "Require a complete, nonempty endpoint")
    # Evaluate the fixed conditional forecast without test outcomes in any fitted probabilities.
    base = dist(counts([r for r in train if r["congress"] == "118"], "first"))
    estimate = Sequence(train).predict(matched, "first", "eligible")
    n = counts(matched, "first")
    actual = dist(n)
    e, ref = error(estimate, actual), error(base, actual)
    return dict(protocol=1, target=120, introduced=len(units), eligible=len(matched), categories=FIRST,
                observed=n, forecast=estimate, reference=base, forecast_tv=e, reference_tv=ref,
                threshold_met=(e <= LIMIT and ref-e >= MARGIN), one_reassignment=one_reassignment(n, estimate))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--introductions", type=Path, required=True)
    p.add_argument("--adjudicated", type=Path, required=True)
    p.add_argument("--majority", choices=["D", "R"], required=True)
    p.add_argument("--snapshot-date", type=date.fromisoformat, required=True)
    args = p.parse_args()
    require(FIRST_SNAPSHOT <= args.snapshot_date <= date.today(), "Wait for the post-close snapshot")
    require(digest(TRAINING) == SEAL, "Training rows changed")
    require(digest(Path(__file__).with_name("forecast.py")) ==
            "98436dd500d3fdd420a7de62828bb9988c985640035d5e94c1be54adf298e663", "Forecast code changed")
    data = profiles(rows(args.introductions), args.majority)
    result = run(data, rows(args.adjudicated), list(load(TRAINING)))
    result.update(majority=args.majority, snapshot_date=args.snapshot_date.isoformat(),
                  intro_sha256=digest(args.introductions), outcomes_sha256=digest(args.adjudicated))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Compare the same-named v21 inputs in this project's own history. Read only."""
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import fmean, quantiles
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
CSV = "reports/simulation-campaign-v21-paper.csv"
VERSIONS = (
    ("court", "b5cc54054e9556d0c110b5699ad415ba693e3eb0"),
    ("baseline", "202d481d98141473b3f684fc8dec673ec5750dc3"),
    ("frozen", "3ad9f94e56d5b08f045dcb63f6e1212deb545e6d"),
)


def load(name, revision):
    data = subprocess.check_output(["git", "show", f"{revision}:{CSV}"], cwd=ROOT)
    if name == "frozen" and data != (ROOT / CSV).read_bytes():
        raise ValueError("Campaign bytes changed since 3ad9f94. Reassess the downstream inventory.")
    reader = csv.DictReader(StringIO(data.decode()))
    fields = reader.fieldnames
    if not fields or len(set(fields)) != len(fields):
        raise ValueError("Check column names")
    rows = {}
    for r in reader:
        key = r["caseKey"], r["scenarioKey"]
        if key in rows or None in r or None in r.values():
            raise ValueError(f"Check {name} {key}")
        rows[key] = r
    print(name, sha256(data).hexdigest(), len(rows), len(fields), file=sys.stderr)
    return rows


def profile(rows, field):
    if field not in next(iter(rows.values())):
        return [""] * 4
    try:
        values = [float(r[field]) for r in rows.values()]
    except ValueError:
        return [""] * 4
    cut = quantiles(values, n=10, method="inclusive")
    return [f"{x:.8f}" for x in [fmean(values), cut[0], cut[4], cut[8]]]


def main():
    data = [load(*item) for item in VERSIONS]
    frozen = data[-1]
    fields = list(next(iter(frozen.values())))
    for rows in data[:-1]:
        if rows.keys() - frozen.keys() or next(iter(rows.values())).keys() - set(fields):
            raise ValueError("Review removed fields or keys before summarizing")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["field", "courtDifferences", "baselineDifferences", "revisionDifferences",
                  *(name + x for name, _ in VERSIONS for x in ("Mean", "P10", "Median", "P90"))])
    for f in fields:
        counts = [sum(r[f] != frozen[k][f] for k, r in rows.items())
                  if f in next(iter(rows.values())) else "absent" for rows in data[:-1]]
        out.writerow([f, *counts, 0, *(v for rows in data for v in profile(rows, f))])


if __name__ == "__main__":
    main()

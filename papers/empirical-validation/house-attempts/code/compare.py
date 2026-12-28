"""Compare regenerated content. Two external-source receipts are checked in receipts.py."""
from __future__ import annotations

import argparse
import gzip
from pathlib import Path

from check_corrected import audit, bounds, coverage
from sources import DATA, STUDY, dump_csv, require


def content(path):
    return gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()


def compare(expected, actual):
    require(expected.is_file() and actual.is_file(), (expected.name, actual.name))
    require(content(expected) == content(actual), f"Changed content in {expected.name}")


def verify(folder):
    expected = STUDY/"results"
    base, out = folder/"results", folder/"corrected"
    records, questions = audit(base, out)
    # This test reads the twelve independently inspected negative IDs.
    coverage(expected, records, questions)
    dump_csv(out/"bounds.csv", list(bounds(base, out, records, questions)))
    compared = 0
    for original, regenerated, receipts in ((expected, base, {"index-comparison.csv", "negative-checks.csv"}),
                                             (STUDY/"corrected", out, set())):
        names = {p.name for p in original.iterdir() if p.is_file() and not p.name.startswith(".")}
        observed = {p.name for p in regenerated.iterdir() if p.is_file() and not p.name.startswith(".")}
        require(names == observed | receipts and observed.isdisjoint(receipts),
                (original.name, names ^ observed))
        for name in sorted(observed):
            compare(original/name, regenerated/name)
            compared += 1
    compare(DATA/"trial-votes.csv.gz", folder/"trial-votes.csv")
    for name in ("retry-text.csv", "additional-retry.csv"):
        compare(DATA/name, folder/name)
    print("Matched", compared, "regenerated result files, Java votes and both return-text tables")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    verify(p.parse_args().folder)

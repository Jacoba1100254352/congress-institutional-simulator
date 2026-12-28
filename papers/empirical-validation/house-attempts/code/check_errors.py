"""Recalculate benchmark errors with integer counts and rational arithmetic, without fitting code."""
from collections import Counter
from fractions import Fraction
import argparse
from pathlib import Path

from sources import STUDY, load, require, rows


def group(rows_, k):
    if k in ("return", "return_all"):
        return Counter(str(r["returned"]) for r in rows_ if r["returned"] is not None and
                       (k == "return_all" or r["at_risk"]))
    return Counter(str(r[k]) for r in rows_ if r[k] != "")


def normalized(n):
    return {k:Fraction(v, sum(n.values())) for k, v in n.items()}


def tv(a, b):
    return sum(abs(a.get(k, 0) - b.get(k, 0)) for k in a.keys() | b.keys())/2


def validate(out):
    data = list(load(out / "bill-outcomes.jsonl.gz"))
    require(len(set(r["bill_id"] for r in data)) == len(data) == 29335, "Wrong units")
    freq = {c:[r for r in data if r["congress"] == c] for c in ("116", "117", "118")}
    report = rows(out / "aggregate-errors.csv")
    align = rows(out / "observed-predicted.csv")
    index = {}
    for s in report:
        key = tuple(s[k] for k in ("target", "outcome", "comparator", "weighting"))
        require(key not in index, key)
        c, k, model, weighting = key
        index[key] = s
        target = group(freq[c], k)
        comp = [r for r in align if (r["target"], r["outcome"], r["comparator"], r["weighting"]) == key]
        require(Counter({r["category"]:int(r["count"]) for r in comp}) == target and
                int(s["denominator"]) == sum(target.values()), key)
        if model == "original_simulator" and k not in ("old", "corrected", "access"):
            require(s["status"] == "unreported_target" and not s["error"] and
                    all(not r["estimate"] for r in comp), key)
            continue
        require(s["status"] == "scored", key)
        p = {r["category"]:Fraction(r["estimate"]) for r in comp}
        require(abs(sum(p.values()) - 1) < 1e-11, key)
        if model in ("previous", "pooled"):
            ref = freq[str(int(c)-1)] if model == "previous" else freq["116"]+freq["117"]
            require(tv(p, normalized(group(ref, k))) < 1e-12, key)
        e = tv(normalized(target), p)
        require(abs(e - Fraction(s["error"])) < 1e-12, key)
        require(float(s["one_recode_min"]) <= float(s["error"]) <= float(s["one_recode_max"]), key)
    for name, values in (("old", (0.06876, 0.08454, 0.11047)),
                         ("corrected", (0.07024, 0.08602, 0.11195))):
        for comparator, expected in zip(("previous", "pooled", "original_simulator"), values):
            value = float(index["118", name, comparator, "eligible"]["error"])
            require(round(value, 5) == expected, (name, comparator, value))
    cells = rows(out / "model-cells.csv")
    for c, units in freq.items():
        if c == "116":
            continue
        k = Counter(r["cell"] for r in units)
        f = Counter(r["cell"] for r in units if r["access"])
        a = v = 0
        for cell, size in k.items():
            profile = [r for r in cells if r["target"] == c and r["cell"] == cell]
            require(len(profile) == 3 and {int(x["introduced"]) for x in profile} == {size}, cell)
            p = float(profile[0]["access"])
            a += p*size
            for r in profile:
                share = float(r["conditional_share"])
                v += p*size*share*sum(float(r[j]) for j in ("conditional_immediate", "after_failure", "after_nonfinal"))
        for name, value in (("access", a), ("passed", v)):
            s, = [r for r in align if r["target"] == c and r["outcome"] == name and
                  r["comparator"] == "sequential" and r["category"] == "1"]
            require(abs(float(s["estimate"]) - value/len(units)) < 1e-12, (c, name))
        for r in align:
            if r["target"] != c or r["outcome"] != "first" or r["comparator"] != "sequential":
                continue
            weights = {x["cell"]:float(x["access"])*k[x["cell"]] if r["weighting"] == "predicted_access"
                       else f[x["cell"]] for x in cells if x["target"] == c}
            exposure = sum(weights[x["cell"]]*float(x["conditional_share"]) for x in cells
                           if x["target"] == c and x["first_route"] == r["category"])
            require(abs(float(r["estimate"]) - exposure/sum(weights.values())) < 1e-12, (c, r["category"]))
    print(len(index), "comparisons checked, including unavailable original estimates")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--results", type=Path, default=STUDY / "results")
    validate(p.parse_args().results)

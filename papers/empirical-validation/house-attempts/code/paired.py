"""Independently replay all policy cells from stored potential votes, then pair by whole world."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import gzip
from itertools import combinations, product
from math import ceil
from pathlib import Path
import random
from statistics import fmean, stdev

from sources import dump_csv, require

PROFILES = ("reference", "polarized", "concentrated_harm", "compromise_dilution")
SEEDS = tuple(range(2026122801, 2026122881))
ARMS = tuple(range(8))
COMPARISONS = (("T", 4), ("A", 2), ("R", 1), ("TA", 6), ("TR", 5), ("AR", 3), ("TAR", 7))
METRICS = ("pass", "initial_success", "additional_ballots", "adopted_offer", "policy_shift",
           "movement_in_passed_text", "support_yield", "benefit_yield", "harm_yield")


def outcome(row, i, fixed):
    amendment = bool(i & 2) and int(row["offer_yes"]) > 50
    text = "revised" if amendment else "original"
    yes = int(row[text + "_first"])
    first = yes >= (68 if i & 4 else 51)
    returned = bool(i & 1) and not first
    later = yes if fixed else int(row[text + "_return"])
    passed = first or (returned and later > 50)
    for k, value in (("revised_mask", amendment), ("first_mask", first), ("return_mask", returned),
                     ("same_shocks_pass_mask" if fixed else "pass_mask", passed)):
        require(bool(int(row[k]) & (1 << i)) == value, (row["seed"], row["proposal"], k, i))
    original = float(row["original"])
    final = float(row["alternative"]) if amendment else original
    enacted = passed and amendment
    return (int(passed), int(first), int(returned) + int(bool(i & 2)), int(amendment),
            abs(final - float(row["initial"])) * passed, abs(final - original) * enacted,
            float(row["public_support"]) * passed, float(row["public_benefit"]) * passed,
            float(row["concentrated_harm"]) * passed)


def factorial(arms, mask):
    # Difference of means or differences of differences, averaging free bits.
    total = 0
    for i in ARMS:
        parity = bin(mask & ~i).count("1")
        total += (-1 if parity % 2 else 1) * arms[i]
    return total / (8 >> bin(mask).count("1"))


def simultaneous(pairs):
    central = list(map(fmean, zip(*pairs)))
    rng = random.Random(280117)
    sup = []
    for _ in range(4999):
        sample = rng.choices(pairs, k=len(pairs))
        deviations = [abs(fmean(x) - center) for x, center in zip(zip(*sample), central)]
        sup.append(max(deviations))
    return sorted(sup)[ceil(.95 * len(sup)) - 1]


def read_inputs(path):
    grouped = defaultdict(dict)
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k, n = (r["profile"], int(r["seed"])), int(r["proposal"])
            require(n not in grouped[k], ("duplicate", k, n))
            for field in ("offer_yes", "original_first", "revised_first", "original_return", "revised_return"):
                require(0 <= int(r[field]) <= 101, (k, n, field))
            grouped[k][n] = r
    require(set(grouped) == set(product(PROFILES, SEEDS)), "Profile or seed coverage")
    for k, rows in grouped.items():
        require(set(rows) == set(range(1, 61)), ("Proposal inventory", k))
        require(len({r["initial"] for r in rows.values()}) == 1, ("Initial policy", k))
        medians = [2 * float(r["alternative"]) - float(r["original"]) for r in rows.values()]
        require(max(medians) - min(medians) < 1e-12, ("Inconsistent target", k))
    return grouped


def fmt(x):
    return f"{0 if abs(x) < 0.5e-10 else x:.10f}"


def run(path, dest):
    grouped = read_inputs(path)
    seeds, arms, effects, changes, pairs = [], [], [], [], []
    for profile, fixed in product(PROFILES, (False, True)):
        keys = dict(profile=profile, return_draws="repeated" if fixed else "fresh")
        panels = {i: [] for i in ARMS}
        transitions = defaultdict(list)
        for seed in SEEDS:
            batch = grouped[profile, seed]
            computed = {i: [outcome(r, i, fixed) for r in batch.values()] for i in ARMS}
            for i in ARMS:
                by_metric = tuple(map(fmean, zip(*computed[i])))
                panels[i].append(by_metric)
                seeds.append(dict(**keys, seed=seed, arm=f"{i:03b}", submitted=len(batch),
                                  **{k: fmt(v) for k, v in zip(METRICS, by_metric)}))
            for i, j in combinations(ARMS, 2):
                mask = i ^ j
                name = next(name for name, bits in COMPARISONS if bits == mask)
                gain = loss = changed = 0
                for left, right in zip(computed[i], computed[j]):
                    gain += left[0] < right[0]
                    loss += left[0] > right[0]
                    changed += left[0] and right[0] and left[5] != right[5]
                require(not (mask == 4 and gain) and not (mask == 1 and loss), "Monotonicity")
                if fixed and (i, j) in ((0, 5), (2, 7)):
                    require(gain == loss == 0, "Same text, same voters, same shocks, final majority")
                transitions[name, i, j].append((gain, loss, changed))
        for i, values in panels.items():
            means = list(map(fmean, zip(*values)))
            arms.append(dict(**keys, arm=f"{i:03b}", worlds=len(values), proposals=60*len(values),
                             **{m: fmt(x) for m, x in zip(METRICS, means)}))
        for (name, i, j), counts in transitions.items():
            gains, losses, altered = map(sum, zip(*counts))
            net = [(g - l) / 60 for g, l, _ in counts]
            pairs.append(dict(**keys, switch=name, before=f"{i:03b}", after=f"{j:03b}",
                                proposals=len(counts)*60, newly_passed=gains, newly_defeated=losses,
                                passed_both_text_changed=altered, difference=fmt(fmean(net)),
                                seed_sd=fmt(stdev(net)), seeds_above=sum(v > 0 for v in net),
                                seeds_below=sum(v < 0 for v in net)))
            if len(name) == 1:
                changes.append(pairs[-1])
        diffs = [[factorial([panels[i][s][0] for i in ARMS], mask) for name, mask in COMPARISONS]
                 for s in range(len(SEEDS))]
        band = simultaneous(diffs) if profile == "reference" and not fixed else None
        for (name, mask), values in zip(COMPARISONS, zip(*diffs)):
            estim = fmean(values)
            effects.append(dict(**keys, contrast=name, seeds=len(values), effect=fmt(estim),
                                seed_sd=fmt(stdev(values)), positive=sum(v > 1e-12 for v in values),
                                negative=sum(v < -1e-12 for v in values),
                                simultaneous_low="" if band is None else fmt(estim - band),
                                simultaneous_high="" if band is None else fmt(estim + band)))
    for name, batch in (("worlds", seeds), ("arms", arms), ("effects", effects), ("switches", changes),
                        ("all-pairs", pairs)):
        dump_csv(dest / f"trial-{name}.csv", batch)
    print("Independently replayed", 60 * len(grouped), "proposals, 8 arms and 2 shock specifications")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    run(args.source, args.out)

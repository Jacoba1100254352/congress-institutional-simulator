"""Independent score and accounting checks using only the compact, published data."""
from collections import defaultdict
import argparse
import csv
import gzip
import json
from math import fsum, gamma, isclose, pi, sqrt
from pathlib import Path
import re
from statistics import median

from verify_replication import STUDY, require, rows

NAMES = {"clone-decoy-poison-pill": "SELECTION_AMENDMENT",
         "astroturf-harm-claims": "PUBLIC_INPUT_HARM",
         "flood-camouflage-support-distortion": "FLOOD_CAPTURE_SIGNAL"}
TACTICS = dict(zip(NAMES.values(), ["A1 A2", "A3 A4", "A5 A6 A8"]))
FIELD = ("change", "portfolio", "information", "budget")
COUNT = ("mixed_only", "single_only", "both", "neither", "above_zero", "above_01", "super_01",
         "baseline_to_pass", "baseline_to_fail")
RC = ("reviewed", "initial", "persistent", "resolved", "new", "paired_failures", "changed_passage",
      "initial_in_ready_pools", "pools_ready", "pools_overloaded")
RM = ("initial_loss", "residual_loss", "paired_loss_per_original", "review_cost", "harm_initial",
      "harm_remaining", "harm_base", "harm_paired_change", "net_score_change", "neutral_score_change")
CUTOFF = 4.409896616517731


def close(x, y, tol=1e-11):
    require(isclose(float(x), float(y), abs_tol=tol, rel_tol=0), (x, y))


def tail():
    # Integrate both t(29) tails by Simpson quadrature, independently of the
    # analytic trigonometric recurrence used to locate the critical value.
    n = 20000
    width = (50-CUTOFF)/n
    density = gamma(15)/(sqrt(29*pi)*gamma(14.5))
    return 2*width*density*fsum((1 if j in (0, n) else 2 if j % 2 == 0 else 4) *
                               (1+(CUTOFF+j*width)**2/29)**(-15) for j in range(n+1))/3


def key(r):
    return tuple(r[k] for k in FIELD)


def compressed(path):
    with gzip.open(path, mode="rt", newline="") as f:
        return list(csv.DictReader(f))


def indexed(records, fields):
    indexed = {}
    for r in records:
        k = tuple(r[f] for f in fields)
        require(k not in indexed, ("Duplicate", k))
        indexed[k] = r
    return indexed


def blocks(records, seeds, fields=FIELD):
    grouped = defaultdict(list)
    for r in records:
        grouped[tuple(r[f] for f in fields)].append(r)
        require(int(r.get("n", r.get("cases"))) == 300, "Seed size")
    for k, block in grouped.items():
        require(len(block) == 30 and {int(x["seed"]) for x in block} == seeds, k)
    return grouped


def contrasts(k, r, block):
    require((int(r["seeds"]), int(r["cases"])) == (30, 9000), k)
    for i in block + [r]:
        close(float(i["mixed"])-float(i["max"]), i["excess"])
        close(float(i["mixed"])-sum(float(i["a"+j]) for j in "123"), i["allocated_excess"])
        require(sum(int(i[name]) for name in COUNT[:4]) == int(i.get("cases", i.get("n"))), k)
        require(int(i["above_01"]) <= int(i["above_zero"]), k)
    for n in COUNT:
        require(sum(int(i[n]) for i in block) == int(r[n]), k)
    for n in ("mixed", "max", "f1", "f2", "f3", "harm0", "harmM", "harmS", "work0", "workM", "workS",
              "pass0", "passM", "passS", "raw_mixed", "raw_max", "allocated_excess"):
        close(sum(float(i[n]) for i in block)/30, r[n])
    for n in ("mixed", "excess", "max"):
        require(float(r[n+"_median"]) <= float(r[n+"_p95"]) <= float(r[n+"_worst"]), k)
        for field in ("median", "worst"):
            x = [float(i[n+"_"+field]) for i in block]
            close(min(x), r[n+"_seed_"+field+"_min"])
            close(max(x), r[n+"_seed_"+field+"_max"])
        close(max(x), r[n+"_worst"])
    vals = [float(i["mixed"])-float(i["max"]) for i in block]
    mean = sum(vals)/30
    sd = sqrt(fsum((v-mean)**2 for v in vals)/29)
    close(sd, r["seed_sd"])
    for sign, side in [(-1, "low"), (1, "high")]:
        close(mean + sign*CUTOFF*sd/sqrt(30), r["simultaneous_"+side])
    close(float(r["raw_mixed"])-float(r["raw_max"]), r["unclipped_excess"])
    for n in ("harm", "work"):
        close(float(r[n+"M"])-float(r[n+"0"]), r[n+"_change"])
    full = {a: float(r[f"f{i}"]) for i, a in enumerate(TACTICS[k[1]].split(), 1)}
    close(full[r["best_fixed"]], max(full.values()))
    close(float(r["mixed"])-max(full.values()), r["above_fixed"])
    require(float(r["excess"]) <= float(r["above_fixed"])+1e-13, k)


def trace(path, seeds, summary, label):
    observed = set()
    with gzip.open(path, "rt") as f:
        for line in f:
            x = json.loads(line)
            b = x["budgetValue"]
            k = ("REFERENCE", NAMES[x["portfolioKey"]], x["informationLevel"], str(b))
            require(k not in observed and x["seed"] in seeds and x["panel"] == label, k)
            observed.add(k)
            singles, parts, plan = (x[a] for a in ("sameBudgetSingleControls", "allocatedComponentControls",
                                                   "portfolioAllocation"))
            ids = TACTICS[k[1]].split()
            for cases in (singles, parts):
                require([c["componentAdversaryId"] for c in cases] == ids, k)
            require(sum(plan[i] for i in ids) == plan["total"] == b, k)
            require(all(z["budgetUnits"] == b for z in singles), k)
            require(all(z["budgetUnits"] == plan[z["componentAdversaryId"]] for z in parts), k)
            if x["successFlag"]:
                require(not any(z["adverseFailure"] for z in singles), k)
            require(x["successFlag"] == (int(summary[k]["mixed_only"]) > 0), k)
            metrics = x["interactionMetrics"]
            close(metrics["mixedDegradation"]-max(c["degradation"] for c in singles),
                  x["exactExcess"], 1.1e-6)
            require(x["actorType"] and x["objective"] and x["attackActionList"], k)
    require(observed == {k for k in summary if k[0] == "REFERENCE"}, "Missing trace")


def review(folder, seeds, summary):
    fields = (*FIELD, "arm", "elapsed")
    scores = indexed(rows(folder/"rehearing.csv"), fields)
    groups = blocks(compressed(folder/"review-seeds.csv.gz"), seeds, fields)
    designed = {(*k, arm, t) for k in summary if k[0] in ("REFERENCE", "LOWER_CAPACITY", "HIGHER_CAPACITY")
                for arm in ("SAME", "FRESH", "HALF", "PRIORITY") for t in ("0", "6", "24", "60", "120", "240")}
    require(len(designed) == 720 and scores.keys() == groups.keys() == designed, "Review cells")
    for k, r in scores.items():
        b = groups[k]
        s = summary[k[:4]]
        for f in RC:
            require(sum(int(i[f]) for i in b) == int(r[f]), k)
        for f in RM:
            close(sum(float(i[f]) for i in b)/30, r[f])
        close(r["initial_loss"], s["mixed"])
        close(r["harm_initial"], s["harmM"])
        close(r["harm_base"], s["harm0"])
        require(int(r["initial"]) == int(s["mixed_only"])+int(s["both"]), k)
        require(int(r["pools"]) == 150 and int(r["cases"]) == 9000, k)
        for i in b + [r]:
            require(int(i["resolved"])+int(i["persistent"]) == int(i["initial"]), k)
            require(int(i["resolved"])+int(i["new"]) <= int(i["reviewed"]) <= int(i["cases"]), k)
        require(int(r["failed_at_horizon"]) == int(r["persistent"])+int(r["new"]) and
                int(r["net_failures"]) == int(r["new"])-int(r["resolved"]), k)
        count = int(r["reviewed"])
        if count:
            close(float(r["paired_loss_per_original"])*9000/count, r["paired_loss_reviewed"])
            close(int(r["paired_failures"])/count, r["paired_failure_rate_reviewed"])
        else:
            for f in ("paired_loss_reviewed", "paired_failure_rate_reviewed"):
                require(r[f] == "", k)
            close(r["residual_loss"], r["initial_loss"])
        if k[4] in ("FRESH", "SAME"):
            close(r["paired_loss_per_original"], 0)
        if k[4] == "SAME" and count == 9000:
            close(r["residual_loss"], 0)
        d = [float(i["residual_loss"])-float(i["initial_loss"]) for i in b]
        for name, fn in (("min", min), ("median", median), ("max", max)):
            close(r["delta_seed_"+name], fn(d))


def panel(root, label):
    folder = root/label
    start = {"A": 20261228001, "B": 20261229001}[label]
    seeds = set(range(start, start+30))
    files = indexed(rows(folder/"stream-hashes.csv"), ("seed",))
    require({int(i[0]) for i in files} == seeds, "Hashed streams")
    require(all(re.fullmatch("[0-9a-f]{64}", value) for r in files.values()
                for field, value in r.items() if field.endswith(".gz")), "Hash encoding")
    data = indexed(rows(folder/"panels.csv"), FIELD)
    per = blocks(compressed(folder/"seeds.csv.gz"), seeds)
    require(len(data) == 192 and data.keys() == per.keys(), "Contrasts")
    for k, r in data.items():
        require(r["panel"] == label, k)
        contrasts(k, r, per[k])
        if k[0] == "FIRST_PRIORITY" and k[1] == "FLOOD_CAPTURE_SIGNAL" and k[3] == "4":
            twin = ("REFERENCE", *k[1:])
            for i, j in zip(per[k], per[twin], strict=True):
                require(dict(i, change="REFERENCE") == j, "Control with duplicate allocation")
    series = defaultdict(list)
    for r in rows(folder/"groups.csv"):
        series[key(r)].append(r)
    require(series.keys() == data.keys(), "Group coverage")
    for k, b in series.items():
        require(len({i["group"] for i in b}) == len(b) == 7 and sum(int(i["n"]) for i in b) == 9000, k)
        for a, n in (("baseline_harm", "harm0"), ("mixed_harm", "harmM"), ("full_winner_harm", "harmS"),
                     ("mean_excess", "excess"), ("mixed_loss", "mixed")):
            close(sum(int(i["n"])*float(i[a]) for i in b)/9000, data[k][n])
        require(sum(int(i["mixed_failures"]) for i in b) == int(data[k]["mixed_only"])+int(data[k]["both"]), k)
    steps = indexed(rows(folder/"budget-changes.csv"), FIELD)
    require(set(steps) == {k for k in data if k[3] != "4"}, "Budget coverage")
    for k, r in steps.items():
        p = data[(*k[:3], str(int(k[3])-4))]
        for a, b in (("mixed", "mixed"), ("excess", "excess"), ("harm", "harm_change"), ("cost", "work_change")):
            close(float(data[k][b])-float(p[b]), r[a+"_delta"])
    trace(folder/"reference-traces.jsonl.gz", seeds, data, label)
    review(folder, seeds, data)
    print(label, "192 contrasts, 128 budget steps, 1344 groups, 18 traces, 720 review cells passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--results", type=Path, default=STUDY/"results")
    p.add_argument("--panel", choices=["A", "B"])
    args = p.parse_args()
    close(tail()*384, .05, 1e-10)
    for name in ([args.panel] if args.panel else ("A", "B")):
        panel(args.results, name)

"""Seed-level analysis of paired controls. Conditional Monte Carlo error, no population inference."""
from __future__ import annotations

import argparse
from array import array
from collections import defaultdict
import csv
import gzip
import io
import json
from math import atan, ceil, cos, fsum, pi, sin, sqrt
from pathlib import Path
from statistics import fmean, median, stdev

from run import BUILD, FILES, PANEL, mix
from verify_replication import REPORT, STUDY, digest, require, rows, write

PORTS = ("SELECTION_AMENDMENT", "PUBLIC_INPUT_HARM", "FLOOD_CAPTURE_SIGNAL")
IDS = ("clone-decoy-poison-pill", "astroturf-harm-claims", "flood-camouflage-support-distortion")
TACTICS = (("A1","A2"), ("A3","A4"), ("A5","A6","A8"))
INFO = ("medium","high")
BUDGETS = (4,8,12)
BASE = ("REFERENCE", "FIRST_PRIORITY", "LAST_PRIORITY", "FIRST_COSTLY", "LAST_COSTLY",
        "COORDINATION_COST", "INSTITUTION", "GROUP_EXPOSURE", "UNCONDITIONED")
EXTRA = (("NO_CROSS",), ("NOISY_TARGETING",), ("NOISY_TARGETING","LOWER_CAPACITY","HIGHER_CAPACITY"))
CELLS = tuple((a,p,x,b) for i,p in enumerate(PORTS) for x in INFO for b in BUDGETS for a in BASE+EXTRA[i])
FOLLOW = tuple(k for k in CELLS if k[0] in ("REFERENCE","LOWER_CAPACITY","HIGHER_CAPACITY"))
RESULTS = STUDY/"results"
KEYS = ("change","portfolio","information","budget")
GROUPS = ("urban","rural","regional-minority","future-generations","workers","low-income","small-business")
SINGLES = ("f1","f2","f3","a1","a2","a3")
MOMENTS = ("mixed", "max", *SINGLES, "pass0", "passM", "passS", "work0", "workM", "workS",
           "harm0", "harmM", "harmS", "raw_mixed", "raw_max", "excess", "allocated_excess")
COUNTS = ("mixed_only","single_only","both","neither","above_zero","above_01","super_01",
          "baseline_to_pass","baseline_to_fail")
TYPES = ("mixed","max","excess")
COORDS = [(j,i) for j in range(5) for i in range(60)]


def crit(count=384):
    # For t(29), t=sqrt(29)*tan(theta) gives a density proportional to cos(theta)^28.
    def integral(a):
        v = a
        for k in range(2, 29, 2):
            v = (sin(a)*cos(a)**(k-1) + (k-1)*v)/k
        return v
    lo, hi = 0., 20.
    for _ in range(60):
        t = (hi+lo)/2
        if integral(atan(t/sqrt(29)))/integral(pi/2) < 1-.05/count:
            lo = t
        else:
            hi = t
    return (hi+lo)/2


def quantile(items):
    x = sorted(items)
    return median(x), x[ceil(.95*len(x))-1], x[-1]


def record_key(key):
    return dict(zip(KEYS,key,strict=True))


def identity(r):
    return (r["change"],r["portfolio"],r["information"],int(r["budget"]))


def start(seed, key, run, index, fresh=False):
    _,p,x,b = key
    return mix(seed, run, 9709 + 1009*PORTS.index(p) + b*31 + (INFO.index(x)+1)*101 + index +
               (100000 if fresh else 0))


def compressed(path, records, encode):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as z:
        with io.TextIOWrapper(z, encoding="utf-8", newline="") as f:
            if encode == "csv":
                w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(records)
            else:
                for x in records:
                    f.write(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")


def valid_dir(seed, panel):
    d = BUILD/str(seed)
    meta = json.loads((d/"receipt.json").read_text())
    require(meta["panel"]==panel and meta["seed"]==seed, "Panel receipt")
    require(meta["files"] == {f:digest(d/f) for f in FILES}, "Data receipt")
    return d, meta


def by_seed(d, seed, expect):
    # Keep at most one seed in memory. Use full Java precision throughout.
    records = defaultdict(list)
    with gzip.open(d/"cases.tsv.gz","rt") as f:
        it = csv.DictReader(f, delimiter="\t")
        names = it.fieldnames
        for raw in it:
            key = identity(raw)
            j,i = int(raw["run"]),int(raw["index"])
            require(int(raw["world"])==mix(seed,j,8909+211*PORTS.index(key[1])) and
                    int(raw["stream"])==start(seed,key,j,i), "Seed mismatch")
            require(raw["group"] in GROUPS, ("Unrecognized group",raw["group"]))
            row = {n:float(raw[n]) for n in names[9:]}
            row.update(run=j,index=i,group=raw["group"])
            records[key].append(row)
    require(set(records)==set(expect), ("Study design", set(records)^set(expect)))
    return records


def seed_metrics(k, block, pooled, groups):
    require([(r["run"],r["index"]) for r in block]==COORDS, "World order")
    n = len(block)
    for r in block:
        r["excess"] = r["mixed"] - r["max"]
        r["allocated_excess"] = r["mixed"] - fsum(r[a] for a in SINGLES[3:])
        r["raw_mixed"] = r["scoreM"]-r["score0"]
        r["raw_max"] = r["scoreS"]-r["score0"]
        require(r["max"] == max(r[q] for q in SINGLES[:3]) == max(0, r["raw_max"])
                and r["mixed"] == max(0, r["raw_mixed"]), "Paired loss")
        require(bool(r["unique"]) == (r["failM"] and not r["failS"])
                and bool(r["excess01"]) == (r["excess"]>.010), "Success alias")
        if r["failM"]:
            require(r["mixed"]>.020 and (k[1]==PORTS[0] or r["pass0"]!=r["passM"]), "Failure boundary")
        if r["failS"]:
            require(r["max"]>.020, "Single failure boundary")
        stats = groups[k,r["group"]]
        for z,v in enumerate((1,r["harm0"],r["harmM"],r["harmS"],r["mixed"],r["excess"],r["failM"])):
            stats[z] += v
    m = sum(int(x["failM"]) for x in block)
    s = sum(int(x["failS"]) for x in block)
    a = sum(int(x["unique"]) for x in block)
    item = dict(**record_key(k), n=n, mixed_only=a, single_only=s-(m-a), both=m-a, neither=n-a-s,
                above_zero=sum(x["excess"]>0 for x in block), above_01=sum(x["excess"]>.01 for x in block),
                super_01=sum(x["allocated_excess"]>.01 for x in block),
                baseline_to_pass=sum(x["passM"]>x["pass0"] for x in block),
                baseline_to_fail=sum(x["passM"]<x["pass0"] for x in block))
    for field in MOMENTS:
        item[field] = fmean(x[field] for x in block)
    for field in TYPES:
        values = [x[field] for x in block]
        pooled[k,field].extend(values)
        item[field+"_median"],item[field+"_p95"],item[field+"_worst"] = quantile(values)
    return item


def panel_metrics(name, k, items, pooled):
    require(len(items)==30 and all(i["n"]==300 for i in items), "Seed denominator")
    item = dict(panel=name, **record_key(k), seeds=len(items), cases=len(items)*300)
    vals = [i["excess"] for i in items]
    half = crit()*stdev(vals)/sqrt(30)
    avg = fmean(vals)
    item.update(excess=avg, seed_sd=stdev(vals), seed_min=min(vals), seed_max=max(vals),
                simultaneous_low=avg-half, simultaneous_high=avg+half, positive_seeds=sum(x>0 for x in vals))
    for field in COUNTS:
        item[field] = sum(i[field] for i in items)
    for field in MOMENTS:
        item[field] = fmean(i[field] for i in items)
    actions = TACTICS[PORTS.index(k[1])]
    fixed = max(range(len(actions)), key=lambda j:item[f"f{j+1}"])
    item.update(best_fixed=actions[fixed], above_fixed=item["mixed"]-item[f"f{fixed+1}"],
                unclipped_excess=item["raw_mixed"]-item["raw_max"],
                work_change=item["workM"]-item["work0"], harm_change=item["harmM"]-item["harm0"])
    for f in TYPES:
        x = pooled[k,f]
        require(len(x)==item["cases"], "Quantile denominator")
        item[f+"_median"],item[f+"_p95"],item[f+"_worst"] = quantile(x)
        for q in ("median","worst"):
            item[f+"_seed_"+q+"_min"] = min(i[f+"_"+q] for i in items)
            item[f+"_seed_"+q+"_max"] = max(i[f+"_"+q] for i in items)
    return item


def original():
    path = BUILD / "original"
    keys = [k for k in CELLS if k[0]=="REFERENCE"]
    base = by_seed(path, 20260428, keys)
    for r in rows(REPORT/"adversarial-stress-a9-summary.csv"):
        k = ("REFERENCE",PORTS[IDS.index(r["portfolioKey"])],r["informationLevel"],int(r["budgetValue"]))
        u = seed_metrics(k,base[k],defaultdict(list),defaultdict(lambda:[0.]*7))
        require(u["mixed_only"]==int(r["attackSuccessCount"]) and
                u["mixed_only"]+u["both"]==int(r["mixedFailureCount"]) and
                u["above_01"]==int(r["mixedDominatesStrongestSingleCount"]) and
                u["super_01"]==int(r["superadditiveCount"]) and
                abs(u["excess"]-float(r["meanInteractionDegradation"]))<5.1e-7, "Original reference comparison")


def budget_changes(summary):
    results = []
    for k,r in summary.items():
        if k[-1]==4:
            continue
        prev = summary[(*k[:-1], k[-1]-4)]
        results.append(dict(panel=r["panel"],**record_key(k),from_budget=k[-1]-4,
                            mixed_delta=r["mixed"]-prev["mixed"],excess_delta=r["excess"]-prev["excess"],
                            failure_count_delta=r["mixed_only"]+r["both"]-prev["mixed_only"]-prev["both"],
                            harm_delta=r["harm_change"]-prev["harm_change"],
                            cost_delta=r["work_change"]-prev["work_change"]))
    return results


def run(out, label):
    from review import hear, summarize_replay
    original()
    require(len(CELLS)==192 and len(FOLLOW)==30 and abs(crit(1)-2.045229642)<1e-8, "Family size or quantile")
    seed_rows, panel_rows, budget, by_group, traces, recovery, replay_seeds, files = ([] for _ in range(8))
    panel, seeds = label, PANEL[label]
    receipts = set()
    pooled = defaultdict(lambda:array("d"))
    groups = defaultdict(lambda:[0.]*7)
    metrics = defaultdict(list)
    examples = {}
    follow = defaultdict(list)
    for seed in seeds:
        d, receipt = valid_dir(seed,panel)
        receipts.add(receipt["input"])
        require(len(receipts)==1, "Runner changed inside panel")
        files.append(dict(panel=panel,seed=seed,**receipt["files"]))
        blocks = by_seed(d, seed, CELLS)
        for k in CELLS:
            record = seed_metrics(k,blocks[k],pooled,groups)
            metrics[k].append(record)
            seed_rows.append(dict(panel=panel,seed=seed,**record))
            if k[0]=="REFERENCE":
                for i,r in enumerate(blocks[k]):
                    for alt in EXTRA[PORTS.index(k[1])]+BASE[1:]:
                        if alt in ("INSTITUTION","GROUP_EXPOSURE","UNCONDITIONED",
                                   "LOWER_CAPACITY","HIGHER_CAPACITY"):
                            continue
                        a = blocks[(alt,*k[1:])][i]
                        require((r["score0"],r["pass0"],r["harm0"])==(a["score0"],a["pass0"],a["harm0"]),
                                "Treatment changed paired neutral outcome")
        with gzip.open(d/"examples.jsonl.gz","rt") as f:
            selected = 0
            for line in f:
                x = json.loads(line)
                k = ("REFERENCE", PORTS[IDS.index(x["portfolioKey"])], x["informationLevel"], x["budgetValue"])
                t = (x["runIndex"],x["billIndex"])
                r = blocks[k][t[0]*60+t[1]]
                require(bool(r["unique"])==x["successFlag"] and
                        abs(r["excess"]-x["interactionMetrics"]["interactionDegradation"])<5.1e-7,
                        "Trace mismatch")
                rank = (r["unique"],r["excess"])
                if k not in examples or rank > examples[k][0]:
                    examples[k] = (rank,dict(panel=panel,exactExcess=r["excess"],**x))
                selected += 1
            require(selected==90, "Run-level examples")
        for k,values in hear(d,seed,blocks).items():
            follow[k].append(values)
            replay_seeds.append(dict(panel=panel,seed=seed,**values))
        print("Checked",seed,flush=True)
    summary = {k:panel_metrics(panel,k,metrics[k],pooled) for k in CELLS}
    panel_rows.extend(summary.values())
    require(len(examples)==18, "Illustration panel coverage")
    for k,(rank,example) in examples.items():
        s = summary[k]
        require(bool(rank[0])==(s["mixed_only"]>0), "Illustration selection")
        if not rank[0]:
            require(rank[1]==s["excess_worst"], "Worst fallback")
        traces.append(example)
    budget.extend(budget_changes(summary))
    for (k,group), (n,h0,hM,hS,loss,excess,fail) in sorted(groups.items()):
        by_group.append(dict(panel=panel,**record_key(k),group=group,n=int(n),baseline_harm=h0/n,
                             mixed_harm=hM/n,full_winner_harm=hS/n,mixed_loss=loss/n,
                             mean_excess=excess/n,mixed_failures=int(fail)))
    recovery.extend(summarize_replay(panel, follow))
    write(out/"panels.csv",panel_rows)
    write(out/"budget-changes.csv",budget)
    write(out/"groups.csv",by_group)
    write(out/"rehearing.csv",recovery)
    compressed(out/"reference-traces.jsonl.gz",traces,"json")
    compressed(out/"seeds.csv.gz",seed_rows,"csv")
    compressed(out/"review-seeds.csv.gz",replay_seeds,"csv")
    write(out/"stream-hashes.csv",files)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=RESULTS)
    p.add_argument("--panel",choices=tuple(PANEL),help="Rebuild just one complete panel")
    args = p.parse_args()
    for letter in ([args.panel] if args.panel else PANEL):
        run(args.out/letter,letter)

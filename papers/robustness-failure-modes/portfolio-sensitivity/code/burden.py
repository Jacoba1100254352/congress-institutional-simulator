"""Work-price and parity sensitivity. All outcomes here are secondary."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import gzip
from math import fsum
from pathlib import Path
from statistics import fmean, stdev

from aggregate import (COORDS, KEYS, PANEL, PORTS, RESULTS, compressed, identity, record_key, rows,
                       require, write)
from run_burden import BUILD

PRICES = (0., .02, .10, .25)


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def price(values, n, w):
    def delta(i):
        return (values[i]-values[0]) + w*(values[i+1]-values[1])
    joint = delta(2)
    best = max(delta(4+2*j) for j in range(n))
    component = fsum(max(0., delta(10+2*j)) for j in range(n))
    return (max(0.,joint), max(0.,best), max(0.,joint)-max(0.,best),
            max(0.,joint)-component, joint-best)


def cases(label, seed, saved, split):
    data = defaultdict(dict)
    with gzip.open(BUILD / f"{seed}.tsv.gz","rt",encoding="utf-8") as f:
        for r in csv.DictReader(f,delimiter="\t"):
            k = identity(r)
            arm = k, int(r["cue"])
            coord = int(r["run"]), int(r["index"])
            require(coord not in data[arm], "Duplicate bill")
            inputs = tuple(float(x) for x in list(r.values())[10:])
            risk, p0, pm = [int(r[x]) for x in ("risk","pass0","passM")]
            data[arm][coord] = inputs, risk, p0, pm
    require(len(data) == 36 and sum(cue for k,cue in data) == 24, "Missing diagnostic")
    for (k,cue),cell in sorted(data.items()):
        require(list(cell) == COORDS, "Missing or permuted cases")
        if not cue:
            require(k[1] == PORTS[1], k)
            if k[0] == "REFERENCE":
                require(cell == data[k,1], "Redundant cue changed reference decisions")
        n = 3 if k[1] == PORTS[2] else 2
        extra = dict(panel=label,seed=seed,**record_key(k),cue=cue)
        for w in PRICES:
            result = []
            for (run,index),(inputs,risk,p0,pm) in cell.items():
                values = price(inputs,n,w)
                result.append(values)
                if not w and k[1] == PORTS[1]:
                    odd = index % 2
                    old = data[k,1][run,index]
                    require(old[1:3] == (risk,p0), "Changed baseline with cue")
                    if risk or not odd:
                        require(old == (inputs,risk,p0,pm), "Unexpected non-target change")
                    if odd and k[0] == "REFERENCE":
                        require(risk, "Prepared odd case without high risk")
                    group = split[k,cue,odd,risk]
                    for i,val in enumerate((1,p0,pm,pm>p0,pm<p0,pm!=old[-1],*values)):
                        group[i] += val
            means = list(map(fmean,zip(*result)))
            if cue and not w:
                r = saved[seed,k]
                expected = [float(r[q]) for q in ("mixed","max","excess","allocated_excess")]
                expected.append(float(r["raw_mixed"])-float(r["raw_max"]))
                require(all(abs(x-y) < 2e-14 for x,y in zip(means,expected,strict=True)), (k,means,expected))
            yield dict(**extra,price=w,mixed=means[0],maximum=means[1],excess=means[2],
                       above_allocated=means[3],signed=means[4])


def summarize(label, out, source=RESULTS):
    split = defaultdict(lambda:[0]*11)
    saved = {(int(x["seed"]),identity(x)):x for x in read(source/label/"seeds.csv.gz")}
    costs = []
    grouped = defaultdict(list)
    for seed in PANEL[label]:
        for r in cases(label,seed,saved,split):
            costs.append(r)
            grouped[identity(r),r["cue"],r["price"]].append(r)
    shares, summary = [], []
    for (k,cue,odd,risk),v in sorted(split.items()):
        shares.append(dict(panel=label,**record_key(k),cue=cue,odd=odd,risk=risk,cases=v[0],
                           baseline_pass=v[1],mixed_pass=v[2],new_pass=v[3],lost_pass=v[4],
                           passage_differs_from_original_cue=v[5],
                           mixed=v[6]/v[0],maximum=v[7]/v[0],excess=v[8]/v[0],
                           above_allocated=v[9]/v[0],signed=v[10]/v[0]))
    require(sum(r["cases"] for r in shares) == 24*9000, "Risk stratum denominator")
    for (k,cue,w),block in sorted(grouped.items()):
        require(len(block)==30, "Seed denominator")
        entry = dict(panel=label,**record_key(k),cue=cue,price=w,cases=len(block)*300)
        for field in ("mixed","maximum","excess","above_allocated","signed"):
            entry[field] = fmean(r[field] for r in block)
        vals = [r["excess"] for r in block]
        summary.append(dict(**entry,seed_sd=stdev(vals),seed_min=min(vals),seed_max=max(vals),
                            positive_seeds=sum(x>0 for x in vals)))
    review = []
    for r in rows(source/label/"rehearing.csv"):
        d = float(r["residual_loss"]) - float(r["initial_loss"])
        work = float(r["review_cost"])
        require(work >= 0 and (int(r["reviewed"]) or not (work or abs(d)>1e-14)), "Sunk work")
        review.append(dict(panel=label,**record_key(identity(r)),arm=r["arm"],elapsed=r["elapsed"],
                           cases=r["cases"],reviewed=r["reviewed"],review_cost=work,
                           **{f"delta_{w:.2f}":d+w*work for w in PRICES}))
    require(len(review)==720 and len(costs)==4320 and len(summary)==144, "Price grid")
    write(out/"burden.csv",summary)
    write(out/"targeting.csv",shares)
    write(out/"review-cost.csv",review)
    compressed(out/"burden-seeds.csv.gz",costs,"csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=RESULTS)
    p.add_argument("--out",type=Path,default=RESULTS)
    p.add_argument("--panel",choices=("A","B"))
    args = p.parse_args()
    for name in args.panel or "AB":
        summarize(name,args.out/name,args.source)
        print("Burden and targeting checks passed for panel",name,flush=True)

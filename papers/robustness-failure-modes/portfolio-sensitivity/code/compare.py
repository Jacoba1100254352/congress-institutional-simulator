"""Combine the two panels without pooling their uncertainty or denominators."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean, stdev

from aggregate import CELLS, PANEL, PORTS, RESULTS, identity, record_key, require, rows, write
from check_panels import close, compressed


def prices(folder, primary):
    # Cross-check derived means on every budget and common control set.
    cells = defaultdict(list)
    for r in compressed(folder/"burden-seeds.csv.gz"):
        cells[identity(r),int(r["cue"]),float(r["price"])].append(r)
    costs = {(identity(r),int(r["cue"]),float(r["price"])):r for r in rows(folder/"burden.csv")}
    require(len(cells) == len(costs) == 144 and cells.keys()==costs.keys(), "Prices")
    strata = defaultdict(list)
    for r in rows(folder/"targeting.csv"):
        strata[identity(r),int(r["cue"])].append(r)
    require(len(strata)==24, "Targeting panels")
    for (k,cue,w),item in costs.items():
        val = cells[k,cue,w]
        require(sorted(int(r["seed"]) for r in val)==PANEL[item["panel"]], "Incomplete price panel")
        for q in ("mixed","maximum","excess","above_allocated","signed"):
            close(item[q],fmean(float(r[q]) for r in val))
        close(item["seed_sd"],stdev(float(r["excess"]) for r in val))
        close(float(item["mixed"])-float(item["maximum"]),item["excess"])
        if k[0]=="REFERENCE" and not cue:
            require(dict(item,cue="1")==costs[k,1,w], "Redundant cue effect")
        if not w and cue:
            for a,b in [("excess","excess"),("signed","unclipped_excess"),("above_allocated","allocated_excess")]:
                close(item[a],primary[k][b])
        if not w and k[1]==PORTS[1]:
            s = strata[k,cue]
            require(sum(int(r["cases"]) for r in s)==9000,"Targeting N")
            for q in ("mixed","maximum","excess","above_allocated","signed"):
                close(sum(float(r[q])*int(r["cases"]) for r in s)/9000,item[q])
            for r in s:
                require(int(r["mixed_pass"])-int(r["baseline_pass"])==int(r["new_pass"])-int(r["lost_pass"]),
                        "Targeting passage")
    get = lambda r:(identity(r),r["arm"],r["elapsed"])
    hearing = {get(r):r for r in rows(folder/"rehearing.csv")}
    work = {get(r):r for r in rows(folder/"review-cost.csv")}
    require(work.keys()==hearing.keys() and len(work)==720, "Hearing coverage")
    for k,r in work.items():
        h = hearing[k]
        close(h["review_cost"],r["review_cost"])
        for w in (0,.02,.1,.25):
            close(float(h["residual_loss"])+w*float(h["review_cost"])-float(h["initial_loss"]),r[f"delta_{w:.2f}"])


def comparison(source,out):
    panel = {}
    for label in PANEL:
        folder = source/label
        primary = {identity(r):r for r in rows(folder/"panels.csv")}
        require(set(primary)==set(CELLS), "Grid")
        prices(folder,primary)
        panel[label] = primary
    pairs = []
    for k in CELLS:
        a = record_key(k)
        for label in PANEL:
            r = panel[label][k]
            lo,hi = float(r["simultaneous_low"]),float(r["simultaneous_high"])
            a.update({label+"_"+f:r[f] for f in ("cases","mixed_only","single_only","both","neither",
                       "excess","simultaneous_low","simultaneous_high","above_fixed","allocated_excess",
                       "unclipped_excess","work_change","harm_change")})
            a[label+"_direction"] = "above" if lo>0 else ("below" if hi<0 else "uncertain")
        a["agreement"] = a["A_direction"] if a["A_direction"]==a["B_direction"] else "different"
        pairs.append(a)
    write(out/"comparison.csv",pairs)
    print("Simultaneous intervals across both panels",dict(Counter(i["agreement"] for i in pairs)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=RESULTS)
    p.add_argument("--out",type=Path,default=RESULTS)
    a=p.parse_args()
    comparison(a.source,a.out)

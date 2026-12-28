"""Read the Senate's four historical lists, match measure IDs, and rescore without the estimator."""
from __future__ import annotations

import argparse
from collections import Counter
from csv import DictReader, DictWriter
from hashlib import sha256
from math import fsum, isclose, log, log1p
from pathlib import Path
import re
from statistics import fmean

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[2]/"data/validation/raw"
PRESIDENTS = {"BushGW":12, "ObamaBH":12, "TrumpDJ":10, "BidenJR":13}
KINDS = {"house-bill":"hr", "senate-bill":"s", "house-joint-resolution":"hjres", "senate-joint-resolution":"sjres"}


def need(test, msg):
    if not test:
        raise ValueError(msg)


def rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(DictReader(f))


def write(path, records):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def senate_check(folder):
    records = []
    for name, n in PRESIDENTS.items():
        url = f"https://www.senate.gov/legislative/vetoes/{name}.htm"
        data = (folder/(name+".htm")).read_bytes()
        ids = re.findall(r'congress.gov/bill/(\d+)th-congress/([a-z-]+)/(\d+)"[^>]*>([^<]*)<',
                         data.decode())
        need(len(ids) == n, f"Review the historical entries at {url}")
        for c, kind, num, label in ids:
            need(KINDS[kind]+num == label.strip().lower().replace(".",""), label)
            records.append(dict(measure=f"{c}-{KINDS[kind]}-{num}", printed=label.strip(),
                                url=url, file_sha256=sha256(data).hexdigest()))
    target = HERE/"senate.csv"
    if target.exists():
        # The surrounding Senate page may change. Preserve the original file hashes.
        keep = lambda data: sorted((r["measure"], r["printed"], r["url"]) for r in data)
        need(keep(records) == keep(rows(target)), "Senate entries changed")
        print("Senate links and labels match. Original page bytes match:", records == rows(target))
    else:
        write(target, records)


def verify(out):
    senate = rows(HERE/"senate.csv")
    raw = rows(RAW/"govinfo_executive_action_panel.csv") + rows(RAW/"govinfo_joint_resolution_panel.csv")
    need(len(senate) == 47 and len(raw) == 4208 and
         Counter(r["measure"] for r in senate) == Counter(r["bill_id"] for r in raw if int(r["vetoed"])),
         "Senate and study disagree")
    fc = rows(out/"forecasts.csv")
    need(len(fc) == len({r["measure"] for r in fc}) == 2753, "Expanding window coverage")
    labels = {r["bill_id"]:(r["congress"],r["vetoed"]) for r in raw if int(r["congress"])>=111}
    need(labels == {r["measure"]:(r["congress"],r["vetoed"]) for r in fc}, "Mismatched outcomes")
    for r in fc:
        need((r["group"] == "joint_resolution") == ("jres-" in r["measure"]), "Unexpected class")
    grid, scored = {}, rows(out/"scores.csv")
    need(len(scored) == 8*(6+8+8), "Model inventory")
    for r in scored:
        m, g, c = r["model"], r["group"], r["congress"]
        sample = [x for x in fc if x["congress"] == c and g in ("all",x["group"])]
        y = [int(x["vetoed"]) for x in sample]
        need((len(y), sum(y)) == (int(r["n"]), int(r["events"])), (m,g,c))
        if r["status"] != "observed":
            need(m.startswith("refit_") and g=="joint_resolution" and c=="111"
                 and not r["log_loss"] and all(not x[m] for x in sample), "Spurious model omission")
            continue
        p = [float(x[m]) for x in sample]
        if m in ("class_half","class_one","M0"):
            prior = {"class_half":.5,"class_one":1,"M0":0}[m]
            for k in {x["group"] for x in sample}:
                train = [int(x["vetoed"]) for x in raw if int(x["congress"])<int(c)
                         and (m=="M0" or ("jres-" in x["bill_id"]) == (k=="joint_resolution"))]
                rate = (sum(train)+prior)/(len(train)+2*prior)
                need(all(p0==rate for x,p0 in zip(sample,p) if x["group"]==k), "Historical rate")
        lp = [min(1-1e-12,max(q,1e-12)) for q in p]
        metrics = dict(log_loss=fmean(-log(q) if a else -log1p(-q) for a,q in zip(y,lp)),
                       brier=fmean((a-q)**2 for a,q in zip(y,p)),
                       calibration=fmean(p)-fmean(y))
        for k,v in metrics.items():
            need(isclose(v,float(r[k]),abs_tol=1e-14), (g,c,m,k))
        grid[g,m,int(c)] = metrics
    for r in rows(out/"sums.csv"):
        c, g = int(r["congress"]), r["group"]
        for model_a, model_b in (("M0","class"),("class","M2"),("M0","M2"),("M1","M2")):
            val = lambda m: grid[g, "class_half" if m=="class" else m, c]["log_loss"]
            need(isclose((val(model_a)-val(model_b))*int(r["n"]),float(r[model_a+"_minus_"+model_b]),
                         abs_tol=1e-12), (c,g))
    results = []
    for r in rows(out/"contrasts.csv"):
        g, m, b = r["group"], r["model"], r["comparison"]
        cs = [int(i) for i in r["periods"].split("|")]
        for outcome in ("log_loss","brier","calibration"):
            first = [grid[g,m,c][outcome] for c in cs]
            second = [grid[g,b,c][outcome] for c in cs]
            differences = [a-z for a,z in zip(first,second)]
            leave = [fmean(differences[:i]+differences[i+1:]) for i in range(len(cs))]
            if outcome == "log_loss":
                for v,k in zip((fmean(differences),min(leave),max(leave)),
                               ("equal_congress","drop_period_min","drop_period_max")):
                    need(isclose(v,float(r[k]),abs_tol=1e-14), (g,m,b,k))
            results.append(dict(group=g, window=r["window"], model=m, comparison=b, metric=outcome,
                                scored=len(cs), model_mean=fmean(first), comparator_mean=fmean(second),
                                difference=fmean(differences), drop_min=min(leave), drop_max=max(leave)))
    write(out/"mean-metrics.csv", results)
    print("All 47 veto IDs matched. Independent score checks passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=Path, help="Optional directory with four historical Senate HTML files")
    parser.add_argument("--out", type=Path, default=HERE/"results")
    args = parser.parse_args()
    if args.pages:
        senate_check(args.pages)
    verify(args.out)

"""Retrospective expansion of the frozen veto exercise. Run from the repository root."""
from __future__ import annotations

import argparse
from collections import Counter
from math import fsum, log, log1p, isclose
from pathlib import Path
from statistics import fmean
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts/validation"))
import write_presidential_choice_study as v

INPUTS = {
    v.BILL_PANEL: "d9241abd003919841e97464d6d1e5d79a85820517d72215adbdcdd7f17dd3c54",
    v.JOINT_PANEL: "d834c32834e2bf78e9ff36ab8b3c39016fd08013297a81980ff35c50c4038d57",
    v.FINAL_VOTE_PANEL: "539c497f8a6f0349fe284048228d652cb43cd9da42bec77da15ba72e63ed149c",
    v.SCRIPT_PATH: "3e254e0e024785da434521648218a754e7f403aa4fe9f5107a2e47449b5557f7",
    v.PREDICTIONS_OUTPUT: "51375ff3fc744997d88131d623e69dea5ea02257b8309cc9222686bb5ed2e3d7",
    v.SPECIFICATION: "b251e967787c01c8f48385d064d7a82a9e792aba48b1b6d946ba6931772d6256",
}
CLASSES = ("bill", "joint_resolution")
MODELS = ("M0", "class_half", "class_one", "M1", "M2", "refit_M1", "refit_M2", "SIM")


def source():
    for path, pin in INPUTS.items():
        v.require(v.sha256_file(ROOT/path) == pin, f"Source changed: {path}")
    bills, resolutions, votes = (v.read_csv(ROOT/p) for p in (v.BILL_PANEL, v.JOINT_PANEL, v.FINAL_VOTE_PANEL))
    data = v.assemble_study_rows(bills + resolutions, votes)
    v.validate_frozen_population(data, bills, resolutions, votes)
    return data


def subset(data, group):
    return [r for r in data if group == "all" or r.measure_class == group]


def fit(train, test, kind):
    outcomes = [r.vetoed for r in train]
    if len(set(outcomes)) < 2:
        return {}
    design = v.standardize_design(train, test, v.MODEL_FEATURES[kind])
    result = v.fit_penalized_logistic(design.train_matrix, outcomes, v.L2_PENALTY)
    p = v.predict_probabilities(design.test_matrix, result.coefficients)
    return {r.bill_id: x for r, x in zip(test, p, strict=True)}


def rate(train, a):
    return (sum(r.vetoed for r in train) + a) / (len(train) + 2*a)


def probabilities(train, test):
    v.require(max(r.congress for r in train) < min(r.congress for r in test), "Training overlap")
    v.require(len(set(r.congress for r in test)) == 1, "Test window")
    p = {"M0": dict.fromkeys((r.bill_id for r in test), rate(train, 0)),
         "SIM": dict.fromkeys((r.bill_id for r in test), v.SIMULATOR_RATE),
         "class_half": {}, "class_one": {}, "refit_M1": {}, "refit_M2": {}}
    for m in ("M1", "M2"):
        p[m] = fit(train, test, m)
    for group in CLASSES:
        pre, post = subset(train, group), subset(test, group)
        for a, m in ((.5, "class_half"), (1, "class_one")):
            p[m].update(dict.fromkeys((r.bill_id for r in post), rate(pre, a)))
        for m in ("M1", "M2"):
            p["refit_"+m].update(fit(pre, post, m))
    return p


def score(r, probability):
    q = min(1-v.PROBABILITY_CLIP, max(v.PROBABILITY_CLIP, probability))
    return -log(q) if r.vetoed else -log1p(-q)


def loss(data, probabilities):
    return [score(r, probabilities[r.bill_id]) for r in data]


def diagnostics(train, test, c, p, group):
    cohort = subset(test, group)
    y = [r.vetoed for r in cohort]
    base = loss(cohort, p["class_half"])
    for m in MODELS:
        if group == "all" and m.startswith("refit_"):
            continue
        pre = subset(train, group) if m.startswith(("refit_", "class_")) else train
        rec = dict(congress=c, group=group, model=m, training_n=len(pre),
                   training_vetoes=sum(r.vetoed for r in pre), n=len(y), events=sum(y))
        if not all(r.bill_id in p[m] for r in cohort):
            v.require(m.startswith("refit_") and len({r.vetoed for r in pre}) == 1,
                      "Unexpected missing forecasts")
            yield dict(rec, status="one_training_outcome")
            continue
        probs = [p[m][r.bill_id] for r in cohort]
        metrics = v.evaluate_probabilities(y, probs)
        losses = loss(cohort, p[m])
        v.require(isclose(metrics["log_loss"], fmean(losses), abs_tol=1e-14), "Loss identity")
        deltas = [x-b for x, b in zip(losses, base, strict=True)]
        summed = fsum(deltas)
        yield dict(rec, status="observed", **metrics,
                   veto_loss=fsum(x for x, outcome in zip(losses, y) if outcome),
                   nonveto_loss=fsum(x for x, outcome in zip(losses, y) if not outcome),
                   delta_vs_class_half=fmean(deltas),
                   drop_one_min=(summed-max(deltas))/(len(y)-1),
                   drop_one_max=(summed-min(deltas))/(len(y)-1))


def contrasts(scores):
    grid = {(r["congress"], r["group"], r["model"]):r for r in scores}
    windows = {"all": list(range(111, 119)), "other": [111, 112, 113, 114, 115, 117]}
    for group in ("all", *CLASSES):
        for label, periods in windows.items():
            for m, baseline in (("M2", "M0"), ("M2", "class_half"), ("M2", "M1"),
                                ("refit_M2", "class_half"), ("refit_M2", "class_one"),
                                ("refit_M2", "refit_M1"), ("refit_M2", "M2")):
                if group == "all" and m.startswith("refit_"):
                    continue
                usable = [c for c in periods if grid[c,group,m]["status"] == "observed"]
                selected = [grid[c,group,m] for c in usable]
                ns = [r["n"] for r in selected]
                d = [r["log_loss"]-grid[c,group,baseline]["log_loss"] for r, c in zip(selected, usable)]
                yield dict(group=group, window=label, model=m, comparison=baseline,
                           periods="|".join(map(str, usable)), measures=sum(ns),
                           events=sum(r["events"] for r in selected),
                           equal_congress=fmean(d), equal_measure=fsum(x*n for x,n in zip(d,ns))/sum(ns),
                           improved=sum(x<0 for x in d), scored=len(d),
                           drop_period_min=(fsum(d)-max(d))/(len(d)-1),
                           drop_period_max=(fsum(d)-min(d))/(len(d)-1))


def run(out):
    data = source()
    historical = {r["billId"]:r for r in v.read_csv(ROOT/v.PREDICTIONS_OUTPUT)}
    forecasts, scores, decomposition = [], [], []
    counts = Counter()
    for c in range(111,119):
        train = [r for r in data if r.congress<c]
        test = [r for r in data if r.congress==c]
        p = probabilities(train, test)
        for r in test:
            result = {m:p[m].get(r.bill_id) for m in MODELS}
            forecasts.append(dict(congress=c, measure=r.bill_id, group=r.measure_class,
                                  vetoed=r.vetoed, **result))
            if c in (116,118):
                stored = historical[r.bill_id]
                for m in ("M0", "M1", "M2", "SIM"):
                    column = (m.lower() if m != "SIM" else "simulatorConstant")+"Probability"
                    v.require(v.format_float(result[m]) == stored[column], "Original prediction changed")
                counts[c] += 1
        for group in ("all", *CLASSES):
            scores.extend(diagnostics(train, test, c, p, group))
            rows = subset(test, group)
            sums = {key:fsum(loss(rows, p[key])) for key in ("M0","class_half","M1","M2")}
            decomposition.append(dict(congress=c, group=group, n=len(rows), events=sum(r.vetoed for r in rows),
                                      M0_minus_class=sums["M0"]-sums["class_half"],
                                      class_minus_M2=sums["class_half"]-sums["M2"],
                                      M1_minus_M2=sums["M1"]-sums["M2"],
                                      M0_minus_M2=sums["M0"]-sums["M2"]))
    v.require(counts == {116:353, 118:287} and len(historical)==640, "Historical matches")
    for name, records in (("forecasts", forecasts), ("scores", scores),
                          ("contrasts", list(contrasts(scores))), ("sums", decomposition)):
        # The rarest probabilities need round-trip precision when recomputing log loss.
        v.write_csv(out / (name+".csv"), [
            {k:(repr(x) if isinstance(x, float) else x) for k,x in rec.items()} for rec in records])
    print("Reproduced 640 original rows. Scored",len(forecasts),"measures across 8 expanding test periods.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE/"results")
    run(parser.parse_args().out)

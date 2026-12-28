"""Retrospective, aggregate predictions. Read trial-lock.md for the information set."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from math import fsum, isclose
from pathlib import Path

from outcomes import ANY, FIRST
from sources import ROOT, STUDY, dump_csv, load, require, rows

BINARY = (0, 1)
DISP = ("passed", "failed", "nonfinal")
LATER = ("any_direct", "any_passage", "with_carrier")
OLD = ("old", "corrected")
SCALES = {**{k:ANY for k in OLD+LATER}, "first":FIRST,
          **{k:BINARY for k in ("access", "passed", "access_including_deemed",
                                 "passed_including_deemed", "return", "return_all")}}
METRICS = ("specialRuleOnlyRouteShare", "suspensionOnlyRouteShare",
           "mixedSpecialRuleAndSuspensionRouteShare", "otherFloorRouteShare")
REPORT = ROOT / "reports/house-agenda-control-calibration-metrics.csv"


def observed(sample, name):
    if name in ("return", "return_all"):
        return [(r, r["returned"]) for r in sample if r["returned"] is not None and
                (name == "return_all" or r["at_risk"])]
    return [(r, r[name]) for r in sample if r[name] != ""]


def dist(n):
    size = sum(n)
    return tuple(x/size for x in n) if size else None


def counts(data, name):
    levels = SCALES[name]
    values = Counter(v for r, v in observed(data, name))
    require(set(values) <= set(levels), (values, name))
    return tuple(values[k] for k in levels)


def error(p, q):
    """TV on a Bernoulli distribution equals absolute rate error."""
    require(len(p) == len(q), "Mismatched categories")
    for x in (p, q):
        require(isclose(fsum(x), 1, abs_tol=2e-10) and min(x) >= -1e-14, ("Invalid probabilities", x))
    return fsum(abs(a-b) for a, b in zip(p, q))/2


def one_reassignment(n, prediction):
    values = [error(dist(n), prediction)]
    for i, size in enumerate(n):
        if size:
            for j in range(len(n)):
                adjusted = list(n)
                adjusted[i] -= 1
                adjusted[j] += 1
                values.append(error(dist(adjusted), prediction))
    return min(values), max(values)


class Rates:
    """Conditional empirical distributions with a fixed prior mass and explicit sparse-stage fallback."""
    def __init__(self, data, name, keys, strength, by_route=False):
        self.levels, self.strength = keys, strength
        self.by_route = by_route
        self.all, self.route, self.cells = Counter(), defaultdict(Counter), defaultdict(Counter)
        for r in data:
            q = r["first"] if by_route else ""
            v = r[name]
            require(v in keys, (v, name))
            self.all[v] += 1
            self.route[q][v] += 1
            self.cells[q, r["cell"]][v] += 1

    def predict(self, cell, q=""):
        require(self.by_route == bool(q), "Missing or unexpected route")
        if not self.all:
            return None
        prior = self.route.get(q) or self.all
        empirical = self.cells.get((q, cell), Counter())
        m, n = sum(prior.values()), sum(empirical.values())
        return tuple((empirical[k]+self.strength*prior[k]/m)/(n+self.strength) for k in self.levels)


class Sequence:
    def __init__(self, data):
        access = [r for r in data if r["access"]]
        failed = [r for r in access if r["first_disposition"] == "failed"]
        retry = [r for r in failed if r["returned"]]
        nonfinal = [r for r in access if r["first_disposition"] == "nonfinal"]
        require(all(not r["passed"] or r["returned"] for r in failed), "Passage without recovery")
        require(all(r["access"] == r["access_including_deemed"] and
                    r["passed"] == r["passed_including_deemed"] for r in data),
                "Indirect-only cases require a separate model")
        self.p_access = Rates(data, "access", BINARY, 40)
        self.p_first = Rates(access, "first", FIRST, 20)
        self.p_disposition = Rates(access, "first_disposition", DISP, 10, True)
        self.p_later = {k:Rates(access, k, ANY, 10, True) for k in LATER}
        self.p_return = Rates([r for r in failed if r["at_risk"]], "returned", BINARY, 5, True)
        self.p_return_all = Rates(failed, "returned", BINARY, 5, True)
        self.p_recovery = Rates(retry, "passed", BINARY, 5, True)
        self.p_finish = Rates(nonfinal, "passed", BINARY, 5, True)

    def branch(self, cell, q):
        passed, failed, nonfinal = self.p_disposition.predict(cell, q)
        # A stage with zero probability contributes zero. Never replace
        # an unobserved score denominator with a zero success rate.
        back = self.p_return_all.predict(cell, q)
        rec = self.p_recovery.predict(cell, q)
        finish = self.p_finish.predict(cell, q)
        if failed:
            require(back is not None and (rec is not None or back[1] == 0), "Unestimable recovery")
        if nonfinal:
            require(finish is not None, "Unestimable nonfinal path")
        after_loss = failed*back[1]*rec[1] if failed and back[1] else 0
        after_other = nonfinal*finish[1] if nonfinal else 0
        return (passed, after_loss, after_other)

    def profile(self, cell):
        a = self.p_access.predict(cell)
        f = self.p_first.predict(cell)
        p = a[1]*fsum(prob*fsum(self.branch(cell, q)) for q, prob in zip(FIRST, f))
        val = dict(access=a, first=f, passed=(1-p, p), access_including_deemed=a, passed_including_deemed=(1-p, p))
        for name, model in self.p_later.items():
            val[name] = tuple(fsum(prob*model.predict(cell, q)[i] for q, prob in zip(FIRST, f))
                              for i in range(len(ANY)))
        return val

    def predict(self, test, name, weighting):
        if name in OLD:
            return None
        if name in ("return", "return_all"):
            model = self.p_return if name == "return" else self.p_return_all
            # The route is observed only in this *conditional* forecast.
            probs = [model.predict(r["cell"], r["first"]) for r, v in observed(test, name)]
            if not probs or None in probs:
                return None
            p = fsum(v[1] for v in probs)/len(probs)
            return 1-p, p
        if weighting == "predicted_access":
            cells = Counter(r["cell"] for r in test)
        else:
            cells = Counter(r["cell"] for r, v in observed(test, name))
        profiles = {k:self.profile(k) for k in cells}
        weight = {k:n*(profiles[k]["access"][1] if weighting == "predicted_access" else 1)
                  for k, n in cells.items()}
        size = sum(weight.values())
        if not size:
            return None
        return tuple(fsum(w*profiles[k][name][i] for k, w in weight.items())/size
                     for i in range(len(SCALES[name])))


def original(path, target):
    """Only the reported same-construct estimates on the original 118th comparison."""
    values = {r["metric"]:r for r in rows(path) if r["cohortRole"] == "primary_temporal_test"}
    require(tuple(int(values[m]["targetNumerator"]) for m in METRICS) == counts(target, "old") and
            int(values["floorConsiderationRate"]["targetDenominator"]) == len(target) and
            all(bool(r["old"]) == bool(r["access"]) for r in target), "Check old estimands")
    a = float(values["floorConsiderationRate"]["simulatorValue"])
    route = tuple(float(values[m]["simulatorValue"]) for m in METRICS)
    require(isclose(error(route, dist(counts(target, "old"))),
                    float(values["routeTotalVariation"]["simulatorValue"]), abs_tol=2e-12), "Old model changed")
    return {"old":route, "corrected":route, "access":(1-a, a)}


def score(data, report, out):
    by = {c:[r for r in data if r["congress"] == c] for c in ("116", "117", "118")}
    require([len(v) for v in by.values()] == [9062, 9709, 10564], "Wrong panel")
    scores, composition, profiles = [], [], []
    for c in ("117", "118"):
        test = by[c]
        require(all(r["access"] == r["access_including_deemed"] and r["passed"] == r["passed_including_deemed"]
                    for r in test), "Revise indirect sensitivity")
        previous = by[str(int(c)-1)]
        pool = previous if c == "117" else by["116"]+by["117"]
        fitted = Sequence(pool)
        frozen = original(report, test) if c == "118" else {}
        for k, n in sorted(Counter(r["cell"] for r in test).items()):
            profile = fitted.profile(k)
            for q, share in zip(FIRST, profile["first"]):
                immediate, recovery, finish = fitted.branch(k, q)
                profiles.append(dict(target=c, cell=k, introduced=n, access=profile["access"][1],
                                     first_route=q, conditional_share=share, conditional_immediate=immediate,
                                     after_failure=recovery, after_nonfinal=finish,
                                     passage_per_introduction=profile["passed"][1]))
        for name, levels in SCALES.items():
            n = counts(test, name)
            y = dist(n)
            weight = ("eligible" if name in OLD+LATER+("first",) else
                      "observed_failures" if name in ("return", "return_all") else "introductions")
            comparisons = [("previous", weight, dist(counts(previous, name)))]
            if c == "118":
                comparisons.extend([("pooled", weight, dist(counts(pool, name))),
                                    ("original_simulator", weight, frozen.get(name))])
            if name not in OLD:
                comparisons.append(("sequential", weight, fitted.predict(test, name, weight)))
            if name in LATER+("first",):
                comparisons.append(("sequential", "predicted_access",
                                    fitted.predict(test, name, "predicted_access")))
            for comparator, label, pred in comparisons:
                identity = dict(target=c, outcome=name, comparator=comparator, weighting=label)
                status = ("unreported_target" if comparator == "original_simulator" and pred is None else
                          "empty_denominator" if y is None or pred is None else "scored")
                point = error(y, pred) if status == "scored" else ""
                low, high = one_reassignment(n, pred) if status == "scored" else ("", "")
                scores.append(dict(**identity, status=status, denominator=sum(n),
                                   metric="absolute" if levels == BINARY else "TV", error=point,
                                   one_recode_min=low, one_recode_max=high))
                for i, key in enumerate(levels):
                    composition.append(dict(**identity, category=key, count=n[i], denominator=sum(n),
                                            actual=y[i] if y else "", estimate=pred[i] if pred else ""))
    dump_csv(out / "aggregate-errors.csv", scores)
    dump_csv(out / "observed-predicted.csv", composition)
    dump_csv(out / "model-cells.csv", profiles)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--outcomes", type=Path, default=STUDY / "results/bill-outcomes.jsonl.gz")
    p.add_argument("--report", type=Path, default=REPORT)
    p.add_argument("--out", type=Path, default=STUDY / "results")
    args = p.parse_args()
    score(list(load(args.outcomes)), args.report, args.out)

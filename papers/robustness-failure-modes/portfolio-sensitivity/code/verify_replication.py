"""Reconstruct fixed denominators and validate current and archived source identities."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import mean
import subprocess

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
REPORT = ROOT / "reports"
OLD = "6af71351606e50d34406758c359e0ebdac3690b5"
REPLAY = "3ad9f94e56d5b08f045dcb63f6e1212deb545e6d"
TREE = "src/main/java/**/*.java"
SEEDS = list(range(20260428, 20260458))


def require(x, reason):
    if not x:
        raise ValueError(reason)


def rows(p):
    with p.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def tree(rev=None):
    h = sha256()
    if rev is None:
        files = sorted(p.relative_to(ROOT) for p in ROOT.glob(TREE))
    else:
        git = lambda *args, **kw:subprocess.check_output(["git", *args], cwd=ROOT, **kw)
        paths = git("ls-tree", "-r", "--name-only", rev, "src/main/java").decode().splitlines()
        files = sorted(Path(p) for p in paths if p.endswith(".java"))
        blobs = BytesIO(git("cat-file", "--batch", input=("".join(f"{rev}:{p}\n" for p in files)).encode()))
    for name in files:
        if rev is not None:
            size = int(blobs.readline().split()[-1])
            payload = blobs.read(size)
            require(blobs.read(1) == b"\n", name)
        else:
            payload = (ROOT / name).read_bytes()
        h.update(name.as_posix().encode()+b"\0"+payload+b"\0")
    return len(files), h.hexdigest()


def verify(with_git):
    version = tree()
    if with_git:
        require(version == tree(REPLAY), "Different Java source from replay")
        legacy = tree(OLD)
    else:
        legacy = (173, "0bf8d44334c04aa37345a9b759e28de557b3416d0479c3bf4a3d296c64abfd1f")
    inputs = []
    for k in ("a1-a8", "a9"):
        before = json.loads((REPORT / f"adversarial-replication-{k}-run-manifest.json").read_text())
        after = json.loads((STUDY / "data" / f"replay-{k}.json").read_text())
        require(before["baseSeeds"] == SEEDS and before["runsPerSeed"] == 5 and
                before["legislators"] == 101 and before["billsPerRun"] == 60, "Fixed inputs")
        for r in before["sourceInputs"]:
            if r["path"] == TREE:
                require(r["sha256"] == legacy[1], (k, "archived tree"))
                inputs.append(dict(study=k, source=OLD, path=TREE, files=legacy[0], sha256=r["sha256"]))
                r["sha256"] = version[1]
            else:
                require(digest(ROOT / r["path"]) == r["sha256"], r["path"])
            inputs.append(dict(study=k, source=REPLAY, path=r["path"], files=version[0] if r["path"] == TREE else 1,
                               sha256=r["sha256"]))
        require(before == after, "Replay differs beyond the documented source hash")
        for r in after["outputs"]:
            require(digest(ROOT / r["path"]) == r["sha256"], r["path"])
            inputs.append(dict(study=k, source="both", path=r["path"], files=1, sha256=r["sha256"]))
    return inputs


def a1_8():
    obs = defaultdict(list)
    for r in rows(REPORT / "adversarial-replication-a1-a8-seed-metrics.csv"):
        if r["metric"] != "attackSuccessRate":
            continue
        k = r["adversaryId"]
        n = int(r["traceRows"])
        require(n == (600 if k == "A1" else 300), (k, n))
        require(abs(int(r["eventCount"])/n-float(r["value"])) <= 5.1e-7, r["caseKey"])
        obs[k].append(r)
    cells = []
    for k, values in sorted(obs.items()):
        groups = defaultdict(list)
        for r in values:
            groups[tuple(r[j] for j in ("caseKey", "mechanismFamily", "informationLevel", "budgetValue"))].append(int(r["seed"]))
        require(all(sorted(s) == SEEDS for s in groups.values()), k)
        cells.append(dict(adversary=k, cells=len(groups), seeds=30, worlds_per_seed=5,
                          rows_per_world=120 if k=="A1" else 60, evaluated=sum(int(r["traceRows"]) for r in values),
                          successes=sum(int(r["eventCount"]) for r in values)))
    require(tuple(sum(r[j] for r in cells) for j in ("cells", "evaluated", "successes")) ==
            (57, 567000, 338274), "A1–A8 totals")
    return cells


def a9():
    groups = defaultdict(list)
    panel = REPORT / "adversarial-replication-a9-seed-results.csv"
    for r in rows(panel):
        require(int(r["traceRows"]) == 300 and float(r["meanAttackerResourceSpend"]) == int(r["budgetValue"]),
                "Joint budget")
        require(abs(float(r["meanMixedDegradation"])-float(r["meanStrongestSingleDegradation"])-
                    float(r["meanInteractionDegradation"])) < 1.6e-6, "Interaction identity")
        m, s, u = [int(r[k]) for k in ("mixedFailureCount", "anySameBudgetSingleFailureCount", "attackSuccessCount")]
        # m = mixed-only + overlap. s = single-only + overlap.
        require(0 <= u <= m and 0 <= m-u <= s and s+u <= 300, r["portfolioKey"])
        require(r["mixedDominatesStrongestSingleCount"] == r["positiveInteractionCount"],
                "Original reporting aliases diverged")
        groups[(r["componentAdversaries"], r["informationLevel"], int(r["budgetValue"]))].append(r)
    table = []
    for (portfolio, info, budget), v in sorted(groups.items()):
        require(sorted(int(r["seed"]) for r in v) == SEEDS, "Incomplete cell")
        count = lambda k:sum(int(r[k]) for r in v)
        m, s, u = (count(k) for k in ("mixedFailureCount", "anySameBudgetSingleFailureCount", "attackSuccessCount"))
        common = m-u
        table.append(dict(portfolio=portfolio, information=info, budget=budget, rows=len(v)*300,
                          mixed_only=u, single_only=s-common, both=common, neither=9000-s-u,
                          mixed_rate=m/9000, any_full_single_rate=s/9000,
                          mean_excess=mean(float(x["meanInteractionDegradation"]) for x in v),
                          seeds_positive=sum(float(x["meanInteractionDegradation"])>0 for x in v),
                          above_best_by_over_0p01=count("mixedDominatesStrongestSingleCount"),
                          above_allocated_sum_by_over_0p01=count("superadditiveCount")))
    require(len(table) == 18 and sum(t["mixed_only"] for t in table) == 2626 and
            sum(t["mean_excess"]>0 for t in table) == 1, "A9 outcomes")
    return table


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--git", action="store_true", help="Also compare both Git objects to their published seals")
    p.add_argument("--out", type=Path, default=STUDY / "results")
    args = p.parse_args()
    write(args.out / "replication-identities.csv", verify(args.git))
    write(args.out / "fixed-denominators.csv", a1_8())
    cases = a9()
    write(args.out / "fixed-portfolios.csv", cases)
    print("A9 overlap partition", {k:sum(t[k] for t in cases) for k in ("mixed_only", "single_only", "both", "neither")})

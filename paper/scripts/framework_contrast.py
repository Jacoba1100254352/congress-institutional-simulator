#!/usr/bin/env python3
"""Verify full-precision focal cells, aggregation and the worked comparison."""
import argparse
import csv
import io
import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
STORE = ROOT / "paper/evidence"
FIG = ROOT / "paper/figures/framework_contrast.tex"
MAIN = ROOT / "reports/simulation-campaign-v21-paper.csv"
SUMMARY = ROOT / "reports/seed-robustness-summary.csv"
CELLS = STORE / "framework-cells.csv"
SEEDS = (20260428, 20260429, 20260430, 20260501, 20260502)
PANELS = [(120, SEEDS[0])] + [(24, seed) for seed in SEEDS]
ARM = ("simple-majority", "simple-majority-alternatives-pairwise")
KERNELS = {"standard": "", "reduced": "-no-support-revision"}
ARMS = {k + suffix for k in ARM for suffix in KERNELS.values()}
LABELS = {
    "productivity": "Fraction enacted",
    "compromise": "Moderation per enactment",
    "amendmentMovement": "Movement per submission",
    "weakPublicMandatePassage": "Weak support per enactment",
    "minorityHarm": "Harm per enactment",
    "harmPerSubmission": "Harm per submission",
    "administrativeCost": "Administrative cost index",
    "welfarePerSubmittedBill": "Benefit per submission",
}
RAW = [k for k in LABELS if k != "harmPerSubmission"] + ["welfare"]
SUMMARY_FIELDS = ("productivity", "compromise", "weakPublicMandatePassage", "administrativeCost", "welfare")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def campaign_value(value):
    # CampaignRunner formats the decimal representation with Java Formatter.
    # Binary round-to-even gives different values at ties such as 0.1025.
    return float(Decimal(str(value)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def csv_text(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def check_cells(path):
    campaign = read(MAIN)
    cases = list(dict.fromkeys(r["caseKey"] for r in campaign))
    public = {(r["caseKey"], r["scenarioKey"]): r for r in campaign}
    require(len(public) == len(campaign) == 46 * 37 and len(cases) == 37, "Campaign grid changed")
    scenarios = [r["scenarioKey"] for r in campaign[:46]]
    require(list(public) == [(c, a) for c in cases for a in scenarios], "Case/arm order changed")
    core = [c for c in cases if not c.startswith(("party-system-", "era-"))]
    require(len(core) == 27 and sum(c.startswith("adversarial-") for c in core) == 9,
            "Unexpected case families")
    records = {}
    for row in read(path):
        runs, seed, case, arm = int(row["runs"]), int(row["seed"]), row["caseKey"], row["scenarioKey"]
        key = (runs, seed, case, arm)
        require(key not in records and (runs, seed) in PANELS and case in cases and arm in ARMS, key)
        original = public[case, arm]
        n, passed = int(row["totalBills"]), int(row["enactedBills"])
        require(n * 120 == int(original["totalBills"]) * runs and 0 < passed <= n, key)
        obs = {f: float(row[f]) for f in RAW}
        require(all(math.isfinite(v) and 0 <= v <= (2 if k == "amendmentMovement" else 1)
                    for k, v in obs.items()), key)
        require(abs(passed / n - obs["productivity"]) < 1e-12, key)
        require(abs(passed / n * obs["welfare"] - obs["welfarePerSubmittedBill"]) < 1e-12, key)
        weak = passed * obs["weakPublicMandatePassage"]
        require(abs(weak - round(weak)) < 1e-8, key)
        if runs == 120:
            require(passed == int(original["enactedBills"]), key)
            for field in RAW:
                require(campaign_value(obs[field]) == float(original[field]), (key, field))
        obs["harmPerSubmission"] = passed * obs["minorityHarm"] / n
        records[key] = obs
    require(len(records) == len(PANELS) * len(cases) * len(ARMS), "Incomplete probe")
    # The public stability script averages CSV values already rounded by Java.
    summary = {(r["scenarioKey"], r["metric"]): r for r in read(SUMMARY)}
    for arm in ARMS:
        for field in SUMMARY_FIELDS:
            old = summary[arm, field]
            values = [mean(campaign_value(records[24, s, c, arm][field]) for c in core)
                      for s in SEEDS]
            require(int(old["seedCount"]) == 5, (arm, field))
            for label, val in [("mean", mean(values)), ("min", min(values)), ("max", max(values)),
                               ("range", max(values) - min(values))]:
                require(abs(float(old[label]) - val) < 0.000000501, (arm, field, label, val, old))
    return records, core


def describe(records, cases):
    rows = []
    detail = []
    for kernel, suffix in KERNELS.items():
        for runs, seed in PANELS:
            pairs = [[records[runs, seed, c, a + suffix] for a in ARM] for c in cases]
            for case, (base, choice) in zip(cases, pairs):
                detail.append(dict(kernel=kernel, runs=runs, seed=seed, caseKey=case,
                                   **{k: f"{choice[k] - base[k]:.10f}" for k in LABELS}))
            for field in LABELS:
                a, b = zip(*[(x[field], y[field]) for x, y in pairs])
                delta = [y - x for x, y in zip(a, b)]
                rows.append(dict(kernel=kernel, runs=runs, seed=seed, metric=field,
                                 majority=f"{mean(a):.9f}", pairwise=f"{mean(b):.9f}",
                                 delta=f"{mean(delta):.9f}", smallest=f"{min(delta):.9f}",
                                 largest=f"{max(delta):.9f}", up=sum(v > 0 for v in delta),
                                 down=sum(v < 0 for v in delta), ties=delta.count(0)))
    return rows, detail


def render(rows):
    lines = [r"% Generated by framework_contrast.py",
             r"\begin{table}[htbp]", r"\centering",
             r"\caption{Simple majority and pairwise text selection. Each arm averages 27 cases "
             r"with 120 worlds per case. Change subtracts majority. The last column spans five "
             r"24-world seed means of the change.}",
             r"\label{tab:contrast}",
             r"\Description{Selection raises passage and cost. Harm per submission rises in "
             r"some cases even as mean harm per enactment falls.}",
             r"\small", r"\begin{tabular}{@{}lrrrr@{}}", r"\toprule",
             r"Measure & Majority & Selection & Change & Seed range \\", r"\midrule"]
    for r in rows:
        if r["kernel"] != "standard" or r["runs"] != 120:
            continue
        k = r["metric"]
        ds = [float(v["delta"]) for v in rows if v["metric"] == k and v["kernel"] == "standard"
              and v["runs"] == 24]
        lines.append(f"{LABELS[k]} & {float(r['majority']):.3f} & {float(r['pairwise']):.3f} "
                     rf"& \({float(r['delta']):+.3f}\) & \([{min(ds):+.3f}, {max(ds):+.3f}]\) \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    return "\n".join(lines) + "\n"


def decomposition(records, cases):
    """Separate variation in the number and composition of enactments."""
    output = []
    for runs, seed in PANELS:
        for case in cases:
            a, b = [records[runs, seed, case, arm] for arm in ARM]
            volume = (b["productivity"] - a["productivity"]) * a["minorityHarm"]
            composition = b["productivity"] * (b["minorityHarm"] - a["minorityHarm"])
            delta = b["harmPerSubmission"] - a["harmPerSubmission"]
            require(abs(volume + composition - delta) < 1e-12, case)
            output.append(dict(runs=runs, seed=seed, caseKey=case,
                               family="stress" if case.startswith("adversarial-") else "broad",
                               volume=f"{volume:.10f}", composition=f"{composition:.10f}",
                               delta=f"{delta:.10f}"))
    return output


def group_table(output):
    lines = [r"% Generated by framework_contrast.py", r"\begin{table}[htbp]", r"\centering",
             r"\caption{Change in realized harm per submission, selection minus majority. "
             r"Components are calculated before averaging. The final column spans five short runs.}",
             r"\label{tab:denominators}",
             r"\Description{More enactments and less harm per enactment nearly cancel in the "
             r"broad cases. The adversarial generators account for most of the overall reduction.}",
             r"\small", r"\begin{tabular}{@{}lrrrrr@{}}", r"\toprule",
             r"Cases & Volume & Composition & Total & Increases & Seed range \\", r"\midrule"]
    for family, title in [("broad", "Broad"), ("stress", "Adversarial"), ("all", "All")]:
        sub = [r for r in output if family in ("all", r["family"])]
        main = [r for r in sub if r["runs"] == 120]
        short = [mean(float(r["delta"]) for r in sub if r["runs"] == 24 and r["seed"] == seed)
                 for seed in SEEDS]
        terms = [mean(float(r[k]) for r in main) for k in ("volume", "composition", "delta")]
        up = sum(float(r["delta"]) > 0 for r in main)
        lines.append(title + " & " + " & ".join(rf"\({v:+.4f}\)" for v in terms)
                     + rf" & {up}/{len(main)} & \([{min(short):+.4f}, {max(short):+.4f}]\) \\")
    return "\n".join(lines + [r"\bottomrule", r"\end{tabular}", r"\end{table}"]) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--replay", type=Path, help="Check a fresh Java replay against the retained cells")
    p.add_argument("--write", action="store_true", help="Update evidence after reviewing the replay")
    args = p.parse_args()
    cells = args.replay or CELLS
    records, cases = check_cells(cells)
    if args.replay and not args.write:
        saved, _ = check_cells(CELLS)
        for k, values in saved.items():
            for field, value in values.items():
                require(abs(value - records[k][field]) < 1e-12, (k, field))
        records = saved
    summary, details = describe(records, cases)
    components = decomposition(records, cases)
    outputs = {STORE / "framework-summary.csv": csv_text(summary),
               STORE / "framework-changes.csv": csv_text(details), FIG: render(summary),
               STORE / "framework-components.csv": csv_text(components),
               FIG.with_name("framework_groups.tex"): group_table(components)}
    if args.write and args.replay:
        CELLS.write_bytes(cells.read_bytes())
    for path, content in outputs.items():
        if args.write:
            path.write_text(content, encoding="utf-8")
        else:
            require(path.read_text(encoding="utf-8") == content, f"Stale evidence in {path}")
    print(f"Verified {len(records)} cells, {len(details)} pairs and {len(summary)} summaries")


if __name__ == "__main__":
    main()

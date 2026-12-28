"""Check sources and regenerate the framework results inside an extracted packet."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

from paper.scripts import generate_figures as figures
from paper.scripts.write_pdf_manifest import pdf_pages, pdf_text
from scripts.reporting import run_seed_robustness as sensitivity

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT/"reports"
CAMPAIGN = "simulation-campaign-v21-paper.csv"
MANIFEST = json.loads((ROOT/"paper/pdf-manifest.json").read_text())
PROVENANCE = {s["path"]: s["sha256"] for s in MANIFEST["sourceInputs"]}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def paper_sources():
    checked = 0
    for name, digest in PROVENANCE.items():
        path = ROOT/name
        if name != "Makefile" and path.is_file():
            require(sha256(path.read_bytes()).hexdigest() == digest, name)
            checked += 1
    # This supplement includes a subset of the full paper's manifest.
    require(checked and len(MANIFEST["pdfs"]) == 2, "Missing source records")
    print("Verified", checked, "shared inputs against the full paper manifest")


def figures_check():
    # Run the original figure writer in scratch space. Compare all six of
    # its outputs used in the appendix. The paired tables have a separate test.
    figures.FIGURE_DIR = ROOT/"out/figures"
    figures.REPORT_DIR = ROOT/"out/reports"
    figures.REPORT_DIR.mkdir(parents=True, exist_ok=True)
    figures.main()
    for name in ("scenario_averages_table", "directional_scoreboard",
                 "sensitivity_controls_table", "pareto_front_table",
                 "representative_champion_table", "timeline_contention"):
        expected = ROOT/"paper/figures"/(name+".tex")
        require((figures.FIGURE_DIR/expected.name).read_bytes() == expected.read_bytes(), name)
    print("Matched six generated appendix tables and figures")


def context_checks():
    bills = [r for r in rows(ROOT/"data/validation/raw/house_agenda_control.csv")
             if r["congress"] == "118"]
    require(len(bills) == len({r["bill_id"] for r in bills}) == 10564, "House universe")
    require(sum(int(r["floor_considered"]) for r in bills) == 676, "House floor cases")
    granted = Counter((r["floor_considered"], int(r["restrictive_adopted_rule_count"]) > 0)
                      for r in bills if int(r["adopted_rule_count"]))
    require(granted == {("1", True): 130, ("0", True): 4, ("1", False): 1}, "Grant counts")
    checks = {r["metric"]: r for r in rows(REPORTS/"house-agenda-control-calibration-metrics.csv")
              if r["cohortRole"] == "primary_temporal_test" and r["tolerance"]}
    require(len(checks) == 4 and [k for k, r in checks.items() if r["status"] == "fail"]
            == ["routeTotalVariation"], "Frozen checks")
    criterion = checks["routeTotalVariation"]
    require(float(criterion["tolerance"]) == .100, "Frozen tolerance")
    routes = [r for r in rows(REPORTS/"house-agenda-control-source-audit-sensitivity.csv")
              if r["cohort"] == "test" and r["metric"].endswith("RouteShare")]
    require(len(routes) == 4, "Four route categories")
    for kind, target in (("original", .110470441680), ("house_screened", .111949731621)):
        require(sum(int(r[kind+"_count"]) for r in routes) == 676, kind)
        tv = .5 * sum(abs(int(r[kind+"_count"])/676 - float(r["fixed_simulator_value"]))
                      for r in routes)
        require(abs(tv-target) < 2e-12, kind)
    require(abs(float(criterion["error"]) - .110470441680) < 1e-12, "Original result")
    sd = [r for r in rows(REPORTS/"house-agenda-control-calibration-monte-carlo.csv")
          if r["cohort"] == "118" and r["metric"] == "routeTotalVariation"]
    require(len(sd) == 1 and sd[0]["seedCount"] == "30"
            and round(float(sd[0]["sampleStandardDeviation"]), 5) == .02763, "Route SD")
    diagnostic = {(r["sourceType"], int(r["decisionCount"]), int(r["vetoes"]))
                  for r in rows(REPORTS/"legislative-executive-action-diagnostic.csv")}
    require({("GovInfo panel", 4208, 47), ("frozen simulator", 2621, 647)} <= diagnostic,
            "Executive mismatch")
    voted = Counter((r["measureClass"], r["vetoed"])
                    for r in rows(REPORTS/"presidential-choice-study-predictions.csv")
                    if r["testCongress"] == "118")
    require(voted == {("bill", "0"): 269, ("bill", "1"): 1, ("joint_resolution", "0"): 5,
                      ("joint_resolution", "1"): 12}, "Measure classes")
    print("Matched the frozen House failure, chamber sensitivity, and veto denominators")


def replay():
    out = ROOT/"out/framework"
    require((out/"120-20260428"/CAMPAIGN).read_bytes() == (REPORTS/CAMPAIGN).read_bytes(),
            "Canonical campaign differs")
    panels = [sensitivity.read_seed_means(out/f"24-{s}"/CAMPAIGN)
              for s in sensitivity.DEFAULT_SEEDS]
    expected = list(rows(REPORTS/"seed-robustness-summary.csv"))
    require(len(panels) == 5 and len(expected) == len(sensitivity.SCENARIOS)*len(sensitivity.FIELDS),
            "Seed panel shape")
    for r in expected:
        values = [panel[r["scenarioKey"]][r["metric"]] for panel in panels]
        mean, lo, hi = sensitivity.mean(values), min(values), max(values)
        require(int(r["seedCount"]) == len(values) and
                [r[k] for k in ("mean", "min", "max", "range")] ==
                [f"{v:.6f}" for v in (mean, lo, hi, hi-lo)], (r["scenarioKey"], r["metric"]))
    print("Matched the canonical CSV byte for byte and all", len(expected), "seed summaries")


def typeset():
    # The historical full manifest covers the class and BibTeX style.
    # The generated hyperxmp dependency has its own recorded hash.
    env = dict(os.environ)
    template = env.get("TEMPLATE_DIR")
    if template:
        directory = Path(template).resolve()
        for name in ("acmart.cls", "ACM-Reference-Format.bst", "hyperxmp.sty"):
            digest = (PROVENANCE["paper/"+name] if name != "hyperxmp.sty" else
                      "509047c7f0d9332cff76aad18cf187defc9b37759725ea0156e7e481ae3dd911")
            require(sha256((directory/name).read_bytes()).hexdigest() == digest, name)
        env["BSTINPUTS"] = str(directory)+os.pathsep
    else:
        directory = ROOT/"paper"
    env["TEXINPUTS"] = os.pathsep.join([str(directory), "..", "../figures", ""])
    env["BIBINPUTS"] = str(ROOT/"paper")+os.pathsep
    for item in MANIFEST["pdfs"]:
        src = (ROOT/item["path"]).with_suffix(".tex")
        out = ROOT/"out/typeset"/src.parent.name
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["latexmk", "-g", "-pdf", "-interaction=nonstopmode", "-halt-on-error",
                        "-outdir=../../out/typeset/"+src.parent.name, src.name],
                       cwd=src.parent, env=env, check=True)
        pdf = out/Path(item["path"]).name
        require(pdf_pages(pdf) == item["pages"] and
                sha256(pdf_text(pdf).encode()).hexdigest() == item["normalizedTextSha256"],
                f"{pdf.name} differs in pages or normalized text. Check TeX and Poppler versions.")
        print("Matched", item["pages"], "pages and normalized text of", pdf.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--typeset", action="store_true")
    args = parser.parse_args()
    if args.replay:
        replay()
    elif args.typeset:
        typeset()
    else:
        paper_sources()
        figures_check()
        context_checks()

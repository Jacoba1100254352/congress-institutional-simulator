"""Replay the historical comparison on its original inputs, keeping grid order fixed."""
import argparse
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from sources import ROOT, digest, require, rows
import write_house_agenda_control_calibration as old


def verify(full):
    archive = json.loads(old.OUT_METADATA.read_text())
    for role in ("inputs", "outputs"):
        for file, expected in archive[role].items():
            # JDK vendors may emit a different binary. Compare the generated decisions below.
            if file != "out/congresssim.jar":
                require(digest(ROOT/file) == expected, file)
    selected = old.candidate_key(archive["selected"])
    require(selected == (0.68, 0.475, 0.75), selected)
    grid = rows(old.OUT_CANDIDATES)
    axes = old.CALENDAR_THRESHOLDS, old.SPECIAL_THRESHOLDS, old.SUSPENSION_THRESHOLDS
    require(len(grid) == 1445 and [old.candidate_key(v) for v in grid] == list(product(*axes)), "Development grid")
    require([old.candidate_key(v) for v in grid if v["selected"] == "1"] == [selected], selected)
    require(old.candidate_key(grid[968]) == selected, "Simulation stream index")
    targets = old.source_targets()
    old.validate_baseline()
    java, _ = old.resolve_java_runtime()
    dev, test = old.DEVELOPMENT_COHORT, old.TEST_COHORT
    archived = rows(old.OUT_SEEDS)
    dev_seeds = [r for r in archived if r["cohort"] == dev]
    if full:
        # Simulator.compare uses the index in the candidate list to seed the scenario.
        # A singleton here would regenerate the wrong draws for the development panel.
        probe = old.run_probe(old.DEVELOPMENT_RUNS, old.DEVELOPMENT_SEEDS, *axes, java_bin=java)
        require(len(probe) == 1445*20, "Grid size")
        candidates = old.aggregate_probe_rows(probe, targets[dev])
        fit = old.select_candidate(candidates)
        require(old.candidate_key(fit) == selected, "Development result")
        with TemporaryDirectory() as tmp:
            table = Path(tmp)/"grid.csv"
            with patch.object(old, "OUT_CANDIDATES", table):
                old.write_candidates(candidates)
            require(table.read_bytes() == old.OUT_CANDIDATES.read_bytes(), "Reconstructed grid")
        omit = old.leave_one_seed_out(probe, targets[dev])
        require(omit[selected] == archive["selected"]["leaveOneSeedOutReselections"], "Deletion stability")
        dev_seeds = old.seed_metric_rows(probe, selected, dev, targets[dev])
        print("Full ordered grid reproduced, 1,445 candidates, development selection", selected)
    # The 118th was evaluated as a singleton in the original test.
    observed = old.run_probe(old.TEST_RUNS, old.TEST_SEEDS, *([v] for v in selected), java_bin=java)
    require(len(observed) == 30, "Temporal panel")
    estimate, = old.aggregate_probe_rows(observed, targets[dev])
    seeds = dev_seeds + old.seed_metric_rows(observed, selected, test, targets[test])
    require(len(seeds) == 50 and seeds == archived, "Seed table")
    require(old.monte_carlo_summary(seeds) == rows(old.OUT_MONTE_CARLO), "Seed uncertainty")
    gate = old.test_gate(estimate, targets[test])
    require(gate == archive["primaryTemporalGate"] and gate["status"] == "fail"
            and sum(gate["checks"].values()) == 3, "Primary gate")
    if full:
        require(old.metric_rows(fit, estimate, targets, gate) == rows(old.OUT_METRICS), "Fixed estimates")
    print("Replayed 30 retrospective seeds. Original gate", gate["status"], "TV", gate["routeTotalVariation"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grid", action="store_true", help="Also repeat the 1,445 ordered development candidates")
    verify(p.parse_args().grid)

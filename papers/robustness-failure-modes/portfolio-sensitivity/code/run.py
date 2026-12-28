"""Build a private adapter, check the historical setting, then run or resume the two panels."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

from prepare import adapt
from verify_replication import REPORT, ROOT, SEEDS, STUDY, digest, require, verify

PANEL = {letter: list(range(base + 1, base + 31)) for letter, base in
         (("A", 20261228000), ("B", 20261229000))}
BUILD = ROOT / "out" / "portfolios"
JAR = ROOT / "out" / "congresssim.jar"
FILES = ("cases.tsv.gz", "hearings.tsv.gz", "examples.jsonl.gz")
MAIN = "congresssim.institution.adversary.PortfolioStudy"


def mix(seed, run, stream):
    x = seed ^ (0x9E3779B97F4A7C15 + (run << 6) + (run >> 2))
    return ((x ^ (0xBF58476D1CE4E5B9 * (stream + 31))) + 2**63) % 2**64 - 2**63


def audit():
    # java.util.Random takes the lower 48 bits of the input stream identifier.
    mask = 2**48 - 1
    worlds, starts = set(), set()
    frequencies = Counter()
    for seed in SEEDS + PANEL["A"] + PANEL["B"]:
        current = Counter()
        for run in range(5):
            for p in range(3):
                world = mix(seed, run, 8909 + p*211) & mask
                require(world not in worlds, "World reused")
                worlds.add(world)
                for info in (1, 2):
                    for budget in (4, 8, 12):
                        for i in range(60):
                            stream = 9709 + p*1009 + budget*31 + info*101 + i
                            current[mix(seed, run, stream) & mask] += 1
                            if seed not in SEEDS:
                                current[mix(seed, run, stream + 100000) & mask] += 1
        require(not current.keys() & starts, "Vote start reused between seeds")
        starts.update(current)
        frequencies.update(current.values())
    require(len(worlds) == 1350 and not (worlds & starts), "World and hearing stream overlap")
    return dict(worlds=len(worlds), starts=len(starts), multiplicities=dict(sorted(frequencies.items())))


def prepare():
    verify(False)
    print(audit(), flush=True)
    adapt(BUILD)
    classes = BUILD / "classes"
    classes.mkdir(exist_ok=True)
    runner = STUDY / "code/PortfolioStudy.java"
    adapter = BUILD / "PortfolioAdapter.java"
    subprocess.run(["javac", "--release", "21", "-cp", JAR, "-d", classes, adapter, runner], check=True)
    command = ["java", "-XX:ActiveProcessorCount=2", "-Xmx768m", "-cp",
               os.pathsep.join(map(str, [classes, JAR])), MAIN]
    subprocess.run(command + [BUILD / "original"], check=True)
    filename = "adversarial-stress-a9-summary.csv"
    require(digest(REPORT / filename) == digest(BUILD / "original" / filename),
            "Reference differs from retained A9 summary")
    print("Historical seed passed, including neutral replay.", flush=True)
    key = sha256("".join(digest(p) for p in (adapter, runner, JAR, Path(__file__))).encode()).hexdigest()
    return command, key


def run(only_check=False):
    command, key = prepare()
    if only_check:
        return
    for label, seeds in PANEL.items():
        for seed in seeds:
            directory = BUILD / str(seed)
            receipt = directory / "receipt.json"
            if not receipt.is_file():
                require(not directory.exists(), f"Missing receipt in {directory.name}")
                subprocess.run(command + [BUILD, str(seed)], check=True)
                receipt.write_text(json.dumps({"input": key, "seed": seed, "panel": label,
                                               "files": {p: digest(directory/p) for p in FILES}}, indent=2)+"\n")
            r = json.loads(receipt.read_text())
            require((r["seed"], r["panel"], r["input"]) == (seed, label, key), "Stale checkpoint")
            require(r["files"] == {p: digest(directory/p) for p in FILES}, "Damaged checkpoint")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true", help="Validate without launching new panels")
    run(p.parse_args().check)

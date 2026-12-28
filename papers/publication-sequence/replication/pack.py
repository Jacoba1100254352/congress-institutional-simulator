"""Build deterministic, allowlisted study archives from committed files."""
from __future__ import annotations

import argparse
from fnmatch import fnmatchcase
import gzip
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STRATEGIC = "papers/robustness-failure-modes/portfolio-sensitivity"
VETO = "papers/empirical-validation/veto-transport"
HOUSE = "papers/empirical-validation/house-attempts"
PRIVATE = re.compile(rb"/(?:Users|Volumes|private/tmp)/|-----BEGIN [\w ]*PRIVATE KEY-----|"
                     rb"(?:gh[pousr]_[a-zA-Z0-9]{30,}|github_pat_[a-zA-Z0-9_]{30,})")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def scope(name):
    if name=="house":
        return HOUSE,(
            "src/main/java/*.java",
            "scripts/validation/build_govinfo_bill_census_dataset.py",
            "scripts/validation/build_house_agenda_control_panel.py",
            "scripts/validation/reproducible_metadata.py",
            "scripts/validation/write_house_agenda_control_calibration.py",
            "scripts/validation/write_house_floor_attempt_pilot.py",
            "scripts/validation/write_house_procedure_source_audit.py",
            "scripts/validation/write_house_resolution_link_reference.py",
            "data/validation/raw/house_agenda_control.*",
            "data/validation/raw/house_special_rule_grants.*",
            "data/validation/raw/house_procedure_audit_actions.*",
            "data/validation/reference/house-procedure-resolution-sources/*",
            "reports/house-agenda-control-metrics.csv",
            "reports/house-agenda-control-resolution-linkage.json",
            "reports/house-agenda-control-source-audit*",
            "reports/house-agenda-control-calibration*",
            "reports/legislative-lifecycle-calibration.csv",
            "reports/house-floor-attempt-pilot*",
            "papers/empirical-validation/house-agenda-control-*.md",
            "papers/empirical-validation/house-floor-attempt-study-protocol.md",
        ),"House floor procedure, attempts and returns",(
            "Use Java 21 and Python 3.11 or newer. The default offline rebuild verifies the "
            "historical selection and replays the temporal test, linked histories, text comparisons, "
            "aggregate scores and paired experiment. See the study's reproduction.md for the "
            "separate ordered-grid run, optional official-source replay and document production."
        )
    if name=="strategic":
        return STRATEGIC,(
            "src/main/java/*.java",
            "scripts/reporting/adversarial_replication_common.py",
            "scripts/reporting/run_a9_seed_replication.py",
            "scripts/reporting/run_a1_a8_seed_replication.py",
            "reports/adversarial-replication-a9-*",
            "reports/adversarial-replication-a1-a8-*",
            "reports/adversarial-stress*summary.csv",
            "papers/robustness-failure-modes/go-no-go.md",
            "papers/robustness-failure-modes/experiment-plan.md",
            "papers/robustness-failure-modes/adversary-model.md",
            "papers/robustness-failure-modes/validation-needs.md",
        ),"When does combining tactics do more damage?",(
            "Use Java 21 and Python 3.11 or newer. The full rebuild reruns both historical "
            "panels and both new panels in a single worker. The root build recipe is extracted "
            "from the simulator Makefile. The report manifests preserve the old and replay source inventories."
        )
    if name=="veto":
        return VETO,(
            "data/validation/raw/govinfo_executive_action_panel.csv",
            "data/validation/raw/govinfo_joint_resolution_panel.csv",
            "data/validation/raw/govinfo_final_chamber_vote_panel.csv",
            "scripts/validation/write_presidential_choice_study.py",
            "reports/presidential-choice-study-predictions.csv",
            "reports/presidential-choice-study.md",
            "papers/empirical-validation/presidential-choice-study-specification.md",
        ),"Veto prediction within measure classes",(
            "Use Python 3.11 or newer. The full rebuild refits eight Congresses using the "
            "pinned public measure and vote tables. An optional refresh of Senate page "
            "comparisons is separate from the offline rebuild."
        )
    raise ValueError(name)


def build_rule():
    lines = (ROOT/"Makefile").read_text()
    settings = ("MAIN_SOURCES :=", "JAVA_RELEASE ?=", "JAR_DATE ?=", "APP_JAR :=")
    header = "\n".join(x for x in lines.splitlines() if x.startswith(settings))
    return header+"\n.PHONY: build check-java\n"+lines[lines.index("\ncheck-java:"):lines.index("\nrun: build")]


def collect(patterns):
    inventory = git("ls-files","-z").decode().strip("\0").split("\0")
    selected = sorted(k for k in inventory if any(fnmatchcase(k,p) for p in patterns))
    for pattern in patterns:
        if not any(fnmatchcase(k,pattern) for k in selected):
            raise ValueError("Missing input "+pattern)
    helpers = git("ls-files", str(HERE)).decode().splitlines()
    if git("diff","--name-only","HEAD","--",*selected,"Makefile",*helpers):
        raise ValueError("Commit selected sources before packaging")
    files = {}
    for k in selected:
        path = ROOT/k
        if not path.is_file() or path.is_symlink() or any(j.startswith(".") for j in path.relative_to(ROOT).parts):
            raise ValueError(k)
        files[k] = path.read_bytes()
    files["verify.py"] = (HERE/"verify.py").read_bytes()
    return files


def package(name, out):
    folder, extra, title, note = scope(name)
    files = collect((folder+"/*", *extra))
    files["README.md"] = f"""# {title}

Start with the [study]({folder}/README.md). Run from this extracted directory.

    python3 verify.py
    make check
    make rebuild
    python3 verify.py

{note}

The checksums cover the distributed sources, retained data and expected outputs.
Generated files go under out/. The archive contains no Git history. Preserve
the input versions and study limitations when reporting a reproduction.

This is a local research and review packet. Rights remain with their respective
holders. No new license or permission to redistribute is granted here. The study
includes AI-assisted research, programming, checks and drafting. Human authorship,
data rights, venue disclosures and any external submission require confirmation.
""".encode()
    recipes = f".PHONY: check rebuild\ncheck rebuild:\n\t$(MAKE) -C {folder} $@\n"
    if name in ("strategic", "house"):
        recipes += "\n"+build_rule()
    files["Makefile"] = recipes.encode()
    emit_archive(name+"-replication.zip", files, out)


def emit_archive(filename, files, out):
    for k,data in files.items():
        inspect = gzip.decompress(data) if k.endswith(".gz") else data
        if PRIVATE.search(inspect):
            raise ValueError("Review content of "+k)
    files["SHA256SUMS"] = "".join(sha256(data).hexdigest()+"  "+k+"\n"
                                  for k,data in sorted(files.items())).encode()
    out.mkdir(parents=True,exist_ok=True)
    archive = out/filename
    tmp = archive.with_suffix(".tmp")
    with ZipFile(tmp,"w") as z:
        for k,data in sorted(files.items()):
            info = ZipInfo(k,(2026,12,28,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(tmp) as z:
        if z.testzip() is not None or sorted(z.namelist())!=sorted(files):
            raise ValueError("Archive verification failed")
    os.replace(tmp,archive)
    checksum = sha256(archive.read_bytes()).hexdigest()+"  "+archive.name+"\n"
    archive.with_suffix(".zip.sha256").write_text(checksum)
    print(len(files),"entries",checksum.strip())


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",choices=("strategic","veto","house"))
    parser.add_argument("--out",type=Path,default=ROOT/"dist"/"studies")
    args=parser.parse_args()
    package(args.study,args.out)

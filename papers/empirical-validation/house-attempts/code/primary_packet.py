"""Optional official-source sidecar for the archive. No network, Git or ambient caches on replay."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

import amendment_evidence
import authorities
import ballots
import chronology
import negatives
import order_inputs
import rolls
import snapshot
import sources
from compare import compare
from sources import CACHE, DATA, RAW, STUDY, digest, dump_csv, load, require, rows, write_jsonl


def inventory():
    files = {}
    for r in rows(DATA/"archive-pins.csv"):
        files["govinfo-billstatus/"+r["file"]] = r["sha256"]
    for r in rows(DATA/"survey-checks.csv"):
        key = "house-rules-surveys/"+r["survey_source_url"].split("/")[-1]
        require(files.setdefault(key, r["survey_source_sha256"]) == r["survey_source_sha256"], key)
    for r in rows(DATA/"clerk-index.csv"):
        key = "clerk/"+r["year"]+"-"+r["roll"].zfill(3)+".xml"
        files[key] = r["sha256"]
    require(len(files) == 3202, "Inventory")
    for name in files:
        require(re.fullmatch(r"(govinfo-billstatus/BILLSTATUS-11[678]-hr(?:es)?\.zip|"
                             r"house-rules-surveys/CRPT-11[678]hrpt\d+\.htm|"
                             r"clerk/\d{4}-\d{3}\.xml)", name), name)
    return files


def build(file, folder, cache):
    files = inventory()
    file.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=file.parent) as tmp:
        archive = Path(tmp)/"official.zip"
        with ZipFile(archive, "w") as target:
            for name, value in sorted(files.items()):
                path = (folder if name.startswith("clerk/") else cache)/name
                content = path.read_bytes()
                require(sha256(content).hexdigest() == value, name)
                info = ZipInfo(name, (2026, 12, 28, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                target.writestr(info, content, compress_type=ZIP_STORED if name.endswith(".zip") else ZIP_DEFLATED)
        with ZipFile(archive) as check:
            require(check.testzip() is None and sorted(check.namelist()) == sorted(files), "Archive CRC")
        archive.replace(file)
    file.with_suffix(".zip.sha256").write_text(digest(file)+"  "+file.name+"\n")
    print(len(files), "official inputs", digest(file))


def materialize(file, dest):
    allowed = inventory()
    with ZipFile(file) as package:
        require(sorted(package.namelist()) == sorted(allowed), "Unexpected members")
        for name, value in allowed.items():
            require(package.getinfo(name).file_size < 64*1024**2, "Oversize input "+name)
            blob = package.read(name)
            require(sha256(blob).hexdigest() == value, name)
            path = dest/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(blob)


def replay(folder, out, external=None):
    cache = folder/"govinfo-billstatus"
    snapshot.pins(cache, out)
    sources.extract("mixed", cache, out/"review-histories.jsonl.gz")
    snapshot.collect_hr(cache, out)
    snapshot.collect_hres(cache, out)
    snapshot.collect_clerk(folder, out)
    dump_csv(out/"paired-votes.csv", list(ballots.collect(folder/"clerk", STUDY/"results")))
    chronology.extract(cache, out/"committee-clocks.csv")
    amendment_evidence.collect(cache, out/"amendment-descriptions.jsonl.gz")
    grants = [g for g in rows(RAW/"house_special_rule_grants.csv") if g["covered_measure_type"] == "hr"]
    dump_csv(out/"survey-checks.csv", authorities.verify_survey(folder/"house-rules-surveys", grants))
    docs = folder/"resolutions"
    docs.mkdir()
    for r in load(DATA/"adopted-orders.jsonl.gz"):
        (docs/(authorities.package(r["rule_id"])+".htm")).write_bytes(r["html"].encode())
    write_jsonl(out/"adopted-orders.jsonl.gz",
                order_inputs.read(docs, cache, rows(DATA/"resolution-files.csv")))
    for f in out.iterdir():
        compare(DATA/f.name, f)
    print("Reproduced", len(list(out.iterdir())), "retained input tables from status, Clerk, surveys and order HTML")
    old = STUDY/"results"
    expected = rows(old/"negative-checks.csv")
    results = negatives.test_absence(external, cache, True, rows(out/"clerk-index.csv"))
    omitted = set() if external else {"voteview_rows", "voteview_matches", "voteview_source", "voteview_sha256"}
    require(len(expected) == len(results) == 12, "Negative coverage")
    for observed, target in zip(results, expected, strict=True):
        require({k: str(v) for k,v in observed.items()} ==
                {k: v for k,v in target.items() if k not in omitted}, target["bill_id"])
    print("Matched 12 raw absence checks", "including external index" if external else "on official sources")
    if external:
        combined = out/"linked"
        combined.mkdir()
        votes = rolls.audit(DATA, combined)
        rolls.compare_index(DATA, external/"voteview", combined, votes)
        for f in combined.iterdir():
            compare(old/f.name, f)
        print("Reproduced Clerk and Voteview comparison")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--create-from", type=Path, help="Folder containing clerk/ with the pinned XML")
    parser.add_argument("--cache-parent", type=Path, default=CACHE.parent)
    parser.add_argument("--check", action="store_true", help="Verify and replay the archival inputs")
    parser.add_argument("--external", type=Path, help="Optional folder with licensed voteview/H116.csv etc.")
    args = parser.parse_args()
    if args.create_from:
        build(args.archive, args.create_from, args.cache_parent)
    if args.check:
        with TemporaryDirectory() as root:
            p = Path(root)
            materialize(args.archive, p)
            out = p/"replay"
            out.mkdir()
            replay(p, out, args.external)
    elif not args.create_from:
        parser.error("Supply --check or --create-from")

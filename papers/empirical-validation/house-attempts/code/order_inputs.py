"""Preserve public House resolutions for offline replay and identify accompanying reports."""
from __future__ import annotations

import argparse
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from additional_rules import scan
from authorities import extract_orders, package
from sources import CACHE, DATA, YEARS, digest, dump_csv, load, require, rows, write_jsonl


def read(folder, cache, inventory):
    with ExitStack() as stack:
        archives = {c: stack.enter_context(ZipFile(cache/f"BILLSTATUS-{c}-hres.zip")) for c in YEARS}
        for r in inventory:
            key = r["rule_id"]
            c, _, n = key.split("-")
            path = folder/(package(key) + ".htm")
            xml = archives[c].read(f"BILLSTATUS-{c}hres{n}.xml")
            require(sha256(xml).hexdigest() == r["xml_sha256"] and digest(path) == r["file_sha256"], key)
            citations = [x.text for x in ET.fromstring(xml).findall("bill/committeeReports/committeeReport/citation")]
            yield dict(rule_id=key, citations=citations, source=r["source"], html=path.read_bytes().decode())


def check(data, archive):
    inventory = {r["rule_id"]: r for r in rows(data/"resolution-files.csv")}
    seen = set()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for r in load(archive):
            key = r["rule_id"]
            info = inventory[key]
            require(key not in seen and key[:3] in YEARS and re.fullmatch(r"\d{3}-hres-\d+", key), key)
            seen.add(key)
            name = package(key) + ".htm"
            require(r["source"] == info["source"] and info["source"].endswith("/"+name), key)
            path = folder/name
            path.write_bytes(r["html"].encode())
            require(digest(path) == info["file_sha256"], key)
        require(seen == set(inventory) and len(seen) == 618, "Adopted order inventory")
        extract_orders(folder, folder)
        dump_csv(folder/"order-mentions.csv", scan(folder))
        for name in ("resolution-files", "verified-authorities", "reverse-mentions", "order-mentions"):
            require((folder/(name+".csv")).read_bytes() == (data/(name+".csv")).read_bytes(), name)
    print("Reproduced 618 order texts, 537 operative links and both reverse scans")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, help="Directory of GovInfo resolution files")
    p.add_argument("--cache", type=Path, default=CACHE)
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--archive", type=Path)
    args = p.parse_args()
    file = args.archive or args.data/"adopted-orders.jsonl.gz"
    if args.collect:
        write_jsonl(file, read(args.collect, args.cache, rows(args.data/"resolution-files.csv")))
    check(args.data, file)

"""Collect public House engrossments for the dated text readback. Skip files already present."""

from __future__ import annotations

import argparse
import shutil
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from primary import LOCATOR
from sources import STUDY, require, rows


class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # GovInfo missing-document redirects do not contain a bill.


def retrieve(path, url, enabled):
    if path.is_file():
        return True
    if not enabled:
        return False
    request = urllib.request.Request(
        url, headers={"User-Agent": "CongressInstitutionalStudy/1.0 (public floor files)"}
    )
    for attempt in range(3):
        time.sleep(1.1)
        try:
            with urllib.request.build_opener(Direct).open(request, timeout=45) as stream:
                body = stream.read()
            if path.suffix == ".pdf" and not body.startswith(b"%PDF"):
                return False
            if path.suffix == ".xml" and b"<floorschedule " not in body[:200]:
                return False
            with path.open("xb") as file:
                file.write(body)
            return True
        except urllib.error.HTTPError as exc:
            if exc.code in (301, 302, 404):
                return False
            if exc.code in (401, 403):
                raise
            if exc.code == 429:
                time.sleep(90)
        except (TimeoutError, urllib.error.URLError):
            pass
        time.sleep(6 * 2**attempt)
    return False


def packages():
    for r in rows(STUDY / "results/ledger.csv"):
        if r["phase"] != "passage" or r["path"] != "suspension" or r["outcome"] != "passed":
            continue
        name = "BILLS-" + r["bill_id"].replace("-", "") + "eh"
        require(r["publication"] in (name, "unlinked:Engrossed in House"), name)
        yield name


def fetch(folder, name, delay):
    file = folder / (name + ".htm")
    if file.exists():
        return "present", name
    url = f"{LOCATOR}{name}/html/{file.name}"
    request = urllib.request.Request(url, headers={"User-Agent": "CongressInstitutionalStudy/1.0 (bill text)"})
    for n in range(3):
        if shutil.disk_usage(folder).free < 512 * 1024**2:
            raise RuntimeError("Insufficient free space for collection")
        time.sleep(delay)
        try:
            with urllib.request.build_opener(Direct).open(request, timeout=60) as resp:
                body = resp.read()
            if b"Be it enacted" not in body:
                return "review", name
            with file.open("xb") as stream:
                stream.write(body)
            return "retrieved", name
        except urllib.error.HTTPError as error:
            if error.code in (301, 302, 404):
                return "redirect_or_absent", name
            if error.code in (401, 403):
                raise
            if error.code == 429:
                time.sleep(max(90, int(error.headers.get("Retry-After", "0"))))
        except (TimeoutError, urllib.error.URLError):
            pass
        time.sleep(5 * 2**n)
    return "unavailable", name


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path, help="Directory of cached Record and BILLS files")
    p.add_argument("--delay", type=float, default=1.25, help="Pause between requests per worker")
    p.add_argument("--workers", type=int, choices=[1, 2], default=2)
    args = p.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    inputs = list(packages())
    require(len(set(inputs)) == len(inputs) == 1778, "Coverage changed")
    with ThreadPoolExecutor(args.workers) as pool:
        for status, item in pool.map(lambda name: fetch(args.folder, name, args.delay), inputs):
            print(status, item, flush=True)
    # Three GPO HTML files end before the House attestation. Obtain the
    # printed edition so the analysis never compares a partial passage.
    for name in inputs:
        html_file = args.folder / (name + ".htm")
        require(html_file.exists(), ("missing edition", name))
        if b"Passed the House" not in html_file.read_bytes():
            pdf_file = html_file.with_suffix(".pdf")
            require(retrieve(pdf_file, f"{LOCATOR}{name}/pdf/{pdf_file.name}", True), name)

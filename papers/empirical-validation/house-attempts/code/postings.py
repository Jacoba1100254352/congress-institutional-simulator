"""Cross-read selected Record printings with week-specific House floor files."""

from __future__ import annotations

import argparse
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from engrossments import retrieve
from primary import LOCATOR
from printing import DEST, flags
from sources import digest, dump_csv, load, require, rows

HOUSE = "https://docs.house.gov"
SCHEDULE = HOUSE + "/floor/Download.aspx?file=/billsthisweek/{0}/{0}.xml"


def select(week, group, folder, fetch):
    stamp = week.strftime("%Y%m%d")
    url = SCHEDULE.format(stamp)
    schedule = folder / (stamp + ".xml")
    present = retrieve(schedule, url, fetch)
    doc = ET.parse(schedule).getroot() if present else None
    matches, categories = defaultdict(list), {}
    if present:
        require(doc.get("week-date") == str(week), week)
        for block in doc.iter("category"):
            for item in block.iter("floor-item"):
                categories[item] = block.get("type", "")
                label = item.findtext("legis-num", "").strip()
                num = re.fullmatch(r"H\s*\.?R\.?\s*(\d+)", label, re.I)
                if num:
                    matches[doc.get("congress-num") + "-hr-" + str(int(num[1]))].append(item)
                elif item.get("id") == "406809" and label == "H.R. _":
                    require(
                        stamp == "20211025"
                        and item.findtext("floor-text")
                        == "Further Surface Transportation Extension Act of 2021",
                        "Title-only lead",
                    )
                    matches["117-hr-5763"].append(item)
                elif item.get("id") == "407841" and label == "H.R. __":
                    require(
                        stamp == "20230925"
                        and item.findtext("floor-text")
                        == "Continuing Appropriations Act, 2024 and Other Extensions Act",
                        "Title-only lead",
                    )
                    matches["118-hr-5860"].append(item)
    for q in group:
        b = q["bill_id"]
        base = dict(
            **q,
            week=week.isoformat(),
            schedule=url,
            schedule_sha256=digest(schedule) if present else "",
            floor_id="",
            category="",
            identifier="",
            label="",
            published="",
            updated="",
            notes="",
            listed="",
            document="",
            added="",
            pdf_sha256="",
            status="no_schedule" if not present else "not_listed",
        )
        if not matches[b]:
            yield base
            continue
        # A bill can also be listed that week for a different motion under
        # a special rule. Keep generic postings when no suspension item
        # exists. Preserve the category as a check on the interpretation.
        suspended = [item for item in matches[b] if "suspension" in categories[item].lower()]
        for item in suspended or matches[b]:
            updates = item.findall("updates/update-date")
            row = dict(
                base,
                floor_id=item.get("id"),
                category=categories[item],
                identifier=item.findtext("legis-num"),
                label=" ".join(item.findtext("floor-text", "").split()),
                published=item.get("publish-date"),
                updated="|".join(k.get("publish-date", "") for k in updates),
                notes="|".join(k.findtext("explanatory-notes", "") for k in updates),
            )
            pdf = [x for x in item.findall("files/file") if x.get("doc-type", "").upper() == "PDF"]
            if not pdf:
                yield dict(row, status="missing_pdf_link")
            for x in pdf:
                parsed = urllib.parse.urlparse(x.get("doc-url"))
                require(".." not in parsed.path and not parsed.query, b)
                if parsed.hostname == "www.congress.gov":
                    # The listed publication name identifies a GPO edition.
                    pkg = Path(parsed.path).stem
                    require(re.fullmatch("BILLS-" + b.replace("-", "") + r"(ih|rh|eh)", pkg), (b, pkg))
                    remote = f"{LOCATOR}{pkg}/pdf/{pkg}.pdf"
                else:
                    require(
                        parsed.hostname in (None, "docs.house.gov")
                        and parsed.path.startswith("/billsthisweek/"),
                        (b, x.get("doc-url")),
                    )
                    remote = HOUSE + urllib.parse.quote(parsed.path, safe="/%")
                file = folder / Path(remote).name
                found = retrieve(file, remote, fetch)
                yield dict(
                    row,
                    listed=x.get("doc-url"),
                    document=remote,
                    added=x.get("add-date", ""),
                    pdf_sha256=digest(file) if found else "",
                    status="available" if found else "unavailable",
                )


def inventory(directory, entries, fetch):
    weeks = defaultdict(list)
    for record in entries:
        d = date.fromisoformat(record["record_date"])
        weeks[d - timedelta(days=d.weekday())].append(record)
    for week, subset in sorted(weeks.items()):
        for m in select(week, subset, directory, fetch):
            if fetch:
                print(week, m["bill_id"], m["status"], flush=True)
            yield m


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--fetch", action="store_true", help="Retrieve public schedules and PDFs")
    cli.add_argument("--flags", type=Path)
    cli.add_argument("--out", type=Path, default=DEST / "postings.csv")
    args = cli.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    picked = (
        rows(args.flags)
        if args.flags
        else list(
            flags(load(DEST / "motions.jsonl.gz"), {e["bill_id"]: e for e in load(DEST / "engrossed.jsonl.gz")})
        )
    )
    found = list(inventory(args.folder, picked, args.fetch))
    require({x["key"] for x in found} == {x["key"] for x in picked}, "Selected motions")
    names = {x["document"] for x in found if x["document"]}
    require(len({Path(n).name for n in names}) == len(names), "Nonunique filenames")
    dump_csv(args.out, found)

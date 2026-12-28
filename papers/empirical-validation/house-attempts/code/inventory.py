"""Enumerate House sections by issue, independently of the original bill search."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from record_evidence import pages
from sources import DATA, digest, dump_csv, require, rows

CLOSE = "CREC-2025-01-03-v170"
COVERAGE = DATA / "coverage"
VOLUME = re.compile(r"\bVol\.\s*(\d{3})\b.*?\bNo\.\s*(\d+)", re.I)
HPAGE = re.compile(r"(?<!\w)H\s*(\d{1,5})\b")
NOT_SITTING = re.compile(r"the house (?:was not in session|did not (?:meet|sit)|was not scheduled to meet)", re.I)
# Additional books containing conference reports, legislative text or statements.
# Continued proceedings are detected separately and remain in records/.
INSERTS = {"2019-02-13": 2, "2019-12-09": 2, "2019-12-17": 3, "2020-12-03": 2,
           "2020-12-21": 4, "2021-12-07": 2, "2022-03-09": 4, "2022-12-08": 3,
           "2023-12-06": 2, "2024-03-22": 2}
EXTRA_METADATA = {
    "2019-01-18", "2019-12-18", "2020-01-27", "2020-12-24", "2021-02-08",
    "2022-01-03-v168", "2022-03-11", "2023-05-31-i93", "2023-11-14", "2025-01-03-v170",
} | INSERTS.keys()
# Opening day was printed as the second part. The referenced article PDF
# spans the entire one-page sitting, including adjournment.
HOUSE_FILE = {"CREC-2022-01-03-v168": "CREC-2022-01-03-pt2-PgH1-4.pdf"}
SHARED = {"CREC-2022-05-11-i79": "CREC-2022-05-11-i80", "CREC-2022-05-19-i87": "CREC-2022-05-19-i86",
          "CREC-2022-11-30-i185": "CREC-2022-11-30-i184", "CREC-2023-05-31-i94": "CREC-2023-05-31-i93",
          "CREC-2023-11-14-i189": "CREC-2023-11-14", "CREC-2024-04-15-i65": "CREC-2024-04-15-i64"}
# Catalog page extents omit the final compliance tables or the range leaf.
EXTENTS = {"CREC-2021-12-07": (7459, 7464), "CREC-2022-03-09": (3214, 3215),
           "CREC-2023-12-06": (6716, 6718)}


def catalogs(folder):
    listing, issues = [], set()
    for year in range(2019, 2025):
        file = folder / f"CREC_{year}_sitemap.xml"
        links = ET.parse(file).findall(".//{*}loc")
        packages = {u.text.rsplit("/", 1)[-1] for u in links}
        require(all(re.fullmatch(rf"CREC-{year}-\d\d-\d\d(?:-[iv]\d+)?", p) for p in packages), year)
        listing.append(dict(year=year, packages=len(packages), sha256=digest(file),
                            source="https://www.govinfo.gov/sitemap/" + file.name))
        issues.update(packages)
    return listing, issues


def enumerate_issues(folder):
    listing, issues = catalogs(folder)
    original = {r["package"] for r in rows(DATA / "record-days.csv")}
    # Vol. 170 no. 197 lies after the calendar-year inventory. Restrict
    # January extensions to the end of the 118th.
    planned = sorted((issues | original | {"CREC-2025-01-02", CLOSE})
                     - {"CREC-2019-01-02", "CREC-2019-01-03-v164"})
    return listing, [dict(package=p, sitemap=int(p in issues), original_edition=int(p in original),
                          final_sitting=int(p == CLOSE)) for p in planned]


def metadata(folder, package):
    f = folder / (package + ".mods")
    root = ET.parse(f)
    head = root.findtext("./{*}titleInfo/{*}partNumber")
    v = VOLUME.search(head)
    require(v, (package, head))
    spans = [(e.findtext("{*}start"), e.findtext("{*}end")) for e in root.findall("./{*}part/{*}extent")]
    house = [(int(a[1:]), int(b[1:])) for a, b in spans if a and a.startswith("H")]
    require(len(house) <= 1, (package, house))
    first, last = house[0] if house else ("", "")
    return dict(package=package, volume=int(v[1]), issue=int(v[2]), first=first, last=last,
                source=f"https://www.govinfo.gov/metadata/pkg/{package}/mods.xml", sha256=digest(f))


def edition_number(package, body, part):
    day = date.fromisoformat(package[5:15])
    vol = int(package[17:]) if "-v" in package else (
        day.year - 1854 - int(day.month == 1 and day.day < 3))
    head = " ".join(body[:2500].split())
    v = VOLUME.search(head)
    if v and part != "dailydigest":
        require(int(v[1]) == vol, ("Volume", package, v[1], vol))
        return vol, int(v[2])
    return vol, ""


def numbers(body, section):
    if section == "dailydigest":
        return []
    found = []
    for i, p in enumerate(body.split("\f")):
        if not p.strip():
            continue
        if i and not re.search(r"CONGRESSIONAL RECORD.{1,8}HOUSE\b", p[:140]):
            continue
        label = HPAGE.search(p[:800])
        if label:
            found.append(int(label[1]))
    return found


def parts(evidence, package, cached):
    section = "house"
    insert = False
    while True:
        folder = "inserts" if insert else "records"
        path = evidence / folder / f"{package}-{section}.pdf"
        if section == "house" and not path.exists():
            section = "dailydigest"
            path = evidence / folder / f"{package}-{section}.pdf"
        if not path.exists():
            yield None, section, None, None
            return
        raw = pages(path, False, cached)
        yield path, section, raw, folder
        if section == "dailydigest":
            return
        next_part = 2 if section == "house" else 1 + int(section[2:])
        insert = next_part <= INSERTS.get(package[5:], 1)
        if not insert and "incomplete record of house proceedings" not in " ".join(raw.lower().split()):
            return
        section = "bk" + str(next_part)


def inventory(evidence, collected, cached):
    sources, coverage, missing, catalog = [], defaultdict(Counter), [], []
    for entry in collected:
        pkg = entry["package"]
        meta = None
        for file, part, raw, folder in parts(evidence, pkg, cached):
            if file is None:
                missing.append((pkg, part))
                break
            if not meta and (part == "dailydigest" or pkg[5:] in EXTRA_METADATA):
                if (evidence / "catalog" / (pkg + ".mods")).is_file():
                    meta = metadata(evidence / "catalog", pkg)
                    catalog.append(meta)
                else:
                    missing.append((pkg, "metadata"))
            ns = numbers(raw, part)
            vol, issue = edition_number(pkg, raw, part)
            if meta:
                require(vol == meta["volume"] and issue in (meta["issue"], ""), (pkg, part, issue, meta))
                issue = meta["issue"]
            coverage[vol].update(ns)
            digest_day = ""
            if part == "dailydigest":
                plain = " ".join(raw.split())
                digest_day = "stated" if NOT_SITTING.search(plain) else "review"
                if "The House was not in season today." in plain and pkg == "CREC-2021-07-31":
                    digest_day = "season_typo"
                if pkg in SHARED:
                    digest_day = "see_" + SHARED[pkg]
            source_name = HOUSE_FILE.get(pkg, file.name)
            sources.append(dict(**entry, book=part, folder=folder, volume=vol, issue=issue,
                                congress=116+(vol-165)//2, first=min(ns) if ns else "",
                                last=max(ns) if ns else "", H_pages=len(ns), digest_no_sitting=digest_day,
                                source=f"https://www.govinfo.gov/content/pkg/{pkg}/pdf/{source_name}",
                                sha256=digest(file), text_sha256=sha256(raw.encode()).hexdigest()))
    return sources, coverage, missing, catalog


def gaps(items, stop):
    result = []
    for n in sorted(set(range(1, stop+1))-set(items)):
        if not result or result[-1][1] != n-1:
            result.append([n, n])
        else:
            result[-1][1] = n
    return result


def inspect(sources, coverage, missing, catalog):
    print("Missing", len(missing), missing[:4], "books", Counter(r["book"] for r in sources))
    checks = [r["package"] for r in sources if r["digest_no_sitting"] == "review" or
              not r["issue"] or (r["book"] != "dailydigest" and not r["H_pages"])]
    print("Check digest or cover", len(checks), checks[:10])
    by_issue = defaultdict(list)
    ids = defaultdict(set)
    for r in sources:
        by_issue[r["package"]].append(r)
        ids[r["volume"]].add(r["issue"])
    for m in catalog:
        spans = by_issue[m["package"]]
        extent = EXTENTS.get(m["package"], (m["last"], m["last"]))
        if m["first"] != spans[0]["first"] or (m["last"], spans[-1]["last"]) != extent:
            checks.append(m["package"])
            print("Span check", m["package"], m["first"], m["last"], spans[0]["first"], spans[-1]["last"])
    problems, summaries = [], []
    for v, c in sorted(coverage.items()):
        if not c:
            continue
        ix = sorted(set(ids[v])-{""})
        holes = gaps(c, max(c))
        large = [(a, b) for a, b in holes if a != b or a % 2]
        repeats = [n for n, count in c.items() if count > 1]
        parts = [s for s in sources if s["volume"] == v]
        packages = len({s["package"] for s in parts})
        print(v, "issues", len(ix), packages, max(ix), "absent", gaps(ix, max(ix))[:4],
              "pages", len(c), max(c), len(holes), "other gaps", large[:6], "overlap", repeats[:3])
        for a, b in holes:
            before = [s for s in parts if s["last"] and s["last"] <= a]
            after = [s for s in parts if s["first"] and s["first"] > b]
            inside = [s for s in parts if s["first"] and s["first"] < a and b < s["last"]]
            problems.append(dict(volume=v, first=a, last=b, count=b-a+1,
                                 within_section=inside[0]["package"] if inside else "",
                                 preceding=before[-1]["package"] if before else "",
                                 following=after[0]["package"] if after else ""))
        summaries.append(dict(volume=v, issues=packages, unique_numbers=len(ix), final_number=max(ix),
                              no_house=sum(s["book"] == "dailydigest" for s in parts),
                              main=sum(s["book"] == "house" for s in parts),
                              continuation=sum(s["folder"] == "records" and s["book"].startswith("bk") for s in parts),
                              insert=sum(s["folder"] == "inserts" for s in parts),
                              distinct_H=len(c), last_H=max(c), repeated_H=len(repeats), unobserved_H=max(c)-len(c)))
    return checks, problems, summaries


def validate(checks, problems, summaries, missing, sources):
    require(not checks and not missing, ("Unavailable daily issues", checks, missing))
    for r in summaries:
        require(r["unique_numbers"] == r["issues"] == r["final_number"] and not r["repeated_H"], r)
    require({r["volume"] for r in summaries} == set(range(165, 171)), "volumes")
    for r in problems:
        require((r["count"] == 1 and r["first"] % 2 == 0) or
                (r["volume"], r["first"], r["last"]) in
                {(165, 11485, 12112), (166, 8852, 9148), (168, 3216, 3708)}, r)
    prior = {(x["package"], x["book"]): x["sha256"] for x in rows(DATA / "record-days.csv")}
    current = {(x["package"], x["book"]): x["sha256"] for x in sources}
    require(all(current.get(k) == h for k, h in prior.items()), "Prior source change")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("evidence", type=Path)
    p.add_argument("--out", type=Path, default=COVERAGE)
    p.add_argument("--local-text", action="store_true")
    args = p.parse_args()
    if args.local_text:
        require(args.out.resolve() != COVERAGE.resolve(), "Use scratch output")
    listings, planned = enumerate_issues(args.evidence / "catalog")
    data, pages_by_volume, absent, metadata_rows = inventory(args.evidence, planned, args.local_text)
    review, breaks, summary = inspect(data, pages_by_volume, absent, metadata_rows)
    if not args.local_text:
        validate(review, breaks, summary, absent, data)
    for name, table in (("sitemap-pins", listings), ("issue-inventory", data), ("issue-metadata", metadata_rows),
                        ("pagination", breaks), ("volumes", summary)):
        dump_csv(args.out / (name + ".csv"), table)

"""For the preidentified returns separate position switches from participation."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

from reading import by, group
from sources import DATA, STUDY, digest, dump_csv, require, rows

VOTES = {"Yea": "yea", "Aye": "yea", "Nay": "nay", "No": "nay", "Present": "present",
         "Not Voting": "not_voting"}
STATES = ("yea", "nay", "present", "not_voting", "unlisted")


def positions(path, vote):
    require(digest(path) == vote["sha256"], vote["vote_id"])
    xml = ET.fromstring(path.read_bytes())
    result = {}
    for ballot in xml.iter("recorded-vote"):
        ident = ballot.find("legislator").get("name-id")
        require(ident and ident not in result, "Missing or duplicate person identifier")
        result[ident] = VOTES[ballot.findtext("vote")]
    verify(Counter(result.values()), vote)
    return result


def verify(count, vote):
    require((count["yea"], count["nay"], count["present"]) ==
            tuple(int(vote[f]) for f in ("yes", "no", "present")), vote["vote_id"])


def transitions(a, b):
    return Counter((a.get(i, "unlisted"), b.get(i, "unlisted")) for i in a.keys() | b.keys())


def collect(path, base):
    index = by(rows(base/"roll-crosswalk.csv"), "vote_id")
    ledger = by(rows(base/"ledger.csv"), "key")
    for r in rows(base/"failures.csv"):
        if r["returned"] != "1":
            continue
        i, j = (ledger[r[f]]["bill_roll"] for f in ("failure_key", "next_key"))
        counts = transitions(positions(path/(i+".xml"), index[i]), positions(path/(j+".xml"), index[j]))
        for x, y in product(STATES, repeat=2):
            yield dict(bill_id=r["bill_id"], initial_roll=i, return_roll=j, initial=x, later=y,
                       people=counts[x,y], initial_sha256=index[i]["sha256"], return_sha256=index[j]["sha256"])


def summarize(n):
    def movements(start, end):
        return sum(n[x,y] for x in start for y in end)
    lost = movements(["yea"], STATES[2:])
    new = movements(STATES[2:], ["yea"])
    return dict(yea_both=n["yea","yea"], nay_both=n["nay","nay"],
                to_yea=n["nay","yea"], to_nay=n["yea","nay"],
                new_yea=new, lost_yea=lost, net_switch=n["nay","yea"]-n["yea","nay"],
                net_participation=new-lost, binary_both=movements(STATES[:2], STATES[:2]))


def analyze(base, out, matrix):
    q = by(rows(out/"reading.csv"), "key")
    index = by(rows(base/"roll-crosswalk.csv"), "vote_id")
    records = rows(base/"failures.csv")
    require({r["failure_key"] for r in records} == {k for k, x in q.items() if x["outcome"] == "failed"}
            and len(records) == 23, "Failure set")
    by_bill = group(rows(matrix), "bill_id")
    require({r["bill_id"] for r in records if r["returned"] == "1"} == set(by_bill) and
            len(by_bill) == 8, "Matched pairs")
    ret = []
    failures = []
    for r in records:
        bill = r["bill_id"]
        x = q[r["failure_key"]]
        i = x["bill_roll"]
        initial = index[i]
        a, b = int(x["direct_yes"]), int(x["direct_no"])
        require(x["phase"] == "passage" and x["subject"] == bill and not a >= 2*b
                and (x["threshold"] == "two_thirds" or a <= b), i)
        failures.append(dict(bill_id=bill, roll=i, day=r["date"], path=x["path"], threshold=x["threshold"],
                             yea=a, nay=b, meets_majority=int(a>b), meets_two_thirds=int(a>=2*b),
                             returned=r["returned"], source=initial["source"]))
        if r["returned"] != "1":
            require(not x["next_passage_key"], i)
            continue
        require(x["next_passage_key"] == r["next_key"], i)
        y = q[r["next_key"]]
        j = y["bill_roll"]
        later = index[j]
        c, d = int(y["direct_yes"]), int(y["direct_no"])
        require(y["subject"] == bill and x["path"] == "suspension" and y["path"] == "special"
                and y["amendment_opportunity"] == "closed" and y["outcome"] == "passed" and c>d, j)
        cells = by_bill[bill]
        require(len(cells) == len(STATES)**2 and all(
            (v["initial_roll"], v["return_roll"], v["initial_sha256"], v["return_sha256"]) ==
            (i, j, initial["sha256"], later["sha256"]) for v in cells), bill)
        n = {(v["initial"],v["later"]):int(v["people"]) for v in cells}
        require(n.keys() == set(product(STATES, repeat=2)) and min(n.values()) >= 0 and
                n["unlisted","unlisted"] == 0, bill)
        verify({s:sum(n[s,t] for t in STATES) for s in STATES}, initial)
        verify({s:sum(n[t,s] for t in STATES) for s in STATES}, later)
        detail = summarize(n)
        require(detail["net_switch"]+detail["net_participation"] == c-a, bill)
        ret.append(dict(bill_id=bill, initial=i, later=j, first_day=x["end_day"], second_day=y["end_day"],
                        first_yea=a, first_nay=b, second_yea=c, second_nay=d, change_yea=c-a,
                        initial_majority=int(a>b), later_two_thirds=int(c>=2*d), **detail,
                        text=x["comparison_results"], first_source=initial["source"], second_source=later["source"]))
    dump_csv(out/"defeat-tallies.csv", failures)
    dump_csv(out/"return-ballots.csv", ret)
    print("Defeats above half", sum(x["meets_majority"] for x in failures), "of", len(failures),
          "returns clearing two thirds", sum(x["later_two_thirds"] for x in ret), "of", len(ret))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, help="Directory of Clerk XML files")
    p.add_argument("--base", type=Path, default=STUDY/"results")
    p.add_argument("--out", type=Path, default=STUDY/"corrected")
    p.add_argument("--matrix", type=Path, default=DATA/"paired-votes.csv")
    args = p.parse_args()
    if args.collect:
        dump_csv(args.matrix, list(collect(args.collect, args.base)))
    analyze(args.base, args.out, args.matrix)

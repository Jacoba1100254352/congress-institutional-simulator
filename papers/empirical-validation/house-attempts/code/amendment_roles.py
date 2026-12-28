"""Recover amendment mechanisms separately from date matches and passage procedures."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re

from record_evidence import pages, pkg
from sources import DATA, STUDY, digest, dump_csv, load, order, require, rows

# Printed pages checked when the status clock, amendment labels or form of
# immediate return could give misleading evidence on amendment opportunities.
ANCHORS={
    "116-hamdt-48":("2019-02-27",26,"H2262","H.R. 8, back to the House"),
    "116-hamdt-503":("2019-06-26",26,"H5196","H.R. 3351, back to the House"),
    "116-hamdt-603":("2019-07-24",104,"H7350","H.R. 3239, back to the House"),
    "116-hamdt-725":("2019-12-19",71,"H12283","H.R. 5377, back to the House"),
    "116-hamdt-812":("2020-03-05",12,"H1518","H.R. 1140, back to the House"),
    "116-hamdt-830":("2020-07-01",54,"H3038","H.R. 2, back to the House"),
    "116-hamdt-882":("2020-09-16",44,"H4474","H.R. 2574, back to the House"),
    "116-hamdt-605":("2019-07-25",60,"H7440","Amend the title so as to read"),
    "116-hamdt-814":("2020-03-11",47,"H1637","Amend the title so as to read"),
    "118-hamdt-1225":("2024-09-25",56,"H5806","amendment to the title of H.R. 8205"),
    "116-hamdt-858":("2020-07-29",15,"H3897","Rules Committee Print 116–58 is adopted"),
    "116-hamdt-859":("2020-07-30",10,"H3994","Rules Committee Print 116–60, modified by"),
    "117-hamdt-315":("2022-09-15",14,"H7858","amendments en bloc printed in part E of House Report 117–464"),
    "117-hamdt-317":("2022-09-15",4,"H7848","Oversight and Reform, printed in the bill, is adopted"),
    "118-hamdt-173":("2023-05-10",16,"H2192","I offer an amendment to the resolution"),
    "118-hr-2925":("2024-05-01",44,"H2816","So the motion to recommit was agreed to"),
}


def collect(folder, dest):
    records=[]
    for ident,(d,i,h,s) in ANCHORS.items():
        book=pkg(d)
        path=folder/(book+"-house.pdf")
        t=pages(path,False).split("\f")[i-1]
        norm=" ".join(t.replace("-\n","").split())
        require(h in norm[:180] and s in norm,(ident,h))
        if "back to the House" in s:
            require("instructions of the House" in norm and "motion to recommit" in norm,ident)
        records.append(dict(identifier=ident,day=d,printed=h,pdf_page=i,
                            source=f"https://www.govinfo.gov/content/pkg/{book}/pdf/{path.name}#page={i}",
                            sha256=digest(path)))
    dump_csv(dest,records)


def mechanism(r, description, order_row):
    text=description["description"]
    if "instructions of the house" in text.lower() and "motion to recommit" in text.lower():
        return "instructions"
    if text.startswith("An amendment to change the title"):
        return "title"
    if (description["sponsors"]==["rules"] or text.startswith("Pursuant to the provisions of H.")):
        require("adopted" in text and order_row["automatic_text_signal"]=="1",r["hamdt_id"])
        return "rule_effect"
    if order_row["amendment_opportunity"]=="consent_terms_only":
        require("without objection" in r["latest_action"],r)
        return "consent"
    if ("en bloc" in text.lower() or text.startswith("An amendment comprised of the following amendments")):
        return "en_bloc"
    return "member"


def disposition(r, assigned):
    action=r["latest_action"]
    if assigned=="rule_effect":
        return "ordered_adopted"
    if "withdrawn" in action:
        return "withdrawn"
    if "The Chair sustained the point of order." in action:
        return "ruled_out"
    require(r["last_result"] in {"agreed","failed"},r)
    return r["last_result"]


def derive(data, base, out):
    described={r["hamdt_id"]:r for r in load(data/"amendment-descriptions.jsonl.gz")}
    index={r["key"]:r for r in rows(out/"ledger.csv")}
    links=rows(base/"amendment-links.csv")
    require(len(links)==len(described)==2433 and {r["hamdt_id"] for r in links}==set(described),"Amendment set")
    rules={(r["bill_id"],r["rule_id"]):r for r in rows(data/"verified-authorities.csv") if r["purpose"]=="passage"}
    extras={(r["candidate"],r["rule_id"]):r for r in rows(out/"additional-orders.csv") if r["role"].startswith("further")}
    papers={r["rule_id"]:r for r in rows(data/"resolution-files.csv")}
    reports={r["identifier"]:r for r in rows(data/"amendment-locators.csv")}
    require(set(reports)==set(ANCHORS),"Pages")
    for i,(day,j,h,_) in ANCHORS.items():
        r=reports[i]
        require((r["day"],int(r["pdf_page"]),r["printed"])==(day,j,h),i)
    rolls=defaultdict(list)
    for v in rows(out/"amendment-rolls.csv"):
        rolls[v["hamdt_id"]].append(v["roll"])
    c={(r["year"]+"-"+r["roll"].zfill(3)):r for r in rows(data/"clerk-index.csv")}
    actions={r["actual_subject"]:r for r in rows(base/"roll-crosswalk.csv")
             if r["group"]=="recommit" and r["success"]=="1"}
    require(len(actions)==8 and actions["118-hr-2925"]["vote_id"]=="2024-175","Recommitment count")
    body={r["key"]:r for r in rows(data/"unrecorded-checks.csv")}
    results=[]
    for r in links:
        i,b=r["hamdt_id"],r["bill_id"]
        d=described[i]
        key=r["candidate_keys"]
        if not key:
            require(i in ("116-hamdt-858","116-hamdt-859") and r["basis"]=="missing_date",i)
            matches=[j for j,t in index.items() if t["bill_id"]==b and t["phase"]=="passage"]
            require(len(matches)==1 and reports[i]["day"]==index[matches[0]]["start_day"],i)
            key=matches[0]
        t=index[key]
        require(b==d["bill_id"]==t["bill_id"] and d["xml_sha256"]==t["xml_sha256"],i)
        kind=mechanism(r,d,t)
        right=t["amendment_opportunity"]
        require(t["phase"]=="passage" and t["path"]!="suspension",key)
        if right=="closed":
            require(kind in ("rule_effect","instructions","title"),i)
        chan=rule=sec=source=linked_vote=""
        anchor=reports.get(i,{})
        if kind=="rule_effect":
            m=re.search(r"H\.\s*Res\.?\s*(\d+)",d["description"],re.I)
            rule=b[:3]+"-hres-"+m[1] if m else t["rule_ids"]
            if (b,rule) in extras:
                a=extras[b,rule]
                require(a["attached_key"]==key,(b,rule))
                sec=a["clauses"]
                chan="additional_order"
            else:
                a=rules[b,rule]
                require(rule in t["rule_ids"].split("|") and int(a["automatic_text_signal"]),i)
                sec=a["clause"]
                chan="passage_order"
            if not m:
                require(i in ("116-hamdt-219","116-hamdt-264") and
                        "recommended by the Committee" in a["operative_excerpt"],i)
            if i=="118-hamdt-173":
                # The Roy amendment to H.Res.383 and the adoption of that
                # resolution are different votes. Neither is a direct vote on H.R.2.
                require(rule=="118-hres-383" and c["2023-206"]["subject"]==rule and
                        c["2023-206"]["question"]=="On Agreeing to the Amendment" and
                        papers[rule]["adoption_roll"]=="2023-207",i)
                sec="1|3"
                linked_vote="2023-206"
            source=papers[rule]["source"]
            require(not rolls[i],i)
        elif kind=="instructions":
            a=actions[b]
            linked_vote=a["vote_id"]
            require(a["decision_day"]==anchor["day"]==r["last_day"] and "Instructions" in a["question"]
                    and int(t["bill_roll"][-3:])==int(linked_vote[-3:])+1,i)
            chan="recommit_and_report"
            source=a["source"]
        elif kind=="title":
            require(r["basis"]=="outside_clocks" and r["last_day"]==anchor["day"]==t["end_day"]
                    and r["last_time"]>t["end_time"],i)
            chan="after_passage"
        elif kind=="consent":
            chan="without_objection"
            source=body[key]["subject"]
        else:
            require(right in ("structured","subsequent_order|structured","modified_open"),key)
            chan="floor_amendment"
        results.append(dict(bill_id=b,hamdt_id=i,key=key,window=r["basis"],opportunity=right,
                            mechanism=kind,channel=chan,disposition=disposition(r,kind),last_action_result=r["last_result"],
                            last_day=r["last_day"],last_time=r["last_time"],recorded_votes="|".join(rolls[i]),
                            authority=rule,clause=sec,related_motion_vote=linked_vote,
                            authority_url=source,record_day=anchor.get("day",""),record=anchor.get("source",""),
                            described=int(bool(d["description"] or d["purpose"])),xml_position=d["index"]))
    tally=Counter(r["mechanism"] for r in results)
    require(tally==dict(rule_effect=168,title=3,instructions=7,consent=12,en_bloc=176,member=2067),tally)
    require({r["bill_id"] for r in results if r["mechanism"]=="instructions"}==set(actions)-{"118-hr-2925"},
            "Motions returning the bill with instructions")
    require(sum(bool(r["recorded_votes"]) for r in results)==1082,"Question links")
    dump_csv(out/"amendment-roles.csv",results)
    print("Amendment entries",dict(tally),dict(Counter(r["disposition"] for r in results)))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=DATA)
    p.add_argument("--collect",type=Path)
    p.add_argument("--base",type=Path,default=STUDY/"results")
    p.add_argument("--out",type=Path,default=STUDY/"corrected")
    args=p.parse_args()
    if args.collect:
        collect(args.collect,args.data/"amendment-locators.csv")
    derive(args.data,args.base,args.out)

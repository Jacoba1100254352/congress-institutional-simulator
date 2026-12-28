"""External count check. Retain withdrawals and post-passage motions on their own denominators."""
from collections import Counter
import argparse
from pathlib import Path
import re
import subprocess

from record_evidence import pkg
from sources import DATA, STUDY, YEARS, digest, dump_csv, require, rows

CORRECTED = STUDY/"corrected"
KINDS = {"H.R.":"hr","H.Res.":"hres","S.":"s"}


def pdf(path, pin, layout=False):
    require(digest(path)==pin, f"Changed {path.name}")
    return subprocess.check_output(["pdftotext","-layout" if layout else "-raw",path,"-"]).decode()


def check_report(folder, r):
    path=folder/"crs"/(r["report"][1:]+".pdf")
    pages=pdf(path,r["sha256"],True).split("\f")
    n=int(r["pdf_page"])-1
    chunk=" ".join(" ".join(pages[n:n+2]).split())
    require(r["report"] in pages[0] and "Jane A. Hudiburg" in pages[1],r["report"])
    require(f'{r["suspension_pass"]} of the {r["initial_hr"]} House' in chunk, "Count")
    for bill in r["nonreturns_listed"].split("|"):
        require("H.R. "+bill in chunk, "Nonreturn identifier")
    for a,b in (("failed",{"2":"Two", "8":"Eight","9":"Nine"}),
                ("returned_pass",{"1":"One","6":"Six"})):
        require(b[r[a]]+(" House bills did not receive" if a=="failed" else
                (" of these bills were later" if r[a]=="6" else " bill was later")) in chunk,a)
    if r["congress"]=="117":
        require("191 were passed" in " ".join(pages[9].split()),"Group report")


def collect_bundles(folder):
    # Parse all named classes in the motion, including items outside the H.R. sample.
    output=[]
    for r in rows(DATA/"collective-rolls.csv"):
        d,n = r["record_day"],r["roll"]
        path=folder/"records"/(pkg(d)+"-house.pdf")
        raw=pdf(path,r["source_sha256"])
        pieces=raw.split("[Roll No. "+n+"]")
        require(len(pieces)==2,(d,n))
        clean=re.sub(r"VerDate[^\f]+\fCONGRESSIONAL RECORD[^\n]*\n", "", pieces[0])
        motion=" ".join(clean.replace("-\n","").split()).rsplit("I move to suspend the rules and pass",1)
        require(len(motion)==2,(d,n))
        text=motion[1].split("The Clerk")[0].split("The other suspension bills")[0].strip()
        require(len(text)<800 and text.endswith("."),n)
        left,_,right=text.partition("concur in the Senate")
        for part,question in ((left,"pass"),(right,"concur")):
            matches=re.findall(r"\b(H\.\s*R\.|H\.\s*Res\.|S\.)\s*(\d+)",part)
            require(len(matches)==len(re.findall(r"\b\d+\b",part)),("Unparsed number",n,part))
            for kind,num in matches:
                k=KINDS[kind.replace(" ","")]
                output.append(dict(vote_id=d[:4]+"-"+n.zfill(3),measure=f"117-{k}-{num}",
                                   motion="agree" if k=="hres" else question,day=d,
                                   printed_roll=r["roll_page"],source=r["source"],sha256=r["source_sha256"]))
    return output


def bundles(ledger, items):
    expected={(r["collective_roll"],r["bill_id"],"pass" if r["phase"]=="passage" else "concur")
              for r in ledger if r["scope"]=="collective"}
    observed={(r["vote_id"],r["measure"],r["motion"]) for r in items if "-hr-" in r["measure"]}
    require(expected==observed and len(expected)==174, "Focal bundle members")
    index={r["year"]+"-"+r["roll"].zfill(3):r for r in rows(DATA/"clerk-index.csv")
           if re.search("certain|multiple",r["question"],re.I) and "Suspend" in r["question"]}
    require(set(index)=={r["vote_id"] for r in items} and len(index)==17, "Clerk vote universe")
    for i in items:
        r = index[i["vote_id"]]
        require(i["day"]==r["date"] and not r["subject"] and int(r["yes"])>=2*int(r["no"]),
                "Check underlying vote "+i["vote_id"])
    tally=Counter((r["measure"].split("-")[1],r["motion"]) for r in items)
    require(len({r["measure"] for r in items})==len(items)==191, "Bundle counts")
    require(tally=={("hr","pass"):172,("hr","concur"):2,("s","pass"):9,("hres","agree"):8},tally)
    return tally


def compare(ledger, reports, folder=None):
    output=[]
    require([r["congress"] for r in reports]==list(YEARS),"Report coverage")
    for r in reports:
        c=r["congress"]
        if folder:
            check_report(folder,r)
        motions=[t for t in ledger if t["bill_id"].startswith(c+"-")
                 and t["phase"]=="passage" and t["path"]=="suspension"]
        bills={t["bill_id"] for t in motions}
        voted={t["bill_id"]:t for t in motions if t["outcome"] in {"passed","failed"}}
        require(len(voted)==sum(t["outcome"] in {"passed","failed"} for t in motions),"Multiple decisions")
        lost={b for b,t in voted.items() if t["outcome"]=="failed"}
        returned={b for b in lost if voted[b]["next_passage_key"]}
        require({b.split("-")[-1] for b in lost-returned}==set(r["nonreturns_listed"].split("|")),c)
        success={t["key"] for t in ledger if t["path"]=="special" and t["phase"]=="passage"
                 and t["outcome"]=="passed"}
        require(all(voted[b]["next_passage_key"] in success for b in returned), "Returned under special rule")
        cmp=(len(voted),len(voted)-len(lost),len(lost),len(returned))
        require(cmp==tuple(int(r[k]) for k in ("initial_hr","suspension_pass","failed","returned_pass")),c)
        remain="|".join(sorted(bills-set(voted)))
        require(remain==("117-hr-978" if c=="117" else ""),c)
        counts=Counter(t["outcome"] for t in motions)
        output.append(dict(congress=c,report=r["report"],motion_rows=len(motions),
                           vacated=counts["vacated"],withdrawn=counts["withdrawn"],
                           unique_bills=len(bills),no_suspension_decision=remain,decided=cmp[0],
                           passed=cmp[1],failed=cmp[2],special_pass_after_failure=cmp[3],
                           difference_in_bills=len(bills)-int(r["initial_hr"]),
                           difference_in_decisions=cmp[0]-int(r["initial_hr"])))
    return output


def run(ledger_dir, out, folder=None):
    ledger=rows(ledger_dir/"ledger.csv")
    reports=rows(DATA/"crs-totals.csv")
    results=compare(ledger,reports,folder)
    saved=DATA/"bundle-members.csv"
    items=collect_bundles(folder) if folder else rows(saved)
    tally=bundles(ledger, items)
    if folder:
        dump_csv(out/"bundle-members.csv",items)
    dump_csv(out/"report-comparison.csv",results)
    print("Suspension decision totals checked",sum(r["decided"] for r in results),dict(tally))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evidence",type=Path)
    p.add_argument("--ledger",type=Path,default=CORRECTED)
    p.add_argument("--out",type=Path,default=CORRECTED)
    args=p.parse_args()
    run(args.ledger,args.out,args.evidence)

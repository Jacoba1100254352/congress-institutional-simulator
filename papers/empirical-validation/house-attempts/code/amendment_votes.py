"""Reconcile recorded House amendment questions in both directions, including de novo decisions."""
from __future__ import annotations

from collections import Counter, defaultdict
import argparse
from hashlib import sha256
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from record_evidence import pages, pkg
from sources import DATA, STUDY, digest, dump_csv, require, rows


def key(r):
    return r["year"]+"-"+r["roll"].zfill(3)


def question(r):
    return "-hr-" in r["subject"] and bool(re.fullmatch("On Agreeing to the .*(?:Amendment|Amendment to the Title)",
                                                        r["question"],re.I))


def clerk_index():
    return {key(r):r for r in rows(DATA/"clerk-index.csv") if question(r)}


def recorded_links(base):
    result={}
    for r in rows(base/"amendment-links.csv"):
        found=re.search(r"(\d+) - (\d+).*?\(Roll no\. (\d+)\)",r["latest_action"])
        if not found:
            require("Roll" not in r["latest_action"],r["hamdt_id"])
            continue
        k=r["last_day"][:4]+"-"+found[3].zfill(3)
        require(k not in result,k)
        result[k]=dict(**r,yes=found[1],no=found[2])
    return result


def collect(folder, out):
    index=clerk_index()
    compact=[]
    revotes=[]
    previous=None
    for k,r in sorted(index.items()):
        raw=(folder/"clerk"/(k+".xml")).read_bytes()
        require(sha256(raw).hexdigest()==r["sha256"],k)
        a=ET.fromstring(raw)
        n=a.findtext(".//amendment-num","")
        author=a.findtext(".//amendment-author","")
        votes={}
        nonstates=set()
        for v in a.iter("recorded-vote"):
            person=v.find("legislator")
            i=person.get("name-id")
            if person.get("state")=="XX":
                nonstates.add(i)
            require(i and i not in votes,(k,i))
            votes[i]={"Aye":1,"Yea":1,"No":-1,"Nay":-1,"Not Voting":0,"Present":0}[v.findtext("vote")]
        nc=Counter(votes[i] for i in nonstates)
        overall=Counter(votes.values())
        require((overall[1],overall[-1])==(int(r["yes"]),int(r["no"])),k)
        require((overall[1]>overall[-1])==(r["result"]=="Agreed to"),k)
        x=(overall[1]>overall[-1])!= (overall[1]-nc[1]>overall[-1]-nc[-1])
        record=dict(vote_id=k,bill_id=r["subject"],clerk_number=n,author=author,listed=len(votes),
                    xx_yea=nc[1],xx_nay=nc[-1],xx_other=nc[0],reversal=int(x),sha256=r["sha256"])
        if previous:
            t,v,off=previous
            require(not nonstates and set(v)-off==set(votes),("Roster",k))
            require((n,author,r["subject"])==(t["clerk_number"],t["author"],t["bill_id"]),("Amendment",k))
            d=r["date"]
            package=pkg(d)
            pdf=folder/"records"/(package+"-house.pdf")
            text=pages(pdf,False)
            start=text.index("[Roll No. "+str(int(t["vote_id"].split("-")[1]))+"]")
            end=text.index("[Roll No. "+str(int(k.split("-")[1]))+"]",start)
            m=re.search(r"clause 6\s*\(h\) of rule XVIII",text[start:end],re.I)
            require(m and "decisive" in text[start:end] and "de novo" in text[start:end],("Record",k))
            page=text[:start+m.start()].count("\f")+1
            header=re.search(r"\bH\d+\b",text.split("\f")[page-1][:150])
            changes=Counter((v[i],votes[i]) for i in votes if votes[i]!=v[i])
            require(set(changes)<={(1,0),(-1,0)},changes)
            revotes.append(dict(bill_id=r["subject"],day=d,first=t["vote_id"],second=k,number=n,author=author,
                                removed_yea=t["xx_yea"],removed_nay=t["xx_nay"],removed_other=t["xx_other"],
                                other_yea_leaving=changes[1,0],other_nay_leaving=changes[-1,0],
                                printed=header[0],source=f"https://www.govinfo.gov/content/pkg/{package}/pdf/{pdf.name}#page={page}",
                                sha256=digest(pdf)))
        previous=(record,votes,nonstates) if x else None
        compact.append(record)
    require(not previous and len(revotes)==4,"Unresolved reversal")
    dump_csv(out/"amendment-questions.csv",compact)
    dump_csv(out/"de-novo.csv",revotes)


def local_matches(matches):
    """Contrast two deliberately simple keys with explicitly linked *final* rolls."""
    for mode in ("bill_number","bill_day_number"):
        def local(row,field):
            return row["bill_id"], row["day"] if mode=="bill_day_number" else "", int(row[field])
        index=defaultdict(list)
        for r in matches:
            if r["clerk_number"]:
                index[local(r,"clerk_number")].append(r)
        for r in matches:
            if r["stage"]=="committee_before_de_novo":
                continue
            hits=index[local(r,"reported_index")] if r["reported_index"] else []
            status=("missing_input" if not r["reported_index"] else
                    "no_match" if not hits else "ambiguous" if len(hits)>1 else
                    "correct" if hits[0]["roll"]==r["roll"] else "wrong")
            yield dict(mode=mode,bill_id=r["bill_id"],hamdt_id=r["hamdt_id"],
                       final_roll=r["roll"],reported_index=r["reported_index"],
                       candidates="|".join(h["roll"] for h in hits),status=status,
                       result_differs=int(hits[0]["result"]!=r["result"]) if len(hits)==1 else "")


def verify(data, base, out):
    tab=clerk_index()
    listed=recorded_links(base)
    extra=rows(data/"amendment-questions.csv")
    member={r["vote_id"]:r for r in extra}
    require(set(member)==set(tab) and len(extra)==len(member)==1086,"Clerk amendment universe")
    pairs=rows(data/"de-novo.csv")
    before={r["first"]:r for r in pairs}
    second={r["second"] for r in pairs}
    require(set(before)==set(tab)-set(listed)=={k for k,r in member.items() if int(r["reversal"])} and
            len(before)==len(second)==4 and second<=set(listed),"First questions")
    for k,r in before.items():
        follow=r["second"]
        a,b=tab[k],tab[follow]
        require((a["subject"],a["date"],a["result"],b["subject"],b["date"],b["result"])==
                (r["bill_id"],r["day"],"Failed",r["bill_id"],r["day"],"Agreed to"),k)
        for x in ["yea","nay"]:
            col={"yea":"yes","nay":"no"}[x]
            require(int(a[col])-int(r["removed_"+x])-int(r["other_"+x+"_leaving"])==int(b[col]),k)
        for v in (k,follow):
            require((member[v]["clerk_number"],member[v]["author"])==(r["number"],r["author"]),v)
    matches=[]
    for k,x in sorted(tab.items()):
        meta=member[k]
        require(meta["sha256"]==x["sha256"] and meta["bill_id"]==x["subject"],k)
        decisive=(int(x["yes"])-int(meta["xx_yea"]) > int(x["no"])-int(meta["xx_nay"])) != (
                int(x["yes"])>int(x["no"]))
        require(decisive==(k in before),("Roster reversal",k))
        if decisive:
            require(all(meta["xx_"+field]==before[k]["removed_"+field] for field in ("yea","nay","other")),k)
        last=before[k]["second"] if k in before else k
        r=listed[last]
        y=tab[last]
        require((r["bill_id"],r["last_day"],r["yes"],r["no"])==
                (x["subject"],y["date"],y["yes"],y["no"]),k)
        require((r["last_result"]=="agreed")==(y["result"]=="Agreed to"),k)
        m=re.search(r"\(A(\d+)\)",r["latest_action"])
        same="" if not m or not meta["clerk_number"] else int(int(m[1])==int(meta["clerk_number"]))
        matches.append(dict(bill_id=x["subject"],hamdt_id=r["hamdt_id"],day=x["date"],roll=k,
                            stage="committee_before_de_novo" if k in before else
                            "house_de_novo" if k in second else "final_action",
                            last_roll=last,clerk_number=meta["clerk_number"],reported_index=m[1] if m else "",
                            same_local_number=same,question=x["question"],yes=x["yes"],no=x["no"],
                            result=x["result"],source=x["source"],sha256=x["sha256"]))
    dump_csv(out/"amendment-rolls.csv",matches)
    links=list(local_matches(matches))
    totals=Counter((x["mode"],x["status"]) for x in links)
    flips=Counter(x["mode"] for x in links if x["result_differs"])
    require(len(links)==2164 and len({(r["mode"],r["hamdt_id"]) for r in links})==2164,"Key trial")
    for mode,wrong,flipped in (("bill_number",156,79),("bill_day_number",147,74)):
        require((totals[mode,"correct"],totals[mode,"wrong"],totals[mode,"ambiguous"],flips[mode])==
                (825,wrong,5,flipped),("Index comparison",mode))
    dump_csv(out/"local-number-test.csv",links)
    print(len(listed),"linked last actions and",len(before),"earlier votes",Counter(i["same_local_number"] for i in matches))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect",type=Path)
    p.add_argument("--data",type=Path,default=DATA)
    p.add_argument("--base",type=Path,default=STUDY/"results")
    p.add_argument("--out",type=Path,default=STUDY/"corrected")
    a=p.parse_args()
    if a.collect:
        collect(a.collect,a.data)
    verify(a.data,a.base,a.out)

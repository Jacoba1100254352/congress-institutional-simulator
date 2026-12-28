"""Review remaining literal H.R. references across the pinned adopted order collection."""
from hashlib import sha256
from pathlib import Path
import argparse

from authorities import package
from primary import text_sections
from snapshot import BILL_MENTION
from sources import DATA, STUDY, digest, dump_csv, order, require, rows

# Reviewed after scoring. Attach a further operative order only to an
# already observed consideration. The initial authority and route stand.
USE = {
    ("116-hres-445","7"):("7(a,b)","further_amendment_and_group_vote"),
    ("116-hres-445","8"):("8","procedural_limits"),
    ("116-hres-476","6"):("6","suspension_permission"),
    ("117-hres-803","1"):("1","further_amendment"),
    ("118-hres-730","2"):("2|3","further_amendment"),
    ("118-hres-730","4"):("4|5","further_amendment"),
}
CONTEXT = {
    ("116-hres-6","103"):"number_reservation",
    ("117-hres-8","3"):"number_reservation",
    ("118-hres-5","3"):"number_reservation",
    ("116-hres-293","1"):"budget_if_passed",
    ("116-hres-294","2"):"unused_grant",
    ("116-hres-476","5"):"rule_xv_7a1_waiver",
    ("116-hres-517","1"):"policy_reference",
    ("116-hres-904","1"):"engrossment_correction",
    ("116-hres-981","1"):"unused_concurrence_grant",
    ("116-hres-981","2"):"disagreement_motion",
    ("116-hres-1055","1"):"engrossment_correction",
    ("116-hres-1129","6"):"unused_grant",
    ("116-hres-1271","4"):"veto_reconsideration",
    ("117-hres-176","1"):"engrossment_correction",
    ("117-hres-567","9"):"unused_grant",
    ("117-hres-925","1"):"request_return",
    ("117-hres-973","5"):"unused_grant",
    ("117-hres-1499","9"):"conference_restriction",
    ("118-hres-5","5"):"unused_grant",
    ("118-hres-723","15"):"condition_on_other_bill",
    ("118-hres-1102","7004"):"earlier_congress",
    ("118-hres-1316","16"):"condition_on_other_bill",
}


def scan(folder):
    used={(x["bill_id"],x["rule_id"]) for x in rows(DATA/"verified-authorities.csv")}
    other=[]
    for r in rows(DATA/"resolution-files.csv"):
        h=r["rule_id"]
        path=folder/(package(h)+".htm")
        require(digest(path)==r["file_sha256"],h)
        for k,v in text_sections(path).items():
            text=v.split("</pre>")[0].strip()
            for n in dict.fromkeys(BILL_MENTION.findall(text)):
                b=h[:3]+"-hr-"+n
                if (b,h) not in used:
                    # The literal number can refer to a previous Congress or reserved numbers.
                    other.append(dict(rule_id=h,section=k,candidate=b,
                                      section_sha256=sha256(text.encode()).hexdigest(),
                                      context=text[:550] if (h,k) in USE else ""))
    return other


def classify(items, ledger):
    index={r["rule_id"]:r for r in rows(DATA/"resolution-files.csv")}
    votes={r["year"]+"-"+r["roll"].zfill(3):r for r in rows(DATA/"clerk-index.csv")}
    require(len(items)==40 and {(x["rule_id"],x["section"]) for x in items}==set(USE)|set(CONTEXT),
            "Review changed resolution mentions")
    seen=set()
    for r in sorted(items,key=lambda x:(order(x["rule_id"]),int(x["section"]),order(x["candidate"]))):
        h,k,b=r["rule_id"],r["section"],r["candidate"]
        rule=index[h]
        clause,role=USE.get((h,k),(k,CONTEXT.get((h,k))))
        key=""
        if (h,k) in USE:
            effective=rule["adoption_date"]
            candidates=[x for x in ledger if x["bill_id"]==b and x["phase"]=="passage"
                        and x["end_day"]>=effective]
            require(len(candidates)==1,("Check procedural link",h,b))
            x=candidates[0]
            if role=="suspension_permission":
                require(x["path"]=="suspension" and "July 12, 2019" in r["context"] and
                        x["start_day"]=="2019-07-12","Friday permission")
            else:
                require(x["start_day"]<=effective and x["path"]=="special","Further motion")
                if role.startswith("further"):
                    require("considered as adopted" in r["context"],h)
            vote=votes[rule["adoption_roll"]]
            require(vote["date"]==effective and vote["subject"]==h and vote["result"]=="Passed",h)
            key=x["key"]
            seen.add(key)
        if role=="unused_grant":
            require(not any(x["bill_id"]==b for x in ledger),(h,b))
        yield dict(**{f:r[f] for f in ("rule_id","section","candidate")},role=role,
                   attached_key=key,clauses=clause,adoption=rule["adoption_date"],
                   roll=rule["adoption_roll"],source=rule["source"],file_sha256=rule["file_sha256"],
                   section_sha256=r["section_sha256"])
    require(len(seen)==5,"Expected five affected original attempts")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--collect",type=Path,help="Directory of the 618 pinned House resolution files")
    p.add_argument("--data",type=Path,default=DATA)
    p.add_argument("--out",type=Path,default=STUDY/"corrected")
    a=p.parse_args()
    source=a.data/"order-mentions.csv"
    if a.collect:
        dump_csv(source,scan(a.collect))
    checks=list(classify(rows(source),rows(a.out/"ledger.csv")))
    dump_csv(a.out/"additional-orders.csv",checks)
    print(len(checks),"literal references,",sum(bool(x["attached_key"]) for x in checks),"procedural provisions")

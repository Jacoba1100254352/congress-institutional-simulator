"""Extract public H.Amdt. fields without treating the last-action string as the procedure."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from sources import (CACHE, DATA, KNOWN_ARCHIVE_PINS, STUDY, YEARS, at, children, digest, frame, order,
                     require, rows, text_at, write_jsonl)


def collect(cache, dest):
    panel=frame()
    links=rows(STUDY/"results/amendment-links.csv")
    wanted={r["bill_id"] for r in links}
    index={r["hamdt_id"]:r for r in links}
    result={}
    for c in YEARS:
        z=cache/f"BILLSTATUS-{c}-hr.zip"
        require(digest(z)==KNOWN_ARCHIVE_PINS[int(c),"hr"][0],"Archive identity")
        with ZipFile(z) as source:
            for key in sorted(wanted,key=order):
                if key[:3]!=c:
                    continue
                member=f'BILLSTATUS-{c}hr{key.split("-")[-1]}.xml'
                blob=source.read(member)
                pin=sha256(blob).hexdigest()
                require(pin==panel[key]["source_xml_sha256"],key)
                b=at(ET.fromstring(blob),"bill")
                for pos,m in enumerate(children(at(b,"amendments"),"amendment")):
                    if text_at(m,"type")!="HAMDT":
                        continue
                    num=text_at(m,"number")
                    ident=c+"-hamdt-"+num
                    require(ident not in result and text_at(m,"congress")==c and index[ident]["bill_id"]==key,ident)
                    latest=at(m,"latestAction")
                    for a,f in (("actionDate","last_day"),("actionTime","last_time"),("text","latest_action")):
                        require(text_at(latest,a)==index[ident][f],(ident,f))
                    sponsors=children(at(m,"sponsors"),"item")
                    kind=["rules" if "Rules Committee" in text_at(s,"name") else
                          "member" if text_at(s,"bioguideId") else "other" for s in sponsors]
                    result[ident]=dict(bill_id=key,hamdt_id=ident,member=member,xml_sha256=pin,index=pos,
                                       description=text_at(m,"description"),purpose=text_at(m,"purpose"),
                                       sponsors=kind)
    require(set(index)==set(result) and len(result)==len(links)==2433, "ID coverage")
    write_jsonl(dest,(result[k] for k in sorted(result,key=order)))
    print(len(result),"House amendments on",len(wanted),"bills")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--archive-dir",type=Path,default=CACHE)
    p.add_argument("--output",type=Path,default=DATA/"amendment-descriptions.jsonl.gz")
    args=p.parse_args()
    collect(args.archive_dir,args.output)

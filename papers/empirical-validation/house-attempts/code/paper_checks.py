"""Reconcile the rendered article, including linked roll totals, with the replication data."""
from collections import Counter
from datetime import date
from html.parser import HTMLParser
from itertools import groupby
import re
from urllib.parse import urlsplit

from manuscript import ARTICLE, FIG, PAPER, SUPP, effects, figure, label, percent
from sources import DATA, ROOT, STUDY, frame, load, require, rows

C = STUDY/"corrected"
R = STUDY/"results"


class Tables(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tables, self.cells, self.urls, self.refs, self.ids, self.titles = {}, [], [], [], set(), []
        self.key = self.cell = None
        self.feed(source)
        self.close()
        require(self.key is self.cell is None and set(self.refs) <= self.ids, "Broken anchor or table")

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            require(a["id"] not in self.ids, "Duplicate ID")
            self.ids.add(a["id"])
        if tag == "a":
            link = a["href"]
            if link.startswith("#"):
                self.refs.append(link[1:])
            else:
                u = urlsplit(link)
                require(u.scheme=="https" and u.hostname and not u.username, link)
                self.urls.append(link)
        elif tag == "caption":
            self.key = a["id"].removeprefix("table-")
            self.tables[self.key] = []
        elif tag == "tr":
            self.cells = []
        elif tag in ("th","td"):
            if tag == "th":
                require(a["scope"] in ("row","col"), "Header scope")
            self.cell = ""
        elif tag == "img":
            require(len(a["alt"])>=60 and a["src"].startswith("data:image/"), "Figure alternative")
        elif tag == "h1":
            self.titles.append(tag)

    def handle_endtag(self, tag):
        if tag in ("th","td"):
            self.cells.append(" ".join(self.cell.split()))
            self.cell = None
        elif tag == "tr":
            self.tables[self.key].append(self.cells)
        elif tag=="table":
            self.key = None

    def handle_data(self, value):
        if self.cell is not None:
            self.cell += value

    def compare(self, key, expected):
        t = self.tables[key]
        require(len(expected)+1==len(t), (key, len(t), "row count"))
        for i,(a,b) in enumerate(zip(t[1:],expected,strict=True),1):
            require(len(a)==len(t[0]) and a==b, (key,i,a,b))


def numbers(key, group):
    return [key]+[f"{x:,}" for x in group]


def congresses(dataset):
    for c in ("116","117","118","Total"):
        yield c+"th" if c!="Total" else c, [r for r in dataset if c=="Total" or r["congress"]==c]


def article():
    doc = Tables((PAPER/(ARTICLE+".html")).read_text())
    require(doc.titles==["h1"] and set(doc.tables)==set("1234567"), "Article structure")
    df = list(load(C/"bill-outcomes.jsonl.gz"))
    x1,x2,x3,x4,x5,x6,x7 = [],[],[],[],[],[],[]
    tr = list(rows(C/"transitions.csv"))
    for key,g in congresses(tr):
        x1.append(numbers(key, [sum(int(x[k]) for x in g) for k in
                          ("introduced_bills","direct_bills","passage_rows","failed_votes",
                           "returns_at_risk","passed_bills")]))
    for key,g in congresses(df):
        a,b,c = [{x["bill_id"] for x in g if x[k]=="mixed"} for k in ("old","any_direct","any_passage")]
        x2.append(numbers(key,[len(a),len(b),len(a&b),len(c)]))
        if key=="118th":
            sequence = {
                "special_then_suspension_conference":"Special rule, suspension on conference report",
                "special_then_suspension_concurrence":"Special rule, suspension on concurrence",
                "senate_action":"Special rule, concurrence through a resolution",
                "suspension_then_special_concurrence":"Suspension, special rule on concurrence",
                "defeat_then_return":"Suspension defeat, special rule for passage",
            }
            membership = {r["bill_id"]:r for r in rows(C/"membership.csv")}
            for name in sorted(a|b):
                r = membership[name]
                x3.append([name.split("-")[-1], "Yes" if name in a else "No", "Yes" if name in b else "No",
                           sequence[r["mixed_sequence"] or r["reason"]]])
    require(len(a&c)==7 and len(c)==8, "Passage cases")
    for r in rows(C/"return-ballots.csv"):
        col = [r["bill_id"].split("-")[-1]]
        for stage in ("first","second"):
            url = r[stage+"_source"]
            tally = r[stage+"_yea"]+"–"+r[stage+"_nay"]
            require(f'<a href="{url}">{tally}</a>' in (PAPER/(ARTICLE+".html")).read_text(), "Tally link")
            col.append(tally)
        sign = f"{int(r['net_participation']):+d}".replace("-","−")
        x4.append(col+[r["to_yea"],r["to_nay"],sign,"Match" if r["text"]=="match" else "Changed"])
    comparators = ("previous","pooled","original_simulator","sequential")
    for k,name in zip(("special","suspension","other"),("Special rule","Suspension","Other"),strict=True):
        v = {r["comparator"]:r for r in rows(C/"observed-predicted.csv")
             if r["target"]=="118" and r["outcome"]=="first" and r["category"]==k and r["weighting"]=="eligible"}
        values=[v["previous"]["actual"]]+[v[m]["estimate"] for m in comparators if v[m]["estimate"]]
        x5.append([name]+[f"{float(y)*100:.2f}" for y in values])
    for k,name in (("old","Original four routes"),("corrected","Senate fix only"),("first","First route"),
                   ("any_direct","Any direct route"),("access","Floor access"),("passed","House passage"),
                   ("return","Return after defeat")):
        v = {r["comparator"]:r for r in rows(C/"aggregate-errors.csv")
             if r["target"]=="118" and r["outcome"]==k and r["weighting"]!="predicted_access"}
        n, = {r["denominator"] for r in v.values()}
        scores = [f"{float(v[m]['error']):.5f}" if m in v and v[m]["error"] else "n/a" for m in comparators]
        x6.append(numbers(name,[int(n)]) + scores)
    for r in rows(R/"trial-arms.csv"):
        if (r["profile"],r["return_draws"]) != ("reference","fresh"):
            continue
        arm = ", ".join(k for k,i in zip("TAR",r["arm"],strict=True) if int(i)) or "None"
        rate = float(r["pass"])
        x7.append(numbers(arm,[round(rate*int(r["proposals"]))])+[f"{rate:.4f}"]+
                  [f"{float(r[k]):.3f}" for k in ("additional_ballots","benefit_yield","harm_yield")])
    for k,t in enumerate((x1,x2,x3,x4,x5,x6,x7),1):
        doc.compare(str(k),t)
    require((PAPER/FIG).read_bytes()==figure(), "Changed plotted effects")
    domains = Counter(urlsplit(u).hostname for u in doc.urls)
    reports = [u.split("#")[0] for u in doc.urls if "www.everycrsreport.com" in u]
    citations = {u for u in doc.urls if u.startswith("https://doi.org/")}
    search = set(re.findall(r'https://doi.org/[^ )\n]+',(STUDY/"literature.md").read_text()))
    require(domains["doi.org"]==len(citations)==12 and citations<=search and len(reports)==3 and
            all(r["first_package"] in reports for r in rows(DATA/"crs-totals.csv")),
            "Reference count or report edition")
    official = {v for x in rows(C/"reading.csv") for v in x.values() if v.startswith("https://")}
    require(all(u in official or u in citations or u.split("#")[0] in reports for u in doc.urls),
            "Unlinked article source")
    print("Matched seven article tables, eight Clerk roll pairs, three CRS editions and plotted effects")


def subtotals(table):
    return [sum(int(x.replace(",","")) for x in col) for col in list(zip(*table, strict=True))[1:]]


def supplement():
    html = (PAPER/(SUPP+".html")).read_text()
    doc = Tables(html)
    require(doc.titles==["h1"] and set(doc.tables)=={"S"+str(i) for i in range(1,12)}, "Supplement structure")
    # The order and the Journal settle eligibility independently of whether
    # the printed debate records a reply. Keep the prior false-positive stress.
    coverage = DATA/"coverage"
    replies = [r for r in rows(coverage/"outside-windows.csv")
               if r["classification"] == "no_reply_before_next_speech"]
    require([(r["bill_id"],r["printed"]) for r in replies] == [("117-hr-18","H3765")],
            "Unanswered request")
    order = next(r["source"] for r in rows(coverage/"issue-inventory.csv")
                 if r["package"] == "CREC-2021-01-04" and r["book"] == "house")
    journal = next(r["source"].split("#")[0] for r in rows(coverage/"journal-checks.csv")
                   if r["bill_id"] == "117-hr-978")
    require({replies[0]["source"], order+"#page=25", journal+"#page=1181"} <= set(doc.urls),
            "Missing House order, request or Journal citation")
    access = next(r for r in rows(C/"bounds.csv") if r["target"] == "access" and r["cohort"] == "117")
    require((access["numerator"], access["denominator"]) == ("723", "9709")
            and abs(float(access["maximum"])*9709-724)<1e-8
            and all(r["bill_id"] != "117-hr-18" for r in rows(C/"reading.csv")),
            "Morning-hour exclusion and stress test")
    ties = rows(coverage/"same-day-anchors.csv")
    references = {r[k] for r in ties for k in ("authority","report") if r[k]}
    references.add(next(r["journal"] for r in ties if r["bill_id"] == "116-hr-6322"))
    require(len(references) == 6 and references <= set(doc.urls), "Same-day authorities")
    ordered = Counter(r["bill_id"][:3] for r in ties if r["later_action"] == "1")
    require(ordered == {"116":24,"117":3,"118":1} and "(24, 3 and 1)" in html,
            "Text-resolved ties in S4")
    x1,x2,x3,x4,x5,x6,x7,x8,x9,x10,x11 = [[] for _ in range(11)]
    for r in rows(DATA/"coverage/volumes.csv"):
        x1.append(numbers(r["volume"],[int(r[k]) for k in
                  ("issues","main","continuation","insert","no_house","distinct_H")]))
    x1.append(numbers("All",subtotals(x1)))
    for r in rows(R/"index-comparison.csv"):
        v = [int(r[k]) for k in ("direct","collective","authority","recommit")]
        x2.append(numbers(r["congress"]+"th",v+[sum(v)]))
    x2.append(numbers("All",subtotals(x2)))
    tr = rows(C/"transitions.csv")
    for field,n in (("passage_individual_decisions","Individual passage decision"),
                    ("passage_collective_members","Passage in collective motion"),
                    ("passage_vacated","Proceeding vacated"),("passage_withdrawn","Motion withdrawn"),
                    ("passage_recommitted","Recommitted before passage"),("passage_open","Still open"),
                    ("direct_post_rows","Direct subsequent question"),
                    ("completion_rows","Completion of divided question"),("deemed_rows","Deemed effect"),
                    ("all_rows","Total")):
        v = [int(r[field]) for r in tr]
        x3.append(numbers(n,v+[sum(v)]))
    for r in rows(C/"chronology.csv"):
        if r["cohort"].isnumeric() and r["original_order"]=="all":
            x4.append(numbers(r["cohort"]+"th",[int(r[k]) for k in
                      ("cooccurring_bills","later_date","unknown_order","no_subsequent_visit")]))
            require(r["same_day_later_time"]=="0","Revisit time ordering")
    x4.append(numbers("All",subtotals(x4)))
    pairs = {r["comparison"]:r for r in rows(C/"text-counts.csv") if r["cohort"]=="all"}
    for k,name in (("passed_engrossed","Individual passage to engrossment"),
                   ("collective_engrossed","Collective passage to engrossment"),
                   ("individual_collective","Vacated to collective printing"),
                   ("withdrawal_renewal","Withdrawal to renewal"),("failed_special","Defeat to closed-rule return")):
        r = pairs[k]
        x5.append(numbers(name,[int(r[f]) for f in ("bills","matches","secondary_only")]+
                          [int(r["residual"])+int(r["changed_on_return"])]))
    ledger = rows(C/"reading.csv")
    for r in rows(C/"return-ballots.csv"):
        k = r["bill_id"]
        a,b = [x for x in ledger if x["bill_id"]==k and x["phase"]=="passage"]
        sec = b["rule_ids"].split("-")[-1]+" § "+b["rule_clauses"]
        days = (date.fromisoformat(b["end_day"])-date.fromisoformat(a["end_day"])).days
        x6.append([k.split("-")[-1],k[:3],a["text_page"],b["text_page"],sec,str(days)])
        for x in (a,b):
            u = x["print_url"].split("#")[0]
            require(re.search(r'<a href="'+re.escape(u)+r'#page=\d+">'+x["text_page"]+r'</a>',html),u)
        require(f'<a href="{b["authority_url"]}">{sec}</a>' in html,sec)
    amendments = {r["roll"]:r for r in rows(C/"amendment-rolls.csv")}
    for r in rows(DATA/"de-novo.csv"):
        a,b = r["first"],r["second"]
        z = [amendments[k] for k in (a,b)]
        require(z[0]["hamdt_id"] == z[1]["hamdt_id"] and z[0]["bill_id"]==r["bill_id"],r["bill_id"])
        x7.append([r["bill_id"].split("-")[-1],a[:4],a[5:]+", "+b[5:]]+
                  [v["yes"]+"–"+v["no"] for v in z]+[r["printed"]])
    panel = [r for r in frame().values() if r["congress"]=="118" and int(r["adopted_rule_count"])]
    require(Counter((r["floor_considered"],int(r["restrictive_adopted_rule_count"])>0) for r in panel)
            == {("1",True):130,("0",True):4,("1",False):1},"Check original restrictive denominator")
    metrics = {r["metric"]:r for r in rows(ROOT/"reports/house-agenda-control-calibration-metrics.csv")
               if r["cohortRole"]=="primary_temporal_test"}
    for code,name in (("committeeAdvanceRate","Committee advancement"),
                      ("floorConsiderationRate","Floor access"),("restrictiveSpecialRuleShare","Restrictive share"),
                      ("routeTotalVariation","Four-route TV")):
        r = metrics[code]
        x8.append([name]+[f"{abs(float(r[k])):.5f}" for k in ("targetValue","simulatorValue","error")]+
                  [f"{float(r['tolerance']):.3f}",r["status"].capitalize()])
    for code,name in (("first","First route"),("any_direct","Any direct route"),("return","Return")):
        by = {r["comparator"]:r for r in rows(C/"aggregate-errors.csv")
              if r["target"]=="118" and r["outcome"]==code and r["weighting"]!="predicted_access"}
        x9.append([name]+["–".join(f"{float(by[m][k]):.5f}" for k in ("one_recode_min","one_recode_max"))
                          for m in ("previous","pooled","sequential")])
    for r in effects():
        x10.append([" × ".join(r["contrast"])]+[label(r[k]) for k in
                    ("effect","simultaneous_low","simultaneous_high")]+[str(percent(r["seed_sd"]))])
    for (profile,shock),g in groupby(rows(R/"trial-effects.csv"),lambda t:(t["profile"],t["return_draws"])):
        x11.append([profile.replace("_"," ").capitalize(),"Fresh" if shock=="fresh" else "Reused"]+
                   [label(x["effect"]) for x in g if x["contrast"] in {"T","A","R","TR"}])
    for k,t in enumerate((x1,x2,x3,x4,x5,x6,x7,x8,x9,x10,x11),1):
        doc.compare("S"+str(k),t)
    print("Matched 11 supplement tables, eight paired text and rule links, and distinct-bill denominator")


if __name__=="__main__":
    article()
    supplement()

"""Reconcile the rendered article, including linked roll totals, with the replication data."""
from collections import Counter
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit

from manuscript import ARTICLE, FIG, PAPER, figure
from sources import DATA, STUDY, load, require, rows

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


if __name__=="__main__":
    article()

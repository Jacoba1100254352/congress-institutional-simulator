"""Time to substantive correction after the mixed intervention. Neither singles nor new proposals enter."""
from collections import defaultdict
from csv import DictReader
import gzip
from math import fsum
from statistics import fmean, median

from aggregate import COORDS, FOLLOW, PORTS, identity, record_key, start
from verify_replication import require

ARMS = ("SAME","FRESH","HALF","PRIORITY")
HORIZONS = (0,6,24,60,120,240)
COUNTS = ("reviewed","initial","persistent","resolved","new","paired_failures","changed_passage",
          "initial_in_ready_pools","pools_ready","pools_overloaded")
MEANS = ("initial_loss","residual_loss","paired_loss_per_original","review_cost","harm_initial",
         "harm_remaining","harm_base","harm_paired_change","net_score_change","neutral_score_change")
FIELDS = ("run","index","wait","rank","initial","residual","pairedFailure","passR","passNeutral","passM")
FLOATS = ("loss0","loss","pairedLoss","work","harm0","harmM","harmR","harmNeutral","scoreR",
          "scoreNeutral","score0","priority")


def block_metrics(block, k):
    # All 300 initial outcomes stay in the denominator. Only hearings reached at each
    # horizon contribute to the fresh, same-schedule neutral comparison.
    m0 = sum(r["initial"] for r in block)
    l0 = fsum(r["loss0"] for r in block)
    h0 = fsum(r["harm0"] for r in block)
    hm = fsum(r["harmM"] for r in block)
    worlds = [r for r in block if r["rank"]==1]
    require(len(worlds)==5 and len(block)==300, "Hearing denominator")
    for elapsed in HORIZONS:
        done = [r for r in block if r["wait"] + r["rank"] <= elapsed]
        n = len(done)
        ready = sum(r["wait"]<=elapsed for r in worlds)
        require(n == sum(max(0,min(60,elapsed-r["wait"])) for r in worlds), "Timing")
        resolved = sum(r["initial"] and not r["residual"] for r in done)
        new = sum(not r["initial"] and r["residual"] for r in done)
        arm = k[-1]
        if arm=="SAME":
            require(new==0 and not any(r["residual"] or r["loss"] for r in done), "Rehearsal")
        if arm in ("SAME","FRESH"):
            require(not any(r["pairedFailure"] or r["pairedLoss"] for r in done),"Neutral paired loss")
        yield dict(**record_key(k[:-1]),arm=arm,elapsed=elapsed,cases=300,reviewed=n,
                   initial=m0,persistent=m0-resolved,resolved=resolved,new=new,
                   paired_failures=sum(r["pairedFailure"] for r in done),
                   changed_passage=sum(r["passR"]!=r["passM"] for r in done),
                   initial_in_ready_pools=sum(r["initial"] for r in block if r["wait"]<=elapsed),
                   pools_ready=ready,pools_overloaded=sum(r["overload"] for r in worlds),
                   initial_loss=l0/300, residual_loss=(l0+fsum(r["loss"]-r["loss0"] for r in done))/300,
                   paired_loss_per_original=fsum(r["pairedLoss"] for r in done)/300,
                   review_cost=fsum(r["work"] for r in done)/300,
                   harm_initial=hm/300,harm_remaining=(hm+fsum(r["harmR"]-r["harmM"] for r in done))/300,
                   harm_base=h0/300,
                   harm_paired_change=fsum(r["harmR"]-r["harmNeutral"] for r in done)/300,
                   net_score_change=fsum(r["scoreR"]-r["scoreM"] for r in done)/300,
                   neutral_score_change=fsum(r["scoreNeutral"]-r["score0"] for r in done)/300)


def hear(d, seed, cases, expected=FOLLOW):
    groups = defaultdict(list)
    with gzip.open(d/"hearings.tsv.gz","rt") as f:
        for raw in DictReader(f, delimiter="\t"):
            key = identity(raw)
            arm = raw["arm"]
            r = {n:int(raw[n]) for n in FIELDS}
            r.update({n:float(raw[n]) for n in FLOATS})
            j, i = r["run"], r["index"]
            case = cases[key][j*60+i]
            cooldown = int(case["cycles"]) if case["ready"] or key[1]!=PORTS[2] else 2147483647
            require(int(raw["stream"])==start(seed,key,j,i,arm!="SAME") and r["wait"]==cooldown,
                    "Recovery start")
            require((r["initial"],r["loss0"],r["harm0"],r["harmM"],r["passM"],r["score0"]) ==
                    (case["failM"],case["mixed"],case["harm0"],case["harmM"],case["passM"],case["score0"]),
                    "Hearing linkage")
            require(r["loss"]==max(0,r["scoreR"]-r["score0"]) and
                    r["pairedLoss"]==max(0,r["scoreR"]-r["scoreNeutral"]),"Loss baseline")
            r.update(scoreM=case["scoreM"],overload=int(case["overload"]))
            groups[(*key,arm)].append(r)
    require(set(groups)=={(*k,a) for k in expected for a in ARMS}, "Hearing arms")
    output = {}
    for k,block in groups.items():
        require([(r["run"],r["rank"]-1) for r in block]==COORDS, "Missing ranks")
        require(sorted((r["run"],r["index"]) for r in block)==COORDS, "Missing decisions")
        for start_i in range(0,300,60):
            part = block[start_i:start_i+60]
            if k[-1]=="PRIORITY":
                require(part==sorted(part,key=lambda r:(-r["priority"],r["index"])), "Priority order")
            else:
                require(all(r["index"]==r["rank"]-1 for r in part), "FIFO order")
        for x in block_metrics(block, k):
            output[(*k,x["elapsed"])] = x
    return output


def summarize_replay(panel, data):
    require(len(data)==len(FOLLOW)*len(ARMS)*len(HORIZONS), "Hearing design")
    for key, items in data.items():
        require(len(items)==30, "Review seeds")
        k,arm,elapsed = key[:-2],key[-2],key[-1]
        counts = {name:sum(x[name] for x in items) for name in COUNTS}
        avgs = {name:fmean(x[name] for x in items) for name in MEANS}
        fail = counts["persistent"]+counts["new"]
        dif = [v["residual_loss"]-v["initial_loss"] for v in items]
        n = counts["reviewed"]
        yield dict(panel=panel,**record_key(k),arm=arm,elapsed=elapsed,cases=9000,pools=150,
                   **counts,failed_at_horizon=fail,net_failures=fail-counts["initial"],**avgs,
                   paired_loss_reviewed=avgs["paired_loss_per_original"]*9000/n if n else "",
                   paired_failure_rate_reviewed=counts["paired_failures"]/n if n else "",
                   delta_seed_min=min(dif),delta_seed_median=median(dif),delta_seed_max=max(dif),
                   seeds_improved=sum(x<0 for x in dif),seeds_worse=sum(x>0 for x in dif))

"""Compare normalized bill bodies without inferring floor text from the disposition."""

from __future__ import annotations

import argparse
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from inventory import COVERAGE
from record_bodies import DEST, checksum
from retry_text import normal
from sources import DATA, dump_csv, load, order, require, rows, write_jsonl

from corrected import CORRECTED

WORDS = {
    t: str(i)
    for i, t in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen".split()
    )
}
SMALL = re.compile(r"\b(" + "|".join(WORDS) + r")\b")
SECTIONS = re.compile(r"\bsection(?=[\s.]*(?:\d+|[ivx]+\b))")


def secondary(raw):
    # Sensitivity only. Folding words, accents and section symbols can
    # erase important differences. Keep the primary comparison unchanged.
    text = unicodedata.normalize("NFKD", raw).lower()
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"(?<=\w)-[ \t]*\n\s*(?=\w)", "", text)
    text = re.sub(r"</?(?:inf|sup)>", "", text)
    text = SECTIONS.sub("sec", text.replace("§", " sec "))
    return normal(SMALL.sub(lambda m: WORDS[m[0]], text))


def segments(a, z, width=28):
    # Character diagnostics with a short local synchronization window.
    # No legal interpretation and no edit-distance optimality claim.
    offset = other = 0
    while offset < len(a) or other < len(z):
        while offset < len(a) and other < len(z) and a[offset] == z[other]:
            offset += 1
            other += 1
        if offset == len(a) and other == len(z):
            return
        trace = None
        for size in (70, 512, 5000):
            markers = {a[i : i + width]: i for i in range(min(len(a) - width, offset + size), offset - 1, -1)}
            candidates = [
                (i, j)
                for j in range(other, min(len(z) - width + 1, other + size + 1))
                if (i := markers.get(z[j : j + width])) is not None
            ]
            if candidates:
                trace = min(candidates, key=lambda t: (t[0] + t[1], t[0]))
                break
        i, j = trace or (len(a), len(z))
        while i > offset and j > other and a[i - 1] == z[j - 1]:
            i -= 1
            j -= 1
        yield offset, other, a[offset:i], z[other:j]
        offset, other = i, j


def comparison(a, z):
    x, y = normal(a), normal(z)
    if x == y:
        return "match"
    return "secondary_only" if secondary(a) == secondary(z) else "residual"


def flags(questions, ref):
    by = defaultdict(list)
    for r in questions:
        by[r["bill_id"]].append(r)
    for b, qs in sorted(by.items(), key=lambda e: order(e[0])):
        single = next((x for x in qs if x["scope"] == "individual" and x["outcome"] != "withdrawn"), None)
        joint = next((x for x in qs if x["scope"] == "collective"), None)
        for q in qs:
            if q["scope"] == "collective":
                continue
            reasons = []
            if q["outcome"] in ("withdrawn", "failed"):
                reasons.append(q["outcome"])
            elif b in ref and comparison(q["body"], ref[b]["body"]) == "residual":
                reasons.append("residual")
            if q["heading_kind"] != "numbered":
                reasons.append("heading")
            if joint and q == single and normal(q["body"]) != normal(joint["body"]):
                reasons.append("collective_disagreement")
            if reasons:
                yield dict(key=q["key"], bill_id=b, record_date=q["day"][5:15], reason="|".join(reasons))


def diagnostics(questions, engrossed, base=CORRECTED):
    ledger = {
        r["key"]: r
        for r in rows(base / "ledger.csv")
        if r["phase"] == "passage" and r["path"] == "suspension"
    }
    printed = {r["key"]: r for r in questions}
    require(
        len(printed) == len(questions) == len(ledger) == 1973 and ledger.keys() == printed.keys(),
        "One printing for each passage motion or collective membership",
    )
    visits = {r["bill_id"]: r for r in rows(DATA / "retry-text.csv") + rows(DATA / "additional-retry.csv")}
    withdrawals = {r["bill_id"]: r for r in rows(COVERAGE / "withdrawals.csv")}
    primary = {r["bill_id"]: r for r in questions if r["scope"] == "individual" and r["outcome"] != "withdrawn"}
    require(
        len(primary) == 1797 and len(engrossed) == 1778 and len(visits) == 8 and len(withdrawals) == 4,
        "Coverage",
    )
    inventory, effects, changes = [], [], []

    def pair(b, relation, left, right):
        a, z = normal(left["body"]), normal(right["body"])
        group = comparison(left["body"], right["body"])
        identity = dict(bill_id=b, comparison=relation, left=left["key"], right=right["key"])
        details = list(segments(a, z)) if group != "match" else []
        # Verify that the displayed differences cover both bodies, in order.
        i = j = 0
        for start, other, before, after in details:
            require(i <= start and j <= other and a[i:start] == z[j:other], identity)
            changes.append(dict(**identity, start=start, other=other, before=before, after=after))
            i, j = start + len(before), other + len(after)
        require(a[i:] == z[j:], identity)
        effects.append(
            dict(
                **identity,
                result=group,
                characters_left=len(a),
                characters_right=len(z),
                sha256_left=checksum(a),
                sha256_right=checksum(z),
                diagnostic_spans=len(details),
            )
        )

    seen = set()
    for k, q in ledger.items():
        r = printed[k]
        b = q["bill_id"]
        require(all(q[f] == r[f] for f in ("bill_id", "outcome", "scope", "publication")), k)
        require(r["vote_day"] == q["end_day"], k)
        require(
            r["source"].split("#")[0] == q["named_motion_source"].split("#")[0]
            and r["pdf_sha256"]
            and r["printed"]
            and r["day"],
            k,
        )
        u = (r["source"], r["heading_line"])
        require(u not in seen, k)
        seen.add(u)
        body = normal(r["body"])
        if q["normalized_text_sha256"]:
            require(checksum(body) == q["normalized_text_sha256"], k)
        f = {n: v for n, v in r.items() if n != "body"}
        f.update(
            normalized_sha256=checksum(body),
            characters=len(body),
            next_motion=q["next_passage_key"],
            output_version="",
            output_source="",
            output_sha256="",
            check_html="",
            check_html_sha256="",
        )
        if r["outcome"] == "passed":
            ref = engrossed[b]
            f.update(
                output_version=ref["version"],
                output_source=ref["url"],
                output_sha256=ref["sha256"],
                check_html=ref["partial_html_url"],
                check_html_sha256=ref["partial_html_sha256"],
            )
            direct = primary[b]
            if r["scope"] == "collective":
                require(direct["outcome"] == "vacated" and ledger[direct["key"]]["next_passage_key"] == k, b)
                pair(b, "individual_collective", direct, r)
                pair(b, "collective_engrossed", r, dict(ref, key=ref["version"]))
            pair(
                b,
                "vacated_engrossed" if r["scope"] == "collective" else "passed_engrossed",
                direct,
                dict(ref, key=ref["version"]),
            )
        elif r["outcome"] == "withdrawn":
            x = withdrawals[b]
            require(checksum(body) == x["first_normalized_sha256"], k)
            if q["next_passage_key"]:
                after = printed[q["next_passage_key"]]
                pair(b, "withdrawal_renewal", r, after)
                require(effects[-1]["sha256_right"] == x["next_normalized_sha256"], k)
        elif r["outcome"] == "failed":
            require((b in visits) == bool(q["next_passage_key"]), k)
            if b in visits:
                y = visits[b]
                require(checksum(body) == y["first_normalized_sha256"], k)
                effects.append(
                    dict(
                        bill_id=b,
                        comparison="failed_special",
                        left=k,
                        right=f["next_motion"],
                        result="match" if y["equal_first_second"] == "1" else "changed_on_return",
                        characters_left=y["first_characters"],
                        characters_right=y["second_characters"],
                        sha256_left=y["first_normalized_sha256"],
                        sha256_right=y["second_normalized_sha256"],
                        diagnostic_spans="",
                    )
                )
        else:
            require(r["outcome"] == "vacated" and q["next_passage_key"] in ledger, k)
        inventory.append(f)
    return inventory, effects, changes


def tabulate(effects):
    by = defaultdict(list)
    for r in effects:
        for cohort in (r["bill_id"][:3], "all"):
            by[cohort, r["comparison"]].append(r)
    for (cohort, kind), rs in sorted(by.items()):
        total = Counter(r["result"] for r in rs)
        yield dict(
            cohort=cohort,
            comparison=kind,
            bills=len(rs),
            matches=total["match"],
            secondary_only=total["secondary_only"],
            residual=total["residual"],
            changed_on_return=total["changed_on_return"],
        )


def run(data, out, base=CORRECTED):
    questions = list(load(data / "motions.jsonl.gz"))
    editions = list(load(data / "engrossed.jsonl.gz"))
    refs = {e["bill_id"]: e for e in editions}
    require(len(editions) == len(refs), "Duplicate edition")
    inventory, effects, changes = diagnostics(questions, refs, base)
    totals = list(tabulate(effects))
    dump_csv(out / "printing-locators.csv", inventory)
    dump_csv(out / "text-comparisons.csv", effects)
    dump_csv(out / "text-counts.csv", totals)
    dump_csv(out / "text-flags.csv", list(flags(questions, refs)))
    write_jsonl(out / "text-spans.jsonl.gz", changes)
    print([tuple(t.values())[1:] for t in totals if t["cohort"] == "all"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--data", type=Path, default=DEST)
    cli.add_argument("--base", type=Path, default=CORRECTED, help="Directory of corrected ledger")
    cli.add_argument("--out", type=Path, default=CORRECTED)
    opt = cli.parse_args()
    run(opt.data, opt.out, opt.base)

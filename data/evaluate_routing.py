"""Measure the keyword routing rules against the labelled synthetic requests.

Usage: python data/evaluate_routing.py [--requests data/requests.csv] [--out results/routing_eval.md]
Writes a markdown report with accuracy, per-category precision/recall, a confusion
table and every misrouted request (so the failure cases can be read).
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from routing import load_rules, route

ROOT = Path(__file__).resolve().parent.parent
CATS = ["Price check", "Order change", "Missing documents", "Billing", "Delivery status", "Other"]
PRIS = ["High", "Medium", "Low"]


def confusion(pairs, labels):
    c = Counter(pairs)
    head = "| true \\ predicted | " + " | ".join(labels) + " | recall |\n"
    head += "|---" * (len(labels) + 2) + "|\n"
    lines = []
    for t in labels:
        row = [c[(t, p)] for p in labels]
        tot = sum(row)
        rec = f"{row[labels.index(t)] / tot:.0%}" if tot else "-"
        lines.append(f"| **{t}** | " + " | ".join(str(x) for x in row) + f" | {rec} |")
    prec = []
    for p in labels:
        col = sum(c[(t, p)] for t in labels)
        prec.append(f"{c[(p, p)] / col:.0%}" if col else "-")
    lines.append("| precision | " + " | ".join(prec) + " | |")
    return head + "\n".join(lines) + "\n"


def rel(p: Path) -> str:
    return Path(p).resolve().relative_to(ROOT).as_posix()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", type=Path, default=ROOT / "data" / "requests.csv")
    ap.add_argument("--rules", type=Path, default=ROOT / "data" / "routing_rules.csv")
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "routing_eval.md")
    a = ap.parse_args()

    rules = load_rules(a.rules)
    with open(a.requests, newline="", encoding="utf-8") as f:
        reqs = list(csv.DictReader(f))

    cat_pairs, pri_pairs, misses = [], [], []
    for r in reqs:
        cat, pri = route(r["subject"], r["body"], rules)
        cat_pairs.append((r["true_category"], cat))
        pri_pairs.append((r["true_priority"], pri))
        if cat != r["true_category"] or pri != r["true_priority"]:
            misses.append((r, cat, pri))

    n = len(reqs)
    cat_ok = sum(t == p for t, p in cat_pairs)
    pri_ok = sum(t == p for t, p in pri_pairs)
    both_ok = sum(1 for (tc, pc), (tp, pp) in zip(cat_pairs, pri_pairs) if tc == pc and tp == pp)
    high_true = sum(1 for t, _ in pri_pairs if t == "High")
    high_found = sum(1 for t, p in pri_pairs if t == "High" and p == "High")

    summary = dict(n=n, category_accuracy=round(cat_ok / n, 4), priority_accuracy=round(pri_ok / n, 4),
                   both_correct=round(both_ok / n, 4), high_recall=round(high_found / high_true, 4),
                   rules=len(rules))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.with_suffix(".json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    md = [f"# Routing evaluation\n",
          f"Synthetic data: {n} labelled requests (`{rel(a.requests)}`), {len(rules)} active rules "
          f"(`{rel(a.rules)}`). Reproduce with `python data/evaluate_routing.py --requests {rel(a.requests)} "
          f"--rules {rel(a.rules)} --out {rel(a.out)}`.\n",
          "| metric | value |", "|---|---|",
          f"| category accuracy | {cat_ok}/{n} = {cat_ok / n:.1%} |",
          f"| priority accuracy | {pri_ok}/{n} = {pri_ok / n:.1%} |",
          f"| category and priority both right | {both_ok}/{n} = {both_ok / n:.1%} |",
          f"| High-priority requests flagged High | {high_found}/{high_true} = {high_found / high_true:.1%} |",
          "\n## Category confusion table\n", confusion(cat_pairs, CATS),
          "\n## Priority confusion table\n", confusion(pri_pairs, PRIS),
          f"\n## Misrouted requests ({len(misses)})\n",
          "| id | subject | body (first line) | true | predicted |", "|---|---|---|---|---|"]
    for r, cat, pri in misses:
        first = r["body"].split("\n")[0].replace("|", "/")
        md.append(f"| {r['request_id']} | {r['subject'].replace('|', '/')} | {first} | "
                  f"{r['true_category']} / {r['true_priority']} | {cat} / {pri} |")
    a.out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

"""Compare the live replay (tickets created by the intake flow) with the labels and the Python spec.

Input: results/replay_tickets.json, an export of the Tickets list items created by the replay
(fields: Title, Category, Priority, ReceivedAt, Created, DueAt, RemindAt). The request id is
the "(REQ-xxxx)" suffix that the replay sender adds to the subject.

Usage: python data/evaluate_replay.py
"""
from __future__ import annotations

import csv
import json
import re
import statistics
from datetime import datetime
from pathlib import Path

from routing import load_rules, route

ROOT = Path(__file__).resolve().parent.parent


def ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def main() -> None:
    tickets = json.loads((ROOT / "results" / "replay_tickets.json").read_text(encoding="utf-8"))
    reqs = {r["request_id"]: r for r in csv.DictReader(open(ROOT / "data" / "requests.csv", encoding="utf-8"))}
    rules = load_rules()
    rows, lat = [], []
    for t in tickets:
        m = re.search(r"\((REQ-\d{4})\)\s*$", t["Title"])
        if not m:
            continue
        r = reqs[m.group(1)]
        spec_cat, spec_pri = route(r["subject"], r["body"], rules)
        latency = (ts(t["Created"]) - ts(t["ReceivedAt"])).total_seconds()
        lat.append(latency)
        rows.append(dict(id=r["request_id"], true_cat=r["true_category"], true_pri=r["true_priority"],
                         flow_cat=t["Category"], flow_pri=t["Priority"], spec_cat=spec_cat, spec_pri=spec_pri,
                         latency=latency))
    n = len(rows)
    cat_ok = sum(x["flow_cat"] == x["true_cat"] for x in rows)
    pri_ok = sum(x["flow_pri"] == x["true_pri"] for x in rows)
    parity = sum(x["flow_cat"] == x["spec_cat"] and x["flow_pri"] == x["spec_pri"] for x in rows)
    summary = dict(n=n, flow_category_accuracy=round(cat_ok / n, 4), flow_priority_accuracy=round(pri_ok / n, 4),
                   flow_matches_python_spec=round(parity / n, 4),
                   latency_s=dict(median=statistics.median(lat), max=max(lat), min=min(lat),
                                  under_60s=sum(x < 60 for x in lat)))
    (ROOT / "results" / "replay_eval.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    md = ["# Live replay through the intake flow\n",
          f"{n} labelled synthetic requests sent as emails to the intake mailbox and routed by Flow 1 "
          "(sample: `data/replay_sample.csv`). Latency = ticket created time minus email received time.\n",
          "| metric | value |", "|---|---|",
          f"| category correct (vs label) | {cat_ok}/{n} = {cat_ok / n:.0%} |",
          f"| priority correct (vs label) | {pri_ok}/{n} = {pri_ok / n:.0%} |",
          f"| flow result identical to Python spec | {parity}/{n} = {parity / n:.0%} |",
          f"| email to ticket, median | {statistics.median(lat):.0f} s |",
          f"| email to ticket, max | {max(lat):.0f} s |",
          f"| tickets created in under 60 s | {sum(x < 60 for x in lat)}/{n} |",
          "\n| request | label | flow | python spec | seconds |", "|---|---|---|---|---|"]
    for x in sorted(rows, key=lambda x: x["id"]):
        md.append(f"| {x['id']} | {x['true_cat']} / {x['true_pri']} | {x['flow_cat']} / {x['flow_pri']} | "
                  f"{x['spec_cat']} / {x['spec_pri']} | {x['latency']:.0f} |")
    (ROOT / "results" / "replay_eval.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

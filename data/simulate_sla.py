"""Simulate SLA breaches with and without the 75 % reminder.

This is a simulation, not a field measurement. It replays the 500 synthetic requests
through the routing rules and SLA matrix, then draws how long each owner takes. Both
scenarios use the same random draws per ticket, so the only difference is the reminder.

Assumptions (change them on the command line and re-run):
  * Pickup delay (business hours until the owner starts) ~ lognormal, median = 30 % of SLA.
  * With probability --forget (default 0.20) a ticket is buried in the inbox and pickup
    takes an extra lognormal delay, median = 150 % of SLA.
  * Work time after pickup ~ lognormal, median = 20 % of SLA.
  * Reminder scenario: at 75 % of the SLA, if the ticket is still not picked up, the owner
    gets a Teams/Outlook reminder and reacts with probability --react (default 0.80) after
    an exponential delay with mean 5 % of SLA. Escalation at breach does not change the
    breach rate (it fires after the breach); it is part of the flow, not of this number.
  * SLA is met when closed_at <= due_at. Business hours Mon-Fri 09:00-17:00.

Usage: python data/simulate_sla.py [--runs 200] [--forget 0.2] [--react 0.8]
Also writes data/tickets_history.csv (one run, reminder scenario) for the Power BI import.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
from datetime import datetime
from pathlib import Path

from routing import add_business_hours, load_rules, load_sla, route

ROOT = Path(__file__).resolve().parent.parent
OWNERS = {}
with open(ROOT / "data" / "category_owners.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        OWNERS[r["category"]] = r["owner_email"]


def lognorm(rng: random.Random, median: float, sigma: float = 0.8) -> float:
    return rng.lognormvariate(math.log(median), sigma)


def simulate(reqs, rules, sla, rng, forget, react):
    out = []
    for r in reqs:
        cat, pri = route(r["subject"], r["body"], rules)
        h = sla[pri]["hours"]
        created = datetime.fromisoformat(r["received_at"])
        due = add_business_hours(created, h)
        pickup = lognorm(rng, 0.30 * h)
        if rng.random() < forget:
            pickup += lognorm(rng, 1.50 * h)
        work = lognorm(rng, 0.20 * h)
        reacts = rng.random() < react
        react_delay = rng.expovariate(1 / (0.05 * h))

        remind_at = sla[pri]["reminder_pct"] / 100 * h
        pickup_rem = pickup
        if pickup > remind_at and reacts:
            pickup_rem = min(pickup, remind_at + react_delay)
        res = {}
        for name, p in (("no_reminder", pickup), ("reminder", pickup_rem)):
            close_h = p + work
            res[name] = dict(first_response_h=p, close_h=close_h, breached=close_h > h,
                             reminded=name == "reminder" and pickup > remind_at)
        out.append((r, cat, pri, created, due, res))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--forget", type=float, default=0.20)
    ap.add_argument("--react", type=float, default=0.80)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()

    rules, sla = load_rules(), load_sla()
    with open(ROOT / "data" / "requests.csv", newline="", encoding="utf-8") as f:
        reqs = list(csv.DictReader(f))

    rates = {"no_reminder": [], "reminder": []}
    by_pri = {p: {"no_reminder": [], "reminder": []} for p in sla}
    first = None
    for i in range(a.runs):
        sim = simulate(reqs, rules, sla, random.Random(a.seed + i), a.forget, a.react)
        if first is None:
            first = sim
        for s in rates:
            rates[s].append(sum(x[5][s]["breached"] for x in sim) / len(sim))
            for p in sla:
                sub = [x for x in sim if x[2] == p]
                by_pri[p][s].append(sum(x[5][s]["breached"] for x in sub) / len(sub))

    def stats(v):
        v = sorted(v)
        return dict(mean=round(statistics.mean(v), 4), p05=round(v[int(0.05 * len(v))], 4),
                    p95=round(v[int(0.95 * len(v)) - 1], 4))

    summary = dict(runs=a.runs, tickets=len(reqs), forget=a.forget, react=a.react,
                   no_reminder=stats(rates["no_reminder"]), reminder=stats(rates["reminder"]),
                   by_priority={p: {s: stats(by_pri[p][s]) for s in by_pri[p]} for p in by_pri})
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "sla_simulation.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    md = ["# SLA breach simulation: no reminders vs 75 % reminder\n",
          f"Simulated, synthetic data. {len(reqs)} requests, {a.runs} runs, forget={a.forget}, "
          f"react={a.react}. Reproduce with `python data/simulate_sla.py`. Assumptions are in the "
          "script docstring.\n",
          "| scenario | breach rate (mean) | 90 % range over runs |", "|---|---|---|"]
    for s in ("no_reminder", "reminder"):
        st = summary[s]
        md.append(f"| {s.replace('_', ' ')} | {st['mean']:.1%} | {st['p05']:.1%} – {st['p95']:.1%} |")
    md += ["\n| priority | no reminder | reminder |", "|---|---|---|"]
    for p in sla:
        md.append(f"| {p} | {summary['by_priority'][p]['no_reminder']['mean']:.1%} | "
                  f"{summary['by_priority'][p]['reminder']['mean']:.1%} |")
    (ROOT / "results" / "sla_simulation.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # history file for Power BI / SharePoint bulk import (run 1, reminder scenario)
    hist = ROOT / "data" / "tickets_history.csv"
    with open(hist, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ticket_id", "created_at", "requester", "channel", "subject", "category", "priority",
                    "owner", "status", "due_at", "first_response_at", "closed_at", "breached", "reminded"])
        for r, cat, pri, created, due, res in first:
            x = res["reminder"]
            w.writerow([r["request_id"].replace("REQ", "TKT"), created.isoformat(timespec="minutes"),
                        r["requester"], r["channel"], r["subject"], cat, pri, OWNERS[cat], "Closed",
                        due.isoformat(timespec="minutes"),
                        add_business_hours(created, x["first_response_h"]).isoformat(timespec="minutes"),
                        add_business_hours(created, x["close_h"]).isoformat(timespec="minutes"),
                        "Yes" if x["breached"] else "No", "Yes" if x["reminded"] else "No"])
    print(json.dumps({k: summary[k] for k in ("no_reminder", "reminder")}, indent=2))


if __name__ == "__main__":
    main()

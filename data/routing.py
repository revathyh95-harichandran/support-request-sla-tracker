"""Reference implementation of the intake routing and SLA logic.

The Power Automate intake flow applies the same steps, reading the same config lists:
  1. text = lower(subject + " " + body), punctuation replaced by spaces, wrapped in spaces
  2. a keyword matches when " " + keyword appears in text (word-start match, so
     "price" also matches "prices" but "eta" does not match "details")
  3. rules are checked in rule_order; the first category rule that matches wins,
     no match -> "Other"; the first priority rule that matches wins, no match -> "Medium"
  4. due_at = created_at + SLA business hours (see add_business_hours)

This file exists so the rules can be measured offline against labelled data and
so the flow's behaviour has a readable, testable spec.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, time
from pathlib import Path

DATA = Path(__file__).resolve().parent
PUNCT = re.compile(r"[^\w\s]")


@dataclass(frozen=True)
class Rule:
    order: int
    rule_type: str
    keyword: str
    category: str
    priority: str


def load_rules(path: Path = DATA / "routing_rules.csv") -> list[Rule]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["active"].strip().lower() == "yes"]
    rules = [
        Rule(int(r["rule_order"]), r["rule_type"], r["keyword"].lower().strip(),
             r["category"], r["priority"])
        for r in rows
    ]
    return sorted(rules, key=lambda r: r.order)


def load_sla(path: Path = DATA / "sla_matrix.csv") -> dict[str, dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return {r["priority"]: {"hours": float(r["sla_business_hours"]),
                                "reminder_pct": float(r["reminder_pct"])}
                for r in csv.DictReader(f)}


def normalise(subject: str, body: str) -> str:
    text = PUNCT.sub(" ", f"{subject} {body}".lower())
    return " " + " ".join(text.split()) + " "


def route(subject: str, body: str, rules: list[Rule]) -> tuple[str, str]:
    text = normalise(subject, body)
    category = next((r.category for r in rules
                     if r.rule_type == "category" and " " + r.keyword in text), "Other")
    priority = next((r.priority for r in rules
                     if r.rule_type == "priority" and " " + r.keyword in text), "Medium")
    return category, priority


# ---- business hours -------------------------------------------------------
DAY_START = time(9, 0)
DAY_END = time(17, 0)
HOURS_PER_DAY = 8


def _next_open(dt: datetime) -> datetime:
    """Move dt forward to the next moment inside business hours."""
    while True:
        if dt.weekday() >= 5:
            dt = datetime.combine(dt.date() + timedelta(days=7 - dt.weekday()), DAY_START)
        elif dt.time() < DAY_START:
            dt = datetime.combine(dt.date(), DAY_START)
        elif dt.time() >= DAY_END:
            dt = datetime.combine(dt.date() + timedelta(days=1), DAY_START)
        else:
            return dt


def add_business_hours(start: datetime, hours: float) -> datetime:
    """Mon-Fri 09:00-17:00 local time; public holidays are not modelled."""
    dt = _next_open(start)
    remaining = timedelta(hours=hours)
    while remaining > timedelta(0):
        end_of_day = datetime.combine(dt.date(), DAY_END)
        left_today = end_of_day - dt
        if remaining <= left_today:
            return dt + remaining
        remaining -= left_today
        dt = _next_open(end_of_day)
    return dt


def business_hours_between(a: datetime, b: datetime) -> float:
    """Business hours elapsed from a to b (0 if b <= a)."""
    if b <= a:
        return 0.0
    total = timedelta(0)
    dt = _next_open(a)
    while dt < b:
        end_of_day = datetime.combine(dt.date(), DAY_END)
        total += min(end_of_day, b) - dt
        dt = _next_open(end_of_day)
    return total.total_seconds() / 3600

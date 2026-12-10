"""Generate synthetic B2B sales-support requests with true labels.

All data is synthetic. Customer names, order numbers and people are made up.

Output: data/requests.csv with
  request_id, received_at, channel, requester, subject, body, true_category, true_priority

Design choices (so the routing test is not too easy):
  * about 10 % of messages get a typo in one word (e.g. "invocie")
  * some messages mention two topics (e.g. a wrong price on an invoice -> Billing)
  * some urgent messages say so without a trigger word ("the truck leaves at 2pm")
  * a few messages fit no category ("Other")

Usage: python data/generate_requests.py [--n 500] [--seed 42]
       python data/generate_requests.py --holdout --seed 2026 --out data/requests_holdout.csv
"""
from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parent / "requests.csv"

CUSTOMERS = ["Nordwerk Industrie", "Halvorsen Trading", "Brightline Components", "Kessler Maschinenbau",
             "Avalon Packaging", "Rheintal Logistik", "Sundstrom Tools", "Meridian Electrics",
             "Oakfield Supplies", "Vantoor Plastics", "Lindqvist Hydraulics", "Paloma Foods"]
FIRST = ["Anna", "Jonas", "Lea", "Mehmet", "Sofia", "Lukas", "Marta", "Tobias", "Ines", "Piotr",
         "Clara", "Daniel", "Yuki", "Noah", "Elif", "Ravi"]
LAST = ["Becker", "Kowalski", "Hansen", "Yilmaz", "Rossi", "Weber", "Novak", "Schulz", "Larsen",
        "Fischer", "Moreau", "Brandt"]
PRODUCTS = ["M8 hex bolts", "hydraulic hose DN12", "pallet wrap 23my", "sensor module S-40",
            "cable gland PG9", "bearing 6204-2RS", "gasket kit GK-7", "control relay CR-24"]

# (subject, body) templates per category. {o}=order no, {p}=product, {q}=quantity, {c}=customer
TEMPLATES: dict[str, list[tuple[str, str]]] = {
    "Price check": [
        ("Price request {p}", "Hello, can you send me your current price for {q} pcs of {p}? Thanks"),
        ("Quote needed", "Please quote {q} x {p} incl. delivery to our plant."),
        ("Pricing for next year", "We are planning our budget. What will the pricing for {p} be from January?"),
        ("Discount for larger volume?", "If we order {q} units of {p}, is there a volume discount?"),
        ("Re: offer {o}", "Is the offer from last month still valid for {p}? We would like to order soon."),
        ("Cost of {p}", "How much does {p} cost per unit at {q} pcs?"),
    ],
    "Order change": [
        ("Change order {o}", "Please change order {o}: quantity of {p} should be {q} instead."),
        ("Order {o} - quantity", "Could you change the quantity on order {o} to {q} pcs?"),
        ("Cancel line 2 of {o}", "We need to cancel line 2 ({p}) on order {o}."),
        ("New delivery address for {o}", "Please update the delivery address for order {o} to our warehouse in Halle."),
        ("Amend PO {o}", "We need to amend PO {o}, add {q} x {p}."),
        ("Add item to {o}", "Can you still add {q} x {p} to order {o} before it ships?"),
    ],
    "Missing documents": [
        ("Certificate missing {o}", "The material certificate for {p} on order {o} was not in the shipment."),
        ("Delivery note {o}", "We did not receive the delivery note for order {o}. Please send it."),
        ("Datasheet request", "Can you send the datasheet for {p}?"),
        ("Packing list missing", "Shipment for {o} arrived without a packing list."),
        ("Proof of delivery for {o}", "Our accounts team needs proof of delivery for order {o}."),
        ("Docs for {o}", "Customs is asking for the export paperwork for {o}. Can you share it?"),
    ],
    "Billing": [
        ("Invoice {o}", "We received invoice for {o} twice. Please check."),
        ("Wrong price on invoice", "The price on the invoice for {o} is higher than in the order confirmation."),
        ("Credit note request", "Please issue a credit note for the damaged {p} on {o}."),
        ("Payment confirmation", "Can you confirm you received our payment for {o}?"),
        ("Billing address", "Please update our billing address for future invoices."),
        ("Overcharged on {o}", "I think we were charged twice for {o}. Can finance look at it?"),
    ],
    "Delivery status": [
        ("Where is my order {o}?", "Where is my order {o}? It was due yesterday."),
        ("Tracking number {o}", "Can you send the tracking number for {o}?"),
        ("Has {o} shipped?", "Has order {o} shipped yet?"),
        ("ETA for {o}", "What is the ETA for the {p} on {o}?"),
        ("Order {o} not arrived", "Order {o} has not arrived at our site."),
        ("When will {o} come?", "Our warehouse is asking when {o} will be delivered."),
    ],
    "Other": [
        ("Meeting next month", "Would you be available for a review meeting in your office next month?"),
        ("New contact person", "From next week Clara Weber will be our new buyer."),
        ("Thank you", "Thanks for the quick help last week."),
        ("Holiday closing", "Our plant is closed from 23 Dec to 2 Jan."),
    ],
}

# category mix (shares roughly like a real sales-support desk)
# Separate phrasing pool for the held-out test set. Written once and never used to tune
# the rules, so accuracy on it shows how the rules cope with wording they were not built for.
HOLDOUT_TEMPLATES: dict[str, list[tuple[str, str]]] = {
    "Price check": [
        ("Prices for {p}", "Could you tell us what {q} pieces of {p} would cost us?"),
        ("Request for quotation", "We kindly ask for your best offer on {q} x {p}."),
        ("{p} - price per unit?", "What is your unit price for {p} at a volume of {q}?"),
        ("Rates 2027", "Please share the new price list for next year."),
    ],
    "Order change": [
        ("Update to our order {o}", "We have to reduce {p} on order {o} to {q} pcs."),
        ("Please cancel {o}", "Please cancel order {o} completely, the project was stopped."),
        ("Modify {o}", "Can you modify {o} so that {p} ships in two parts?"),
        ("{o} quantity correction", "Small correction for {o}: we need {q} pcs, not the amount in the PO."),
    ],
    "Missing documents": [
        ("Need CoC for {o}", "Please send the certificate of conformity for {p} from {o}."),
        ("Documents for customs {o}", "Customs is holding {o}, we need the commercial documents."),
        ("Technical data {p}", "Do you have a technical datasheet for {p} in German?"),
        ("No delivery note in box", "The parcel for {o} came without any delivery note."),
    ],
    "Billing": [
        ("Question about invoice {o}", "The VAT on your invoice for {o} looks wrong."),
        ("Duplicate charge {o}", "We were billed twice for order {o}."),
        ("Payment terms", "Can we switch to 60 days payment terms?"),
        ("Credit for return {o}", "When will we get the credit note for the returned {p}?"),
    ],
    "Delivery status": [
        ("Status of {o}", "Can you give me the status of delivery for {o}?"),
        ("{o} still not here", "We are still waiting for {o}, it has not arrived."),
        ("Shipping date {o}", "When does {o} leave your warehouse?"),
        ("Track and trace {o}", "Please share the tracking link for {o}."),
    ],
    "Other": [
        ("Visit at our site", "Our engineer would like to visit your plant in March."),
        ("Supplier survey", "Please fill in our annual supplier survey by end of month."),
        ("Change of bank details", "Please note our new company address from 1 January."),
    ],
}
HOLDOUT_HIGH = ["Very urgent!", "Our customer is waiting for this.", "Production is blocked.",
                "We need this within the hour.", "Critical for a shipment tonight."]
HOLDOUT_LOW = ["Not time critical.", "No rush at all.", "Low priority."]

CATEGORY_WEIGHTS = {"Price check": 24, "Order change": 20, "Missing documents": 15,
                    "Billing": 14, "Delivery status": 21, "Other": 6}

HIGH_EXPLICIT = ["This is urgent.", "URGENT please.", "We are blocked until we have this.",
                 "Customer waiting on the phone.", "Please answer asap.", "Our line is down.",
                 "Need it today."]
HIGH_IMPLICIT = ["The truck leaves at 2pm, we need an answer before that.",
                 "Production stops tomorrow morning without it.",
                 "Our customer threatens a penalty if this is late."]
LOW_EXPLICIT = ["No rush.", "When you have time.", "FYI.", "Next week is fine."]
LOW_IMPLICIT = ["Just for our records.", "Whenever it suits you."]

TYPO_WORDS = ["price", "quote", "invoice", "certificate", "delivery", "tracking", "order",
              "cancel", "payment", "datasheet", "shipped", "urgent", "change", "quantity"]


def typo(word: str, rng: random.Random) -> str:
    if len(word) < 4:
        return word
    i = rng.randrange(1, len(word) - 2)
    return word[:i] + word[i + 1] + word[i] + word[i + 2:]  # swap two letters


def add_typo(text: str, rng: random.Random) -> str:
    for w in rng.sample(TYPO_WORDS, len(TYPO_WORDS)):
        idx = text.lower().find(w)
        if idx >= 0:
            orig = text[idx:idx + len(w)]
            return text[:idx] + typo(orig, rng) + text[idx + len(w):]
    return text


def random_received(rng: random.Random, start: datetime, days: int) -> datetime:
    """Mostly business hours on weekdays, some evening and weekend mail."""
    while True:
        d = start + timedelta(days=rng.randrange(days))
        weekend = d.weekday() >= 5
        if weekend and rng.random() > 0.08:
            continue
        hour = rng.choices(range(24), weights=[1, 1, 1, 1, 1, 1, 2, 4, 8, 10, 10, 9,
                                               7, 9, 10, 9, 8, 5, 3, 2, 2, 1, 1, 1])[0]
        return d.replace(hour=hour, minute=rng.randrange(60), second=0)


def generate(n: int, seed: int, holdout: bool = False) -> list[dict]:
    rng = random.Random(seed)
    templates = HOLDOUT_TEMPLATES if holdout else TEMPLATES
    high_explicit = HOLDOUT_HIGH if holdout else HIGH_EXPLICIT
    low_explicit = HOLDOUT_LOW if holdout else LOW_EXPLICIT
    start = datetime(2026, 9, 1)
    cats = list(CATEGORY_WEIGHTS)
    rows = []
    for i in range(n):
        cat = rng.choices(cats, weights=[CATEGORY_WEIGHTS[c] for c in cats])[0]
        subj, body = rng.choice(templates[cat])
        fill = dict(o=f"SO-{rng.randrange(40000, 49999)}", p=rng.choice(PRODUCTS),
                    q=rng.choice([20, 50, 100, 250, 500, 1000]), c=rng.choice(CUSTOMERS))
        subj, body = subj.format(**fill), body.format(**fill)

        r = rng.random()
        if r < 0.17:
            pri, extra = "High", rng.choice(high_explicit)
        elif r < 0.22:
            pri, extra = "High", rng.choice(HIGH_IMPLICIT)
        elif r < 0.33:
            pri, extra = "Low", rng.choice(low_explicit)
        elif r < 0.37:
            pri, extra = "Low", rng.choice(LOW_IMPLICIT)
        else:
            pri, extra = "Medium", ""
        if cat == "Other" and pri == "High":
            pri, extra = "Low", rng.choice(low_explicit)
        first, last = rng.choice(FIRST), rng.choice(LAST)
        customer = fill["c"]
        body = f"{body} {extra}".strip() + f"\n\nBest regards\n{first} {last}\n{customer}"

        if rng.random() < 0.10:
            if rng.random() < 0.5:
                subj = add_typo(subj, rng)
            else:
                body = add_typo(body, rng)

        domain = customer.split()[0].lower() + ".example"
        rows.append(dict(
            request_id=f"REQ-{i + 1:04d}",
            received_at=random_received(rng, start, 91).isoformat(timespec="minutes"),
            channel=rng.choices(["email", "form"], weights=[65, 35])[0],
            requester=f"{first.lower()}.{last.lower()}@{domain}",
            subject=subj, body=body, true_category=cat, true_priority=pri,
        ))
    rows.sort(key=lambda r: r["received_at"])
    for i, r in enumerate(rows):
        r["request_id"] = f"REQ-{i + 1:04d}"
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--holdout", action="store_true", help="use the held-out phrasing pool")
    a = ap.parse_args()
    rows = generate(a.n, a.seed, a.holdout)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} requests to {a.out}")


if __name__ == "__main__":
    main()

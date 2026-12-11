# Test cases

Run on 11 Dec 2026 against the live build (SharePoint site *Sales Support*, the four flows of the
*Support SLA Tracker* solution v1.0.0.5, the canvas app and the published Power BI report).
Routing cases were sent as real emails through the intake mailbox with the test sender flow
(`ReplayQueue` list → email with `[Support]` in the subject). Ticket ids are the ones the flows created.

Expected routing results are the ones the Python reference (`data/routing.py`) gives; the unit
tests for that reference are in `tests/test_routing.py` (12 tests, all pass with
`python -m unittest discover -s tests`).

## Routing (Flow 1)

| ID | Email (subject / body) | Expected | Result in the Tickets list | Pass |
|---|---|---|---|---|
| TC01 | Price request M8 hex bolts / "… This is urgent." | Price check / High | TKT-0591 Price check / High | ✅ |
| TC02 | Change order SO-41001 / "… No rush." | Order change / Low | TKT-0586 Order change / Low | ✅ |
| TC03 | Certificate missing | Missing documents / Medium | TKT-0590 Missing documents / Medium | ✅ |
| TC04 | Wrong price on invoice (billing rule must win over price) | Billing / Medium | TKT-0584 Billing / Medium | ✅ |
| TC05 | Tracking number SO-41004 | Delivery status / Medium | TKT-0581 Delivery status / Medium | ✅ |
| TC06 | Thank you (no keyword) | Other / Medium | TKT-0583 Other / Medium | ✅ |
| TC07 | Has SO-41005 shipped? / "Customer waiting …" | Delivery status / High | TKT-0582 Delivery status / High | ✅ |
| TC08 | "Invocie" (typo) | Other / Medium (known limitation: keywords do not catch typos) | TKT-0593 Other / Medium | ✅ |
| TC09 | Contact details ("eta" must only match at a word start) | Other / Medium | TKT-0592 Other / Medium | ✅ |
| TC10 | "PRICE?! for gaskets" (case and punctuation) | Price check / Medium | TKT-0585 Price check / Medium | ✅ |
| TC11 | "URGENT: datasheet" | Missing documents / High | TKT-0588 Missing documents / High | ✅ |

## Ticket lifecycle

| ID | Step | Expected | Result | Pass |
|---|---|---|---|---|
| TC12 | New ticket created (Flow 2) | Owner gets "New ticket …" email | Assignment emails arrived for every replay ticket (e.g. "New ticket TKT-0536 (High)"); Flow 2 run history all *Succeeded* | ✅ |
| TC13 | Owner sets TKT-0526 to *In progress* (Flow 4) | `FirstResponseAt` stamped | Stamped 12:11:17 UTC, about 30 s after the change | ✅ |
| TC14 | Owner closes TKT-0526 before its due time | `ClosedAt` stamped, `Breached` = No, requester gets "is closed" email | ClosedAt 12:12:32 UTC, Breached No, email received | ✅ |
| TC15 | TKT-0527 closed after its due time (DueAt moved into the past) | `Breached` = Yes | Breached Yes, ClosedAt stamped, close email received | ✅ |
| TC16 | TKT-0528: reminder time passed, due time not passed (Flow 3) | Reminder email, `Reminded` = Yes, no escalation | Reminded Yes, Escalated No | ✅ |
| TC17 | TKT-0529: due time passed (Flow 3) | Reminder + escalation email to owner and team lead, `Escalated` and `Breached` = Yes | Reminded Yes, Escalated Yes, Breached Yes (run screenshot: `flows/flow3-reminder-escalation-run.png`) | ✅ |
| TC18 | TKT-0530 closed with reminder and due time in the past | No reminder, no escalation | Reminded No, Escalated No | ✅ |
| TC19 | Config change: same email before and after adding the keyword *conformity* to the RoutingRules list (no flow edit) | Before: Other. After: Missing documents | TKT-0587 Other → TKT-0589 Missing documents (rule switched off again after the test) | ✅ |
| TC20 | Email without `[Support]` in the subject | No ticket | No ticket after 10 minutes | ✅ |
| TC21 | Owner opens the *My tickets* app, changes status and adds a note | Status saved, note appended with timestamp, Flow 4 reacts | TKT-0501 set to *In progress* with a note: status saved, note stored as `11.12. 13:24 <owner name>: …`, FirstResponseAt stamped 12:24:34 UTC by Flow 4 (screenshot: `app/screenshots/my-tickets.png`) | ✅ |
| TC22 | Power BI semantic model refresh in the service | Refresh succeeds, schedule set | On-demand refresh succeeded 11 Dec 13:09; daily schedule 07:00 (Berlin) | ✅ |

## Speed (50-request replay)

50 labelled requests from `data/replay_sample.csv` were emailed to the intake mailbox. All 50 became
tickets; email-received to ticket-created took 17 s at best, 22 s median and 30 s at worst.
Details: `results/replay_eval.md`.

**Result: 22 of 22 cases pass.**

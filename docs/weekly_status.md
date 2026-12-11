# Weekly status: manual Excel vs dashboard

Before the tracker, the team lead built the weekly status from the shared inbox by hand. These are
the steps of that report, written down one by one so they can be counted:

1. Open the shared inbox and filter on the last 7 days.
2. Export the messages (or copy subject, sender, received date) into Excel.
3. Remove replies, auto-replies and internal mails that are not requests.
4. Read each request and type a category into a new column.
5. Ask the team who is handling which request and type the owner into a column.
6. Look in *Sent items* for the first answer to each request and type its date.
7. Mark which requests are finished.
8. Work out, for every request, whether the promised time was kept (business hours, by hand).
9. Build a pivot table: requests by category.
10. Count open requests and late requests.
11. Copy the numbers and the pivot into the status email and send it.

**11 manual steps, every week**, and steps 4, 5 and 8 depend on people remembering things.

With the tracker:

| | manual Excel | dashboard |
|---|---|---|
| manual steps per week | 11 | 0 (open the report) |
| where category / owner / first response / breach come from | typed by hand | written by the flows when the ticket is created, picked up and closed |
| time to update the numbers | not measured (depends on the person) | service refresh of the whole Tickets list: 3 s (refresh history, 11 Dec 2026, 13:09:11 → 13:09:14) |
| how often | once a week | every morning at 07:00, plus on demand |

The 3 s refresh is the measured run in the Power BI service. The manual time was not measured, so
the README only compares the number of steps.

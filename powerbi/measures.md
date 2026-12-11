# Power BI measures

Model: one table, `Tickets`, loaded from the SharePoint list *Tickets* (`SharePoint.Tables`,
implementation 2.0). The Power Query step keeps the columns the report needs, converts all
date-times to UTC, and adds two columns:

| column | how it is computed | why |
|---|---|---|
| `CreatedWeek` | Monday of the week of `CreatedAt` | weekly charts |
| `FirstResponseHours` | `FirstResponseAt − CreatedAt` in hours (calendar hours) | first-response time |

Times stay in UTC so that a refresh in the Power BI service (which runs in UTC) gives the same
numbers as a refresh in Desktop.

## Measures

| measure | DAX | what it answers |
|---|---|---|
| Ticket count | `COUNTROWS(Tickets)` | volume in the current filter |
| Open backlog | `CALCULATE(COUNTROWS(Tickets), Tickets[Status] <> "Closed")` | how much work is waiting |
| Overdue open | `CALCULATE(COUNTROWS(Tickets), Tickets[Status] <> "Closed", Tickets[DueAt] < UTCNOW())` | promises already broken and still open |
| Closed tickets | `CALCULATE(COUNTROWS(Tickets), Tickets[Status] = "Closed")` | denominator for the breach rate |
| Breached closed | `CALCULATE(COUNTROWS(Tickets), Tickets[Status] = "Closed", Tickets[Breached] = TRUE())` | closed after the due time |
| SLA breach % | `DIVIDE([Breached closed], [Closed tickets])` | share of closed tickets that missed the SLA |
| Median first response (h) | `MEDIAN(Tickets[FirstResponseHours])` | typical time until someone picks a ticket up |
| Reminded % | `DIVIDE(CALCULATE(COUNTROWS(Tickets), Tickets[Reminded] = TRUE()), [Ticket count])` | how often the 75 % reminder was needed |

Notes:

- The breach rate only counts **closed** tickets. An open ticket can still be closed in time, so
  counting it would mix two different questions. Open tickets past their due time are shown
  separately as *Overdue open*.
- `Breached` is written by the flows: Flow 3 sets it when an open ticket passes its due time,
  Flow 4 sets it when a ticket is closed after its due time. The report does not recompute it.
- The median is used for first response because a few tickets picked up after a weekend would
  pull an average up a lot.

## Report page *Weekly status*

Cards: open backlog, overdue (open), SLA breach % (closed), median first response, tickets.
Charts: volume by category, tickets per week, SLA breach % by week, a table by priority.
Slicers: priority, category.

The report replaces the manual weekly status in Excel (see `docs/weekly_status.md`).
The semantic model is published to the Power BI service and refreshes every day at 07:00
(Europe/Berlin).

## Rebuild

`python tools/build_powerbi.py` writes the project files. Open `powerbi/SupportTracker.pbip` in
Power BI Desktop, sign in to SharePoint with a work account (*Microsoft account* option), refresh.
To point it at another site, change the `SiteUrl` parameter.

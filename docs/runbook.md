# Runbook

How a sales support team runs the tracker day to day, and how to change it without editing flows.

## What runs where

| piece | where | trigger |
|---|---|---|
| Flow 1 · Intake and routing | Power Automate (solution *Support SLA Tracker*) | new email in the intake mailbox with `[Support]` in the subject |
| Flow 2 · Assignment notice | Power Automate | new item in *Tickets* |
| Flow 3 · Reminder and escalation | Power Automate | every hour, Mon–Fri 08:00–18:00 (Europe/Berlin) |
| Flow 4 · First response and close | Power Automate | item changed in *Tickets* |
| My tickets app | Power Apps (canvas) | owners open it |
| Weekly status | Power BI service, *My workspace* → *SupportTracker* | refresh daily 07:00 |
| Data and config | SharePoint site *Sales Support* | lists *Tickets*, *RoutingRules*, *SlaMatrix*, *CategoryOwners*, *Settings* |

## Daily use

- **Owners** open *My tickets*. The list shows their open tickets, most urgent first; overdue ones
  are red. Pick a ticket, set the status, write what was done or promised, *Save*. The first status
  change stamps the first-response time; *Closed* stamps the close time and emails the requester.
- **Team lead** gets the escalation emails and looks at the *Weekly status* report.
- A request that should not be a ticket (spam, internal) is set to *Closed* with a note.

## Change things without touching the flows

| to change | edit | takes effect |
|---|---|---|
| a keyword, its category or priority | a row in **RoutingRules** (`Title` = keyword, `RuleOrder`, `RuleType` = category/priority, `Active`) | next email (test TC19) |
| the order rules are checked in | `RuleOrder` (lowest first; first match wins) | next email |
| SLA hours or the reminder point | **SlaMatrix** (priority in `Title`, `SlaBusinessHours`, `ReminderPct`) | next new ticket |
| who owns a category | **CategoryOwners** (category in `Title`, `OwnerEmail`) | next new ticket |
| business hours, time zone, team lead | **Settings** (key in `Title`, value in `Value`: `timezone`, `day_start_hour`, `day_end_hour`, `team_lead_email`) | next run of Flow 1 / Flow 3 |

Rules match whole-word starts on the lower-cased subject + body, so `eta` matches "ETA?" but not
"details". Keep the CSV copies in `data/` in step with the lists and run
`python data/evaluate_routing.py` after a change to see what it does to accuracy.

## Business hours

Mon–Fri, 09:00–17:00, Europe/Berlin (`W. Europe Standard Time`). Public holidays are not modelled:
a ticket that arrives before a holiday gets a due time on the holiday. SLA: High 4, Medium 8,
Low 24 business hours; reminder at 75 %.

## When something goes wrong

| symptom | check |
|---|---|
| email but no ticket | subject has `[Support]`? Flow 1 run history; Outlook connection still signed in |
| no reminder emails | Flow 3 is on; it only runs on workdays 08–18; the ticket has `RemindAt` and `Reminded` = No |
| dashboard numbers old | Power BI → semantic model *SupportTracker* → refresh history; SharePoint credentials expired → *Edit credentials* (OAuth2) |
| flow fails after an import | connection references need a connection: open the solution → *Connection references* |

## Deploy to another environment

1. `python tools/build_solution.py --version X.Y.Z.W` builds `build/SupportSlaTracker.zip`.
2. `pac auth create`, then `pac solution import --path build/SupportSlaTracker.zip --settings-file build/deploymentSettings.json`
   (the settings file maps the two connection references to connections in the target environment).
3. Create the SharePoint lists (see *Lists and columns* below) and change the site and list ids at the
   top of `tools/build_solution.py` before building.
4. `python tools/build_powerbi.py --site <site url>`, open the `.pbip`, refresh, publish, set the
   refresh schedule and OAuth2 credentials in the service.

## Lists and columns

| list | columns |
|---|---|
| **Tickets** | `Title`, `TicketId`, `CreatedAt`, `ReceivedAt`, `Requester`, `Channel` (email/form), `Body`, `Category`, `Priority` (High/Medium/Low), `OwnerEmail`, `Status` (New/In progress/Waiting/Closed), `RemindAt`, `DueAt`, `FirstResponseAt`, `ClosedAt`, `Breached`, `Reminded`, `Escalated` (yes/no), `Notes` |
| **RoutingRules** | `Title` (keyword), `RuleOrder`, `RuleType` (category/priority), `Category`, `Priority`, `Active` |
| **SlaMatrix** | `Title` (priority), `SlaBusinessHours`, `ReminderPct` |
| **CategoryOwners** | `Title` (category), `OwnerEmail` |
| **Settings** | `Title` (key), `Value` |

The CSV files in `data/` (`routing_rules.csv`, `sla_matrix.csv`, `category_owners.csv`,
`business_hours.csv`) hold the same content as the config lists.

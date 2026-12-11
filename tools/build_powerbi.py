"""Write the Power BI project (PBIP) for the support dashboard.

Output: powerbi/SupportTracker.pbip plus SupportTracker.SemanticModel (TMDL) and
SupportTracker.Report (report.json). Open the .pbip in Power BI Desktop, sign in to
SharePoint when asked, and refresh.

Usage: python tools/build_powerbi.py [--site URL]
"""
from __future__ import annotations

import argparse
import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "powerbi"
NAME = "SupportTracker"
NS = uuid.UUID("0b8e3c2a-5b7d-4a51-9c11-2f6e3d9a7b10")


def tag(key: str) -> str:
    return str(uuid.uuid5(NS, key))


# ------------------------------------------------------------------ model
COLUMNS = [  # name, dataType, formatString, summarizeBy
    ("ID", "int64", "0", "none"),
    ("TicketId", "string", None, "none"),
    ("Title", "string", None, "none"),
    ("Requester", "string", None, "none"),
    ("Channel", "string", None, "none"),
    ("Category", "string", None, "none"),
    ("Priority", "string", None, "none"),
    ("OwnerEmail", "string", None, "none"),
    ("Status", "string", None, "none"),
    ("CreatedAt", "dateTime", "yyyy-mm-dd hh:nn", "none"),
    ("DueAt", "dateTime", "yyyy-mm-dd hh:nn", "none"),
    ("FirstResponseAt", "dateTime", "yyyy-mm-dd hh:nn", "none"),
    ("ClosedAt", "dateTime", "yyyy-mm-dd hh:nn", "none"),
    ("Breached", "boolean", None, "none"),
    ("Reminded", "boolean", None, "none"),
    ("Escalated", "boolean", None, "none"),
    ("CreatedWeek", "dateTime", "dd mmm", "none"),
    ("FirstResponseHours", "double", "0.0", "none"),
]

M_QUERY = """let
    Source = SharePoint.Tables(SiteUrl, [Implementation = "2.0", ViewMode = "All"]),
    Items = Source{[Title = "Tickets"]}[Items],
    Keep = Table.SelectColumns(Items, {"ID", "TicketId", "Title", "Requester", "Channel", "Category", "Priority",
        "OwnerEmail", "Status", "CreatedAt", "DueAt", "FirstResponseAt", "ClosedAt", "Breached", "Reminded", "Escalated"}),
    // SharePoint stores UTC; the model keeps UTC so refresh on the service gives the same numbers
    ToUtc = (v) => if v = null then null else DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.From(v), 0)),
    Times = Table.TransformColumns(Keep, {{"CreatedAt", ToUtc}, {"DueAt", ToUtc}, {"FirstResponseAt", ToUtc}, {"ClosedAt", ToUtc}}),
    Typed = Table.TransformColumnTypes(Times, {{"ID", Int64.Type}, {"TicketId", type text}, {"Title", type text},
        {"Requester", type text}, {"Channel", type text}, {"Category", type text}, {"Priority", type text},
        {"OwnerEmail", type text}, {"Status", type text}, {"CreatedAt", type datetime}, {"DueAt", type datetime},
        {"FirstResponseAt", type datetime}, {"ClosedAt", type datetime}, {"Breached", type logical},
        {"Reminded", type logical}, {"Escalated", type logical}}),
    Week = Table.AddColumn(Typed, "CreatedWeek", each DateTime.From(Date.StartOfWeek(Date.From([CreatedAt]), Day.Monday)), type datetime),
    // elapsed (calendar) hours from ticket creation to first response
    FirstResp = Table.AddColumn(Week, "FirstResponseHours", each if [FirstResponseAt] = null then null
        else Duration.TotalHours([FirstResponseAt] - [CreatedAt]), type number)
in
    FirstResp"""

MEASURES = [  # name, expression, format, description
    ("Ticket count", "COUNTROWS(Tickets)", "0", "All tickets in the current filter."),
    ("Open backlog", 'CALCULATE(COUNTROWS(Tickets), Tickets[Status] <> "Closed")', "0",
     "Tickets not yet closed."),
    ("Overdue open", 'CALCULATE(COUNTROWS(Tickets), Tickets[Status] <> "Closed", Tickets[DueAt] < UTCNOW())', "0",
     "Open tickets whose due time has passed (DueAt is stored in UTC)."),
    ("Closed tickets", 'CALCULATE(COUNTROWS(Tickets), Tickets[Status] = "Closed")', "0", "Closed tickets."),
    ("Breached closed", 'CALCULATE(COUNTROWS(Tickets), Tickets[Status] = "Closed", Tickets[Breached] = TRUE())', "0",
     "Closed tickets that missed the SLA."),
    ("SLA breach %", "DIVIDE([Breached closed], [Closed tickets])", "0.0%",
     "Share of closed tickets that were closed after their due time."),
    ("Median first response (h)", "MEDIAN(Tickets[FirstResponseHours])", "0.0",
     "Median elapsed hours from ticket creation to first response."),
    ("Reminded %", "DIVIDE(CALCULATE(COUNTROWS(Tickets), Tickets[Reminded] = TRUE()), [Ticket count])", "0.0%",
     "Share of tickets that needed the 75 % reminder."),
]


def tmdl_table() -> str:
    out = ["/// One row per support ticket, read from the SharePoint list Tickets.", "table Tickets",
           f"\tlineageTag: {tag('table:Tickets')}", ""]
    for name, expr, fmt, desc in MEASURES:
        out += [f"\t/// {desc}", f"\tmeasure '{name}' = {expr}", f"\t\tformatString: {fmt}",
                f"\t\tlineageTag: {tag('m:' + name)}", ""]
    for name, dt, fmt, summ in COLUMNS:
        out += [f"\tcolumn {name}", f"\t\tdataType: {dt}"]
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        out += [f"\t\tlineageTag: {tag('c:' + name)}", f"\t\tsummarizeBy: {summ}", f"\t\tsourceColumn: {name}", ""]
        out += ["\t\tannotation SummarizationSetBy = Automatic", ""]
    out += ["\tpartition Tickets = m", "\t\tmode: import", "\t\tsource ="]
    out += ["\t\t\t\t" + line for line in M_QUERY.splitlines()]
    out += ["", "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(out)


def model_files(site: str) -> dict[str, str]:
    return {
        "definition.pbism": json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                                        "version": "4.2", "settings": {}}, indent=2),
        ".platform": json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                                 "metadata": {"type": "SemanticModel", "displayName": NAME},
                                 "config": {"version": "2.0", "logicalId": tag("logical:model")}}, indent=2),
        "definition/database.tmdl": "database\n\tcompatibilityLevel: 1600\n",
        "definition/model.tmdl": "\n".join([
            "model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
            "\tdiscourageImplicitMeasures", "\tsourceQueryCulture: en-US", "\tdataAccessOptions",
            "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
            "annotation __PBI_TimeIntelligenceEnabled = 0", "",
            'annotation PBI_QueryOrder = ["Tickets","SiteUrl"]', "",
            'annotation PBI_ProTooling = ["DevMode"]', "", "ref table Tickets", ""]),
        "definition/expressions.tmdl": "\n".join([
            "/// SharePoint site that holds the Tickets list.",
            f'expression SiteUrl = "{site}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]',
            f"\tlineageTag: {tag('expr:SiteUrl')}", "", "\tannotation PBI_ResultType = Text", ""]),
        "definition/tables/Tickets.tmdl": tmdl_table(),
    }


# ----------------------------------------------------------------- report
def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def color(c):
    return {"solid": {"color": lit(f"'{c}'")}}


NAVY, RED, GREY, BORDER = "#1F3A5F", "#C4314B", "#5B6575", "#E3E7EE"


def chrome(title: str) -> dict:
    return {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontSize": lit("11D"),
                                      "fontColor": color(NAVY), "bold": lit("true")}}],
            "border": [{"properties": {"show": lit("true"), "color": color(BORDER), "radius": lit("8D")}}],
            "background": [{"properties": {"show": lit("true"), "color": color("#FFFFFF"), "transparency": lit("0D")}}],
            "dropShadow": [{"properties": {"show": lit("false")}}]}


def col(prop):
    return {"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": prop},
            "Name": f"Tickets.{prop}", "NativeReferenceName": prop}


def meas(prop):
    return {"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": prop},
            "Name": f"Tickets.{prop}", "NativeReferenceName": prop}


def container(key, x, y, w, h, z, single):
    cfg = {"name": tag("v:" + key).replace("-", "")[:20],
           "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h}}],
           "singleVisual": single}
    return {"config": json.dumps(cfg), "filters": "[]", "height": float(h), "width": float(w),
            "x": float(x), "y": float(y), "z": float(z)}


def card(key, measure, title, x, y, z, accent=NAVY):
    return container(key, x, y, 236, 104, z, {
        "visualType": "card", "projections": {"Values": [{"queryRef": f"Tickets.{measure}"}]},
        "prototypeQuery": {"Version": 2, "From": [{"Name": "t", "Entity": "Tickets", "Type": 0}], "Select": [meas(measure)]},
        "drillFilterOtherVisuals": True,
        "objects": {"labels": [{"properties": {"color": color(accent), "fontSize": lit("26D")}}],
                    "categoryLabels": [{"properties": {"show": lit("false")}}]},
        "vcObjects": chrome(title)})


def chart(key, vtype, category, measure, title, x, y, w, h, z, fill=NAVY, order_by_measure=False, label="Category"):
    q = {"Version": 2, "From": [{"Name": "t", "Entity": "Tickets", "Type": 0}], "Select": [col(category), meas(measure)]}
    if order_by_measure:
        q["OrderBy"] = [{"Direction": 2, "Expression": {"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": measure}}}]
    else:
        q["OrderBy"] = [{"Direction": 1, "Expression": {"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": category}}}]
    return container(key, x, y, w, h, z, {
        "visualType": vtype,
        "projections": {label: [{"queryRef": f"Tickets.{category}", "active": True}], "Y": [{"queryRef": f"Tickets.{measure}"}]},
        "prototypeQuery": q, "drillFilterOtherVisuals": True,
        "objects": {"categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}],
                    "valueAxis": [{"properties": {"showAxisTitle": lit("false"), "gridlineShow": lit("true")}}],
                    "labels": [{"properties": {"show": lit("true"), "fontSize": lit("9D")}}],
                    "dataPoint": [{"properties": {"defaultColor": color(fill)}}]},
        "vcObjects": chrome(title)})


def matrix(key, rows, measures, title, x, y, w, h, z):
    return container(key, x, y, w, h, z, {
        "visualType": "pivotTable",
        "projections": {"Rows": [{"queryRef": f"Tickets.{rows}", "active": True}],
                        "Values": [{"queryRef": f"Tickets.{m}"} for m in measures]},
        "prototypeQuery": {"Version": 2, "From": [{"Name": "t", "Entity": "Tickets", "Type": 0}],
                           "Select": [col(rows)] + [meas(m) for m in measures]},
        "drillFilterOtherVisuals": True, "vcObjects": chrome(title)})


def slicer(key, column, title, x, y, z):
    return container(key, x, y, 200, 70, z, {
        "visualType": "slicer", "projections": {"Values": [{"queryRef": f"Tickets.{column}", "active": True}]},
        "prototypeQuery": {"Version": 2, "From": [{"Name": "t", "Entity": "Tickets", "Type": 0}], "Select": [col(column)]},
        "drillFilterOtherVisuals": True,
        "objects": {"data": [{"properties": {"mode": lit("'Dropdown'")}}], "header": [{"properties": {"show": lit("false")}}],
                    "selection": [{"properties": {"selectAllCheckboxEnabled": lit("true")}}]},
        "vcObjects": chrome(title)})


def textbox(key, title, sub, x, y, w, h):
    return container(key, x, y, w, h, 0, {
        "visualType": "textbox", "drillFilterOtherVisuals": True,
        "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": title, "textStyle": {"fontWeight": "bold", "fontSize": "20pt", "color": NAVY}}]},
            {"textRuns": [{"value": sub, "textStyle": {"fontSize": "11pt", "color": GREY}}]}]}}]},
        "vcObjects": {"background": [{"properties": {"show": lit("false")}}]}})


def report() -> dict:
    vcs = [
        textbox("title", "Sales support: weekly status",
                "Tickets from the shared inbox, routed and tracked on SharePoint. Synthetic data. Times in UTC.",
                24, 12, 820, 70),
        slicer("sl_pri", "Priority", "Priority", 840, 14, 1000),
        slicer("sl_cat", "Category", "Category", 1056, 14, 1001),
        card("c_open", "Open backlog", "Open backlog", 24, 96, 2000),
        card("c_over", "Overdue open", "Overdue (open)", 276, 96, 2001, RED),
        card("c_breach", "SLA breach %", "SLA breach % (closed)", 528, 96, 2002, RED),
        card("c_first", "Median first response (h)", "Median first response (h)", 780, 96, 2003),
        card("c_total", "Ticket count", "Tickets", 1032, 96, 2004),
        chart("ch_cat", "clusteredBarChart", "Category", "Ticket count", "Volume by category",
              24, 216, 400, 236, 3000, order_by_measure=True),
        chart("ch_week", "clusteredColumnChart", "CreatedWeek", "Ticket count", "Tickets per week",
              440, 216, 816, 236, 3001),
        chart("ch_breach_week", "lineChart", "CreatedWeek", "SLA breach %", "SLA breach % by week",
              24, 468, 616, 236, 3002, fill=RED),
        matrix("mx_pri", "Priority", ["Ticket count", "Open backlog", "SLA breach %", "Median first response (h)", "Reminded %"],
               "By priority", 656, 468, 600, 236, 3003),
    ]
    section = {"config": "{}", "displayName": "Weekly status", "displayOption": 1, "filters": "[]",
               "height": 720.0, "name": "WeeklyStatus", "ordinal": 0, "visualContainers": vcs, "width": 1280.0}
    cfg = {"version": "5.37", "themeCollection": {}, "activeSectionIndex": 0, "linguisticSchemaSyncVersion": 2,
           "settings": {"useStylableVisualContainerHeader": True, "useEnhancedTooltips": False}}
    return {"config": json.dumps(cfg), "layoutOptimization": 0, "sections": [section]}


def report_files() -> dict[str, str]:
    return {
        "definition.pbir": json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
                                       "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}}, indent=2),
        ".platform": json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                                 "metadata": {"type": "Report", "displayName": NAME},
                                 "config": {"version": "2.0", "logicalId": tag("logical:report")}}, indent=2),
        "report.json": json.dumps(report(), indent=2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="https://htwtw.sharepoint.com/sites/SalesSupport")
    a = ap.parse_args()
    files = {f"{NAME}.pbip": json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
                                         "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
                                         "settings": {"enableAutoRecovery": True}}, indent=2)}
    files.update({f"{NAME}.SemanticModel/{k}": v for k, v in model_files(a.site).items()})
    files.update({f"{NAME}.Report/{k}": v for k, v in report_files().items()})
    for rel, text in files.items():
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()

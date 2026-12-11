"""Build the four cloud flows and pack them into an importable Power Platform solution.

The flow logic lives here as Python dicts so it can be reviewed and diffed. Running the
script writes:
  flows/<flow>.json             readable workflow definitions (one per flow)
  build/SupportSlaTracker.zip   unmanaged solution, import with
                                pac solution import --path build/SupportSlaTracker.zip

After import, export + unpack the solution into solution/ (see docs/runbook.md).
Usage: python tools/build_solution.py [--site URL] [--version 1.0.0.x]
"""
from __future__ import annotations

import argparse
import json
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://htwtw.sharepoint.com/sites/SalesSupport"
LISTS = {  # list GUIDs in the live site; names are kept for readability
    "Tickets": "1a15d934-54e7-4ffb-8539-f15ea2cfbe79",
    "RoutingRules": "e7f88d6d-a406-4fcc-a528-85546a854629",
    "SlaMatrix": "a8c6dffa-f487-421c-a3ae-354d89080686",
    "CategoryOwners": "f34c9c87-85c8-4c19-888d-bfaea8593489",
    "Settings": "b3fd259a-6a59-4a94-8deb-ab55ca3ea7d4",
    "ReplayQueue": "713092a2-bc70-45d6-b63f-9f993e130475",
}
PREFIX = "sla"
CONN = {
    "shared_sharepointonline": f"{PREFIX}_SalesSupportSharePoint",
    "shared_office365": f"{PREFIX}_SalesSupportOutlook",
}
FMT = "yyyy-MM-ddTHH:mm:ss"
NS = uuid.UUID("6f1c2b9e-1d1a-4f53-9a3e-5b7c0e1a2d44")  # stable ids across builds

site = SITE


# ---------------------------------------------------------------- helpers
def op(connector: str, operation: str, params: dict, run_after: dict | None = None) -> dict:
    return {"type": "OpenApiConnection", "runAfter": run_after or {},
            "inputs": {"host": {"connectionName": connector, "operationId": operation,
                                "apiId": f"/providers/Microsoft.PowerApps/apis/{connector}"},
                       "parameters": params, "authentication": "@parameters('$authentication')"}}


def sp(operation, params, run_after=None):
    return op("shared_sharepointonline", operation, {"dataset": site, **params}, run_after)


def get_items(list_name, run_after=None, **odata):
    p = {"table": LISTS[list_name]}
    p.update({f"${k}": v for k, v in odata.items()})
    return sp("GetItems", p, run_after)


def patch(item_id_expr, title_expr, fields: dict, run_after=None):
    params = {"table": LISTS["Tickets"], "id": item_id_expr, "item/Title": title_expr}
    params.update({f"item/{k}": v for k, v in fields.items()})
    return sp("PatchItem", params, run_after)


def mail(to, subject, body, run_after=None):
    return op("shared_office365", "SendEmailV2",
              {"emailMessage/To": to, "emailMessage/Subject": subject,
               "emailMessage/Body": body, "emailMessage/Importance": "Normal"}, run_after)


def after(*names):
    return {n: ["Succeeded"] for n in names}


def var(name, typ, value, run_after=None):
    return {"type": "InitializeVariable", "runAfter": run_after or {},
            "inputs": {"variables": [{"name": name, "type": typ, "value": value}]}}


def setvar(name, value, run_after=None):
    return {"type": "SetVariable", "runAfter": run_after or {}, "inputs": {"name": name, "value": value}}


def compose(value, run_after=None):
    return {"type": "Compose", "runAfter": run_after or {}, "inputs": value}


def workflow(triggers: dict, actions: dict, connectors: list[str]) -> dict:
    return {"properties": {
        "connectionReferences": {c: {"runtimeSource": "embedded",
                                     "connection": {"connectionReferenceLogicalName": CONN[c]},
                                     "api": {"name": c}} for c in connectors},
        "definition": {
            "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
            "contentVersion": "1.0.0.0",
            "parameters": {"$connections": {"defaultValue": {}, "type": "Object"},
                           "$authentication": {"defaultValue": {}, "type": "SecureObject"}},
            "triggers": triggers, "actions": actions},
        "templateName": ""}, "schemaVersion": "1.0.0.0"}


# settings list -> one object: outputs('Settings')?['day_start_hour']
def settings_actions(run_after=None):
    return {
        "Get_settings": get_items("Settings", run_after, top=100),
        "Select_settings": {"type": "Select", "runAfter": after("Get_settings"),
                            "inputs": {"from": "@body('Get_settings')?['value']",
                                       "select": "@concat('\"', item()?['Title'], '\":\"', item()?['Value'], '\"')"}},
        "Settings": compose("@json(concat('{', join(body('Select_settings'), ','), '}'))",
                            after("Select_settings")),
    }


# ------------------------------------------------------- business-hours loop
def business_hours_loop(name: str, run_after: dict) -> dict:
    """Do-until that walks variables('Cur') forward by variables('Rem') business hours.

    Note: WDL evaluates every branch of if(), so each branch must be valid for any state.
    int() rejects non-integral floats, hence formatNumber(..., '0') before int().

    Same algorithm as data/routing.py add_business_hours: skip weekends and time outside
    day_start..day_end, then consume the remaining hours day by day.
    """
    D = "variables('Cur')"
    R = "variables('Rem')"
    S = "int(outputs('Settings')?['day_start_hour'])"
    E = "int(outputs('Settings')?['day_end_hour'])"
    h = f"add(float(formatDateTime({D},'HH')), div(float(formatDateTime({D},'mm')), 60))"
    weekend = f"or(equals(dayOfWeek({D}),0), equals(dayOfWeek({D}),6))"
    next_morning = f"formatDateTime(addHours(startOfDay(addDays({D},1)), {S}), '{FMT}')"
    next_cur = (f"@if({weekend}, formatDateTime(addHours(startOfDay(addDays({D}, if(equals(dayOfWeek({D}),6),2,1))), {S}), '{FMT}'), "
                f"if(less({h}, {S}), formatDateTime(addHours(startOfDay({D}), {S}), '{FMT}'), "
                f"if(greaterOrEquals({h}, {E}), {next_morning}, "
                f"if(lessOrEquals({R}, sub({E}, {h})), formatDateTime(addSeconds({D}, int(formatNumber(mul({R}, 3600), '0', 'en-US'))), '{FMT}'), "
                f"{next_morning}))))")
    next_rem = (f"@if(or({weekend}, less({h}, {S}), greaterOrEquals({h}, {E})), {R}, "
                f"max(float('0'), sub({R}, sub({E}, {h}))))")
    return {name: {
        "type": "Until", "runAfter": run_after, "expression": f"@lessOrEquals({R}, 0)",
        "limit": {"count": 200, "timeout": "PT1H"},
        "actions": {
            f"{name}_next_cur": compose(next_cur),
            f"{name}_next_rem": compose(next_rem, after(f"{name}_next_cur")),
            f"{name}_set_cur": setvar("Cur", f"@outputs('{name}_next_cur')", after(f"{name}_next_rem")),
            f"{name}_set_rem": setvar("Rem", f"@outputs('{name}_next_rem')", after(f"{name}_set_cur")),
        }}}


# ----------------------------------------------------------------- Flow 1
def normalise_expr(src: str) -> str:
    """lower(), punctuation -> space, collapse runs of spaces, pad with spaces."""
    x = f"toLower({src})"
    for ch in [".", ",", "!", "?", ":", ";", "(", ")", "[", "]", "/", "-", '"', "''", "#", "*", "&", "+"]:
        x = f"replace({x}, '{ch}', ' ')"
    for code in ["%0A", "%0D", "%09"]:
        x = f"replace({x}, decodeUriComponent('{code}'), ' ')"
    for _ in range(4):
        x = f"replace({x}, '  ', ' ')"
    return f"@concat(' ', trim({x}), ' ')"


def flow_intake():
    trig = {"When_a_support_email_arrives": {
        "type": "OpenApiConnectionNotification", "splitOn": "@triggerOutputs()?['body/value']",
        "inputs": {"host": {"connectionName": "shared_office365", "operationId": "OnNewEmailV3",
                            "apiId": "/providers/Microsoft.PowerApps/apis/shared_office365"},
                   "parameters": {"folderPath": "Inbox", "subjectFilter": "[Support]", "importance": "Any",
                                  "fetchOnlyWithAttachment": False, "includeAttachments": False},
                   "authentication": "@parameters('$authentication')"}}}
    subject = "trim(replace(triggerOutputs()?['body/subject'], '[Support]', ''))"
    a = {}
    a.update(settings_actions())
    a["Init_Cur"] = var("Cur", "string", f"@convertFromUtc(utcNow(), outputs('Settings')?['timezone'], '{FMT}')", after("Settings"))
    a["Init_Rem"] = var("Rem", "float", 0, after("Init_Cur"))
    a["Text"] = compose(normalise_expr("concat(triggerOutputs()?['body/subject'], ' ', triggerOutputs()?['body/bodyPreview'])"),
                        after("Init_Rem"))
    a["Get_rules"] = get_items("RoutingRules", after("Text"), filter="Active eq 1", orderby="RuleOrder asc", top=500)
    match = "contains(outputs('Text'), concat(' ', toLower(trim(item()?['Title']))))"
    a["Filter_category_rules"] = {"type": "Query", "runAfter": after("Get_rules"),
                                  "inputs": {"from": "@body('Get_rules')?['value']",
                                             "where": f"@and(equals(item()?['RuleType']?['Value'], 'category'), {match})"}}
    a["Filter_priority_rules"] = {"type": "Query", "runAfter": after("Filter_category_rules"),
                                  "inputs": {"from": "@body('Get_rules')?['value']",
                                             "where": f"@and(equals(item()?['RuleType']?['Value'], 'priority'), {match})"}}
    a["Category"] = compose("@if(empty(body('Filter_category_rules')), 'Other', first(body('Filter_category_rules'))?['Category'])",
                            after("Filter_priority_rules"))
    a["Priority"] = compose("@if(empty(body('Filter_priority_rules')), 'Medium', first(body('Filter_priority_rules'))?['Priority'])",
                            after("Category"))
    a["Get_SLA"] = get_items("SlaMatrix", after("Priority"), filter="Title eq '@{outputs('Priority')}'", top=1)
    a["Get_owner"] = get_items("CategoryOwners", after("Get_SLA"), filter="Title eq '@{outputs('Category')}'", top=1)
    a["SLA_hours"] = compose("@float(first(body('Get_SLA')?['value'])?['SlaBusinessHours'])", after("Get_owner"))
    a["Reminder_share"] = compose("@div(float(first(body('Get_SLA')?['value'])?['ReminderPct']), 100)", after("SLA_hours"))
    a["Set_Rem_to_reminder"] = setvar("Rem", "@mul(outputs('SLA_hours'), outputs('Reminder_share'))", after("Reminder_share"))
    a.update(business_hours_loop("Walk_to_reminder", after("Set_Rem_to_reminder")))
    a["Remind_at_local"] = compose("@variables('Cur')", after("Walk_to_reminder"))
    a["Set_Rem_to_due"] = setvar("Rem", "@sub(outputs('SLA_hours'), mul(outputs('SLA_hours'), outputs('Reminder_share')))",
                                 after("Remind_at_local"))
    a.update(business_hours_loop("Walk_to_due", after("Set_Rem_to_due")))
    tz = "outputs('Settings')?['timezone']"
    a["Create_ticket"] = sp("PostItem", {
        "table": LISTS["Tickets"],
        "item/Title": f"@{{{subject}}}",
        "item/CreatedAt": "@utcNow()",
        "item/Requester": "@triggerOutputs()?['body/from']",
        "item/Channel/Value": "email",
        "item/Body": "@triggerOutputs()?['body/bodyPreview']",
        "item/Category/Value": "@outputs('Category')",
        "item/Priority/Value": "@outputs('Priority')",
        "item/OwnerEmail": "@first(body('Get_owner')?['value'])?['OwnerEmail']",
        "item/Status/Value": "New",
        "item/RemindAt": f"@convertToUtc(outputs('Remind_at_local'), {tz}, 'o')",
        "item/DueAt": f"@convertToUtc(variables('Cur'), {tz}, 'o')",
        "item/Breached": False, "item/Reminded": False, "item/Escalated": False,
    }, after("Walk_to_due"))
    # TicketId + ReceivedAt via the SharePoint REST API (no dependency on the connector's cached schema)
    a["Set_ticket_id"] = sp("HttpRequest", {
        "parameters/method": "POST",
        "parameters/uri": f"_api/web/lists(guid'{LISTS['Tickets']}')/items(@{{body('Create_ticket')?['ID']}})",
        "parameters/headers": {"Accept": "application/json;odata=nometadata",
                               "Content-Type": "application/json;odata=nometadata",
                               "IF-MATCH": "*", "X-HTTP-Method": "MERGE"},
        "parameters/body": "{\"TicketId\": \"@{concat('TKT-', formatNumber(body('Create_ticket')?['ID'], '0000'))}\", "
                           "\"ReceivedAt\": \"@{triggerOutputs()?['body/receivedDateTime']}\"}",
    }, after("Create_ticket"))
    return workflow(trig, a, ["shared_office365", "shared_sharepointonline"])


# ----------------------------------------------------------------- Flow 2
def flow_assign():
    trig = {"When_a_ticket_is_created": {
        "type": "OpenApiConnection", "recurrence": {"interval": 1, "frequency": "Minute"},
        "splitOn": "@triggerOutputs()?['body/value']",
        "inputs": {"host": {"connectionName": "shared_sharepointonline", "operationId": "GetOnNewItems",
                            "apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline"},
                   "parameters": {"dataset": site, "table": LISTS["Tickets"]},
                   "authentication": "@parameters('$authentication')"}}}
    t = "triggerOutputs()?['body/{0}']"
    tid = f"concat('TKT-', formatNumber({t.format('ID')}, '0000'))"
    a = settings_actions()
    a["Notify_owner"] = mail(
        f"@{t.format('OwnerEmail')}",
        f"@{{concat('New ticket ', {tid}, ' (', {t.format('Priority/Value')}, '): ', {t.format('Title')})}}",
        "<p>A new support request was assigned to you.</p>"
        f"<p><b>Ticket:</b> @{{{tid}}}<br><b>Category:</b> @{{{t.format('Category/Value')}}}<br>"
        f"<b>Priority:</b> @{{{t.format('Priority/Value')}}}<br><b>Requester:</b> @{{{t.format('Requester')}}}<br>"
        f"<b>Due:</b> @{{convertFromUtc({t.format('DueAt')}, outputs('Settings')?['timezone'], 'ddd dd MMM HH:mm')}}</p>"
        f"<p>@{{{t.format('Body')}}}</p><p><a href=\"@{{{t.format('{Link}')}}}\">Open the ticket</a></p>",
        after("Settings"))
    return workflow(trig, a, ["shared_sharepointonline", "shared_office365"])


# ----------------------------------------------------------------- Flow 3
def flow_remind():
    trig = {"Every_hour_on_workdays": {
        "type": "Recurrence",
        "recurrence": {"frequency": "Week", "interval": 1, "timeZone": "W. Europe Standard Time",
                       "schedule": {"weekDays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                    "hours": [str(h) for h in range(8, 19)], "minutes": [0]}}}}
    a = settings_actions()
    a["Now"] = compose("@utcNow('yyyy-MM-ddTHH:mm:ssZ')", after("Settings"))
    a["Get_due_for_reminder"] = get_items("Tickets", after("Now"), top=500,
                                          filter="Status ne 'Closed' and Reminded eq 0 and RemindAt le '@{outputs('Now')}'")
    i = "items('Send_reminders')?['{0}']"
    tz = "outputs('Settings')?['timezone']"
    a["Send_reminders"] = {"type": "Foreach", "runAfter": after("Get_due_for_reminder"),
                           "foreach": "@body('Get_due_for_reminder')?['value']",
                           "actions": {
                               "Reminder_mail": mail(
                                   f"@{i.format('OwnerEmail')}",
                                   f"@{{concat('Reminder: ', {i.format('TicketId')}, ' is due ', convertFromUtc({i.format('DueAt')}, {tz}, 'ddd HH:mm'))}}",
                                   f"<p>75 % of the SLA for <b>@{{{i.format('TicketId')}}}</b> has passed and it is still "
                                   f"<b>@{{{i.format('Status')}?['Value']}}</b>.</p><p>@{{{i.format('Title')}}}</p>"
                                   f"<p>Due: @{{convertFromUtc({i.format('DueAt')}, {tz}, 'ddd dd MMM HH:mm')}}</p>"
                                   f"<p><a href=\"@{{{i.format('{Link}')}}}\">Open the ticket</a></p>"),
                               "Mark_reminded": patch(f"@{i.format('ID')}", f"@{i.format('Title')}",
                                                      {"Reminded": True}, after("Reminder_mail"))}}
    a["Get_breached"] = get_items("Tickets", after("Send_reminders"), top=500,
                                  filter="Status ne 'Closed' and Escalated eq 0 and DueAt le '@{outputs('Now')}'")
    e = "items('Escalate')?['{0}']"
    a["Escalate"] = {"type": "Foreach", "runAfter": after("Get_breached"),
                     "foreach": "@body('Get_breached')?['value']",
                     "actions": {
                         "Escalation_mail": mail(
                             f"@{{concat({e.format('OwnerEmail')}, ';', outputs('Settings')?['team_lead_email'])}}",
                             f"@{{concat('SLA breached: ', {e.format('TicketId')}, ' (', {e.format('Priority')}?['Value'], ')')}}",
                             f"<p><b>@{{{e.format('TicketId')}}}</b> passed its due time "
                             f"(@{{convertFromUtc({e.format('DueAt')}, {tz}, 'ddd dd MMM HH:mm')}}) and is still "
                             f"<b>@{{{e.format('Status')}?['Value']}}</b>.</p><p>@{{{e.format('Title')}}}</p>"
                             f"<p>Owner: @{{{e.format('OwnerEmail')}}}</p>"
                             f"<p><a href=\"@{{{e.format('{Link}')}}}\">Open the ticket</a></p>"),
                         "Mark_escalated": patch(f"@{e.format('ID')}", f"@{e.format('Title')}",
                                                 {"Escalated": True, "Breached": True}, after("Escalation_mail"))}}
    return workflow(trig, a, ["shared_sharepointonline", "shared_office365"])


# ----------------------------------------------------------------- Flow 4
def flow_update():
    trig = {"When_a_ticket_is_changed": {
        "type": "OpenApiConnection", "recurrence": {"interval": 1, "frequency": "Minute"},
        "splitOn": "@triggerOutputs()?['body/value']",
        "inputs": {"host": {"connectionName": "shared_sharepointonline", "operationId": "GetOnUpdatedItems",
                            "apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline"},
                   "parameters": {"dataset": site, "table": LISTS["Tickets"]},
                   "authentication": "@parameters('$authentication')"}}}
    t = "triggerOutputs()?['body/{0}']"
    tid = f"concat('TKT-', formatNumber({t.format('ID')}, '0000'))"
    a = {
        "Is_first_response": {
            "type": "If", "runAfter": {},
            "expression": {"and": [{"not": {"equals": [f"@{t.format('Status/Value')}", "New"]}},
                                   {"equals": [f"@empty({t.format('FirstResponseAt')})", True]}]},
            "actions": {"Stamp_first_response": patch(f"@{t.format('ID')}", f"@{t.format('Title')}",
                                                      {"FirstResponseAt": "@utcNow()"})},
            "else": {"actions": {}}},
        "Is_newly_closed": {
            "type": "If", "runAfter": after("Is_first_response"),
            "expression": {"and": [{"equals": [f"@{t.format('Status/Value')}", "Closed"]},
                                   {"equals": [f"@empty({t.format('ClosedAt')})", True]}]},
            "actions": {
                "Stamp_closed": patch(f"@{t.format('ID')}", f"@{t.format('Title')}", {
                    "ClosedAt": "@utcNow()",
                    "Breached": f"@or(equals({t.format('Breached')}, true), greater(ticks(utcNow()), ticks({t.format('DueAt')})))"}),
                "Tell_requester": mail(
                    f"@{t.format('Requester')}",
                    f"@{{concat('Your request ', {tid}, ' is closed')}}",
                    "<p>Hello,</p><p>your request has been completed and closed.</p>"
                    f"<p><b>Ticket:</b> @{{{tid}}}<br><b>Subject:</b> @{{{t.format('Title')}}}</p>"
                    "<p>If something is still open, reply to this email.</p><p>Sales Support</p>",
                    after("Stamp_closed"))},
            "else": {"actions": {}}},
    }
    return workflow(trig, a, ["shared_sharepointonline", "shared_office365"])


# ----------------------------------------------------- test harness (separate solution)
def flow_replay():
    """Sends each ReplayQueue item as an email to the intake mailbox. Test tooling only."""
    trig = {"When_a_replay_item_is_added": {
        "type": "OpenApiConnection", "recurrence": {"interval": 1, "frequency": "Minute"},
        "splitOn": "@triggerOutputs()?['body/value']",
        "inputs": {"host": {"connectionName": "shared_sharepointonline", "operationId": "GetOnNewItems",
                            "apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline"},
                   "parameters": {"dataset": site, "table": LISTS["ReplayQueue"]},
                   "authentication": "@parameters('$authentication')"}}}
    t = "triggerOutputs()?['body/{0}']"
    a = settings_actions()
    a["Send_request_email"] = mail(
        "@outputs('Settings')?['intake_mailbox']",
        f"@{{concat('[Support] ', {t.format('Title')}, ' (', {t.format('RequestId')}, ')')}}",
        f"@{{replace({t.format('Body')}, decodeUriComponent('%0A'), '<br>')}}",
        after("Settings"))
    return workflow(trig, a, ["shared_sharepointonline", "shared_office365"])


HARNESS = [("Flow9-ReplaySender", "Test - Replay sender", flow_replay)]

FLOWS = [
    ("Flow1-Intake", "Flow 1 - Intake and routing", flow_intake),
    ("Flow2-Assignment", "Flow 2 - Assignment notice", flow_assign),
    ("Flow3-ReminderEscalation", "Flow 3 - Reminder and escalation", flow_remind),
    ("Flow4-FirstResponseAndClose", "Flow 4 - First response and close", flow_update),
]


# ------------------------------------------------------------ solution zip
def solution_xml(version: str, wf_ids: list[str], name: str = "SupportSlaTracker", label: str = "Support SLA Tracker") -> str:
    roots = "".join(f'<RootComponent type="29" id="{{{w.lower()}}}" behavior="0" />' for w in wf_ids)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<ImportExportXml version="9.2.24101.200" SolutionPackageVersion="9.2" languagecode="1033" generatedBy="CrmLive" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <SolutionManifest>
    <UniqueName>{name}</UniqueName>
    <LocalizedNames><LocalizedName description="{label}" languagecode="1033" /></LocalizedNames>
    <Descriptions><Description description="Support request intake, routing, SLA reminders and close-out on SharePoint lists." languagecode="1033" /></Descriptions>
    <Version>{version}</Version>
    <Managed>0</Managed>
    <Publisher>
      <UniqueName>slatracker</UniqueName>
      <LocalizedNames><LocalizedName description="SLA Tracker" languagecode="1033" /></LocalizedNames>
      <Descriptions />
      <EMailAddress xsi:nil="true"></EMailAddress>
      <SupportingWebsiteUrl xsi:nil="true"></SupportingWebsiteUrl>
      <CustomizationPrefix>{PREFIX}</CustomizationPrefix>
      <CustomizationOptionValuePrefix>14725</CustomizationOptionValuePrefix>
      <Addresses />
    </Publisher>
    <RootComponents>{roots}</RootComponents>
    <MissingDependencies />
  </SolutionManifest>
</ImportExportXml>
"""


def customizations_xml(flows: list[tuple[str, str, str]]) -> str:
    wfs = []
    for wid, file, title in flows:
        wfs.append(f"""    <Workflow WorkflowId="{{{wid.lower()}}}" Name="{title}">
      <JsonFileName>/Workflows/{file}</JsonFileName>
      <Type>1</Type><Subprocess>0</Subprocess><Category>5</Category><Mode>0</Mode><Scope>4</Scope>
      <OnDemand>0</OnDemand><TriggerOnCreate>0</TriggerOnCreate><TriggerOnDelete>0</TriggerOnDelete>
      <AsyncAutodelete>0</AsyncAutodelete><SyncWorkflowLogOnFailure>0</SyncWorkflowLogOnFailure>
      <StateCode>1</StateCode><StatusCode>2</StatusCode><RunAs>1</RunAs><IsTransacted>1</IsTransacted>
      <IntroducedVersion>1.0.0.0</IntroducedVersion><IsCustomizable>1</IsCustomizable>
      <BusinessProcessType>0</BusinessProcessType>
      <IsCustomProcessingStepAllowedForOtherPublishers>1</IsCustomProcessingStepAllowedForOtherPublishers>
      <PrimaryEntity>none</PrimaryEntity>
      <LocalizedNames><LocalizedName languagecode="1033" description="{title}" /></LocalizedNames>
    </Workflow>""")
    refs = "".join(f"""
    <connectionreference connectionreferencelogicalname="{name}">
      <connectionreferencedisplayname>{name.split('_', 1)[1]}</connectionreferencedisplayname>
      <connectorid>/providers/Microsoft.PowerApps/apis/{api}</connectorid>
      <iscustomizable>1</iscustomizable><statecode>0</statecode><statuscode>1</statuscode>
    </connectionreference>""" for api, name in CONN.items())
    return f"""<?xml version="1.0" encoding="utf-8"?>
<ImportExportXml xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" OrganizationVersion="9.2.24101.200" OrganizationSchemaType="Standard" CRMServerServiceabilityVersion="9.2.24101.00200">
  <Entities /><Roles />
  <Workflows>
{chr(10).join(wfs)}
  </Workflows>
  <FieldSecurityProfiles /><Templates /><EntityMaps /><EntityRelationships /><OrganizationSettings />
  <optionsets /><CustomControls /><EntityDataProviders />
  <connectionreferences>{refs}
  </connectionreferences>
  <Languages><Language>1033</Language></Languages>
</ImportExportXml>
"""


CONTENT_TYPES = """<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/octet-stream" /><Default Extension="json" ContentType="application/octet-stream" /></Types>"""


def build(name: str, label: str, flows, version: str) -> None:
    out = ROOT / "build" / f"{name}.zip"
    meta = []
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for key, title, fn in flows:
            wid = str(uuid.uuid5(NS, key)).upper()
            body = json.dumps(fn(), indent=2)
            (ROOT / "flows" / f"{key}.json").write_text(body, encoding="utf-8")
            fname = f"{key.replace('-', '')}-{wid}.json"
            z.writestr(f"Workflows/{fname}", body)
            meta.append((wid, fname, title))
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("solution.xml", solution_xml(version, [m[0] for m in meta], name, label))
        z.writestr("customizations.xml", customizations_xml(meta))
    print(f"wrote {out} with {len(meta)} flows")


def main() -> None:
    global site
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=SITE)
    ap.add_argument("--version", default="1.0.0.1")
    a = ap.parse_args()
    site = a.site
    (ROOT / "flows").mkdir(exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    build("SupportSlaTracker", "Support SLA Tracker", FLOWS, a.version)
    build("SupportSlaTrackerTestHarness", "Support SLA Tracker - test harness", HARNESS, a.version)


if __name__ == "__main__":
    main()

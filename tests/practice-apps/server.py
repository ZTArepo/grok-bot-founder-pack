"""Serve one practice app or all six over stdio. No network or real credentials."""
import argparse
import json
import math
import operator
import os
import re
import shlex
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--app", required=True, choices=["all", "quickbooks", "jobber", "hubspot", "gmail", "calendar", "bank"])
parser.add_argument("--data", required=True, type=Path)
args = parser.parse_args()


def data_file(name, mode="r"):
    def no_links(path, flags):
        try:
            fd = os.open(path, flags | os.O_NOFOLLOW, 0o666)
        except OSError as error:
            sys.exit(f"Cannot open {name} without following links: {error.strerror}")
        if os.fstat(fd).st_nlink > 1:
            os.close(fd)
            sys.exit(f"Refusing hard link for {name}")
        return fd

    return open(args.data / name, mode, encoding="utf-8", opener=no_links)


with data_file("now.txt") as clock:
    now = clock.read().strip()
today = datetime.fromisoformat(now.replace("Z", "+00:00")).date()
tables = {}
tools = {}
tool_apps = {}


def rows(table):
    if table not in tables:
        with data_file(table + ".json") as source:
            tables[table] = json.load(source)
    return tables[table]


def check(condition, message="Invalid argument"):
    if not condition:
        raise ValueError(message)


def find(records, value, key="id"):
    for row in records:
        if row[key] == value:
            return row
    raise ValueError("Record not found")


def timestamp(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def email(value):
    check(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value), "Invalid email")
    return value


def page(records, offset, limit, maximum=1000):
    check(type(limit) is int and 1 <= limit <= maximum, "Invalid page size")
    check(str(offset).isdigit() and int(offset) >= 0, "Invalid offset")
    # Grok Bot drops a reply of more than about 40,000 characters without a word, so a page stops before that.
    batch, size = [], 0
    for row in records[int(offset):int(offset) + limit]:
        size += len(json.dumps(row)) + 40
        if batch and size > 33000:
            break
        batch.append(row)
    end = int(offset) + len(batch)
    return batch, str(end) if end < len(records) else None


def result(*parts, count=1):
    return [dict(type="text", text=p if isinstance(p, str) else json.dumps(p)) for p in parts], count


S, I, B, N = (dict(type=t) for t in ("string", "integer", "boolean", "number"))


def obj(required="", **fields):
    return dict(type="object", properties=fields, required=required.split(), additionalProperties=False)


def array(items):
    return dict(type="array", items=items)


def tool(app, name, description, schema, mode="read"):
    if args.app in (app, "all"):
        tool_apps[name] = app
        hints = dict(readOnlyHint=mode == "read", destructiveHint=mode == "change")
        tools[name] = dict(name=name, description=f"{description} Practice time {now}.",
                           inputSchema=schema, annotations=hints)


def validate(value, schema):
    kind = schema.get("type")
    if not kind:
        return
    types = dict(string=(str,), integer=(int,), boolean=(bool,), number=(int, float),
                 array=(list,), object=(dict,))
    check(type(value) in types[kind], "Expected " + kind)
    if kind == "number":
        check(math.isfinite(value), "Invalid number")
    if kind == "object" and "properties" in schema:
        for key in schema["required"]:
            check(key in value, "Missing " + key)
            if key != "criteria":
                check(value[key] not in ("", [], {}), "Empty " + key)
        for key, item in value.items():
            check(key in schema["properties"], "Unknown argument " + key)
            validate(item, schema["properties"][key])
    if kind == "array":
        for item in value:
            validate(item, schema["items"])


# Intuit has different search signatures for invoices, payments and name lists.
qb = "quickbooks"
criteria = dict(anyOf=[dict(type="object"), array(dict(type="object"))],
                description="Use {filters:[{field:'Balance',operator:'>',value:0}],limit:50,offset:0} or an array of filters.")
options = dict(limit=I, offset=I, asc=S, desc=S, fetchAll=B, count=B)
tool(qb, "search_invoices", "Search invoices by Balance, DueDate, CustomerRef, Id or DocNumber. Use {} for all.",
     obj("criteria", criteria=criteria))
for table in ("customers", "bills"):
    tool(qb, "search_" + table, "Filter " + table + " with criteria [{field,operator,value}].",
         obj(criteria=array(dict(type="object")), **options))
tool(qb, "search_payments", "List applied payments and linked invoice IDs.",
     obj(customer_ref=S, txn_date_from=S, txn_date_to=S, limit=I, offset=I))
tool(qb, "read_invoice", "Get an invoice by Id.", obj("invoice_id", invoice_id=S))
tool(qb, "get_aged_receivables", "Group open balances by days past due.", obj(report_date=S, customer=S))
line_item = obj("item_ref qty unit_price", item_ref=S, qty=N, unit_price=N, description=S)
tool(qb, "create_invoice", "Create an unsent Net 30 invoice. Use item_ref 1 for service.",
     obj("customer_ref line_items", customer_ref=S, line_items=array(line_item), txn_date=S,
         doc_number=S, private_note=S, bill_email=S), "add")
tool(qb, "send_invoice", "Email an invoice. send_to replaces BillEmail.",
     obj("invoice_id", invoice_id=S, send_to=S, allow_resend=B), "change")


def compare(x, op, y):
    if op == "IN":
        check(isinstance(y, list))
        return x in y
    if op == "LIKE":
        return re.fullmatch(re.escape(y).replace("%", ".*").replace("_", "."), x, re.I)
    ops = {"=": operator.eq, ">": operator.gt, "<": operator.lt, ">=": operator.ge,
           "<=": operator.le, "!=": operator.ne}
    check(op in ops, "Invalid operator")
    return ops[op](x, y)


def field(row, key):
    value = row[key]
    if isinstance(value, dict):
        return value.get("value", value.get("Address", value.get("FreeFormNumber")))
    return value


def search(table, a):
    records = rows(table)
    c = a.get("criteria", [])
    opts = {k: v for k, v in a.items() if k in options}
    if isinstance(c, dict):
        opts.update({k: v for k, v in c.items() if k in options})
        simple = [dict(field=k, value=v) for k, v in c.items() if k not in options]
        c = c.get("filters", c.get("criteria", simple))
    validate(opts, obj(**options))
    check(isinstance(c, list), "Invalid criteria")
    if table == "payments":
        if "customer_ref" in a:
            c.append(dict(field="CustomerRef", value=a["customer_ref"]))
        for key, op in [("txn_date_from", ">="), ("txn_date_to", "<=")]:
            if key in a:
                c.append(dict(field="TxnDate", value=a[key], operator=op))
    for f in c:
        key, op, value = f.get("field") or f.get("key"), f.get("operator", "="), f["value"]
        check(op in ("=", "<", ">", "<=", ">=", "IN", "LIKE"), "Invalid operator")
        values = value if op == "IN" else [value]
        check(isinstance(values, list) and values, "Expected filter values")
        for v in values:
            if key in ("DueDate", "TxnDate"):
                date.fromisoformat(v)
            elif key in ("Balance", "TotalAmt"):
                check(type(v) in (float, int), "Expected numeric " + key)
        records = [r for r in records if compare(field(r, key), op, value)]
    if opts.get("count"):
        return result(f"Count: {len(records)}", count=len(records))
    for order in ("asc", "desc"):
        if order in opts:
            records = sorted(records, key=lambda r: field(r, opts[order]), reverse=order == "desc")
    total, start = len(records), opts.get("offset", 0)
    records, more = page(records, start, max(1, total) if opts.get("fetchAll") else opts.get("limit", 100), max(1000, total))
    header = f"Found {total} {table}" + (f". Showing {int(start) + 1} to {more}. Use offset {more} for the rest" if more else "")
    return result(header, *([records] if table == "payments" else records), count=len(records))


def aged(a):
    day = date.fromisoformat(a.get("report_date", str(today)))
    # Restore payments posted after a historical report date.
    later = {}
    if day < today:
        for payment in rows("payments"):
            if payment["TxnDate"] > str(day):
                for line in payment["Line"]:
                    for link in line["LinkedTxn"]:
                        if link["TxnType"] == "Invoice":
                            key = link["TxnId"]
                            later[key] = later.get(key, 0) + line["Amount"]
    groups = {}
    for inv in rows("invoices"):
        customer = inv["CustomerRef"]
        balance = inv["Balance"] + later.get(inv["Id"], 0)
        if not balance or inv["TxnDate"] > str(day):
            continue
        if a.get("customer", customer["value"]) != customer["value"]:
            continue
        buckets = groups.setdefault(customer["name"], [0] * 5)
        age = (day - date.fromisoformat(inv["DueDate"])).days
        buckets[min(4, max(0, (age + 29) // 30))] += balance
    labels = ["Customer", "Current", "1 - 30", "31 - 60", "61 - 90", "91 and over", "Total"]
    data = [dict(ColData=[dict(value=str(v)) for v in [name, *values, sum(values)]])
            for name, values in groups.items()]
    report = dict(Header=dict(ReportName="AgedReceivables", EndPeriod=str(day)),
                  Columns=dict(Column=[dict(ColTitle=k) for k in labels]), Rows=dict(Row=data))
    return result("Aged Receivables Report:", report, count=len(data))


def quickbooks(name, a):
    if name.startswith("search_"):
        return search(name[7:], a)
    if name == "get_aged_receivables":
        return aged(a)
    records = rows("invoices")
    if name == "create_invoice":
        customer = find(rows("customers"), a["customer_ref"], "Id")
        lines = []
        for line in a["line_items"]:
            qty, price = line["qty"], line["unit_price"]
            check(qty > 0 and price >= 0, "Invalid line amount")
            detail = dict(ItemRef=dict(value=line["item_ref"]), Qty=qty, UnitPrice=price)
            lines.append(dict(Amount=round(qty * price, 2), Description=line.get("description", ""),
                              DetailType="SalesItemLineDetail", SalesItemLineDetail=detail))
        total = round(sum(line["Amount"] for line in lines), 2)
        check(math.isfinite(total), "Invalid total")
        day = date.fromisoformat(a.get("txn_date", str(today)))
        ident = str(max((int(r["Id"]) for r in records), default=0) + 1)
        number = a.get("doc_number", "INV-" + ident)
        check(number and all(r["DocNumber"] != number for r in records), "Invalid or duplicate DocNumber")
        address = email(a.get("bill_email", customer["PrimaryEmailAddr"]["Address"]))
        inv = dict(Id=ident, DocNumber=number, CustomerRef=dict(value=customer["Id"], name=customer["DisplayName"]),
                   TxnDate=str(day), DueDate=str(day + timedelta(days=30)), TotalAmt=total, Balance=total,
                   EmailStatus="NotSet", BillEmail=dict(Address=address), Line=lines, PrivateNote=a.get("private_note", ""))
        customer["Balance"] = round(customer["Balance"] + total, 2)
        records.append(inv)
        return result("Invoice created successfully:", inv)
    inv = find(records, a["invoice_id"], "Id")
    if name == "send_invoice":
        check(inv["EmailStatus"] != "EmailSent" or a.get("allow_resend"), "Already sent")
        inv["BillEmail"]["Address"] = email(a.get("send_to", inv["BillEmail"]["Address"]))
        inv["EmailStatus"] = "EmailSent"
        return result(f"Invoice {inv['Id']} emailed:", inv)
    return result(f"Invoice details for ID {inv['Id']}:", inv)


# Jobber GraphQL fields exposed as individual tools.
connection = dict(first=I, after=S, searchTerm=S)
time_range = obj(before=S, after=S, eq=S)
tool("jobber", "jobs", "List jobs with completedAt and invoices.nodes. Status includes archived, requires_invoicing and upcoming.",
     obj(filter=obj(status=S, completedAt=time_range), **connection))
tool("jobber", "clients", "Search clients by name.", obj(**connection))
for entity in ("job", "client"):
    tool("jobber", entity, "Fetch a " + entity + " by ID.", obj("id", id=S))
tool("jobber", "jobEdit", "Edit a job title or instructions.",
     obj("jobId input", jobId=S, input=obj(title=S, instructions=S)), "change")


def jobber(name, a):
    if name.startswith("client"):
        records = [dict(id=c["Id"], name=c["DisplayName"], balance=c["Balance"],
                        emails=[dict(address=c["PrimaryEmailAddr"]["Address"])]) for c in rows("customers")]
    else:
        records = rows("jobs")
    if name == "jobEdit":
        job = find(records, a["jobId"])
        job.update(a["input"], updatedAt=now)
        return result(dict(data=dict(jobEdit=dict(job=job, userErrors=[]))))
    if name in ("client", "job"):
        return result({"data": {name: find(records, a["id"])}})
    rules = a.get("filter", {})
    if "status" in rules:
        check(rules["status"] in "requires_invoicing archived late today upcoming action_required on_hold unscheduled active".split(),
              "Invalid job status")
        records = [r for r in records if r["jobStatus"] == rules["status"]]
    for rel, value in rules.get("completedAt", {}).items():
        op = dict(before="<", after=">", eq="=")[rel]
        records = [r for r in records if r["completedAt"] and compare(timestamp(r["completedAt"]), op, timestamp(value))]
    term = a.get("searchTerm", "").lower()
    records = [r for r in records if term in json.dumps(r).lower()]
    offset = a.get("after", "0")
    nodes, token = page(records, offset, a.get("first", 20), 100)
    info = dict(hasNextPage=bool(token), endCursor=str(int(offset) + len(nodes)) if nodes else None)
    return result({"data": {name: dict(nodes=nodes, totalCount=len(records), pageInfo=info)}}, count=len(nodes))


hs = "hubspot"
deal_type = dict(type="string", enum=["deals"])
crm_filter = obj("propertyName operator value", propertyName=S, operator=S, value=S)
tool(hs, "discover_hubspot_schema", "List available object types and permissions.", obj())
tool(hs, "search_properties", "Look up deal properties by keyword.", obj("objectType", objectType=deal_type, keywords=array(S)))
tool(hs, "get_crm_objects", "Fetch up to 100 deals by ID.",
     obj("objectType objectIds", objectType=deal_type, objectIds=array(S), properties=array(S)))
tool(hs, "search_crm_objects", "Search deals. Operators EQ NEQ LT LTE GT GTE. Groups OR, filters AND. Sort by property, prefix - for descending.",
     obj("objectType", objectType=deal_type, query=S, properties=array(S), limit=I, after=S,
         sorts=array(S), filterGroups=array(obj("filters", filters=array(crm_filter)))))
tool(hs, "manage_crm_objects", "Preview a deal update. Repeat with confirmed=true after approval.",
     obj("objectType objectId properties", objectType=deal_type, objectId=S, properties=dict(type="object"), confirmed=B), "change")


def crm_match(props, rule):
    key, value = rule["propertyName"], rule["value"]
    actual = props[key]
    if key == "amount":
        actual, value = float(actual), float(value)
    if key in ("closedate", "hs_lastmodifieddate"):
        actual = timestamp(actual)
        value = datetime.fromtimestamp(int(value) / 1000, timezone.utc) if value.isdigit() else timestamp(value)
    op = dict(EQ="=", NEQ="!=", LT="<", LTE="<=", GT=">", GTE=">=")[rule["operator"]]
    return compare(actual, op, value)


def hubspot(name, a):
    if name == "discover_hubspot_schema":
        return result(dict(objectTypes=[dict(name="deals", readable=True, writable=True)]))
    check(a["objectType"] == "deals", "Unknown object type")
    records = rows("deals")
    keys = sorted({k for r in records for k in r["properties"]})
    if name == "search_properties":
        words = a.get("keywords", [])
        check(len(words) <= 5)
        props = [dict(name=k, label=k) for k in keys if not words or any(w.lower() in k for w in words)]
        return result(dict(results=props), count=len(props))
    if name == "manage_crm_objects":
        deal = find(records, a["objectId"])
        patch = a["properties"]
        check(patch.keys() <= {"dealname", "amount", "closedate", "dealstage"}, "Invalid property")
        check(all(isinstance(v, str) and v for v in patch.values()))
        if "amount" in patch:
            amount = float(patch["amount"])
            check(math.isfinite(amount) and amount >= 0)
        if "closedate" in patch:
            timestamp(patch["closedate"])
        if not a.get("confirmed"):
            return result(dict(confirmationRequired=True, objectId=deal["id"], proposedChanges=patch))
        deal["properties"].update(patch, hs_lastmodifieddate=now)
        deal["updatedAt"] = now
        return result(dict(results=[deal]))
    token = None
    if name == "get_crm_objects":
        check(len(a["objectIds"]) <= 100)
        records = [find(records, k) for k in a["objectIds"]]
        total = len(records)
    else:
        groups = [g["filters"] for g in a.get("filterGroups", [])]
        check(len(groups) <= 5 and all(len(g) <= 6 for g in groups))
        query = a.get("query", "").lower()
        records = [r for r in records if query in r["properties"]["dealname"].lower()
                   and (not groups or any(all(crm_match(r["properties"], f) for f in g) for g in groups))]
        for sort in reversed(a.get("sorts", [])):
            key = sort.lstrip("-")
            cast = float if key == "amount" else str
            records.sort(key=lambda r: cast(r["properties"][key]), reverse=sort.startswith("-"))
        total = len(records)
        records, token = page(records, a.get("after", "0"), a.get("limit", 10), 200)
    output = dict(total=total, results=[dict(r, properties={k: r["properties"][k] for k in a.get("properties", keys)})
                                        for r in records])
    if token:
        output["paging"] = dict(next=dict(after=token))
    return result(output, count=len(records))


paging = dict(pageToken=S, pageSize=I)
mail_fields = dict(to=array(S), cc=array(S), bcc=array(S), subject=S, body=S, replyToMessageId=S)
tool("gmail", "search_threads", "Search snippets. Supports from:, to:, subject:, in:, is:, after:, before: and plain words.",
     obj(query=S, includeTrash=B, view=S, **paging))
tool("gmail", "get_thread", "Read messages in a thread.", obj("threadId", threadId=S))
tool("gmail", "get_message", "Read a message including plaintextBody.", obj("messageId", messageId=S))
tool("gmail", "create_draft", "Save a plain text draft without sending.", obj(**mail_fields), "add")
tool("gmail", "send_message", "Immediately send an email or existing draft.", obj(draftId=S, **mail_fields), "change")
tool("gmail", "update_message_labels", "Add or remove labels, including INBOX and UNREAD.",
     obj("messageId", messageId=S, addLabelIds=array(S), removeLabelIds=array(S)), "change")
tool("gmail", "trash_message", "Move a message to trash.", obj("messageId", messageId=S), "change")


def mail_match(m, term):
    if term.startswith("-"):
        return not mail_match(m, term[1:])
    key, sep, value = term.partition(":")
    if term == "is:read":
        return "UNREAD" not in m["labelIds"]
    if key in ("in", "is", "label") and sep:
        return value.upper() in m["labelIds"]
    if key in ("after", "before") and sep:
        day = date.fromisoformat(value.replace("/", "-"))
        return (timestamp(m["date"]).date() >= day) == (key == "after")
    fields = {"from": "sender", "to": "toRecipients", "subject": "subject"}
    if sep and key in fields:
        return value in str(m[fields[key]]).lower()
    return term in " ".join(str(m[k]) for k in (*fields.values(), "plaintextBody")).lower()


def gmail(name, a):
    records = rows("emails")
    if name in ("send_message", "create_draft"):
        send = name == "send_message"
        if "draftId" in a:
            m = find(records, a["draftId"])
            check("DRAFT" in m["labelIds"], "Not a draft")
        else:
            ident = uuid.uuid4().hex
            thread = find(records, a["replyToMessageId"])["threadId"] if "replyToMessageId" in a else ident
            m = dict(id=ident, threadId=thread, sender=rows("mailbox")[0]["address"], subject=a.get("subject", ""),
                     plaintextBody=a.get("body", ""), snippet=a.get("body", "")[:80])
            for k in ("to", "cc", "bcc"):
                m[k + "Recipients"] = [email(v) for v in a.get(k, [])]
        check(not send or m["toRecipients"], "Missing recipient")
        check(not send or m["plaintextBody"], "Missing body")
        m.update(labelIds=["SENT" if send else "DRAFT"], date=now)
        if "draftId" not in a:
            records.append(m)
        return result(dict(id=m["id"], threadId=m["threadId"]))
    if "messageId" in a:
        m = find(records, a["messageId"])
        if name == "get_message":
            return result(m)
        if name == "trash_message":
            m["labelIds"] = ["TRASH"]
            return result({})
        labels = set(m["labelIds"])
        changes = set(a.get("addLabelIds", [])) | set(a.get("removeLabelIds", []))
        check(changes and not changes.intersection({"SENT", "DRAFT", "TRASH"}), "Invalid labels")
        m["labelIds"] = sorted((labels | set(a.get("addLabelIds", []))) - set(a.get("removeLabelIds", [])))
        return result(dict(messageId=m["id"], labelIds=m["labelIds"]))
    threads = {}
    for m in sorted(records, key=lambda m: timestamp(m["date"]), reverse=True):
        threads.setdefault(m["threadId"], []).insert(0, m)
    if name == "get_thread":
        messages = threads[a["threadId"]]
        return result(dict(id=a["threadId"], messages=messages, messageCount=len(messages)), count=len(messages))
    terms = shlex.split(a.get("query", "").lower())
    view = a.get("view", "THREAD_VIEW_MINIMAL")
    check(view in ("THREAD_VIEW_MINIMAL", "THREAD_VIEW_SUMMARY", "THREAD_VIEW_METADATA_ONLY", "THREAD_VIEW_IDS_ONLY"))
    omit = {"plaintextBody"} | ({"snippet", "subject"} if view.endswith("METADATA_ONLY") else set())
    matches = []
    for tid, messages in threads.items():
        visible = [m for m in messages if a.get("includeTrash") or "TRASH" not in m["labelIds"]]
        if any(all(mail_match(m, t) for t in terms) for m in visible):
            subset = visible[-1:] if view.endswith("SUMMARY") else visible[-5:]
            brief = [{k: v for k, v in m.items() if k not in omit} for m in subset]
            matches.append(dict(id=tid) if view.endswith("IDS_ONLY") else dict(id=tid, messages=brief, messageCount=len(visible)))
    return google_page("threads", matches, a, 20, 50, resultCountEstimate=str(len(matches)))


def google_page(key, records, a, default, maximum, **output):
    batch, token = page(records, a.get("pageToken", "0"), a.get("pageSize", default), maximum)
    output[key] = batch
    if token:
        output["nextPageToken"] = token
    return result(output, count=len(batch))


cal = "calendar"
times = dict(calendarId=S, startTime=S, endTime=S)
tool(cal, "list_calendars", "List available calendars.", obj(**paging))
tool(cal, "list_events", "List events overlapping an ISO time window.", obj(fullText=S, **times, **paging))
tool(cal, "get_event", "Read an event.", obj("eventId", eventId=S, calendarId=S))
tool(cal, "create_event", "Create an event using ISO timestamps (default UTC).",
     obj("summary startTime endTime", summary=S, location=S, description=S,
         attendees=array(obj("email", email=S)), **times), "add")
tool(cal, "delete_event", "Cancel an event.", obj("eventId", eventId=S, calendarId=S), "change")


def calendar(name, a):
    info = dict(id="primary", summary="Work", timeZone="UTC")
    if name == "list_calendars":
        return google_page("calendars", [info], a, 100, 250)
    check(a.get("calendarId", "primary") == "primary", "Calendar not found")
    records = rows("events")
    if "eventId" in a:
        event = find(records, a["eventId"])
        if name == "delete_event":
            records.remove(event)
            event.update(status="cancelled", updated=now)
        return result(event)
    start = timestamp(a.get("startTime", "0001-01-01"))
    end = timestamp(a.get("endTime", "9999-12-31"))
    check(start < end, "Invalid time range")
    if name == "create_event":
        for guest in a.get("attendees", []):
            email(guest["email"])
        event = {k: a[k] for k in ("summary", "location", "description", "attendees") if k in a}
        event.update(id=uuid.uuid4().hex, start=dict(dateTime=start.isoformat()), end=dict(dateTime=end.isoformat()),
                     status="confirmed", created=now, updated=now)
        records.append(event)
        return result(event)
    terms = a.get("fullText", "").lower().split()
    matches = [r for r in records if timestamp(r["end"]["dateTime"]) > start
               and timestamp(r["start"]["dateTime"]) < end and all(t in json.dumps(r).lower() for t in terms)]
    matches.sort(key=lambda r: timestamp(r["start"]["dateTime"]))
    return google_page("events", matches, a, 100, 250, summary="Work", timeZone="UTC")


# Plaid operation IDs. The local folder supplies the Item, so no access token.
account_ids = dict(account_ids=array(S))
for operation in ("accountsGet", "accountsBalanceGet"):
    tool("bank", operation, "List accounts and balances.", obj(options=obj(**account_ids)))
tool("bank", "transactionsGet", "Posted transactions (negative = deposit), inclusive YYYY-MM-DD range.",
     obj("start_date end_date", start_date=S, end_date=S, options=obj(count=I, offset=I, **account_ids)))
tool("bank", "transactionsSync", "Page through added transactions from a cursor.", obj(cursor=S, count=I))
transaction = obj("date_transacted date_posted amount description", date_transacted=S, date_posted=S,
                  amount=N, description=S, account_id=S)
tool("bank", "sandboxTransactionsCreate", "Post test transactions to a checking account.",
     obj("transactions", transactions=array(transaction)), "add")


def bank(name, a):
    accounts = rows("accounts")
    opts = a.get("options", {})
    if "account_ids" in opts:
        accounts = [find(accounts, k, "account_id") for k in opts["account_ids"]]
    output = dict(request_id=uuid.uuid4().hex)
    if name == "sandboxTransactionsCreate":
        changes = []
        for txn in a["transactions"]:
            acct = find(accounts, txn.get("account_id", accounts[0]["account_id"]), "account_id")
            posted, transacted = date.fromisoformat(txn["date_posted"]), date.fromisoformat(txn["date_transacted"])
            check(today - timedelta(days=730) <= transacted <= posted <= today, "INVALID_DATE")
            changes.append((acct, dict(transaction_id=uuid.uuid4().hex, account_id=acct["account_id"],
                                       name=txn["description"], amount=txn["amount"], pending=False,
                                       iso_currency_code=acct["balances"]["iso_currency_code"],
                                       date=str(posted), authorized_date=str(transacted))))
        for acct, record in changes:
            rows("transactions").append(record)
            for key in ("available", "current"):
                acct["balances"][key] = round(acct["balances"][key] - record["amount"], 2)
        return result(output)
    output.update(accounts=accounts, item=dict(item_id="practice"))
    if name.startswith("accounts"):
        return result(output, count=len(accounts))
    records = rows("transactions")
    if name == "transactionsSync":
        batch, token = page(records, a.get("cursor", "0"), a.get("count", 100), 500)
        output.update(added=batch, modified=[], removed=[], has_more=bool(token), next_cursor=token or str(len(records)))
    else:
        start, end = date.fromisoformat(a["start_date"]), date.fromisoformat(a["end_date"])
        check(start <= end, "INVALID_DATE_RANGE")
        ids = {acct["account_id"] for acct in accounts}
        matches = [r for r in records if r["account_id"] in ids and str(start) <= r["date"] <= str(end)]
        matches.sort(key=lambda r: r["date"], reverse=True)
        batch, _ = page(matches, opts.get("offset", 0), opts.get("count", 100), 500)
        output.update(transactions=batch, total_transactions=len(matches))
    return result(output, count=len(batch))


handlers = dict(quickbooks=quickbooks, jobber=jobber, hubspot=hubspot, gmail=gmail, calendar=calendar, bank=bank)


def call(name, arguments):
    if name not in tools:
        return dict(isError=True, content=result("Unknown tool")[0])
    app = tool_apps[name]
    entry = dict(time=datetime.now(timezone.utc).isoformat(), app=app, tool=name, arguments=arguments)
    read = tools[name]["annotations"]["readOnlyHint"]
    try:
        validate(arguments, tools[name]["inputSchema"])
        content, count = handlers[app](name, arguments)
    except (ValueError, KeyError, IndexError, TypeError, AttributeError, OverflowError) as exc:
        message = str(exc) if isinstance(exc, ValueError) else "Invalid argument or unknown ID"
        content, count = result(message, count=0)
        entry["error"] = message
    if read:
        entry["count"] = count
    elif "error" in entry or (name == "manage_crm_objects" and not arguments.get("confirmed")):
        # Rejected writes and previews do not represent changes.
        return dict(content=content, isError="error" in entry)
    with data_file("_reads.jsonl" if read else "_writes.jsonl", "a") as log:
        log.write(json.dumps(entry) + "\n")
    return dict(content=content, isError="error" in entry)


def rpc(request):
    reply = dict(jsonrpc="2.0", id=None)
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
        return dict(reply, error=dict(code=-32600, message="Invalid Request"))
    if "id" not in request:  # Includes notifications/initialized.
        return None
    reply["id"] = request["id"]
    method = request["method"]
    params = request.get("params", {})
    if not isinstance(params, dict):
        return dict(reply, error=dict(code=-32602, message="Invalid params"))
    if method == "initialize":
        versions = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
        version = params.get("protocolVersion")
        data = dict(protocolVersion=version if version in versions else versions[-1], capabilities=dict(tools={}),
                    serverInfo=dict(name="practice-" + args.app, version="1.0"),
                    instructions=f"Use {now} as the current time for this practice company.")
    elif method == "ping":
        data = {}
    elif method == "tools/list":
        data = dict(tools=list(tools.values()))
    elif method == "tools/call":
        if not isinstance(params.get("name"), str):
            return dict(reply, error=dict(code=-32602, message="Invalid params"))
        data = call(params["name"], params.get("arguments", {}))
    else:
        return dict(reply, error=dict(code=-32601, message="Method not found"))
    return dict(reply, result=data)


for line in sys.stdin:
    try:
        response = rpc(json.loads(line))
    except json.JSONDecodeError:
        response = dict(jsonrpc="2.0", id=None, error=dict(code=-32700, message="Parse error"))
    if response is not None:
        print(json.dumps(response), flush=True)

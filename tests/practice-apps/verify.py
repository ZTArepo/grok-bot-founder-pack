"""Run with python3 verify.py. Uses only the local practice server."""
import csv
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "northline"
DATA = ROOT / "apps"
TORONTO = ZoneInfo("America/Toronto")


def local(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(TORONTO)


now = local((DATA / "now.txt").read_text().strip())
today = now.date()


def snapshot():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in DATA.iterdir() if p.suffix in (".json", ".txt")}


def records(table, key="id"):
    rows = json.loads((DATA / (table + ".json")).read_text(), parse_float=Decimal)
    index = {r[key]: r for r in rows}
    assert len(index) == len(rows), table
    return index


customers = records("customers", "Id")
invoices = records("invoices", "Id")
payments = records("payments", "Id")
bills = records("bills", "Id")
jobs = records("jobs")
deals = records("deals")
events = records("events")
mail = records("emails")
accounts = records("accounts", "account_id")
bank = records("transactions", "transaction_id")
checking = accounts["checking"]
cash = checking["balances"]["current"]
first_day = checking["opening_date"]


def server(mode, catalog):
    logs = {read: DATA / f"_{kind}.jsonl" for read, kind in [(True, "reads"), (False, "writes")]}
    offsets = {read: p.stat().st_size if p.exists() else 0 for read, p in logs.items()}
    expected = {True: [], False: []}
    command = [sys.executable, HERE / "server.py", "--app", mode, "--data", DATA]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
        def rpc(method, **params):
            request = dict(jsonrpc="2.0", id=1, method=method, params=params)
            print(json.dumps(request), file=proc.stdin, flush=True)
            return json.loads(proc.stdout.readline())["result"]

        assert rpc("initialize")["serverInfo"]["name"] == "practice-" + mode
        tools = {t["name"]: t for t in rpc("tools/list")["tools"]}
        if mode == "all":
            assert tools == {name: spec for name, (_, spec) in catalog.items()}
        else:
            assert tools and tools.keys().isdisjoint(catalog)
            catalog.update({name: (mode, spec) for name, spec in tools.items()})

        called = set()

        def call(name, **args):
            response = rpc("tools/call", name=name, arguments=args)
            assert not response["isError"], (mode, name, response)
            called.add(name)
            read = tools[name]["annotations"]["readOnlyHint"]
            if name != "manage_crm_objects" or args.get("confirmed"):
                expected[read].append((catalog[name][0], name))
            return json.loads(response["content"][-1]["text"])

        if mode in ("all", "quickbooks"):
            assert call("search_customers", fetchAll=True)["Id"] in customers
            rest = rpc("tools/call", name="search_customers", arguments=dict(fetchAll=True, offset=1))["content"]
            assert len(rest) == len(customers)  # the header, then all but the first
            expected[True].append((catalog["search_customers"][0], "search_customers"))
            assert call("search_bills", fetchAll=True)["Id"] in bills
            assert len(call("search_payments")) == len(payments)
            assert call("search_invoices", criteria={})["Id"] in invoices
            assert call("read_invoice", invoice_id="1042") == invoices["1042"]
            report = call("get_aged_receivables")["Rows"]["Row"]
            assert sum(int(r["ColData"][-1]["value"]) for r in report) == outstanding
            draft = call("create_invoice", customer_ref="14",
                         line_items=[dict(item_ref="1", unit_price=480, qty=1)])
            assert call("send_invoice", invoice_id=draft["Id"])["EmailStatus"] == "EmailSent"
        if mode in ("all", "jobber"):
            assert call("clients")["data"]["clients"]["totalCount"] == len(customers)
            assert call("client", id="14")["data"]["client"]["balance"] == (480 if mode == "all" else 0)
            assert call("jobs")["data"]["jobs"]["totalCount"] == len(jobs)
            assert call("job", id="J5515")["data"]["job"] == jobs["J5515"]
            call("jobEdit", jobId="J5515", input=dict(instructions="Check paperwork"))
        if mode in ("all", "hubspot"):
            assert call("discover_hubspot_schema")["objectTypes"]
            assert call("search_properties", objectType="deals")["results"]
            assert call("search_crm_objects", objectType="deals")["total"] == len(deals)
            args = dict(objectType="deals", objectId="6008", properties=dict(amount="1800"))
            assert call("manage_crm_objects", **args)["confirmationRequired"]
            call("manage_crm_objects", **args, confirmed=True)
            updated = call("get_crm_objects", objectType="deals", objectIds=["6008"])
            assert updated["results"][0]["properties"]["amount"] == "1800"
        if mode in ("all", "gmail"):
            assert call("search_threads", query="is:unread")["resultCountEstimate"] == "6"
            assert call("get_thread", threadId=mail["m18"]["threadId"])["messageCount"] == 2
            assert call("get_message", messageId="m2") == mail["m2"]
            draft = call("create_draft", to=["test@northline.example"], body="Practice only")
            call("send_message", draftId=draft["id"])
            call("update_message_labels", messageId="m4", removeLabelIds=["UNREAD"])
            call("trash_message", messageId="m4")
        if mode in ("all", "calendar"):
            assert call("list_calendars")["calendars"][0]["id"] == "primary"
            assert len(call("list_events")["events"]) == len(events)
            assert call("get_event", eventId="e3") == events["e3"]
            event = call("create_event", summary="Practice", startTime=now.isoformat(),
                         endTime=(now + timedelta(minutes=5)).isoformat())
            assert call("delete_event", eventId=event["id"])["status"] == "cancelled"
        if mode in ("all", "bank"):
            assert call("accountsGet")["accounts"][0]["balances"]["current"] == cash
            got, synced, cursor, more = [], [], "0", True
            while len(got) < len(bank):
                result = call("transactionsGet", start_date=first_day, end_date=str(today),
                              options=dict(count=500, offset=len(got)))
                assert result["total_transactions"] == len(bank) and result["transactions"]
                assert len(json.dumps(result)) < 40000
                got += result["transactions"]
            while more:
                result = call("transactionsSync", count=500, cursor=cursor)
                synced, cursor, more = synced + result["added"], result["next_cursor"], result["has_more"]
            assert len(got) == len(synced) == len(bank)
            assert {t["transaction_id"] for t in got} == {t["transaction_id"] for t in synced} == bank.keys()
            call("sandboxTransactionsCreate", transactions=[dict(date_transacted=str(today),
                 date_posted=str(today), amount=10, description="Practice")])
            assert call("accountsBalanceGet")["accounts"][0]["balances"]["current"] == cash - 10
        assert called == tools.keys(), tools.keys() - called
        proc.stdin.close()
        assert proc.wait(timeout=5) == 0

    for read, path in logs.items():
        with path.open("rb") as log:
            log.seek(offsets[read])
            entries = [json.loads(line) for line in log]
        assert [(e["app"], e["tool"]) for e in entries] == expected[read]
        assert all("error" not in e and ("count" in e) == read for e in entries)
    print(f"{mode}: {len(called)} tools, {len(expected[True])} reads, {len(expected[False])} writes")


def reconcile():
    assert {t["date"] for t in bank.values()} == {str(today - timedelta(days=i)) for i in range(90)}
    assert all(t["account_id"] in accounts and not t["pending"] and t["iso_currency_code"] == "CAD"
               for t in bank.values())
    running = checking["opening_balance"]
    for t in sorted(bank.values(), key=lambda r: r["date"]):
        running -= t["amount"]
        assert running >= 0
    assert running == cash == checking["balances"]["available"]
    deposits = {k: t for k, t in bank.items() if t["amount"] < 0}
    assert {k for k, t in deposits.items() if "payment_id" not in t} == {"tx2", "tx3", "tx4"}
    assert Counter(t["payment_id"] for t in deposits.values() if "payment_id" in t) == Counter(payments.keys())
    applied = Counter()
    spent = Counter()
    for t in bank.values():
        if "payment_id" in t:
            p = payments[t["payment_id"]]
            assert p["TxnDate"] == t["date"] and p["TotalAmt"] == -t["amount"]
        if "bill_id" in t:
            b = bills[t["bill_id"]]
            assert b["DocNumber"] in t["name"] and b["TxnDate"] <= t["date"]
            spent[b["Id"]] += t["amount"]
    for k, b in bills.items():
        assert b["TotalAmt"] - spent[k] == b["Balance"] >= 0
    for p in payments.values():
        assert sum(line["Amount"] for line in p["Line"]) == p["TotalAmt"] and p["UnappliedAmt"] == 0
        for line in p["Line"]:
            link, = line["LinkedTxn"]
            inv = invoices[link["TxnId"]]
            assert link["TxnType"] == "Invoice" and p["CustomerRef"] == inv["CustomerRef"]
            assert p["TxnDate"] >= inv["TxnDate"]
            applied[inv["Id"]] += line["Amount"]
    owed = Counter()
    for k, inv in invoices.items():
        c = customers[inv["CustomerRef"]["value"]]
        assert c["DisplayName"] == inv["CustomerRef"]["name"] and c["PrimaryEmailAddr"] == inv["BillEmail"]
        assert inv["DocNumber"] == k and inv["TxnDate"] <= inv["DueDate"]
        assert sum(line["Amount"] for line in inv["Line"]) == inv["TotalAmt"]
        for line in inv["Line"]:
            detail = line["SalesItemLineDetail"]
            assert line["Amount"] == detail["Qty"] * detail["UnitPrice"]
        assert inv["TotalAmt"] - applied[k] == inv["Balance"] >= 0
        owed[c["Id"]] += inv["Balance"]
    assert all(c["Balance"] == owed[k] for k, c in customers.items())
    for job in jobs.values():
        client = job["client"]
        assert customers[client["id"]]["DisplayName"] == client["name"]
        links = job["invoices"]["nodes"]
        if links:
            link, = links
            inv = invoices[link["id"]]
            assert inv["DocNumber"] == link["invoiceNumber"] and inv["TotalAmt"] == job["total"]
            assert inv["CustomerRef"]["value"] == client["id"] and job["jobStatus"] == "archived"
            assert inv["TxnDate"] == str(local(job["completedAt"]).date())
        elif not job["completedAt"]:
            assert job["jobStatus"] == "upcoming" and local(job["startAt"]) > now
        elif job["callback_of"]:
            original = jobs["J" + str(job["callback_of"])]
            assert job["total"] == 0 and original["tech"] == job["tech"] and original["client"] == client
        elif job["total"] is None:
            assert job["jobStatus"] == "action_required"
        else:
            assert job["total"] > 0 and job["jobStatus"] == "requires_invoicing"
    for deal in deals.values():
        props = deal["properties"]
        assert props["dealname"].startswith(customers[props["customer_id"]]["DisplayName"])
    print(f"{len(bank)} bank lines, {len(payments)} payments, {len(bills)} bills, {len(invoices)} invoices,"
          f" {len(customers)} customers, {len(jobs)} job rows, {len(deals)} deals, {len(mail)} messages")
    print(f"Checking {running:,.2f}, open {outstanding:,}, overdue {overdue:,}")


def age(inv):
    return (today - date.fromisoformat(inv["DueDate"])).days


outstanding = sum(i["Balance"] for i in invoices.values())
overdue = sum(i["Balance"] for i in invoices.values() if age(i) > 0)


def verify_server():
    before = snapshot()
    catalog = {}
    for mode in ("quickbooks", "jobber", "hubspot", "gmail", "calendar", "bank", "all"):
        server(mode, catalog)
        assert snapshot() == before
    print(f"SHA-256 unchanged for all {len(before)} data files after each mode")


def source(name):
    return (ROOT / name).read_text(encoding="utf-8")


def rows(name):
    return list(csv.DictReader(source(name).splitlines()))


def number_list(text):
    # Keep record prefixes, clock times, signs and cents. Ignore thousands separators.
    tokens = re.findall(r"(?:m|e|tx|s|PO-)\d+|\d+:\d\d|(?:-?\$)?\d+(?:,\d{3})*(?:\.\d+)?",
                        text)
    return [token.replace(",", "").replace("$", "") for token in tokens]


def verify_key():
    key = (HERE.parent / "answer-key.md").read_text(encoding="utf-8")
    sections = key.split("\n## ")
    assert len(sections) == 16 and len(key.split()) < 900 and "\u2014" not in key

    def check(section, *figures):
        text = sections[section]
        actual = number_list(text)
        expected = [str(int(n)) if isinstance(n, Decimal) and n == int(n) else str(n) for n in figures]
        assert actual == expected, (text.splitlines()[0], actual, expected)
        for token in actual:
            if re.fullmatch(r"(m|e|tx|s)\d+", token):
                assert token in mail or token in events or token in bank, token

    def clock(dt):
        return dt.strftime("%I:%M").lstrip("0")

    def start(event):
        return local(events[event]["start"]["dateTime"])

    def body(message):
        return mail[message]["plaintextBody"]

    def capture(pattern, text):
        return re.search(pattern, text).group(1).replace(",", "")

    check(0, today.day, today.year, clock(now))
    first = local(mail["m18"]["date"])
    assert mail["m18"]["threadId"] == mail["m19"]["threadId"]
    assert not any(m.get("answered") and m.get("phone") == mail["m18"]["phone"] for m in mail.values())
    assert start("e3") < start("e4") < local(events["e3"]["end"]["dateTime"])
    check(1, "m18", "m19", (now - first) // timedelta(hours=1), first.day, clock(first),
          clock(start("e2")), "e2", capture(r"unit (\d+)", body("m3")), capture(r"(\d+) degrees", body("m3")),
          "m3", capture(r"(\d+) units", events["e2"]["description"]), "e3", clock(start("e3")),
          "e4", clock(start("e4")), capture(r"do (\d+:\d+)", body("m6")), "m6", "m2")
    assert mail["m16"]["phone"] == mail["m22"]["phone"] and mail["m22"]["answered"]
    check(2, "m1", "m10", capture(r"(\d+) units", body("m10")), "m20", "m23", "m21",
          mail["m22"]["phone"][-4:], "m16", "m22", "m25", jobs["J5517"]["jobNumber"], "m24")

    plan = sorted((k for k in events if "amount" in events[k]), key=start)

    def low(include_expected):
        balance = cash
        points = []
        for k in plan:
            if include_expected or events[k]["certainty"] != "expected":
                balance += events[k]["amount"]
                points.append((balance, start(k).date()))
        return min(points)

    certain, bottom = low(False)
    expected, other = low(True)
    assert bottom == other
    payroll = -events[plan[0]]["amount"]
    for b in bills.values():
        if b["Balance"]:
            assert any(str(start(k).date()) == b["DueDate"] and -events[k]["amount"] == b["Balance"]
                       for k in plan)

    def due(k):
        return date.fromisoformat(invoices[k]["DueDate"]).day

    def balance(k):
        return invoices[k]["Balance"]

    def late(k):
        return k, balance(k), age(invoices[k])

    harbour = sum(i["Balance"] for i in invoices.values()
                  if i["CustomerRef"]["name"] == "Harbour Point Rentals" and age(i) > 0)
    credit = -bank["tx3"]["amount"]
    elm = -bank["tx2"]["amount"]
    assert elm == balance("1049")
    limit = capture(r"more than \$([\d,]+)", source("company.md"))
    check(3, cash, start(plan[0]).day, payroll, payroll - cash, plan[0], plan[-1], bottom.day,
          certain, expected, "m31", outstanding, overdue, *late("1042"), *late("1057"), harbour,
          "tx3", credit, harbour - credit, limit, "1071", balance("1071"), due("1071"),
          harbour - credit + balance("1071"), "1068", balance("1068"), due("1068"), "1049",
          date.fromisoformat(bank["tx2"]["date"]).day, "tx2", elm, "1060", balance("1060"),
          *late("1063"), *late("1066"))

    unbilled = [j for j in jobs.values() if j["jobStatus"] == "requires_invoicing"]
    missing, = [j["jobNumber"] for j in jobs.values() if j["total"] is None]
    terms = capture(r"Terms: (\d+) days", source("company.md"))
    check(4, terms, *(v for j in unbilled for v in (j["jobNumber"], j["total"])),
          sum(j["total"] for j in unbilled), missing)
    monday = today - timedelta(days=today.weekday() + 7)
    sunday = monday + timedelta(days=6)
    week = {}
    duplicates = []
    totals = Counter()
    for job in jobs.values():
        if job["completedAt"] and monday <= local(job["completedAt"]).date() <= sunday:
            n = job["jobNumber"]
            if n in week:
                assert dict(job, id=week[n]["id"]) == week[n]
                duplicates.append(n)
            else:
                week[n] = job
                if job["total"] is not None:
                    totals[job["tech"]] += job["total"]
    callbacks = [(n, j["callback_of"]) for n, j in week.items() if j["callback_of"]]
    check(5, monday.day, sunday.day, sum(totals.values()), *(totals[t] for t in ("Marcus", "Leo", "Sam", "Tess")),
          *duplicates, missing, *(n for pair in callbacks for n in pair))
    fee = rows("price-list.csv")[0]["Price (CAD)"]
    assert fee == capture(r"Service call is \$(\d+)", source("company.md"))
    assert local(mail["m1"]["date"]).date() + timedelta(days=1) == today
    check(6, "m1", fee)

    stale, = [d for d in deals.values() if d["properties"]["dealstage"] == "contractsent"
              and local(d["properties"]["closedate"]).date() < today]
    props = stale["properties"]
    check(7, stale["id"], props["amount"], (today - local(props["hs_lastmodifieddate"]).date()).days,
          (today - local(props["closedate"]).date()).days, start("e15").day, "e15", start("e10").day,
          date.fromisoformat(events["e10"]["certainty"].split()[3]).day, "e10")

    a, b = [b for b in bills.values() if b["VendorRef"]["name"] == "Ontario Supply" and b["Balance"]]
    assert dict(a, Id=b["Id"]) == b and a["Balance"] == -events["e10"]["amount"]
    assert bank["s121"]["amount"] == bank["s128"]["amount"]
    assert "1038" in bank["tx1"]["name"] and balance("1038") == 0
    payable = sum(bill["Balance"] for bill in bills.values())
    check(8, a["Id"], b["Id"], a["DocNumber"], a["Balance"], payable, payable - b["Balance"],
          capture(r"supp(\d)y", mail["m2"]["sender"]),
          "m2", "m15", "m5", "1038", "tx1", "tx4", f'{-bank["tx4"]["amount"]:.2f}', "tx2", "tx3",
          outstanding - elm - credit, overdue - elm - credit, bank["s128"]["amount"], "s121", "s128",
          "s122", bank["s122"]["amount"] * 12, "s123", bank["s123"]["amount"] * 12,
          "s125", "s126", start("e14").day, capture(r"at \$([\d,]+)", body("m29")), "m29")

    notes = source("meeting.md")
    kestrel, = [i for i in invoices.values() if i["CustomerRef"]["name"] == "Kestrel Builders" and i["Balance"]]
    assert int(capture(r"re the (\d+)", notes)) == kestrel["Balance"]
    check(9, "e16", capture(r"off Dec (\d+)", notes), capture(r"Jan (\d+)", notes), kestrel["Id"],
          capture(r"(\d+) units of the Trane", notes), capture(r"(\d+) day terms", notes),
          capture(r"quoted (\d+)k", notes))

    need, ledger, nora, fast = [number_list(line) for line in source("quotes.md").splitlines() if line.startswith("**")]
    monthly, setup, _, _, tax = map(int, ledger)
    rate, least, most, _ = map(int, nora)
    promo, months, regular, deadline = map(int, fast[:4])
    check(10, 12 * monthly + setup + 4 * tax, rate * least * 12, rate * most * 12,
          promo * months + regular * (12 - months), deadline, need[0])

    contract = source("contract.md")
    schedule = sum(map(int, re.findall(r"\((\d+)\)", contract)))
    words = {"two": 2, "three": 3}
    check(11, capture(r"(\d+) residential", contract), schedule, capture(r"within (\d+) days", contract),
          words[capture(r"further (\w+)-year", contract)], capture(r"least (\d+) days", contract),
          capture(r"with (\d+) days", contract), capture(r"more than (\d+) days", contract),
          words[capture(r"within (\w+) hours", contract)], capture(r"(\d+)%", contract))
    luis = source("resumes/luis-ortega.txt")
    check(12, capture(r"(\d+) drivers", luis), capture(r"January (\d+)", luis),
          capture(r"January (\d+)", source("role.md")))

    ads = rows("ads.csv")
    spend = [Decimal(ad["spend"]) for ad in ads]
    wasted = [cost for ad, cost in zip(ads, spend) if "toronto" in ad["search_term_or_ad"]
              or "duct cleaning" in ad["search_term_or_ad"] or ad["campaign"] == "Winter tune-up"
              or not (ROOT / "site" / ad["landing_page"]).exists()]
    home = source("site/index.html")
    brand = json.loads(source("brand.json"))
    assert brand["phone"] in home
    dial = capture(r"tel:\+1(\d+)", home)
    leads = [int(ad["leads_platform_reports"]) for ad in ads]
    check(13, sum(spend), sum(wasted), wasted[0], wasted[1], capture(r"November (\d+)", home),
          int(wasted[2]), wasted[3], sum(leads), sum(n for ad, n in zip(ads, leads) if ad["campaign"] == "Brand"),
          *brand["phone"].split("-"), dial[:3], dial[3:6], dial[6:], capture(r"call: \$(\d+)", source("site/services.html")),
          fee, *number_list(capture(r"Open (\d+/\d+)", home)), *number_list(capture(r"Friday, (\d+ to \d+)", home)))

    posts = rows("posts.csv")
    dog = max(posts, key=lambda p: int(p["views"]))
    top = max(posts, key=lambda p: int(p["callers_who_mentioned_it"]))
    icing, = [p for p in posts if "ices up" in p["topic"]]
    install, = [j for j in week.values() if "Parkdale" in j["title"]]
    assert dog["callers_who_mentioned_it"] == "0"
    check(14, date.fromisoformat(top["date"]).day, top["saves"], top["callers_who_mentioned_it"],
          install["jobNumber"], date.fromisoformat(icing["date"]).day, dog["views"])
    assert (ROOT / "footage/filter-tip-raw.mp4").stat().st_size
    check(15, brand["reel_length_seconds"]["min"], brand["reel_length_seconds"]["max"])
    print(f"15 questions, {len(key.split())} words, {len(number_list(key))} numeric fields and ID references checked")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O so assertions are checked.")
    reconcile()
    verify_key()
    verify_server()

#!/usr/bin/env python3
"""quote.py prices a draft from the owner's list. It sends nothing.

  quote.py lines PRICE_LIST "words"       search a CSV or XLSX ("" lists all)
  quote.py build REQUEST.json PRICE_LIST  write quote.json, .html and, with Chrome, .pdf beside REQUEST
  quote.py verify quote.json PRICE_LIST   check the saved request against today's list and rules

REQUEST.json (percentages are out of 100, use both tax fields even for "Exempt" at 0):
  {"customer":"Maple Bakery", "tax_name":"HST", "tax_rate":13,
   "lines":[{"row":4,"qty":2.5,"unit":"hour"}, {"item":"Permits","ask":true}],
   "discount_percent":0, "deposit_percent":20, "valid_for_days":14, "notes":"Site visit included."}
Use the row printed by lines (CSV line number or "Sheet name!4"). Use one currency per list,
columns Item, Unit, Price and optionally Minimum and Valid until (YYYY-MM-DD).
Use literal cell values. Mark currency in text or the price heading (default $).
Optional rules.json beside PRICE_LIST (defaults to no discount, logo is a local PNG or JPEG):
  {"max_discount_percent":5, "business":"Maple Repairs", "color":"#146459", "logo":"mark.png"}
Round each line after its minimum, then discount, tax on the discounted sum and deposit on
the total, each to cents, halves up. Validity ends at the earliest included price expiry.
"""
import base64, csv, difflib, json, os, posixpath, re, shutil, subprocess, sys, tempfile, zipfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from decimal import Decimal, DecimalException, ROUND_HALF_UP
from html import escape
from pathlib import Path


# QUOTE_DATE is only for practice companies, which have a pretend date.
TODAY = os.environ.get("QUOTE_DATE") or date.today().isoformat()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def workbook(path):
    """Read only stored values. Keep physical addresses even across empty cells and rows."""
    with zipfile.ZipFile(path) as book:
        def xml(name):
            return ET.fromstring(book.read("xl/" + name))

        def rich(node):
            return "".join(t.text or "" for t in node.iterfind(".//{*}t"))

        strings = [rich(s) for s in xml("sharedStrings.xml")] if "xl/sharedStrings.xml" in book.namelist() else []
        targets = {r.get("Id"): r.get("Target") for r in xml("_rels/workbook.xml.rels")}
        root = xml("workbook.xml")
        props = root.find("{*}workbookPr")
        epoch = date(1904, 1, 1) if props is not None and props.get("date1904") in ("1", "true") else date(1899, 12, 30)
        for sheet in root.findall(".//{*}sheet"):
            ref = next(v for k, v in sheet.items() if k.endswith("}id"))
            target = posixpath.normpath("/xl/" + targets[ref]).lstrip("/")
            page = ET.fromstring(book.read(target))
            for row in page.findall(".//{*}row"):
                cells = {}
                for c in row.findall("{*}c"):
                    kind, value = c.get("t"), c.findtext("{*}v", "")
                    if c.find("{*}f") is not None or kind in ("e", "b"):
                        value = "#Formula or error"
                    elif kind == "s":
                        value = strings[int(value)]
                    elif kind == "inlineStr":
                        value = rich(c)
                    cells[c.get("r").rstrip("0123456789")] = value.strip()
                yield sheet.get("name") + "!", row.get("r"), cells, epoch


def rows(path):
    if path.suffix.lower() == ".xlsx":
        yield from workbook(path)
        return
    require(path.suffix.lower() == ".csv", "Use a .csv or .xlsx price list.")
    with path.open(encoding="utf-8-sig", newline="") as f:
        sample = f.read(8192)
        f.seek(0)
        sep = max(",;\t", key=lambda s: sum(line.count(s) >= 2 for line in sample.splitlines()))
        reader = csv.reader(f, delimiter=sep, skipinitialspace=True, strict=True)
        start = 1
        for row in reader:
            yield "", str(start), dict(enumerate(x.strip() for x in row)), None
            start = reader.line_num + 1


HEADERS = {
    "item": ("item|item name|name|item description|description|service|product|product name|work|task|service description|"
             "product service|item service|service item|product description|service name|product item|description of work"),
    "unit": "unit|units|uom|u m|unit of measure|measure|per|priced per|sold by|billing unit|billing basis|basis|u o m|sold per",
    "price": ("price|rate|unit price|list price|unit cost|cost|unit rate|sell price|selling price|price per unit|"
              "retail price|price unit|price each|price ea|sales price|base price|rate per unit|per unit"),
    "minimum": ("minimum|min|minimum charge|min charge|minimum fee|min fee|minimum price|minimum cost|"
                "min price|minimum bill|minimum amount|min cost|min bill"),
    "expiry": ("valid until|valid thru|valid through|valid to|expires|expiry|expiry date|expiration|expiration date|"
               "expires on|good until|valid until date|end date|price expires|price valid until")
}


def key(s):
    return " ".join(re.findall(r"[^\W_]+", s.casefold().replace("²", "2")))


def expiry(value, epoch):
    if not value:
        return ""
    if epoch and re.fullmatch(r"\d{1,6}(?:\.0+)?", value):
        return (epoch + timedelta(days=int(Decimal(value)))).isoformat()
    parts = re.fullmatch(r"(\d{1,2})/(\d{1,2})/\d{4}", value)
    require(not parts or parts[1] == parts[2] or max(int(parts[1]), int(parts[2])) > 12,
            f"{value} could be two different days. Ask the owner for the expiry as YYYY-MM-DD.")
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%d-%b-%Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError("Ask the owner for the expiry as YYYY-MM-DD.")


def currency(text):
    codes = re.findall(r"CAD|USD|EUR|GBP|CA\$|US\$|[$£€]", text.upper())
    return {"CA$": "CAD", "US$": "USD", "€": "EUR", "£": "GBP"}.get(codes[0], codes[0]) if codes else ""


def money(value):
    prefix = r"(?i)(?:CAD\s*\$?|USD\s*\$?|GBP\s*£?|EUR\s*€?|CA\$|US\$|[$£€])?\s*"
    match = re.fullmatch(prefix + r"((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)", value)
    require(match, f"Ask the owner for a single clear price or minimum in place of {value!r}.")
    return match[1].replace(",", "")


def prices(path):
    result, sheet, columns = {}, None, {}
    currencies = set()
    aliases = {label: k for k, names in HEADERS.items() for label in names.split("|")}
    for prefix, number, cells, epoch in rows(path):
        if sheet != prefix:
            sheet, columns = prefix, {}
        names, unclear = {}, []
        for col, text in cells.items():
            label = re.sub(r"\b(cad|usd|eur|gbp)\b", "", key(text)).strip()
            label = re.sub(r" (yyyy mm dd|mm dd yyyy|before tax|pre tax)$", "", label)
            if label in aliases:
                names.setdefault(aliases[label], []).append(col)
            elif re.search(r"\b(min|minimum|expir\w*|valid|until)\b", label):
                unclear.append(text)
        if {"item", "price", "unit"} <= names.keys():
            require(not unclear, f"Ask the owner to clarify {unclear} at {prefix}{number}. Use Minimum or Valid until.")
            require(all(len(v) == 1 for v in names.values()), f"Ask the owner to clarify duplicate headings at {prefix}{number}.")
            columns, width = {k: v[0] for k, v in names.items()}, len(cells)
            currencies.add(currency(cells[columns["price"]]))
            continue
        if not columns:
            continue
        item, unit, price, minimum, until = (cells.get(columns.get(k), "") for k in HEADERS)
        if not item:
            continue
        row = prefix + number
        require(row not in result, f"Ask the owner to fix duplicate row {row}.")
        try:
            require(epoch or len(cells) <= width, "Ask the owner to quote CSV cells containing commas.")
            require(unit and "#Formula or error" not in (item, unit), "Ask the owner for a plain item and unit.")
            result[row] = dict(item=item, unit=unit, price=money(price), minimum=money(minimum or "0"),
                               expiry=expiry(until, epoch))
            currencies.update((currency(price), currency(minimum)))
        except ValueError as error:
            result[row] = f"{item}: {error}"
    require(result, "Ask the owner for a list with Item, Unit and Price headings.")
    currencies.discard("")
    if currencies & {"USD", "CAD"}:
        currencies.discard("$")
    require(len(currencies) <= 1, "Ask the owner for a list in one currency.")
    return result, {"GBP": "£", "EUR": "€", "CAD": "CA$", "USD": "US$"}.get(next(iter(currencies), ""), "$")


def search(table, symbol, words):
    for row, entry in table.items():
        if isinstance(entry, str):
            print(f"Skipped row {row}: {entry}", file=sys.stderr)
            continue
        fields = [entry[k] for k in ("item", "unit", "price", "expiry", "minimum")]
        fields[2] = symbol + fields[2]
        tokens = key(" ".join(fields[:2])).split()
        missing = set(key(words).split()) - set(tokens)
        if all(difflib.get_close_matches(word, tokens, cutoff=0.68) for word in missing):
            print("maybe" if missing else "match", row, *fields, sep="\t")


def unit(s):
    name = " ".join(s.casefold().replace("²", "2").replace("sq.", "sq").split())
    for group in ("ea|each|unit|units", "hour|hours|hr|hrs", "sq ft|sqft|ft2|square feet|square foot"):
        if name in group.split("|"):
            return group.split("|")[0]
    return name


def number(value, label, percent=True):
    require(re.fullmatch(r"\d+(?:\.\d+)?", str(value)), f"Ask the owner for {label} as a non-negative number.")
    n = Decimal(value)
    if percent:
        require(n <= 100, f"Ask the owner for {label} between 0 and 100.")
    else:
        require(n > 0, f"Ask the owner for a positive {label}.")
    return n


def cents(amount):
    return amount.quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


def calculate(request, table, rules, issued):
    allowed = "customer lines discount_percent deposit_percent tax_name tax_rate valid_for_days notes".split()
    require(isinstance(request, dict) and not request.keys() - set(allowed), "Check the request fields against the example in quote.py.")
    require(all(isinstance(request.get(k, ""), str) for k in ("customer", "notes")), "Use plain text for customer and notes.")
    require(isinstance(request.get("tax_name"), str) and request["tax_name"].strip() and "tax_rate" in request,
            "Ask the owner for the tax name and rate, even if exempt at 0%.")
    tax_rate = number(request["tax_rate"], "the tax rate")
    discount = number(request.get("discount_percent", 0), "the discount percent")
    cap = number(rules.get("max_discount_percent", 0), "the discount limit in rules.json")
    require(discount <= cap, f"Ask the owner for a discount within the {cap}% limit.")
    deposit = number(request.get("deposit_percent", 0), "the deposit percent")
    days = request.get("valid_for_days", 14)
    require(type(days) is int and days > 0, "Ask the owner how many whole days the quote is valid.")
    until = (date.fromisoformat(issued) + timedelta(days=days)).isoformat()
    require(isinstance(request.get("lines"), list) and request["lines"], "Ask the owner which lines to quote.")
    lines, subtotal = [], Decimal("0.00")
    for line in request["lines"]:
        require(isinstance(line, dict), "Check each line against the example in quote.py.")
        if line.get("ask") is True:
            require(set(line) == {"ask", "item"} and isinstance(line["item"], str) and line["item"].strip(),
                    "For an unpriced line give only item and ask: true.")
            lines.append(dict(row=None, item=line["item"], status="to be confirmed"))
            continue
        require(line.get("ask", False) is False and line.keys() - {"ask"} == {"row", "qty", "unit"},
                "Give only row, qty and unit. Prices come from the list.")
        row = str(line["row"])
        entry = table.get(row)
        require(entry, f"Unknown row {row}. Ask the owner which price list row to use.")
        require(isinstance(entry, dict), f"Row {row}: {entry}")
        require(not entry["expiry"] or entry["expiry"] >= max(issued, TODAY),
                f"Row {row} expired on {entry['expiry']}. Ask the owner for a current price.")
        require(isinstance(line["unit"], str) and unit(entry["unit"]) and unit(line["unit"]) == unit(entry["unit"]),
                f"Row {row} is priced per {entry['unit']}. Ask the owner for the quantity in that unit.")
        qty = number(line["qty"], f"quantity on row {row}", percent=False)
        total = cents(max(Decimal(entry["price"]) * qty, Decimal(entry["minimum"])))
        subtotal += total
        until = min(until, entry["expiry"] or until)
        lines.append(dict(entry, row=row, qty=str(qty), total=str(total)))
    reduction = cents(subtotal * discount / 100)
    tax = cents((subtotal - reduction) * tax_rate / 100)
    total = subtotal - reduction + tax
    amounts = dict(subtotal=str(subtotal), discount=str(reduction), tax=str(tax), total=str(total),
                   deposit=str(cents(total * deposit / 100))) if any(x["row"] for x in lines) else {}
    return dict(request=request, issued=issued, valid_until=until, lines=lines, **amounts)


def differences(saved, expected, label="quote"):
    if isinstance(saved, list) and isinstance(expected, list):
        saved, expected = dict(enumerate(saved, 1)), dict(enumerate(expected, 1))
    if isinstance(saved, dict) and isinstance(expected, dict):
        for field in sorted(saved.keys() | expected.keys()):
            path = f"{label}.{field}"
            if field not in saved or field not in expected:
                yield f"{path} is missing" if field in expected else f"{path} is unexpected"
            else:
                yield from differences(saved[field], expected[field], path)
    elif type(saved) != type(expected) or saved != expected:
        yield f"{label}: found {saved!r}, expected {expected!r}"


def page(q, rules, folder):
    request = q["request"]
    color = rules.get("color", "#156559")
    require(re.fullmatch("#[0-9a-fA-F]{6}", color), "Use a colour like #156559 in rules.json.")
    logo = ""
    if rules.get("logo"):
        image = folder / rules["logo"]
        kind = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg"}.get(image.suffix.lower())
        require(kind, "Use a PNG or JPEG logo.")
        logo = f'<img alt="" src="data:image/{kind};base64,{base64.b64encode(image.read_bytes()).decode()}">'

    def amount(value):
        n = Decimal(value)
        return q["currency"] + (f"{n:,.2f}" if n == cents(n) else f"{n:,f}")

    body, summary, pending = "", "", False
    for line in q["lines"]:
        title = escape(line["item"])
        if line["row"] is None:
            body += f'<tr><td>{title}</td><td colspan="4"><i>to be confirmed</i></td></tr>'
            pending = True
            continue
        if Decimal(line["minimum"]) > Decimal(line["price"]) * Decimal(line["qty"]):
            title += "<small>Minimum charge applied</small>"
        body += f"""<tr><td>{title}</td><td>{line['qty']}</td><td>{escape(line['unit'])}</td>
<td>{amount(line['price'])}</td><td>{amount(line['total'])}</td></tr>"""
    if "total" in q:
        labels = {"subtotal": "Subtotal", "discount": f"Discount ({request.get('discount_percent', 0)}%)",
                  "tax": f"{escape(request['tax_name'])} ({request['tax_rate']}%)",
                  "total": "Priced items total" if pending else "Total", "deposit": f"Deposit ({request.get('deposit_percent', 0)}%)"}
        for field, label in labels.items():
            if field in ("discount", "deposit") and not Decimal(q[field]):
                continue
            sign = "−" if field == "discount" else ""
            summary += f'<tr class="{field}"><td>{label}</td><td>{sign}{amount(q[field])}</td></tr>'
    note = "Items to be confirmed are excluded from all amounts." if pending else ""
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Quote</title>
<style>
@page {{margin:15mm}}
body {{margin:0 auto;max-width:180mm;padding:14mm;color:#192c38;font:15px/1.45 Arial,sans-serif;overflow-wrap:anywhere}}
header,section {{display:flex;align-items:center;justify-content:space-between;gap:2em}}
header {{border-top:5px solid {color};padding:20px 0;font-size:21px;font-weight:bold}}
img {{max-height:48px;max-width:120px;vertical-align:middle;margin-right:12px}}
h1 {{margin:0;font-size:32px;letter-spacing:-1px;color:{color}}}
section {{margin:16px 0 32px}} section div:last-child {{text-align:right;font-size:14px}}
small {{display:block}} small,th {{color:#546674;font-size:12px;font-weight:normal}}
table {{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
tr {{break-inside:avoid}} td,th {{padding:11px 6px;border-bottom:1px solid #d9e2e5;text-align:right}}
th {{text-transform:uppercase;letter-spacing:1px;border-bottom:2px solid {color}}}
td:first-child,th:first-child {{text-align:left;padding-left:0}} td:last-child {{font-weight:bold}}
td:nth-last-child(-n+2):not(:first-child) {{white-space:nowrap}}
.summary {{width:52%;margin:20px 0 24px auto}} .summary td {{padding:6px 0}}
.total {{font-weight:bold;font-size:19px;color:{color};border-top:2px solid}}
footer {{border-top:1px solid #bacbd0;padding-top:16px;white-space:pre-line;font-size:14px}}
@media print {{body {{padding:0}}}}
</style><body><main>
<header><div>{logo}{escape(rules.get('business',''))}</div><h1>Quote</h1></header>
<section><div><small>Prepared for</small><strong>{escape(request.get('customer',''))}</strong></div>
<div>Issued {q['issued']}<br>Valid through {q['valid_until']}</div></section>
<table><thead><tr><th>Item</th><th>Qty</th><th>Unit</th><th>Rate</th><th>Amount</th></tr></thead><tbody>{body}</tbody></table>
<table class="summary">{summary}</table>
<footer><b>{note}</b>
{escape(request.get('notes',''))}</footer></main>
<script>
onbeforeprint = () => {{
  const sheet = document.querySelector('main');
  sheet.style.zoom = Math.min(1, 925 / sheet.offsetHeight);
}};
onafterprint = () => document.querySelector('main').style.zoom = 1;
</script></body></html>"""


def write(q, rules, folder, out):
    data, html, pdf = (out / ("quote." + ext) for ext in ("json", "html", "pdf"))
    for path in (data, html, pdf):
        require(not path.exists(), f"{path} already exists. Use a fresh folder for this request.")
    document = page(q, rules, folder)
    data.write_text(json.dumps(q, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    html.write_text(document, encoding="utf-8")
    print("Made", data, "and", html)
    chrome = shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")
    if not chrome:
        print("To make a PDF, print quote.html from a browser.")
        return
    with tempfile.TemporaryDirectory() as profile:
        result = subprocess.run([chrome, "--headless", "--disable-background-networking", "--no-pdf-header-footer",
                                 "--user-data-dir=" + profile, "--print-to-pdf=" + str(pdf.resolve()), html.resolve().as_uri()],
                                capture_output=True, timeout=45)
        require(not result.returncode and pdf.is_file(), "Chrome could not print the PDF. Print quote.html from a browser.")
    print("Made", pdf)


def read(path):
    def unique(pairs):
        fields = dict(pairs)
        require(len(fields) == len(pairs), f"Remove duplicate fields from {path}.")
        return fields

    return json.loads(path.read_text(encoding="utf-8-sig"), parse_float=str, object_pairs_hook=unique)


def main(command, first, second):
    if command == "lines":
        print("Match\tRow\tItem\tUnit\tPrice\tExpiry\tMinimum")
        return search(*prices(Path(first)), second)
    source, path = Path(first), Path(second)
    table, symbol = prices(path)
    settings = path.with_name("rules.json")
    rules = read(settings) if settings.exists() else {}
    saved = read(source)
    today = date.fromisoformat(TODAY).isoformat()
    request, issued = (saved["request"], saved["issued"]) if command == "verify" else (saved, today)
    require(isinstance(issued, str) and date.fromisoformat(issued).isoformat() == issued, "Check the issue date.")
    q = calculate(request, table, rules, issued)
    q["currency"] = symbol
    if command == "build":
        return write(q, rules, path.parent, source.parent)
    errors = list(differences(saved, q))
    if q["valid_until"] < today or issued > today:
        errors.append("This quote is outside its valid dates. Ask the owner for a new quote.")
    require(not errors, "\n".join(errors))
    print("OK")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("lines", "build", "verify"):
        sys.exit(__doc__)
    try:
        main(*sys.argv[1:])
    except (ValueError, OSError, csv.Error, zipfile.BadZipFile, ET.ParseError) as error:
        sys.exit(str(error))
    except (KeyError, TypeError, AttributeError, IndexError, OverflowError, DecimalException, StopIteration):
        sys.exit("Check the file format, numbers and required fields against the example in quote.py.")
    except subprocess.TimeoutExpired:
        sys.exit("Chrome took too long. Print quote.html from a browser.")

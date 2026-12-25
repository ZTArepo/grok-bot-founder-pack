#!/usr/bin/env python3
"""quote.py prices a draft from the owner's list. It sends nothing.

  quote.py lines PRICE_LIST "words"       search a CSV or XLSX ("" lists all)
  quote.py build REQUEST.json PRICE_LIST  write quote.json, .html and, with Chrome, .pdf beside REQUEST
  quote.py verify quote.json PRICE_LIST   check the saved request against today's list and rules

REQUEST.json (percentages out of 100, tax_name and tax_rate still work for one tax):
  {"customer":"Maple Bakery", "taxes":[{"name":"GST","rate":5},{"name":"PST","rate":7}],
   "lines":[{"row":4,"qty":2.5,"unit":"hour","taxes":["GST"]}, {"item":"Permits","ask":true}],
   "discount_percent":0, "deposit_percent":20, "valid_for_days":14, "notes":"Site visit included."}
Use CSV row numbers or "Sheet name!4", one currency, literal Item, Unit and Price.
Optional: Minimum, Valid from/until (YYYY-MM-DD), Taxable and Notes. QUOTE_DATE is for practice only.
Line taxes default to all, [] means none. Credits take qty 1. For a percent row use
{"row":5,"of":[1,2]} (request positions) or "of":"all" for all positive charges.
Only for written agreements: {"item":"Plum","qty":15,"unit":"case","price":69,"agreed":"Jo email Nov 3"}.
Instead of deposit_percent use e.g. "schedule":[["Signing",25],["Completion",75]].
Optional rules.json beside PRICE_LIST (defaults to no discount, logo is a local PNG or JPEG):
  {"max_discount_percent":5, "business":"Maple Repairs", "color":"#146459", "logo":"mark.png", "currency":"CA$"}
Currency comes from the list. Set it in rules.json ($, CA$, US$, A$, NZ$, £ or €) only when the list shows none.
Round each line after its minimum, then discount, tax on the discounted sum and deposit on
the total, each to cents, halves up. Validity ends at the earliest included price expiry.
valid_for_days 0 means today only.
"""
import base64, csv, difflib, json, os, posixpath, re, shutil, subprocess, sys, tempfile, unicodedata, zipfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from decimal import Decimal, DecimalException, ROUND_HALF_UP
from html import escape
from pathlib import Path


TODAY = os.environ.get("QUOTE_DATE") or date.today().isoformat()
SIGNS = "".join(c for c in map(chr, range(0x20, 0xFFFF)) if unicodedata.category(c) == "Sc")  # every currency sign there is
BESIDE = set("per each ea hr hrs hour hours min day days week month year yr unit units item person job visit "
             "h pc pcs pair set roll sheet bag sq ft sf yd m km mi l g lb lbs kg gal ton box case pack".split())  # harmless words a sheet may show beside a price
SYMBOLS = {"CAD": "CA$", "USD": "US$", "AUD": "A$", "NZD": "NZ$", "GBP": "£", "EUR": "€", "$": "$"}  # what quotes can be made in
CODES = ("CAD|USD|AUD|NZD|GBP|EUR|CHF|JPY|CNY|MXN|BRL|ZAR|SEK|NOK|DKK|PLN|CZK|HUF|ILS|AED|SAR|QAR|SGD|HKD|KRW|THB|IDR|MYR|TWD|"
         "NGN|KES|GHS|EGP|CLP|UAH|VND|PKR|JMD|TTD")  # the rest are here to be noticed, not used
MARK = rf"(?<![^\W\d_])[A-Z]{{1,3}}[{SIGNS}]|[{SIGNS}]|(?<![^\W\d_])(?:{CODES})(?![^\W\d_])"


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

        formats, xfs = {}, []
        if "xl/styles.xml" in book.namelist():
            styles = xml("styles.xml")
            formats = {f.get("numFmtId"): f.get("formatCode") for f in styles.findall("{*}numFmts/{*}numFmt")}
            xfs = styles.findall("{*}cellXfs/{*}xf")

        def percent(value):
            return format(Decimal(value) * 100, "f") + "%"

        def shown(cell, value):
            """The number as the owner sees it: 0.05 formatted as a percentage is 5%, 100 formatted in pounds is £100."""
            if not xfs and "s" not in cell.attrib:
                return value
            message = f"Cannot read the number format at {cell.get('r')}. Ask the owner to check the spreadsheet."
            style = cell.get("s", "0")
            require(style.isdecimal() and int(style) < len(xfs), message)
            fmt = xfs[int(style)].get("numFmtId", "")
            require(fmt.isdecimal(), message)
            if fmt not in formats:
                require(int(fmt) < 82, message)  # Built-in Excel formats, including regional dates.
                # The built-in currency styles show whoever opens the file their own sign, so the file doesn't say which it is.
                return percent(value) if int(fmt) in (9, 10) else ("¤" if int(fmt) in (5, 6, 7, 8, 42, 44) else "") + value
            code = formats[fmt]
            require(code, message)
            # Read it as Excel does: "words", \\x and [$£-809] are shown, [Red], _x and *x are not, the rest places digits.
            text, digits, words = "", "", []
            for quoted, escaped, sign, other in re.findall(r'"([^"]*)"|\\(.)|\[\$([^]-]*)[^]]*\]|\[[^]]*\]|_.|\*.|(.)', code):
                text += quoted + escaped + sign or (other if other and other in SIGNS else " ")
                digits += other
                if sign.strip() and not re.search(MARK, sign.upper()):
                    words.append(sign)  # a currency by its place, whatever it's called
            sections = digits.split(";")[:2]
            require('"' not in digits and all(("%" in x) == ("%" in sections[0]) for x in sections if x), message)
            if "%" in sections[0]:
                return percent(value)
            # Silence is only for a bare number. A currency goes with it, and a word we don't know makes the price unclear.
            marks = set(re.findall(MARK, text.upper()))
            marks -= {"$"} if marks & {"CAD", "USD", "AUD", "NZD"} else set()  # "$100.00 CAD" is one currency
            words += [w for w in re.findall(r"[^\W\d_]+", re.sub(MARK, " ", text.upper())) if w.lower() not in BESIDE]
            return " ".join(["".join(sorted(marks)) + value] + words)

        strings = [rich(s) for s in xml("sharedStrings.xml")] if "xl/sharedStrings.xml" in book.namelist() else []
        targets = {r.get("Id"): r.get("Target") for r in xml("_rels/workbook.xml.rels")}
        root = xml("workbook.xml")
        props = root.find("{*}workbookPr")
        epoch = date(1904, 1, 1) if props is not None and props.get("date1904") in ("1", "true") else date(1899, 12, 30)
        for sheet in root.findall(".//{*}sheet"):
            ref = next(v for k, v in sheet.items() if k.endswith("}id"))
            target = posixpath.normpath(posixpath.join("/xl", targets[ref])).lstrip("/")
            page = ET.fromstring(book.read(target))
            ranges = []
            for merge in page.findall("{*}mergeCells/{*}mergeCell"):
                match = re.fullmatch(r"([A-Z]+)(\d+):([A-Z]+)(\d+)", merge.get("ref", ""))
                require(match, "Ask the owner to unmerge the spreadsheet cells.")
                left, top, right, bottom = match.groups()
                # Sort columns by length first so Z precedes AA. Do not expand whole ranges.
                ranges.append((int(top), int(bottom), (len(left), left), (len(right), right)))
            for row in page.findall(".//{*}row"):
                index = row.get("r")
                merged = [(left, right) for top, bottom, left, right in ranges if top <= int(index) <= bottom]
                cells, has_formula = {}, False
                for c in row.findall("{*}c"):
                    kind, value = c.get("t"), c.findtext("{*}v", "")
                    formula = c.find("{*}f") is not None
                    has_formula |= formula
                    if formula or kind in ("e", "b"):
                        value = "#Formula or error"
                    elif kind == "s":
                        value = strings[int(value)]
                    elif kind == "inlineStr":
                        value = rich(c)
                    elif kind in (None, "n") and value:
                        value = shown(c, value)
                    cells[c.get("r").rstrip("0123456789")] = value.strip()
                yield sheet.get("name") + "!", index, cells, epoch, merged, has_formula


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
            yield "", str(start), dict(enumerate(x.strip() for x in row)), None, [], False
            start = reader.line_num + 1


TAX_COLUMNS = ("gst", "pst", "hst", "qst")
HEADERS = {
    "item": ("item|label|item name|name|item description|description|service|product|product name|work|task|service description|"
             "product service|item service|service item|product description|service name|product item|description of work"),
    "unit": "unit|units|uom|u m|unit of measure|measure|per|priced per|sold by|billing unit|billing basis|basis|u o m|sold per",
    "price": ("usd|cad|eur|gbp|price|rate|unit price|list price|unit cost|cost|unit rate|sell price|selling price|price per unit|"
              "per pack|retail price|price unit|price each|price ea|sales price|base price|rate per unit|per unit"),
    "minimum": ("minimum|min|minimum charge|min charge|minimum fee|min fee|minimum price|minimum cost|"
                "min price|minimum bill|minimum amount|min cost|min bill"),
    "start": "valid from|from|effective|effective date|effective from|start date|valid from date",
    "notes": "note|notes|desk note|rule|terms",
    "taxable": "taxable|tax status",
    "currency": "currency|curr|ccy|currency code",
    "expiry": ("through|through inclusive|until|valid until|valid thru|valid through|valid to|expires|expiry|expiry date|expiration|expiration date|"
               "expires on|good until|valid until date|end date|price expires|price valid until")
}


def key(s):
    return " ".join(re.findall(r"[^\W_]+", s.casefold().replace("²", "2")))


def list_date(value, epoch):
    if not value:
        return ""
    if epoch and re.fullmatch(r"\d{1,6}(?:\.0+)?", value):
        return (epoch + timedelta(days=int(Decimal(value)))).isoformat()
    parts = re.fullmatch(r"(\d{1,2})/(\d{1,2})/\d{4}", value)
    require(not parts or parts[1] == parts[2] or max(int(parts[1]), int(parts[2])) > 12,
            f"{value} could be two different days. Ask the owner for the date as YYYY-MM-DD.")
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%d-%b-%Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError("Ask the owner for the date as YYYY-MM-DD.")


def currency(text):
    """The one currency a text shows: a code, a plain $, ¤ if the file leaves it to the viewer, or nothing. Stops at any other."""
    names = {"CA$": "CAD", "CAD$": "CAD", "US$": "USD", "USD$": "USD", "A$": "AUD", "AU$": "AUD", "AUD$": "AUD", "NZ$": "NZD", "NZD$": "NZD",
             "£": "GBP", "GBP£": "GBP", "€": "EUR", "EUR€": "EUR"}
    marks = {names.get(m, m) for m in re.findall(MARK, text.upper())}
    return one(marks)


def one(marks):
    marks = marks - {""} - ({"$"} if marks & {"CAD", "USD", "AUD", "NZD"} else set())
    require(len(marks) < 2, "Ask the owner for a list in one currency.")
    mark = "".join(marks)
    require(mark in SYMBOLS or mark in ("", "¤"), f"Quotes work in CAD, USD, AUD, NZD, GBP and EUR. The list shows {mark}.")
    return mark


def money(value, signed=False):
    prefix = r"(?:(?:CAD|USD|AUD|NZD)\s*\$?|GBP\s*£?|EUR\s*€?|(?:CA|US|AU|A|NZ)\$|[$£€¤])?\s*"
    match = re.fullmatch(r"-?" + prefix + r"-?((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)", value, re.I)
    require(match and ("-" not in value or signed and value.count("-") == 1),
            f"Ask the owner for a single clear price or minimum in place of {value!r}.")
    return ("-" if "-" in value else "") + match[1].replace(",", "")


def prices(path):
    result, named, shown, sheet = {}, set(), set(), None
    aliases = {label: k for k, names in HEADERS.items() for label in names.split("|")}
    for prefix, index, cells, epoch, merged, has_formula in rows(path):
        if sheet != prefix:
            sheet, columns = prefix, {}
        names, unclear = {}, []
        for col, text in cells.items():
            label = re.sub(r"\b(cad|usd|eur|gbp)\b", "", key(text)).strip() or key(text)
            label = re.sub(r" (yyyy mm dd|mm dd yyyy|before tax|pre tax)$", "", label)
            if label in aliases or label in TAX_COLUMNS:
                names.setdefault(aliases.get(label, label), []).append(col)
            elif re.search(r"\b(min|minimum|expir\w*|valid|until)\b", label):
                unclear.append(text)
        headings = {"item", "price", "unit"} & names.keys()
        if has_formula and len(headings) >= 2:
            raise ValueError(f"Use plain text instead of a formula in the heading row at {prefix}{index}.")
        if len(headings) == 3:
            require(not unclear, f"Ask the owner to clarify {unclear} at {prefix}{index}. Use Minimum, Valid from or Valid until.")
            require(all(len(v) == 1 for v in names.values()), f"Ask the owner to clarify duplicate headings at {prefix}{index}.")
            columns, width = {k: v[0] for k, v in names.items()}, len(cells)
            named.add(currency(cells[columns["price"]]))
            continue
        filled = [text for text in cells.values() if text]
        if not columns or len(filled) == 1:
            named.add(currency(" ".join(filled)))  # a title or a note, such as "All prices in CAD"
        entry = {k: cells.get(col, "") for k, col in columns.items()}
        if not entry.get("item"):
            continue
        row = prefix + index
        require(row not in result, f"Ask the owner to fix duplicate row {row}.")
        result[row] = entry
        price, minimum = entry["price"], entry.get("minimum", "")
        try:
            require(epoch or len(cells) <= width, "Ask the owner to quote CSV cells containing commas.")
            for field in ("price", "minimum", "unit", "start", "expiry", "taxable", "currency", *TAX_COLUMNS):
                col = columns.get(field)
                if col and any(left <= (len(col), col) <= right for left, right in merged):
                    raise ValueError(f"Ask the owner to unmerge cell {col}{index} and enter a value for each row.")
            entry["start"] = list_date(entry.get("start"), epoch)
            entry["expiry"] = list_date(entry.get("expiry"), epoch)
            require((entry["unit"] or price.endswith("%")) and "#Formula or error" not in (entry["item"], entry["unit"]),
                    "Ask the owner for a plain item and unit.")
            if price.endswith("%") or re.search(r"%|\bpercent(?:age)?\b", entry["unit"], re.I):
                entry["price"] = str(number(price.removesuffix("%").strip(), "the fee percent")) + "%"
            else:
                entry["price"] = money(price, signed=True)
            entry["minimum"] = money(minimum or "0")
            shown.update((currency(price), currency(minimum)))
            if said := entry.get("currency"):
                named.add(currency(said))
                require(currency(said) and not re.search(r"[^\W\d_]", re.sub(MARK, "", said.upper())),
                        f"Quotes work in CAD, USD, AUD, NZD, GBP and EUR. The list says {said}.")
        except ValueError as error:
            entry["error"] = str(error)
    require(result, "Ask the owner for a list with Item, Unit and Price headings.")
    mark = one(named | shown - ({"¤"} if named - {""} else set()))  # a named currency settles cells that leave it open
    return result, SYMBOLS.get(mark, "")


def status(entry, issued=TODAY):
    if "error" in entry:
        return entry["error"]
    if entry["start"] > issued:
        return "not valid until " + entry["start"]
    return "expired on " + entry["expiry"] if "" < entry["expiry"] < max(issued, TODAY) else ""


def search(table, symbol, words):
    print("Match\tRow\tItem\tUnit\tPrice\tFrom\tUntil\tMinimum\tNotes\tStatus")
    for row, entry in table.items():
        tokens = key(entry["item"] + " " + entry["unit"]).split()
        missing = set(key(words).split()) - set(tokens)
        if all(difflib.get_close_matches(word, tokens, cutoff=0.68) for word in missing):
            price = entry["price"]
            if "error" not in entry and not price.endswith("%"):
                price = "-" + symbol + price[1:] if price.startswith("-") else symbol + price
            print("maybe" if missing else "match", row, entry["item"], entry["unit"], price, entry.get("start", ""),
                  entry.get("expiry", ""), entry.get("minimum", ""), entry.get("notes", ""), status(entry) or "current", sep="\t")


def unit(s):
    name = " ".join(s.casefold().replace("²", "2").replace("sq.", "sq").split())
    for group in ("ea|each|unit|units", "hour|hours|hr|hrs", "sq ft|sqft|ft2|square feet|square foot"):
        if name in group.split("|"):
            return group.split("|")[0]
    return name


def number(value, label, percent=True):
    require(re.fullmatch(r"\d+(?:\.\d+)?", str(value)), f"Ask the owner for {label} as a non-negative number.")
    n = Decimal(value)
    require(not percent or n <= 100, f"Ask the owner for {label} between 0 and 100.")
    require(percent or n > 0, f"Ask the owner for a positive {label}.")
    return n


def cents(amount):
    return amount.quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


def tax_rates(request):
    taxes = request.get("taxes", [dict(name=request.get("tax_name"), rate=request.get("tax_rate"))])
    require(isinstance(taxes, list) and not ("taxes" in request and request.keys() & {"tax_name", "tax_rate"}),
            "Ask the owner for one list of taxes or a single tax name and rate.")
    rates = {}
    for tax in taxes:
        require(isinstance(tax, dict) and set(tax) == {"name", "rate"} and isinstance(tax["name"], str)
                and key(tax["name"]) and key(tax["name"]) not in map(key, rates),
                "Ask the owner for a distinct name and rate for each tax, even if exempt at 0%.")
        rates[tax["name"]] = number(tax["rate"], "the tax rate")
    return rates


def line_taxes(line, entry, rates):
    names = line.get("taxes", list(rates))
    require(isinstance(names, list) and all(name in rates for name in names) and len(set(names)) == len(names),
            "Ask the owner which listed taxes apply. Use each name once, or [] for none.")
    flag = key(entry.get("taxable", ""))
    listed = {k: number(entry[k].removesuffix("%"), k) for k in TAX_COLUMNS if entry.get(k)}
    applied = {key(name): rates[name] for name in names}
    for tax, rate in listed.items():
        require(applied.get(tax, 0) == rate,
                f"Ask the owner to check {tax.upper()} on {entry['item']}. It disagrees with the price list.")
    if flag or listed:
        taxable = flag in ("yes", "y", "true", "1", "taxable") if flag else any(listed.values())
        require(taxable or flag in ("", "no", "n", "false", "0", "exempt", "non taxable", "nontaxable"),
                f"Ask the owner whether {entry['item']} is taxable or exempt.")
        require(any(applied.values()) == taxable, f"{entry['item']} is {'taxable' if taxable else 'exempt'}. Ask the owner to check the taxes.")
    return names


def price_line(line, table, issued, rates, credits):
    require(isinstance(line, dict), "Check each line against the example in quote.py.")
    if line.get("ask") is True:
        require(set(line) == {"ask", "item"} and isinstance(line["item"], str) and line["item"].strip(),
                "For an unpriced line give only item and ask: true.")
        return dict(row=None, item=line["item"], status="to be confirmed")
    fields = line.keys() - {"taxes"}
    if "row" in line:
        row = str(line["row"])
        entry = table.get(row)
        require(entry, f"Unknown row {row}. Ask the owner which price list row to use.")
        if problem := status(entry, issued):
            current = [r for r, e in table.items() if key(e["item"]) == key(entry["item"]) and not status(e)]
            hint = "current row " + " or row ".join(current) if current else "a current price"
            message = problem if "error" in entry else f"{problem}. Ask the owner about {hint}."
            raise ValueError(f"Row {row} ({entry['item']}): {message}")
        result = dict(row=row, **{k: entry[k] for k in ("item", "unit", "price", "minimum", "start", "expiry")})
        if entry["price"].endswith("%"):
            require(fields == {"row", "of"}, f"Ask the owner which lines row {row} is a percentage of.")
        else:
            require(line.get("ask", False) is False and fields - {"ask"} == {"row", "qty", "unit"},
                    "Give row, qty and unit. Prices come from the list.")
            require(isinstance(line["unit"], str) and unit(entry["unit"]) and unit(line["unit"]) == unit(entry["unit"]),
                    f"Row {row} is priced per {entry['unit']}. Ask the owner for the quantity in that unit.")
    else:
        require(fields == {"item", "unit", "qty", "price", "agreed"} and isinstance(line["agreed"], str)
                and sum(bool(key(word)) for word in line["agreed"].split()) >= 2,
                "Ask the owner for a specific written source for the agreed price, such as an email with name and date.")
        require(all(isinstance(line[k], str) and line[k].strip() for k in ("item", "unit")),
                "Ask the owner for the agreed item and unit.")
        require(not currency(str(line["price"])), "Give the agreed price as a number in the list currency.")
        entry = result = dict(line, row=None, price=money(str(line["price"])), minimum="0")
    result["taxes"] = line_taxes(line, entry, rates)
    if "of" not in line:
        qty = number(line["qty"], f"quantity for {entry['item']}", percent=False)
        price = Decimal(result["price"])
        if price < 0:
            require(qty == 1 and result["row"] not in credits, "Ask the owner to confirm the credit. Use it only once, with quantity 1.")
            credits.add(result["row"])
        amount = price if price < 0 else max(price * qty, Decimal(result["minimum"]))
        result.update(qty=str(qty), total=str(cents(amount)))
    return result


def payments(schedule, total):
    require(isinstance(schedule, list) and all(isinstance(p, list) and len(p) == 2 and isinstance(p[0], str)
            and p[0].strip() for p in schedule), "Ask the owner for payment names and percentages.")
    parts = [(label, number(rate, "the payment percent")) for label, rate in schedule]
    require(sum(rate for _, rate in parts) == 100, "Ask the owner for a payment schedule adding up to 100%.")
    amounts = [cents(total * rate / 100) for _, rate in parts[:-1]]
    amounts.append(total - sum(amounts))
    require(amounts[-1] >= 0, "Ask the owner for fewer payments to avoid rounding above the total.")
    return [dict(name=label, percent=str(rate), amount=str(a)) for (label, rate), a in zip(parts, amounts)]


def calculate(request, table, rules, issued):
    allowed = "customer lines discount_percent deposit_percent schedule taxes tax_name tax_rate valid_for_days notes".split()
    require(isinstance(request, dict) and not request.keys() - set(allowed), "Check the request fields against the example in quote.py.")
    require(all(isinstance(request.get(k, ""), str) for k in ("customer", "notes")), "Use plain text for customer and notes.")
    rates = tax_rates(request)
    discount = number(request.get("discount_percent", 0), "the discount percent")
    cap = number(rules.get("max_discount_percent", 0), "the discount limit in rules.json")
    require(discount <= cap, f"Ask the owner for a discount within the {cap}% limit.")
    deposit = number(request.get("deposit_percent", 0), "the deposit percent")
    days = request.get("valid_for_days", 14)
    require(type(days) is int and days >= 0, "Ask the owner how many whole days the quote is valid.")
    until = (date.fromisoformat(issued) + timedelta(days=days)).isoformat()
    require(isinstance(request.get("lines"), list) and request["lines"], "Ask the owner which lines to quote.")
    credits = set()
    lines = [price_line(line, table, issued, rates, credits) for line in request["lines"]]
    # Resolve fees only against ordinary charges, regardless of their order in the request.
    charges = {i: Decimal(x["total"]) for i, x in enumerate(lines, 1) if Decimal(x.get("total", 0)) > 0}
    for line, spec in zip(lines, request["lines"]):
        until = min(until, line.get("expiry") or until)
        if "of" in spec:
            refs = list(charges) if spec["of"] == "all" else spec["of"]
            require(isinstance(refs, list) and refs and all(type(i) is int and i in charges for i in refs)
                    and len(set(refs)) == len(refs), f"Ask the owner which positive lines {line['item']} applies to, once each.")
            fee = sum(charges[i] for i in refs) * Decimal(line["price"][:-1]) / 100
            line.update(of=refs, total=str(cents(max(fee, Decimal(line["minimum"])))))
    q = dict(request=request, issued=issued, valid_until=until, lines=lines)
    priced = [x for x in lines if "total" in x]
    subtotal = sum((Decimal(x["total"]) for x in priced), Decimal("0.00"))
    reduction = cents(subtotal * discount / 100)
    taxes = {}
    for name, rate in rates.items():
        base = sum(Decimal(x["total"]) for x in priced if name in x["taxes"])
        taxes[name] = str(cents((base - cents(base * discount / 100)) * rate / 100))
    tax = sum(map(Decimal, taxes.values()), Decimal("0.00"))
    total = subtotal - reduction + tax
    require(min(subtotal, total) >= 0, "The credit exceeds the charges. Ask the owner for a smaller credit.")
    if "schedule" in request:
        require(not deposit and priced, "Ask the owner for a schedule on priced items, with any deposit included in it.")
        q["schedule"] = payments(request["schedule"], total)
    if priced:
        q.update(subtotal=str(subtotal), discount=str(reduction), taxes=taxes, tax=str(tax), total=str(total),
                 deposit=str(cents(total * deposit / 100)))
    return q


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
        return ("-" if n < 0 else "") + q["currency"] + (f"{abs(n):,.2f}" if n == cents(n) else f"{abs(n):,f}")

    body, summary, pending = "", "", False
    rates = tax_rates(request)
    for line in q["lines"]:
        title = escape(line["item"])
        if "status" in line:
            body += f'<tr><td>{title}</td><td colspan="4"><i>to be confirmed</i></td></tr>'
            pending = True
            continue
        applied = ", ".join(line["taxes"]) or "No tax"
        tax_note = "" if set(line["taxes"]) == rates.keys() else f"<small>{escape(applied)}</small>"
        if "of" in line:
            targets = ", ".join(escape(q["lines"][i-1]["item"]) for i in line["of"])
            title += "" if title.lower().endswith("fee") else " fee"
            cells = f'<td colspan="4">{title}, {line["price"]} of {targets}{tax_note}</td>'
        else:
            if Decimal(line["price"]) >= 0 and Decimal(line["minimum"]) > Decimal(line["price"]) * Decimal(line["qty"]):
                title += "<small>Minimum charge applied</small>"
            cells = f'<td>{title}{tax_note}</td><td>{line["qty"]}</td><td>{escape(line["unit"])}</td><td>{amount(line["price"])}</td>'
        body += f'<tr>{cells}<td>{amount(line["total"])}</td></tr>'
    if "total" in q:
        totals = [("Subtotal", q["subtotal"])]
        if Decimal(q["discount"]):
            totals.append((f"Discount ({request['discount_percent']}%)", -Decimal(q["discount"])))
        totals.extend((f"{name} ({rate}%)", q["taxes"][name]) for name, rate in rates.items())
        totals.append(("Priced items total" if pending else "Total", q["total"]))
        if Decimal(q["deposit"]):
            totals.append((f"Deposit ({request['deposit_percent']}%)", q["deposit"]))
        totals.extend((f"{p['name']} ({p['percent']}%)", p["amount"]) for p in q.get("schedule", []))
        for label, value in totals:
            style = "total" if label in ("Total", "Priced items total") else ""
            summary += f'<tr class="{style}"><td>{escape(label)}</td><td>{amount(value)}</td></tr>'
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
tr {{break-inside:avoid}} th {{overflow-wrap:normal;white-space:nowrap}} td,th {{padding:11px 6px;border-bottom:1px solid #d9e2e5;text-align:right}}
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
    chrome = os.environ.get("CHROME") or shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")
    if not chrome:
        print("To make a PDF, print quote.html from a browser.")
        return
    with tempfile.TemporaryDirectory() as profile:
        command = [chrome, "--headless", "--disable-background-networking", "--no-pdf-header-footer",
                   "--user-data-dir=" + profile, "--print-to-pdf=" + str(pdf.resolve()), html.resolve().as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            command.insert(1, "--no-sandbox")  # Chrome won't run as root without it, and some cloud computers are root.
        try:
            printed = subprocess.run(command, capture_output=True, timeout=45).returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            printed = False
    if printed and pdf.is_file() and pdf.stat().st_size:
        return print("Made", pdf)
    pdf.unlink(missing_ok=True)  # half a PDF must never look like a finished one
    print("Chrome could not print the PDF. Print quote.html from a browser.")


def read(path):
    def unique(pairs):
        fields = dict(pairs)
        require(len(fields) == len(pairs), f"Remove duplicate fields from {path}.")
        return fields

    return json.loads(path.read_text(encoding="utf-8-sig"), parse_float=str, object_pairs_hook=unique)


def main(command, first, second):
    if command == "lines":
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
    said = rules.get("currency", symbol)
    require(said in ("", *SYMBOLS.values()), "Use $, CA$, US$, A$, NZ$, £ or € for the currency in rules.json.")
    require(symbol in ("", said) or symbol == "$" and said.endswith("$"),
            f"The price list is in {symbol} but rules.json says {said}. Ask the owner which is right.")
    q["currency"] = said or "$"
    checks = [line for line in q["lines"] if "agreed" in line]
    if command == "build":
        if not said:
            print("CHECK: the price list doesn't show a currency, so this quote says $. If that's wrong, set currency in rules.json.")
        for line in checks:
            print(f"CHECK: not from the price list: {line['item']} at {q['currency']}{line['price']} ({line['agreed']})")
        return write(q, rules, path.parent, source.parent)
    errors = list(differences(saved, q))
    if q["valid_until"] < today or issued > today:
        errors.append("This quote is outside its valid dates. Ask the owner for a new quote.")
    require(not errors, "\n".join(errors))
    print(f"OK, except for {len(checks)} prices to check with the owner" if checks else "OK")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("lines", "build", "verify"):
        sys.exit(__doc__)
    try:
        main(*sys.argv[1:])
    except (ValueError, OSError, csv.Error, zipfile.BadZipFile, ET.ParseError) as error:
        sys.exit(str(error))
    except (KeyError, TypeError, AttributeError, IndexError, OverflowError, DecimalException, StopIteration):
        sys.exit("Check the file format, numbers and required fields against the example in quote.py.")

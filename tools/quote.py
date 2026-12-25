#!/usr/bin/env python3
"""quote.py prices a draft from the owner's list. It sends nothing.

  quote.py lines PRICE_LIST "words"       search a CSV or XLSX ("" lists all)
  quote.py build REQUEST.json PRICE_LIST  write quote.json, .html and, with Chrome, .pdf beside REQUEST
  quote.py verify quote.json PRICE_LIST   check the saved request against today's list and rules

REQUEST.json (percentages out of 100, tax_name and tax_rate still work for one tax):
  {"customer":"Maple Bakery", "taxes":[{"name":"GST","rate":5},{"name":"PST","rate":7}],
   "lines":[{"row":4,"qty":2.5,"unit":"hour","price":95,"taxes":["GST"]}, {"item":"Permits","ask":true}],
   "discount_percent":0, "deposit_percent":20, "valid_for_days":14, "notes":"Site visit included."}
"price" is what you see for that row when you read the list yourself. This program reads it too, and stops if the two differ.
Use CSV row numbers or "Sheet name!4", and one currency. Line taxes default to all, [] means none. "taxes":[] at the
top when every price already includes tax.
Credits take qty 1. For a percent row use {"row":5,"price":"25%","of":[1,2]} (request positions) or "of":"all".
A row with several prices needs "column":"Trade" on the request or the line, unless the unit decides.
Only for written agreements: {"item":"Plum","qty":15,"unit":"case","price":69,"agreed":"Jo email Nov 3"}.
Instead of deposit_percent use e.g. "schedule":[["Signing",25],["Completion",75]].
Optional rules.json beside PRICE_LIST (defaults to no discount, logo is a local PNG or JPEG):
  {"max_discount_percent":5, "business":"Maple Repairs", "color":"#146459", "logo":"mark.png", "currency":"CA$"}
Currency comes from the list. Set it in rules.json ($, CA$, US$, A$, NZ$, £ or €) only when the list shows none.
Round each line after its minimum, then discount, tax on the discounted sum and deposit on
the total, each to cents, halves up. Validity ends at the earliest included price expiry.
valid_for_days 0 means today only. QUOTE_DATE is for practice only.
"""
import base64, csv, difflib, json, os, posixpath, re, subprocess, sys, unicodedata, zipfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from decimal import Decimal, DecimalException, ROUND_HALF_UP
from html import escape
from pathlib import Path


TODAY = os.environ.get("QUOTE_DATE") or date.today().isoformat()
SIGNS = "".join(c for c in map(chr, range(0x20, 0xFFFF)) if unicodedata.category(c) == "Sc")  # every currency sign there is
# harmless words a sheet may show beside a price
BESIDE = set("per each ea hr hrs hour hours min day days week month year yr unit units item person job visit "
             "h pc pcs pair set roll sheet bag sq ft sf yd m km mi l g lb lbs kg gal ton box case pack".split())
SYMBOLS = {"CAD": "CA$", "USD": "US$", "AUD": "A$", "NZD": "NZ$", "GBP": "£", "EUR": "€", "$": "$"}  # what quotes can be made in
CODES = ("CAD|USD|AUD|NZD|GBP|EUR|CHF|JPY|CNY|MXN|BRL|ZAR|SEK|NOK|DKK|PLN|CZK|HUF|ILS|AED|SAR|QAR|SGD|HKD|KRW|THB|IDR|MYR|TWD|"
         "NGN|KES|GHS|EGP|CLP|UAH|VND|PKR|JMD|TTD")  # the rest are here to be noticed, not used
MARK = rf"(?<![^\W\d_])[A-Z]{{1,3}}[{SIGNS}]|[{SIGNS}]|(?<![^\W\d_])(?:{CODES})(?![^\W\d_])"
SAID = re.compile(rf"\((?:{CODES})[\s,]*(?:[+)]|(?:plus|incl?|excl?|before)\b)|\b(?:in|prices?|rates?|fees|currency|amounts?)\b[\s:]*(?:(?:are|is|in|all|shown|quoted)\s+){{0,3}}(?:{CODES})\b|"
                  rf"\b(?:{CODES})\s*(?:\$|prices?|pricing|rates?|dollars|funds|only)|[{SIGNS}]", re.I)  # "in GBP", but not "3D CAD" or "AED training"
TAXES = "GST|HST|PST|QST|VAT"
TAX = rf"(?:\d+(?:\.\d+)?\s*%\s*)?(?:{TAXES})\b(?:\s*(?:at|@)?\s*\(?\d+(?:\.\d+)?\s*%\)?)?"  # "GST", "5% GST" or "VAT at 20%"
TAXED = re.compile(r"\(?\s*(?:(?P<no>(?:\bnot|n['’]t)\s+)?(?P<word>\b(?:inc|incl|includes?|including|inclusive of|ex|exc|excl|excludes?|excluding|exclusive of|plus|before|subject to)|\+)"
                   rf"[\s.-]*(?P<taxes>{TAX}(?:\s*(?:and|&|/|,)\s*{TAX})*)"
                   rf"|(?<![\w%.])(?P<taxes2>(?:{TAX}\s*(?:and|&|/|,)\s*)*{TAX})[\s-]*(?:(?:is|are)\s+)?(?P<no2>not\s+)?"
                   r"(?P<word2>inc|incl|included|inclusive|exc|excl|excluded|exclusive|extra)\b)\.?\s*\)?", re.I)
HOW = """
Headings such as Item, Unit and Price, Minimum, Valid from/until, Taxable and Notes are read as they are.
For any others, name the list's own headings once, in rules.json beside the list:
  "columns": {"item": ["Code", "Style"], "unit": "Sold by", "price": ["Retail", "Trade"], "until": "Valid to"}
With no unit column, give each price heading its unit: "price": {"Each": "each", "Dozen": "dozen"}.
Optional: minimum (money), min_qty (how many), from, notes, taxable, currency, gst, "ignore": [headings to skip], "tax": "incl. VAT"
when the list says so outside the table, and a list of these when tables have other headings.
Add "dates": "day first" (or "month first") beside "columns" when the list writes 03/04/2026."""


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
                    if formula or kind == "e":
                        value = "#Formula or error"
                    elif kind == "b":
                        value = "TRUE" if value == "1" else "FALSE"
                    elif kind == "s":
                        value = strings[int(value)]
                    elif kind == "inlineStr":
                        value = rich(c)
                    elif kind in (None, "n") and value:
                        value = shown(c, value)
                    cells[c.get("r").rstrip("0123456789")] = " ".join(value.split())
                yield sheet.get("name") + "!", index, cells, epoch, merged, has_formula


def rows(path):
    if path.suffix.lower() == ".xlsx":
        yield from workbook(path)
        return
    require(path.suffix.lower() == ".csv", "Use a .csv or .xlsx price list.")
    with path.open(encoding="utf-8-sig", newline="") as f:
        sample = f.read(8192)
        f.seek(0)
        sep = max(",;\t", key=lambda s: [sum(line.count(s) >= n for line in sample.splitlines()) for n in (2, 1)])
        reader = csv.reader(f, delimiter=sep, skipinitialspace=True, strict=True)
        start = 1
        for row in reader:
            yield "", str(start), dict(enumerate(" ".join(x.split()) for x in row)), None, [], False
            start = reader.line_num + 1


TAX_COLUMNS = ("gst", "pst", "hst", "qst", "vat")
HEADERS = {
    "item": ("item|label|item name|name|item description|description|service|product|product name|work|task|service description|"
             "product service|item service|service item|product description|service name|product item|description of work"),
    "unit": "unit|units|uom|u m|unit of measure|measure|per|priced per|sold by|billing unit|billing basis|basis|u o m|sold per",
    "price": ("usd|cad|eur|gbp|price|rate|unit price|list price|unit cost|cost|unit rate|sell price|selling price|price per unit|"
              "per pack|retail price|price unit|price each|price ea|sales price|base price|rate per unit|per unit"),
    "minimum": ("minimum|min|minimum charge|min charge|minimum fee|min fee|minimum price|minimum cost|"
                "min price|minimum bill|minimum amount|min cost|min bill"),
    "from": "valid from|from|effective|effective date|effective from|start date|valid from date",
    "notes": "note|notes|desk note|rule|terms|comment|comments|remark|remarks",
    "taxable": "taxable|tax status",
    "currency": "currency|curr|ccy|currency code",
    "until": ("through|through inclusive|until|valid until|valid thru|valid through|valid to|expires|expiry|expiry date|expiration|expiration date|"
               "expires on|good until|valid until date|end date|price expires|price valid until")
}


def key(s):
    return " ".join(re.findall(r"[^\W_]+", s.casefold().replace("²", "2")))


def list_date(value, epoch, order):
    if key(value) in ("", "until further notice", "ongoing", "no expiry"):
        return ""
    if epoch and re.fullmatch(r"\d{1,6}(?:\.0+)?", value):
        return (epoch + timedelta(days=int(Decimal(value)))).isoformat()
    if parts := re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", value):
        first, second, year = map(int, parts.groups())
        day_first = {"day first": True, "month first": False}.get(order, first > 12 if max(first, second) > 12 else None)
        require(day_first is not None or first == second,
                f"{value} could be two different days. Set \"dates\": \"day first\" or \"month first\" in rules.json.")
        try:
            return date(year, *((second, first) if day_first else (first, second))).isoformat()
        except ValueError:
            raise ValueError(f"{value} is not a date {order}. Check \"dates\" in rules.json.") from None
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%b-%Y", "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError("Ask the owner for the date as YYYY-MM-DD.")


def currency(text):
    """The one currency a text shows: a code, a plain $, ¤ if the file leaves it to the viewer, or nothing. Stops at any other."""
    # Each quotable currency by its symbol and by its code with the sign (CA$ and CAD$), and AU$ besides.
    names = {"AU$": "AUD", "C$": "CAD", "CDN$": "CAD", "CAN$": "CAD", **{mark: code for code, sign in SYMBOLS.items() for mark in (sign, code + sign[-1])}}
    return one({names.get(m, m) for m in re.findall(MARK, text.upper())})


def one(marks):
    marks = marks - {""} - ({"$"} if marks & {"CAD", "USD", "AUD", "NZD"} else set())
    require(len(marks) < 2, "Ask the owner for a list in one currency.")
    mark = "".join(marks)
    require(mark in SYMBOLS or mark in ("", "¤"), f"Quotes work in CAD, USD, AUD, NZD, GBP and EUR. The list shows {mark}.")
    return mark


def money(value, signed=False):
    prefix = r"(?:(?:CAD|USD|AUD|NZD)\s*\$?|GBP\s*£?|EUR\s*€?|(?:CDN|CAN|CA|C|US|AU|A|NZ)\$|[$£€¤])?\s*"
    shown = value
    if cents := re.fullmatch(r"(\D*\d{1,3}(?:[ .]\d{3})*|\D*\d+),(\d\d)(\D*)", value):  # 1.250,00 or 24,50, as in Quebec and much of Europe
        value = re.sub(r"(?<=\d)[ .](?=\d{3})", "", cents[1]) + "." + cents[2] + cents[3]
    match = re.fullmatch(r"-?" + prefix + r"-?((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?:\s*(?:CAD|USD|AUD|NZD|GBP|EUR|[$£€]))?", value, re.I)
    require(match and ("-" not in value or signed and value.count("-") == 1),
            f"Ask the owner for a single clear price or minimum in place of {shown!r}.")
    return ("-" if "-" in value else "") + match[1].replace(",", "")


ALIASES = {label: k for k, names in HEADERS.items() for label in names.split("|")}
COUNTS = "lead time|tier|level|band|zone|qty|quantity|count|units|pieces|pcs|eaches|stock|on hand|size|code|sku|no|number|id|ref|part|model|weight|width|height|length|depth|year|page|upc|barcode"
NO_PRICE = ("poa|por|tba|tbc|tbd|na|n a|none|nil|no|not|out|call|ask|quot\\w*|request|application|enquire|contact|free|incl\\w*|waived|vary|varies|market|unavailable|"
            "custom|bespoke|see|upon|inspect\\w*|estimate|assess\\w*|arrange\\w*")
UNHEADED = "a column without a heading"
FEES = r"\b(fees?|surcharges?|call ?outs?|min(?= \d)|minimum|delivery|travel|trip|mileage|set ?up|rush|weekends?|after hours|emergency|waiver|mandatory|extra)\b"  # often on top of others
DOTTED = re.compile(r"(?<![\d.,])\d{1,3}(?:\.\d{3})+(?![\d.,])")  # 1.250, which is 1250 in a list that writes 25,50
PRICED = rf"(?:{MARK})\s*\d|\d\s*(?:{MARK})"  # "$25", "25 USD", "+ $40"
ROLES = ("unit", "minimum", "min_qty", "from", "until", "notes", "taxable", "currency", *TAX_COLUMNS)


def norm(text):
    return " ".join(text.casefold().split())


def suspect(text):
    """A heading that may hold a price, a minimum, a date or a tax, which no table may leave unexplained."""
    label = key(text)
    return (ALIASES.get(label, "item") not in ("item", "unit", "notes") or label in TAX_COLUMNS or re.search(MARK, text.upper())
            or re.search(r"^min\b|\b(minimum|moq|expir\w*|valid|until|prices?|rates?|cost|tax|vat|surcharge)\b", label))


def general(text):
    """Whether a price heading is only that, such as Price or Unit cost, and not one of several prices, such as Trade."""
    label = key(re.sub(MARK, " ", TAXED.sub(" ", text).upper()))
    return label in ("fee", "charge", "amount") or ALIASES.get(label) == "price" and not re.search(r"\b(retail|sales?|sell|selling|list|pack)\b", label)


def unexplained(cell, label):
    """Whether a cell under a heading nobody named may be money: a currency sign, or any plain number unless the heading only counts, such as Stock or Code."""
    counts = re.search(rf"\b({COUNTS})\b", key(label)) and not re.search(r"\d", label)  # "Qty 10+" is a price from 10 up
    return re.search(PRICED + r"|\d\s*%", cell.upper()) or amount(cell) and not counts


def another(cells, table):
    """Whether a row holds the headings of a further table that nobody named: words such as Stock or Cost where the prices or the unit should be."""
    priced = [cells[col] for col, _ in table["prices"].values() if cells.get(col)]
    words = [key(p) for p in priced]
    if not any(words) or any(re.search(r"\d", p) and not re.search(rf"\b({COUNTS})\b", w) or re.search(rf"\b({NO_PRICE})\b", w) for p, w in zip(priced, words)):
        return False
    return any(w in ALIASES or re.search(rf"\b({COUNTS})\b", w) for w in [*words, key(cells.get(table["fields"].get("unit"), ""))])


def taxed(text):
    """What a text says about each tax: [("includes", "GST", None)] for "incl. GST", [("before", "VAT", "20")] for "+ 20% VAT" or "ex VAT at 20%"."""
    return [("includes" if (m["word"] or m["word2"]).lower().startswith("inc") and not (m["no"] or m["no2"]) else "before", tax.upper(), first or last or None)
            for m in TAXED.finditer(text[:2000])
            for first, tax, last in re.findall(rf"(?:(\d+(?:\.\d+)?)\s*%\s*)?\b({TAXES})\b(?:\s*(?:at|@)?\s*\(?(\d+(?:\.\d+)?)\s*%)?", m["taxes"] or m["taxes2"], re.I)]


def statement(cell):
    """What a cell outside the table says about tax, such as "All prices include VAT". A sentence that only names one price is about that price."""
    return [x for part in re.split(r"(?<!\binc)(?<!\bincl)(?<!\bex)(?<!\bexc)(?<!\bexcl)(?<=.)[.;!]\s+", cell) for x in taxed(part)
            if re.search(r"\b(all|prices|rates|fees|list)\b", part, re.I) or not re.search(PRICED + r"|\d\.\d\d", re.sub(r"\d+(\.\d+)?\s*%", "", part.upper()))]


def charges(text):
    """Whether words beside the prices set something on top of them, such as a call-out fee or a 3 hour minimum. Tax is set aside."""
    text = TAXED.sub(" ", text)
    return re.search(PRICED + r"|\d\s*%", text.upper()) or re.search(r"\d", text) and re.search(FEES, key(text))


def terms(text):
    """The same, or a tax this program doesn't place, as in "exclude sales tax". Not "GST no. 12345"."""
    return charges(text) or re.search(rf"\b(tax|taxes|(?:{TAXES})(?!\s*(?:no\b|number|reg|#)))\b", TAXED.sub(" ", text), re.I)


def combine(*sources):
    """What several places say about tax, each tax once. The last one wins, and a rate stays unless a later one gives another."""
    said = {}
    for kind, tax, rate in (x for source in sources for x in source or ()):
        said[tax] = kind, tax, rate or (said[tax][2] if tax in said and said[tax][0] == kind else None)
    return list(said.values())


def settle(said):
    """The statements about tax in one sheet, once each. Stops if it says two things about the same tax."""
    kinds = {tax: {k for k, t, _ in said if t == tax} for _, tax, _ in said}
    rates = {tax: {r for _, t, r in said if t == tax and r} for tax in kinds}
    require(all(len(kinds[t]) == 1 and len(rates[t]) < 2 for t in kinds), "The list says two things about tax. Say which goes with each table with \"tax\" in rules.json." + HOW)
    return [(*kinds[t], t, *(rates[t] or [None])) for t in sorted(kinds)]  # sorted, so a quote verifies under any hash seed


def amount(cell):
    """Whether a cell is a number of money and nothing else."""
    try:
        return bool(money(cell, signed=True))
    except ValueError:
        return False


def layout(spec):
    """One table's headings as rules.json names them."""
    listed = lambda v: [v] if isinstance(v, str) else v if isinstance(v, list) else [None]
    require(isinstance(spec, dict) and {"item", "price"} <= spec.keys() <= {"item", "price", "ignore", "tax", *ROLES},
            "Check \"columns\" in rules.json." + HOW)
    price = spec["price"] if isinstance(spec["price"], dict) else dict.fromkeys(listed(spec["price"]))
    items, fields = listed(spec["item"]), {r: spec[r] for r in ROLES if r in spec}
    texts = [*items, *price, *listed(spec.get("ignore", [])), *fields.values()]
    require(all(isinstance(t, str) and t.strip() for t in texts) and all(u is None or isinstance(u, str) and u.strip() for u in price.values()),
            "Name the list's headings as text in \"columns\" in rules.json." + HOW)
    require("tax" not in spec or isinstance(spec["tax"], str) and taxed(spec["tax"]), "Write \"tax\" in rules.json like \"incl. VAT\" or \"+ GST\".")
    return dict(item=items, prices=price, fields=fields, texts=texts, tax=taxed(spec.get("tax", "")))


def heading(cells, specs, at, has_formula):
    """The columns a heading row names, or None for any other row."""
    cells = {col: text or UNHEADED for col, text in cells.items()}
    if specs is None:  # no "columns" in rules.json, so only the headings this tool knows
        names, unclear = {}, []
        for col, text in cells.items():
            plain = TAXED.sub(" ", text)
            label = key(re.sub(MARK, " ", plain.upper())) or key(plain)  # "Price (US$)" is a price heading
            label = re.sub(r" (yyyy mm dd|mm dd yyyy|before tax|pre tax)$", "", label)
            if label in ALIASES or label in TAX_COLUMNS:
                names.setdefault(ALIASES.get(label, label), []).append(col)
            elif suspect(text):
                unclear.append(text)
        found = {"item", "price", "unit"} & names.keys()
        require(not has_formula or len(found) < 2, f"Use plain text instead of a formula in the heading row at {at}.")
        if len(found) < 3:
            return None
        require(not unclear, f"Not sure what {unclear} at {at} hold. Name the columns in rules.json." + HOW)
        require(all(len(v) == 1 for v in names.values()), f"Two columns at {at} could mean the same. Name the columns in rules.json." + HOW)
        specs = [dict(item=[cells[names.pop("item")[0]]], prices={cells[names.pop("price")[0]]: None}, tax=None,
                      fields={k: cells[v[0]] for k, v in names.items()}, texts=[])]
    where = {}
    for col, text in cells.items():
        where.setdefault(norm(text), []).append(col)
    for spec in specs:
        needed = spec["item"] + [spec["fields"][r] for r in ("unit",) if r in spec["fields"]]
        if all(norm(t) in where for t in needed) and any(norm(t) in where for t in spec["prices"]):
            require(not has_formula, f"Use plain text instead of a formula in the heading row at {at}.")
            twice = [t for t in spec["texts"] if len(where.get(norm(t), [])) > 1]
            require(not twice, f"Two columns at {at} are headed {', '.join(twice)}. Ask the owner to rename one.")
            named = set(map(norm, spec["texts"]))
            unnamed = [cells[c] for t, cols in where.items() if t not in named for c in cols if suspect(cells[c])]
            require(not specs[0]["texts"] or not unnamed, f"rules.json doesn't say what {unnamed} at {at} hold. Name them, or add them to \"ignore\".")
            col = lambda t: where[norm(t)][0]
            table = dict(item=[col(t) for t in spec["item"]], tax=spec["tax"], labels=spec["fields"], names=cells,
                         prices={cells[col(t)]: (col(t), u) for t, u in spec["prices"].items() if norm(t) in where},
                         fields={r: col(t) for r, t in spec["fields"].items() if norm(t) in where})
            used = {*table["item"], *table["fields"].values(), *(c for c, _ in table["prices"].values())}
            table["others"] = {c: t for c, t in cells.items() if c not in used and norm(t) not in named}
            return table


def sample(path):
    """The first rows with several cells: usually the headings and two rows under them."""
    found = [f"\n  {prefix}{index}: " + " | ".join(v for v in cells.values() if v)
             for prefix, index, cells, *_ in rows(path) if sum(map(bool, cells.values())) > 1]
    return "".join(found[:3])


def prices(path, rules, commas=False):
    """Every row as a list of entries, one per price column, and the currency symbol. With commas, 1.250 is 1250."""
    plain = lambda cell: DOTTED.sub(lambda m: m[0].replace(".", ""), cell) if commas else cell
    order = rules.get("dates", "")
    require(order in ("", "day first", "month first"), "Use \"dates\": \"day first\" or \"month first\" in rules.json.")
    named = rules.get("columns")
    specs = [layout(s) for s in (named if isinstance(named, list) else [named])] if named else None
    result, marks, shown, seen, sheet, mixed = {}, set(), set(), set(), None, None
    strange, notes, beside, written = {}, {}, {}, []
    for prefix, index, cells, epoch, merged, has_formula in rows(path):
        if sheet != prefix:
            sheet, table = prefix, None
        row = prefix + index
        if found := heading(cells, specs, row, has_formula):
            table, width = found, len(cells)
            if charges(" ".join(cells.values())):
                beside[row] = " | ".join(filter(None, cells.values()))
            seen.update(norm(text or UNHEADED) for text in cells.values())
            marks.update(map(currency, table["prices"]))
            continue
        if table and another(cells, table):
            table = None
            continue
        priced = {text: plain(cells.get(col, "")) for text, (col, _) in table["prices"].items()} if table else {}
        if not any(priced.values()):
            try:
                filled = [cell.strip() for cell in cells.values() if cell.strip()]
                alone = filled if len(filled) == 1 and re.fullmatch(CODES, filled[0], re.I) else []  # a title row of only "GBP"
                marks.add(currency(" ".join([*alone, *(m[0] for m in SAID.finditer(" ".join(cells.values())))])))  # a title or a note, such as "All prices in CAD"
            except ValueError as error:
                mixed = mixed or error  # unknown headings come first
        if not table:
            text = [cell for cell in cells.values() if cell]
            if len(text) > 1 and re.search(r"\d", "".join(text)):
                result[row] = [dict(item=" - ".join(text), unit="", price="", error="Not read, because no headings above it are named. If it's a price, "
                                    "name its table's columns in rules.json.")]
            notes.setdefault(prefix, set()).update(said for cell in text for said in statement(cell))
            if terms(" ".join(text)):
                beside[row] = " ".join(text)
            continue
        values = {role: plain(cells.get(col, "")) if role in ("minimum", "min_qty") else cells.get(col, "") for role, col in table["fields"].items()}
        written += [*priced.values(), values.get("minimum", ""), values.get("min_qty", "")]
        item = " - ".join(cells[col] for col in table["item"] if cells.get(col))
        if not any(priced.values()):
            notes.setdefault(prefix, set()).update(said for cell in cells.values() for said in statement(cell))
            if terms(" ".join(cells.values())):
                beside[row] = " ".join(filter(None, cells.values()))
        if not item or not any(priced.values()) and not any(values.values()):
            continue  # blank rows, notes and section headings
        require(row not in result, f"Ask the owner to fix duplicate row {row}.")
        strange = {label: row for col, label in table["others"].items() if unexplained(cells.get(col, ""), label)} | strange
        several, read = len(priced) > 1, " | ".join(f"{table['names'].get(col, UNHEADED)}: {cell}" for col, cell in cells.items() if cell)
        result[row] = []
        for text in [t for t, cell in priced.items() if key(cell)] or list(priced)[:1] if several else priced:
            col, per = table["prices"][text]
            entry = dict(values, item=item, price=priced[text], unit=per or values.get("unit", ""), read=read, **{"column" if several else "heading": text})
            result[row].append(entry)
            try:
                require(epoch or all(not cell or col < width for col, cell in cells.items()), "Ask the owner to quote CSV cells containing commas.")
                require(entry["price"], f"This row has no price under {text}.")
                for c in (col, *(c for role, c in table["fields"].items() if role != "notes")):
                    if any(left <= (len(c), c) <= right for left, right in merged):
                        raise ValueError(f"Ask the owner to unmerge cell {c}{index} and enter a value for each row.")
                entry["start"] = list_date(entry.pop("from", ""), epoch, order)
                entry["expiry"] = list_date(entry.pop("until", ""), epoch, order)
                price, asks = TAXED.sub(" ", entry["price"]).strip(), entry.setdefault("asks", [])
                if share := re.fullmatch(r"(\d+(?:\.\d+)?\s*%)\s+(?:of|on)\s.+", price, re.I):  # "5% of labour"
                    asks.append(price)
                    price = share[1]
                if split := re.fullmatch(r"(.*?\d.*?)\s*(?:/\s*(?=[^\W\d_])|\bper\b)\s*(.+)", price, re.I) or re.fullmatch(r"(.*\d)\s+(each|ea)", price, re.I):
                    price, per = split.groups()  # "£7.50 per parcel" or "$65/hr", but never "24/7" or "$50/day or $200/week"
                    others = {unit(u) for _, u in table["prices"].values() if u}  # "$95 each" under "Per tonne" is each, but "$100/day" beside a daily price isn't clear
                    named = values.get("unit") or (entry["unit"] if unit(per) in others else "")
                    require(not re.search(rf"{MARK}|\+|\S\s+\(?\d", per.upper()) and unit(named or per) == unit(per),
                            f"Ask the owner for a single clear price and unit in place of {entry['price']!r}.")
                    entry["unit"] = per
                if price.endswith("%") or re.search(r"%|\bpercent(?:age)?\b", entry["unit"], re.I):
                    entry["price"] = str(number(price.removesuffix("%").strip(), "the fee percent")) + "%"
                else:
                    entry["price"] = money(price, signed=True)
                require((entry["unit"] or price.endswith("%")) and "#Formula or error" not in item + entry["unit"],
                        "No unit for this row. Name the unit column, or give the price heading its unit, in rules.json.")
                require(entry["price"].endswith("%") or re.search(r"[^\W\d_]", entry["unit"]) and not amount(entry.get("notes", "")),
                        "This row doesn't fit the headings above it. If another table starts here, name its columns in rules.json.")
                least, fewest, says = entry.get("minimum") or "0", entry.pop("min_qty", ""), table["labels"].get("minimum", "")
                if re.match(r"\d[\d.,]*\s*[^\W\d_]", least) and not amount(least):  # "3 hours" under Minimum is how many
                    least, fewest = "0", least
                for cell in (least, fewest):
                    require(not DOTTED.search(cell) or re.search(r"\d\.\d\d(?!\d)", priced[text]), f"Is the minimum of {cell} more than a thousand? Ask the owner to write it without the dot.")
                # "Minimum charge" is money, "Min" with a bare 12 may be twelve pieces
                require(specs or re.search(MARK, (says + least).upper()) or re.search(r"\b(charge|fee|price|cost|bill|amount)\b", key(says)) or not Decimal(money(least)),
                        f"Is the minimum of {least} money or a quantity? Name its column in rules.json, as \"minimum\" or as \"min_qty\"." + HOW)
                entry["minimum"] = money(least)
                if key(fewest) not in ("", "none", "na", "n a"):
                    many, label = re.fullmatch(r"([\d.,]+)\s*(.*)", fewest), table["labels"].get("min_qty", says)
                    if many and (not key(many[2]) or unit(many[2]) == unit(entry["unit"])):
                        entry["min_qty"] = Decimal(money(many[1])), label  # 2, or "2 hrs" of an hourly rate
                    else:
                        asks.append(f"{label}: {fewest}")  # "2 dozen" patches, or "90 minutes" of an hourly rate
                entry["tax"] = combine(table["tax"], taxed(text), taxed(entry.get("notes", "")), taxed(priced[text]))  # the closest to the price counts most
                shown.update((currency(priced[text]), currency(values.get("minimum", ""))))
                if said := entry.get("currency"):
                    marks.add(code := currency(said))
                    require(code and not re.search(r"[^\W\d_]", re.sub(MARK, "", said.upper())),
                            f"Quotes work in CAD, USD, AUD, NZD, GBP and EUR. The list says {said}.")
            except ValueError as error:
                entry["error"] = str(error)
    if specs:
        missing = [t for spec in specs for t in spec["texts"] if norm(t) not in seen]
        require(not missing, f"rules.json names {missing}, but no heading row in the list has all it needs. Its first rows:" + sample(path))
    where = " and ".join(f"{label} (row {row})" for label, row in strange.items())
    require(not strange, f"There are other numbers under {where}. If they're a price or a charge, name the columns in rules.json and ask the owner when each applies. "
            "If not, list them under \"ignore\"." + ("" if specs else HOW))
    require(seen and result, "Which columns hold the item, the unit and the price? The list's first rows:" + sample(path) + "\n" + HOW)
    if mixed:
        raise mixed
    if not commas and DOTTED.search(text := " ".join(written)) and re.search(r"\d,\d\d(?!\d)", text):
        return prices(path, rules, commas=True)
    tiers = {norm(h) for entries in result.values() for e in entries if (h := e.get("column") or e.get("heading")) and not general(h)}
    for row, entries in result.items():
        for entry in entries:
            if len(tiers) > 1 and norm(entry.get("heading", "")) in tiers:
                entry["column"] = entry.pop("heading")  # so asking for Trade never gets a table that only has Retail
            if "error" not in entry:  # "All prices include VAT" above or below the table counts too
                own = {tax for _, tax, _ in entry["tax"]}
                entry["tax"] += settle([said for said in notes.get(row[:row.rfind("!") + 1], ()) if said[1] not in own])
    mark = one(marks | shown - ({"¤"} if marks - {""} else set()))  # a named currency settles cells that leave it open
    return result, SYMBOLS.get(mark, ""), beside


def status(entry, issued=TODAY):
    if "error" in entry:
        return entry["error"]
    if entry["start"] > issued:
        return "not valid until " + entry["start"]
    return "expired on " + entry["expiry"] if "" < entry["expiry"] < max(issued, TODAY) else ""


def search(table, symbol, words):
    print("Match\tRow\tColumn\tItem\tUnit\tPrice\tFrom\tUntil\tMinimum\tNotes\tStatus\tRow as it was read")
    for row, entries in table.items():
        for entry in entries:
            tokens = key(entry["item"] + " " + entry["unit"]).split()
            missing = set(key(words).split()) - set(tokens)
            if all(difflib.get_close_matches(word, tokens, cutoff=0.68) for word in missing):
                price = entry["price"]
                if "error" not in entry and not price.endswith("%"):
                    price = "-" + symbol + price[1:] if price.startswith("-") else symbol + price
                price += "".join(f" {kind} {tax}" for kind, tax, _ in entry.get("tax", []))
                print("maybe" if missing else "match", row, entry.get("column", ""), entry["item"], entry["unit"], price, entry.get("start", ""),
                      entry.get("expiry", ""), entry.get("minimum", ""), entry.get("notes", ""), status(entry) or "current", entry.get("read", "") if entry is entries[0] else "", sep="\t")


def unit(s):
    name = " ".join(s.casefold().replace("²", "2").replace("sq.", "sq").split()).removeprefix("per ").rstrip(".")
    for group in ("ea|each|unit|units|pc|pcs|piece|pieces", "hour|hours|hr|hrs", "person|people|persons|guest|guests|pax", "sq ft|sqft|ft2|square feet|square foot"):
        if name in group.split("|"):
            return group.split("|")[0]
    return re.sub(r"(?<=[^\W\d_]{2})s$", "", name)  # days, day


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


YES, NO = ("yes", "y", "true", "1", "taxable"), ("no", "n", "false", "0", "exempt", "non taxable", "nontaxable", "zero", "zero rated")


def letters(name):
    """The tax a name stands for: GST for "GST (10%)", VAT for "TVA". The name itself when it has none of the letters we know."""
    same = {"TPS": "GST", "TVQ": "QST", "TVH": "HST", "TVA": "VAT", "IVA": "VAT", "MWST": "VAT"}
    return list(dict.fromkeys(same.get(tax, tax) for tax in re.findall(rf"\b(?:{TAXES}|{'|'.join(same)})\b", name.upper()))) or [key(name)]  # "GST/TPS" is one tax


def line_taxes(line, entry, rates):
    names = line.get("taxes", list(rates))
    require(isinstance(names, list) and all(name in rates for name in names) and len(set(names)) == len(names),
            "Ask the owner which listed taxes apply. Use each name once, or [] for none.")
    codes = [code for name in names for code in letters(name)]
    require(len(codes) == len(set(codes)), f"Two of the taxes on {entry['item']} are the same one. Say which one each line gets with \"taxes\".")
    applied = {code: rates[name] for name in names for code in letters(name)}
    flag, inside = key(entry.get("taxable", "")), {tax for kind, tax, _ in entry.get("tax", ()) if kind == "includes"}
    listed = {k: 0 if key(entry[k]) in NO else applied.get(k.upper()) or -1 if key(entry[k]) in YES else number(entry[k].removesuffix("%"), k)
              for k in TAX_COLUMNS if entry.get(k) and k.upper() not in inside}
    for kind, tax, rate in entry.get("tax", ()):
        if kind == "includes":
            again = [name for name in names if rates[name] and (tax in letters(name) or letters(name) == [key(name)])]
            require(not again, f"{entry['item']} already includes {tax}. Leave {', '.join(again)} off it with \"taxes\". If that's another tax, use its letters, such as PST.")
        else:
            exempt = flag in NO or listed.get(tax.lower()) == 0  # one line without VAT among others with it
            require(tax in applied or exempt, f"{entry['item']} is priced before {tax}. Add {tax} to its taxes, at 0 if it is exempt.")
            require(not rate or tax not in applied or applied[tax] in (0, Decimal(rate)), f"The list says {tax} is {rate}%. Ask the owner which rate is right.")
    for tax, rate in listed.items():
        require(applied.get(tax.upper(), 0) == rate,
                f"Ask the owner to check {tax.upper()} on {entry['item']}. It disagrees with the price list.")
    if re.fullmatch(r"\d+(\.\d+)?\s*%?", said := entry.get("taxable", "")) and said not in YES + NO:  # a Sales tax column with 8.25%
        rate = Decimal(said.removesuffix("%").strip())
        require(sum(applied.values()) == rate, f"The list says {rate}% tax on {entry['item']}. Ask the owner to check the taxes.")
    elif flag:
        require(flag in YES + NO, f"Ask the owner whether {entry['item']} is taxable or exempt.")
        require(any(applied.values()) == (flag in YES) or flag in YES and inside, f"{entry['item']} is {'taxable' if flag in YES else 'exempt'}. Ask the owner to check the taxes.")
    return names


def tier(heading):
    """The quantities a price heading is for: (10, None) for "Qty 10+", (1, 5) for "1-5 packs", else None."""
    many = r"(?:qty|quantity|units?|pcs|pieces|packs?|items?)"
    if m := re.fullmatch(rf"(?:{many}\s*)?(\d+)\s*(?:\+|(?:-|–|to)\s*(\d+))\s*{many}?", heading.casefold()):
        return int(m[1]), m[2] and int(m[2])


def right_tier(row, entries, entry, qty):
    """Stops when the list has another price for this quantity."""
    fits = [e["column"] for e in entries if "column" in e and (t := tier(e["column"])) and t[0] <= qty and (not t[1] or qty <= t[1])]
    best = max(fits, key=lambda c: tier(c)[0], default=None)
    if best or tier(entry.get("column", "")):
        require(entry["column"] == best, f"Row {row}: for {qty} the list's price is under {best or 'another column'}, not {entry['column']}. Set \"column\" on the line.")
    if (only := tier(entry.get("heading", ""))) and not (only[0] <= qty and (not only[1] or qty <= only[1])):
        raise ValueError(f"Row {row}: the list's price under {entry['heading']} isn't for {qty}. Ask the owner for the price.")


def closer(line, table):
    """A row that says the same but for a range this quantity fits, such as "25-49 shirts" for 30 priced as "1-24 shirts"."""
    span = r"(\d+)\s*(?:\+|(?:-|–|to)\s*(\d+))"
    fits = lambda item: (m := re.search(span, item)) and int(m[1]) <= Decimal(line["qty"]) <= int(m[2] or 10**9)
    if re.search(span, line["item"]) and not fits(line["item"]):
        return next((f"{r} is {e['item']}" for r, (e, *_) in table.items() if re.sub(span, "", e["item"]) == re.sub(span, "", line["item"]) and fits(e["item"])), None)


def choose(row, entries, line, column):
    """The price a line uses: the column it names, or else the only one sold by its unit. Never a guess."""
    if "column" not in entries[0]:
        require("column" not in line or "error" in entries[0], f"Row {row} has one price. Leave out \"column\".")
        return entries[0]
    if (named := line.get("column", column)) is not None:
        found = [e for e in entries if isinstance(named, str) and norm(e["column"]) == norm(named)]
        require(found, f"Row {row} has no price under {named}. It has {', '.join(e['column'] for e in entries)}.")
        return found[0]
    fits = [e for e in entries if e["price"].endswith("%") or unit(e["unit"]) == unit(str(line.get("unit", ""))) and key(e["price"]) not in ("na", "n a")]
    require(fits, f"Row {row} has no price per {line.get('unit')}. It has " + ", ".join(f"{e['column']} ({e['unit']})" for e in entries) + ".")
    require(len(fits) == 1, f"Row {row} has prices under {' and '.join(e['column'] for e in fits)}. Choose with \"column\" on the line or the request.")
    return fits[0]


def price_line(line, table, issued, rates, credits, column):
    require(isinstance(line, dict), "Check each line against the example in quote.py.")
    if line.get("ask") is True:
        require(set(line) == {"ask", "item"} and isinstance(line["item"], str) and line["item"].strip(),
                "For an unpriced line give only item and ask: true.")
        return dict(row=None, item=line["item"], status="to be confirmed")
    fields = line.keys() - {"taxes"}
    if "row" in line:
        row = str(line["row"])
        require(row in table, f"Unknown row {row}. Ask the owner which price list row to use.")
        entry = choose(row, table[row], line, column)
        if problem := status(entry, issued):
            current = [r for r, es in table.items() if any(key(e["item"]) == key(entry["item"]) and not status(e) for e in es)]
            hint = "current row " + " or row ".join(current) if current else "a current price"
            message = problem if "error" in entry else f"{problem}. Ask the owner about {hint}."
            raise ValueError(f"Row {row} ({entry['item']}): {message}")
        result = dict(row=row, **{k: entry[k] for k in ("item", "unit", "price", "minimum", "start", "expiry", "column") if k in entry})
        if inside := [tax for kind, tax, _ in entry["tax"] if kind == "includes"]:
            result["includes"] = " and ".join(inside)
        if entry["price"].endswith("%"):
            require(fields - {"column", "price"} == {"row", "of"}, f"Ask the owner which lines row {row} is a percentage of.")
        else:
            require(line.get("ask", False) is False and fields - {"ask", "column", "price"} == {"row", "qty", "unit"}, "Give row, qty, unit and price.")
            require(isinstance(line["unit"], str) and unit(line["unit"]) == unit(entry["unit"]),
                    f"Row {row} is priced per {entry['unit'].removeprefix('per ')}. Ask the owner for the quantity in that unit.")
        seen = str(line.get("price", "")).strip()
        require(seen, f"Row {row} ({entry['item']}): open the list, and add the \"price\" you see there to this line.")
        same = seen[-1] == entry["price"][-1] == "%" and amount(seen[:-1]) and Decimal(money(seen[:-1])) == Decimal(entry["price"][:-1]) or (
            "%" not in seen + entry["price"] and amount(seen) and Decimal(money(seen, signed=True)) == Decimal(entry["price"]))
        require(same, f"Row {row}: the request says {seen}, but this program reads {entry['price']} per {entry['unit']}, from: {entry['read']}. "
                "Look at the row in the list again. If the headings here are wrong, name the right ones in rules.json. If the list has changed, make a new quote.")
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
        if result["row"]:
            right_tier(result["row"], table[result["row"]], entry, qty)
        if least := entry.get("min_qty"):
            require(qty >= least[0], f"Row {result['row']} ({entry['item']}) needs at least {least[0]} {entry['unit']} ({least[1]}).")
        if price < 0:
            require(qty == 1 and result["row"] not in credits, "Ask the owner to confirm the credit. Use it only once, with quantity 1.")
            credits.add(result["row"])
        charge = price if price < 0 else max(price * qty, Decimal(result["minimum"]))
        result.update(qty=str(qty), total=str(cents(charge)))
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
    allowed = "customer lines column discount_percent deposit_percent schedule taxes tax_name tax_rate valid_for_days notes".split()
    require(isinstance(request, dict) and not request.keys() - allowed, "Check the request fields against the example in quote.py.")
    require(all(isinstance(request.get(k, ""), str) for k in ("customer", "notes", "column")), "Use plain text for customer, notes and column.")
    rates = tax_rates(request)
    discount = number(request.get("discount_percent", 0), "the discount percent")
    cap = number(rules.get("max_discount_percent", 0), "the discount limit in rules.json")
    require(discount <= cap, f"Ask the owner for a discount within the {cap}% limit.")
    deposit = number(request.get("deposit_percent", 0), "the deposit percent")
    days = request.get("valid_for_days", 14)
    require(type(days) is int and days >= 0, "Ask the owner how many whole days the quote is valid.")
    until = (date.fromisoformat(issued) + timedelta(days=days)).isoformat()
    require(isinstance(request.get("lines"), list) and request["lines"], "Ask the owner which lines to quote.")
    headed = {norm(name): name for entries in table.values() for e in entries if (name := e.get("column") or e.get("heading"))}
    require("column" not in request or norm(request["column"]) in headed, f"No prices under {request.get('column')}. The list has {', '.join(headed.values())}.")
    credits = set()
    lines = [price_line(line, table, issued, rates, credits, request.get("column")) for line in request["lines"]]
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
        applied = ", ".join(line["taxes"]) or ("" if "includes" in line else "No tax")
        tax_note = "".join(f"<small>{escape(t)}</small>" for t in (
            applied if set(line["taxes"]) != rates.keys() else "", line.get("column"), line.get("includes") and "incl. " + line["includes"]) if t)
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
td:not(:first-child) {{overflow-wrap:break-word}} td:nth-last-child(-n+2):not(:first-child) {{white-space:nowrap}}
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
    # Grok Bot's own Chrome never finishes a plain --print-to-pdf, so this goes through the browser the post maker drives.
    maker = Path(__file__).resolve().parent / "posts" / "render.py"
    try:
        printed = subprocess.run([sys.executable, str(maker), "pdf", str(html), str(pdf)], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        printed = False
    if printed and pdf.is_file() and pdf.stat().st_size:
        return print("Made", pdf)
    pdf.unlink(missing_ok=True)  # half a PDF must never look like a finished one
    print("No PDF this time. To make one, print quote.html from a browser.")


def read(path):
    def unique(pairs):
        fields = dict(pairs)
        require(len(fields) == len(pairs), f"Remove duplicate fields from {path}.")
        return fields

    return json.loads(path.read_text(encoding="utf-8-sig"), parse_float=str, object_pairs_hook=unique)


def main(command, first, second):
    source, path = Path(first), Path(first if command == "lines" else second)
    settings = path.with_name("rules.json")
    rules = read(settings) if settings.exists() else {}
    table, symbol, beside = prices(path, rules)
    if command == "lines":
        search(table, symbol, second)
        return [print(f"Also in the list, row {row}: {text}") for row, text in beside.items() if row not in table]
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
    used = [line["row"] for line in q["lines"] if line.get("row")]
    own = [(row, note) for row in used for e in table[row] for note in (*filter(terms, (e["item"], e.get("notes", ""))), *e.get("asks", ()))]
    fees = {row: e.get("read", e["item"]) for row, (e, *_) in table.items() if row not in used and re.search(FEES, key(e["item"])) and "expired" not in status(e)}
    asks = [f"CHECK: row {row} of the list says \"{text}\". Ask the owner if that counts for this quote." for row, text in dict.fromkeys([*beside.items(), *own, *fees.items()])]
    asks += [f"CHECK: row {line['row']} is {line['item']}, and row {near}. Ask the owner which one goes with {line['qty']}." for line in q["lines"] if line.get("row") and "qty" in line and (near := closer(line, table))]
    if command == "build":
        if not said:
            print("CHECK: the price list doesn't show a currency, so this quote says $. If that's wrong, set currency in rules.json.")
        print(*asks, sep="\n", end="\n" * bool(asks))
        for line in checks:
            print(f"CHECK: not from the price list: {line['item']} at {q['currency']}{line['price']} ({line['agreed']})")
        return write(q, rules, path.parent, source.parent)
    errors = list(differences(saved, q))
    if q["valid_until"] < today or issued > today:
        errors.append("This quote is outside its valid dates. Ask the owner for a new quote.")
    require(not errors, "\n".join(errors))
    print(f"OK, except for {len(checks)} prices to check with the owner" if checks else "OK", *asks, sep="\n")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("lines", "build", "verify"):
        sys.exit(__doc__ + HOW)
    try:
        main(*sys.argv[1:])
    except (ValueError, OSError, csv.Error, zipfile.BadZipFile, ET.ParseError) as error:
        sys.exit(str(error))
    except (KeyError, TypeError, AttributeError, IndexError, OverflowError, DecimalException, StopIteration):
        sys.exit("Check the file format, numbers and required fields against the example in quote.py.")

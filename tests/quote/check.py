#!/usr/bin/env python3
"""check.py [path to quote.py] [--holdout] : price every list in cases/ (or holdout/) and score the quote tool.

Each case folder holds a price list, rules.json naming its columns, one request and want.json with the
total worked out by hand. want.json may also list requests that must be refused, if need be with other
rules ("rules", or false for none) or another price list ("list"), the price column each line must say
it used, what the owner has to be asked about ("checks"), and more lists that must simply work ("also").
Per case:
  the request   +1 if the total, the columns and verify are all right, -2 if a quote comes out with a wrong total
  each refusal  +1 if refused for the stated reason, -2 if a quote comes out anyway
  no rules.json +1 if `lines` reads the list, or says how to name its columns in rules.json and shows the headings
The last line is the score: right answers minus twice the wrong ones. Only Python's own library.
"""
import json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
args = [a for a in sys.argv[1:] if a != "--holdout"]
TOOL = Path(args[0]).resolve() if args else HERE.parent.parent / "tools" / "quote.py"
FOLDER = HERE / ("holdout" if "--holdout" in sys.argv else "cases")


def run(*argv, today):
    env = dict(os.environ, QUOTE_DATE=today, CHROME=shutil.which("false") or "/usr/bin/false")
    return subprocess.run([sys.executable, str(TOOL), *map(str, argv)], capture_output=True, text=True, env=env, timeout=60)


def headings(rules):
    """Every heading the first table's item and price name, which a helpful refusal has to show."""
    spec = rules["columns"][0] if isinstance(rules["columns"], list) else rules["columns"]
    item, price = spec["item"], spec["price"]
    return ([item] if isinstance(item, str) else list(item)) + ([price] if isinstance(price, str) else list(price))


def build(case, work, request, rules, text=None):
    """Build `request` in a fresh folder beside a copy of the list, or a list with this text. Returns the process and the quote folder."""
    listing = Path("price-list.csv") if text else next(case.glob("price-list.*"))
    (work / listing.name).write_text(text, encoding="utf-8") if text else shutil.copy(listing, work / listing.name)
    if rules:
        (work / "rules.json").write_text(json.dumps(rules), encoding="utf-8")
    out = work / "out"
    out.mkdir()
    (out / "request.json").write_text(json.dumps(request), encoding="utf-8")
    return run("build", out / "request.json", work / listing.name, today=json.loads((case / "want.json").read_text())["today"]), out


def score_case(case):
    want = json.loads((case / "want.json").read_text(encoding="utf-8"))
    rules = json.loads((case / "rules.json").read_text(encoding="utf-8"))
    results = []  # (kind, verdict, note) with verdict "right", "wrong" or "miss"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "main"
        work.mkdir()
        made, out = build(case, work, json.loads((case / "request.json").read_text(encoding="utf-8")), rules)
        if "Traceback" in made.stderr:
            results.append(("request", "miss", "crashed: " + made.stderr.strip().splitlines()[-1]))
        elif made.returncode:
            results.append(("request", "miss", "refused: " + made.stderr.strip()[:300]))
        else:
            q = json.loads((out / "quote.json").read_text(encoding="utf-8"))
            html = (out / "quote.html").read_text(encoding="utf-8")
            if Decimal(q.get("total", "-1")) != Decimal(want["total"]):
                results.append(("request", "wrong", f"total {q.get('total')} but {want['total']} by hand"))
            else:
                problems = []
                used = [line.get("column") for line in q["lines"]]
                if "columns" in want and used != want["columns"]:
                    problems.append(f"columns {used} but want {want['columns']}")
                problems += [f"the quote does not say {c!r}" for c in {c for c in used if c} if c not in html]
                problems += [f"nobody is asked about {c!r}" for c in want.get("checks", []) if c not in made.stdout]
                verify = run("verify", out / "quote.json", work / next(case.glob("price-list.*")).name, today=want["today"])
                if verify.returncode or not verify.stdout.startswith("OK"):
                    problems.append("verify: " + (verify.stdout + verify.stderr).strip()[:200])
                results.append(("request", "miss" if problems else "right", "; ".join(problems) or want["total"]))
        for k, more in enumerate(want.get("also", [])):
            work = Path(tmp) / f"also{k}"
            work.mkdir()
            made, out = build(case, work, more["request"], more.get("rules", rules), more["list"])
            q = json.loads((out / "quote.json").read_text(encoding="utf-8")) if not made.returncode else {}
            right = (q.get("total"), q.get("currency")) == (more["total"], more["currency"]) and all(c in made.stdout for c in more.get("checks", []))
            results.append(("request", "right" if right else "wrong" if q else "miss", f"{more['why']}: {q.get('currency')}{q.get('total')} {made.stderr.strip()[:200]}"))
        for k, refusal in enumerate(want.get("refusals", [])):
            work = Path(tmp) / f"refusal{k}"
            work.mkdir()
            made, out = build(case, work, refusal["request"], refusal.get("rules", rules), refusal.get("list"))
            said = made.stderr.casefold()
            if not made.returncode:
                results.append(("refusal", "wrong", f"{refusal['why']}: quoted {json.loads((out / 'quote.json').read_text()).get('total')}"))
            elif "Traceback" in made.stderr or list(out.glob("quote.*")):
                results.append(("refusal", "miss", f"{refusal['why']}: crashed or left files"))
            else:
                missing = [s for s in refusal["says"] if s.casefold() not in said]
                results.append(("refusal", "miss" if missing else "right",
                                f"{refusal['why']}: " + (f"does not say {missing}: {made.stderr.strip()[:200]}" if missing else "refused")))
        work = Path(tmp) / "bare"
        work.mkdir()
        listing = next(case.glob("price-list.*"))
        shutil.copy(listing, work / listing.name)
        bare = run("lines", work / listing.name, "", today=want["today"])
        told = (bare.stdout + bare.stderr).casefold()
        missing = [h for h in headings(rules) if h.casefold() not in told]
        helpful = not bare.returncode or ("rules.json" in told and not missing and "Traceback" not in bare.stderr)
        results.append(("no rules", "right" if helpful else "miss",
                        "read" if not bare.returncode else "explained" if helpful else f"unhelpful: {bare.stderr.strip()[:200]}"))
    return case.name, results


def main():
    cases = sorted(p for p in FOLDER.iterdir() if (p / "want.json").exists())
    assert cases, f"no cases in {FOLDER}"
    with ThreadPoolExecutor(8) as pool:
        scored = list(pool.map(score_case, cases))
    tally = {}
    for name, results in scored:
        for kind, verdict, note in results:
            tally[kind, verdict] = tally.get((kind, verdict), 0) + 1
            print(f"{verdict:5} {name:12} {kind:8} {note}")
    for kind in ("request", "refusal", "no rules"):
        print(f"{kind}: {tally.get((kind, 'right'), 0)} right, {tally.get((kind, 'wrong'), 0)} wrong, {tally.get((kind, 'miss'), 0)} missed")
    right = sum(n for (kind, verdict), n in tally.items() if verdict == "right")
    wrong = sum(n for (kind, verdict), n in tally.items() if verdict == "wrong")
    print(f"requests alone: {tally.get(('request', 'right'), 0) - 2 * tally.get(('request', 'wrong'), 0)} of {sum(n for (k, _), n in tally.items() if k == 'request')}")
    print(f"score (right - 2 x wrong, out of {sum(map(len, (r for _, r in scored)))}):")
    print(right - 2 * wrong)


if __name__ == "__main__":
    main()

"""Check a table of sales signals and write down which are good, bad or not sure.

    python checker.py examples.csv results.csv --no-ai      free, code checks only
    python checker.py examples.csv results.csv              needs ANTHROPIC_API_KEY
"""

import argparse
import csv
import hashlib
import json
import os
import re
import sys
from datetime import date

import settings
from ask_claude import Claude, NoAI, OverBudget, SetupProblem
from gates import MENTIONS_ZIP, check, read_date

NEEDED = ["company", "type", "event", "event_date", "source_url", "source_text",
          "on_zip_customer_page", "zip_checked_on", "zip_search_text"]
PERSON = ["person_mark", "person_note"]     # Only a person writes in these two columns.
COLUMNS = ["id", "company", "type", "event", "source_url", "date_used", "answer", "reason", "stopped_at",
           "proof", "gate_1", "gate_2", "gate_3", "gate_4", "gate_5", "zip_checked_on", "cost_usd",
           "checked_as_of", "model", "rules_version", "input_code", *PERSON]


def plain(text):
    return " ".join(re.sub(r"[\W_]+", " ", text.casefold()).split())


def company_name(signal):
    """Example Foods, Inc. and EXAMPLE FOODS are the same company."""
    return re.sub(r"( (inc|incorporated|corp|corporation|co|company|llc|ltd|plc))+$", "", plain(signal["company"]))


def signal_id(signal):
    """Made from the company, the type and the event, not from the tool that found it."""
    parts = [company_name(signal), plain(signal["type"]), plain(signal["event"])]
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:12]


def input_code(signal):
    return hashlib.sha256(json.dumps([signal[c] for c in NEEDED]).encode()).hexdigest()[:12]


def read_table(path):
    csv.field_size_limit(10_000_000)
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            return [{k: v or "" for k, v in row.items() if k} for row in csv.DictReader(file)]
    except (OSError, UnicodeError, csv.Error) as error:
        raise SetupProblem(f"Can't read {path}. Save it as a CSV (UTF-8) file. {error}") from error


def read_results(path):
    if not os.path.exists(path):
        return {}
    rows = read_table(path)
    if rows and not set(COLUMNS) <= set(rows[0]):
        raise SetupProblem(f"{path} was not made by this version of the checker. Use a new file name.")
    if any(not re.fullmatch(r"\d{4}-\d\d-\d\d", row["checked_as_of"]) for row in rows):
        raise SetupProblem(f"The dates in {path} were changed, probably by a spreadsheet program. Use a new file name.")
    return {row["id"]: row for row in rows}


def read_signals(path):
    rows = read_table(path)
    if rows:
        missing = [c for c in NEEDED if c not in rows[0]]
        if missing:
            raise SetupProblem(f"These columns are missing: {', '.join(missing)}")
    return rows


def share_zip_evidence(signals):
    """If one row shows that a company uses Zip, it counts for every signal about that company."""
    groups = {}
    for signal in signals:
        groups.setdefault(company_name(signal) or id(signal), []).append(signal)
    shared = []
    for signal in signals:
        rows = groups[company_name(signal) or id(signal)]
        texts = [page for r in rows for page in r["zip_search_text"].split(settings.PAGE_BREAK)]
        texts += [r["source_text"] for r in rows if MENTIONS_ZIP.search(r["source_text"])]
        flags = [r["on_zip_customer_page"].strip().casefold() for r in rows]
        shared.append({**signal,
                       "zip_search_text": settings.PAGE_BREAK.join(dict.fromkeys(t for t in texts if t.strip())),
                       "zip_checked_on": max((r["zip_checked_on"].strip() for r in rows if read_date(r["zip_checked_on"])),
                                             default=signal["zip_checked_on"]),
                       "on_zip_customer_page": next((f for f in ("yes", "no") if f in flags),
                                                    signal["on_zip_customer_page"])})
    return shared


def remove_repeats(signals):
    """Keep one row for each event: one with source text, then the most boxes filled in, then the oldest date."""
    best = {}
    for signal in share_zip_evidence(signals):
        dates = read_date(signal["event_date"])
        rank = (not signal["source_text"].strip(), -sum(bool(signal[c].strip()) for c in NEEDED),
                dates[0] if dates else date.max)
        key = signal_id(signal)
        if key not in best or rank < best[key][0]:
            best[key] = (rank, signal)
    return {key: signal for key, (_, signal) in best.items()}


def safe_cell(value):
    """Text from a web page must not run as a formula in a spreadsheet."""
    value = str(value)
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def save(path, rows):
    """Write to a second file first, so a crash can't damage the results."""
    try:
        write_table(path + ".tmp", rows)
        os.replace(path + ".tmp", path)
    except OSError as error:
        raise SetupProblem(f"Can't save {path}. Is it open in another program? {error}") from error


def write_table(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, COLUMNS)
        writer.writeheader()
        for row in rows.values():
            writer.writerow({c: row.get(c, "") if c in PERSON else safe_cell(row.get(c, "")) for c in COLUMNS})


def run(signals, results, ai, today, save_now=lambda: None):
    """Check every signal. "results" is updated in place, so a second run updates the same rows."""
    unique = remove_repeats(signals)
    count = {"came in": len(signals), "repeats": len(signals) - len(unique), "good": 0, "bad": 0,
             "not sure": 0, "not checked": 0, "reused from last run": 0}
    # New signals go first, then the ones checked longest ago, so a spending limit does not skip the same ones.
    waiting = sorted(unique.items(), key=lambda item: results.get(item[0], {}).get("checked_as_of", ""))
    while waiting:
        key, signal = waiting[0]
        old = results.get(key, {})
        same = (signal_code := input_code(signal), settings.rules_version(), ai.model, today.isoformat())
        if old.get("answer") in ("good", "bad") and same == tuple(
                old.get(c) for c in ("input_code", "rules_version", "model", "checked_as_of")):
            count["reused from last run"] += 1
            count[old["answer"]] += 1
            waiting.pop(0)
            continue
        before = ai.spent
        try:
            found = check(signal, ai, today)
        except OverBudget:
            count["not checked"] = len(waiting)
            break
        results[key] = {
            "id": key, "company": signal["company"], "type": signal["type"], "event": signal["event"],
            "source_url": signal["source_url"], "date_used": found["date_used"], "answer": found["answer"],
            "reason": found["reason"], "stopped_at": found["stopped_at"], "proof": " | ".join(found["proof"]),
            **{f"gate_{n}": found["gates"].get(n, "") for n in range(1, 6)},
            "zip_checked_on": signal["zip_checked_on"], "cost_usd": f"{ai.spent - before:.6f}",
            "checked_as_of": today.isoformat(), "model": ai.model, "rules_version": settings.rules_version(),
            "input_code": signal_code, **{c: old.get(c, "") for c in PERSON},
        }
        count[found["answer"]] += 1
        waiting.pop(0)
        save_now()
    return count


def main():
    parser = argparse.ArgumentParser(description="Check sales signals.")
    parser.add_argument("signals", help="table to read (.csv)")
    parser.add_argument("results", help="table to write (.csv)")
    parser.add_argument("--no-ai", action="store_true", help="run only the free code checks")
    parser.add_argument("--model", default=settings.MODEL)
    parser.add_argument("--budget", type=float, default=1.00, help="most US dollars to spend in one run")
    parser.add_argument("--as-of", default=date.today().isoformat(), help="count days from this date, YYYY-MM-DD")
    options = parser.parse_args()

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", options.as_of) or not read_date(options.as_of):
        parser.error("--as-of must look like 2026-12-27")
    if os.path.abspath(options.signals) == os.path.abspath(options.results):
        parser.error("The results need their own file, or your signals would be overwritten")
    try:
        signals = read_signals(options.signals)
        if not options.no_ai and not os.environ.get("ANTHROPIC_API_KEY"):
            raise SetupProblem("ANTHROPIC_API_KEY is not set. Set it, or use --no-ai for the free checks.")
        ai = NoAI() if options.no_ai else Claude(options.model, options.budget)
        results = read_results(options.results)
        if options.no_ai and any(row["model"] != ai.model for row in results.values()):
            raise SetupProblem("That file holds answers from Claude. Use another file name with --no-ai.")
        count = run(signals, results, ai, date.fromisoformat(options.as_of),
                    save_now=lambda: save(options.results, results))
    except SetupProblem as problem:
        sys.exit(f"Stopped: {problem}")

    for name, number in count.items():
        print(f"{name:>22}: {number}")
    print(f"{'cost':>22}: ${ai.spent:.4f}")
    if not signals:
        sys.exit("WARNING: no signals came in. Check the tool that collects them.")
    if ai.failed:
        print(f"WARNING: Claude gave no usable answer {ai.failed} times. Those signals are \"not sure\".")
    if count["not checked"]:
        sys.exit("WARNING: the spending limit stopped this run. Run it again to check the rest.")
    if ai.failed:
        sys.exit(1)


if __name__ == "__main__":
    main()

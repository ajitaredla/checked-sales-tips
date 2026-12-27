"""Compare the checker and the simple rules with the marks a person made.

    python compare.py examples.csv results.csv

The signals table needs one more column, my_mark, with "good" or "bad".
"""

import sys
from datetime import date

import settings
import simple_rules
from ask_claude import SetupProblem
from checker import company_name, input_code, read_results, read_signals, remove_repeats


def share(part, whole):
    return f"{part} of {whole}" + (f" ({part / whole:.0%})" if whole else "")


def compare(signals, results):
    unique = remove_repeats(signals)
    marked = {k: s for k, s in unique.items() if s.get("my_mark", "").strip().casefold() in ("good", "bad")}
    rows = []
    for key, signal in marked.items():
        result = results.get(key)
        if not result:
            raise SetupProblem(f"Not checked yet: {signal['company']}, {signal['event']}. Run checker.py first.")
        if (result["input_code"], result["rules_version"]) != (input_code(signal), settings.rules_version()):
            raise SetupProblem(f"Out of date: {signal['company']}, {signal['event']}. Run checker.py again.")
        # Both sides get the same date. A tool's date for a public plan is not used by either one.
        event_date = result["date_used"] or ("" if signal["type"] == "public_plan" else signal["event_date"])
        rows.append({
            "name": f"{signal['company']}: {signal['event']}",
            "good": signal["my_mark"].strip().casefold() == "good",
            "checker": result["answer"] == "good",
            "simple rules": simple_rules.keep(signal, event_date, date.fromisoformat(result["checked_as_of"])),
            "company": company_name(signal),
            "run": (result["model"], result["checked_as_of"]),
            "cost": float(result["cost_usd"]),
            "why": f"{result['answer']}: {result['reason']}",
        })
    if len({r["run"] for r in rows}) > 1:
        raise SetupProblem("These results mix different dates or AI models. Check all signals in one go.")
    return rows, len(unique) - len(marked)


def score(rows, who):
    kept = [r for r in rows if r[who]]
    good = [r for r in rows if r["good"]]
    return {"kept": len(kept), "good": len(good), "kept and good": sum(r["good"] for r in kept),
            "bad let through": sum(not r["good"] for r in kept)}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        rows, unmarked = compare(read_signals(sys.argv[1]), read_results(sys.argv[2]))
    except SetupProblem as problem:
        sys.exit(f"Stopped: {problem}")
    good = sum(r["good"] for r in rows)
    print(f"{len(rows)} marked signals, {good} good. Left out, no mark: {unmarked}.")
    print(f"{len({r['company'] for r in rows})} companies, {len({r['company'] for r in rows if r['good']})} "
          f"with a good signal. AI cost: ${sum(r['cost'] for r in rows):.4f}.")
    if len(rows) < 50 or good < 20:
        print("Too few to judge: my test needs at least 50 signals and 20 good ones.")
    print()
    for who in ("checker", "simple rules"):
        s = score(rows, who)
        print(who.capitalize())
        print("  Kept signals that are good:", share(s["kept and good"], s["kept"]))
        print("  Good signals that were kept:", share(s["kept and good"], s["good"]))
        print("  Bad signals let through:", s["bad let through"], "\n")
    print("Every checker mistake:")
    mistakes = [r for r in rows if r["checker"] != r["good"]]
    for r in mistakes:
        print(f"  {r['name']} | my mark: {'good' if r['good'] else 'bad'} | checker: {r['why']}")
    if not mistakes:
        print("  none")


if __name__ == "__main__":
    main()

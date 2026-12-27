"""Free tests. They use a pretend Claude, so they need no key and no internet."""

from datetime import date
from types import SimpleNamespace

import pytest

import checker
import compare
import gates
import settings
import simple_rules
from ask_claude import Claude, CouldNotAnswer, NoAI, OverBudget, SetupProblem

TODAY = date(2026, 12, 27)
TEXT = "Procurement Systems Lead. You will choose our new buying platform for software and services."


class PretendAI:
    """Gives the answers I hand it, in order, and remembers what it was shown."""
    model = "pretend"

    def __init__(self, *answers):
        self.answers = list(answers)
        self.seen = []
        self.spent = 0.0
        self.failed = 0

    def ask(self, question, text, form):
        self.seen.append((question, text))
        self.spent += 0.01
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


def yes(proof="choose our new buying platform"):
    return {"answer": "yes", "proof": proof, "reason": "It says so."}


NO = {"answer": "no", "proof": "", "reason": "It does not."}
CANNOT_TELL = {"answer": "cannot_tell", "proof": "", "reason": "It is not clear."}


def signal(**changes):
    row = {"company": "Example Foods", "type": "job_ad", "event": "Procurement Systems Lead",
           "event_date": "2026-12-15", "source_url": "https://example.com/job", "source_text": TEXT,
           "on_zip_customer_page": "no", "zip_checked_on": "2026-12-26", "zip_search_text": "", "my_mark": "good"}
    return {**row, **changes}


def answer(row, *answers):
    result = gates.check(row, PretendAI(*answers), TODAY)
    return result["answer"], result["stopped_at"]


# ---------- the gates ----------

def test_a_good_signal_passes_all_five():
    result = gates.check(signal(), PretendAI(yes(), yes()), TODAY)
    assert result["answer"] == "good"
    assert len(result["gates"]) == 5 and len(result["proof"]) == 2


@pytest.mark.parametrize("changes, expected", [
    ({"source_url": ""}, ("bad", 1)),
    ({"source_text": " "}, ("not sure", 1)),
    ({"event_date": "last week"}, ("not sure", 1)),
    ({"event_date": "2026-09-27"}, ("bad", 2)),               # 91 days ago
    ({"event_date": "2027-01-05"}, ("not sure", 2)),
    ({"on_zip_customer_page": "yes"}, ("bad", 3)),
    ({"on_zip_customer_page": ""}, ("not sure", 3)),
    ({"zip_checked_on": ""}, ("not sure", 3)),                # nobody looked, so silence is not proof
    ({"type": "funding"}, ("not sure", "")),
])
def test_code_stops_it_without_paying_for_ai(changes, expected):
    ai = PretendAI()
    result = gates.check(signal(**changes), ai, TODAY)
    assert (result["answer"], result["stopped_at"]) == expected
    assert ai.seen == []


@pytest.mark.parametrize("kind, when, expected", [
    ("job_ad", "2026-09-28", "good"), ("job_ad", "2026-09-27", "bad"),
    ("new_leader", "2025-12-27", "good"), ("new_leader", "2025-12-26", "bad"),
    ("new_leader", "2026-01", "good"), ("new_leader", "2025-11", "bad"),
    ("new_leader", "2025-12", "not sure"),                    # part of December 2025 is too old
    ("new_leader", "2026-12", "good"),
])
def test_the_edges_of_recent(kind, when, expected):
    assert answer(signal(type=kind, event_date=when), yes(), yes())[0] == expected


def test_twelve_months_before_february_29():
    assert gates.oldest_allowed("new_leader", date(2028, 2, 29)) == date(2027, 2, 28)


def test_a_news_date_from_a_tool_is_not_trusted():
    row = signal(type="public_plan", event_date="2026-12-16", source_text="March 3, 2026. " + TEXT)
    found = {"date": "2026-03-03", "proof": "March 3, 2026", "reason": ""}
    assert answer(row, found) == ("bad", 2)


@pytest.mark.parametrize("found, expected", [
    ({"date": "", "proof": "", "reason": ""}, ("bad", 1)),
    ({"date": "2026-12-20", "proof": "December 20, 2026", "reason": ""}, ("not sure", 1)),   # made-up proof
    ({"date": "2026-12-01", "proof": "December 10, 2026", "reason": ""}, ("not sure", 1)),   # wrong day
    ({"date": "2026-13-45", "proof": "December 10, 2026", "reason": ""}, ("not sure", 1)),
])
def test_a_date_found_by_ai_is_checked(found, expected):
    row = signal(event_date="", source_text="Posted December 10, 2026. " + TEXT)
    assert answer(row, found) == expected


def test_a_cut_off_day_is_not_proof():
    row = signal(event_date="", source_text="Posted 11 December 2026. " + TEXT)
    assert answer(row, {"date": "2026-12-01", "proof": "1 December 2026", "reason": ""}) == ("not sure", 1)


@pytest.mark.parametrize("value, proof, expected", [
    ("2026-05", "May 2026 - Present", True), ("2026-12-10", "2026-12-10", True),
    ("2026-09-05", "Sept. 5, 2026", True), ("2026-12-10", "10/12/2026", False),
    ("2026-12-25", "12/25/2026", True), ("2026-12-10", "December 10", False),
    ("2026-12-10", "10 December 2026", True), ("2026-12-12", "May 12, 2026", False),
    ("2026-12-18", "November 18, 2026. Page updated December 20, 2026", False),
    ("2026-12", "May 12, 2026", False), ("2026-12-01", "December 11, 2026", False),
])
def test_what_counts_as_proof_of_a_date(value, proof, expected):
    assert gates.date_is_in(value, proof) is expected


def test_zip_code_does_not_mean_zip():
    row = signal(zip_search_text="Enter your zip code.")
    assert answer(row, NO, yes(), yes())[0] == "good"


def test_a_company_that_uses_zip_is_bad():
    row = signal(zip_search_text="You will run our intake process in Zip.")
    assert answer(row, yes("our intake process in Zip")) == ("bad", 3)
    assert answer(row, CANNOT_TELL) == ("not sure", 3)


def test_ai_answers_become_the_right_result():
    assert answer(signal(), NO) == ("bad", 4)
    assert answer(signal(), CANNOT_TELL) == ("not sure", 4)
    assert answer(signal(), yes(), NO) == ("bad", 5)
    assert answer(signal(), CouldNotAnswer("down")) == ("not sure", 4)


def test_made_up_proof_is_never_good():
    assert answer(signal(), yes("we love procurement")) == ("not sure", 4)
    assert answer(signal(), yes("")) == ("not sure", 4)


def test_proof_may_differ_only_in_spaces_quotes_and_capitals():
    assert gates.proof_is_real("the company\u2019s  New plan", "The company's new\nplan is here")
    assert not gates.proof_is_real("the company's old plan", "The company's new plan is here")
    assert not gates.proof_is_real("pany's new plan", "The company's new plan is here")     # part of a word
    assert not gates.proof_is_real("new plan", "The company's new plan is here")            # too short


def test_a_very_long_page_is_not_cut_silently():
    assert answer(signal(source_text="x" * (settings.MAX_CHARS + 1))) == ("not sure", 4)


def test_ai_never_sees_my_mark():
    ai = PretendAI(yes(), yes())
    gates.check(signal(my_mark="SECRET"), ai, TODAY)
    assert "SECRET" not in str(ai.seen)


# ---------- a whole run ----------

def test_two_tools_one_event():
    rows = [signal(source_text=""), signal(company="EXAMPLE FOODS, Inc.")]
    unique = checker.remove_repeats(rows)
    assert len(unique) == 1 and next(iter(unique.values()))["source_text"] == TEXT


def test_a_repeat_keeps_the_original_posting_date():
    rows = [signal(), signal(event_date="2026-06-01")]
    assert next(iter(checker.remove_repeats(rows).values()))["event_date"] == "2026-06-01"


@pytest.mark.parametrize("evidence", [
    {"zip_search_text": "We run our intake in Zip."}, {"source_text": TEXT + " We run our intake in Zip."},
    {"on_zip_customer_page": "yes"},
])
def test_zip_use_on_one_row_counts_for_the_whole_company(evidence):
    rows = [signal(event="Dana Roe, CPO", type="new_leader"), signal(company="Example Foods Inc.", **evidence)]
    zip_yes = yes("We run our intake in Zip.")
    count = checker.run(rows, {}, PretendAI(zip_yes, zip_yes), TODAY)
    assert count["bad"] == 2


def test_each_page_about_zip_is_read_on_its_own():
    page = "Enter your zip code. " + "x " * 20_000
    rows = [signal(event=f"Job {n}", zip_search_text=f"{n} {page}") for n in range(4)]
    ready = list(checker.remove_repeats(rows).values())[0]
    assert answer(ready, NO, NO, NO, NO, yes(), yes())[0] == "good"
    assert answer(ready, CANNOT_TELL, CouldNotAnswer("down"), yes("Enter your zip code.")) == ("bad", 3)
    assert answer(ready, NO, CANNOT_TELL, NO, NO) == ("not sure", 3)


def test_a_row_with_text_beats_a_row_without():
    rows = [signal(source_text=""), signal(event_date="")]
    assert next(iter(checker.remove_repeats(rows).values()))["source_text"] == TEXT


def test_rows_without_a_company_are_not_mixed():
    rows = [signal(company="", event="A", on_zip_customer_page="yes"), signal(company="", event="B")]
    ready = list(checker.remove_repeats(rows).values())
    assert ready[1]["on_zip_customer_page"] == "no" and answer(ready[1])[0] == "not sure"


def test_waiting_signals_go_first_next_time():
    rows, results = [signal(event=f"Job {n}") for n in range(3)], {}
    checker.run(rows, results, PretendAI(CANNOT_TELL, OverBudget()), TODAY)
    checker.run(rows, results, PretendAI(CANNOT_TELL, CANNOT_TELL, OverBudget()), TODAY)
    assert len(results) == 3


def test_a_second_run_adds_nothing_pays_nothing_and_keeps_my_mark(tmp_path):
    path, results = str(tmp_path / "r.csv"), {}
    checker.run([signal()], results, PretendAI(yes(), yes()), TODAY)
    next(iter(results.values()))["person_mark"] = "wrong"
    checker.save(path, results)
    again = {r["id"]: r for r in checker.read_table(path)}
    ai = PretendAI()
    count = checker.run([signal()], again, ai, TODAY)
    assert len(again) == 1 and ai.seen == [] and count["reused from last run"] == 1
    # A changed signal is checked again, and my mark still stays.
    checker.run([signal(source_text=TEXT + " Apply now.")], again, PretendAI(NO), TODAY)
    row = next(iter(again.values()))
    assert row["answer"] == "bad" and row["person_mark"] == "wrong"


def test_the_spending_limit_stops_the_run():
    rows = [signal(event=f"Job {n}") for n in range(3)]
    results = {}
    count = checker.run(rows, results, PretendAI(yes(), yes(), OverBudget()), TODAY)
    assert count["good"] == 1 and count["not checked"] == 2 and len(results) == 1


def test_no_ai_never_says_good():
    count = checker.run([signal()], {}, NoAI(), TODAY)
    assert count["not sure"] == 1 and count["good"] == 0


def test_web_text_cannot_become_a_formula(tmp_path):
    path = str(tmp_path / "r.csv")
    checker.save(path, {"1": {"id": "1", "reason": "=HYPERLINK(1)"}})
    assert checker.read_table(path)[0]["reason"] == "'=HYPERLINK(1)"


def test_bad_files_get_a_clear_message(tmp_path):
    path = tmp_path / "s.csv"
    path.write_bytes(b"company\n\xff\xfe")
    with pytest.raises(SetupProblem, match="UTF-8"):
        checker.read_signals(str(path))
    path.write_text("name\nA\n")
    with pytest.raises(SetupProblem, match="new file name"):
        checker.read_results(str(path))
    with pytest.raises(SetupProblem):
        checker.read_signals(str(tmp_path / "missing.csv"))


def test_dates_changed_by_a_spreadsheet(tmp_path):
    path, results = str(tmp_path / "r.csv"), {}
    checker.run([signal()], results, PretendAI(yes(), yes()), TODAY)
    next(iter(results.values()))["checked_as_of"] = "12/27/2026"
    checker.save(path, results)
    with pytest.raises(SetupProblem, match="spreadsheet"):
        checker.read_results(path)


def test_missing_columns_are_named(tmp_path):
    path = tmp_path / "s.csv"
    path.write_text("company,type\nA,job_ad\n")
    with pytest.raises(SetupProblem, match="event_date"):
        checker.read_signals(str(path))


# ---------- the part that talks to Claude ----------

def claude(reply=None, budget=1.0, error=None):
    sent = []

    def create(**request):
        sent.append(request)
        if error:
            raise error
        return reply
    return Claude(settings.MODEL, budget, SimpleNamespace(messages=SimpleNamespace(create=create))), sent


def reply(text, stop="end_turn"):
    return SimpleNamespace(stop_reason=stop, content=[SimpleNamespace(type="text", text=text)],
                           usage=SimpleNamespace(input_tokens=1_000_000, output_tokens=1_000_000))


def test_claude_answer_and_cost():
    ai, sent = claude(reply('{"answer": "no", "proof": "", "reason": "x"}'))
    assert ai.ask("q", "t", settings.ANSWER_FORM)["answer"] == "no"
    assert ai.spent == pytest.approx(0.60)
    assert "tools" not in sent[0]


@pytest.mark.parametrize("bad", [
    reply("{}"), reply("not json"), reply('{"answer": "maybe", "proof": "", "reason": ""}'),
    reply('{"answer": "yes", "proof": "", "reason": ""}', stop="max_tokens"), reply("{}", stop="refusal"),
])
def test_a_broken_answer_is_not_an_answer(bad):
    ai, _ = claude(bad)
    with pytest.raises(CouldNotAnswer):
        ai.ask("q", "t", settings.ANSWER_FORM)
    assert ai.spent > 0       # it still cost money
    assert ai.failed == 1     # and the run gives a warning


def test_over_budget_asks_nothing():
    ai, sent = claude(budget=0.0001)
    with pytest.raises(OverBudget):
        ai.ask("q", "t", settings.ANSWER_FORM)
    assert sent == []


def test_unknown_model_has_no_price():
    with pytest.raises(SetupProblem):
        Claude("mystery-model", 1.0, client=object())


# ---------- simple rules and the comparison ----------

def test_simple_rules():
    assert simple_rules.keep(signal(), "2026-12-15", TODAY)
    assert simple_rules.keep(signal(type="new_leader", event="Dana Roe, CPO"), "2026-12", TODAY)
    assert not simple_rules.keep(signal(event="Office Manager"), "2026-12-15", TODAY)
    assert not simple_rules.keep(signal(), "", TODAY)
    assert not simple_rules.keep(signal(on_zip_customer_page="yes"), "2026-12-15", TODAY)


def test_compare_counts_both_kinds_of_mistake():
    rows = [signal(event="Procurement Systems Lead"), signal(event="Procurement Tools Lead", my_mark="bad"),
            signal(event="Procurement Platform Lead"), signal(event="No mark", my_mark="")]
    results = {}
    checker.run(rows, results, PretendAI(yes(), yes(), yes(), yes(), NO, NO), TODAY)
    lines, unmarked = compare.compare(rows, results)
    assert unmarked == 1
    assert compare.score(lines, "checker") == {"kept": 2, "good": 2, "kept and good": 1, "bad let through": 1}


def test_the_examples_table_is_ready():
    rows = checker.read_signals("examples.csv")
    assert len(rows) == 17 and len(checker.remove_repeats(rows)) == 16


def test_compare_refuses_old_results(monkeypatch):
    results = {}
    checker.run([signal()], results, PretendAI(yes(), yes()), TODAY)
    with pytest.raises(SetupProblem, match="Out of date"):
        compare.compare([signal(source_text=TEXT + " New words.")], results)
    monkeypatch.setattr(settings, "ZIP_USE", "changed")
    with pytest.raises(SetupProblem, match="Out of date"):
        compare.compare([signal()], results)


def test_both_sides_refuse_a_tool_date_for_a_plan():
    row = signal(type="public_plan", event="New procurement plan", event_date="2026-12-16", my_mark="bad")
    results = {}
    checker.run([row], results, PretendAI({"date": "", "proof": "", "reason": ""}), TODAY)
    lines, _ = compare.compare([row], results)
    assert not lines[0]["checker"] and not lines[0]["simple rules"]

"""The five gates. One signal goes in. Good, bad or not sure comes out, with the reason."""

import calendar
import re
from datetime import date, timedelta

import settings
from ask_claude import CouldNotAnswer

GOOD, BAD, NOT_SURE = "good", "bad", "not sure"
MENTIONS_ZIP = re.compile(r"\bzip(hq)?\b", re.IGNORECASE)


class Stop(Exception):
    """The signal stops at this gate."""

    def __init__(self, answer, reason):
        self.answer = answer
        self.reason = reason


# ---------- small helpers ----------

def tidy(text):
    """Make two copies of the same words look the same: spaces, quote marks, dashes and capitals."""
    for old, new in {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
                     "\u2013": "-", "\u2014": "-", "\u00a0": " "}.items():
        text = text.replace(old, new)
    return " ".join(text.split()).casefold()


def is_in(words, text):
    """True if these exact words are in the text, as whole words."""
    return bool(words.strip()) and bool(re.search(rf"(?<!\w){re.escape(tidy(words))}(?!\w)", tidy(text)))


def proof_is_real(proof, text):
    """The AI's proof must be in the saved text, and at least three words long."""
    return len(proof.split()) >= 3 and is_in(proof, text)


def read_date(value):
    """Turn a date into (first day, last day). "2026-05" means any day in May 2026."""
    value = value.strip()
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            day = date.fromisoformat(value)
            return day, day
        if re.fullmatch(r"\d{4}-\d{2}", value):
            year, month = map(int, value.split("-"))
            return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])
    except ValueError:
        pass
    return None


def date_is_in(value, proof):
    """The date the AI gave must be written in the words it copied, as one date with its year."""
    first, last = read_date(value)
    year, month, day = first.year, first.month, first.day
    names = [calendar.month_name[month].casefold(), calendar.month_abbr[month].casefold()]
    name = "(?:" + "|".join(names + ["sept"] * (month == 9)) + r")\.?"
    if first != last:
        ways = [rf"{name},? {year}", rf"{year}-{month:02}(?!-)"]
    else:
        ways = [rf"{name} 0?{day}(?:st|nd|rd|th)?,? {year}", rf"0?{day}(?:st|nd|rd|th)?(?: of)? {name},? {year}",
                rf"{year}-{month:02}-{day:02}"]
        if day > 12 or day == month:    # 10/12/2026 can mean October 12 or December 10, so it proves nothing.
            ways += [rf"0?{month}/0?{day}/{year}", rf"0?{day}/0?{month}/{year}"]
    return any(re.search(rf"(?<![\w/]){way}(?!\w)", tidy(proof)) for way in ways)


def oldest_allowed(kind, today):
    if kind in settings.RECENT_MONTHS:
        months = today.year * 12 + today.month - 1 - settings.RECENT_MONTHS[kind]
        year, month = months // 12, months % 12 + 1
        return date(year, month, min(today.day, calendar.monthrange(year, month)[1]))
    return today - timedelta(days=settings.RECENT_DAYS[kind])


def ask_yes_no(ai, question, signal, text):
    """Ask Claude one question. A "yes" counts only if its proof is really in the text."""
    if len(text) > settings.MAX_CHARS:
        raise Stop(NOT_SURE, "The page is too long to read in one go")
    try:
        reply = ai.ask(question, as_message(signal, text), settings.ANSWER_FORM)
    except CouldNotAnswer as problem:
        raise Stop(NOT_SURE, str(problem)) from problem
    if reply["answer"] == "yes" and not proof_is_real(reply["proof"], text):
        raise Stop(NOT_SURE, "The AI's proof is not in the source")
    return reply


def as_message(signal, text):
    """What Claude sees. It never sees the mark I made by hand."""
    return (f"Company: {signal['company']}\nType of signal: {signal['type']}\nEvent: {signal['event']}\n\n"
            f"<web_page>\n{text}\n</web_page>")


# ---------- the five gates ----------

def gate_1_source_and_date(signal, ai, record):
    """Is there a source link and a real date?"""
    if not re.match(r"https?://\S+\.\S+", signal["source_url"]):
        raise Stop(BAD, "No source link")
    if not signal["source_text"].strip():
        raise Stop(NOT_SURE, "The source did not open")

    # News tools gave me wrong dates in practice, so for a plan the page itself must show the date.
    given = "" if signal["type"] == "public_plan" else signal["event_date"].strip()
    if given:
        if not read_date(given):
            raise Stop(NOT_SURE, f"I can't read this date: {given}")
        record["date_used"] = given
        return "date came with the signal"

    if len(signal["source_text"]) > settings.MAX_CHARS:
        raise Stop(NOT_SURE, "The page is too long to read in one go")
    try:
        reply = ai.ask(settings.FIND_DATE, as_message(signal, signal["source_text"]), settings.DATE_FORM)
    except CouldNotAnswer as problem:
        raise Stop(NOT_SURE, str(problem)) from problem
    if not reply["date"].strip():
        raise Stop(BAD, "No date found")
    if not read_date(reply["date"]):
        raise Stop(NOT_SURE, "The AI gave a date I can't read")
    if not is_in(reply["proof"], signal["source_text"]) or not date_is_in(reply["date"], reply["proof"]):
        raise Stop(NOT_SURE, "The AI's date is not in the source")
    record["date_used"] = reply["date"].strip()
    record["proof"].append(f"Date: {reply['proof']}")
    return "date found in the source"


def gate_2_recent(signal, ai, record, today):
    """Is it recent enough?"""
    first, last = read_date(record["date_used"])
    oldest = oldest_allowed(signal["type"], today)
    if first > today:
        raise Stop(NOT_SURE, "The date is in the future")
    if last < oldest:
        raise Stop(BAD, "Too old")
    if first < oldest:
        raise Stop(NOT_SURE, "Only the month is known, and it is right at the limit")
    return "recent"


def gate_3_not_using_zip(signal, ai, record):
    """Is there no public sign that the company already uses Zip?"""
    customer = signal["on_zip_customer_page"].strip().casefold()
    if customer == "yes":
        raise Stop(BAD, "Zip lists this company as a customer")
    if customer != "no":
        raise Stop(NOT_SURE, "on_zip_customer_page must say yes or no")
    if not read_date(signal["zip_checked_on"]):
        raise Stop(NOT_SURE, "zip_checked_on must be a date like 2026-12-26. Without a search, silence proves nothing")
    pages = [p for p in signal["zip_search_text"].split(settings.PAGE_BREAK) if MENTIONS_ZIP.search(p)]
    if not pages:
        return f"no mention of Zip (searched {signal['zip_checked_on']})"
    doubt = None
    for page in pages:
        try:
            reply = ask_yes_no(ai, settings.ZIP_USE, signal, page)
        except Stop as problem:
            doubt = problem         # Keep going: another page may give a clear yes.
            continue
        if reply["answer"] == "yes":
            record["proof"].append(f"Zip: {reply['proof']}")
            raise Stop(BAD, "Already uses Zip. " + reply["reason"])
        if reply["answer"] == "cannot_tell":
            doubt = Stop(NOT_SURE, "It may already use Zip. " + reply["reason"])
    if doubt:
        raise doubt
    return "the word Zip means something else"


def gate_4_real_signal(signal, ai, record):
    """Does the source really show one of my three signals?"""
    reply = ask_yes_no(ai, settings.REAL_SIGNAL[signal["type"]], signal, signal["source_text"])
    return settle(reply, "Signal", record)


def gate_5_own_buying(signal, ai, record):
    """Does it include buying for the company itself?"""
    reply = ask_yes_no(ai, settings.OWN_BUYING, signal, signal["source_text"])
    return settle(reply, "Buying", record)


def settle(reply, label, record):
    if reply["answer"] == "no":
        raise Stop(BAD, reply["reason"])
    if reply["answer"] == "cannot_tell":
        raise Stop(NOT_SURE, reply["reason"])
    record["proof"].append(f"{label}: {reply['proof']}")
    return reply["reason"]


def check(signal, ai, today):
    """Run one signal through the gates, in order. Stop at the first one it does not pass."""
    record = {"date_used": "", "proof": [], "stopped_at": "", "gates": {}}
    gates = [
        (1, lambda: gate_1_source_and_date(signal, ai, record)),
        (2, lambda: gate_2_recent(signal, ai, record, today)),
        (3, lambda: gate_3_not_using_zip(signal, ai, record)),
        (4, lambda: gate_4_real_signal(signal, ai, record)),
        (5, lambda: gate_5_own_buying(signal, ai, record)),
    ]
    if not signal["company"].strip() or not signal["event"].strip():
        return {**record, "answer": NOT_SURE, "reason": "The company or the event is missing"}
    if signal["type"] not in settings.SIGNAL_TYPES:
        return {**record, "answer": NOT_SURE, "reason": f"Unknown type of signal: {signal['type']}"}
    for number, gate in gates:
        try:
            record["gates"][number] = "pass: " + gate()
        except Stop as stop:
            record["gates"][number] = f"{stop.answer}: {stop.reason}"
            return {**record, "answer": stop.answer, "reason": stop.reason, "stopped_at": number}
    return {**record, "answer": GOOD, "reason": record["gates"][4].removeprefix("pass: ")}

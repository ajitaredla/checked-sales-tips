"""The simple rules I compare the checker with. No AI: only a link, a date, a customer list and word matches."""

import re

from gates import read_date, oldest_allowed

BUYING = r"procure|sourcing|purchasing|source-to-pay|supply management|buying|\bcpo\b"
WORDS = {
    "new_leader": r"chief|\bcpo\b|vice president|\b[se]?vp\b|head of",
    "job_ad": r"system|technology|digital|transformation|tool|platform|automation",
    "public_plan": r"new|transform|moderni|centrali|overhaul|redesign|automat",
}


def keep(signal, event_date, today):
    """True if the simple rules would let this signal through."""
    dates = read_date(event_date)
    if not re.match(r"https?://\S+\.\S+", signal["source_url"]) or not dates or signal["type"] not in WORDS:
        return False
    if dates[0] > today or dates[0] < oldest_allowed(signal["type"], today):
        return False
    if signal["on_zip_customer_page"].strip().casefold() == "yes":
        return False
    title = signal["event"].casefold()
    return bool(re.search(BUYING, title) and re.search(WORDS[signal["type"]], title))

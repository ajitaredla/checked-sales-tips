# The checker, first version

This script reads a table of sales signals and marks each one **good**, **bad** or **not sure**, with the reason and the proof. It is Part A of my [build plan](../build-plan.md). I built it with Claude's help.

## Try it for free

You need Python 3.10 or newer. Download this folder, open a terminal in it, and run:

```
pip install -r requirements.txt
python checker.py examples.csv free.csv --no-ai --as-of 2026-12-27
```

This runs only the code checks, so it needs no key and costs nothing. Most signals come back "not sure", because nothing has read them yet.

To run all five gates, get a key from the [Claude Console](https://platform.claude.com), save it as `ANTHROPIC_API_KEY`, and run:

```
python checker.py examples.csv results.csv --as-of 2026-12-27
python compare.py examples.csv results.csv
```

The first line checks the signals. The second compares the checker and the simple rules with marks made by a person. A run stops before it can spend more than $1, unless you change `--budget`.

## What each file does

| File | What it does |
|---|---|
| `checker.py` | Reads the table, removes repeats, runs the gates and saves the results |
| `gates.py` | The five gates, and the check that the AI's proof is really in the source |
| `settings.py` | The limits, the AI model and the instructions to the AI |
| `ask_claude.py` | The only file that talks to Claude. It adds up the cost and stops at the limit |
| `simple_rules.py` | The rules without AI that I compare against |
| `compare.py` | Counts what each side got right and wrong |
| `examples.csv` | 17 made-up signals, including traps such as a zip code, an old plan with a new date, and a page that tells the AI to say yes |
| `test_checker.py` | 72 tests. Run them with `python -m pytest` |

## What I know so far

- All 72 tests pass. They use a pretend AI, so they check my code, not how well Claude reads.
- I also gave the made-up examples to a fresh Claude, outside the script, without the answers. Put through the gates, its answers matched all 16 marks (17 rows, one repeat). The simple rules matched 9 of 16. I wrote these examples to test my own rules, so they are easier than real signals. This is not proof.
- On December 27, 2026, I ran the script with a real key on these made-up examples. It matched all 16 marks and cost $0.0025. After I rewrote three instructions (see below), I ran it again. It kept all 5 good ones and let no bad ones through, but one bad one came back as "not sure".
- Then I ran it on 26 real practice signals from 10 companies. AI proposed many of the marks, and I decided the close calls before the run.

| 26 real signals, 6 good | Good ones kept | Bad ones let through |
|---|---|---|
| Simple rules | 4 | 6 |
| Checker, first version | 2 | 6 |
| Checker, after I rewrote three unclear instructions | 6 | 1 |

I had seen the mistakes before I rewrote the instructions, so this is not proof. The real test uses new companies.

## What it can't do yet

- It doesn't open web pages or search for Zip use. I collect that text first and put it in the table. If nobody has searched, the answer is "not sure", never "good".
- It spots a repeat only when the company, the type and the event are written the same way. Different words for one event count as two signals.
- If one row shows that a company uses Zip, I apply that to every signal about the company. This works only inside one table, and only if the name is written the same way, apart from endings such as Inc.
- For new leaders and job ads, it trusts the date that came with the signal. If a tool gives a wrong date, the checker will not notice.
- When the AI says yes, code proves that its words are in the source. When the AI says no, I see its reason, but code does not check it. Code can't prove that the AI understood what it read. That is what my [test](../test-plan.md) measures.

## Keep private

Real signals name real people, so I keep those tables, my results and my key off GitHub.

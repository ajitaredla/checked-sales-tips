# Build plan

My [strategy](strategy.md) says to buy the tools that find signals and build only the checker. This page is how I would build it.

I split the work in two, because I don't want to build a whole system before I know the idea works:

- **Part A, the checker.** I build this now, because the [test](test-plan.md) needs it.
- **Part B, the daily tool.** I already built the main steps in Clay and Salesforce and ran them on real signals. I build the full daily version only if the test passes.

## How a signal gets checked

First, code removes repeats, so the same event is never checked twice. Then each signal goes through five gates, in order. If it fails one, it stops there. The gates follow the [rules I use when I mark by hand](test-plan.md#how-i-mark-signals).

| Gate | Question | Who does it |
|---|---|---|
| 1 | Is there a source link, and the real start, announcement or posting date? | Code. If the date is buried in the text, AI finds it. For public plans, AI always reads it from the page, because a tool gave me a wrong date in practice. |
| 2 | Is it recent enough? | Code |
| 3 | Is there no public sign that the company already uses Zip? | Code checks Zip's customer pages, runs the searches and collects job ads. AI reads what comes back. |
| 4 | Does the source really show one of my three signals? | AI |
| 5 | Does it include buying for the company itself? | AI |

There are three answers:

- **Good:** passed all five.
- **Bad:** failed one. A missing date is a fail.
- **Not sure:** the AI couldn't tell, or a source or search didn't work. In my test this counts as not kept. In the daily tool, a person decides.

Code goes first because it is cheap and gives the same answer every time. I use AI only where something has to be read. The steps are fixed, so the AI never chooses what to do next. That makes mistakes easier to find.

**The AI has to show its proof.** When it says yes, it copies the exact words it relied on, and code checks that those words are really in the saved source. If they aren't, the answer becomes "not sure". For gate 3, finding nothing is the good result, so I keep the text I searched and the date.

Inside Zip, gate 3 would do less work, because Salesforce already knows who the customers are. I need it in my test, because I can only see public signs.

## An example

This one is made up, to show what goes in and what comes out.

| | |
|---|---|
| **In** | Example Foods. Job ad, posted 12 days ago: "Procurement Systems Lead". |
| **Out** | Good |
| **Why** | The person will choose a new buying tool for the company |
| **Proof** | "Lead the selection and rollout of our new procurement platform" |
| **Also saved** | Date, source link, cost, and the result of each gate |

## Part A: the checker

1. A Python script reads a table of signals and runs the gates. It calls Claude where something has to be read.
2. It writes the answer, the reason, the proof and the cost next to each signal.
3. I also build the simple rules to compare against: the link and date checks, Zip's customer pages, and a word match on job titles and news headlines. No AI. Both sides get the same signals and the same dates, so the comparison is fair.
4. I run both on my practice signals, compare them with the marks I already have, and write down every mistake. AI helped make many of those marks, so a match is not proof.
5. I improve both. Then I lock the simple rules, the checker's rules, the instructions to the AI and the AI model version before the real test.

**Where this stands (December 27, 2026):** the first version of the script is in the [checker folder](checker). It does not open pages or search for Zip use by itself yet, so I collect that text first and put it in the table. It has run on 26 practice signals, but not on the real test yet. The retries and warnings for web pages, below, come with the daily tool.

## The biggest problem I hit

In my first practice round I found only four good signals. All four were new leaders, and I confirmed each one on LinkedIn myself. I later marked two more new leaders as good. The checker can't open LinkedIn the way I can.

**What broke:** I tried a data service on the first four. It got the job titles right, but gave no start dates. With no start date, a new leader fails gate 1. The checker would have missed most of the good signals and failed my own test.

**What I changed:** I tried a second service on nine leaders whose dates I had already confirmed by hand. All nine start dates matched, for less than a fifth of a cent each.

**What I still don't know:** nine is a small check, and the service isn't run by LinkedIn. Before a company used this, I would ask its legal team if that source is allowed. If a date can't be found, the signal still fails.

I also found no good job ad or public plan in practice, so that is where the checker will be least tested.

## Part B: the daily tool

The checker is one step in a bigger flow. This is the whole path, from a signal to a result. You can also [see it as a map](https://app.puzzleapp.io/share/14466/checked-signals/section/57803). It can take up to 20 seconds to load, then use + to zoom in.

| Step | What happens | How I would do it |
|---|---|---|
| 1. New signal comes in | Every morning, new leaders, public plans and job ads arrive. | Buy: Clay and Treg |
| 2. Find company in Salesforce | Match the signal to the right company, then remove repeats. If there is no match, or more than one, a person picks. Companies on the skip list in my [strategy](strategy.md) stop here, including customers and open deals. No rep gets an alert. | Set up in Salesforce |
| 3. Check the signal | The five gates. A named reviewer, not the rep, decides the "not sure" ones. Bad ones stop here, with the reason saved. | **Build: this is the checker** |
| 4. Set urgency, pick the rep | Put all recent good signals for one company together. Then use the call order in my [strategy](strategy.md#4-who-i-would-call-first): today, this week or within two weeks. Each company gets one open call task, not many. A signal that needs review gets its own task for the reviewer. Pick the rep who owns the company. If nobody owns it, the sales leader decides. | Set up in Salesforce |
| 5. Write note, alert the rep | A short note: who to contact, why now, the source link and a draft first message. The AI may use only facts the checker confirmed. If the note fails, the rep still gets the signal and the link. | Set up with Claude |
| 6. Rep contacts the company | The rep edits the draft and sends it, or skips it, and records what happened. The rep can mark a signal wrong with one click. Nothing is sent automatically. | A person |
| 7. Measure and improve | Track good signals, good ones lost, rep time, meetings per company called, deals, and customers who stay. Look at signals marked wrong and a sample of the rejected ones. | Salesforce reports, and a person |

Cheap checks come first. A company on the skip list stops at step 2, before I spend anything on AI.

Then it goes around again. If a checking rule needs to change, I test the new rule on signals people have already marked. I use it only if it works better and a person approves it. The call order is different: I change it only when meeting results show a better order. The AI never changes its own rules. During my test the rules stay locked.

**What I built and ran (December 27, 2026):** I used Clay and my own free Salesforce developer account, with 8 real leaders from 5 of my practice companies.

| Step | What I built | Result |
|---|---|---|
| 2. Find company | A search in Salesforce before anything is added | All 5 companies were added once. A name search also showed a different company with a similar name, so the daily version will match on the website address. |
| 3. Check the signal | A Clay workflow that cleans the data and checks it with similar rules | It matched 5 of my 8 marks and passed 2 bad ones, so a person reviews before any call. |
| 4. Set urgency | Tasks in Salesforce, using my call order | 4 call tasks and 2 review tasks. Two good signals at one company became one "call today" task. |
| 5. Write note | A note in each call task | Each one says who to call, why now, the source link and a first question. |

**Still to build:** finding signals every morning, picking the rep and sending the alert. Today I start each step myself. Steps 6 and 7 need a real sales team, so they stay a plan.

## What keeps it safe

- **No repeats:** each signal's ID is made from the company, the type of signal and the event, not the tool that found it. Running the script twice updates the same record. It never overwrites what a person marked.
- **No silent failures:** if a source won't open, the script tries again, then says "not sure". If a tool is down or no signals arrive, I get a warning. Every run reports how many signals came in, passed, failed and were not checked.
- **Nothing waits unseen:** every task for a person has a name and a due date. Late ones go on one daily list to the sales leader.
- **Spending limit:** the script stops at a limit I set for each run, warns me, and keeps the unchecked signals for the next run.
- **Web pages can't take over:** I tell the AI to treat what it reads as information only. It also has no way to send, save or delete anything itself, so a bad page could cause a wrong answer but not an action.
- **Keys and passwords** stay out of the code and off GitHub.
- **Little personal data:** for each person, Salesforce gets only the name, job title, start date and source link. Saved copies of sources stay private.
- **Off switch:** the GTM engineer or the sales leader can stop it.
- **Easy to hand over:** a one-page guide says how to run it, who owns each part and what to do when it breaks.

## Done means

- **Part A:** every practice signal has an answer and a reason, every good one has proof, and every mistake is written down.
- **Part B:** I can show a good signal reaching Salesforce, a bad one being stopped, a "not sure" going to a person, a second run adding no repeats, one rule change tested before it is used, and two good signals for one company becoming one "call today" task.

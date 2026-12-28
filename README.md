# Signal QA for Zip

**The problem:** Zip's [sales rep job ad](https://jobs.ashbyhq.com/zip/92a29f76-06f2-4b39-92b4-243642d1da81) says reps start every day from AI signals. If a signal is wrong, the rep calls the wrong company or calls at the wrong time.

**My idea:** check every signal before a rep sees it.

**What I built:**

- **A checker** in Python and Claude. It marks each signal good, bad or not sure, and shows its proof. [See the code](checker).
- **A Clay workflow** that cleans the data and checks new leaders with similar rules.
- **Salesforce tasks** for a rep or a reviewer, made from the checked signals.

**What happened in practice:**

| Practice run | Result |
|---|---|
| Checker, 26 real signals | Kept all 6 good ones and let 1 bad one through. Simple rules kept 4 and let 6 bad ones through. I had improved the checker after seeing its first mistakes, so this is not proof. |
| Clay, 8 real leaders | Matched 5 of my 8 marks. It passed 2 bad ones, so it still needs a person. |
| Salesforce, 5 real companies | 4 call tasks and 2 review tasks. Nobody was contacted. |

## How it looks

**1. The full flow**

From a new signal to a sales call. The main parts of steps 2 to 5 are built. [Open the map](https://app.puzzleapp.io/share/14466/checked-signals/section/57803)

**2. The check in Clay**

<img src="images/clay-workflow.png" alt="Clay workflow: clean the data, check it with code, then AI reviews the profile only if the first checks pass" width="420">

*Code cleans and checks each signal first. AI reads the profile only if those checks pass, so weak signals cost less.*

**3. The result in Salesforce**

<img src="images/salesforce-tasks.png" alt="Equinix in Salesforce with two tasks: one to call today and one to review" width="450">

*Two leaders passed the check: call today. One was not sure: a person reviews it first.*

**Next:** finish the real test on 50 new companies. If it passes, make it run daily.

**Read more:** [strategy](strategy.md) · [test plan](test-plan.md) · [build plan](build-plan.md) · [map of the full flow](https://app.puzzleapp.io/share/14466/checked-signals/section/57803)

## My hypothesis: who Zip could call first, and why now

### Part 1. Who to call, and why now

**I believe** big companies outside software that are changing how they buy are better to call first than similar companies that show no sign of change.

**Who to call:** the head of procurement. I assume this person leads the change.

**Why now:** I look for a recent public signal that the change has started:

1. A new senior procurement leader (last 12 months)
2. A public plan to change how the company buys (last 90 days)
3. A job ad for someone to choose or build new buying tools (last 90 days)

**Because** at least 6 of the 12 [Zip customer stories](https://zip.com/customers) I read clearly describe a company changing how it buys. Two of them describe a senior procurement leader who joined and then pushed for change. Zip wrote those stories, so they show only companies that bought.

**How to test it:** Zip calls both groups the same way and compares meetings booked per company called. Only Zip can run that test. My pilot can only count how many of my test companies show a good signal.

**I'm wrong if** the companies with a signal do not book more meetings.

### Part 2. Why the signals need a checker

Part 1 only works if the signals are right. A bad signal sends a seller to the wrong company, or at the wrong time.

**I believe** at least 1 in 5 signals that AI tools collect is bad: wrong, old, off-topic, or about a company that already uses Zip.

**Because** Zip's [sales rep job ad](https://jobs.ashbyhq.com/zip/92a29f76-06f2-4b39-92b4-243642d1da81) says reps start every day from AI signals, and act on them or flag why they are wrong. How many are bad is my guess. I measure it on signals I collect, not on Zip's.

**If** a checker looks up every signal before a seller sees it, **then** the signals that reach the seller are mostly good, and very few good ones are lost.

**I'm right if:**

- At least 9 of 10 signals the checker keeps are good.
- At least 9 of 10 good signals are kept.
- The checker lets through fewer bad signals than simple rules do.
- The checker plus a person's review takes less time than checking by hand.

**First, a size check:** fewer than 50 signals, or fewer than 20 good ones, is inconclusive, whatever else happens.

**Otherwise, I'm wrong if** any one of the four fails, or if more than 80% of the signals were already good. This judges Part 2 only.

**This won't show** whether Zip's own signals have this problem, or whether better signals lead to more meetings.

How I test it: see [test-plan.md](test-plan.md). How Zip could use it: see [strategy.md](strategy.md). How I would build it: see [build-plan.md](build-plan.md). The first version of the checker: see [checker](checker).

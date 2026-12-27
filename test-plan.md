# Test plan

## What a signal is

A public sign that a company may be changing how it buys:

1. A new head of procurement
2. A public plan to change how the company buys
3. A job ad for someone to choose or build new buying tools

**A good signal passes all four checks:**

- It is true at its source.
- It is recent: 12 months for a new head of procurement, 90 days for the other two.
- It is really about changing how the company buys.
- Nothing public shows the company already uses Zip.

Anything else is a bad signal.

## The test

This is a small pilot, not proof.

1. **Practice.** Collect signals on 10 companies: Fortune 500 ranks 10, 60, 110 and so on, up to 460. I mark each signal good or bad by hand. If more than 80% of the signals are already good, I stop and report that the problem is small.
2. **Build, then lock.** Write down the simple rules and build a first version of the checker, using only the 10 practice companies. Then freeze both.
3. **Collect.** Use a standard tool to gather signals on 20 new companies: ranks 25, 50, 75 and so on, up to 500. Skip software and consulting companies and take the next one down.
4. **Mark by hand.** Before the checker runs, I mark every signal good or bad, note whether I would call because of it, and time it. A second person marks 20 signals. If nobody can, I mark 20 again a week later without looking at my first answers, and say so.
5. **Compare.** Put three lists side by side: all signals, simple rules only, and the AI checker. Time the checker plus a person's review. If more than 80% of all test signals are good, the guess is not supported. Count how many of the 20 companies have at least one good signal.

If the 20 companies give fewer than 50 signals, the result is inconclusive.

## I'm right if all four happen

- At least 9 of 10 signals the checker keeps are good.
- At least 9 of 10 good signals are kept.
- The checker lets through fewer bad signals than the simple rules do.
- The checker, plus a person's review, takes less time than checking by hand.

If any one fails, the guess is not supported. I chose these limits; they are not an industry standard. I will publish every mistake and how uncertain the results are.

## What this test can't show

- Whether it leads to more meetings
- Whether sellers would trust or use the brief. Zip's ad says AI already builds a prep doc for each meeting, so I test the checking, not the brief.
- Whether Zip's own signals have this problem
- How long the work takes a Zip seller, because I timed myself
- What happens beyond these 20 companies

## What happens next

If the guess holds, I write the strategy and turn the checker into a small working tool. If it fails, I publish what I learned and change the idea.

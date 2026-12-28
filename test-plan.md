# Test plan

## What a signal is

A public sign that a company may be changing how it buys:

1. A new senior procurement leader
2. A public plan to change how the company buys
3. A job ad for someone to choose or build new buying tools

**A good signal passes all four checks:**

- It is true at its source.
- It is recent, counting back from the day I finish collecting: 12 months from the day a leader started or was announced, 90 days from the day a plan was announced or a job ad was posted. If I can't find that date, the signal is bad.
- It really is one of the three signals above, not just a similar story.
- Nothing public shows the company already uses Zip. I search the company name plus "Zip procurement", check Zip's customer pages, and look in the company's own job ads for Zip named as a buying tool. This can't prove the company doesn't use Zip.

Anything else is a bad signal. If I can't open the source in a normal browser that day, the signal is bad. I save a copy of every source. The same event at the same company counts once. "Kept" means the checker passes it, before a person reviews it. If the checker is not sure, that counts as not kept.

## How I mark signals

These are the rules I use when I mark a signal by hand. I wrote them after practicing on three companies. I may still improve them during practice, but I lock them before the real test.

1. **Check for Zip first.** If a job ad names Zip as a buying tool, I treat the company as already using it, even if I can't be certain. The company stays in the test, and its signals count as bad.
2. **Look at the work, not just the title.** A job ad counts only if choosing, setting up or improving buying tools is a main part of the job. It doesn't count if the person mainly buys things or manages suppliers, a category or a buying team, or only uses a tool or helps others run it. Buying tools means software or systems. Scorecards, reports and general process improvements don't count.
3. **Which leaders count.** The head of procurement, or a vice president or higher who leads a major area of buying across the company, such as technology or services. A vice president of procurement counts as the head, unless the source limits the role to one small area.
4. **Leaders of buying tools count too.** Someone who leads the company's buying tools, processes, governance or transformation counts, even if they are not a vice president.
5. **It must include buying for the company itself,** such as software and services. A signal that is only about buying for customers, or buying parts for products, doesn't count.
6. **Use the real date and the newest source.** I use the original start, announcement or posting date, not the day a tool or an updated page shows. An update on an old plan is not a new plan. A plan only to cut costs, or a deal to buy something, doesn't count.

If I still can't tell, the signal is bad.

## The test

This is a small pilot, not proof.

1. **Set up.** Before I start, write down the collection tools, their settings and the date of the company list. Use the same ones all the way through, with each tool's own filters turned on. The list is [US500's 2026 ranking](https://us500.com/fortune-500-companies) of big public US companies. It is free to check, but it is not the official Fortune 500, and it has 471 companies. Clay finds new leaders and their start dates. A second tool, Treg, finds job ads and news. In practice, Clay showed me only up to 10 ads per company, from the last 30 days, and its news dates were sometimes wrong. The exact companies and searches are on my [lock page](test-lock.md). For 30 of the 50 companies (the first, third and fifth of every five on my test list), I also do an extra check: I look for all three signals with both Clay and Treg, to see what each one misses. Where they disagree, I use the original page to see which tool was right. The extra check never changes the test. Signals that only it finds go in a separate list. A collected signal is anything a tool labels as one of the three signals, before I judge it. Skip software and consulting companies and take the next unused one down. At the end of the list, go up instead.
2. **Practice.** Collect signals on 10 companies: ranks 10, 60, 110 and so on, up to 460. I marked most of the practice clues from the first three companies myself, with AI explaining each one. For the other seven, two separate AI checks marked them, and I checked the five closest calls myself. Later, I put 26 practice signals in one table to try the checker. AI proposed the marks for 14 of the 15 job ads and both plans. I decided the three close calls: two new leaders and one job ad. Practice is only for building. I don't judge the guess here.
3. **Build, then lock.** Write down the simple rules and build a first version of the checker, using only the 10 practice companies. Then freeze both, along with my marking rules above.
4. **Collect.** Gather signals on 50 new companies: ranks 9, 18, 27 and so on, up to 450. If that gives fewer than 50 signals, add ranks 5, 14, 23 and so on, before marking anything. I first planned 20 companies. In practice only 4 of 10 companies had a good signal, so 20 would probably give too few good signals to judge.
5. **Mark by hand.** Before the checker runs, I mark every signal good or bad and note whether I would call because of it. A second person marks 20 signals picked at random. If nobody can, I mark 20 again a week later without looking at my first answers, and say so. My first marks count. I report how often the two sets agree.
6. **Compare.** Put three lists side by side: all signals, simple rules only, and the AI checker. Work out what share of all test signals are good. Count how many test companies have at least one good signal. Record the cost per signal checked and per good signal.
7. **Time it fairly.** Take 20 extra signals I haven't seen, from companies not used above. Split them at random. Time 10 checked by hand, and 10 checked by the checker plus my review.

## I'm right if all four happen

- At least 9 of 10 signals the checker keeps are good.
- At least 9 of 10 good signals are kept.
- The checker lets through fewer bad signals than the simple rules do.
- The checker, plus a person's review, takes less time than checking by hand.

This judges Part 2 only. First, fewer than 50 test signals, or fewer than 20 good ones, is inconclusive, whatever else happens. Otherwise, if any one of the four fails, or if more than 80% of the test signals were already good, Part 2 is not supported. The company count is for Part 1 and has no pass or fail. I chose these limits; they are not an industry standard. I will publish every mistake and how uncertain the results are.

## What this test can't show

- Whether it leads to more meetings
- Whether sellers would trust or use the checked signals
- Whether Zip's own signals have this problem
- How long the work takes a Zip seller, because I only time myself
- What happens beyond the companies I test

## What happens next

Before the test, I write the strategy. If Part 2 is supported, I turn the checker into a small working tool. If not, I publish what I learned and change the idea. If the result is inconclusive, I say so and don't build the tool yet.

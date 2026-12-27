# Strategy: how Zip could act on checked signals

## 1. The problem I want to solve

Zip's [sales rep job ad](https://jobs.ashbyhq.com/zip/92a29f76-06f2-4b39-92b4-243642d1da81) says reps will start every day from AI signals, and act on them or flag why they are wrong. Zip's [Product Manager, GTM AI Systems job ad](https://jobs.ashbyhq.com/zip/2be4075c-64f7-4d0d-ab69-201a6e632cbf) says AI the field can't trust is worse than no AI.

So I asked: what if the wrong signals never reached the rep?

I don't know how many of Zip's signals are bad today. Only Zip knows that. It's the first thing I would find out.

## 2. My plan in short

Check every signal before a rep sees it. I believe reps will then spend more of their time on companies that are really changing how they buy.

I also believe checking first costs less than letting the rep find the mistake. My pilot can only time my own checking, so I can't prove that part yet.

## 3. Who I would call, and who I would skip

I would call big US companies outside software. Zip already has customers like this, such as [Dollar Tree](https://zip.com/customers/dollar-tree) and [Mars](https://zip.com/customers/mars). Start with the head of procurement. If there is no reply, try finance or IT.

I would skip:

- Companies that already use Zip. The customer team should talk to them.
- Companies with an open deal, or that asked not to be contacted.
- Companies that recently chose a similar tool, such as ORO Labs or Omnea. Check again in a year.
- Software and consulting companies. Zip sells to software companies too, but leaving them out keeps my test simple.

## 4. Who I would call first

A good signal passes all four checks in my [test plan](test-plan.md).

| Order | What I see | What I think it means | What I would do |
|---|---|---|---|
| 1 | Two or more good signals | The change is real and moving | Call today |
| 2 | A job ad to choose or build a buying tool | They may be choosing now | Call this week |
| 3 | A new senior procurement leader, or a public plan | They may still be deciding | Call within two weeks |
| – | No good signal | I have no reason to call now | Check again in 30 days, or when a new signal appears |

The order and timing are my guess, and my pilot does not test them. I would change them once I see which signals lead to meetings.

## 5. What I would say

I would start with their situation, not with Zip.

- **Job ad:** "I saw you're hiring someone to choose a buying tool. What made now the right time?"
- **New leader:** "Congratulations on the new role. Is how people request and approve purchases on your list this year, or is something else first?"
- **Public plan:** "I read your plan to change [topic]. Where does buying fit into that?"

If they ask why it matters, I would share one result from a similar company. For example, Zip's story says Dollar Tree's procurement team now influences [over 40% of non-product spending, up from 13%](https://zip.com/customers/dollar-tree).

## 6. Where I would use AI, and where I would not

| Step | Who does it | Why |
|---|---|---|
| Find signals | A signal tool, such as Clay | It already exists |
| Check the date, remove repeats, remove every company on the skip list | Simple rules | There is one right answer, so I don't need AI |
| Open the source and check it says what the signal claims | AI | It has to read and understand |
| Decide when the AI is not sure | A named reviewer, not the rep | The rep should only see checked signals |
| Write a short note and a draft first message | AI, using only checked facts | It saves typing, and the rep edits it before sending |
| Contact the company | Always a person | The rep owns the relationship |

A GTM engineer would own the system. A sales leader would own how reps use it. Either one can switch it off.

To get reps to use it, I would watch a few of them work first, then start with a small group. Checked signals should show up in the tool they already use, such as Salesforce, with the source link and a one-click "wrong" flag.

## 7. What I would buy, and what I would build

I would buy the signal finding. I would build only the checker, and only if it beats simple rules with the signal tool's own filters already on. Before launch, I would test it on signals people have already marked, and set the pass mark first.

Reps are asked to flag wrong signals after they receive them. I don't know if Zip also checks earlier. My checker works before that point, and the reps' flags can become examples that improve it.

## 8. What I would measure

- **Most important:** the share of signals reaching reps that are good.
- **Also:** good signals lost, rep research time per company in each half, and the share of reps using it each week.
- **Later:** meetings booked per company called, then deals and customers who stay.
- **Must not get worse:** rep trust (one 1-to-5 question, before and after launch), the share of companies with a good signal that reps call, and the cost per good signal including rep time.

To compare fairly, I would split each rep's companies at random. Half get checked signals. Half get today's signals, which reps handle the way they do now. The simple rules run on the same signals too. Someone who doesn't know which half is which marks a sample from both, plus some signals the checker removed.

## 9. When I would grow it, fix it or stop it

First, I run my own pilot with the [test plan](test-plan.md). If it passes, I build a small working tool. If it fails, I change the idea. If it is inconclusive, I don't build yet.

At Zip, I would decide six weeks after launch, in this order. These numbers are my starting point, and I would set the final ones with the sales team.

1. **Keep testing** if either half has fewer than 100 marked signals. Look again at week 12. If there are still too few, stop and say the result is unclear.
2. **Stop** if the share of good signals is not at least 10 points higher than today's, or is no higher than with simple rules, or if fewer than 1 in 5 of today's signals are bad.
3. **Grow** if at least 9 of 10 checked signals are good, at least 9 of 10 good signals are kept, at least half the reps use them each week, and nothing on my "must not get worse" list got worse.
4. **Fix** in every other case.

Then check use again at 90 days before growing further.

## 10. What could go wrong

- **The checker throws away good signals.** I would count them and have a person review a sample of what was removed.
- **The signal comes too late, and they have already chosen a tool.** That's why job ads come before new leaders and plans, and why I would ask early if they have already chosen.
- **Private data gets in.** I use public business information only. I keep a person's name, job title, start or announcement date and source link, and nothing else about them.
- **Someone at Zip already built this.** I would ask first, then add to it instead of starting again.

I don't know the cost yet. I will record the cost per signal checked and per good signal in my pilot.

## 11. What I would ask Zip first

1. How many signals do reps flag as wrong each week, and why?
2. Which signals led to real meetings last year?
3. What do reps check by hand before they trust a signal?

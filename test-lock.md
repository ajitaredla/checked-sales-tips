# Locked before the test

**Locked on December 27, 2026.**

I wrote this page before collecting any test signal. After I publish it, I don't change the companies, the searches, the marking rules, the simple rules, the checker or the pass marks. If something breaks, I write down here what happened. I don't quietly fix it.

The [test plan](test-plan.md) holds the marking rules and the pass marks. This page adds the details.

## The companies

I use ranks 9, 18, 27 and so on, up to 450, from [US500's 2026 list](https://us500.com/fortune-500-companies), as updated on July 28, 2026. The [full table](#the-50-companies) is at the end.

I replaced five with the next company down that fits:

- Leidos (243) and CACI (432) are labeled IT services on the list.
- Rank 360 was one of my practice companies.
- Other companies bought Warner Bros. Discovery (117) and Kenvue (279) in late 2026. Rank 144, Paramount, bought Warner Bros. Discovery and is now called Skydance.

One company, Dollar Tree, is already a public Zip customer. It stays in, and all its signals count as bad.

## How I collect signals

| Signal | Tool | What I ask for |
|---|---|---|
| New leaders | Clay | Procurement leaders who started in the last 12 months, up to 5 per company |
| Job ads | Treg (JobsPipe) | Jobs about buying systems from the last 90 days, the newest 5 per company |
| Public plans | Treg (Google News) | News about how the company buys, from the last 90 days, the first 2 per company |

- **Everything counts.** Whatever these searches return goes into the test, even when it is clearly wrong.
- **Repeats.** Before marking, I remove a second report of the same event and keep the first one collected. Job ads with the same title at one company count once. I list every removal.
- **Wording.** I copy the job title or headline exactly as the tool gives it.
- **Dates.** For leaders and job ads, the checker gets the tool's date, even if I think it is wrong. For public plans, it reads the date from the page. My own marks use the real date, so a wrong tool date shows up as a mistake.
- **Counting days.** I count from the day I finish collecting, for my marks, the simple rules and the checker. If I know only the month and it is right at the limit, I mark the signal bad.
- **What the checker reads.** The person's profile, the job ad or the news article. If a page doesn't open after two tries, its text stays empty and the signal stays in the test.
- **How long it takes.** I aim for two days. If Clay stops at its search limit, I finish when it resets and write down the dates. I don't switch tools.
- **If I get fewer than 50 signals** after removing repeats, I add backup companies one at a time, in rank order: ranks 5, 14, 23 and so on. I skip practice, software and IT services companies. I finish all the searches for each one and stop at 50 signals. I don't add any after marking starts, even if fewer than 20 are good.

**Zip use:** I check Zip's customer page, search the web for the company name plus "Zip procurement", and search each company's job ads from the last 12 months. An ad counts only if the company itself posted it and it names Zip as a buying tool. A zip code, a zip file or Zip Co doesn't count. This can still miss companies that use Zip.

## The order

1. Collect all signals.
2. Mark every signal good or bad by hand, and note whether I would call. AI doesn't suggest any marks.
3. Pick 20 signals at random for the second marking: sort the signal IDs, then use Python's `random.seed(2026)` and `random.sample(ids, 20)`.
4. Run the simple rules and the checker once, and save that file. If a signal got no answer because of a technical problem, I check it again in a new file and copy over only that row. Every other answer stays, including "not sure", which counts as not kept.
5. Time 20 extra signals: the first 20 from unused backup companies, in rank order. The same random method picks the 10 I check by hand. The time includes opening pages and searching for Zip.
6. Publish the score and every mistake, without naming people.

## The checker

- AI model: Claude Haiku 5.5 (`claude-haiku-5-5`)
- Rules version: `a2662512f9`
- Code: the [checker folder](checker) as of commit `67ca7c4`

## The extra check

For 30 companies, the first, third and fifth of every five in the table, I also search with the other tool, to see what each one misses. I do this after collecting the test signals. It never changes the test.

## The exact searches

For news, COMPANY is the search name in the table. For job ads, I search by the company's website.

**New leaders (Clay)**

```
select from people where experiences.any(is_current = true and start_date >= today() - interval 12 months and job_title contains ("procurement", "sourcing", "purchasing", "CPO") and (job_title contains ("chief", "CPO", "vice president", "VP", "SVP", "EVP", "head") or (job_title contains "director" and job_title contains ("process", "processes", "operations", "governance", "transformation", "systems", "digital", "excellence")))) limit 5 by clay_company_id
```

**Job ads (Treg, `jobspipe.jobs.search`)**, one search for every ten companies, then I keep the newest 5 per company

```
company_domain_or: the ten websites
job_title_or: procurement systems, procurement technology, procurement transformation, procurement operations, procurement excellence, sourcing systems, source to pay, procure to pay, supply chain transformation, ariba, coupa
posted_at_max_age_days: 90    status: any    limit: 100
```

**Public plans (Treg, `crawl4ai.google.serp.news`)**, one search per company

```
"COMPANY" ("procurement transformation" OR "procurement strategy" OR "purchasing process" OR "source-to-pay" OR "procurement software") when:90d
```

**Zip use (Treg, `jobspipe.jobs.search`)**, one search for every ten companies

```
company_domain_or: the ten websites
description_or: Zip procurement intake, ZipHQ, Zip Coupa, Zip Ariba, Zip Ironclad
posted_at_max_age_days: 365    status: any    limit: 25
```

## What happened while collecting

- **Signals found:** 98, from 31 of the 50 companies. The other 19 had none. 62 are new leaders, 22 are job ads and 14 are news articles.
- **Repeats removed:** 8. Four were the same job title at the same company (ExxonMobil, PepsiCo, Caterpillar, Autoliv). Four were the same news twice (Kroger, Crown Holdings, Chipotle, Graphic Packaging).
- **Empty profiles:** 3 leader profiles didn't open after two tries. They stay in the test.
- **Missing months:** 2 leaders have only a start year. I left them that way.
- **Missing dates:** 8 news articles lost their printed title and date when the tool copied them. I put them back from the page.

## The 50 companies

If a tool doesn't know a company by the website below, I use its LinkedIn company page or its name, and write that down.

| Rank | Company | Search name | Website | Extra check |
|---|---|---|---|---|
| 9 | ExxonMobil Holdings | ExxonMobil | exxonmobil.com | yes |
| 18 | Elevance Health | Elevance Health | elevancehealth.com |  |
| 27 | Kroger | Kroger | kroger.com | yes |
| 36 | Comcast | Comcast | comcast.com |  |
| 45 | PepsiCo | PepsiCo | pepsico.com | yes |
| 54 | Sysco | Sysco | sysco.com | yes |
| 63 | Caterpillar | Caterpillar | caterpillar.com |  |
| 72 | Galaxy Digital | Galaxy Digital | galaxy.com | yes |
| 81 | Charter Communications | Charter Communications | charter.com |  |
| 90 | Bristol-Myers Squibb | Bristol Myers Squibb | bms.com | yes |
| 99 | Abbott Laboratories | Abbott | abbott.com | yes |
| 108 | Philip Morris International | Philip Morris International | pmi.com |  |
| 118 | Starbucks | Starbucks | starbucks.com | yes |
| 126 | PNC Financial Services Group | PNC | pnc.com |  |
| 135 | United Natural Foods | UNFI | unfi.com | yes |
| 144 | Skydance (Paramount) | Skydance | skydance.com | yes |
| 153 | Baker Hughes | Baker Hughes | bakerhughes.com |  |
| 162 | Occidental Petroleum | Occidental | oxy.com | yes |
| 171 | Dollar Tree | Dollar Tree | dollartree.com |  |
| 180 | Block | Block | block.xyz | yes |
| 189 | Newmont | Newmont | newmont.com | yes |
| 198 | American Electric Power | American Electric Power | aep.com |  |
| 207 | Automatic Data Processing | ADP | adp.com | yes |
| 216 | Edison International | Edison International | edison.com |  |
| 225 | Lam Research | Lam Research | lamresearch.com | yes |
| 234 | Vistra | Vistra | vistracorp.com | yes |
| 244 | Aflac | Aflac | aflac.com |  |
| 252 | Republic Services | Republic Services | republicservices.com | yes |
| 261 | Ecolab | Ecolab | ecolab.com |  |
| 270 | Tractor Supply | Tractor Supply | tractorsupply.com | yes |
| 281 | Diamondback Energy | Diamondback Energy | diamondbackenergy.com | yes |
| 288 | First Citizens BancShares | First Citizens | firstcitizens.com |  |
| 297 | Viatris | Viatris | viatris.com | yes |
| 306 | Venture Global | Venture Global | ventureglobal.com |  |
| 315 | Ball | Ball Corporation | ball.com | yes |
| 324 | Intercontinental Exchange | Intercontinental Exchange | ice.com | yes |
| 333 | Crown Holdings | Crown Holdings | crowncork.com |  |
| 342 | Citizens Financial Group | Citizens Financial | citizensbank.com | yes |
| 351 | Chipotle Mexican Grill | Chipotle | chipotle.com |  |
| 361 | Caesars Entertainment | Caesars Entertainment | caesars.com | yes |
| 369 | Expeditors Intl. of Washington | Expeditors | expeditors.com | yes |
| 378 | Autoliv | Autoliv | autoliv.com |  |
| 387 | Cintas | Cintas | cintas.com | yes |
| 396 | News Corp. | News Corp | newscorp.com |  |
| 405 | Celanese | Celanese | celanese.com | yes |
| 414 | Comfort Systems USA | Comfort Systems USA | comfortsystemsusa.com | yes |
| 423 | TransDigm Group | TransDigm | transdigm.com |  |
| 433 | Graphic Packaging Holding | Graphic Packaging | graphicpkg.com | yes |
| 441 | Solventum | Solventum | solventum.com |  |
| 450 | Voya Financial | Voya Financial | voya.com | yes |

# Case 02 · Haralabos "Bob" Voulgaris: a lazy pricing rule (NBA halftime totals)

**Evidence grade: B** (long ESPN The Magazine profile, his own interviews; numbers are self-reported).

## The edge
- Bookmakers set one full-game total, then split it about 50/50 between halves.
- Real games don't split evenly: close games end with fouls, free throws and timeouts, so late scoring runs higher. Some coaches had habits that made it worse (he named Eddie Jordan, Jerry Sloan, Byron Scott).
- He found it in 2002 and bet both sides (first-half and second-half lines) for years. He says it made him millions; he claims a win rate near 70% early on and $1M days.

## How he found it
- No model at first. Years of **watching games with a purpose**: tracking how coaches managed the clock, then checking how the book's line was built.
- The tell was a **shortcut in how the price was made** (a fixed split rule), not a smarter forecast of the game.

## How it died (the most useful part)
- The books noticed the money and changed how they set halftime totals.
- He kept betting as if the edge were still there: lost a third of his bankroll in the last month of the 2003-04 season, started chasing losses, then took half of the 2004-05 season off.
- Lesson: **an edge based on someone else's shortcut lasts only until they fix the shortcut.** You need a live check that tells you when it is gone.

## How he rebuilt it, mechanically
- Waited for data: NBA play-by-play became public in 2002-03; by 2006 there was enough to model.
- Hired a math partner after six tryouts; about two years to build v1.0 of "Ewing", a possession-by-possession game simulator (tens of thousands of runs per game) with feeder models for lineups/minutes and rosters.
- A dry run in 2007 caught a bug: free-throw rate set to 88% instead of ~75%, so the model said "bet the over" on every game. **A model that agrees with itself on every bet is a bug, not an edge.**
- Went live late 2008 at roughly break-even; v2.0 (2009) did well. ROI later reported above 6% (2010-11), then 5.14% (2011-12), shrinking as he expected.
- Shifted from ~350 judgment bets a season to ~10x as many smaller bets: lower ROI per bet, more total profit, less luck.

## What we steal
1. **Hunt for the market maker's shortcuts.** Our `mm_model` says Kalshi lines are 6–16 points off our engine. Ask "what simple rule are they using?" e.g. same center move for every weekday, weekly line = daily line shifted, no extra width for weekends. Each rule is a testable lazy-split.
2. **Weekend vs weekday is our "first half vs second half".** Q012/Q014 already saw AAA rises carry ~23% into Sat–Mon numbers vs ~69% into Tue–Fri. If the line treats them alike, that is his exact edge shape.
3. **Kill switch.** Any live strategy gets a rolling check (e.g. last 20 bets' edge vs its noise band). If it goes flat, stop, don't chase.
4. **Sanity check:** if a strategy says "bet the same side every day", look for a bug first.

## Sources
- ESPN The Magazine, "Meet the world's top NBA gambler" (2013): https://www.espn.com/blog/playbook/dollars/post/_/id/2935/meet-the-worlds-top-nba-gambler
- A Game Advantage podcast ep. 12 (2018): https://agameadvantage.libsyn.com/012-haralabos-voulgaris

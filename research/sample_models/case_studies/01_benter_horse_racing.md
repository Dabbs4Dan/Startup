# Case 01 · Bill Benter: model + crowd blend (Hong Kong horse racing)

**Evidence grade: A** (his own 1994 paper with real numbers, later reprinted in an academic book; press accounts agree).
**Closest match to our strategy shape** (CLAUDE.md §6 item 4: our forecast picks the bet, the crowd checks it).

## The edge
- Hong Kong racing is pari-mutuel: the crowd's money sets the odds, the track keeps about 19%.
- Benter built a fundamental model of each horse's win chance, then **blended it with the crowd's odds**. The blend beat the crowd by enough to clear the 19% take.
- Proof it lasted: 5 seasons of live betting reported in the paper, 4 profitable, one losing season (about -20% of starting money). About 470 races bet per year. It kept running for many years after the paper.

## How he found it
1. Started from a published academic paper (Bolton & Chapman 1986, a multinomial logit for horse races) and copied its method.
2. Hand-built a database first. Data entry and checking were the slowest part. He needed several sources to fill gaps.
3. Tested inputs one by one, kept whatever made out-of-sample accuracy better. Many ideas did nothing (he flew to England to copy years of weather records; they had no effect on results). Others worked (e.g. days of rest since the last race).
4. Some inputs that mattered had no obvious reason ("number of past races"). He kept them because they held up on held-out races.

## How he measured it (the ruler)
- **The score that matters is the gain over the crowd, not the model's own score.** He scored every model with a log-likelihood "pseudo R²".
- From the paper (one sample): crowd alone 0.1218 · his model alone 0.1245 · **blend 0.1396 → gain 0.0178.**
- A paid tipster scored about the same as his model on its own (0.1014 vs 0.1016), but blended with the crowd the tipster added almost nothing (gain 0.0002) while his model added 0.0090. **Being "good" alone means nothing; adding new information to the crowd is the edge.**
- The raw model was biased toward the crowd and wrong exactly where it disagreed most. The blend fixed this. Lesson: never bet the raw model's disagreement.
- Held-out races always. Inputs to the blend had to come from a separate sample so the test was not inflated. He admits some overfitting always leaks in.
- Sample size: 500 to 1,000 races to start; accuracy barely improved past about 1,000.

## How it was made mechanical
- Second-stage logit: combined chance ∝ exp(a·log(model) + b·log(crowd)), normalized across the race. a and b fitted on past races.
- Bet every positive-expectation bet the blend found. Sizing = **fractional Kelly** (a fixed slice of full Kelly).
- Why fractional: if you overrate your edge by 2x, full Kelly can shrink your bankroll; drawdowns over 50% were common even so.
- Pool size capped bets: betting more moves the odds against you. In his example, two-thirds of the best bet size still kept about 90% of the profit.
- Time: about 5 person-years to build a database and a model with a real edge, about 5 more to reach high profit. Ran with several full-time staff.

## What we steal
1. **Our ruler for Track B and the strategy shape:** fit `crowd prob` (ladder price) + `our AAA forecast prob` in one logit on held-out days. The only number that counts is the log-likelihood gain over the crowd alone. If it is ~0, our forecast adds nothing, however accurate it looks on its own.
2. **Never trade the raw gap.** Trade the blended probability vs the price after fee.
3. **Size:** fractional Kelly, and cap by book depth (our order book recorder has this).
4. **Expectations:** he needed 500–1,000 races. We have ~115 days per market. Our results stay "hints" for a while; that is normal, not failure.

## Sources
- Benter, "Computer Based Horse Race Handicapping and Wagering Systems: A Report" (1994): https://www.gwern.net/doc/statistics/decision/1994-benter.pdf
- Book chapter listing (Efficiency of Racetrack Betting Markets, 2008): https://econpapers.repec.org/bookchap/wsiwschap/9789812819192_5f0019.htm
- Bloomberg Businessweek story (reprint pages): https://catalog.num.edu.mn/journal/Bloom_May_14_2018/303041/assets/basic-html/page-68.html

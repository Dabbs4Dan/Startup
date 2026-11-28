# Case studies: real edges that lasted (Chat 8, 2026-11-28)

Why this folder: we have not yet found a proven edge. These are documented edges that **held for a year or more**, each with (1) what the edge was, (2) how it was found, (3) how it was measured and made mechanical. Each file ends with "What we steal", tied to our data. Dan's ask, 2026-11-28.

Grades: **A** = paper / audited / own published numbers · **B** = serious press, self-reported numbers · **C** = journalism, small unaudited sums.

| # | Case | Grade | How long it worked | Edge type | Our track |
|---|---|---|---|---|---|
| 01 | [Benter, horse racing](01_benter_horse_racing.md) | A | 5 seasons in the paper, many more after | Own model **blended with the crowd** | B + strategy shape |
| 02 | [Voulgaris, NBA halftime](02_voulgaris_nba_halftime.md) | B | ~2002–2004, then a rebuilt model 2008–2012 | Market maker's **lazy rule** (50/50 split) | A, C |
| 03 | [Genscape, Cushing oil](03_genscape_cushing.md) | B | 20+ years as a paid product | **Know the number sooner** (measure it yourself) | B |
| 04 | [Gas price cycles](04_gas_price_cycles.md) | A (pattern, no P&L) | Seen 1996–2010 in studies | **Predictable pattern** in the thing AAA averages | B |
| 05 | [Thorp, Princeton/Newport](05_thorp_princeton_newport.md) | A- | 19 years, 3 losing months | **Fair price from a model**, hedge the rest | strategy shape |
| 06 | [Prediction-market arbitrage](06_prediction_market_arbitrage.md) | A | PredictIt 2016–22, Polymarket ~$40M in one year | Prices that **break their own rules** | A |
| 07 | [Weather traders](07_weather_market_traders.md) | C | Months, small money | Public forecast vs crowd, settle-source quirks | B |

## The pattern across all seven (plain words)

1. **The edge has a reason you can say in one sentence.** "Books split totals 50/50." "We see the tanks two days early." "$850 caps stop arbitrage." None were found by scanning thousands of cuts. Our bet grid and deep scan are useful for spotting leads, but a lead counts only once we can say *why* the crowd gets it wrong (this matches Dan's 11/28 rule: each lean must tell a story).
2. **The score is "better than the crowd", not "accurate".** Benter's tipster was as accurate as his model and added nothing. Measure the gain over the market price.
3. **Find the number first, then the edge.** Genscape and Benter spent years building data before any profit (Benter: ~5 person-years to a real edge). Our recorders and master are that phase. Normal, not failure.
4. **Read the rules and the settle source.** Weather traders lose on the station; PredictIt's edge *was* a rule. Our contract cards (COVERAGE.md) are this step.
5. **Mechanize early, small, many bets.** Thorp's 227 up months, Voulgaris going from 350 to ~3,500 bets. Fractional Kelly, capped by book depth.
6. **Edges die; watch for it.** Voulgaris lost a third of his bankroll by betting on a dead edge. Every live strategy needs a rolling "still there?" check.
7. **Capacity is small in thin markets.** Weather pros say fund-size money doesn't fit; Benter's bets were capped by the pool. Fuel ladders are thinner still: size the prize.

## Tests these suggest, ranked by what they change (proposed, not run)

| Rank | Test | Uses data we hold? | From case | What it decides |
|---|---|---|---|---|
| 1 | **Blend ruler:** logit of crowd price + our AAA forecast on held-out days; report log-likelihood gain over crowd alone | Yes (master: crowd center + inputs) | 01 | Whether our forecast can ever "pick the bet" (strategy shape #4) |
| 2 | **Ladder + cross-market sanity scan:** strike order, YES/NO pairs, state vs national gas, daily vs weekly vs monthly | Yes (order book tape, state ladders) | 06 | Whether free-money gaps exist at all after fees |
| 3 | **Midwest cycles still alive?** jumps in 7 cycling states by weekday; do they show in national the same day | Yes (50 state AAA series) | 04 | A new forecast input; may explain the gas weekend pattern |
| 4 | **Market maker shortcut hunt:** does the line move the same on weekend numbers as weekday ones | Yes (mm_model, Q012/Q014) | 02 | A Voulgaris-type structural edge |
| 5 | **Shape bet:** price every strike from our center + fitted spread; check if width is mispriced more than center | Partly (spread fit needed) | 05, 07 | Whether to bet the center or the width |
| 6 | Truckstop lead (running) | Running | 03 | Track B verdict ~Dec 6 |

Rule still applies: write the plan in `research/LOG.md` before running any of these.

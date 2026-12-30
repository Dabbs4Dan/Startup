# Should fuel get our next research sprint?

**Recommendation:** Give daily gasoline and diesel one focused paper test. Keep weekly gasoline as a check and log the other three. A permanent commitment needs fresh evidence. A liquid market can still have accurate prices.

## How we got here

The [original direction](https://github.com/Dabbs4Dan/Startup/blob/9e8bc059a512c1b34a5aa988c5157c63381745d7/CLAUDE.md) uses an independent AAA forecast to choose a side and a pricing pattern as a check. That combined strategy has no established profit. In [the original log](https://github.com/Dabbs4Dan/Startup/blob/9e8bc059a512c1b34a5aa988c5157c63381745d7/research/QUESTION_LOG.md), corrected Q013 says adding fuel futures to past AAA data still missed by 0.80¢ per gallon versus 0.58¢ for the market on gas and 0.67¢ versus 0.63¢ on diesel. Q020 highlights two simple historical patterns. This review tests simplified versions of the latter. It does not repeat the earlier averaging across multiple strikes per event.

| Usable events through Nov 27 | Daily | Weekly | Monthly |
|---|---:|---:|---:|
| Gas | 253 | 128 | 33 |
| Diesel | 110 | 15 | 3 |

Counts come from the [legacy scorecard](https://github.com/Dabbs4Dan/Startup/blob/9e8bc059a512c1b34a5aa988c5157c63381745d7/research/engine_room/market_scorecard.csv). The earlier threshold comparisons show weekly gas has room to trade at some times. More lines on one date still depend on the same underlying price. Some dates are shared across time horizons.

## Two separate $2,000 paper accounts

August 3 to November 27, 2026 by settlement date. Both replays use 25 contracts per entry with no increase after wins. Take only quotes with positive past volume and a spread above zero through 3¢. Use the displayed purchase price for the side, hold to settlement and apply a modeled immediate purchase fee plus a 1¢ per contract cost cushion. A purchase pays $1 on a win and zero otherwise. The spreadsheet columns ending in cents are in cents, except the AAA threshold which is dollars per gallon. Compare the two records separately, never add them.

- **Reference** checks all six series at 6 p.m. Eastern on the day before settlement. Take the favorite on the highest-volume eligible line in the legacy table, skipping the event if that line fails the filter. This measures the final night, not the whole weekly or monthly trading period. It allowed multiple series for one fuel and settlement date.
- **Leads** takes at most one bet per fuel per date. Of the three busiest eligible lines, take the highest-ranked qualifying one. Gas at 10 p.m. Eastern requires NO to be favored. Diesel at 6 p.m. Eastern takes the favorite at an ask of 75–90¢ inclusive. No other forecasts, external signals or price motion tests. Ranking uses volume so far. The legacy side label breaks exact midpoint ties toward NO.

| Result | Reference | Leads |
|---|---:|---:|
| Bets / wins | 183 / 162 | 132 / 122 |
| August 3–31 | −$45.54 | −$16.39 |
| September | +$112.56 | +$82.93 |
| October | −$33.48 | +$58.56 |
| November 1–27 | +$27.18 | +$30.78 |
| Change in balance | +$60.72 | +$155.88 |
| Largest fall from a prior daily high | $94.65 | $53.60 |
| Highest entry cost across one night's positions | $84.71 | $47.70 |
| Total with 2¢ extra cost beyond the 1¢ cushion | −$30.78 | +$89.88 |

Of the 132 lead bets, gas produced $102.92 on 89 bets and diesel $52.96 on 43. Average win $3.00, average loss $20.99. This is heavily selected history following thousands of tests. The reference has 163 daily, 17 weekly and three monthly bets, none in monthly diesel. Simplified uncertainty of two standard errors allowing for shared results within calendar weeks is about ±5.60¢ per contract around the leads' +4.72¢. Only 17 weeks, potential dependence across weeks and selection make this an illustration, not a validation interval. The [builder](https://github.com/Dabbs4Dan/Startup/blob/9e8bc059a512c1b34a5aa988c5157c63381745d7/tools/backtest_master.py) allows hourly quotes up to six hours old. Sizes, simultaneous fills and exact historical fees are unverified. Results are before tax, data and research costs. The reserved period was not used.

The [standard fee schedule](https://kalshi.com/docs/kalshi-fee-schedule.pdf) informs the estimate. For each single order we round 7% × contracts × price × (1 minus price) up to a whole cent as a conservative approximation. Price is in dollars. No second spread charge. This is not an exchange statement.

## Planning example

Assume 30 positions of 25 contracts each in one month, with the same average all-in cost as the leads rounded to 87.7¢. If 27 win, the gain is $17.25. If 26 win, the loss is $7.75. If 25 win, the loss is $32.75. A 90% win probability is an assumption. If prices rise or there are fewer opportunities, profits change. There is no demonstrated positive expected return.

## Reproduction

Run python3 focus.py /path/to/slices.csv.gz from this directory using the [exact research-only input](https://github.com/Dabbs4Dan/Startup/blob/9e8bc059a512c1b34a5aa988c5157c63381745d7/data/lake/master/slices.csv.gz). The script checks its SHA-256 and cutoff. It overwrites fuel-replay.csv. No credentials or network are needed for the calculation.

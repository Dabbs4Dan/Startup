# Lemon Labz | First market survey
30 December 2026 UTC. Run python3 scan.py and python3 quotes.py in a fresh directory with curl and Python 3.9+. They overwrite the corresponding CSV files. No credentials or orders. Pass space-separated series tickers to quotes.py for a different sample.

## What we measured
The public series catalog returned 18,523 unique tickers. The ordinary open events endpoint returned 17,978 distinct event IDs across 5,552 series in 90 pages starting at 01:08 UTC. Elections accounted for 7,081 and sports 5,823. Some series span category labels. Sum events across rows and count unique series separately. Categories fall back to series metadata. This rolling inventory excludes multivariate combinations and can change during pagination. Reject a run if the console reports more pages.

At 01:07 UTC, 125 of 578 contracts sampled across 11 selected series passed an exploratory screen. We required positive displayed sizes of at least ten on each side, a positive YES spread up to three cents and some reported 24-hour volume. Median spread covers all valid two-sided quotes. This measures research feasibility only. No fee deductions, fill simulation, full depth, or prediction. BTC was capped at 200 contracts. Zero results apply only to that ticker and time.

| Sample | Passing contracts | Distinct events passing | Interpretation |
|---|---:|---:|---|
| NBA | 50 | 30 | First choice for repeated game observations |
| NFL | 31 | 16 | Useful comparison, clustered by week |
| BTC thresholds | 19 | 2 | Common underlying price, many related strikes |
| NYC and Chicago highs | 5 | 2 | Daily observations with forecast vintages |
| CPI | 7 | 3 | Slow accumulation of independent releases |

## Next bounded test
For seven days record displayed prices 60 minutes before NBA games. Use one side per game, selected before seeing outcomes. Count a game once even if both sides qualify. Report missing quotes and the fraction passing the same screen. Confirm schedule timestamps, cancellations, settlement rules and maker/taker fees before estimating returns. This checks coverage only. If feasible, lock a fresh sample for testing whether quoted probabilities match realized frequencies. Do not infer an edge from seven days.

The [Kalshi study](https://cepr.org/publications/dp20631) motivates comparing favorites and longshots separately by execution role. [Multiple testing research](https://doi.org/10.1093/rfs/hhv059) motivates committing to one test before seeing results. The old grid's 77 apparent winners fell below its own simulated 95th percentile of 111. Preserve the fuel holdout.

## Reuse
Keep the single-series history puller's pagination ideas, scorecard comparisons and replay count checks. Replace fuel-specific inputs, recheck historical size assumptions and keep the demo node off. The old Drive bot comparisons suggest timestamping forecast distributions for weather and removing bookmaker margins before using external sports probabilities. Neither bot was independently validated.

The historical cutoff returned 23 November 2026 UTC for settlements and trades. Three archived markets each for NBA and NYC highs returned outcomes. Refresh the cutoff before joining recent and archived records. Quote history and fill quality remain unverified. See [events](https://docs.kalshi.com/api-reference/events/get-events) and [authentication](https://docs.kalshi.com/getting_started/quick_start_authenticated_requests).

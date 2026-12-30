# Lemon Labz | What earns a test

A candidate is a contract type, a proposed reason for a pricing mistake, a measurable input and a decision time. We compare that combination across families. A category alone cannot win. The first question is whether a fair test is possible.

## Three decisions

1. **Watch.** At a snapshot, require a positive two-sided spread of at most 3 cents, at least 10 contracts displayed on both sides and positive reported 24-hour volume. These provisional cutoffs favor small, immediately executable trades. Keep failures in the data. Wide quotes may warrant a separate maker study. A listed quote is never proof of a fill.
2. **Investigate.** Prioritize families with multiple events that each pass at least three times in a day. Three snapshots measure persistence only. Distinguish new events from the same event observed for days. Group both teams by game, strikes by release and related events by common driver. Flag missing quotes, timing gaps, small samples and incomplete pages. Include less liquid candidates separately when the proposed method requires them.
3. **Test.** Write down the mechanism, information available then, exact decision time, side selection, baseline, fee schedule, size, fill assumption, settlement source, exclusion rules and failure criterion before looking at outcomes. Check that enough independent observations can resolve a useful effect. Estimate using actual ask for buys and bid for exits, applicable fees and slippage. Do not subtract the spread twice. Lock a later validation period, track all attempted hypotheses and keep the fuel holdout sealed.

## Different questions need different data

| Method | First comparison | Missing evidence that blocks a claim |
|---|---|---|
| Fundamental or external model | Weather buckets versus forecast probabilities issued before the decision | Archived forecast vintages, station and rounding rules |
| Behavioral calibration | NBA and NFL prices versus realized win rates at a common pregame time | Actual game start, one side per game, outcomes and fees |
| Momentum | Does a price change persist into the next 15 minutes relative to no change? | Matched quote times, executable prices, control for time to close and simultaneous news |
| Order book | Does bid versus ask size predict the next move beyond price alone? | Deeper levels, trades and faster synchronized observations |
| News | CPI or economic release surprise versus price response | Timestamped prior expectations, original release and sub-minute quotes |
| Market making | Does spread earned exceed fees and losses after a fill? | Queue position, cancellations, fill probability and price moves after fills |
| Structural | Do prices violate a known relationship across strikes? | Same source and cutoff, logical proof, synchronized size and costs on every leg |

## First bounded comparison

Over seven days compare how many distinct NBA and NFL games keep a usable quote across three or more observations in a day. Report numerator and denominator, missed windows and incomplete coverage. Compare weather separately by city and date. Use outcomes only in a later predeclared experiment. This initial pass cannot support a one-hour-before-start claim without a verified schedule. A weak result means change the data collection or drop that pair, not tune thresholds until it wins.

## Live operation

The local macOS user agent com.lemonlabz.observe runs observe.py every 900 seconds while available. It uses public GETs, no secrets. At login it starts again. Sleep and connectivity can leave gaps. Inventory refresh is due after six hours. The events endpoint excludes combination products. Each pass includes nine reference tickers, the largest series by event count in each category and up to four least recently observed series per category, deduplicated. A page covers at most 200 open contracts per series. Selection is deliberate, so market-wide proportions cannot be inferred from this sample. Check the more flag. The daily summary ranks coverage, not potential returns.

Local data lives in ~/Library/Application Support/Lemon Labz. The scanner retains its own compressed snapshots and summaries for 45 days. Run python3 review.py for a rolling day of evidence. Check latest.json, scanner.log and errors.log. Daily review is scheduled separately in Codex at 9 a.m. local time. To pause sampling run launchctl bootout gui/$(id -u)/com.lemonlabz.observe and to resume run launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.lemonlabz.observe.plist. Bootout lasts until the next login. Pause the Codex review separately in Scheduled.

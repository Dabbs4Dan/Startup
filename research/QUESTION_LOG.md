# Question log (quick questions on data we already hold)

Home of the `test` command. One question, one short answer, date and time stamped, newest first.
This is NOT a strategy test. It is Dan probing the data. A finding here is a **look-back**: it becomes a lead only
after it also holds on new days. Dan's reading copy: Google Sheet "Kalshi – Question Log" (same rows, newest on top). Sheet only, no Google Doc (Dan, 2026-11-28).

**How an answer is made:** `python3 tools/ask.py` on `data/lake/master/slices.csv.gz` (the 3 busiest lines of each
event at each time slot). The event is the sample. Cost = ask + taker fee. Noise = 2 standard errors across events.

**Guard rails (kept here, nowhere else):**
- **Trial count:** about 3,300 cuts were run before this log (deep scan 1,980 + slice scan 1,328). Each question adds 1; the bet grid (Q004) added its 2,424 readable cells. The 11/28 re-run of the deep scan (about 2,010 cuts on a changed day set) is counted again. Q010 and Q011 added about 260 groups. Q012 added about 40. Q013 added about 60. Q014 added about 30. The re-runs on corrected data are counted again (about 350). Q015 added about 60. Q016 added about 10. Q017 added about 25. Q018 added about 8. Q019 added 5. Q020 added 9. **Count now: 8,877.**
- **Baselines any idea must beat:** (1) the crowd's own price, (2) "no change", (3) "skip the long shots".
- **Vault:** events that settle after 2026-11-27 have never been looked at. Only they can turn a look-back into a lead.
- **Data correction (2026-11-28, 12:56 PM ET):** the builder was mixing three futures sources at random on days they overlapped (25-56% of days since Jul 2024 did not match the clean Yahoo daily file, and past values could change between rebuilds). Fixed in `tools/backtest_master.py` with a check that fails the build if it happens again. Master is now **m20261128-cb6e05f7**. Entries that used daily futures carry a re-run line: Q008, Q012, Q013, P09, P20, P21. Q010 also got a re-run because AAA history now reaches back to Jan 2023.
- **Additive only (Dan, 2026-11-28):** an entry is a dated observation with its sample size. It never closes a door.
- **Read of a result:** "edge beyond noise" = bigger than its noise band; "inside noise" = luck not ruled out; under 30 events = too few.

---

### Q020 · 2026-11-29 03:35 PM ET · Which simple bets look playable on a given evening? (diesel daily favorite by price band; gas daily NO-favorite at 10 PM)
- **Asked by Dan:** "how can we find a trade tomorrow that is guided by our system across the 6 types of markets ... seems like we haven't landed at the most basic thing yet"
- **Answer:** two simple bets stand out in the look-back. (1) Diesel daily, 6-10 PM, buy the favorite on a busy line when it costs 75-90c. (2) Gas daily, 10 PM, buy the NO side when NO is the favorite. Everything else is skip or too thin.
- **Numbers (win % vs % needed incl. fee, edge, noise, events):** diesel daily favorite 75-90c at 6 PM 93.0 vs 84.3 (+8.6, noise 6.5, 64 events); at 10 PM 93.0 vs 85.6 (+7.4, noise 6.4, 57). Other bands: 50-75c +9.5 / +10.9 but noise 12-13 (inside); 90-96c +1.1 at 6 PM (inside), +6.5 at 10 PM; 96-100c +2.5 / +0.5. Gas daily NO-favorite at 10 PM 90.2 vs 84.5 (+5.7, noise 3.6, 207 events).
- **Catch:** look-back after about 8,900 cuts, so some "winners" are luck. Neither has been checked on vault days (after 2026-11-27). A 1-in-10 loss costs the whole stake, so small size until the forward record agrees.
- **Data + master version:** `tools/ask.py` on `data/lake/master/slices.csv.gz`, master m20261129-ece56965.

### Q019 · 2026-11-29 03:25 PM ET · Diesel daily: do bettors who trade early in the day make more than those who trade in the evening?
- **Asked by Dan:** "does that mean earliest traders make more than evening? Which may contradict an earlier finding"
- **Answer:** no. Takers (people who hit the posted quotes) made money in every time slot, a little more in the evening, but every slot is inside its noise band. The crowd being less sure early in the day does not mean the early price is wrong: the early price is also wider.
- **Numbers (diesel daily tape, 61 days, Sep 28 - Nov 27, after taker fee, per $ risked):** before 10 AM +4.8% (noise 7.0, 63% of days up) · 10 AM-1 PM +1.5% (noise 9.5, 47%) · 1-6 PM +1.2% (noise 10.1, 59%) · 6-10 PM +8.5% (noise 8.8, 60%) · 10 PM-close +5.0% (noise 8.7, 53%). 0.6-1.1 million contracts per slot.
- **Catch:** fits the earlier findings, no contradiction (diesel favorites beat their price overall; the gas lean is late evening). Only 61 days and one falling-heavy stretch. Fee is the plain taker fee without rounding up per order. Only the daily market has a tape; the weekly has none yet.
- **Data + master version:** `data/kalshi_twins.db` (`kalshi_trades` joined to settled `kalshi_markets`), vault days excluded, computed inline, master m20261129-ece56965.

### Q018 · 2026-11-29 03:10 PM ET · Diesel weekly: how early in the week is it "already answered"?
- **Asked by Dan:** (after seeing no sellers on the weekly favorites Sunday afternoon) check "how early in the week these bets get already answered".
- **Answer:** the weekly is wide open early in the week and locks up over the weekend. The unsure zone (lines priced between 5c and 95c) is about 30c wide 7 days out, 20c at 4 days, 14c at 3 days, 10c at 2 days, 6c on Sunday (1 day left). On Sunday about 1 in 3 snapshots has at most one unsure line left.
- **Numbers:** 16 diesel weekly events (Aug-Nov 2026), about 80 snapshots per days-left bucket. Median unsure lines: 15 (7 days) > 10 (4) > 7 (3) > 5 (2) > 3 (1).
- **Catch:** only 16 weeks, one fuel. The weekly settles on Monday's AAA number, the same number as Monday's daily market. Sunday 11/29 (5.62 Yes at 98-100c, 5.64 Yes at 0-2c) is a normal Sunday, not an odd one.
- **Data + master version:** `data/lake/master/ladder_snapshots.csv.gz`, master m20261129-ece56965, computed inline.

### Q017 · 2026-11-29 03:10 PM ET · How close is the diesel crowd's guess of tomorrow's AAA, and do the 2c long shots ever hit?
- **Asked by Dan:** "How are they so confident? ... what if I took yes above 5.64" and "who is they, the market maker or the bettor?"
- **Answer:** the diesel daily crowd is close but not perfect, and its cheap long shots almost never hit. The nearest 2c long shot at 10 PM won 0 of 202 times on 113 days.
- **Numbers (diesel daily, Aug 4 - Nov 27, about 100 days):** crowd miss by hour, average / median: 10 AM 0.63c / 0.35c, 3 PM 0.61c / 0.33c, 6 PM 0.51c / 0.26c, 11 PM 0.39c / 0.22c. Misses over 1c: 19% of days at 3 PM, 10% at 11 PM. Nearest cheap line (cost 3c or less, about 2c on average) won: 10 AM 1.8%, noon 1.6%, 3 PM 1.1%, 6 PM 1.0%, 10 PM 0.0%, close 0.5%. With the fee that is -50% to -100% per bet. Diesel weekly: 2 wins in about 170 tries, both at noon early in the week.
- **Who sets the price:** the resting orders come in the same round sizes on every line (12,450 / 4,450 / 6,000 contracts on 11/29), the sign of one market-making bot posting a grid. Takers (people who hit those quotes) made +6.1% and makers -7.2% on 63 days of the diesel daily tape (noise 4.9, takers up on 70% of days). So the bot posts the price and informed bettors push it.
- **Catch:** the last 4 days (misses of 0.04-0.2c) were better than usual. The crowd center is read off a 0.5c ladder, so misses under about 0.25c are near the ruler's limit. A crowd miss is not the same as a long shot hitting; the market puts its cheap lines far enough out.
- **Data + master version:** `research/engine_room/morning_check.csv` (Q015 table), `data/lake/master/ladder_snapshots.csv.gz`, `market_scorecard.csv`, master m20261129-ece56965, computed inline. AAA diesel is reported to 4 decimals and Kalshi settles to 4 (contract cards).

### Q016 · 2026-11-28 02:45 PM ET · Truckstop repricing hours: when during the day do truckstop prices change?
- **Asked by Dan:** "Hunt" (find what the crowd reads between late morning and 6 PM). This part uses data we already record.
- **Data:** our hourly truckstop recorder, Nov 25 3:30 PM to Nov 28 2 PM ET (about 3 days): Love's 576 stores, TA 111 stores. A change is counted in the hour our snapshot first shows it, so the real change is up to an hour earlier.
- **Diesel changes come in two daily waves.** Love's diesel: 10 AM to noon ET (5-9% of stores each hour) and 4 to 5 PM ET (9% and 5%); every other hour 0.0-0.5%. 79-81% of all Love's diesel changes were first seen between 11 AM and 6 PM. TA diesel: almost all at noon ET (13% of stores); 87% between 11 AM and 6 PM.
- **How much moves:** about a third of Love's stores change diesel in a day (181 and 208 of 576 on the two full days), 7.6c on average, 94% of the changes down (a falling week). TA: 13 to 24 of 111 stores, 15c on average.
- **Gas at Love's changes around the clock,** most around 6-8 AM and 10 PM-midnight ET (7-14% of stores an hour); 32% of changes between 11 AM and 6 PM.
- **How it lines up:** the diesel crowd's miss is flat until about 1 PM and then shrinks through 6 PM (Q015), and unexplained crowd moves bunch around noon and 6 PM (P05). Both sit right after the two diesel waves.
- **Sample and what is open:** about 3 days, one falling week, two chains (about 690 of the 9,000+ truckstops in the OPIS diesel survey). Whether the waves keep their hours on rising days is open; the recorder adds a day every day.
- **Data:** `python3 tools/truckstop_hours.py` → `research/engine_room/truckstop_reprice_hours.csv`. Source hunt write-up: `research/2026-11-28_same-day-price-sources.md`.

### Q015 · 2026-11-28 02:39 PM ET · Morning check: is the national crowd slow in its first hours after a drop?
- **Asked by Dan:** "Ok check morning" (Q014 saw the state crowd lag in the morning after a drop).
- **Data used:** the 5-minute recordings hold one full usable day so far (Nov 26; later days are in the vault), so the hourly Kalshi history was used instead: every bet day, every hour from 9 AM to 11 PM, the crowd's center by the same rule as the master. 263 gas days and 116 diesel days. A readable center exists at 9 AM on 63% of gas days and 50% of diesel days, at 10 AM on 80% and 75%.
- **The deciding number (written before running): the crowd's miss after a drop, in the morning.** Gas: 0.03c too high at 9 AM (noise 0.13, 97 days), 0.09c at 10 AM (noise 0.11, 126 days), 0.01c the other way at 10 PM (noise 0.05). Diesel: 0.07c too low at 9 AM (noise 0.23, 37 days), 0.02c too high at 10 AM (noise 0.20, 54 days). So after a drop the national crowd has the move priced from its first hour: it expected -1.31c at 9 AM and -1.34c came (gas). The morning lag seen in the state markets does not show here.
- **The crowd gets sharper through the day, mostly between late morning and 6 PM.** Same days at every hour. Gas, 207 days: average miss 0.60c at 10 AM, 0.46c at noon, 0.38c at 2 PM, 0.28c at 6 PM, 0.25c at 10 PM; sharper by evening on 69% of days. Diesel, 85 days: 0.63c at 10 AM, 0.63c at noon, 0.52c at 2 PM, 0.39c at 6 PM, 0.34c at 10 PM; 65% of days. About nine tenths of the day's sharpening is done by 6 PM. Those are the hours when the station prices that make up tomorrow's AAA number are being set.
- **Gas after a rise: the crowd stays too high all day and does not correct by the close.** 0.21c too high at 10 AM (noise 0.34), 0.16c at 10 PM (noise 0.10), 0.25c at 11 PM (noise 0.10; real number below the crowd on 69% of 71 days; first half 0.30c, second half 0.20c). On the center line at 11 PM: NO +40.5 per $100 (noise 32.1; 69 nights, won 75%; halves +55.7 and +25.8), YES -58.4 (noise 19.0). At 10 PM: NO +34.9 (noise 32.7), YES -44.5 (noise 21.4). The same nights as P17 and Q005, seen with a cleaner bet.
- **Diesel after a rise leans the other way early:** at 9 AM the crowd expected +1.1c and +2.0c came (0.86c too low, noise 0.42, 14 days, a readable center on only 14 of 45 such mornings); level by 8 PM.
- **Sample and what is open:** look-back, about 60 groups. The gas after-a-rise nights are the ones already seen in P17 and Q005, so this is the same observation with a different ruler. Which input the crowd picks up between late morning and 6 PM is open: station prices and truckstop repricing are the first places to look (the truckstop recorder is hourly).
- **Data:** `python3 tools/morning_check.py` → `research/engine_room/morning_check.csv` (`lab.morning_check`), `morning_check_summary.csv`. Sheet tab "AAA moves", part J. Raw national files with the vault cutoff applied in the tool.

### Q014 · 2026-11-28 12:50 PM ET · State gas markets: does "weekend numbers after a rise" show there too?
- **Asked by Dan:** "States" (test the Q012 gas weekend group on the 2,629 state days).
- **What was built:** `tools/state_check.py`, from the raw files of Kalshi's 50 state gas ladders (Aug 24 to Nov 14 2026). For every state and day: the state's own AAA numbers, the move heading in, the crowd's center built with the same rule as the national markets, and YES / NO on the one line nearest the center. Fifty states share each calendar day, so the day is the sample.
- **How much is usable:** at 10 AM only 52% of state-days have a readable center (1,330 of 2,561); at 10 PM 83%. State mornings are thin.
- **The deciding number (written before running): weekend numbers after a rise, 10 AM.** 67 state-days on 22 calendar days. The state's last move was +1.6c, the crowd expected +0.5c more, +0.4c came. The crowd was 0.13c too high (noise 0.28). Same direction as the national group (0.52c too high) at about a quarter of the size, and inside its noise. First half 0.14c, second half 0.10c. So the national group stays a 19-day observation: the states neither repeat it clearly nor go against it.
- **The AAA side does repeat, on 50 separate price series:** a rise mostly stalls going into a weekend number. About 23% of the last rise came again on Saturday-to-Monday numbers, against about 69% on Tuesday-to-Friday numbers. The state crowd already expects that stall (it priced 30%).
- **Something different showed more clearly:** at 10 AM the state crowd lags after a drop. Weekend numbers after a drop: 468 state-days on 32 calendar days, crowd expected -0.7c, -1.05c came, so 0.36c too high (noise 0.17), below the crowd on 81% of days, in both halves (0.46c and 0.25c). By 10 PM it is gone (0.02c, noise 0.08). Reads as slow morning quotes in thin markets. Buying NO there at 10 AM: -7.8 per $100 (noise 25.4); the wide price gaps take it.
- **An echo of the evening pattern (P17):** at 10 PM after a rise on Tuesday-to-Friday numbers, YES on the center line paid -55.2 per $100 (noise 12.4; 129 state-days, 39 calendar days) with the crowd 0.13c too high (noise 0.18). NO there: -6.4 (noise 15.8).
- **Cost in state markets:** at 10 PM both sides of the center line lose in most groups (YES -25 to -55, NO -6 to -30). The price gaps are wide.
- **Sample and what is open:** look-back, about 30 groups, one falling autumn (so few rises: 67 morning state-days). 9 of the 19 national days sit inside this window and the national number is a blend of the states, so this is a related look, not a fresh one. Assumed, not checked: state numbers post on the national schedule (about 3:30 AM).
- **Data:** `python3 tools/state_check.py` → `research/engine_room/state_weekend_check.csv` (`lab.state_weekend_check`), `state_weekend_check_summary.csv`. Sheet tab "AAA moves", part I.

### Q013 · 2026-11-28 12:46 PM ET · Combine test with futures added: does wholesale help history's guess?
- **Re-run on corrected data (12:56 PM ET, master m20261128-cb6e05f7); these numbers replace the ones below:** average miss diesel 0.74c with history alone, 0.67c with futures, crowd 0.63c; gas 0.81c, 0.80c, crowd 0.58c. Gap 0.5c or more, history + futures. Diesel: 43 days, on our side 62%, by 0.42c (noise 0.30), halves 81% / 42%, busy-line bets -44.4 (noise 17.3); center line -16.0 (noise 27.3, won 55% of 38), gap 1c+ +31.7 (noise 41.2, won 86% of 14). Gas: 89 days, on our side 53%, by 0.06c (noise 0.24), halves 64% / 41%, busy-line bets -29.4 (noise 28.9); center line -10.5 (noise 21.2, won 52% of 89), gap 1c+ +10.0 (noise 37.7, won 62% of 29). Same reading: a little closer in diesel, no closer in gas, about break-even to slightly behind on the center line and inside its noise, good in the first half of days and a coin flip in the second.
- **Asked by Dan:** "Ok futures" (the next step after Q012).
- **What changed:** history's guess got four more inputs, all known at the 10 AM bet: the change in the fuel's own futures (RBOB for gas, HO for diesel) over the last close, days 2-3, days 4-7 and days 8-14. Same days, same bands, same rules as Q012; refit every day on earlier days only.
- **What the fit learned:** each 1c move in futures at the last close shows up as about 0.04c (diesel) and 0.05c (gas) in the next AAA number; the days before add 0.02-0.03c, then under 0.02c. With futures in, the carry of the last AAA move drops (diesel 0.85 to 0.75 after a rise and 0.92 to 0.72 after a drop; gas 0.72 to 0.60 and 0.90 to 0.69). Part of what looked like carry is wholesale still arriving.
- **Deciding number 1, the typical miss:** diesel average miss 0.75c with history alone, 0.67c with futures (closer than plain history on 63% of days); the crowd 0.63c. Gas 0.81c and 0.81c; the crowd 0.58c. Middle-value miss: diesel 0.51c, 0.50c, crowd 0.35c; gas 0.56c, 0.54c, crowd 0.37c.
- **Deciding number 2, days with a gap of 0.5c or more:** diesel 46 days, the real number on our side of the crowd 67% of the time (noise 15), by 0.43c (noise 0.27); first half of days 83%, second half 50%. Gas 84 days, 57% (noise 11), by 0.11c (noise 0.25); first half 73%, second half 44%. Bets on the 3 busy lines: diesel -35.2 per $100 (noise 19.1), gas -22.0 (noise 31.6).
- **Second look, added after the first run:** the busy-line bets mostly show the general cost of YES on busy lines, so the same gap was also tried on the one line nearest the crowd's center (about a 50c contract, 4c between bid and ask). Yardstick: always buying YES there paid -33.3 per $100 in diesel (noise 19.9) and -16.6 in gas (noise 16.1); always NO -1.8 and +0.4. Our side, with futures, gap 0.5c or more: diesel -5.5 (noise 26.1; won 61% of 41 days), gas -0.9 (noise 22.9; won 55% of 84). Gap 1c or more: diesel +12.0 (noise 41.1; won 75% of 16), gas +4.7 (noise 35.3; won 57% of 35). First half of days +22.8 and +7.6; second half -32.5 and -7.6.
- **What the data shows:** futures made the guess a little better in diesel and no better in gas. On the right line the gap is about break-even, inside its noise. In both fuels our guess did well in the first half of the days and was a coin flip in the second half, when prices fell steadily and the crowd's typical miss shrank to 0.2-0.4c.
- **Sample and what is open:** look-back, about 60 groups; the center-line bet is a second look. Not in the guess yet: truckstops, station prices, the futures move on the bet day itself, and separate speeds for futures rises and drops. The early-against-late split is the thing to watch as new days arrive.
- **Data:** `python3 tools/combine_test.py` → `research/engine_room/combine_test.csv`, `combine_test_summary.csv`. Sheet tab "AAA moves", part H. Master m20261128-0345b9a1.

### Q012 · 2026-11-28 12:39 PM ET · Combine test: the last move's size, the weekday and the crowd's carry, in one number
- **Re-run on corrected data (12:56 PM ET, master m20261128-cb6e05f7):** history alone, gap 0.5c or more. Diesel: 52 days, on our side 66%, by 0.36c (noise 0.25), halves 79% / 52%, busy-line bets -37.3 (noise 15.8); center line -6.3 (noise 24.7, won 60% of 47), gap 1c+ -1.8 (noise 38.9, won 65% of 17). Gas: 79 days, on our side 51%, by 0.10c (noise 0.23), halves 61% / 38%, busy-line bets -12.8 (noise 33.6); center line -5.7 (noise 23.5, won 54% of 79), gap 1c+ -4.2 (noise 44.5, won 47% of 34). The gas weekend-after-a-rise group is unchanged (19 days, crowd 0.52c too high).
- **Asked by Dan:** "another test to combine and really carefully explain to me what's happening."
- **How it works:** every morning two guesses for tomorrow's AAA change are put side by side. **History says** comes from AAA days only, never Kalshi: how much of the last rise or drop usually comes again (latest fit: 85% after a diesel rise, 92% after a diesel drop; gas 72% and 90%) plus what that weekday usually adds (diesel Tuesday +1.6c, Monday -0.6c; gas Wednesday +0.6c, Saturday -0.4c). It is refit each day on earlier days only. **Crowd says** is the crowd's expected change at 10 AM (the open gap ratio is this number divided by the last move). **Gap** = history minus crowd. 87 diesel and 180 gas days have both.
- **The deciding number (written before running): days where the gap is 0.5c or more.** Diesel, 52 days: the real number landed on history's side of the crowd's guess 66% of the time (a coin flip is 50%, noise 15), by 0.36c on average (noise 0.25). First half of days 79%, second half 52%. Buying history's side on the 3 busy lines: -37.3 per $100 (noise 15.8). Gas, 77 days: 50% (noise 12), 0.11c (noise 0.24); first half 61%, second half 36%; bets -3.9 per $100 (noise 40.5).
- **Who was closer on all days:** the crowd. Typical miss in diesel: crowd 0.35c, history 0.51c. Gas: crowd 0.37c, history 0.56c. History was the closer one on 39% and 36% of days. Moving the crowd's guess a quarter of the way toward history: diesel 0.42c, gas 0.36c.
- **What the data shows:** the crowd already prices the carry and the weekly rhythm. In diesel, history leaned the right way two days in three, but by a third of a cent: less than one half-cent line and less than the cost of the bet.
- **Where the three together point at something:** gas weekend numbers (Saturday to Monday) after a rise, 19 days. Last move +1.5c, the crowd expected +0.7c more, +0.2c came. The crowd was 0.52c too high (noise 0.30; first half 0.55c, second half 0.49c) and the real number came in below the crowd on 79% of those days. YES on the busy lines there: -73 per $100 (noise 16). NO: +67 (noise 94, carried by one very large winner). Next to it, gas midweek numbers after a rise (30 days): crowd +2.3c, +2.25c came. Diesel weekend numbers after a drop (22 days): crowd 0.16c too high (noise 0.19).
- **Sample and what is open:** look-back, about 40 groups. The weekend group was seen after looking at 12 groups per fuel and it echoes Q010, so it is one observation, not two. "History says" has no futures (the 2-3 day delay, P09) and no truckstops in it yet; each can be added and scored the same way.
- **Data:** `python3 tools/combine_test.py` → `research/engine_room/combine_test.csv` (`lab.combine_test`), `combine_test_summary.csv`. Sheet tab "AAA moves", parts F and G. Master m20261128-0345b9a1.

### Q011 · 2026-11-28 04:22 AM ET · Open gap ratio: our first hand-built ratio, one per market
- **Asked by Dan:** "our first hand assembled ratio ... the ratio of change from previous day close to new day market open ... 6 ratios across the 3 most liquid markets for the whole dataset."
- **How it is built:** ratio = (the crowd's line this morning minus the crowd's line at last night's close) divided by (the AAA move that posted overnight). The crowd's line is the center of the ladder, set by the busy lines. Last night's close: for daily markets the previous day's market at its close; for weekly and monthly the same market at 10 PM. This morning: the 10 AM slot, because at the 8 AM open only about half the days have real two-sided quotes (diesel 59 of 117, gas 198 of 271). Only days where AAA moved 0.3c or more. 1,006 market-days have a ratio.
- **Daily markets:** the ratio is tight. Median 0.79 in diesel (74 days) and 0.82 in gas (153 days); the middle half of days sits between 0.5 and 1.2. Reading: each morning the crowd expects about 80% of the move that just posted to come again. The real carry in AAA is about that size too (Q010). The crowd's gap follows the AAA move closely (rank link 0.88 and 0.86).
- **Weekly and monthly markets:** the ratio sits near zero with a wide spread: median -0.02 (diesel weekly), 0.07 (gas weekly), 0.19 (gas monthly), 0.23 (diesel monthly); link 0.04 to 0.20. Reading: one night's AAA change rarely moves the crowd's end-of-period guess, so most of each daily change was already expected.
- **Does the ratio point at the crowd's miss?** Not alone, so far: the link between the ratio and the 10 AM miss is 0.05 to 0.06 in daily markets and -0.02 to 0.25 in the others.
- **Groups that stand out:** gas daily after a rise with a ratio of 0.5 to 1 (14 days): the crowd expected +2.8c more and +2.0c came; YES on the busy lines -62 per $100 (noise 25), favorites -20.5 (noise 18.7). Gas weekly after a rise where the line moved the other way (24 events): the crowd ended 1.1c too high (noise 0.9). Diesel daily after a drop with a ratio of 1.5 or more (8 days): favorites +17.2 per $100 (noise 7.3).
- **Sample and what is open:** look-back, about 60 groups. The same formula reads as carry in daily markets and as response in weekly and monthly ones. It is now stored per market-day (`lab.open_gap_ratio`, joins the busy-line table on event + day), so it can be combined with the size bands, the weekday and futures.
- **Validated (11/28, Chat 8):** math re-done from raw columns, no peeking, same in each half of the days (diesel 0.71 → 0.87, gas 0.78 → 0.86), last night's close sat 0.18c from the AAA that posted. Crowd expects vs real next move: diesel 0.71 vs 0.86 (crowd too timid), gas 0.79 vs 0.71 (crowd too eager). Hint, fits the favorites story. Now on Build Board tab Key Ratios.
- **Data:** `python3 tools/open_gap_ratio.py` → `research/engine_room/open_gap_ratio.csv`, `open_gap_ratio_summary.csv`. Master m20261128-0345b9a1.

### Q010 · 2026-11-28 04:22 AM ET · AAA change table: how the number moves, in size bands, and what the crowd did
- **Re-run on a longer history (12:56 PM ET, master m20261128-cb6e05f7); these numbers replace the ones in points 1 to 4:** AAA history now reaches back to Jan 2023 (the Internet Archive rows a job had been dropping since 11/25 have landed): 2,582 day-to-day changes. Diesel 51% of days drop, 33% rise, 16% flat; gas 51%, 34%, 15%. Days of 0.5% or more: diesel 82 rises against 8 drops; gas 111 against 50. After a 0.5%+ rise the next day rose on 99% of diesel days (76) and 97% of gas days (107). After a 0.2%+ drop the next day dropped on 92% of gas days (320) and 66% of diesel days (244). Diesel Tuesday number rose 69% of the time (176) and Monday fell 82%; 2023 was the weakest Tuesday year (47%, against 70-89% since). Gas Saturday and Sunday numbers fell 73% and 72%; the Monday number was unchanged 37% of the time. Friday to Monday: diesel fell over 80% of weekends (169), gas 75% (189); when Friday fell the weekend fell 97% of the time in both (103 and 104 weekends); when Friday rose diesel kept rising 61% (44) and gas 54% (68). Points 5 to 7 use Kalshi days and did not change.
- **Asked by Dan:** "AAA changes day by day matter ... then there's the Friday to Monday jump ... analyzing that AAA change across the whole set to spot for trends, then categorizing them by bounds like % movements most significant so we can later isolate the highest % change."
- **What was built:** one row for every AAA day we hold (diesel since Jul 2024, gas since Sep 2023): 1,558 fuel-days, 1,378 day-to-day changes. Each change sits in a fixed band by percent: flat (under 0.05%), small (to 0.2%), medium (to 0.5%), big (to 1%), huge (1% and up), rise or drop. Each row also carries the change heading in, the weekday, the run so far, and on Kalshi days what the crowd expected and how the 3 busy lines paid. Weekly and monthly events have their own table (change from the open to the settle).
- **1. Drops are common and small; rises are rarer and bigger.** Diesel: 49% of days drop, 37% rise, 14% flat. Gas: 54% drop, 32% rise, 14% flat. Days of 0.5% or more: diesel 59 rises against 7 drops; gas 69 rises against 43 drops. No day in either fuel fell 1%. Biggest rise +14.7c (diesel, Mar 4 2026); biggest drop -4.0c (diesel, Nov 26 2026).
- **2. A move carries into the next day.** After a rise of 0.5% or more the next day also rose on 100% of diesel days (51) and 97% of gas days (65), about 70-95% as large. After a drop of 0.2% or more the next day also dropped on 94% of gas days (202) and 65% of diesel days (107). Big rises come in runs: diesel's 59 sit in 25 stretches, gas's 69 in 33.
- **3. There is a weekly rhythm, the same in 2024, 2025 and 2026.** Rises arrive midweek and weekends drift down. Diesel: the Tuesday number rose on 81% of Tuesdays (89) and the Monday number fell on 80% (88). Gas: the Saturday and Sunday numbers fell 81% and 80% of the time; the Monday number barely moves (0.36c on average, unchanged 30% of the time); Wednesday is the most likely to rise (55%).
- **4. Friday to Monday.** AAA posts on weekends too, so there is no gap, but weekend moves are about half the size of a midweek 3 days (gas 1.9c against 3.8c, diesel 2.7c against 4.1c). Gas fell over 81% of weekends (104), diesel over 75% (79). Friday's direction carries: when Friday fell, the weekend fell 97% of the time in gas (61) and 95% in diesel (41). When Friday rose, gas was a coin flip (53% of 32) and diesel kept rising 76% of the time (21 weekends, +3.6c on average).
- **5. The crowd, by the change heading in (known before a bet).** After drops the 10 AM crowd is within about 0.1c. After a huge gas rise it expects too much more: +5.8c heading in, crowd +4.5c, +3.5c came (7 days at 10 AM); by 10 PM it is still 0.64c too high (noise 0.41, 9 days) and YES on the busy lines paid -92 per $100 (noise 11). After a big gas rise at 10 PM: YES -46.5 (noise 17.3, 19 days).
- **6. Hindsight: the crowd is furthest off on the first day of a jump.** On days gas rose 1% or more the 10 AM crowd expected +3.2c and +5.7c came (6 days). On diesel's big-rise days it expected +2.0c and +4.1c came (7 days). Drops it calls within 0.3c.
- **7. Weekend numbers and gas YES.** Gas YES at 10 AM on the Saturday, Sunday and Monday numbers paid -52.9 per $100 (noise 14.5, 77 days), against -9.5 (noise 24.0, 98 days) on the Tuesday-to-Friday numbers. The 10 AM crowd sits a little high on those numbers (0.11c, noise 0.11).
- **Weekly and monthly:** gas weekly markets that open after 5 rising days (34 events): the crowd expected +8.0c and +4.9c came (5.5c too high, noise 5.3). Diesel weekly (16) and monthly (3) are too few to group yet.
- **Sample and what is open:** look-back; about 200 groups. Kalshi quotes exist on 87 diesel and 180 gas days, so the big-rise groups hold 3 to 19 days each. The bands are fixed in the tool, so the largest moves can be pulled by name (`band = '9 huge rise'`).
- **Data:** `python3 tools/aaa_moves.py` → `research/engine_room/aaa_moves.csv` (`lab.aaa_moves`), `aaa_moves_windows.csv`, `aaa_moves_summary.csv`. Reading copy: Sheet tab "AAA moves". Master m20261128-0345b9a1.

### Q009 · 2026-11-28 03:15 AM ET · Hourly futures: can we get them, and does Q008 hold hour by hour?
- **Asked by Dan:** "why do we have futures once a day? How do they see many rises a day?" and "how can we backtest or retrieve the intraday futures?"
- **Data answer:** we were never limited to the days we recorded. The free hourly history existed; our pull was blocked by a bug (browser-like user agent). Fixed 11/28: hourly gas (RBOB) and diesel (HO) futures since Jul 8 2024, 5-minute bars since Sep 18 2026, refreshed daily (`data/lake/history/yahoo_*`).
- **Same hours:** the futures move in the same hours as a crowd rise does not tell right from wrong. Gas daily rises: futures up in those hours -8.2 (noise 10.0), futures down -5.2 (noise 10.9).
- **Yesterday's futures, checked with this second source (previous trading day, 2 PM to 2 PM):** gas daily holds and is stronger. Rises after futures rose (67 days): crowd up 0.40c, truth 0.60c, with the rise +1.6. Rises after futures did not rise (64 days): crowd up 0.36c, truth 0.21c, with -19.9 (noise 9.4), against +14.2. Drops after futures fell (70 days): with the drop +11.3 (noise 6.9).
- **Diesel daily does NOT hold with this source:** rises after futures rose -11.3 (noise 15.4, 24 days), after futures did not rise -9.1 (noise 11.3, 29 days). Q008's diesel split is unproven.
- **Worst gas case:** yesterday's futures not up but today's futures up so far (19 days): with the rise -31.6 (noise 19.8). Reads as the crowd chasing a same-day jump that has not reached the pumps yet. Small sample.
- **Catch:** look-back; about 40 more cuts; groups of 8 to 70 days. Front-month futures roll once a month, which can add a false jump on roll days.
- **Data:** `python3 tools/swing_hourly.py`. Master m20261128-0345b9a1.

### Q008 · 2026-11-28 03:02 AM ET · Why are the big rises wrong? What was happening on those days?
- **Re-run with the corrected daily futures (12:56 PM ET):** gas rises when futures did not rise the day before -11.0 per $100 (137 moves), when futures rose +3.5 (81 moves). Diesel -11.6 (42) and +1.6 (31). Same direction as before, a little smaller in gas; Q009's hourly check used the clean hourly files and is unaffected.
- **Asked by Dan:** "Yes why rises" (follow-up to Q007).
- **Answer:** a big crowd rise is right when wholesale futures rose the day before, and wrong when they did not. Rises with no wholesale reason behind them are the crowd chasing.
- **Gas daily, big rises (131 days):** futures rose the day before (44 days): crowd moved up 0.43c, truth ended 0.71c up, AAA rose the next day 69% of the time, betting with the rise +2.9 (noise 10.2). Futures did not rise (87 days): crowd up 0.35c, truth only 0.24c, AAA rose 44% of the time, betting with the rise -14.9 (noise 8.4), betting against it +9.2.
- **Diesel daily, big rises (52 days):** futures rose (20 days): crowd up 0.60c, truth 0.97c, AAA rose 83%, with +2.7. Futures did not rise (35 days): with -16.7 (noise 12.2), against +11.3.
- **Worst case:** gas daily, rising 10-day trend and no futures rise (31 days): crowd up 0.41c, truth 0.09c, with -30.4 (noise 12.0), against +24.3.
- **Late night (10 PM and close) rises with no futures rise:** gas daily -19.3 (noise 12.9, 45 nights); diesel daily -22.6 (noise 18.3, 18 nights).
- **Drops, for balance:** gas daily drops after futures fell (47 days): crowd down 0.36c, truth 0.59c down, betting with the drop +11.8 (noise 7.5). The crowd does not go far enough on backed drops.
- **Not the cause:** whether AAA itself rose that morning (with-the-rise edge -5.5 vs -5.7 in gas).
- **Why this is usable:** the futures number is the previous trading day's close, known before the market opens. It is a fundamental check on a crowd move, which fits the plan (forecast picks the bet, leans check it).
- **Catch:** look-back; about 70 more cuts read; groups are 20 to 87 days. "Did not rise" includes weekends and holidays when futures did not trade.
- **Data:** `python3 tools/swing_why.py` (reads `swing_cohort.csv`, the master, `inputs_daily.csv`). Master m20261128-0345b9a1.

### Q007 · 2026-11-28 02:59 AM ET · The biggest intraday price swings on the busy lines: is there a pattern?
- **Asked by Dan:** "look into instances in the biggest spread swing across the 6 topics and 3 most liquid markets whether yes no fav not favorite, analyze a cohort of just the biggest spread swings intraday and identify some sort of trend or pattern." Read as: the biggest price moves of a line between two time slots.
- **Cohort:** a busy line's YES price moving 15+ points between neighboring time slots, spread 10c or less at both ends. 2,237 swings: gas daily 707 (190 of 251 days had one), gas weekly 670, gas monthly 338, diesel daily 235 (76 of 109 days), diesel weekly 219, diesel monthly 68.
- **Pattern 1, after a big swing YES is left too high, whichever way it moved.** Gas daily, bets priced 50-95c: buying YES on calm lines -3.6; after a big rise -7.1; after a big drop -18.0 (noise 12.6, 58 events). Buying NO: calm +1.1; after a rise +3.5; after a drop +5.1 (noise 5.9, 124 events). The crowd does not drop far enough on down news and goes a bit too far on up news.
- **Pattern 2, big rises are the wrong ones.** Betting with a big rise lost in every market: gas daily -7.9 (noise 6.6), gas weekly -15.0 (9.5), gas monthly -16.4 (13.2), diesel daily -9.1 (9.3). Betting with a big drop: gas daily +4.5, gas weekly +3.5, gas monthly +4.5, diesel daily +1.7 (all inside noise). Worst case: a big rise during a rising 10-day trend in gas daily, -17.8 (noise 9.8, 55 events).
- **Pattern 3, time of day.** Midday swings were right (gas daily noon to 3 PM +5.8, 3 PM to 6 PM +6.8; diesel daily noon to 3 PM +13.5, noise 7.7, 21 events). The last two hours were wrong: 10 PM to close swings were about 80% upward, and betting against them made +15 points in gas daily (33 nights) and +11 in diesel daily (15 nights). Small samples.
- **Pattern 4, no follow-through.** After a big swing the price moved only about 1 more point in the same direction by the next slot. There is nothing to chase.
- **Pattern 5, diesel.** Diesel's favorite edge sits on calm lines (buying YES 50-95c on calm lines +6.7, noise 5.1, 76 events) and is gone after a swing.
- **Catch:** look-back; about 80 cuts were read here; most single cells are inside their noise. What repeats across markets is the direction (rises overshoot, drops fall short). Quotes carry no size.
- **Data:** `python3 tools/swing_cohort.py` -> `research/engine_room/swing_cohort.csv` (`lab.swing_cohort`). Master m20261128-0345b9a1.

### Q006 · 2026-11-28 02:56 AM ET · Is betting in the morning less accurate or less profitable than in the evening? (re-run of an earlier finding)
- **Asked by Dan:** "There was a test we saw that betting in morning was less profitable or accurate than evening? I'd like to also recreate that just for the sake of logging - or perhaps now the results will be different."
- **Answer:** accuracy: yes, in both daily markets the crowd gets sharper all day. Profit: yes in gas, no in diesel.
- **Accuracy (median crowd miss, cents):** gas daily: open 0.42, 10 AM 0.34, noon 0.35, 3 PM 0.27, 6 PM 0.21, 10 PM 0.20, close 0.19. Diesel daily: open 0.30, 10 AM 0.37, noon 0.30, 3 PM 0.28, 6 PM 0.24, 10 PM 0.23, close 0.19.
- **Profit ($100 a day on every favorite priced 50c+, per day):** gas daily: open -$4.38, 10 AM -$2.90, noon -$2.35, 3 PM -$3.04, 6 PM +$1.09, 10 PM +$1.25, close +$1.33. Diesel daily: open +$5.75, 10 AM +$3.98, noon +$2.46, 3 PM +$5.23, 6 PM +$7.90, 10 PM +$5.72, close -$1.15.
- **Edge in points (noise about 3 at every slot):** gas daily -3.1, -1.9, -1.7, -1.9, +1.1, +0.9, +1.1. Diesel daily +4.4, +3.2, +2.4, +3.6, +6.0, +4.6, -0.6.
- **Same or different from before:** same shape. Earlier notes said 0.3-0.55c at 10 AM (M10); now 0.34-0.37c. One difference: the close miss is 0.19c here against 0.12-0.13c in M57, which used a different center measure. Not chased yet.
- **Catch:** look-back. In gas no single slot is beyond its noise; the morning-to-evening swing of about 4 points is the finding. Diesel is 66-101 events from one falling stretch.
- **Data:** `tools/ask.py --min 50 --slot <slot>` and the crowd center in `slices.csv.gz`. Master m20261128-0345b9a1.

### Q005 · 2026-11-28 02:47 AM ET · Gas daily NO-favorite late evening: what are we buying, why does it win, and what would it have paid?
- **Asked by Dan:** "when a no trend is No, what are we buying here? ... WHY is that favorable? ... Is a surface level edge just an opportunity to buy on the best intraday spread change? Is it to buy on signals that display certainty on confidence bounds?"
- **What is bought:** one NO contract on a line such as "gas above $4.370 tomorrow?". Example, Oct 10 2026 at 10 PM: today's AAA $4.3718, crowd center $4.3674, NO cost 86c (86.8c with fee), AAA came in at $4.3669, NO paid $1. It is one side bought outright and held to the morning, not a spread.
- **Why it wins (level, not spread, not width):** late in the evening the crowd's whole ladder sits a little too high: +0.05c at 10 PM (2 standard errors), +0.10c at the close (4 standard errors), nothing at 3 PM. Lines are half a cent apart and the crowd's range is about 0.45c, so a tenth of a cent is worth about 9 points on the nearest lines. NO-favorites win more than priced and YES-favorites lose more than priced: that is a shifted level, not a wrong width. Spreads are not better at night (3.2 points vs 2.7 at 6 PM).
- **Where the lean comes from:** when the crowd moved down between 3 PM and the close it was still 0.14c too high (84 days); when it moved up it ended 0.09c too high (100 days). Gas fell on 62% of days. The same lines' NO price drops about 2c between 10 PM and the close (82.6c to 80.7c) while NO wins 90%.
- **In dollars ($100 a night, NO-favorites priced 50-97c, 2026):** 10 PM: 200 nights, won 85.5% of nights, +$1,592 total, +$7.96 a night (noise 5.03), average win +$21, average loss -$69, worst night -$100, deepest dip -$347, November -$137. 6 PM: +$4.79 a night (noise 5.77, inside noise). Close: +$10.96 a night (upper bound; the last second cannot be traded). The same rule on YES at 10 PM lost $960.
- **Catch:** look-back on scanned days; no size data for late quotes; one loss wipes out about 3 wins; one season only (Mar-Nov 2026).
- **Data:** `slices.csv.gz` + `ladder_snapshots.csv.gz`, gas daily 2026. Master m20261128-0345b9a1.

### Q004 · 2026-11-28 02:40 AM ET · The big grid: every YES / NO price, every time slot, 3 busiest lines, all 6 markets. Do we even have the data for it?
- **Asked by Dan:** "How can we test all of the % of yes no and across all times of the open market across the 6 things we're trading, within the 3 highest liquidity market options?" and "do we have enough DATA to really test this?"
- **Answer on data:** enough to map the big patterns in three markets, not enough to prove small edges in narrow cells, and nothing at all for diesel weekly and monthly.
- **Data numbers:** 10,748 cells have data; 2,424 (23%) have 30+ events; only 233 (2%) can tell a 3-point edge from luck. A typical readable cell only sees edges bigger than about 6 points. Readable cells: gas daily 923, gas weekly 767, diesel daily 562, gas monthly 172, diesel weekly 0, diesel monthly 0. Gas daily's ladders are really Mar-Nov 2026 (245 of 253 events).
- **Answer on the grid:** the clear pattern is on the losing side. Buying YES is overpriced in gas at almost every price (gas daily -5 to -17 points between 25c and 90c; gas weekly -8 to -25). Long shots lose in all three markets. Buying NO is fair to positive.
- **Luck check (1,000 replays of a fair market):** losers: 276 cells vs 52 by luck (only 2 replays in 1,000 had as many), so the losing pattern is real. Winners: 77 cells vs 44 by luck (131 replays in 1,000 had as many), so winners as a group are not beyond luck.
- **One candidate worth a forward test:** gas daily, buy the NO-favorite late in the evening. At the close: 209 events, wins 92.0% vs 84.0% needed (+8.1, noise 3.3). At 10 PM, NO at 75c+: +5.6 on 183 events. Positive in 7 of 8 full months (Apr-Oct 2026), negative in Nov (-6.3, 18 events).
- **Catch:** look-back on days already scanned (Chat 6 saw the same lean, M64). Old quotes carry no size, so we do not know how many dollars could be bought late at night. The 42 "LEAD" cells are mostly this one pattern counted many times.
- **Data:** `python3 tools/bet_grid.py` -> `research/engine_room/bet_grid.csv` (all cells; database view `lab.bet_grid`), `bet_grid_summary.json`, `bet_grid_highlights.csv`. Sheet tab "Big grid". Master m20261128-0345b9a1.

### Q003 · 2026-11-28 01:20 AM ET · Do takers or makers win in our two daily markets?
- **Asked by Dan:** "Are you sure takers beat makers overall? Double check that."
- **Answer:** On Kalshi as a whole, makers win (Becker 2026: takers lose about 1.1% per trade). In OUR two daily fuel markets it is the other way round: takers win.
- **Numbers (before fees, profit per $ risked):** diesel daily takers +5.6%, makers -6.8% (61 days, noise 4.8, takers ahead on 70% of days). Gas daily takers +2.7%, makers -1.9% (31 days, noise 3.1, 68% of days).
- **Catch:** short tape (diesel from Sep 27, gas from Oct 27). Diesel is just beyond its noise; gas is inside it. Fees not taken off.
- **Data:** `kalshi_trades` in both databases, via `tools/market_scorecard.py`. Master m20261128-0345b9a1.

### Q002 · 2026-11-28 01:20 AM ET · If YES is priced 85c or more, how often does it win?
- **Asked by Dan:** "a rule like ... YES is always over 85%".
- **Answer:** It wins about 90-96% of the time, but in gas that is LESS than the price paid. In diesel it is about fair.
- **Numbers:** gas daily 90.4% wins vs 93.7% needed (edge -3.4, noise 3.2, 237 events: beyond noise, a loser). Gas weekly 90.1% vs 94.0% (edge -3.8, noise 5.5, 73 events). Diesel daily 95.9% vs 94.8% (edge +1.1, noise 3.0, 108 events).
- **Mirror (NO at 85c or more):** about fair everywhere: gas daily +0.9, gas weekly +1.0, gas monthly +1.7, diesel daily -0.6 (all inside noise).
- **Catch:** look-back on days already scanned.
- **Data:** `python3 tools/ask.py --min 85 --side yes` (and `--side no`). Master m20261128-0345b9a1.

### Q001 · 2026-11-28 01:20 AM ET · What % of favorites priced 75c or more win?
- **Asked by Dan:** "when there is a confident YES/NO bound over 75% in a liquid market, what % of the time did that win".
- **Answer:** About 9 times in 10. The question that matters is whether that beats the price paid. It does in diesel daily only.
- **Numbers (win % vs % needed to break even):** diesel daily 95.3 vs 92.7 (edge +2.6, noise 2.0, 110 events: beyond noise). Gas daily 90.8 vs 90.8 (edge 0.0, 253 events). Gas weekly 90.3 vs 91.5 (edge -1.2, 127 events). Gas monthly 88.3 vs 90.9 (33 events). Diesel weekly 94.8 vs 91.4 (15 events, too few). Diesel monthly: 3 events.
- **By side:** gas YES-favorites lose (daily -3.3, weekly -10.2 beyond noise); gas NO-favorites are about fair (+0.9 daily). Diesel YES +2.0, NO 0.0 (both inside noise).
- **Other side of the same bets (the long shot):** loses 4.5 to 7.5 points in gas daily, gas weekly and diesel daily (all beyond noise).
- **Catch:** diesel is 110 events from one stretch (Aug-Nov 2026, mostly falling prices), and these days were already scanned. Look-back until it holds on new days.
- **Data:** `python3 tools/ask.py --min 75` (add `--side yes`, `--side no`, `--pick underdog`). Master m20261128-0345b9a1.

---

## Earlier data insights from Chats 1-6, re-run (Chat 7, 2026-11-28)

Observations from before this log existed, each with the time it was first seen, re-run on the current master (m20261128-0345b9a1) on 2026-11-28 (`tools/retest_earlier.py`, `tools/mm_anchor.py`).
**How these are written (Dan, 2026-11-28, 03:47 AM ET):** data insights only, additive. Each row says what the data showed and on how many days. Nothing here rules an idea out or parks it; any row can be re-run when data grows or the angle changes.
Taken out of this log by Dan on 2026-11-28 (results stay in `master.csv`): crowd vs our forecast (M10), simple forecasts vs Kalshi (M15), deep scan (M35, M81), 75-85c rule (M14), limit orders (M28), edge size needed (M17, M18), and three with very few days so far: truckstops (M30), state blend (M09), bet size (M34).

### P22 · first seen 2026-11-27 05:30 PM, Chat 6 · Is the crowd's range too wide or too narrow?
- **What the data shows:** In the two daily markets the real number lands inside the crowd's range about 8 times in 10. A right-sized range would catch it about 68% of the time.
- **Numbers:** First seen: inside 78-88% of the time across markets. Now, at 10 AM: diesel daily 81% (83 days), gas daily 78% (179 days); 77-86% at every time slot. Weekly and monthly read lower: gas weekly 21%, diesel weekly 53%, gas monthly 55%.
- **Sample and what is open:** The weekly and monthly reading needs a better ruler (older weekly gas markets had a single line). Worth re-measuring as data grows.
- **Data:** M51; tools/retest_earlier.py

### P21 · first seen 2026-11-27 05:20 PM, Chat 6 · How close is our copy of the market maker's prices?
- **Re-run on corrected inputs (12:56 PM ET, master m20261128-cb6e05f7):** line miss gas daily 14.5 points, gas weekly 11.3, gas monthly 10.5, diesel daily 17.2, diesel weekly 12.6; center explained on the last 40% of days 66%, 71%, 36%, 83%, 74%.
- **What the data shows:** Our copy gets the middle of the ladder mostly right. Each line is 10-16 points away so far, next to a bid-ask gap of 2-3 points.
- **Numbers:** First seen: center explained 63-84% on days never seen; each line 6-16 points off. Now, line miss: 16.3 points (gas daily), 11.8 (gas weekly), 10.5 (gas monthly), 16.5 (diesel daily), 11.3 (diesel weekly). With no model: 22.4, 19.0, 13.5, 25.8, 19.3. Lines landing inside the real bid-ask: 4-11%. Center explained on the last 40% of days: 60-85% (gas monthly 35%).
- **Sample and what is open:** A scoreboard, re-scored each time an input is added. A half-cent change in the center moves a line about 15 points, so each better input shows up here quickly. Diesel weekly now scores 1,503 lines (614 before the master fix).
- **Data:** M48, M53, M54; tools/mm_model.py, tools/mm_anchor.py

### P20 · first seen 2026-11-27 05:15 PM, Chat 6 · What does the crowd know at the 8 AM open that we do not yet?
- **Re-run on corrected inputs (12:56 PM ET):** diesel ours 0.99c with yesterday's move, 0.82c adding futures; gas 0.67c, 0.66c adding futures (the earlier 0.58c leaned on the mixed futures series). Crowd unchanged: 0.17c and 0.26c.
- **What the data shows:** At the open, before anyone has traded that day, the crowd's first guess is already closer to the real number than our simple forecasts. The gap is the size of what is left to find.
- **Numbers:** First seen: crowd within 0.25-0.4c at the open; our best 0.40-0.44c. Now, on the last 40% of days (not used for fitting): diesel (24 days) crowd 0.17c, ours 0.99c with yesterday's move and 0.83c adding futures. Gas (80 days) crowd 0.26c, ours 0.67c and 0.58c adding futures. 'No change' is 2.42c and 1.44c.
- **Sample and what is open:** Each new input (truckstops, station prices, the 2-3 day futures delay in P09) gets scored against this same bar.
- **Data:** M55, M56, M57; tools/retest_earlier.py

### P19 · first seen 2026-11-27 03:45 PM, Chat 6 · What exactly decides who wins, and when can you trade?
- **What the data shows:** All six markets pay on AAA's national average for one date. The daily markets open at 8 AM ET the day before and close late that night.
- **Numbers:** 580 of 581 events match the AAA number to a tenth of a cent. Gas daily closed at 11:59 PM ET on 247 of 267 events. Diesel daily closed at 11:59 PM in November (41 events) and 1:59 AM before that (76 events). AAA posted around 3:30 AM on the two nights we recorded.
- **Sample and what is open:** Diesel's close moved from 1:59 AM to 11:59 PM during the fall, so 'the close' is a different clock time on older days.
- **Data:** M43; SPINE.md

### P18 · first seen 2026-11-26 06:45 PM, Chat 6 · How far back does our data go?
- **What the data shows:** The number of separate market days we hold in each of the six markets. Each day counts once.
- **Numbers:** Diesel daily 117 events (110 with busy lines), weekly 16, monthly 3. Gas daily 269 (253), weekly 140 (128), monthly 34 (33). Gas daily ladders are mostly Mar-Nov 2026 (245 of 253).
- **Sample and what is open:** Grows every day. Hourly futures go back to July 2024 (Q009), longer than the Kalshi history itself.
- **Data:** M40, M45; master

### P17 · first seen 2026-11-26 03:45 AM, Chat 6 · Does the evening crowd go too far after a strong run-up?
- **What the data shows:** After pump prices have climbed for several days, the evening gas crowd prices in more climbing than comes. NO bought at 10 PM paid more than its price.
- **Numbers:** First seen: gas NO at 9-11 PM after the strongest 5-day rises, +28 per $100 on 63 days. Now, gas daily NO at 10 PM priced 25-97c: after the top fifth of 5-day rises (6.0c or more) +25.7 per $100 (noise 20.4, 43 nights; first half +20.5, second half +30.6). After any 5-day rise +23.4 (noise 13.5, 87 nights). After a flat or falling 5 days -7.5 (126 nights). Diesel top fifth: +9.3 (noise 38.7, 18 nights; halves +21.8 and -3.1).
- **Sample and what is open:** Same nights as the first look, so new nights will sharpen it. Diesel has 18 nights so far. Lines up with Q005, Q007 and Q008.
- **Data:** M36; tools/retest_earlier.py

### P12 · first seen 2026-11-26 01:00 AM, Chat 5 · How much room to win is there in each time span?
- **What the data shows:** If you knew the 10 PM price at 10 AM, how much could you make? So far the room is largest in the daily markets, then weekly, then monthly.
- **Numbers:** First seen: daily +70-79 per $100. Now, perfect foresight 10 AM to 10 PM: daily +68.7 per $100 before costs and +42.3 after the ask, the bid and both fees. Weekly +26.3, then +8.4. Monthly +16.7, then +3.1.
- **Sample and what is open:** A measure of room, not a forecast. Weekly and monthly have fewer events so far, so their numbers can move.
- **Data:** M03; tools/retest_earlier.py

### P09 · first seen 2026-11-26 12:20 AM, Chat 5 · How fast do wholesale price moves reach the pump?
- **Re-run on corrected inputs (12:56 PM ET):** diesel 0.06c after 1 day, 0.21c after 3, 0.43c after 7, 0.64c after 14; gas 0.05c, 0.21c, 0.45c, 0.66c. The same picture.
- **What the data shows:** Pump prices follow wholesale futures with a delay. The biggest push arrives 2 to 3 days later, and about two thirds has arrived after two weeks.
- **Numbers:** First seen: a public Kalshi bot measured a 4-7 day delay. Now, on our data since Jan 2025: for each 1c futures move the pump price has moved 0.07c after 1 day, 0.23c after 3, 0.46c after 7 and 0.66c after 14 (diesel; gas 0.05, 0.21, 0.45, 0.66). The same-day effect is about zero.
- **Sample and what is open:** A building block for our own AAA forecast. Ties to Q009: futures moves from 2-3 days ago are still arriving in today's number.
- **Data:** M08, M25; tools/retest_earlier.py

### P07 · first seen 2026-11-25 06:20 PM, Chat 3 · When do diesel favorites win?
- **What the data shows:** Diesel favorites have beaten their price while pump prices were falling and trailed it while they were rising. Over all days so far the two nearly cancel.
- **Numbers:** First seen: +8 per $100, then +3.3 with a range of -1.6 to +7.7. Now, favorites priced 60-97c at 10 AM, each day once: +1.5 per $100 (noise 7.1, 73 days). Falling trend +4.4 points (37 days), rising trend -3.2 (33 days). By month: Aug +8.9, Sep -9.7, Oct -9.5, Nov +15.7.
- **Sample and what is open:** One long falling stretch so far (November). More rising and falling stretches will show how steady the trend link is. Q001 counts all time slots.
- **Data:** M12, M14, Q001; tools/retest_earlier.py

### P06 · first seen 2026-11-25 04:50 PM, Chat 2 · How do favorites behave in gas?
- **What the data shows:** Gas favorites as a group are priced about fair. YES bets priced at 83.5c or less have paid less than their price in every window so far.
- **Numbers:** First seen: gas favorites -2.5 per $100; YES at 83.5c or less -18 to -30. Now: gas daily favorites 60-97c at 10 AM -0.8 per $100 (noise 4.8, 169 days). Gas daily YES at 83.5c or less: -18.7 at 10 AM (noise 16.5, 76 days), -13.7 across all slots (noise 8.4, 217 days). Gas weekly: -27.3 (noise 16.0, 59 days).
- **Sample and what is open:** Q004 saw the same lean across most YES prices in gas.
- **Data:** M13, Q004; tools/retest_earlier.py

### P05 · first seen 2026-11-25 (no time logged), Chat 4 · What moves the crowd when futures do not?
- **What the data shows:** About half of the big crowd moves in the daily markets come with no matching move in futures during those hours.
- **Numbers:** First seen: 184 hours where the crowd moved and nothing we tracked did, bunched around noon and 6 PM. Now: 478 big crowd moves checked against hourly futures. Futures moved the same way in the same hours on 50% in diesel (120 moves) and 42% in gas (358 moves). Most happen between noon and 6 PM.
- **Sample and what is open:** Each one is a clue to something the crowd watches that we do not record yet. Next places to look: station prices and truckstop repricing.
- **Data:** M11, Q007, Q009; swing_hourly.py

### P03 · first seen 2026-11-25 12:20 AM, Chat 1 · Who makes the AAA number?
- **What the data shows:** A data company, OPIS, builds AAA's number from prices at 9,000+ truckstops. AAA publishes it.
- **Numbers:** The method is not published and OPIS data is a paid product. Our free stand-in is recording now: Love's and TA truckstop prices, 4 days so far.
- **Sample and what is open:** Kalshi's rules bar trading on insider information, so any paid OPIS data would get that check first.
- **Data:** M20, M22

### P01 · first seen 2026-11-24 11:55 PM, Chat 1 · How much of yesterday's price move does the morning crowd expect to repeat?
- **What the data shows:** A side-by-side: the share of yesterday's AAA move the 10 AM crowd expects to continue, and the share that really does.
- **Numbers:** First seen (51 diesel days): crowd 0.89, real 0.73. Now: diesel at 10 AM (87 days) crowd 0.84, real 0.91. Gas at 10 AM (180 days) crowd 0.79, real 0.73.
- **Sample and what is open:** The reading moved as days were added, so it is worth watching. Right now the diesel crowd expects a little less follow-through than comes and the gas crowd a little more.
- **Data:** M12, M15, M35; tools/retest_earlier.py

# Case 07 · Weather traders on Kalshi / Polymarket: public data, a named settlement source

**Evidence grade: C** (journalism and trader write-ups; small, unaudited sums). Included because the setup is the **closest twin to ours**: a daily number from an official public source, a ladder of strikes, free forecast data.

## What is reported
- A Finnish developer ("1-800-LIQUIDITY") made about $33,000 on Polymarket weather bets in roughly six months, with software that places the trades. A German law student is sixth on Polymarket's all-time weather profit list.
- A weather-forecasting startup CEO (Jua) trades Polymarket temperature contracts with his firm's forecasts; says returns are high but **the markets are too thin for a properly sized fund**.
- An Oxford researcher won a 24-team UK weather prediction market (2018) by trading faster with his own programs and buying **underpriced** outcomes, not the most likely ones.
- Kalshi itself published a guide showing a weather strategy that needs little weather skill (market-structure based).

## How the edge is found (the common recipe in trader write-ups)
1. Read the rule: which **exact station** settles it, which report, which day boundary. The city is not the station.
2. Turn the public forecast into a probability for each bracket using the forecast's **own past error**, fitted per station and per lead time. An unfitted error band is the main reason "edges" are fake.
3. Compare with the price after fee; bet only big gaps.
4. Respect that the **same-day market often knows more than the morning forecast** (live readings arrive all day).
5. Know the source's quirks: a forecasting firm found official station sensors can spike in direct sun, so the settle number itself has noise.

## What we steal
1. **Our settle source has quirks too:** AAA's post time, which stations it samples, rounding to strike spacing. Gap G2 (exact AAA post time) matters as much as the station issue matters for weather traders.
2. **Fit the error band from history,** per market and per hour-before-settle. Our combine test does this for the center; do it for the spread too, then price every strike (links to case 05).
3. **Capacity:** if weather traders say fund-size money doesn't fit, fuel ladders (thinner) are a personal-size edge at best. Size the prize before building big.
4. **Late-day crowd beats early forecasts:** matches our own finding (crowd sharpens through the day, M10/M57). Early slots are where an outside forecast can still add something.

## Sources
- Claims Journal / Bloomberg, weather prediction-market traders (Apr 2026): https://www.claimsjournal.com/news/national/2026/04/15/336839.htm
- Kalshi, "Trading the weather": https://news.kalshi.com/p/trading-the-weather
- Kalshi help, weather settlement sources: https://help.kalshi.com/markets/popular-markets/weather-markets
- Trader write-up on station, error band and same-day traps: https://www.botforkalshi.com/blog/kalshi-weather-trading-strategy

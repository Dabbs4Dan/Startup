# Case 04 · Retail gas price cycles (Edgeworth cycles, US Midwest)

**Evidence grade: A for the pattern** (FTC economists, NBER, Review of Economics and Statistics, St. Louis Fed). **No trading record**: nobody published a profit on this. It is a documented, years-long, predictable pattern in the exact thing AAA averages.

## The pattern
- In some markets, pump prices jump up sharply ("restoration"), then drift down a little each day as stations undercut each other, until margins are thin; then a big chain restores again.
- FTC study (355 US cities, 2001–2007; later 350 cities 1996–2010): cycles show up after 2000, mostly in seven Midwest states: **Illinois, Indiana, Kentucky, Michigan, Minnesota, Missouri, Ohio.**
- Big chains lead the jumps (Speedway and QuikTrip named in the Midwest); convenience-store chains cycle more.
- St. Louis Fed: jumps often land on **Thursday, Friday or Saturday**.
- Cycling cities pass wholesale cost changes through **2–3x faster** than non-cycling cities (Lewis & Noel).

## How it was found
- Economists started from a theory (Maskin & Tirole 1988 predicted this saw-tooth), then went looking in daily city-level price data and found it.
- The method: daily prices per city → flag big up-jumps followed by runs of small drops → count cycles, measure their length and day of week.

## How it could be made mechanical (for us)
- National AAA = a weighted blend of the states. If the cycling states' restorations are predictable by day and by margin (retail minus wholesale), part of tomorrow's national move is predictable too.
- Inputs we already hold: 50 state AAA series (daily job + Internet Archive history), RBOB futures (wholesale proxy), weekday.

## Assumed, not checked (check before building)
- That cycles still run today. The studies end around 2010; Speedway was sold to 7-Eleven in 2021, which may have changed who leads. Our own state data can answer this in one pass.
- That AAA's state numbers catch the jump the same day (AAA is a daily average, about 3:30 AM post).
- That the cycling states carry enough weight in the national number to matter at our strike spacing.

## What we steal
1. **A test we can run on data in hand:** in our state AAA history, find jumps (e.g. +3c or more in a day) in the 7 states. Do they still cluster by weekday? Does the drift-down length predict the next jump? Does a state jump at 3:30 AM show in the national number the same day?
2. **Forecast input:** "days since last Midwest jump" + "Midwest margin vs RBOB". Feed it into the Benter-style blend (case 01) and measure the gain over the crowd.
3. **Gas weekend pattern link:** our Q012/Q014 weekend-after-a-rise numbers may partly be this cycle. Worth checking the overlap before calling them separate findings.

## Sources
- FTC Working Paper 303, "Edgeworth Price Cycles in Gasoline: Evidence from the U.S." (2010/2011): https://www.ftc.gov/sites/default/files/documents/reports/edgeworth-price-cycles-gasoline-evidence-u.s./wp303_0.pdf · summary: https://www.ftc.gov/node/33477
- Doyle, Muehlegger, Samphantharak, "Edgeworth Cycles Revisited" (NBER w14162; Energy Economics 2010): https://www.nber.org/papers/w14162.pdf
- Lewis & Noel, "The Speed of Gasoline Price Response in Markets With and Without Edgeworth Cycles" (REStat 2011): https://uwaterloo.ca/economics/sites/default/files/uploads/files/Noel10-2010.pdf
- Lewis, "Price leadership and coordination in retail gasoline markets with price cycles" (IJIO 2012): https://econpapers.repec.org/RePEc:eee:indorg:v:30:y:2012:i:4:p:342-351
- St. Louis Fed, "Why Do Gas Prices Cycle in the Midwest?" (2016): https://www.stlouisfed.org/on-the-economy/2016/may/why-gas-prices-cycle-midwest

# Case 05 · Ed Thorp: price it with a model, hedge the rest (Princeton/Newport Partners)

**Evidence grade: A-** (fund record reported in Schwager's *Hedge Fund Market Wizards* and Thorp's own writing; widely repeated).

## The edge
- Warrants and convertible bonds (stock options in disguise) were routinely mispriced. Thorp priced them with a formula he worked out in 1967, years before Black-Scholes was public.
- Buy the cheap one, short the stock against it (or the reverse), so the bet is only on the mispricing, not on the market.
- Proof it lasted: the fund ran Nov 1969 – Dec 1988 at about **19.1% a year (15.1% after fees)**, with **227 winning months and 3 losing months**, each loss under 1%. Thorp writes that it made about $250 million for its partners, half or more from convertible hedging.

## How he found it
- Background: he had already beaten blackjack with math (card counting), so he believed markets could be beaten too.
- Read widely for about two years, then focused on one product (warrants) where prices could be checked against a formula.
- Drew standard price-vs-stock charts for each warrant/convertible to see which were rich or cheap, and used them to set hedge ratios.

## How it was made mechanical
- Computer pricing of every warrant, daily; trade only where model price and market price differ enough.
- Hedge ratio from the model (delta-neutral), so the profit depends on the price gap closing, not on direction.
- Many small, steady bets instead of a few big ones. That is why the monthly record is so smooth.
- They kept researching new edges (a statistical-arbitrage "indicators project" in the 1980s) because old ones get crowded.

## What we steal
1. **Price first, then trade the gap.** A Kalshi ladder is a set of options on tomorrow's AAA number. With our forecast (center + spread), each strike has a fair price. Trade only strikes where fair minus ask minus fee is big enough. This is the Thorp version of our strategy shape.
2. **Hedge inside the ladder.** Buying one strike and selling a neighbor bets only on the shape (width) of the crowd's distribution, not the center. Our `mm_model` says the crowd gets the center right more often than the width: a shape bet may be the cleaner edge. (Assumed; testable on the order book tape.)
3. **Smooth beats big.** Many small daily bets across 6 markets, each sized small, is the path to a record like his.

## Sources
- Wikipedia, Princeton Newport Partners: https://en.wikipedia.org/wiki/Princeton_Newport_Partners
- Summary of Schwager's chapter "The Innovator": https://the7circles.uk/?p=12655
- Thorp, "Statistical Arbitrage" series (Wilmott, 2004), part IV: https://c.mql5.com/forextsd/forum/70/statistical_arbitrage_-_part_iv.pdf
- Thorp, "Models for Beating the Market" (The Best of Wilmott): https://www.scribd.com/doc/32717075/Models-for-Beating-the-Market
- Thorp's $250M figure (summary of his 2003 Wilmott piece): https://quantumzeitgeist.com/?p=331154

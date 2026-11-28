# Case 06 · Prediction-market prices that don't add up (PredictIt 2016–2022, Polymarket 2024–25)

**Evidence grade: A** (NBER working paper; peer-reviewed conference paper using on-chain trade data).
**Same kind of market we trade.**

## The edges
**PredictIt (Zitzewitz, NBER 2026, data 2016–2022)**
- Each person could hold only $850 per contract. Arbitrageurs could not trade enough to fix prices.
- Result: bids across all outcomes of one question often added to **more than 110** (they should add to 100), an instant profit even after fees, and it stayed that way for years. Long shots were more overpriced than on other prediction markets.
- Earlier work found PredictIt's state-by-state odds and national odds often disagreed and stayed apart.

**Polymarket (Saguillo et al., 2025, data Apr 2024 – Apr 2025)**
- Two kinds: (1) inside one question, prices of all outcomes don't sum to 1; (2) across linked questions, prices contradict each other (e.g. a state result vs the national result).
- They estimate about **$40 million of profit actually taken** by arbitrageurs in one year, with pricing errors in over 7,000 markets; gaps could last hours.

## How it was found
- Not by forecasting the event at all. By **writing down the rules that prices must obey** (sum to 1; a "more than X" price can't be below a "more than X+1" price; national must agree with its parts) and scanning every market for breaks.
- The hard part was matching which markets are linked; the Polymarket team used text matching plus expert checks to cut the search space.

## How it was made mechanical
- A scanner over the live order book: for each linked set, compute the cost to buy the full set (asks + fees) vs the guaranteed payout. Fire when the gap clears costs.
- Speed and capacity limits decide who gets it; the edge is small per trade but repeats.

## What we steal
1. **Ladder sanity scan (cheap, data in hand):** for every snapshot in our order book tape, check that "above X" asks never go up as X goes up, and that buying YES at one strike + NO at the next costs less than $1 after fees when it should. Count how often and how big.
2. **Cross-market scan:** daily vs weekly vs monthly markets on the same fuel, and the **50 state gas ladders vs the national gas ladder** (national is a blend of states). When they disagree beyond fees, someone is wrong.
3. **Why it could exist on Kalshi fuel:** thin books, few market makers, wide spreads (Becker: finance-type markets are the tightest on Kalshi, so expect small, rare gaps). Measure before hoping.

## Sources
- Zitzewitz, "Limits to Arbitrage and Prediction Market Efficiency: the Case of PredictIt," NBER w35845: https://www.nber.org/papers/w35845
- Saguillo, Ghafouri, Kiffer, Suarez-Tangil, "Unravelling the Probabilistic Forest: Arbitrage in Prediction Markets" (AFT 2025): https://arxiv.org/abs/2508.03474 · paper PDF: https://drops.dagstuhl.de/storage/00lipics/lipics-vol354-aft2025/LIPIcs.AFT.2025.27/LIPIcs.AFT.2025.27.pdf · authors' summary: https://collective.flashbots.net/t/arbitrage-in-prediction-markets-strategies-impact-and-open-questions/5198
- PredictIt state vs national mismatch (Asterisk): https://asteriskmag.com/issues/05/prediction-markets-have-an-elections-problem-jeremiah-johnson
- 2016/2020 PredictIt vs IEM mispricing: https://core.ac.uk/download/352894387.pdf

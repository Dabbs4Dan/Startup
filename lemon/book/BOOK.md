# Exchange coverage and research selection

This is a public, read-only scan. It cannot place orders. Open markets are the current target. Settled, paused and not-yet-open contracts are outside this census. Historical screening is a separate task.

## How to reproduce

Use Python 3.9+ and curl. From an empty working directory run book.py and then triage.py with scan.py next to them. The installed refresh.py updates the latest full standard census after six hours and scans a separate sequence of up to 20,000 combination rows per invocation every 15 minutes while this Mac is available. Each successful combination page checkpoints its cursor and aggregate counts. Dynamic listings can change and rows can repeat. Do not add the bounded 10-page combo sample to that traversal or describe traversal rows as unique contracts. If the cursor fails, investigate before resetting. Logs and latest reports are under ~/Library/Application Support/Lemon Labz/book. The existing rotating observer remains a separate time series of selected quotes.

## What each file means

- coverage.json shows exact feed times, pagination, duplicates and unmatched totals. A complete cursor is a rolling read, not a simultaneous snapshot.
- series.csv groups by category and series. One series can appear in multiple categories. event_audit.csv retains event identifiers. Gaps are excluded from conclusions until matched. Market metadata can change between pulls.
- Every standard ticker gets one snapshot classification. Tight means at least 10 displayed on both sides, positive volume over 24 hours, and a positive spread no greater than 3¢. Thin has less displayed size. Wide has a larger spread with positive volume. Quotes without volume, missing or invalid books are retained. The screen says nothing about realized fills. Prices are normalized to dollar contracts.
- flags.csv contains diagnostic leads only. For events labeled mutually exclusive, total bids over a dollar need a terms check, including whether the outcomes cover every possibility. Numeric ticker suffixes only are screened to avoid comparing different teams or players. Adjacent higher-strike bids above lower-strike asks need identical payoff definitions. Same ticker family and close time do not prove identical underlyings. Recheck simultaneously, including fees and size. Never infer an executable opportunity from this file.
- angles.tsv lists 30 NBA questions. Screen labels are starting points, not gates. Active means some recent volume, two means valid quotes, multi means multiple contracts in an event, wide and tight refer to the above groups. Many questions require data that is not yet collected.

## How to choose the next test

Keep separate shortlists for repeated liquid events, wide active quotes, linked payouts, and new or dormant contracts. For each shortlist compare distinct underlying observations, available prices, cost, a public timestamped signal and a plausible reason for error. Choose one cheap falsification test per mechanism before optimizing anything. Compare to a baseline that could be acted on at the time. Reserve fresh dates. Track failed trials and adjust for multiple comparisons. Changing the hour or a threshold does not create a new mechanism. A failed test only retires the tested rule. Revisit thin markets when liquidity changes, and dormant ones when new evidence or better data becomes available.

## First review

22 mutually exclusive baskets had total bids above one dollar. A fresh event request confirmed a positive gross gap and some displayed size for 21 with matching leg counts. No positive gap survived charging a hypothetical two cents on each leg. This stress case is not a fee schedule. The fresh comparison checks counts rather than matching every leg ID. No synchronized fill, settlement or rule check has been established. The initial run compared 20,518 neighboring numeric thresholds and found zero higher-strike bids above lower-strike asks. Numeric suffix filtering deliberately discards some valid groups alongside invalid ones.

The snapshot CSVs and JSON describe the first run only. recheck.py is a manual follow-up for a specific flags.csv. It is not automatically run on every refresh.

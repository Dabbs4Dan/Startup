#!/usr/bin/env python3
"""Combine test (Dan, 2026-11-28): the size of the move heading in x the weekday x the crowd's carry, in one number.

  history says   next AAA change = weekday effect + carry of the last rise + carry of the last drop.
                 A tiny fit on AAA days only, refit every day on EARLIER days only (walk-forward). No Kalshi data in it.
  crowd says     the crowd's expected change at 10 AM (center of the ladder minus the AAA number already posted).
                 The open gap ratio (Q011) is this number divided by the last move.
  gap            history says minus crowd says. Plus = history expects a higher number than the crowd.

Second model, "history + futures" (2026-11-28, Q013): the same fit plus the change of the fuel's own futures (RBOB for gas,
HO for diesel) over the last close, days 2-3, days 4-7 and days 8-14, all known at the 10 AM bet (inputs_daily.csv is
already lagged a day). Extremes are clipped at the 1st / 99th percentile of the earlier days (contract roll jumps).

Then: who was closer, did the real number land on history's side of the crowd's guess, and what did the 3 busy lines pay
if you bought that side at 10 AM (YES when history is higher, NO when lower; ask + fee). The event is the sample.
Out: research/engine_room/combine_test.csv (one row per fuel x day) and combine_test_summary.csv. Plan: research/LOG.md.
Reads research/engine_room/aaa_moves.csv (run tools/aaa_moves.py first). Vault days are not in it.
"""
import pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "research/engine_room"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MIN_TRAIN = 200
GAPS = [(0, 0.25, "1 under 0.25c (they agree)"), (0.25, 0.5, "2 0.25 to 0.5c"), (0.5, 1.0, "3 0.5 to 1c"), (1.0, np.inf, "4 1c and up")]


def noise(v):
    v = pd.Series(v).dropna()
    return 2 * v.std() / np.sqrt(len(v)) if len(v) > 1 else np.nan


FUT = ["fut_last_close_c", "fut_days_2_3_c", "fut_days_4_7_c", "fut_days_8_14_c"]


def add_futures(d):
    """Futures changes known at the bet (bet day = the day before the number's date)."""
    i = pd.read_csv(ROOT / "data/lake/master/inputs_daily.csv", parse_dates=["date"]).set_index("date")
    out = []
    for fuel, col in (("gas", "fut_rbob"), ("diesel", "fut_ho")):
        f = i[col] * 100                                               # row X = the close of X-1, in cents
        t = pd.DataFrame({"fut_last_close_c": f - f.shift(1), "fut_days_2_3_c": f.shift(1) - f.shift(3),
                          "fut_days_4_7_c": f.shift(3) - f.shift(7), "fut_days_8_14_c": f.shift(7) - f.shift(14)})
        t.index = t.index + pd.Timedelta(days=1)                       # bet day -> the date of the number being bet on
        t["fuel"] = fuel
        out.append(t.reset_index().rename(columns={"index": "date"}))
    return d.merge(pd.concat(out), on=["fuel", "date"], how="left")


def center_line():
    """Per daily event: YES and NO result on the one line nearest the crowd's 10 AM center (ask + fee). Added as a second look."""
    M = ROOT / "data/lake/master"
    m = pd.read_csv(M / "backtest_master.csv.gz", low_memory=False, usecols=["fuel", "horizon", "event", "settle_date", "snapshot", "crowd_center"])
    m = m[(m.horizon == "daily") & (m.snapshot == "10am") & m.crowd_center.notna()]
    L = pd.read_csv(M / "ladder_snapshots.csv.gz", low_memory=False, usecols=["event", "snapshot", "floor_strike", "yes_bid", "yes_ask", "settled_yes"])
    L = L[(L.snapshot == "10am") & (L.yes_bid >= 0.03) & (L.yes_ask <= 0.97)].merge(m[["event", "fuel", "settle_date", "crowd_center"]], on="event")
    L["dist"] = (L.floor_strike - L.crowd_center).abs()
    L = L.sort_values("dist").drop_duplicates("event")
    fee = lambda p: 0.07 * p * (1 - p)
    yc, nc = L.yes_ask + fee(L.yes_ask), (1 - L.yes_bid) + fee(1 - L.yes_bid)
    L["center_yes_ret"], L["center_no_ret"] = (L.settled_yes - yc) / yc, ((1 - L.settled_yes) - nc) / nc
    L["center_line_yes_ask"], L["center_line_spread"] = L.yes_ask, L.yes_ask - L.yes_bid
    L["date"] = pd.to_datetime(L.settle_date)
    return L[["fuel", "date", "center_yes_ret", "center_no_ret", "center_line_yes_ask", "center_line_spread"]]


def design(g, futures=False):
    cols = [(g.weekday == d).astype(float) for d in DAYS] + [g.in_chg_c.clip(lower=0), g.in_chg_c.clip(upper=0)]
    X = np.column_stack(cols)
    return (X, g[FUT].values.astype(float)) if futures else (X, None)


def walk_forward(g, futures=False):
    """g: one fuel, sorted by date. Returns the forecast for every row that has enough past, using earlier rows only."""
    g = g.reset_index(drop=True)
    X, F = design(g, futures)
    y = g.chg_c.values
    pred, coefs = np.full(len(g), np.nan), {}
    names = DAYS + ["carry_after_rise", "carry_after_drop"] + (FUT if futures else [])
    for i in range(len(g)):
        if i < MIN_TRAIN:
            continue
        if futures:
            lo, hi = np.nanpercentile(F[:i], 1, axis=0), np.nanpercentile(F[:i], 99, axis=0)
            Fc = np.clip(F[:i + 1], lo, hi)
            A, ok = np.column_stack([X[:i + 1], Fc]), ~np.isnan(Fc).any(axis=1)
            if not ok[i] or ok[:i].sum() < MIN_TRAIN:
                continue
            b, *_ = np.linalg.lstsq(A[:i][ok[:i]], y[:i][ok[:i]], rcond=None)
            pred[i] = A[i] @ b
        else:
            b, *_ = np.linalg.lstsq(X[:i], y[:i], rcond=None)         # rows before i only: their answers were posted before the bet
            pred[i] = X[i] @ b
        coefs = dict(zip(names, b))
    return pred, coefs


def main():
    d = pd.read_csv(OUT / "aaa_moves.csv", parse_dates=["date"])
    d = d[d.chg_c.notna() & d.in_chg_c.notna()].sort_values(["fuel", "date"])
    d = add_futures(d)
    parts, R = [], []
    for fuel, g in d.groupby("fuel"):
        g = g.reset_index(drop=True)
        g["history_says_c"], c1 = walk_forward(g)
        g["history_fut_says_c"], c2 = walk_forward(g, futures=True)
        R.append({"view": "0 what history says (latest fit)", "model": "history", "market": fuel + " daily", "group": "carry after a rise / after a drop",
                  "carry_after_rise": round(c1["carry_after_rise"], 2), "carry_after_drop": round(c1["carry_after_drop"], 2),
                  **{f"weekday_{k}_c": round(c1[k], 2) for k in DAYS}})
        R.append({"view": "0 what history says (latest fit)", "model": "history + futures", "market": fuel + " daily", "group": "carry, and cents of AAA per 1c of futures",
                  "carry_after_rise": round(c2["carry_after_rise"], 2), "carry_after_drop": round(c2["carry_after_drop"], 2),
                  **{k: round(c2[k], 3) for k in FUT}, **{f"weekday_{k}_c": round(c2[k], 2) for k in DAYS}})
        parts.append(g)
    a = pd.concat(parts, ignore_index=True)
    k = a[a.history_says_c.notna() & a.crowd_exp_10am_c.notna()].copy()
    k["crowd_says_c"], k["came_c"] = k.crowd_exp_10am_c, k.chg_c
    k = k.merge(center_line(), on=["fuel", "date"], how="left")
    k["crowd_off_c"] = k.came_c - k.crowd_says_c                       # plus = the real number came in above the crowd's guess
    k["crowd_err_c"] = k.crowd_off_c.abs()
    k["half"] = k.groupby("fuel").cumcount() < k.groupby("fuel").fuel.transform("size") / 2
    k["half"] = np.where(k.half, "first half of days", "second half of days")
    k["day_type"] = np.where(k.weekday.isin(["Sat", "Sun", "Mon"]), "Sat-Mon number", "Tue-Fri number")
    k["heading_in"] = np.where(k.in_chg_c > 0.3, "after a rise", np.where(k.in_chg_c < -0.3, "after a drop", "after a flat day"))
    for tag, col in (("", "history_says_c"), ("_fut", "history_fut_says_c")):
        gap = k[col] - k.crowd_says_c
        k["gap" + tag + "_c"] = gap
        k["gap_band" + tag] = gap.abs().map(lambda v: next((n for lo, hi, n in GAPS if lo <= v < hi), None) if pd.notna(v) else None)
        k["side" + tag] = np.where(gap > 0, "history higher than crowd (buy YES)", "history lower than crowd (buy NO)")
        k["toward" + tag + "_c"] = k.crowd_off_c * np.sign(gap)       # plus = the real number landed on our side of the crowd
        k["landed" + tag] = np.where(k.crowd_off_c.abs() < 0.05, np.nan, (k["toward" + tag + "_c"] > 0).astype(float))
        k["err" + tag + "_c"] = (k.came_c - k[col]).abs()
        k["nudge25_err" + tag + "_c"] = (k.came_c - (k.crowd_says_c + 0.25 * gap)).abs()
        k["bet_ret" + tag] = np.where(gap > 0, k.yes_ret_10am, k.no_ret_10am)
        k["center_bet" + tag] = np.where(gap > 0, k.center_yes_ret, k.center_no_ret)
    for nm, col in (("crowd_carry", "crowd_says_c"), ("history_carry", "history_says_c"), ("real_carry", "came_c")):
        k[nm] = np.where(k.in_chg_c.abs() >= 0.3, k[col] / k.in_chg_c, np.nan)
    keep = ["fuel", "date", "weekday", "in_chg_c", "in_band"] + FUT + ["history_says_c", "history_fut_says_c", "crowd_says_c", "came_c", "crowd_off_c", "crowd_err_c",
            "gap_c", "gap_band", "side", "toward_c", "landed", "err_c", "nudge25_err_c", "bet_ret",
            "gap_fut_c", "gap_band_fut", "side_fut", "toward_fut_c", "landed_fut", "err_fut_c", "nudge25_err_fut_c", "bet_ret_fut",
            "center_yes_ret", "center_no_ret", "center_line_yes_ask", "center_line_spread", "center_bet", "center_bet_fut",
            "yes_ret_10am", "no_ret_10am", "crowd_carry", "history_carry", "real_carry", "half", "day_type", "heading_in"]
    out = k[keep].copy()
    out["date"] = out.date.dt.strftime("%Y-%m-%d")
    out.round(4).to_csv(OUT / "combine_test.csv", index=False)

    def block(view, model, tag, mk, x, group):
        says = "history_says_c" if tag == "" else "history_fut_says_c"
        v, t, ld = x["bet_ret" + tag].dropna(), x["toward" + tag + "_c"], x["landed" + tag]
        return {"view": view, "model": model, "market": mk, "group": group, "days": len(x), "our_guess_c": round(x[says].mean(), 2), "crowd_says_c": round(x.crowd_says_c.mean(), 2),
                "came_c": round(x.came_c.mean(), 2), "avg_gap_size_c": round(x["gap" + tag + "_c"].abs().mean(), 2),
                "landed_our_side_pct": round(100 * ld.mean(), 0) if ld.notna().any() else np.nan,
                "toward_us_c": round(t.mean(), 2), "toward_us_noise_c": round(noise(t), 2),
                "bet_per100": round(100 * v.mean(), 1) if len(v) else np.nan, "bet_noise": round(100 * noise(v), 1) if len(v) > 1 else np.nan, "bet_days": len(v),
                "our_err_c": round(x["err" + tag + "_c"].median(), 2), "crowd_err_c": round(x.crowd_err_c.median(), 2), "nudge25_err_c": round(x["nudge25_err" + tag + "_c"].median(), 2),
                "we_closer_pct": round(100 * (x["err" + tag + "_c"] < x.crowd_err_c).mean(), 0)}

    for fuel, x0 in k.groupby("fuel"):
        mk = fuel + " daily"
        for model, tag in (("history", ""), ("history + futures", "_fut")):
            x = x0[x0["gap" + tag + "_c"].notna()]
            R.append(block("1 who was closer, all days", model, tag, mk, x, "all days"))
            for b, q in x.groupby("gap_band" + tag):
                R.append(block("2 by size of the gap with the crowd", model, tag, mk, q, b[2:]))
            big = x[x["gap" + tag + "_c"].abs() >= 0.5]
            R.append(block("3 THE DECIDING NUMBER: days with a gap of 0.5c or more", model, tag, mk, big, "all such days"))
            for s, q in big.groupby("side" + tag):
                R.append(block("3 THE DECIDING NUMBER: days with a gap of 0.5c or more", model, tag, mk, q, s))
            for s, q in big.groupby("half"):
                R.append(block("3 THE DECIDING NUMBER: days with a gap of 0.5c or more", model, tag, mk, q, s))
            for (dt, hi), q in x.groupby(["day_type", "heading_in"]):
                r = block("4 the ingredients side by side", model, tag, mk, q, f"{dt}, {hi}")
                r.update({"heading_in_c": round(q.in_chg_c.mean(), 2), "crowd_carry": round(q.crowd_carry.median(), 2), "history_carry": round(q.history_carry.median(), 2),
                          "real_carry": round(q.real_carry.median(), 2)})
                R.append(r)
        def cl(model, tag, x, group):
            v = x["center_bet" + tag].dropna()
            return {"view": "6 second look: bet on the one line nearest the crowd's center", "model": model, "market": mk, "group": group, "days": len(x), "bet_days": len(v),
                    "bet_per100": round(100 * v.mean(), 1) if len(v) else np.nan, "bet_noise": round(100 * noise(v), 1) if len(v) > 1 else np.nan,
                    "won_pct": round(100 * (v > 0).mean(), 0) if len(v) else np.nan}
        for nm, col in (("baseline: always buy YES at the center", "center_yes_ret"), ("baseline: always buy NO at the center", "center_no_ret")):
            v = x0[col].dropna()
            R.append({"view": "6 second look: bet on the one line nearest the crowd's center", "model": "none", "market": mk, "group": nm, "days": len(x0), "bet_days": len(v),
                      "bet_per100": round(100 * v.mean(), 1), "bet_noise": round(100 * noise(v), 1), "won_pct": round(100 * (v > 0).mean(), 0)})
        for model, tag in (("history", ""), ("history + futures", "_fut")):
            x = x0[x0["gap" + tag + "_c"].notna()]
            g5, g1 = x[x["gap" + tag + "_c"].abs() >= 0.5], x[x["gap" + tag + "_c"].abs() >= 1.0]
            R.append(cl(model, tag, x, "every day, our side"))
            R.append(cl(model, tag, g5, "gap 0.5c or more"))
            for hname, q in g5.groupby("half"):
                R.append(cl(model, tag, q, "gap 0.5c or more, " + hname))
            R.append(cl(model, tag, g1, "gap 1c or more"))
        both = x0[x0.gap_fut_c.notna()]
        R.append({"view": "5 same days, three guesses", "model": "all", "market": mk, "group": "typical miss (c)", "days": len(both), "crowd_err_c": round(both.crowd_err_c.median(), 2),
                  "history_err_c": round(both.err_c.median(), 2), "history_fut_err_c": round(both.err_fut_c.median(), 2),
                  "crowd_mean_err_c": round(both.crowd_err_c.mean(), 2), "history_mean_err_c": round(both.err_c.mean(), 2), "history_fut_mean_err_c": round(both.err_fut_c.mean(), 2),
                  "fut_beats_history_pct": round(100 * (both.err_fut_c < both.err_c).mean(), 0), "fut_beats_crowd_pct": round(100 * (both.err_fut_c < both.crowd_err_c).mean(), 0)})
    S = pd.DataFrame(R)
    S.to_csv(OUT / "combine_test_summary.csv", index=False)
    print(f"combine_test: {len(k)} fuel-days with both numbers; {int(k.gap_fut_c.notna().sum())} with futures; summary rows {len(S)}")


if __name__ == "__main__":
    main()

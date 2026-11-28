#!/usr/bin/env python3
"""Combine test (Dan, 2026-11-28): the size of the move heading in x the weekday x the crowd's carry, in one number.

  history says   next AAA change = weekday effect + carry of the last rise + carry of the last drop.
                 A tiny fit on AAA days only, refit every day on EARLIER days only (walk-forward). No Kalshi data in it.
  crowd says     the crowd's expected change at 10 AM (center of the ladder minus the AAA number already posted).
                 The open gap ratio (Q011) is this number divided by the last move.
  gap            history says minus crowd says. Plus = history expects a higher number than the crowd.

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


def design(g):
    X = np.column_stack([(g.weekday == d).astype(float) for d in DAYS] + [g.in_chg_c.clip(lower=0), g.in_chg_c.clip(upper=0)])
    return X


def walk_forward(g):
    """g: one fuel, sorted by date, rows with chg_c and in_chg_c. Returns history_says for every row that has enough past."""
    g = g.reset_index(drop=True)
    X, y = design(g), g.chg_c.values
    pred, coefs = np.full(len(g), np.nan), {}
    for i in range(len(g)):
        if i < MIN_TRAIN:
            continue
        b, *_ = np.linalg.lstsq(X[:i], y[:i], rcond=None)             # rows before i only: their answers were posted before the bet
        pred[i] = X[i] @ b
        coefs = dict(zip(DAYS + ["carry_after_rise", "carry_after_drop"], b))
    g["history_says_c"] = pred
    return g, coefs


def main():
    d = pd.read_csv(OUT / "aaa_moves.csv", parse_dates=["date"])
    d = d[d.chg_c.notna() & d.in_chg_c.notna()].sort_values(["fuel", "date"])
    parts, R = [], []
    for fuel, g in d.groupby("fuel"):
        g, coefs = walk_forward(g)
        R.append({"view": "0 what history says (latest fit)", "market": fuel + " daily", "group": "carry after a rise / after a drop",
                  "carry_after_rise": round(coefs["carry_after_rise"], 2), "carry_after_drop": round(coefs["carry_after_drop"], 2),
                  **{f"weekday_{k}_c": round(coefs[k], 2) for k in DAYS}})
        parts.append(g)
    a = pd.concat(parts, ignore_index=True)
    k = a[a.history_says_c.notna() & a.crowd_exp_10am_c.notna()].copy()
    k["crowd_says_c"], k["came_c"] = k.crowd_exp_10am_c, k.chg_c
    k["gap_c"] = k.history_says_c - k.crowd_says_c
    k["gap_band"] = k.gap_c.abs().map(lambda v: next(n for lo, hi, n in GAPS if lo <= v < hi))
    k["side"] = np.where(k.gap_c > 0, "history higher than crowd (buy YES)", "history lower than crowd (buy NO)")
    k["crowd_off_c"] = k.came_c - k.crowd_says_c                       # plus = the real number came in above the crowd's guess
    k["toward_history_c"] = k.crowd_off_c * np.sign(k.gap_c)          # plus = the real number landed on history's side
    k["landed_history_side"] = np.where(k.crowd_off_c.abs() < 0.05, np.nan, (k.toward_history_c > 0).astype(float))
    k["history_err_c"], k["crowd_err_c"] = (k.came_c - k.history_says_c).abs(), k.crowd_off_c.abs()
    k["nudge25_err_c"] = (k.came_c - (k.crowd_says_c + 0.25 * k.gap_c)).abs()
    k["bet_ret"] = np.where(k.gap_c > 0, k.yes_ret_10am, k.no_ret_10am)
    k["crowd_carry"] = np.where(k.in_chg_c.abs() >= 0.3, k.crowd_says_c / k.in_chg_c, np.nan)
    k["history_carry"] = np.where(k.in_chg_c.abs() >= 0.3, k.history_says_c / k.in_chg_c, np.nan)
    k["real_carry"] = np.where(k.in_chg_c.abs() >= 0.3, k.came_c / k.in_chg_c, np.nan)
    k["half"] = k.groupby("fuel").cumcount() < k.groupby("fuel").fuel.transform("size") / 2
    k["half"] = np.where(k.half, "first half of days", "second half of days")
    k["day_type"] = np.where(k.weekday.isin(["Sat", "Sun", "Mon"]), "Sat-Mon number", "Tue-Fri number")
    k["heading_in"] = np.where(k.in_chg_c > 0.3, "after a rise", np.where(k.in_chg_c < -0.3, "after a drop", "after a flat day"))
    keep = ["fuel", "date", "weekday", "in_chg_c", "in_band", "history_says_c", "crowd_says_c", "came_c", "gap_c", "gap_band", "side", "crowd_off_c", "toward_history_c",
            "landed_history_side", "history_err_c", "crowd_err_c", "nudge25_err_c", "yes_ret_10am", "no_ret_10am", "bet_ret", "crowd_carry", "history_carry", "real_carry", "half", "day_type", "heading_in"]
    k[keep].round(4).to_csv(OUT / "combine_test.csv", index=False)

    def block(view, mk, x, group):
        v = x.bet_ret.dropna()
        return {"view": view, "market": mk, "group": group, "days": len(x), "history_says_c": round(x.history_says_c.mean(), 2), "crowd_says_c": round(x.crowd_says_c.mean(), 2),
                "came_c": round(x.came_c.mean(), 2), "avg_gap_size_c": round(x.gap_c.abs().mean(), 2),
                "landed_history_side_pct": round(100 * x.landed_history_side.mean(), 0) if x.landed_history_side.notna().any() else np.nan,
                "toward_history_c": round(x.toward_history_c.mean(), 2), "toward_history_noise_c": round(noise(x.toward_history_c), 2),
                "bet_per100": round(100 * v.mean(), 1) if len(v) else np.nan, "bet_noise": round(100 * noise(v), 1) if len(v) > 1 else np.nan, "bet_days": len(v),
                "history_err_c": round(x.history_err_c.median(), 2), "crowd_err_c": round(x.crowd_err_c.median(), 2), "nudge25_err_c": round(x.nudge25_err_c.median(), 2),
                "history_closer_pct": round(100 * (x.history_err_c < x.crowd_err_c).mean(), 0)}

    for fuel, x in k.groupby("fuel"):
        mk = fuel + " daily"
        R.append(block("1 who was closer, all days", mk, x, "all days"))
        for b, q in x.groupby("gap_band"):
            R.append(block("2 by size of the gap between history and the crowd", mk, q, b[2:]))
        big = x[x.gap_c.abs() >= 0.5]
        R.append(block("3 THE DECIDING NUMBER: days with a gap of 0.5c or more", mk, big, "all such days"))
        for s, q in big.groupby("side"):
            R.append(block("3 THE DECIDING NUMBER: days with a gap of 0.5c or more", mk, q, s))
        for s, q in big.groupby("half"):
            R.append(block("3 THE DECIDING NUMBER: days with a gap of 0.5c or more", mk, q, s))
        for (dt, hi), q in x.groupby(["day_type", "heading_in"]):
            r = block("4 the three ingredients side by side", mk, q, f"{dt}, {hi}")
            r.update({"heading_in_c": round(q.in_chg_c.mean(), 2), "crowd_carry": round(q.crowd_carry.median(), 2), "history_carry": round(q.history_carry.median(), 2),
                      "real_carry": round(q.real_carry.median(), 2)})
            R.append(r)
    S = pd.DataFrame(R)
    S.to_csv(OUT / "combine_test_summary.csv", index=False)
    print(f"combine_test: {len(k)} fuel-days with both numbers; summary rows {len(S)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""State gas ladders: a second look at "weekend numbers after a rise" (Q012) on Kalshi's 50 state markets. Dan, 2026-11-28.

Raw state files only (data/lake/kalshi/KXAAAGASD<ST>/); the state markets are not in the master. Per state and day:
  state AAA numbers   the settle value of each day's market (the state's own AAA average)
  heading in          yesterday's number minus the day before (known when the market opens)
  crowd says          crowd center minus yesterday's number. Center = the master's exact rule: last hourly quote per line
                      within 6 hours of the slot, lines with a bid-ask of 10c or less, where the ladder crosses 50%.
  came                the number being bet on minus yesterday's number
  center-line bet     YES and NO on the one line nearest the center, ask + fee 0.07*p*(1-p)
Fifty states share each calendar day, so the DAY is the sample: average across states per day, then noise across days.
Out: research/engine_room/state_weekend_check.csv (one row per state x day x slot), state_weekend_check_summary.csv.
Plan and the deciding number: research/LOG.md 2026-11-28.
"""
import glob
import os
import pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAKE, OUT = ROOT / "data/lake/kalshi", ROOT / "research/engine_room"
ET = "America/New_York"
SLOTS = {"10 AM": 10, "10 PM": 22}


def fee(p):
    return 0.07 * p * (1 - p)


def crossing(strikes, mids, level=0.5):
    for i in range(len(strikes) - 1):
        if mids[i] >= level > mids[i + 1]:
            return strikes[i] + (mids[i] - level) / (mids[i] - mids[i + 1]) * (strikes[i + 1] - strikes[i])
    return np.nan


def one_state(d):
    st = os.path.basename(d)[-2:]
    m = pd.read_csv(os.path.join(d, "markets.csv"))
    m = m[(m.strike_type == "greater") & m.floor_strike.notna() & m.expiration_value.notna()].copy()
    if m.empty or not os.path.exists(os.path.join(d, "candles_60m.csv.gz")):
        return []
    m["date"] = pd.to_datetime(m.event_ticker.str.split("-").str[1], format="%y%b%d", errors="coerce")
    m["value"] = pd.to_numeric(m.expiration_value, errors="coerce")
    m["settled_yes"] = (m.result == "yes").astype(int)
    aaa = m.drop_duplicates("event_ticker").set_index("date").value.sort_index().asfreq("D")
    c = pd.read_csv(os.path.join(d, "candles_60m.csv.gz")).dropna(subset=["yes_bid", "yes_ask"]).drop_duplicates(["ticker", "end_ts"])
    c["end"] = pd.to_datetime(c.end_ts, unit="s", utc=True).dt.tz_convert(ET)
    c = c.merge(m[["ticker", "event_ticker", "floor_strike", "date", "settled_yes"]], on="ticker").sort_values("end")
    rows = []
    for ev, g in c.groupby("event_ticker"):
        D = g.date.iloc[0]
        y, y2 = aaa.get(D - pd.Timedelta(days=1), np.nan), aaa.get(D - pd.Timedelta(days=2), np.nan)
        if pd.isna(y) or pd.isna(aaa.get(D, np.nan)):
            continue
        for slot, h in SLOTS.items():
            t = (D - pd.Timedelta(days=1) + pd.Timedelta(hours=h)).tz_localize(ET)
            w = g[(g.end <= t) & (g.end > t - pd.Timedelta(hours=6))]
            q = w.drop_duplicates("ticker", keep="last").sort_values("floor_strike")
            q = q.assign(mid=(q.yes_bid + q.yes_ask) / 2, spread=q.yes_ask - q.yes_bid)
            good = q[q.spread <= 0.10 + 1e-9]
            center = crossing(good.floor_strike.values, good.mid.values) if len(good) > 1 else np.nan
            r = {"state": st, "date": D.date(), "slot": slot, "weekday": D.day_name()[:3], "aaa_yesterday": y, "aaa_came": aaa[D],
                 "in_chg_c": (y - y2) * 100 if pd.notna(y2) else np.nan, "came_c": (aaa[D] - y) * 100, "lines_quoted": len(q), "lines_tight": len(good),
                 "center": center, "crowd_says_c": (center - y) * 100 if pd.notna(center) else np.nan}
            tr = good[(good.yes_bid >= 0.03) & (good.yes_ask <= 0.97)]
            if pd.notna(center) and len(tr):
                k = tr.iloc[(tr.floor_strike - center).abs().argsort().iloc[0]]
                yc, nc = k.yes_ask + fee(k.yes_ask), (1 - k.yes_bid) + fee(1 - k.yes_bid)
                r.update({"center_line": k.floor_strike, "center_yes_ask": k.yes_ask, "center_spread": k.spread,
                          "center_yes_ret": (k.settled_yes - yc) / yc, "center_no_ret": ((1 - k.settled_yes) - nc) / nc})
            rows.append(r)
    return rows


def noise(v):
    v = pd.Series(v).dropna()
    return 2 * v.std() / np.sqrt(len(v)) if len(v) > 1 else np.nan


def main():
    rows = []
    for d in sorted(glob.glob(str(LAKE / "KXAAAGASD??"))):
        rows += one_state(d)
    a = pd.DataFrame(rows)
    a["crowd_off_c"] = a.came_c - a.crowd_says_c
    a["day_type"] = np.where(a.weekday.isin(["Sat", "Sun", "Mon"]), "Sat-Mon number", "Tue-Fri number")
    a["heading_in"] = np.where(a.in_chg_c > 0.3, "after a rise", np.where(a.in_chg_c < -0.3, "after a drop", np.where(a.in_chg_c.notna(), "after a flat day", None)))
    a.round(4).to_csv(OUT / "state_weekend_check.csv", index=False)
    R = []
    for slot, x in a.groupby("slot"):
        R.append({"slot": slot, "group": "COVERAGE: all state-days", "state_days": len(x), "with_a_center": int(x.center.notna().sum()),
                  "share_with_center_pct": round(100 * x.center.notna().mean(), 0), "calendar_days": x.date.nunique(), "states": x.state.nunique()})
        u = x[x.crowd_off_c.notna() & x.heading_in.notna()]
        dates = sorted(u.date.unique())
        early = set(dates[:len(dates) // 2])
        for (dt, hi), q in u.groupby(["day_type", "heading_in"]):
            per = q.groupby("date").agg(off=("crowd_off_c", "mean"), yes=("center_yes_ret", "mean"), no=("center_no_ret", "mean"), n=("state", "size"),
                                        says=("crowd_says_c", "mean"), came=("came_c", "mean"), inn=("in_chg_c", "mean"))
            e, l = per[per.index.isin(early)], per[~per.index.isin(early)]
            R.append({"slot": slot, "group": f"{dt}, {hi}", "state_days": len(q), "calendar_days": len(per), "states": q.state.nunique(),
                      "heading_in_c": round(per.inn.mean(), 2), "crowd_says_c": round(per.says.mean(), 2), "came_c": round(per.came.mean(), 2),
                      "crowd_miss_c": round(per.off.mean(), 2), "crowd_miss_noise_c": round(noise(per.off), 2),
                      "state_days_below_crowd_pct": round(100 * (q.crowd_off_c < -0.05).mean(), 0), "calendar_days_below_crowd_pct": round(100 * (per.off < 0).mean(), 0),
                      "miss_first_half_c": round(e.off.mean(), 2) if len(e) else np.nan, "miss_second_half_c": round(l.off.mean(), 2) if len(l) else np.nan,
                      "yes_per100": round(100 * per.yes.mean(), 1), "yes_noise": round(100 * noise(per.yes), 1),
                      "no_per100": round(100 * per.no.mean(), 1), "no_noise": round(100 * noise(per.no), 1), "bet_state_days": int(q.center_yes_ret.notna().sum())})
    S = pd.DataFrame(R)
    S.to_csv(OUT / "state_weekend_check_summary.csv", index=False)
    print(f"state check: {len(a)} state-day-slots, {a.state.nunique()} states, {a.date.nunique()} days; with a center: {int(a.center.notna().sum())}")


if __name__ == "__main__":
    main()

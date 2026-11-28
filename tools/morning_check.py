#!/usr/bin/env python3
"""Morning check (Dan, 2026-11-28, Q015): is the national crowd slow in its first hours after a drop?

Raw national files (data/lake/kalshi/KXAAAGASD, KXDIESELD), hourly quotes. For every bet day and every hour from 9 AM to
11 PM ET: the crowd center by the master's rule (last hourly quote per line within 6 hours, lines with a bid-ask of 10c or
less, where the ladder crosses 50%), what the crowd expects (center minus the AAA number already posted), what came, and
YES / NO on the one line nearest the center (ask + fee). The day is the sample. Raw files bypass the builder, so the vault
cutoff is applied here: nothing that settles after VAULT_AFTER is read into the results.
Out: research/engine_room/morning_check.csv (fuel x day x hour), morning_check_summary.csv. Plan: research/LOG.md.
"""
import pathlib
import numpy as np
import pandas as pd
import state_check as sc

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAKE, OUT = ROOT / "data/lake/kalshi", ROOT / "research/engine_room"
VAULT_AFTER = "2026-11-27"
HOURS = list(range(9, 24))


def label(h):
    return f"{h if h <= 12 else h - 12} {'AM' if h < 12 else 'PM'}"


def noise(v):
    v = pd.Series(v).dropna()
    return 2 * v.std() / np.sqrt(len(v)) if len(v) > 1 else np.nan


def main():
    sc.SLOTS = {label(h): h for h in HOURS}
    parts = []
    for fuel, series in (("gas", "KXAAAGASD"), ("diesel", "KXDIESELD")):
        a = pd.DataFrame(sc.one_state(str(LAKE / series)))
        a["fuel"] = fuel
        parts.append(a.drop(columns=["state"]))
    a = pd.concat(parts, ignore_index=True)
    a = a[pd.to_datetime(a.date) <= VAULT_AFTER].copy()
    a["hour"] = a.slot.map({label(h): h for h in HOURS})
    a["crowd_off_c"] = a.came_c - a.crowd_says_c
    a["day_type"] = np.where(a.weekday.isin(["Sat", "Sun", "Mon"]), "Sat-Mon number", "Tue-Fri number")
    a["heading_in"] = np.where(a.in_chg_c > 0.3, "after a rise", np.where(a.in_chg_c < -0.3, "after a drop", np.where(a.in_chg_c.notna(), "after a flat day", None)))
    a.round(4).to_csv(OUT / "morning_check.csv", index=False)
    R = []
    for fuel, x in a.groupby("fuel"):
        days_all = x.date.nunique()
        groups = [("all days", x)] + [(hi, x[x.heading_in == hi]) for hi in ("after a drop", "after a rise", "after a flat day")]
        groups += [(f"{hi}, {dt}", x[(x.heading_in == hi) & (x.day_type == dt)]) for hi in ("after a drop", "after a rise") for dt in ("Sat-Mon number", "Tue-Fri number")]
        for name, g in groups:
            tot = g.date.nunique()
            # same days at every hour: days that have a center at 10 AM and at 10 PM, so the path is not a change of sample
            both = set(g[(g.hour == 10) & g.crowd_off_c.notna()].date) & set(g[(g.hour == 22) & g.crowd_off_c.notna()].date)
            for h in HOURS:
                q = g[(g.hour == h) & g.crowd_off_c.notna()]
                s = q[q.date.isin(both)]
                R.append({"market": fuel + " daily", "group": name, "hour": label(h), "hour_24": h, "days_in_group": tot, "days_with_center": len(q),
                          "crowd_says_c": round(q.crowd_says_c.mean(), 2), "came_c": round(q.came_c.mean(), 2),
                          "crowd_miss_c": round(q.crowd_off_c.mean(), 2), "crowd_miss_noise_c": round(noise(q.crowd_off_c), 2),
                          "typical_miss_size_c": round(q.crowd_off_c.abs().median(), 2), "avg_miss_size_c": round(q.crowd_off_c.abs().mean(), 2),
                          "days_below_crowd_pct": round(100 * (q.crowd_off_c < -0.05).mean(), 0) if len(q) else np.nan,
                          "same_days": len(s), "same_days_miss_c": round(s.crowd_off_c.mean(), 2), "same_days_miss_noise_c": round(noise(s.crowd_off_c), 2),
                          "same_days_avg_miss_size_c": round(s.crowd_off_c.abs().mean(), 2),
                          "yes_per100": round(100 * q.center_yes_ret.mean(), 1), "yes_noise": round(100 * noise(q.center_yes_ret), 1),
                          "no_per100": round(100 * q.center_no_ret.mean(), 1), "no_noise": round(100 * noise(q.center_no_ret), 1),
                          "center_spread_c": round(100 * q.center_spread.median(), 1) if "center_spread" in q and q.center_spread.notna().any() else np.nan})
    S = pd.DataFrame(R)
    S.to_csv(OUT / "morning_check_summary.csv", index=False)
    print(f"morning check: {len(a)} fuel-day-hours, days gas {a[a.fuel=='gas'].date.nunique()} diesel {a[a.fuel=='diesel'].date.nunique()}, last day {a.date.max()}")


if __name__ == "__main__":
    main()

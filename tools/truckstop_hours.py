#!/usr/bin/env python3
"""Truckstop repricing hours (Q016, 2026-11-28): at what hours of the day do posted truckstop prices change?

Reads our own hourly recordings (data/live/truckstops/*.csv). A change is counted in the hour (ET) our snapshot first shows
a different price for the same chain + store + product (snapshots more than 2.5 hours apart are skipped), so the real
change happened up to an hour earlier. Out: research/engine_room/truckstop_reprice_hours.csv, one row per chain x fuel x
hour: store-hours seen, changes, share of stores changing in that hour, average size, share down. A count, not a test.
Usage: python3 tools/truckstop_hours.py
"""
import glob
import pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "research/engine_room/truckstop_reprice_hours.csv"


def kind(p):
    p = p.str.lower()
    return np.where(p.str.contains("diesel") & ~p.str.contains("auto|def|bio"), "truck diesel",
           np.where(p.str.contains("auto diesel"), "auto diesel",
           np.where(p.str.contains("unl|regular") & ~p.str.contains("mid|plus|prem|super"), "regular gas", "other")))


def main():
    d = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob(str(ROOT / "data/live/truckstops/2026-*.csv")))], ignore_index=True)
    d["ts"] = pd.to_datetime(d.ts_utc, utc=True).dt.tz_convert("America/New_York")
    d["fuel"] = kind(d["product"].astype(str))
    x = d[d.fuel != "other"].assign(snap=lambda t: t.ts.dt.floor("h")).sort_values("ts").drop_duplicates(["chain", "store", "product", "snap"], keep="last")
    x = x.sort_values(["chain", "store", "product", "ts"])
    g = x.groupby(["chain", "store", "product"])
    x["prev"], x["gap_h"] = g.price.shift(1), (x.ts - g.ts.shift(1)).dt.total_seconds() / 3600
    c = x[x.prev.notna() & (x.gap_h <= 2.5)].copy()
    c["chg_c"] = (c.price - c.prev) * 100
    c["changed"] = c.chg_c.abs() >= 0.05
    c["hour_et"] = c.ts.dt.hour
    r = c.groupby(["chain", "fuel", "hour_et"]).agg(store_hours=("changed", "size"), changes=("changed", "sum"),
                                                     avg_size_c=("chg_c", lambda v: v[v.abs() >= 0.05].abs().mean()),
                                                     down_pct=("chg_c", lambda v: 100 * (v[v.abs() >= 0.05] < 0).mean())).reset_index()
    r["stores_changing_pct"] = 100 * r.changes / r.store_hours
    tot = r.groupby(["chain", "fuel"]).changes.transform("sum")
    r["share_of_all_changes_pct"] = 100 * r.changes / tot
    r["first_snapshot_et"], r["last_snapshot_et"] = str(c.ts.min())[:16], str(c.ts.max())[:16]
    r.round(2).to_csv(OUT, index=False)
    for (ch, fu), q in r.groupby(["chain", "fuel"]):
        top = q.sort_values("stores_changing_pct", ascending=False).head(4)
        win = q[(q.hour_et >= 11) & (q.hour_et <= 18)].changes.sum() / max(q.changes.sum(), 1)
        print(f"{ch} {fu}: changes {int(q.changes.sum())}, busiest hours ET {[(int(a), round(b, 1)) for a, b in zip(top.hour_et, top.stores_changing_pct)]}, seen 11 AM-6 PM {100 * win:.0f}%")


if __name__ == "__main__":
    main()

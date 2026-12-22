"""Correlation pairs on the 2005-2026 daily store; pre-registered 2026-12-22.

Decide on day t's close, fill at day t+1's open. Costs applied afterwards
by model, from the trade's own holding period.

    python -m cfdinvest.research.statarb.pairs_daily <data_root>
"""
from __future__ import annotations

import os
import sys

import pandas as pd

from cfdinvest.research.statarb import pairs as pp
from cfdinvest.research.statarb import pairs_sweep as ps
from cfdinvest.research.statarb import residual as sa

ARMS = [("CORR", 10), ("CORR", 20), ("CORR", 40), ("DIST", 20)]


def load_daily(root):
    os.environ["CFD_DATA_ROOT"] = root
    from cfdinvest.config import load_config
    from cfdinvest.repository import DataRepository

    cfg = load_config()
    sectors = dict(cfg.universe.sectors or {})
    repo = DataRepository(cfg)
    have = set(repo.available_tickers("1d"))
    names = sorted(t for t in sectors if t in have)
    bars = repo.load_market(names, interval="1d", start="2005-01-01", end="2026-11-03",
                            columns=["open", "close"])
    C = bars["close"].unstack("ticker")
    O = bars["open"].unstack("ticker")
    C.index = C.index.tz_convert(None).normalize() if C.index.tz else C.index
    O.index = C.index
    E = O.shift(-1)              # the fill for a decision on row t: t+1's open
    sector = {t: sectors[t] for t in C.columns}
    return C, E, sector


def run_arms(C, E, sector, *, future=False, formation=252, trading=126, step=21):
    SP = pd.DataFrame(0.0, index=C.index, columns=C.columns)   # costs priced later
    out = {arm: [] for arm in ARMS}
    for f in range(formation, len(C) - 1, step):
        sl = slice(f, min(f + trading, len(C)))
        Dt, Et, SPt = C.iloc[sl], E.iloc[sl], SP.iloc[sl]
        Dw = Dt if future else C.iloc[f - formation:f]
        if not future:
            assert Dw.index[-1] < Dt.index[0]
        c = ps.candidates(Dw, sector)
        cache = {}
        for arm in ARMS:
            for a, b, sd in ps.select(c, *arm)[["a", "b", "sd"]].itertuples(index=False):
                if (a, b) not in cache:
                    cache[(a, b)] = pp.trade_pair(a, b, sd, Dt, Et, SPt, 2.0)
                out[arm] += cache[(a, b)]
    frames = {}
    for arm, rows in out.items():
        tr = pd.DataFrame(rows, columns=["day", "a", "b", "gross", "spread", "fin",
                                         "converged", "held"])
        tr["nights"] = tr["fin"] / 0.06 * 365
        frames[arm] = tr
    return frames


def priced(tr, model):
    tr = tr.copy()
    if model == "shares":
        cost = 0.0010 + 0.005 * tr["nights"] / 365
    elif model == "cfd":
        cost = 2 * 0.00129 + (0.0786 + 0.0025) * tr["nights"] / 365
    else:
        cost = 0.0
    tr["net"] = tr["gross"] - cost
    tr["spread"] = 0.0
    tr["fin"] = 0.0
    tr["net_spread_only"] = tr["net"]
    return tr


def main(root):
    C, E, sector = load_daily(root)
    print(f"days {len(C)} {C.index[0].date()} to {C.index[-1].date()}, names {C.shape[1]}")
    frames = run_arms(C, E, sector)
    print("\n% a pair trade, $1 a leg; per entry-day means; Newey-West t lag 20\n")
    for arm, tr in frames.items():
        g = sa.summary(priced(tr, "gross"), 21)
        s = sa.summary(priced(tr, "shares"), 21)
        k = sa.summary(priced(tr, "cfd"), 21)
        print(f"{arm[0]} {arm[1]:<3} trades {len(tr):>5}  gross {g['net']:+.3f} t {g['t_net']:+.2f}"
              f"  | SHARES net {s['net']:+.3f} t {s['t_net']:+.2f}  H1 {s['H1']:+.3f} H2 {s['H2']:+.3f}"
              f"  | CFD net {k['net']:+.3f} t {k['t_net']:+.2f}"
              f"  | conv {tr['converged'].mean()*100:.0f}% held med {tr['held'].median():.0f}d")
    print("\nshares net by year (CORR 10 / 20 / 40), per entry-day means:")
    years = {}
    for arm in ARMS[:3]:
        p = priced(frames[arm], "shares")
        p["year"] = pd.DatetimeIndex(p["day"]).year
        years[arm] = p.groupby("year").apply(lambda g: g.groupby("day")["net"].mean().mean() * 100)
    table = pd.DataFrame(years)
    table.columns = [f"CORR {n}" for _, n in ARMS[:3]]
    print(table.round(2).to_string())
    print("\nmutation, pairs chosen on the trading window itself:")
    fut = run_arms(C, E, sector, future=True)
    for arm in ARMS[:3]:
        g = sa.summary(priced(fut[arm], "gross"), 21)
        print(f"  {arm[0]} {arm[1]:<3} gross {g['net']:+.3f} t {g['t_net']:+.2f}")


if __name__ == "__main__":
    main(sys.argv[1])

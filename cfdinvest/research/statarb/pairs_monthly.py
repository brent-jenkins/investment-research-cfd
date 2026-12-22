"""Re-choose the pair arm every formation, as pre-registered 2026-12-22.

    python -m cfdinvest.research.statarb.pairs_monthly <data_root>
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from cfdinvest.research.statarb import pairs as pp
from cfdinvest.research.statarb import pairs_sweep as ps
from cfdinvest.research.statarb import residual as sa

LOOKBACK, MIN_TRADES = 126, 20
DEFAULT = ("DIST", 20)


def per_formation(D, E, SP, sector, formation=252, trading=126, step=21):
    """{formation index: {arm: trade rows with exit dates}}"""
    arms = [(r, n) for r in ("DIST", "CORR", "DIST+") for n in ps.COUNTS]
    pos = {d: i for i, d in enumerate(D.index)}
    out = {}
    for f in range(formation, len(D) - 1, step):
        Dw = D.iloc[f - formation:f]
        sl = slice(f, min(f + trading, len(D)))
        Dt, Et, SPt = D.iloc[sl], E.iloc[sl], SP.iloc[sl]
        c = ps.candidates(Dw, sector)
        cache, by_arm = {}, {}
        for arm in arms:
            rows = []
            for a, b, sd in ps.select(c, *arm)[["a", "b", "sd"]].itertuples(index=False):
                if (a, b) not in cache:
                    cache[(a, b)] = pp.trade_pair(a, b, sd, Dt, Et, SPt, 2.0)
                rows += cache[(a, b)]
            tr = pd.DataFrame(rows, columns=["day", "a", "b", "gross", "spread", "fin",
                                             "converged", "held"])
            tr["net"] = tr["gross"] - tr["spread"] - tr["fin"]
            tr["net_spread_only"] = tr["gross"] - tr["spread"]
            tr["exit"] = [D.index[pos[d] + h] for d, h in zip(tr["day"], tr["held"])]
            by_arm[arm] = tr
        out[f] = by_arm
    return out, arms


def main(root):
    D, E, SP, sector, _, _ = sa.load(root)
    forms, arms = per_formation(D, E, SP, sector)
    chosen_rows, picks = [], []
    for f, by_arm in forms.items():
        now, since = D.index[f], D.index[max(f - LOOKBACK, 0)]
        best, best_score = DEFAULT, -np.inf
        for arm in arms:
            past = pd.concat([forms[g][arm] for g in forms if g < f] or [pd.DataFrame()])
            if past.empty:
                continue
            closed = past[(past["exit"] < now) & (past["exit"] >= since)]
            if len(closed) >= MIN_TRADES and closed["net"].mean() > best_score:
                best, best_score = arm, closed["net"].mean()
        picks.append((now.date(), best, best_score))
        chosen_rows.append(by_arm[best])
    tr = pd.concat(chosen_rows, ignore_index=True)
    s = sa.summary(tr, 21)
    print(sa.fmt("MONTHLY RE-CHOICE", s) + f"  net spread-only {s['net_sp']:+.3f}")
    counts = pd.Series([f"{a} {n}" for _, (a, n), _ in picks]).value_counts()
    print("arms chosen:", ", ".join(f"{k} x{v}" for k, v in counts.items()))
    switches = sum(1 for x, y in zip(picks, picks[1:]) if x[1] != y[1])
    print(f"switches {switches} of {len(picks) - 1} re-choices")
    tr["year"] = pd.DatetimeIndex(tr["day"]).year
    for y, g in tr.groupby("year"):
        dd = g.groupby("day")[["gross", "net"]].mean()
        print(f"  {y}  trades {len(g):>4}  gross {dd['gross'].mean()*100:+.3f}  net {dd['net'].mean()*100:+.3f}")
    # M1: choose with hindsight -- the arm whose THIS-formation trades net
    # best. Must read strongly positive, or the selection is not wired in.
    hind = pd.concat([max(by_arm.values(), key=lambda t: t["net"].mean() if len(t) else -9)
                      for by_arm in forms.values()], ignore_index=True)
    print(sa.fmt("M1 chosen with hindsight", sa.summary(hind, 21)))


if __name__ == "__main__":
    main(sys.argv[1])

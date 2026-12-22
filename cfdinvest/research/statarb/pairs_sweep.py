"""Pair count x ranking sweep, as pre-registered in CLAUDE.md 2026-12-22.

    python -m cfdinvest.research.statarb.pairs_sweep <data_root>
"""
from __future__ import annotations

import itertools
import sys

import numpy as np
import pandas as pd

from cfdinvest.research.statarb import pairs as pp
from cfdinvest.research.statarb import residual as sa

COUNTS = (5, 10, 20, 40, 80)
MIN_CORR = 0.7


def candidates(Dw, sector):
    """Every same-sector pair with its distance, return correlation and sd."""
    w = Dw.dropna(axis=1, thresh=int(len(Dw) * 0.95)).ffill().bfill()
    norm = (w / w.iloc[0]).to_numpy()
    rets = w.pct_change().iloc[1:].to_numpy()
    corr = np.corrcoef(rets.T)
    cols = list(w.columns)
    rows = []
    for a, b in itertools.combinations(range(len(cols)), 2):
        if sector[cols[a]] != sector[cols[b]]:
            continue
        diff = norm[:, a] - norm[:, b]
        rows.append((cols[a], cols[b], float(diff @ diff), float(corr[a, b]), float(diff.std())))
    return pd.DataFrame(rows, columns=["a", "b", "dist", "corr", "sd"])


def select(c, ranking, n):
    if ranking == "DIST":
        return c.nsmallest(n, "dist")
    if ranking == "CORR":
        return c.nlargest(n, "corr")
    return c[c["corr"] >= MIN_CORR].nsmallest(n, "dist")


def run_all(D, E, SP, sector, formation=252, trading=126, step=21):
    out = {(r, n): [] for r in ("DIST", "CORR", "DIST+") for n in COUNTS}
    held = {k: [] for k in out}
    for f in range(formation, len(D) - 1, step):
        Dw = D.iloc[f - formation:f]
        sl = slice(f, min(f + trading, len(D)))
        Dt, Et, SPt = D.iloc[sl], E.iloc[sl], SP.iloc[sl]
        c = candidates(Dw, sector)
        cache = {}
        for (r, n) in out:
            chosen = select(c, r, n)
            held[(r, n)].append(len(chosen))
            for a, b, sd in chosen[["a", "b", "sd"]].itertuples(index=False):
                if (a, b) not in cache:
                    cache[(a, b)] = pp.trade_pair(a, b, sd, Dt, Et, SPt, 2.0)
                out[(r, n)] += cache[(a, b)]
    frames = {}
    for k, rows in out.items():
        tr = pd.DataFrame(rows, columns=["day", "a", "b", "gross", "spread", "fin",
                                         "converged", "held"])
        tr["net"] = tr["gross"] - tr["spread"] - tr["fin"]
        tr["net_spread_only"] = tr["gross"] - tr["spread"]
        frames[k] = tr
    return frames, {k: float(np.mean(v)) for k, v in held.items()}


def main(root):
    D, E, SP, sector, _, _ = sa.load(root)
    frames, mean_held = run_all(D, E, SP, sector)
    print("(% a pair trade, $1 a leg; per entry-day means; NW t lag 20)\n")
    print(f"{'arm':<11}{'pairs':>6}{'trades':>7}{'gross':>8}{'t':>7}{'net':>8}{'t':>7}"
          f"{'H1':>8}{'H2':>8}{'netSpr':>8}{'hit':>6}{'conv':>6}{'hold':>5}")
    for (r, n), tr in frames.items():
        if tr.empty:
            print(f"{r:<6}{n:>4}  no trades"); continue
        s = sa.summary(tr, 21)
        print(f"{r:<6}{n:>4}{mean_held[(r, n)]:>7.1f}{s['trades']:>7}{s['gross']:>+8.3f}{s['t_gross']:>+7.2f}"
              f"{s['net']:>+8.3f}{s['t_net']:>+7.2f}{s['H1']:>+8.3f}{s['H2']:>+8.3f}"
              f"{s['net_sp']:>+8.3f}{s['hit']:>6.1f}{tr['converged'].mean()*100:>6.0f}"
              f"{tr['held'].median():>5.0f}")
    base = frames[("DIST", 20)]
    print(f"\nreproduces the entry below (DIST 20): trades {len(base)}, "
          f"gross {sa.summary(base, 21)['gross']:+.3f}  [recorded 749, +0.885]")


if __name__ == "__main__":
    main(sys.argv[1])

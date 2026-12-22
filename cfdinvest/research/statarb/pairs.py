"""Distance-method pairs, as pre-registered in CLAUDE.md 2026-12-22.

    python -m cfdinvest.research.statarb.pairs <data_root>     (residual.py supplies the loader)
"""
from __future__ import annotations

import itertools
import sys

import numpy as np
import pandas as pd

from cfdinvest.research.statarb import residual as sa

FIN_RATE = 0.06


def form_pairs(Dw: pd.DataFrame, sector: dict, top: int, cross_sector: bool):
    """Closest pairs by SSD of rebased prices over the formation window."""
    w = Dw.dropna(axis=1, thresh=int(len(Dw) * 0.95)).ffill().bfill()
    norm = w / w.iloc[0]
    cols = list(norm.columns)
    X = norm.to_numpy()
    out = []
    for a, b in itertools.combinations(range(len(cols)), 2):
        if not cross_sector and sector[cols[a]] != sector[cols[b]]:
            continue
        diff = X[:, a] - X[:, b]
        out.append((float(diff @ diff), cols[a], cols[b], float(diff.std())))
    out.sort()
    return out[:top]


def trade_pair(a, b, sd, Dt, Et, SPt, open_k):
    """One pair over one trading window. Returns trade rows."""
    da, db = Dt[a].to_numpy(), Dt[b].to_numpy()
    ea, eb = Et[a].to_numpy(), Et[b].to_numpy()
    spa, spb = SPt[a].to_numpy(), SPt[b].to_numpy()
    days = Dt.index
    if not (np.isfinite(da[0]) and np.isfinite(db[0])):
        return []
    spread = da / da[0] - db / db[0]
    rows, pos, k0 = [], 0, None
    last = len(days) - 1
    for k in range(len(days)):
        s = spread[k]
        if not np.isfinite(s) or not (np.isfinite(ea[k]) and np.isfinite(eb[k])):
            continue
        if pos == 0 and k < last and abs(s) > open_k * sd:
            pos, k0 = (-1 if s > 0 else 1), k   # pos=+1: long a, short b
        elif pos != 0 and (np.sign(s) == pos or s == 0 or k == last):
            ra, rb = ea[k] / ea[k0] - 1, eb[k] / eb[k0] - 1
            gross = pos * (ra - rb)
            cost = ((spa[k0] + spb[k0]) / 2 + (spa[k] + spb[k]) / 2) / 1e4
            fin = FIN_RATE * (days[k] - days[k0]).days / 365
            converged = k != last or np.sign(s) == pos
            rows.append((days[k0], a, b, gross, cost, fin, converged, k - k0))
            pos = 0
    return rows


def run(D, E, SP, sector, *, formation=252, top=20, cross_sector=False,
        open_k=2.0, trading=126, step=21, future_check=False):
    rows = []
    n = len(D)
    for f in range(formation, n - 1, step):
        Dw = D.iloc[f - formation:f]
        assert Dw.index[-1] < D.index[f]          # formation never sees trading
        sl = slice(f, min(f + trading, n))
        Dt, Et, SPt = D.iloc[sl], E.iloc[sl], SP.iloc[sl]
        if future_check:  # M1: choose pairs on the TRADING window itself
            Dw = Dt
        for _, a, b, sd in form_pairs(Dw, sector, top, cross_sector):
            rows += trade_pair(a, b, sd, Dt, Et, SPt, open_k)
    tr = pd.DataFrame(rows, columns=["day", "a", "b", "gross", "spread", "fin",
                                     "converged", "held"])
    tr["net"] = tr["gross"] - tr["spread"] - tr["fin"]
    tr["net_spread_only"] = tr["gross"] - tr["spread"]
    tr["side"] = 1
    return tr


def report(label, tr):
    s = sa.summary(tr, 21)   # lag 20
    print(sa.fmt(label, s) + f"  held med {tr['held'].median():.0f}d")
    return s


def main(root):
    D, E, SP, sector, _, _ = sa.load(root)
    print(f"sessions {len(D)}, names {D.shape[1]}; first trading day {D.index[252].date()}")
    print("(% a pair trade on $1 a leg, per entry-day means, Newey-West t lag 20)\n")
    prim = run(D, E, SP, sector)
    s = report("PRIMARY 252d, sector, top20", prim)
    print(f"  net spread-only {s['net_sp']:+.3f}")
    c = prim[prim["converged"]]; t = prim[~prim["converged"]]
    print(f"  converged {len(c)} ({len(c)/len(prim)*100:.0f}%) gross {c['gross'].mean()*100:+.3f}"
          f"   timed out {len(t)} gross {t['gross'].mean()*100:+.3f}")
    pairs = prim.groupby(["a", "b"]).size().sort_values(ascending=False)
    print(f"  distinct pairs {len(pairs)}; most traded {', '.join(f'{a}/{b}' for a, b in pairs.index[:8])}")
    print("\nsecondary, deciding nothing:")
    report("formation 126d", run(D, E, SP, sector, formation=126))
    report("cross-sector pairs", run(D, E, SP, sector, cross_sector=True))
    report("top 5 pairs", run(D, E, SP, sector, top=5))
    report("open at 1.5 sd", run(D, E, SP, sector, open_k=1.5))
    report("open at 2.5 sd", run(D, E, SP, sector, open_k=2.5))
    prim["year"] = pd.DatetimeIndex(prim["day"]).year
    print("\nprimary by year:")
    for y, g in prim.groupby("year"):
        d = g.groupby("day")[["gross", "net"]].mean()
        print(f"  {y}  trades {len(g):>4}  gross {d['gross'].mean()*100:+.3f}  net {d['net'].mean()*100:+.3f}")
    print("\nmutation, the scorer must see an effect when one is handed to it:")
    report("M1 pairs chosen on the future", run(D, E, SP, sector, future_check=True))


if __name__ == "__main__":
    main(sys.argv[1])

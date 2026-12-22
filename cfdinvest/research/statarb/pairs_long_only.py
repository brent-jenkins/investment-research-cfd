"""Test B: pairs, long the laggard only, at Trading 212's costs. Pre-registered 2026-12-22.

    python -m cfdinvest.research.statarb.pairs_long_only <data_root>
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from cfdinvest.research.statarb import pairs_daily as pdl
from cfdinvest.research.statarb import pairs_sweep as ps
from cfdinvest.research.statarb import residual as sa

T212_COST = 0.0030 + 0.0005       # FX round trip + spread, one leg
ARMS = [("CORR", 20), ("CORR", 10), ("CORR", 40)]


def laggard_trades(a, b, sd, Dt, Et, sector_ret):
    """The pair rules unchanged; only the laggard is bought.

    ``sector_ret(name, k0, k)`` is the equal-weighted return of the name's
    sector, other names only, over the same fills.
    """
    da, db = Dt[a].to_numpy(), Dt[b].to_numpy()
    ea, eb = Et[a].to_numpy(), Et[b].to_numpy()
    if not (np.isfinite(da[0]) and np.isfinite(db[0])):
        return []
    spread = da / da[0] - db / db[0]
    rows, pos, k0, last = [], 0, None, len(Dt) - 1
    for k in range(len(Dt)):
        s = spread[k]
        if not np.isfinite(s) or not (np.isfinite(ea[k]) and np.isfinite(eb[k])):
            continue
        if pos == 0 and k < last and abs(s) > 2.0 * sd:
            pos, k0 = (-1 if s > 0 else 1), k      # +1: a is the laggard
        elif pos != 0 and (np.sign(s) == pos or s == 0 or k == last):
            name, e = (a, ea) if pos > 0 else (b, eb)
            ret = e[k] / e[k0] - 1
            ctrl = sector_ret(name, k0, k)
            rows.append((Dt.index[k0], name, ret, ctrl))
            pos = 0
    return rows


def main(root):
    C, E, sector = pdl.load_daily(root)
    print(f"days {len(C)}, names {C.shape[1]}")
    results = {}
    for arm in ARMS:
        rows = []
        for f in range(252, len(C) - 1, 21):
            sl = slice(f, min(f + 126, len(C)))
            Dt, Et = C.iloc[sl], E.iloc[sl]
            Ev = Et.to_numpy()
            cols = {t: j for j, t in enumerate(Et.columns)}

            def sector_ret(name, k0, k, Ev=Ev, cols=cols):
                others = [cols[o] for o in cols if sector[o] == sector[name] and o != name]
                x0, x1 = Ev[k0, others], Ev[k, others]
                ok = np.isfinite(x0) & np.isfinite(x1)
                return float(np.mean(x1[ok] / x0[ok] - 1)) if ok.sum() >= 3 else np.nan

            c = ps.candidates(C.iloc[f - 252:f], sector)
            for a, b, sd in ps.select(c, *arm)[["a", "b", "sd"]].itertuples(index=False):
                rows += laggard_trades(a, b, sd, Dt, Et, sector_ret)
        tr = pd.DataFrame(rows, columns=["day", "name", "ret", "ctrl"]).dropna()
        tr["net"] = tr["ret"] - T212_COST
        tr["excess"] = tr["ret"] - tr["ctrl"]
        results[arm] = tr

    print("\n% a trade, long the laggard only; per entry-day means; Newey-West t lag 20\n")
    for arm, tr in results.items():
        daily = tr.groupby("day")[["ret", "net", "ctrl", "excess"]].mean()
        half = daily.index[len(daily) // 2]
        h1, h2 = daily[daily.index < half], daily[daily.index >= half]
        print(f"{arm[0]} {arm[1]:<3} trades {len(tr):>5}"
              f"  net {daily.net.mean()*100:+.3f} t {sa.nw_t(daily.net, 20):+.2f}"
              f" (H1 {h1.net.mean()*100:+.3f} H2 {h2.net.mean()*100:+.3f})"
              f"  sector hold {daily.ctrl.mean()*100:+.3f}"
              f"  EXCESS {daily.excess.mean()*100:+.3f} t {sa.nw_t(daily.excess, 20):+.2f}"
              f" (H1 {h1.excess.mean()*100:+.3f} H2 {h2.excess.mean()*100:+.3f})"
              f"  hit {(tr.net > 0).mean()*100:.1f}%")


if __name__ == "__main__":
    main(sys.argv[1])

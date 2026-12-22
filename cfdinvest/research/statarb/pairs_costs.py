"""Reprice the pair arms under three cost models; vary the re-choice cadence.

Post hoc, after the sweep was read: secondary readings, deciding nothing.

    cfd     Capital's recorded terms: spread as measured, long 7.86%/yr,
            short 0.25%/yr, no FX fee on P&L (capital_rules.toml)
    shares  owning the shares, unlevered, through a low-cost broker:
            0.10% a round trip for both legs (commission + spread),
            0.5%/yr stock-borrow on the short, no financing on the long
            (paid for in cash), FX converted once and not per trade
    none    gross

    python -m cfdinvest.research.statarb.pairs_costs <data_root>
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from cfdinvest.research.statarb import pairs_monthly as pm
from cfdinvest.research.statarb import residual as sa

ARMS_SHOWN = [("DIST", n) for n in (5, 10, 20, 40, 80)] + [("CORR", n) for n in (5, 10, 20, 40, 80)]


def priced(tr: pd.DataFrame, model: str) -> pd.DataFrame:
    tr = tr.copy()
    days = tr["fin"] / 0.06 * 365               # calendar nights held
    if model == "cfd":
        tr["net"] = tr["gross"] - tr["spread"] - (0.0786 + 0.0025) * days / 365
    elif model == "shares":
        tr["net"] = tr["gross"] - 0.0010 - 0.005 * days / 365
    else:
        tr["net"] = tr["gross"]
    return tr


def line(label, tr):
    cells = []
    for model in ("none", "cfd", "shares"):
        s = sa.summary(priced(tr, model), 21)
        cells.append(f"{s['net']:+7.3f} t{s['t_net']:+5.2f}")
    s = sa.summary(priced(tr, "shares"), 21)
    print(f"{label:<24}{len(tr):>6}   " + "   ".join(cells) + f"   shares H1 {s['H1']:+.3f} H2 {s['H2']:+.3f}")


def rechoice(forms, arms, D, lookback, model):
    out = []
    for f, by_arm in forms.items():
        now, since = D.index[f], D.index[max(f - lookback, 0)]
        best, score = pm.DEFAULT, -np.inf
        for arm in arms:
            past = [forms[g][arm] for g in forms if g < f]
            if not past:
                continue
            p = priced(pd.concat(past), model)
            closed = p[(p["exit"] < now) & (p["exit"] >= since)]
            if len(closed) >= pm.MIN_TRADES and closed["net"].mean() > score:
                best, score = arm, closed["net"].mean()
        out.append(by_arm[best])
    return pd.concat(out, ignore_index=True)


def main(root):
    D, E, SP, sector, _, _ = sa.load(root)
    forms, arms = pm.per_formation(D, E, SP, sector)
    print("% a pair trade; columns: gross | net CFD (Capital's terms) | net owning shares\n")
    print(f"{'arm':<24}{'trades':>6}   {'gross':^13}   {'CFD':^13}   {'shares':^13}")
    for arm in ARMS_SHOWN:
        tr = pd.concat([forms[f][arm] for f in forms], ignore_index=True)
        line(f"{arm[0]} {arm[1]}", tr)
    print("\nre-choosing the arm (on its net under the SAME cost model it is scored on):")
    for lb in (63, 126, 252):
        for model in ("cfd", "shares"):
            tr = rechoice(forms, arms, D, lb, model)
            s = sa.summary(priced(tr, model), 21)
            print(f"  monthly, look back {lb:>3}d, {model:<6}  trades {len(tr):>5}  "
                  f"net {s['net']:+.3f} t {s['t_net']:+.2f}  H1 {s['H1']:+.3f} H2 {s['H2']:+.3f}")
    forms_q, _ = pm.per_formation(D, E, SP, sector, step=63)
    for model in ("cfd", "shares"):
        tr = rechoice(forms_q, arms, D, 126, model)
        s = sa.summary(priced(tr, model), 21)
        print(f"  quarterly, look back 126d, {model:<6} trades {len(tr):>5}  "
              f"net {s['net']:+.3f} t {s['t_net']:+.2f}  H1 {s['H1']:+.3f} H2 {s['H2']:+.3f}")


if __name__ == "__main__":
    main(sys.argv[1])

"""Sector-neutral residual reversal, as pre-registered in CLAUDE.md 2026-12-22.

A SCREEN on the off-box archive. Reads repaired session bars through
DataRepository.load_market. Nothing here is adopted.

    python -m cfdinvest.research.statarb.residual <data_root>
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NY = "America/New_York"
LOOKBACK, MIN_OBS = 60, 50
SIGNAL_DAYS = 5
MIN_SECTOR = 4          # names in a sector, so the leave-one-out basket has >= 3
FIN_RATE = 0.06         # assumed, long leg only
START, END = "2023-01-03", "2026-11-03"


# --------------------------------------------------------------------------- #
def load(data_root: str):
    os.environ["CFD_DATA_ROOT"] = data_root
    from cfdinvest.config import load_config
    from cfdinvest.repository import DataRepository

    cfg = load_config()
    sectors = dict(cfg.universe.sectors or {})
    repo = DataRepository(cfg)
    have = set(repo.available_tickers("capital_1h"))
    names = sorted(t for t in sectors if t in have and not t.endswith("=X"))
    bars = repo.load_market(names, interval="capital_1h", start=START, end=END,
                            columns=["open", "spread_bp"])
    repairs = repo.last_price_repairs
    counts = pd.Series({t: sectors[t] for t in names}).value_counts()
    keep_sectors = set(counts[counts >= MIN_SECTOR].index)
    names = [t for t in names if sectors[t] in keep_sectors]
    sector = {t: sectors[t] for t in names}

    open_ = bars["open"].unstack("ticker")[names]
    spread = bars["spread_bp"].unstack("ticker")[names]
    day = open_.index.tz_convert(NY).normalize().tz_localize(None)
    d_rows, e_rows, sp_rows, days = [], [], [], []
    for d, idx in pd.Series(np.arange(len(open_)), index=day).groupby(level=0):
        pos = idx.to_numpy()
        if len(pos) < 2:
            continue
        d_rows.append(open_.iloc[pos[-2]])
        e_rows.append(open_.iloc[pos[-1]])
        sp_rows.append(spread.iloc[pos[-1]])
        days.append(d)
    D = pd.DataFrame(d_rows, index=days)
    E = pd.DataFrame(e_rows, index=days)
    SP = pd.DataFrame(sp_rows, index=days)

    earn = json.loads((Path(data_root) / "earnings" / "dates.json").read_text())["dates"]
    earnings = {t: pd.to_datetime(earn.get(t, [])) for t in names}
    return D, E, SP, sector, earnings, repairs


def loo_sector_mean(R: pd.DataFrame, sector: dict) -> pd.DataFrame:
    """Each name's sector mean excluding itself; NaN when < 3 others."""
    out = pd.DataFrame(np.nan, index=R.index, columns=R.columns)
    for s in set(sector.values()):
        cols = [t for t in R.columns if sector[t] == s]
        block = R[cols]
        total, count = block.sum(axis=1, min_count=1), block.notna().sum(axis=1)
        for t in cols:
            own = block[t]
            n = count - own.notna().astype(int)
            loo = (total - own.fillna(0.0)) / n
            out[t] = loo.where(n >= 3)
    return out


def signals(D: pd.DataFrame, sector: dict, hedge: str = "sector"):
    """Residuals on D-to-D returns; beta and sd from the 60 sessions before."""
    r = D.pct_change(fill_method=None)
    if hedge == "sector":
        m = loo_sector_mean(r, sector)
    else:  # market, leave-one-out over all names
        total, count = r.sum(axis=1, min_count=1), r.notna().sum(axis=1)
        m = pd.DataFrame({t: (total - r[t].fillna(0)) / (count - r[t].notna())
                          for t in r.columns})
    rp, mp = r.shift(1), m.shift(1)   # window ends at t-1
    roll = dict(window=LOOKBACK, min_periods=MIN_OBS)
    both = rp.notna() & mp.notna()
    rp, mp = rp.where(both), mp.where(both)
    mean_r, mean_m = rp.rolling(**roll).mean(), mp.rolling(**roll).mean()
    cov = (rp * mp).rolling(**roll).mean() - mean_r * mean_m
    var_m = (mp * mp).rolling(**roll).mean() - mean_m ** 2
    var_r = (rp * rp).rolling(**roll).mean() - mean_r ** 2
    beta = cov / var_m
    sd = np.sqrt((var_r - cov ** 2 / var_m).clip(lower=0))
    e = r - beta * m
    S = e.rolling(SIGNAL_DAYS, min_periods=SIGNAL_DAYS).sum() / (sd * np.sqrt(SIGNAL_DAYS))
    return S, beta


def trades(S, beta, E, SP, sector, earnings, *, threshold=2.0, hold=5, hedge="sector"):
    days = E.index
    n = len(days)
    names = list(E.columns)
    groups = ({s: [t for t in names if sector[t] == s] for s in set(sector.values())}
              if hedge == "sector" else {"all": names})
    group_of = {t: (sector[t] if hedge == "sector" else "all") for t in names}
    rows = []
    Sv, Bv, Ev, SPv = S.to_numpy(), beta.to_numpy(), E.to_numpy(), SP.to_numpy()
    col = {t: j for j, t in enumerate(names)}
    for i in range(SIGNAL_DAYS + 1, n - hold):
        hits = np.where(np.abs(Sv[i]) >= threshold)[0]
        for j in hits:
            t = names[j]
            b, e0, e1 = Bv[i, j], Ev[i, j], Ev[i + hold, j]
            if not np.isfinite(b) or not (np.isfinite(e0) and np.isfinite(e1)):
                continue
            lo, hi = days[i - SIGNAL_DAYS - 1], days[i + hold]
            ed = earnings.get(t)
            if ed is not None and len(ed) and ((ed >= lo) & (ed <= hi)).any():
                continue
            others = [col[o] for o in groups[group_of[t]] if o != t]
            a, z = Ev[i, others], Ev[i + hold, others]
            ok = np.isfinite(a) & np.isfinite(z)
            if ok.sum() < 3:
                continue
            basket = np.mean(z[ok] / a[ok] - 1)
            name_ret = e1 / e0 - 1
            side = -np.sign(Sv[i, j])
            gross = side * (name_ret - b * basket)
            sp_name = (SPv[i, j] + SPv[i + hold, j]) / 2
            sp_bask = (np.nanmean(SPv[i, others]) + np.nanmean(SPv[i + hold, others])) / 2
            spread_cost = (sp_name + abs(b) * sp_bask) / 1e4
            hedge_pos = -side * b
            long_notional = (1.0 if side > 0 else 0.0) + (abs(b) if hedge_pos > 0 else 0.0)
            nights = (days[i + hold] - days[i]).days
            fin = long_notional * FIN_RATE * nights / 365
            rows.append((days[i], t, side, b, gross, spread_cost, fin))
    out = pd.DataFrame(rows, columns=["day", "ticker", "side", "beta", "gross", "spread", "fin"])
    out["net"] = out["gross"] - out["spread"] - out["fin"]
    out["net_spread_only"] = out["gross"] - out["spread"]
    return out


def nw_t(x: pd.Series, lag: int) -> float:
    x = x.dropna().to_numpy(float)
    n = len(x)
    if n < 10:
        return float("nan")
    u = x - x.mean()
    v = u @ u / n
    for k in range(1, lag + 1):
        v += 2 * (1 - k / (lag + 1)) * (u[k:] @ u[:-k]) / n
    return x.mean() / np.sqrt(v / n)


def summary(tr: pd.DataFrame, hold: int) -> dict:
    lag = max(hold - 1, 0)
    by = tr.groupby("day")
    daily = by[["gross", "spread", "fin", "net", "net_spread_only"]].mean()
    half = daily.index[len(daily) // 2]
    h1, h2 = daily[daily.index < half], daily[daily.index >= half]
    return dict(
        trades=len(tr), days=len(daily),
        gross=daily["gross"].mean() * 100, t_gross=nw_t(daily["gross"], lag),
        spread=daily["spread"].mean() * 100, fin=daily["fin"].mean() * 100,
        net=daily["net"].mean() * 100, t_net=nw_t(daily["net"], lag),
        net_sp=daily["net_spread_only"].mean() * 100,
        H1=h1["net"].mean() * 100, H2=h2["net"].mean() * 100,
        g_H1=h1["gross"].mean() * 100, g_H2=h2["gross"].mean() * 100,
        hit=(tr["gross"] > 0).mean() * 100,
    )


def fmt(label, s):
    return (f"{label:<26}{s['trades']:>7}{s['days']:>6}  gross {s['gross']:+.3f} t {s['t_gross']:+.2f}"
            f"  spread {s['spread']:.3f} fin {s['fin']:.3f}  net {s['net']:+.3f} t {s['t_net']:+.2f}"
            f"  H1 {s['H1']:+.3f} H2 {s['H2']:+.3f}  (gross H1 {s['g_H1']:+.3f} H2 {s['g_H2']:+.3f})"
            f"  hit {s['hit']:.1f}%")


def main(data_root: str):
    D, E, SP, sector, earnings, repairs = load(data_root)
    print(f"sessions {len(D)}  {D.index[0].date()} to {D.index[-1].date()}  names {D.shape[1]}"
          f"  sectors {sorted(set(sector.values()))}")
    print(f"price repairs applied: {len(repairs)}")
    S, beta = signals(D, sector)
    flat = S.stack().dropna()
    print(f"S: n {len(flat)} mean {flat.mean():+.3f} sd {flat.std():.3f}"
          f"  |S|>=2 {(flat.abs() >= 2).mean() * 100:.1f}%   beta median {beta.stack().median():.2f}")
    print(f"median in-session spread at the last bar {np.nanmedian(SP.to_numpy()):.2f}bp\n")
    print("(% per trade, per entry-day means; t Newey-West)")
    prim = trades(S, beta, E, SP, sector, earnings)
    s = summary(prim, 5)
    print(fmt("PRIMARY |S|>=2 hold 5", s))
    print(f"  net spread-only {s['net_sp']:+.3f}\n\nsecondary, deciding nothing:")
    for hold in (1, 2, 10):
        print(fmt(f"hold {hold}", summary(trades(S, beta, E, SP, sector, earnings, hold=hold), hold)))
    for thr in (1.5, 2.5):
        print(fmt(f"threshold {thr}", summary(trades(S, beta, E, SP, sector, earnings, threshold=thr), 5)))
    Sm, bm = signals(D, sector, hedge="market")
    print(fmt("market hedge", summary(trades(Sm, bm, E, SP, sector, earnings, hedge="market"), 5)))
    for side, lab in ((1, "long the name"), (-1, "short the name")):
        print(fmt(lab, summary(prim[prim["side"] == side], 5)))
    prim["year"] = pd.DatetimeIndex(prim["day"]).year
    print("\nprimary by year:")
    for y, g in prim.groupby("year"):
        d = g.groupby("day")[["gross", "net"]].mean()
        print(f"  {y}  trades {len(g):>5}  gross {d['gross'].mean()*100:+.3f}  net {d['net'].mean()*100:+.3f}")
    prim.to_csv("statarb_primary_trades.csv", index=False)  # current directory


if __name__ == "__main__":
    main(sys.argv[1])

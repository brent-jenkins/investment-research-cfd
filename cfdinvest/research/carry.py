"""G10 currency carry, priced at Capital's overnight fee. A SCREEN.

Pre-registered in CLAUDE.md, 2026-12-23 ("G10 CURRENCY CARRY AT CAPITAL'S
FINANCING"). Each month's last close: rank the eight currencies by the
PREVIOUS month's OECD 3-month rate, go long the three highest-yielders
against the three lowest as three crosses of 1/3 notional each, and hold to
the next month's last close. Return is spot plus the rate differential;
cost is Capital's daily fee of 0.01096% (about 4.0%/yr) on each cross plus
3bp a round trip on a cross that changes.

Nothing here touches the engine and nothing is adoptable from it. Run from
the repo root:

    python -m cfdinvest.research.carry <data_root> [rates_dir]

``rates_dir`` defaults to ``carry_rates/`` beside this file: FRED's public
CSVs of ``IR3TIB01{XX}M156N``, saved as ``US.csv``, ``EZ.csv`` and so on,
downloaded on 2026-12-23 from
``https://fred.stlouisfed.org/graph/fredgraph.csv?id=IR3TIB01USM156N``
(change the code for each country). They are committed because FRED
revises history, so a fresh download need not reproduce the recorded
result to the decimal.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

CURRENCIES = ["USD", "EUR", "GBP", "JPY", "AUD", "NZD", "CAD", "CHF"]
RATE_FILE = {"USD": "US", "EUR": "EZ", "GBP": "GB", "JPY": "JP",
             "AUD": "AU", "NZD": "NZ", "CAD": "CA", "CHF": "CH"}
# Each currency's USD value from the pair the archive holds, and whether the
# quote must be inverted (USDxxx quotes the dollar in xxx).
PAIR = {"EUR": ("EURUSD=X", False), "GBP": ("GBPUSD=X", False),
        "AUD": ("AUDUSD=X", False), "NZD": ("NZDUSD=X", False),
        "JPY": ("USDJPY=X", True), "CAD": ("USDCAD=X", True),
        "CHF": ("USDCHF=X", True)}

DAILY_FEE = 0.0001096        # Capital's published daily fee, per cross
IG_ANNUAL_FEE = 0.005        # IG's published FX admin fee, secondary
SPREAD_RT = 0.0003           # a cross's round trip, charged when it changes
START = "2006-06-30"         # AUDUSD begins 2006-05-16
END = "2026-10-31"


def usd_values(root: Path) -> pd.DataFrame:
    """Month-end USD value of one unit of each currency."""
    cols = {"USD": None}
    for cur, (ticker, invert) in PAIR.items():
        frame = pd.read_parquet(root / "raw" / "market" / "1d" / f"{ticker}.parquet")
        close = frame["close"].astype(float)
        close.index = pd.DatetimeIndex(close.index).tz_localize(None).normalize()
        close = close[close > 0]
        cols[cur] = 1.0 / close if invert else close
    values = pd.DataFrame({k: v for k, v in cols.items() if v is not None})
    monthly = values.resample("ME").last()
    # Month-end stamped on the last day a price exists, for day counts.
    last_day = values.index.to_series().resample("ME").last()
    monthly["USD"] = 1.0
    monthly.index = pd.DatetimeIndex(last_day.values)
    return monthly[CURRENCIES]


def monthly_rates(rates_dir: Path) -> pd.DataFrame:
    """Percent a year, indexed by the month's start, carried forward."""
    out = {}
    for cur, code in RATE_FILE.items():
        frame = pd.read_csv(rates_dir / f"{code}.csv")
        series = pd.to_numeric(frame.iloc[:, 1], errors="coerce")
        series.index = pd.to_datetime(frame.iloc[:, 0])
        out[cur] = series
    rates = pd.DataFrame(out).sort_index()
    idx = pd.date_range(rates.index.min(), "2026-12-01", freq="MS")
    return rates.reindex(idx).ffill()


def crosses(ranking: list[str], n: int) -> list[tuple[str, str]]:
    """The i-th highest against the i-th lowest, for i < n."""
    return [(ranking[i], ranking[-1 - i]) for i in range(n)]


def run(values: pd.DataFrame, rates: pd.DataFrame, *, lag: int = 1,
        n_cross: int = 3, annual_fee: float | None = None,
        rank_by: str = "rate", seed: int | None = None) -> pd.DataFrame:
    """One row per holding month: spot, carry, fee, spread, gross, net."""
    dates = values.index[(values.index >= START) & (values.index <= END)]
    rng = np.random.default_rng(seed)
    rows, previous = [], set()
    for t0, t1 in zip(dates[:-1], dates[1:]):
        month = pd.Timestamp(t0.year, t0.month, 1)
        rate_row = rates.loc[month - pd.DateOffset(months=lag)]
        if rank_by == "rate":
            key = rate_row
        elif rank_by == "hindsight":
            # The mutation: rank on the month about to be realised.
            key = values.loc[t1] / values.loc[t0]
        elif rank_by == "shuffled":
            key = pd.Series(rng.permutation(rate_row.values), index=rate_row.index)
        else:
            raise ValueError(rank_by)
        ranking = list(key.sort_values(ascending=False, kind="stable").index)
        held = crosses(ranking, n_cross)
        days = (t1 - t0).days
        spot = carry = 0.0
        for hi, lo in held:
            spot += (values.at[t1, hi] / values.at[t1, lo]) / (values.at[t0, hi] / values.at[t0, lo]) - 1
            carry += (rate_row[hi] - rate_row[lo]) / 100.0 * days / 365.0
        spot /= n_cross
        carry /= n_cross
        fee = (annual_fee * days / 365.0) if annual_fee is not None else DAILY_FEE * days
        changed = sum(1 for c in held if c not in previous)
        spread = SPREAD_RT * changed / n_cross
        previous = set(held)
        rows.append({"month": t1, "spot": spot, "carry": carry, "fee": fee,
                     "spread": spread, "gross": spot + carry,
                     "net": spot + carry - fee - spread})
    return pd.DataFrame(rows).set_index("month")


def tstat(x: pd.Series) -> float:
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def summary(label: str, frame: pd.DataFrame) -> None:
    half = len(frame) // 2
    h1, h2 = frame.iloc[:half], frame.iloc[half:]
    ann = (1 + frame["net"]).prod() ** (12 / len(frame)) - 1
    print(f"{label:<26} n {len(frame):3d}  gross {frame.gross.mean()*100:+.3f} t {tstat(frame.gross):+.2f}"
          f"  net {frame.net.mean()*100:+.3f} t {tstat(frame.net):+.2f}"
          f"  H1 {h1.net.mean()*100:+.3f} H2 {h2.net.mean()*100:+.3f}"
          f"  gross H1 {h1.gross.mean()*100:+.3f} H2 {h2.gross.mean()*100:+.3f}  net/yr {ann*100:+.1f}%")


def main(root: Path, rates_dir: Path) -> None:
    values = usd_values(root)
    rates = monthly_rates(rates_dir)
    primary = run(values, rates)
    print("(% a month; t across months)")
    summary("PRIMARY, Capital fee", primary)
    print(f"  components: spot {primary.spot.mean()*100:+.3f} t {tstat(primary.spot):+.2f}"
          f"  carry {primary.carry.mean()*100:+.3f}  fee {primary.fee.mean()*100:.3f}"
          f"  spread {primary.spread.mean()*100:.4f}")
    summary("fee at 0.5%/yr (IG)", run(values, rates, annual_fee=IG_ANNUAL_FEE))
    summary("one cross, top vs bottom", run(values, rates, n_cross=1))
    summary("ranks lagged two months", run(values, rates, lag=2))
    summary("MUTATION hindsight", run(values, rates, rank_by="hindsight"))
    shuffled = [run(values, rates, rank_by="shuffled", seed=s).gross.mean() for s in range(200)]
    print(f"MUTATION shuffled ranks    mean gross over 200 draws {np.mean(shuffled)*100:+.3f}"
          f"  (sd of draws {np.std(shuffled)*100:.3f})")
    by_year = primary.groupby(primary.index.year).apply(
        lambda f: pd.Series({"gross": (1 + f.gross).prod() - 1, "net": (1 + f.net).prod() - 1,
                             "carry": f.carry.sum()}))
    print("by year, compounded (%):")
    print((by_year * 100).round(1).to_string())
    last = primary.index[-1]
    month = pd.Timestamp(last.year, last.month, 1) - pd.DateOffset(months=1)
    print("latest ranking:", rates.loc[month].sort_values(ascending=False).round(2).to_dict())


if __name__ == "__main__":
    rates_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "carry_rates"
    main(Path(sys.argv[1]), rates_dir)

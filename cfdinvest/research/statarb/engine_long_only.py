"""Test A: the CFD engine with shorting blocked. Pre-registered 2026-12-22.

    python -m cfdinvest.research.statarb.engine_long_only <data_root> <out_dir>
"""
from __future__ import annotations

import dataclasses
import logging
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

START, END = "2023-07-03", "2026-10-30"


def book(repo, settings, side):
    from cfdinvest.backtest.runner import run_pipeline
    from cfdinvest.research import day_filter, replay

    segments = replay.history_segments(repo, settings, START, END)
    parts = []
    for i, (universe, days) in enumerate(segments):
        cfg = replay.segment_config(settings, universe, days)
        if side == "LONG":
            cfg = dataclasses.replace(cfg, signal=dataclasses.replace(cfg.signal, allow_short=False))
        result = run_pipeline(repo, cfg)
        ex = result.execution
        parts.append(day_filter.day_rows(ex.pnl, ex.equity_curve, days))
        if i % 25 == 0:
            print(f"  {side} segment {i + 1} of {len(segments)}", flush=True)
    out = pd.concat(parts).sort_index()
    return out[~out.index.duplicated(keep="first")]


def t(x):
    x = pd.Series(x).dropna()
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))


def main(root, out_dir):
    os.environ["CFD_DATA_ROOT"] = root
    logging.basicConfig(level=logging.WARNING)
    from cfdinvest.config import load_config
    from cfdinvest.repository import DataRepository

    settings = load_config()
    repo = DataRepository(settings)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    books = {}
    for side in ("BOTH", "LONG"):
        path = out / f"engine_{side}.parquet"
        if path.exists():
            books[side] = pd.read_parquet(path)
        else:
            books[side] = book(repo, settings, side)
            books[side].to_parquet(path)
    print(f"\nsessions {len(books['BOTH'])}; % of equity a day")
    for side, b in books.items():
        half = b.index[len(b) // 2]
        h1, h2 = b[b.index < half], b[b.index >= half]
        print(f"{side:<6} net {b.net.mean()*100:+.3f} t {t(b.net):+.2f}  gross {b.gross.mean()*100:+.3f}"
              f" t {t(b.gross):+.2f}  cost {b.cost.mean()*100:+.3f}  fin {b.financing.mean()*100:+.3f}"
              f"  H1 {h1.net.mean()*100:+.3f} H2 {h2.net.mean()*100:+.3f}"
              f"  CAGR {((1 + b.net).prod() ** (252 / len(b)) - 1)*100:+.1f}%")
    d = (books["LONG"].net - books["BOTH"].net).dropna()
    half = d.index[len(d) // 2]
    print(f"\nLONG - BOTH, paired by day: {d.mean()*100:+.3f} t {t(d):+.2f}"
          f"  H1 {d[d.index < half].mean()*100:+.3f} H2 {d[d.index >= half].mean()*100:+.3f}")
    for side, b in books.items():
        y = b.net.groupby(b.index.year).apply(lambda s: ((1 + s).prod() - 1) * 100)
        print(f"  {side:<6} by year " + "  ".join(f"{k} {v:+.1f}%" for k, v in y.items()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

"""Mutation checks for the residual reversal scorer: a null must not come from an inert one.

    python -m cfdinvest.research.statarb.residual_mutation <data_root>
"""
import sys

import numpy as np

from cfdinvest.research.statarb import residual as sa


def main(root: str):
    D, E, SP, sector, earnings, _ = sa.load(root)
    S, beta = sa.signals(D, sector)
    # M1: the signal sees the hold -- the 5 sessions AFTER the deal, negated so
    # "reversal" means "bet on what actually happens". Must read strongly positive.
    r = E.pct_change(fill_method=None)
    m = sa.loo_sector_mean(r, sector)
    fut = (r - beta * m).rolling(5).sum().shift(-5)
    Sf = -fut / fut.stack().std() * 2.5
    s = sa.summary(sa.trades(Sf, beta, E, SP, sector, earnings), 5)
    print(sa.fmt("M1 future-signed", s))
    # M2: the signal's sign shuffled across names each day. Must read ~0 gross.
    rng = np.random.default_rng(1)
    Ss = S.copy()
    Ss[:] = np.where(rng.random(S.shape) < 0.5, 1, -1) * S.abs().to_numpy()
    print(sa.fmt("M2 shuffled sign", sa.summary(sa.trades(Ss, beta, E, SP, sector, earnings), 5)))


if __name__ == "__main__":
    main(sys.argv[1])

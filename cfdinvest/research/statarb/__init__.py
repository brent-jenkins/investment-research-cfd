"""Statistical arbitrage and pairs screens, 2026-12-22. All closed as nulls.

Run after the project closed, on the off-box archive, each pre-registered in
CLAUDE.md before it was run and recorded there afterwards. They are SCREENS:
prices are read through ``DataRepository.load_market`` (so splits and
spin-offs are repaired) but positions, fills and costs are computed here,
not by the engine -- which is what "one engine" forbids for anything that
would be adopted. Nothing here was, and a pass would have bought an engine
build, not a trade.

    residual           sector-neutral residual reversal, hourly, 2023-2026
    residual_mutation  its future-signed and shuffled-sign mutations
    pairs              distance-method pairs (Gatev, Goetzmann, Rouwenhorst)
    pairs_sweep        pair count x ranking (DIST, CORR, DIST+)
    pairs_monthly      re-choosing the arm at every formation
    pairs_costs        the arms repriced: Capital CFD, owning shares, gross
    pairs_daily        correlation pairs on the 2005-2026 daily store
    pairs_long_only    the laggard bought alone, at Trading 212's costs
    engine_long_only   the account-faithful engine with allow_short off --
                       the one script here that DOES go through the engine

Each takes the data root of an extracted archive and must be run from the
repository root, because ``load_config`` reads ``config/`` relative to the
working directory. Each sets CFD_DATA_ROOT itself.
"""

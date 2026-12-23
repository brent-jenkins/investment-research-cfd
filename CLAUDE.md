# cfdinvest

A multi-asset CFD backtesting engine, an automated dealer on a Capital.com
**demo** account, and a manual-trading assistant. It models strategies,
measures risk, deals, and tells you what it did.

The **demo account is the forward record**. The shadow book that used to
fill that role was removed on 2026-08-30 -- it ran a different rule set from
the engine, so every forward figure it produced described a strategy nobody
chose. This sentence described it for twelve days after it was deleted,
which is worth noticing: the opening line of the most-read file in the
project was advertising a component that did not exist.

It placed its first order on 2026-08-27. Everything below about gates,
naming and demo-before-live stopped being ceremony on that date.

---

## Hard constraints

These are standing instructions from the project owner, not preferences.

- **Trading 212 is never automated.** No T212 endpoints, public or private,
  and no automation of its interface. Trading 212 has no CFD API, so any
  automation would mean driving the web UI, which breaches their terms.

  **This was never a rule, and listing it here as one was a mistake**
  (owner, 2026-08-28). It records a *limitation of what T212 makes
  available*, not a choice about how this project should work. Automation
  was wanted; it simply could not be had, and the manual-trading assistant
  exists because hand-placing trades from its notifications was the only
  route left. Reading it as a principle is what made the rest of the
  project T212-shaped — a venue's missing API became the architecture.

  It still holds, because the API still does not exist. It constrains T212
  and nothing else, and it is not a reason to keep any other component
  named, built or focused around that broker.
- **Execution is opt-in, explicit, and off by default.** A broker client may
  exist; it may not place an order because a config file drifted. Anything
  that can trade says so in its name, is gated on an explicit setting, and
  refuses to act against a live account without one. This constraint stops
  being decorative from 2026-08-27, when the daemon was permitted to place
  orders: it is now the only thing between a configuration mistake and a
  funded account.
- **Automated dealing is permitted on a demo account, and nowhere else
  without a second deliberate act.** Owner's decision, 2026-08-27. The
  Capital.com demo account is the venue; the daemon may open and close
  positions on it unattended. Live requires its own environment variable, in
  different words from the first, so the mistake has to be made twice.
- **The paper book is gone, and the demo account is the forward record.**
  Owner's decision, 2026-08-30. Removed in full: `advisor/papertrade.py`,
  `advisor/papertrade_run.py`, the `paper-book` job, the arms, the store and
  every page that read it.

  It was kept for two stated reasons and neither survived. The book ran
  **eight** arms — four on the confidence bar and four varying one other
  setting each (`ts14`, `ts60`, `cool0`, `blk0`). The four confidence arms
  were to answer whether raising the bar helps — a question the
  engine now sweeps in three minutes, and the raised ones sat at 0.50/0.60/0.70,
  all inside the range measured the same day as destructive (0.45 returns
  82.8%, 0.55 returns 36.1%). And the `c35` arm was meant to hold the same
  intended positions as the demo account, so the gap between them would
  measure how wrong the simulation's fills were. It did not hold the same
  positions: the book applied the time stop, cooldown, blackout and
  confidence gate and none of the breakout gate, size hysteresis, decayed
  trim, leverage cap or concentration cap. Measured through the engine, its
  rule set returns 163.7% at −52.8% against the engine's 130.5% at −40.3%.
  So the gap measured code divergence and fill error inseparably, and could
  be read as neither.

  Worse, `trade-capital` mirrored the book, so the **demo account traded
  those rules too**. Every forward figure it produced described a strategy
  nobody chose.

  What replaces it is better evidence, not a substitute: real fills, real
  spreads, real financing, confirmed by a counterparty with no stake in the
  answer. `persist/intent.py` is the single owner of what should be held —
  it reads the engine's own persisted run and expresses positions as units,
  so every gate and cap is already inside them and no caller re-states a
  rule by name. A rule a caller knows by name is a rule that can drift.

  One capability was genuinely lost: the account trades one configuration,
  so forward A/B comparison is gone. That is accepted — the backtest does it
  faster and, since the cost model was corrected, trustworthily.
- **Position size on a real account comes from the balance, not from a
  constant.** The fixed £1,000 stake belonged to the paper book, where it
  was the point: the only thing varying between trades should be whether the
  call was right. That book is gone. An account has a balance, a margin requirement and a limit
  on how much of it may be committed, and a book that ignores those is
  unbounded rather than realistic. The dealing path reads the balance from
  the broker and sizes within the risk limits; it refuses rather than
  truncating when there is no headroom.
- **No credentials in code, in logs, or in the repository.** Secrets are read
  from the environment or `/etc/cfdinvest/env`. The dashboard redacts. This
  matters more now than it did: a broker API key and password are not a
  FRED key, and a leak is a funded account rather than a rate limit.
- **Demo before live.** A broker integration is developed and measured
  against the demo environment. Pointing it at a live account is a separate,
  deliberate act.
- **Read-only except for the layer's own writes.** Each layer names exactly
  what it may write in its README.
- **No config mutation.**
- **A price series is not stopped by accident; an experiment ends on its
  date.** Owner's instruction, 2026-08-30, narrowed by the owner on
  2026-09-28: "we can change a rule if it doesn't make sense... treat it as
  an experiment -- we tried it, it didn't pan out, let's stop it, clear up
  the data we don't need and move on."

  *Price series* -- the bars the engine and the lake are built from -- are
  what the rule was for. The intraday fetch takes the configured candidates
  *union everything already on disk*, so removing a name from
  `universe.candidates` cannot silently stop its collection. A hole cannot
  be backfilled once the vendor's retention window passes. The one
  exception is a series that has genuinely ended -- delisted, suspended, or
  the vendor stopping -- recorded deliberately in `metadata/delisted.json`,
  because a holiday, an outage and a delisting all look like "no new bars
  today" from here.

  *Experimental series* -- collected to answer one question -- are not
  kept for ever because they were once started. Each carries, written
  down when it starts: the question, the pre-registered test, a decision
  date, and what happens on each branch. On a null it is **stopped, its
  code removed and its data deleted**, as the news branch was on
  2026-08-31. A futility look may stop one early; nothing may be ADOPTED
  before the decision date. What still holds is the reason the old rule
  existed: stopping is a decision somebody takes, never a side effect -- a
  job that silently stops (the minute ingest, 2026-09-27) is a fault
  whichever kind of series it is.

  | experiment | started | futility look | decision |
  | --- | --- | --- | --- |
  | headlines, `record-headlines` | 2026-09-27 | ~~2026-12-28~~ | **stopped 2026-11-04**, futility |
  | client sentiment, `record-client-sentiment` | 2026-09-28 | ~~2026-12-28~~ | **stopped 2026-11-04**, project closed |
  | headline events, `label-headlines` | 2026-09-30 | ~~2026-12-28~~ | **stopped 2026-11-04**, futility |

  All three are stopped and their data deleted; see "THE PROJECT IS CLOSED"
  under Current state. The code that collected them is still in the tree,
  unrun -- see that entry for why it was not removed.

  **Minute bars (`capital_1m`) are a price series, not an experiment**, on
  the owner's decision, 2026-09-28: kept in case they become useful,
  because Capital serves only 180 days and a lost day is gone. **No
  reminder is built for the dates below**, also the owner's decision --
  whoever next reads this file after 2026-12-28 owes the futility look.

  The futility look reads only the pre-registered test's signed mean on the
  loudest fifth, gross of cost: at or below zero, the experiment stops
  there. Above zero it runs to the decision date, where the recorded
  branches decide. Deliberately lopsided -- three months can end an
  experiment and cannot start a strategy.
- **One engine, and it is the production one.** Owner's instruction,
  2026-08-30. Backtesting, research, sweeps, the paper book and anything
  else that decides what a position should be goes through
  `execution.run_backtest` and expresses its rules as `ExecutionConfig`
  settings the engine reads. A second implementation of a rule is not
  allowed to exist, however convenient — not in a scratch harness, not in
  the shadow book, not in a notebook.

  This is stronger than the older "measure through the engine before
  shipping", and it replaces it as the binding form. That rule permitted
  screening an idea on an overlay so long as it was re-measured before
  adoption, and the permission is what did the damage: three findings in
  one weekend were measured one way and implemented the other, each
  reproducing to the decimal, because a correctly-implemented wrong
  measurement looks exactly like a right one.

  **It reached the dealing path, and that is the serious part.**
  `advisor.papertrade_run` re-implements the time stop, the re-entry
  cooldown, the earnings blackout and the confidence gate — and, more to the
  point, implements *none* of the breakout gate, the size hysteresis, the
  decayed trim, the leverage cap or the concentration cap. Then
  `_command_trade_capital` takes the account's intended positions **from
  that book** rather than from the engine, on the reasoning that the book
  had already applied the rules. It had applied a different set.

  So the demo account has not been trading the strategy any backtest
  describes. Measured through the engine on 2026-08-30, the book's rule set
  returns 163.7% at −52.8% where the engine's returns 130.5% at −40.3%: more
  levered, less risk-controlled, worse risk-adjusted. Every forward figure
  taken from that account measures a strategy nobody chose.

  This is the third form the same root cause took in one weekend — a
  measurement that never became behaviour, a gate silently overwritten by
  another gate, and now a second rule set placing real orders. The first two
  cost wrong numbers. This one placed trades.

  Also open: any research script that computes a position, a fill or a cost
  itself rather than reading one back from a run.

  The paper book is the sharper case because it is the *forward record*.
  Its value is being evidence nobody could edit after the outcome; if it
  runs different code from the engine, a disagreement between book and
  backtest measures code divergence and simulation error mixed together,
  and neither can be recovered from the other. Sharing decision logic does
  not breach "the book neither imports nor knows about" dealing — that
  constraint is about placing orders, and the engine places none.

Several packages enforce their own isolation structurally — `tests/` parses
their imports and fails the build on `requests`, `urllib`, `selenium`, the
backtest engine, or the scheduler's runner. Those restrictions are
package-scoped and still stand: the analysis, bias, insights and refinement
layers have no business talking to a network whatever the broker situation
is. Keep them passing rather than adjusting them.

**What changed, and when.** Until 2026-08-26 this section forbade broker API
calls and trade execution outright. That constraint existed because Trading
212 cannot be automated, not because automation was unwanted — so it was
contingent, and it lapsed when an IG demo CFD account was opened. It is
replaced rather than deleted, because most of what it protected is
unchanged and the rest matters more once real credentials exist.

On 2026-08-27 the owner permitted **automated dealing on the Capital.com
demo account**. That is a larger step than the last one and it is worth
being plain about what it does and does not change.

It does not make the project a trading system. It makes the demo account the
place the forward test runs, because a broker's own fills are a better
record than our simulation of them — they are confirmed by somebody with no
stake in the answer. The IG episode is the argument: every cost figure this
project held was an estimate until an actual number turned up, and two of
them were wrong by more than a factor of two.

What it does change is that a mistake now has consequences. Every constraint
above that reads as ceremony — the gates, the naming, demo-before-live,
credentials out of the repository — is load-bearing from today. The
protection is no longer that the code cannot trade; it is that the code will
only trade where it has been told to, twice, in different words.

The first use is read-only, and on 2026-08-27 it did what it was for: all
twenty spreads were measured on a Capital.com demo account without placing
an order, because that broker returns bid and offer where IG would not.

**Two figures previously stated here were wrong**, and the measurement is
what exposed them. The estimated spread was described as a per-class
constant of 4bp round trip. `spread_bps` is unset and no asset-class map is
supplied, so the lookup falls through to `default_spread_bps = 5.0` and the
`equity: 2.0` entry in `DEFAULT_SPREAD_BPS` never applies to anything. And
it is 46.6% of modelled cost, not 79%: measured over the whole backtest,
spread 46.6%, slippage 37.3%, financing 12.2%, FX 3.8%.

**A third figure was wrong, and it was the correction above.** This section
said the fall-through charges 10bp round trip, reasoning that 5.0 is a
*half* spread. It charges **5.0bp round trip** — 2.5bp crossed per
transaction. `resolve_spreads` and `DEFAULT_SPREAD_BPS` both document their
values as half-spreads, and `effective_fill_price` then halves them again;
the naming and the arithmetic disagree and the arithmetic is what runs.
Verified two ways on 2026-08-28, through the fill price and through the cost
accounting. Anything comparing a quoted spread against "what the model
charges" must use 5.0bp.

That inverts the conclusion below. Measured against Capital's own quotes on
253,283 hourly bars, the model **undercharges** spread on nineteen of twenty
instruments at the opening hour — the hour the strategy actually deals —
1.85x at the median and 5.8x for INTC. The core-session median is 7.14bp
against 5.0bp charged, ranging from 3.49bp (MSFT) to 28.73bp (INTC).

The older reading, kept because it was measured and is still true of what it
measured: on a single day's live snapshot the median was 5.3bp round trip,
ranging from 2.8bp (META, COST) to 28.6bp (NKE). Compared against the 10bp
that was believed to be charged, the model looked to be overstating
the largest line rather than understating it. Every price checked against
the vendor to within 0.04%, which is what says the instruments resolved
correctly rather than to lookalike listings.

### Before every commit

`.env` holds secrets when it exists and is git-ignored; `.env.example` is
the committed template and holds placeholders only. Verify all three:

```bash
git check-ignore -v .env                          # must be ignored
git diff --cached --name-only | grep -x '\.env'   # must find nothing
if [ -f .env ]; then
  KEY=$(grep -oE '[A-Za-z0-9]{32,}' .env | head -1)
  [ -n "$KEY" ] && git grep -I --cached -l -F -- "$KEY"   # must find nothing
fi
```

The guard matters. With no `.env` the key is empty, and searching for an
empty string matches every file in the index -- which reads as a leak in
every file rather than as nothing to check. It did exactly that on
2026-11-04, after the local `.env` had been removed.

The owner's Trading 212 basic-auth password has also been shared in
conversation. It is not in the repository and must not enter it — the Caddy
config reads a bcrypt hash from the environment, and
`tests/test_deployment.py` fails the build if anything password-shaped appears
under `deployment/`.

---

## Commands

```bash
pytest                      # 3,923 tests, offline; 85% covered as last measured, 2026-09-11
pytest -m live              # hits the real FRED API; excluded by default
pytest tests/test_risk.py -q

python -m streamlit run cfdinvest/ui/app.py --server.address 127.0.0.1
cfdinvest-helper "long SPX500 0.68 entry=4434.8 stop=4390" --balance 2000
cfdinvest-confirm open SPX500 --price 4434.8 --quantity 0.684
cfdinvest-schedule run-once | monitor | risk-snapshot
```

`--server.address 127.0.0.1` is load-bearing in deployment: without it
Streamlit binds every interface and answers past Caddy's basic auth.

---

## The principles every layer follows

These recur because they were each learned from a bug. They are the house
style, and a new layer that departs from one should say why.

**Absence is named, never inferred.** A figure that could not be computed is
reported absent — never defaulted, never zero. "Not measured" and "measured
and fine" are different statements, and only one is reassuring. This is why
`unchecked` exists alongside `pass`, why `BiasProfile` severities stay `None`,
and why an empty rules table reports *unverified* rather than compliant.

**Anything uncomputable caps a verdict.** In the live helper, an unknown
exchange rate or leverage caps the answer at `BORDERLINE`. It never reaches
`SAFE` on incomplete information.

**One owner per threshold.** A limit lives in exactly one config object and
is read from there. `ui/health.py` takes its numbers from
`monitoring.MonitoringThresholds`; the refinement layer reads
`LiveHelperConfig`; several tests parse modules and fail the build on a
redeclared limit. Two copies drift, and the day they drift the banner says
fine while the email says critical.

**Observations are append-only; configuration is rewritten.** Snapshots,
confirmations, journal entries and assessments are appended and never edited —
they describe moments that do not come back. The account registry is the one
exception, because it says what exists *now*.

**Accounting identities are asserted, not assumed.** The P&L components sum to
the total; equity equals initial plus cumulative. Tests check this.

**Every number carries its sample.** Below a floor, no claim is made — the
figures stay available and the *assertion* is withheld. The floor is higher in
`bias/` than in `insights/` because behavioural inference is weaker evidence
and because those severities shrink real positions.

**Cutting is cheaper than raising.** Any single adverse finding may reduce
size. Increasing it requires every requirement clear at once, and the result
is still capped by the safety engine. See `metastrategy/README.md`.

**A posture may request an increase but cannot exceed the safety engine's
approved maximum**; overrules are reported explicitly.

**Broker checks report pass / not checked / unverified**; silence is never
treated as safe.

---

## Testing

Tests are the deliverable, not a formality.

**Measure through the engine before shipping, never through a research
overlay.** A scratch harness that edits the signal frame -- multiplying
``size``, replacing ``direction``, masking entries -- is not measuring the
code that runs. The engine applies its rules *after* ``shift_for_execution``,
*after* the hysteresis band, and with access to ``units``, which the signal
frame does not have. Three findings in one weekend were measured one way and
implemented the other:

* the breakout gate: harness required confirmation where a signal *started*,
  the engine required it on every entry. 78.1% against 63.0%.
* the decayed-position trim: harness halved the signal, which can push it
  under ``entry_size`` and suppress an entry; the engine halves target units
  for positions already held and never affects entry. 77.4% against 73.6%.
* the confidence-sizing family: normalised over signal bars, 18% of which
  can never open a position, so the arm ran more real exposure than the
  baseline it was compared against.

Every one of them reproduced to the decimal across separate harness runs,
which is what a correctly-implemented wrong measurement looks like.
Reproducibility says nothing about whether the right thing was measured.

So overlays are for *screening* an idea cheaply, and nothing may be adopted
on one. Before a finding is shipped it is re-measured with the rule
expressed as ``ExecutionConfig`` settings and applied by the engine -- which
usually means building the engine support first and testing second, the
reverse of the tempting order. Where a parameter cannot be swept that way,
add the field so it can be (see ``decayed_threshold``) rather than reaching
for the signal frame.

**A figure from an invalidated test is retracted everywhere, not just in the
next sentence.** When a measurement turns out to have been wrong -- the arm
was inert, the harness measured a different rule than the code implements,
the correlation was against a quantity containing its own predictor -- the
number does not become "approximate" or "indicative". It becomes *unknown*,
and every place it was written down has to be corrected or deleted.

This is not pedantry. A retracted number that survives in a docstring is
worse than no number, because the next reader has no way to tell it apart
from a measured one, and will build on it. Several figures in this file have
already had to be superseded in place; the ones that did the damage were the
ones quoted confidently somewhere else while the correction lived only in a
conversation.

The rule, in order:

1. **Say what the test actually measured**, not what it was named for.
   "Trending-only breakout returns 78.1%" was true of a harness that gated
   the first bar of a signal run, and false of the engine that gates every
   entry -- which returns 63.0%. Same name, different rule, 15 points apart.
2. **Correct the source, not just the summary.** Docstrings, config
   comments, commit messages that get read as documentation, the state
   section here, and any README that quoted it.
3. **Leave the retraction visible.** Strike the figure and say why it was
   wrong, rather than silently deleting it -- otherwise the same test gets
   run again and the same number gets believed.
4. **Prefer no figure to a stale one.** "Not currently measured" is a
   statement somebody can act on. A wrong number is not.

- **Mutation-check every suite.** Reintroduce each property as a bug and
  confirm the test fails. Several real gaps were found this way — tautological
  assertions, unreachable guards, tests that passed either way. Each layer's
  README lists the mutations that were checked.
- **Test the property, not the constant.** Asserting `component.score ==
  UNMEASURED` moves with the constant and proves nothing.
- **Run the real thing on real data.** Most of the serious bugs in this
  project surfaced from a smoke test on `runner_lake`, not from unit tests:
  the categorical Parquet bug, the drawdown denominator, the units mismatch in
  the simulation. Treat a surprising number as a bug.
- **Prose in a wrapped block needs whitespace normalisation** to assert on —
  `" ".join(text.split())`.

---

## Layer map

Read the package README before changing a package; each explains the failure
it exists to prevent.

| | |
| --- | --- |
| `ingestion/` `repository.py` `storage.py` | The lake |
| `preprocessing/` `regimes/` `signals/` | Panels, classifications, targets |
| `execution/` `backtest/` | Fills, spread, slippage, FX, financing, stops |
| `analytics/` | Metrics, attribution, sweeps, walk-forward, Monte Carlo |
| `persist/` | Every artefact store. Account-aware. |
| `schedule/` | Runner, market calendar, notifications |
| `risk/` `monitoring/` | Book-level limits; operational health |
| `livehelper/` | The T212 safety core: intent, safety, sizing, broker rules, refinement |
| `confirm/` `journal/` `insights/` `bias/` | What you did, and what it says |
| `simulate/` `metastrategy/` | Rehearsal; risk posture |
| `accounts/` | Registry and router |
| `ui/` | 5 Streamlit pages. Optional install. |

**Where things are computed once and read everywhere:** expectancy in
`analytics/`, regime labels in `risk.compute_regime_risk`, scheduler status in
`risk.scheduler_status`, fills in `execution/`. Never add a second.

---

## Conventions

- **A README per package**, explaining the failure it prevents, the judgement
  calls, and the mutations checked. Not an API listing.
- **Comments explain *why*.** The codebase's value is largely in the reasons —
  why a stop widens in high volatility, why an outcome is a separate journal
  entry. Match that density.
- **Commit messages are prose**, several paragraphs, explaining the decisions
  and anything found while building. End with the `Co-Authored-By` trailer.
- **Dashboard pages** live in `ui/views/`, numbered `NN_Name.py`, registered
  in `ui/app.py: PAGES` and in `tests/test_ui.py`'s layout list. Spec page
  numbers in older specs have drifted; append rather than renumber.
  **The directory must not be called `pages/`** — Streamlit auto-discovers
  that name and builds its own sidebar from it, which no amount of
  `st.navigation` suppresses; a signed-out visitor saw every page name.
- **Follow the spec's file layout** where it does not conflict with what
  exists; say so when deviating.

---

## Traps that have cost time

- **Heredoc escaping.** `\n` inside a `<<'PY'` heredoc becomes a real newline
  and corrupts f-strings and regexes. Use raw strings, or the Write/Edit tools
  for anything containing escapes. This has bitten repeatedly.
- **A categorical column index does not survive a Parquet round trip.**
  `storage.write_parquet` flattens it; every `positions.parquet` was
  unreadable before that fix.
- **A callable inside the `read_everything` bundle breaks caching.** That
  bundle goes through `st.cache_data`, which pickles what it stores, so a
  lambda in it fails to cache and takes everything else in the bundle with
  it — and the symptom is a *different* page rendering blank, not an error
  where the lambda is. Lazy artefacts go in their own module-level function.
- **Streamlit keeps `sys.modules` across reruns.** A long-running server runs
  new page scripts against old modules. Restart it after changing
  `components.py` or `sources.py`.
- **`Series == pytest.approx(scalar)` does not broadcast.** Use `np.allclose`.
- **`x or fallback` treats a legitimate zero as missing.** This hid a
  zero-bar run from the monitoring layer.
- **The signal frame's `size` is a share of equity**, not a unit count. The
  simulation was a no-op until that conversion was added.
- **Wrap prose in the helper's summary.** The block is 68 columns; unwrapped
  lines have escaped three times.

---

## Current state

### THE PROJECT IS CLOSED, 2026-11-04

On the owner's decision, after the order-flow, volatility-band and early
futility results of 2026-11-03: "I think it's time to bring this to a
close." Nothing runs, nothing deals, nothing collects. **Read this entry
before anything below it**: every other entry describes a system that was
running when it was written.

**Why, in one paragraph.** The engine works and reproduces the live
account's decisions (2026-09-26). What it trades has no edge: the gross
return before cost is near zero on every cut measured, and Capital's spread
takes 0.12-0.44% of equity a day off that. Seven independent routes to the
side of a trade -- the engine's own inputs, headline sentiment, Claude on
filings, Claude on the whole picture, a model refitted daily, the last
hour's minutes, and Nasdaq's signed order flow -- all came out at a coin
flip. Selection did not help either: universe size, volatility bands,
per-name skill, day filters, holding for days and trend following on 21
other markets all lost net. The account was paused on 2026-10-01 and never
reopened. Final demo balance: **4,531.50 GBP from 5,000.00.**

**What was done on the box, 2026-11-04:**

    stopped and disabled   every cfdinvest timer (analysis, dealer,
                           ingest, quotes, daily, monitor, pipeline), the
                           dashboard, the webhook listener, the deploy
                           path unit, and Caddy -- only SSH listens
    deleted                headlines/ and client_sentiment/ (the three
                           experiments, as their registrations require)
    shredded               /etc/cfdinvest/env -- every credential the
                           system held
    archived first         /var/lib/cfdinvest without the experiments,
                           485MB, sha256 2241fb76...68af18, kept by the
                           owner off-box. The code is this repository.

**Done by the owner the same day, outside the box:** the dashboard's DNS record
deleted; the VM and its resources deleted, so the
box above no longer exists; the Capital.com and Databento accounts
closed; the Anthropic API key deleted; the Brevo (SMTP) account closed;
the GitHub webhooks deleted. The repository is kept for reference. The
free FRED key was the only credential not revoked; the local `.env` that
held it has since been removed, so no credential remains on this machine
either. `.env.example` is the template a restart copies from.

**What was deliberately NOT done.** The experiments' code
(`ingestion/news_rss.py`, `persist/headlines.py`,
`persist/client_sentiment.py`, `ingestion/headline_labels.py` and their
jobs) was not removed, though the rule for a stopped experiment says it
should be. With nothing running it does nothing, and removing it from a
closed project would be a large edit across the scheduler and its tests
that nobody will run. If this project is ever restarted, remove those jobs
BEFORE re-enabling a timer, or they will begin collecting again with no
registration behind them.

**If it is restarted**, the order is: restore `/etc/cfdinvest/env` with
fresh keys, restore the data from the archive, re-enable the units, and
leave `strategy.opens_paused = true` until a strategy has passed a
pre-registered test. Nothing measured to date qualifies.

### CARRY EARNED LESS THAN CAPITAL'S FEE, AND WAS WEAK BEFORE IT, 2026-12-23

Read the same day, against the registration below, unchanged. 244
months, 2006-07 to 2026-10, `cfdinvest/research/carry.py`:

    arm                        gross     t     net      t     H1      H2    net/yr
    PRIMARY, Capital fee      +0.142  +1.05  -0.198  -1.46  -0.288  -0.107   -2.6%
      spot -0.079 (t -0.58)   carry +0.221   fee 0.334   spread 0.006
    fee at 0.5%/yr (IG)       +0.142  +1.05  +0.094  +0.70  +0.004  +0.185   +0.9%
    one cross, top v bottom   +0.248  +1.22  -0.088  -0.43
    ranks lagged two months   +0.136  +1.01  -0.203  -1.50
    MUTATION hindsight        +3.478 +28.34
    MUTATION shuffled, 200    +0.042 mean gross, sd of draws 0.108

    (% a month)
    net by year  2008 -23.3%  2009 +19.1%; negative in 14 of 21 years,
                 including every year 2013-2020; none above +3.8% after 2009

**The "otherwise" branch.** Gross is +0.14% a month, about 1.7% a year,
at t 1.05, and sits under one standard deviation of shuffled ranks above
them. The interest differential paid +2.65% a year, and spot moves took
back about a third of it, which is roughly what uncovered interest
parity predicts. Capital's daily fee, about 4.0% a year, is larger than
the whole differential. **It loses net at Capital in both halves, and
even at IG's 0.5% fee it is +0.9% a year at t 0.70.**

**The prediction was right**: the third branch, with the fee about the
size of the differential. 2008 cost a fifth of the book in one year, as
documented for carry, and the near-zero G10 rates of 2009-2021 left
nothing to collect. The mutation reads +3.48% a month at t 28, so the
scorer sees the cross-section when it is there.

**What the comparison with the SP500 project adds.** Trading 212 Invest
holds shares in pounds and has no currency positions, so carry was only
ever possible through a CFD broker -- and on retail CFD terms, a fee
charged on both sides of a cross takes more than the premium pays.

### G10 CURRENCY CARRY AT CAPITAL'S FINANCING: PRE-REGISTERED, 2026-12-23

The owner's question after the pairs work: are there other methods like
stat arb worth a look? Carry was the recommendation. It is not
arbitrage: it is a premium for bearing a known crash risk, which is the
kind of return that has survived publication better than anomalies.
Every test here so far failed on cost or decay; carry is tested
"for completeness", on the owner's word, and run on this PC. Written
before any return was computed.

    currencies  USD EUR GBP JPY AUD NZD CAD CHF -- the eight with daily
                prices in the archive's `1d` store (USD pairs, inverted
                where quoted USDxxx)
    rates       OECD 3-month interbank, monthly, from FRED's public CSV
                (IR3TIB01{US,EZ,GB,JP,AU,NZ,CA,CH}M156N, no key, read
                2026-12-23). EUR and GBP end 2026-01 and are carried
                forward from there; any gap is carried forward
    decide      each month's last close; rank by the PREVIOUS month's rate
                (the month in progress is not yet published)
    PRIMARY     three crosses, each 1/3 of notional: highest-yielder long
                against lowest, second against second-lowest, third
                against third-lowest; held to the next month's last close
    return      the cross's spot change + the rate differential accrued
                over the month's calendar days, at the rates ranked on
    cost        Capital's published overnight formula, tom-next +/- a
                daily fee of 0.01096% -- 4.0%/yr on each cross's notional,
                calendar days. It matches the ~4% markup the share rates in
                `capital_rules.toml` imply (7.86% long, 0.25% short).
                Spread 3bp a round trip on a cross that changes. Tom-next
                is taken as the 3-month differential, which ignores the
                basis
    span        2006-06 to 2026-10 (AUDUSD starts 2006-05-16)
    statistic   monthly net return, t across months (no overlap)

    pass        net positive at t >= 2.5 AND positive in both halves
                -> carry survives Capital's fee; nothing is traded on it,
                   the project is closed
    gross (spot + differential, no fee or spread) positive at t >= 2.5,
      net not   -> carry is real and Capital's daily fee takes it
    otherwise   -> G10 carry did not pay over 2006-2026 even before cost

    secondary, deciding nothing: the fee at 0.5%/yr (IG's published FX
    admin fee); spot and differential apart; net by year, 2008 named; one
    cross (top against bottom); ranks lagged two months. Mutations: ranks
    set on the NEXT month's realised return must read strongly positive,
    and ranks shuffled must read near zero

**Stated in advance.** Expected: the third branch, possibly the second.
Carry crashed in 2008 and earned little while G10 rates sat near zero
through 2009-2021, and the 4%/yr fee is about the size of the top-three
against bottom-three differential in most years -- so net negative almost
whatever gross does. The bar is t 2.5, not 2, because this is roughly the
thirtieth pre-registered test in the file.

### BLOCKING SHORTS HALVES THE LOSS AND FINDS NO EDGE, ON EITHER STRATEGY, 2026-12-22

Read the same day, against the registration below, unchanged.

**A. The engine, long or flat: the middle branch.** 837 sessions,
2023-07-03 to 2026-10-30, 174 weekly segments:

    arm    net/day    t     H1      H2     gross    t     cost    CAGR
    BOTH   -0.529   -7.91  -0.512  -0.546  -0.081  -1.23  -0.448  -75.0%
    LONG   -0.271   -6.50  -0.275  -0.267  -0.039  -0.94  -0.232  -50.5%

    LONG - BOTH, paired by session   +0.258  t +4.62  (H1 +0.237, H2 +0.278)
    by year, net   BOTH  2023 -47.9%  2024 -72.7%  2025 -79.3%  2026 -65.9%
                   LONG  2023 -21.3%  2024 -55.6%  2025 -54.7%  2026 -38.8%

BOTH reproduces the recorded baseline (-0.529 against about -0.53) before
LONG is read. **Blocking shorts loses less, at t 4.6 and in both halves,
and is not an edge**: LONG is net negative in every year. Almost all of
the improvement is that it trades half as much -- cost 0.448 to 0.232 a
session -- and its gross is still negative. The shorts' implied gross
(-0.042) is about the longs' (-0.039): neither side calls the market, so
removing one halves the bill. That is the weather-vane entry's "any rule
that trades less loses less", not a finding about shorting.

**My prediction was wrong on the branch**: I wrote "LONG loses less" and
then named the third branch; the paired difference clears t 2 easily, so
it is the second.

**A first run was invalid and is not read.** It came in at -0.606 a day
for BOTH, failing to reproduce, because `raw/macro`, `universe/` and
`spreads/` had not been extracted from the archive -- every macro label
read `unknown`. Re-extracted, re-run, and reproduced.

**B. Pairs, long the laggard only, at Trading 212's costs: the
"otherwise" branch.** 2005-2026 daily, the 20-year test's rules with the
short leg removed:

    arm       trades   net      t     H1      H2    | sector hold | EXCESS    t     H1      H2
    CORR 20    3,148  +3.944  +4.63  +2.496  +5.392 |    +4.091   | +0.203  +0.59  +0.322  +0.084
    CORR 10           +3.736  +3.78                 |             | +0.206  +0.41
    CORR 40           +3.813  +5.76                 |             | +0.002  +0.01  +0.237  -0.232

    (% a trade; hit 60.6% on CORR 20; costs 0.35% a round trip)

Net is strongly positive because 2005-2026 rose, and holding the
laggard's own sector over the same days earned MORE (+4.09 against
+3.94). The selection adds +0.2% at t under 0.6, below the round trip it
costs. **Without its short leg the pair is a market bet**, as predicted:
a sector holding does the same job without the selection.

**So, on both strategies: shorting is not what made them lose, and
blocking it does not make either one pay.**

### SHORTING BLOCKED, ON BOTH STRATEGIES: PRE-REGISTERED, 2026-12-22

The owner's question: would either strategy do better or worse with no
shorts? Trading 212 Invest cannot short, so a long-only form is the only
one that venue could run. Two tests, run on this PC, written before
either was run.

**A. The CFD engine, long or flat.** The account-faithful backtest of the
weather-vane and volatility-band entries (`replay.history_segments`,
`segment_config`, shipped configuration, repaired prices, Capital's
spreads and overnight rates), 2023-07-03 to 2026-10-30, three arms
differing ONLY in `SignalConfig.allow_short` and its mirror:

    BOTH    as shipped -- must reproduce the recorded baseline, about
            -0.53% a day, before any arm is read
    LONG    allow_short = False
    SHORT   longs refused, the mirror; deciding nothing. DROPPED before
            any run: the engine has `allow_short` and no `allow_long`, and
            an engine change for an arm that decides nothing is not worth it

    pass    LONG net positive at t >= 2 a day AND both halves positive
            -> a long-only engine is worth registering for Trading 212
    better  LONG beats BOTH paired by day at t >= 2, net not positive
            -> blocking shorts loses less; not an edge
    otherwise -> shorting is not what made the engine lose

**B. Pairs, long the laggard only.** The 20-year daily pair test below,
CORR 20 (10 and 40 secondary), with the short leg removed: when a pair
opens, buy only the laggard; close on the same rules. Costs at Trading
212's: 0.30% FX round trip (confirmed in the SP500 project, 2026-08-22)
plus 0.05% of spread, no financing, no borrow.

    control   the laggard's own sector, equal-weighted, held over the
              same days -- a long-only trade earns the market's drift
              whatever it selects, so only the EXCESS over this says
              anything about the pair
    pass      net positive at t >= 2, AND the excess over the control
              positive at t >= 2, both halves of each
              -> a long-only reversion rule worth a test without hindsight
    otherwise -> without its short leg the pair is a market bet, and
                 selecting laggards adds nothing a sector holding lacks

**Stated in advance.** A: LONG loses less than BOTH, since the account's
shorts earned only while the market fell and 2023-26 mostly rose -- but
gross is near zero on every cut, so the third branch. B: net positive,
because 2005-2026 rose, and the excess near zero or negative, as in the
SP500 project's long-only work: the "otherwise" branch.

### TWENTY YEARS SAYS THE PAIRS EDGE WAS REAL ONCE AND IS GONE, 2026-12-22

Read the same day, on this PC, against the registration below, unchanged.
5,494 sessions, 107 names, decide at the close and fill at the next open:

    arm       trades  gross     t   | shares net    t     H1      H2   | CFD net    t
    CORR 10    1,627  +0.396  +0.96 |   +0.188   +0.46  +0.845  -0.468 |  -1.605  -3.71
    CORR 20    3,349  +0.453  +1.31 |   +0.246   +0.71  +1.039  -0.546 |  -1.535  -4.29
    CORR 40    6,604  +0.632  +2.07 |   +0.426   +1.39  +1.130  -0.279 |  -1.350  -4.30
    DIST 20    5,572  +0.240  +0.99 |   +0.030   +0.12  +0.636  -0.575 |  -1.792  -7.02

    (% a pair trade, $1 a leg; about a quarter converge; held a median 51
    sessions; halves split at the median entry day, about 2015)

    shares net by year, CORR 20: 2006-2014 positive in 8 of 9 (2008 +1.89,
    2009 +3.28); 2015-2026 negative in 7 of 12 (2016 -2.39, 2023 -3.62);
    2020 -0.90

**The "otherwise" branch.** No count reaches t 2 net, even at the cheap
cost model, and every one is NEGATIVE in the second half. Only CORR 40's
gross clears t 2, so the middle branch fails too. **The 2024-2026 lead
was three years of luck**: over twenty years the same rule earns in
2006-2014 and loses on balance since, which is the decay the literature
records, arriving on schedule. It did earn in 2008-09; it did not in
2020. On Capital's CFD terms every arm loses about 1.4-1.8% a trade at
|t| above 3.7. Pairs are closed on these names.

**Prediction right** (third branch), stated before the run. The
future-chosen mutation reads +2.56 to +2.76 gross at t 11-18, so the
scorer sees convergence when it is there. And survivorship ran in the
idea's FAVOUR throughout: these are 2026's survivors, and they still lose.

### CORRELATION PAIRS OVER TWENTY YEARS, OWNING THE SHARES: PRE-REGISTERED, 2026-12-22

The owner's decision, to test the one lead the pair work left -- CORR
10/20/40, positive net of an owning-the-shares cost model in both halves
of 2024-2026, post hoc. Run on this PC, on the archive's daily store,
2005-01-03 to 2026-11-03: about seven times the sample, and 2008 and 2020
in it, when pairs are said to break. Written before any daily pair was
formed.

    data       the `1d` store (yfinance, split- and dividend-adjusted), the
               names in `universe.sectors`; a name joins once it has 95% of
               a formation window -- so late listings enter late
    prices     decide on day t's CLOSE; every fill at day t+1's OPEN
    formation  the 252 sessions before; same-sector pairs ranked by the
               correlation of daily close-to-close returns (CORR)
    trading    the next 126 sessions, re-formed every 21; open at 2 x the
               formation sd of the rebased-price spread, close on crossing
               zero or at the window's end -- the rules of the hourly test,
               unchanged
    cost       owning the shares, as in the entry below: 0.10% a round
               trip for the pair, 0.5%/yr borrow on the short, no financing
               on the long
    statistic  net per trade, per entry-day means, Newey-West t lag 20;
               halves split at the median entry day

    pass       CORR 10, 20 AND 40 each net positive at t >= 2, and each
               positive in both halves
               -> a real edge before survivorship: the next test is names
                  chosen without hindsight, then a venue that can short
                  shares. Nothing is traded on a backtest
    gross positive at t >= 2 on all three, the cheap net not
               -> real, and the cost model decides it
    otherwise  -> the 2024-2026 lead was three years of luck; pairs are
                  closed on these names

    secondary, deciding nothing: DIST 20; Capital's CFD terms (0.129%
    spread a leg a round trip -- the measured median -- 7.86%/yr long,
    0.25%/yr short); net by year, with 2008 and 2020 named; share
    converging; a future-chosen mutation, which must read strongly positive

**Stated in advance.** Expected: the third branch or the second. Pairs
trading is documented as decaying through the 2000s and earning in
crises, so a positive gross is plausible; t >= 2 on all three counts net
of cost is not. Survivorship flatters this run more than the hourly one,
because twenty years is long enough for names to fail -- and none here did.

### PAIRS REPRICED: THE INSTRUMENT IS THE COST, NOT THE COUNT, 2026-12-22

POST HOC, on the owner's questions after the sweep was read -- does the
count, the re-choice interval, or a cheaper way to hold the trade help.
Secondary readings; nothing here decides or adopts anything. Every arm
re-priced from the same trades under three models:

    CFD     Capital's RECORDED terms (capital_rules.toml): long 7.86%/yr,
            short 0.25%/yr, measured spread, no FX fee on P&L. The 6%
            long-only assumption above understated it
    shares  owning both legs unlevered at a low-cost broker: 0.10% a
            round trip for the pair, 0.5%/yr borrow on the short, no
            financing on the cash-paid long. ASSUMED, not measured

    net per trade, %   gross            CFD              shares        shares H1 / H2
    DIST 20         +0.885 t 0.92   -1.155 t -1.16   +0.681 t 0.70   +0.956 / +0.406
    CORR 10         +1.641 t 2.32   -0.363 t -0.47   +1.437 t 2.02   +0.240 / +2.634
    CORR 20         +1.072 t 1.33   -0.969 t -1.12   +0.867 t 1.07   +0.893 / +0.841
    CORR 40         +0.934 t 0.93   -1.110 t -1.08   +0.729 t 0.73   +1.085 / +0.374
    DIST 40 / 80    negative gross; every cost model loses

    re-choosing the arm, on its own cost model's net
      monthly, look back 63 / 126 / 252d   CFD -2.99 / -3.91 / -2.32
                                           shares -1.22 / -0.62 / -0.49
      quarterly, look back 126d            CFD -1.84   shares +0.18 (t 0.17,
                                           H1 +2.04, H2 -1.68)

**The count is not the lever and neither is the cadence.** No count wins
under every cost model, and every re-choice interval does worse than
leaving one arm fixed -- the 2026-12-22 entry below, now at four cadences.

**Leverage costs nothing in itself; the CFD does.** CFD financing is
charged on the full notional whatever margin is posted, so holding less
of a CFD scales the cost with the position and changes no percentage.
What removes about 1.4% a trade is a different instrument: a long paid
for in cash pays no interest, and borrowing a large cap to short costs a
fraction of what Capital charges to hold a long.

**And under that model one thing lives.** CORR 10, 20 and 40 are positive
net of the cheap model in BOTH halves -- three adjacent counts, which is
the shape the sweep's registration asked for -- at t 2.02, 1.07 and 0.73
against the 2.6 it required. It is post hoc, on a cost model assumed
rather than measured, on under three years of names chosen in 2026. A
lead for a registration on the 2005-2026 daily store, not a result.

### RE-CHOOSING MONTHLY CHASES NOISE AND LOSES MORE, 2026-12-22

Read the same day, against the registration below, unchanged.

    arm                     trades  gross     t    spread   fin    net      t     H1      H2
    MONTHLY RE-CHOICE          916  -0.408  -0.41  0.339  1.299  -2.046  -1.99  -2.562  -1.533
    (fixed DIST 20, below)     749  +0.885  +0.92                -0.717  -0.72
    M1 chosen with hindsight   577  +4.426  +5.26                +2.875  +3.33

    arms chosen over 34 formations: 12 different ones, switching on 18 of
    33 re-choices; net by year 2024 -3.19  2025 -3.22  2026 +2.21

**The "otherwise" branch, and worse than not choosing.** Re-choosing turns
a gross of +0.89 into -0.41 and roughly triples the net loss. It picked
twelve different arms and changed its mind more often than not: what did
best over the last six months says nothing about the next, which is the
sweep's conclusion arrived at by acting on it. The hindsight mutation
reads +4.43 gross, so the choice is wired in; it is the information that
is missing, not the plumbing.

### RE-CHOOSING THE PAIR SETTINGS EVERY MONTH: PRE-REGISTERED, 2026-12-22

The owner's answer to "a sweep always finds a best cell": re-test
regularly, monthly, and adjust. The pairs are already re-formed every 21
sessions; what this adds is re-choosing the ARM -- ranking and count, the
15 of the sweep below -- at every formation, from evidence available then.

    choice     at each formation date, the arm whose trades CLOSED in the
               previous 126 sessions (and before the date) had the best
               mean net; fewer than 20 such trades -> DIST 20, the original
               primary. Ties to the earlier-listed arm
    trades     that formation's pairs from the chosen arm, scored exactly
               as in the sweep
    pass       net positive at t >= 2, both halves positive
               -> the monthly re-choice is a real lever, worth a longer test
    otherwise  -> re-choosing the settings monthly does not rescue pairs

**Stated in advance.** Expected to fail: the sweep shows no arm with a
stable net, and choosing among arms on six months of their own noise
tends to chase whichever arm was lucky last.

### PAIR COUNT AND RANKING: NO BAND, ONE SPIKE, 2026-12-22

Read the same day, against the registration below, unchanged. DIST 20
reproduces the entry below exactly (749 trades, +0.885 gross).

    net per trade, %     5        10       20       40       80
    DIST              -3.263   -1.140   -0.717   -2.073   -2.254
    CORR              -1.097   +0.074   -0.527   -0.668   -1.469
    DIST+ (corr>=0.7) -2.311   -0.479   -1.061   -1.858   -1.730

    gross, CORR       +0.478   +1.641   +1.072   +0.934   +0.104
                               t 2.32   t 1.33   t 0.93
    net of spread     +0.137   +1.315   +0.728   +0.588   -0.231
    alone, CORR

**The "otherwise" branch: no band passes, and no single cell either.** The
only net-positive cell, CORR 10, is +0.074 at t 0.10 and negative in the
first half. Its gross of +1.64 at t 2.32 is the best of fifteen and sits
between +0.48 and +1.07 -- a spike, which is what the pass rule was
written to refuse. Ranking by return correlation does lean the right way
before financing at 10-40 pairs, more than distance does; none of it is
significant, and the correlation floor (DIST+) helps nothing.

### HOW MANY PAIRS, AND RANKED BY CORRELATION: PRE-REGISTERED, 2026-12-22

The owner's follow-up: keep only the closest pairs, discard the poorly
correlated ones, and find the right count. Two things are new against the
entry below. The distance method ranks on how close two PRICE PATHS
stayed, which favours quiet names, not on how well their daily moves
CORRELATE; and the count was tried at 5 and 20 only. Everything else is
the entry below, unchanged -- formation 252, re-formed every 21, trading
126, open at 2 sd, close on crossing, same costs and financing.

    ranking    DIST  sum of squared differences of rebased prices (as below)
               CORR  correlation of daily D returns over the formation
               DIST+ the DIST ranking among pairs whose return correlation
                     is at least 0.7 only
    counts     5, 10, 20, 40, 80 pairs a formation -- fewer when DIST+
               has fewer qualifying pairs, and the count is reported
    arms       15, so the bar rises for the looks

    pass       for one ranking, net positive at t >= 2.6 AND positive in
               both halves at THREE ADJACENT counts -- a band, never the
               best single cell, which a sweep can always produce
               -> worth a longer test (2005-2026 daily) before any engine
                  work; nothing is traded on a screen
    otherwise  -> selecting tighter or better-correlated pairs does not
                  make pairs pay on these names, and the count is not the
                  lever

    secondary, deciding nothing: net of spread alone (financing is an
    assumption); hit rate; share converging; median hold

**Stated in advance.** Expected: no band passes. The 5 closest pairs were
the worst arm below, so a tighter selection is not obviously better;
correlation may lift gross a little, since a correlated pair shares its
shocks, but financing over seven-week holds still exceeds any gross this
family has shown.

### SELECTED PAIRS: A LEAN BEFORE COST, NOT SIGNIFICANT, AND FINANCING EATS IT, 2026-12-22

Read the same day, against the registration below, unchanged. Trading
2024-01-04 to 2026-11-02, 176 distinct pairs:

    arm                    trades  gross     t    spread   fin    net      t     gross H1  H2
    PRIMARY 252d, top 20      749  +0.885  +0.92  0.357  1.245  -0.717  -0.72   +1.173  +0.597
    formation 126d          1,238  -0.632  -0.85                -2.145  -2.81
    pairs across sectors      852  +0.175  +0.23                -1.445  -1.89
    top 5 pairs               197  -1.555  -1.08                -3.263  -2.24
    open at 1.5 / 2.5 sd  953/586  +0.715 / +0.778              -0.864 / -0.912

    (% a pair trade on $1 a leg; held a median 49 sessions; primary net of
    spread alone +0.528; gross by year 2024 +0.258  2025 -0.727  2026 +3.330)

**The "otherwise" branch, by the registered rule**: gross is positive in
both halves and nowhere near t 2. The shape is a fat-tailed bet, not a
steady reversion: 36% of trades converge and earn +12.8% gross, the other
64% time out at -5.8%. One year carries it (2026 +3.3%), 2025 loses, and
the six-month formation, the five closest pairs and cross-sector pairs all
lose gross. The closest-looking pairs being the worst is the warning.

**What is new is which cost binds.** A converging pair takes about seven
weeks, so the assumed CFD financing (1.25% a trade) is three and a half
times the spread (0.36%). Before financing the primary nets +0.53% --
still at t under 1. My prediction (gross positive, middle branch) was
right on the sign and wrong on significance, and I put spread ahead of
financing as the cost that mattered. It is the other way round.

**Checked by mutation**: pairs chosen on the trading window itself read
+6.73% gross at t 26, so the scorer sees convergence when it is there.

### SELECTED PAIRS, CHOSEN ON THE LAST YEAR: PRE-REGISTERED, 2026-12-22

The owner's follow-up: rather than a stock against its whole sector,
trade specific PAIRS chosen because they moved together over the recent
6-12 months -- the distance method of Gatev, Goetzmann & Rouwenhorst. A
close pair might revert where a sector basket did not. Same archive,
same repaired loader, same D (decide) and E (deal) prices as the entry
below. A SCREEN. Written before any pair was formed.

    formation  the 252 sessions BEFORE each formation date; each name's
               D price rebased to 1 at the window's start; distance = the
               sum of squared differences between two rebased series;
               candidates = every pair in the same sector (96 names)
    selection  the 20 closest pairs; a name may sit in several
    re-formed  every 21 sessions; each formation trades for the NEXT 126
               sessions and never sees them, so six portfolios overlap,
               as in the paper. First trade 2024; last 2026-11-02
    trading    prices rebased to 1 at the trading window's start; spread =
               difference of the two; OPEN when |spread| > 2 x its
               formation-window sd: $1 long the laggard, $1 short the
               leader. CLOSE when the spread crosses zero, or at the
               window's end. May reopen. Read on D, filled at E that day
    cost       each leg's measured spread_bp, half at entry and half at
               exit; financing ASSUMED 6%/yr on the $1 long leg per
               calendar night, reported apart. Earnings NOT excluded: a
               report that breaks a pair for good is the risk being tested
    statistic  net per trade, per entry-day means, Newey-West t lag 20

    pass       net positive at t >= 2 AND positive in both halves
               -> worth building pair positions into the engine; names
                  chosen without hindsight before anything else
    gross positive at t >= 2, net not -> real, not tradeable at Capital
    otherwise  -> recent co-movement does not pick pairs that converge
                  profitably on these names

    secondary, deciding nothing: a 126-session formation; pairs across
    sectors too; the 5 closest pairs; opening at 1.5 and 2.5 sd; how many
    trades converge against time out, and what each earns; net by year

**Stated in advance.** Expected: gross positive -- a selected pair should
revert more than a sector basket -- but a trade held for weeks pays about
0.26% of spread across two legs and about 0.3% of assumed financing, so
the middle branch. The entry below found no reversal at all, which argues
for the last.

### STAT ARB: NO RESIDUAL REVERSAL, AND TWO LEGS OF SPREAD, 2026-12-22

Read the same day, against the registration below, unchanged. 962
sessions, 96 names in six sectors, 7 price repairs applied by the loader;
S has mean +0.005 and sd 1.06, so the residual is scaled as intended.

    arm                  trades  gross     t    spread   fin    net      t     H1      H2
    PRIMARY |S|>=2, 5d    2,801  -0.071  -0.50  0.310  0.113  -0.494  -3.44  -0.673  -0.314
    hold 1                3,035  -0.003  -0.05  0.311  0.023  -0.337  -7.02
    hold 2                2,980  -0.038  -0.54                -0.393  -5.58
    hold 10               2,498  -0.121  -0.52                -0.659  -2.82
    threshold 1.5         7,218  +0.072  +0.74                -0.349  -3.58
    threshold 2.5         1,044  +0.101  +0.53                -0.318  -1.69
    market as the hedge   2,941  +0.097  +0.60  0.327         -0.350  -2.15

    (% a trade on the name's notional, per entry-day means, Newey-West t;
    primary gross by year 2023 -0.348  2024 -0.175  2025 +0.469  2026 -0.351)

**The "otherwise" branch: residual reversal is absent on these names at
this horizon.** Gross is not positive at any hold or threshold, never
reaches |t| 0.75, and changes sign between halves and between years. The
signal scores BELOW the same trades with signs shuffled across names
(+0.062 gross). And the cost is what was predicted: about 0.31% a trade in
spread across two legs, plus about 0.11% of assumed financing over five
nights -- four times the largest gross any arm produced.

**My prediction was half wrong**: I expected a small positive gross, the
middle branch. There is none, which is worse for the idea than predicted.

**The scorer is not inert, checked by mutation.** The signal signed by the
FUTURE hold-period residual reads +6.08% gross at a 100% hit rate; signs
shuffled across names read +0.06%. A screen on the archive; nothing here
touches the engine. This entry's script and every pair test's that followed
are in `cfdinvest/research/statarb/`, and the primary reproduces to the
decimal from there.

### SECTOR-NEUTRAL RESIDUAL REVERSAL (STAT ARB): PRE-REGISTERED, 2026-12-22

The owner's question, after the close: is there an edge in statistical
arbitrage? It is the one family that never needs the side of the market,
which is the thing seven tests here found unpredictable. Its nearest
relative was screened on 2026-09-27 -- cross-sectional reversal, about
+0.1% a trade before cost at t under 0.75, sign flipping by year -- but
never sector-neutral, never hedged, and never costed on both legs. A
SCREEN, on the off-box archive (`cfdinvest-data-20261104.tar.gz`) read
through `DataRepository.load_market` so split and spin-off repairs apply;
nothing in the dealing path, nothing adopted. Written before any residual
was computed.

    data       capital_1h, session bars, the 104 US shares, 2023-01-03 to
               2026-11-03; sectors from `universe.sectors`, sectors with
               fewer than 4 names dropped (real estate, utilities)
    prices     D = open of each session's SECOND-TO-LAST bar (decision);
               E = open of its LAST bar (deal). Positional, so DST and half
               days cannot move them. The signal reads D only; every fill
               is at E, an hour later -- no price is both read and dealt
    hedge      the name's sector, equal-weighted, LEAVE-ONE-OUT
    residual   e = r_name - beta * r_sector on D-to-D daily returns; beta
               and the residual's sd from OLS on the 60 sessions BEFORE
               the day
    signal     S = sum of the last 5 sessions' e / (sd * sqrt 5)
    PRIMARY    |S| >= 2: take the opposite side of the name, hedged with
               beta x its sector basket the other way; hold 5 sessions,
               E to E; no stop, no early exit
    excluded   an entry whose signal window or hold contains the name's
               earnings date -- a large residual there is news
    cost       each leg's own measured spread_bp, half at entry and half
               at exit; the basket at its members' mean, scaled by |beta|.
               Financing ASSUMED at 6%/yr on the long leg's notional a
               night and nothing on the short -- the archive holds no
               per-instrument overnight rates -- and reported apart
    statistic  per entry-day mean net, Newey-West t with lag 4 (the holds
               overlap)

    pass       net positive at t >= 2 AND positive in both chronological
               halves -> worth building pair positions into the engine and
               measuring there; nothing is traded on a screen
    gross positive at t >= 2, net not
               -> real, and not tradeable at Capital's spreads
    otherwise  -> residual reversal is absent on these names at this horizon

    secondary, deciding nothing: holds of 1, 2 and 10 sessions; thresholds
    1.5 and 2.5; the market (all names) as the hedge instead of the sector;
    long-name and short-name trades apart; net by year; trade count

**Stated in advance.** Expected: gross positive and small, about
0.1-0.2% a trade, against roughly 0.3% of two-legged spread -- the middle
branch, or the last. Survivorship flatters this test (the candidates were
chosen in 2026, so no pair here ended in a bankruptcy or a takeover), so
a null is trustworthy and a pass would need names chosen without
hindsight before it meant anything.

### Before the close

All queued layers are built, tested and pushed. The suite is green.

The Meta-Strategy layer is built, tested, mutation-checked and integrated;
all refinement inputs now exist.

The lake freshness warning appears until ingestion is run; monitoring
reports stale data as a warning.

**The broker rules are filled in.** All forty instruments were read off the
Trading 212 app by the owner and recorded in `config/t212_rules.toml`, which
the deploy installs to `~/.config/cfdinvest/t212_rules.toml`. That file is the
single source: it used to be a commented-out template, a gitignored working
copy and a hand-copied live file, which is three ways for one table to go
stale. Every entry names its source, and a test fails the build on one that
does not — the fear that kept the table empty was invented figures that look
measured, and provenance is the answer to it rather than emptiness.

Minimums vary by instrument type and only seven are read so far; the rest
report *unverified*, which is correct rather than a gap.

**Account separation is opt-in.** With `CFD_ACCOUNT_MODE` unset everything
uses the shared root, exactly as before it existed. See
`deployment/README.md` for the migration.

**The services, since 2026-09-11.** `cfdinvest.service` runs the analysis;
`cfdinvest-dealer.service` deals every five minutes in its own process;
`cfdinvest-monitor.service` checks health every thirty minutes out of
process and alerts. Exactly one of them places orders, and **all three are
`Type=oneshot` on timers** — nothing is resident, so nothing accumulates.

### AN EARLY FUTILITY LOOK AT THE THREE EXPERIMENTS, 2026-11-03

On the owner's question while deciding whether to end the project. A
futility look may stop an experiment early and can adopt nothing, so it
is permitted before 2026-12-28; it reads only the registered statistic,
the signed gross mean on the loudest fifth. 26 sessions, 2026-09-28 to
2026-11-02, `research/forward_reads.py` (M2150-M2153 checked):

    experiment          calls  sessions  gross     t     net      t     hit   long
    headlines             475     26    -0.168%  -0.85  -0.380%  -1.92  47.8%  90%
    headline events       408     26    -0.011%  -0.09  -0.222%  -1.81  46.1%  82%
    client sentiment      100      5    +0.088%  +0.31  -0.135%  -0.49  47.0%  43%

**Headlines and headline events read at or below zero: the registered
futility branch says both stop.** Client sentiment reads above zero on
FIVE sessions -- its 20-session baseline consumed the rest -- which
decides nothing either way; under its registration it runs on. Nothing
is stopped or deleted by this entry: that is the owner's call, taken
with the decision about the project as a whole.

Also seen: the median round trip on these loud names over the window is
0.215%, against 0.125% over 2023-2026. Not investigated.

### NO VOLATILITY BAND WINS: EVERY ONE LOSES BEFORE COST, 2026-11-03

Read the same evening, against the registration below, unchanged. 837
sessions, 2023-07-03 to 2026-10-30, 174 weekly segments a band:

    band   names  held   net/day    t     H1      H2     gross    t     cost    CAGR   maxDD
    low     15.0  0.90   -0.173%  -5.56  -0.137  -0.208  -0.041  -1.33  -0.132  -36.0%  -77.5%
    mid     15.0  1.13   -0.215%  -7.23  -0.173  -0.257  -0.034  -1.19  -0.181  -42.4%  -84.3%
    high    11.3  0.88   -0.115%  -3.06  -0.159  -0.070  +0.005  +0.14  -0.120  -26.2%  -63.6%

    by year, net   low   2023 -12.5%  2024 -31.5%  2025 -38.0%  2026 -38.9%
                   mid   2023 -22.3%  2024 -32.3%  2025 -46.8%  2026 -42.9%
                   high  2023 -23.2%  2024 -32.2%  2025 -20.4%  2026 -12.0%

    paired, net/day   high - mid +0.100% t +2.50   high - low +0.058% t +1.33
                      mid - low  -0.042% t -1.27

**The "otherwise" branch: volatility banding of a small book is closed on
this signal.** No band is positive before cost, let alone after it; every
band loses in every year. The loud band loses least, as the screen of
2026-09-27 already found, because its gross is zero rather than negative --
and zero gross is not an edge. High beating mid at t 2.5 is a secondary
and decides nothing: it is "loses less".

**My stated prediction was half wrong**: the quiet band did NOT lose most;
the middle did. The mechanism I gave (a quiet name moves half as far for
the same spread) is real in the cost column -- mid pays the most, low
less, since quiet names are also the cheapest to deal -- but the ordering
of the losses is not what I wrote down.

**Also visible, and worth knowing.** On 15 names at the 0.75 gate the
book holds about ONE position on an average bar. The gate selects so few
signals that a small universe is mostly flat; what it trades, it trades
at a coin flip. A null here says, as registered, that the problem is the
signal rather than the names it is pointed at.

`research/vol_bands.py`, six mutations checked (M2140-M2145).

### A SMALL BOOK IN QUIET, MIDDLING OR LOUD NAMES: PRE-REGISTERED, 2026-11-03

The owner's question, after the order-flow null: keep the strategy as it
is and change only what it trades -- 10-20 names, spread across sectors,
drawn from the least volatile, the middling or the most volatile -- and
see whether any band wins. The loud end is already measured (screen 5 to
50, 2026-09-27: less bad as it narrows, never positive net); the quiet
and middle bands have never been run through the account-faithful
backtest. Written down before any run.

    run        `replay.segment_config` per weekly segment, the shipped
               configuration, flatten and all, on repaired prices, Capital's
               spreads and overnight rates, 2023-07-03 to 2026-10-30
    bands      at each weekly re-screen (Sunday), the screen's OWN
               volatility reading -- `rank_candidates` as of that date,
               annualised daily-return volatility over its 120-session
               lookback, nothing after the date -- splits the ranked
               candidates into thirds: LOW, MID, HIGH
    names      within each third, the screen's own score order, 15 names,
               at most 3 per sector (`select_within_sector_cap`); a band
               that cannot fill 15 trades what it has, and its fill is
               reported
    reading    per session net, gross and cost as fractions of the day's
               opening equity (`day_filter.day_rows`)

    pass, per band   net positive at t >= 2.4 over sessions (raised from 2
                     for three looks) AND positive in both chronological
                     halves -> a configuration worth building for the demo
                     account, measured through the engine first; nothing is
                     unpaused on a backtest
    otherwise        volatility banding of a small book is closed on this
                     signal

    secondary, deciding nothing: gross and cost by band, cost as a share of
    |gross|, net by year, mean names held, the paired difference between
    bands

**Stated in advance.** Expected: all three lose net; the quiet band loses
most, because a quiet name moves about half as far for the same spread
(0.75% against 1.53%, 2026-09-26), and the gross is near zero on every
kind of day already measured. A null says the problem is the signal, not
which names it is pointed at.

### OPENING ORDER FLOW DOES NOT CALL THE DAY, 2026-11-03

Read the same evening, against the registration below, unchanged. XNAS.ITCH,
896 sessions, 2023-03-28 to 2026-10-30, each session's loudest fifth:
17,878 name-days, one with no signed trade. $51.06 of the credit.

    data checks, read before any outcome
      unsigned share of Nasdaq volume, 09:30-10:00     43.8%
      rank corr, imbalance against the window's own
        price move (the sign convention)               +0.353

    arm                  calls   gross    t    H1      H2      net      t     hit
    PRIMARY, flow sign  17,877  +0.022  1.55  +0.017  +0.027  -0.141  -9.71  50.5%
    CONTROL price move  17,840  +0.047  2.14  +0.034  +0.059  -0.117  -5.35  51.1%
    CONTROL shuffled    17,877  +0.024  1.77  +0.040  +0.009  -0.139 -10.20  50.9%
    strongest third      5,960  -0.001 -0.05  -0.011  +0.008  -0.168  -6.21  49.7%

    flow minus price, paired by session   -0.024  t -1.15  (H1 -0.017, H2 -0.031)
    (% a call; median round trip 0.126%; primary net negative in every year)

**The "otherwise" branch: opening order flow does not call the rest of the
day on these names, and the lead is closed.** The flow's sign scores the
same as the same signs shuffled within each session (+0.022 against
+0.024 gross), so what little gross there is comes from the day's mix of
sides, not from which name was bought. It does WORSE than the opening
price move it was meant to beat, and the strongest third is a coin flip.
Net it loses the spread, as every direction reading here has.

**The price-move control reading t 2.14 gross decides nothing**: it is a
control, it is a quarter of one round trip, and it is net -0.117% at
t -5.35. Nothing here reopens the 2026-09-27 result.

**What a null here covers, and what it does not.** It is Nasdaq's signed
flow, 56% of the window's volume on that venue, and the 09:30-10:00
window against the 10:00-to-close move. It says nothing about
consolidated flow, which this credit could not buy signed, and nothing
about flow over minutes, where the literature finds it strongest. Seventh
independent route to a coin flip on the side.

`research/order_flow.py`; the per-day flows stay in
`research/order_flow/days` under the account root, decide nothing further
and may be deleted.

### SIGNED ORDER FLOW AGAINST THE REST OF THE DAY: PRE-REGISTERED, 2026-11-03

The owner opened a Databento account ($125 of free credit). Every direction
test here has read mid-quote prices, and every one sat at a coin flip; the
input this file has named since 2026-09-27 as missing is SIGNED ORDER FLOW
-- whether trades hit the bid or lifted the offer -- because Capital's
volume is a tick count. Databento's trade records carry the aggressor
side. Written down before any order-flow data was fetched or priced.

**The question.** Does the opening half-hour's aggressor imbalance call
the direction of a loud name from 10:00 New York to the last bar, net of
Capital's spread -- and does it add anything the opening half-hour's PRICE
move does not, which has already been measured as nothing (2026-09-27)?

    data       Databento trades with aggressor side, for each session's
               loudest fifth of the 100 candidates ONLY (trailing
               20-session realised volatility to the previous close, the
               definition every recent test used), 09:30-10:00 New York.
               Only those name-windows are fetched, which is what keeps it
               inside the credit. Dataset and span are fixed from the cost
               quote alone, before any trade is read, and recorded here:
               widest venue coverage the credit buys, then the longest span
               back from 2026-10-30. Trades the feed marks with no
               aggressor are dropped and their share reported.
    reading    imbalance = (buyer-initiated - seller-initiated shares) /
               (all signed shares), 09:30-10:00, per name per session
    side       the sign of the imbalance; zero is no call
    outcome    Capital hourly, the 10:00 bar's open to the last bar's open,
               signed by the side, net of each end's measured spread_bp --
               the account's window and costs, as in every recent test
    statistic  per-session mean over the calls, t across sessions
    control    the sign of the same names' 09:30-10:00 PRICE move, same
               days, same outcome and cost; and imbalance signs shuffled
               within each session

    pass   net positive at t >= 2, positive in both chronological halves,
           AND beating the price-move control paired by session at t >= 2
             -> a real direction source: build it as an engine input and
                measure it through the engine; trading it would also need
                a LIVE order-flow feed, which is a cost decision for the
                owner, and nothing is unpaused on a backtest
    gross positive, net negative, or passing without beating the control
             -> real or redundant, and not tradeable on Capital's spreads
    otherwise
             -> opening order flow does not call the rest of the day on
                these names; the lead is closed

**Fixed from the cost quote, 2026-11-03, before any trade was read.**
Databento's free metadata calls only (no credit spent):

    dataset      venues                                    from        one session, 09:30-10:00
    EQUS.MINI    consolidated, "ATS and RegNMS venues"     2023-03-28  $0.013-0.031 (20 names), $0.044 (all 100)
    DBEQ.BASIC   four smaller exchanges                    2023-03-28  $0.031-0.068 (20 names)
    XNAS.ITCH    Nasdaq alone                              2018-04-30  $0.075-0.124 (20 names)

**EQUS.MINI, its whole range, 2023-03-28 to 2026-10-30, all 100
candidates** -- widest coverage, and the full span costs roughly $25-45,
inside the credit, so the secondary all-names reading is affordable and
the loudest fifth is chosen from the panel rather than by the fetch.
Unstated by Databento's page: whether off-exchange (TRF) trades are in it;
the share of trades with no aggressor is reported, as registered.

**AMENDED the same day, before any outcome was read: XNAS.ITCH, not
EQUS.MINI.** "Widest coverage" assumed the aggressor side is filled in.
Two minutes of MSFT just after 09:30, the only trades read:

    EQUS.MINI    B 571 sh   A 281 sh    N 19,259 sh   signed ~4% of volume
    DBEQ.BASIC   no A or B              N 19,176 sh   signed 0%
    XNAS.ITCH    B 17,521   A 15,403    N 27,316      signed ~55%

A test on 4% of the volume measures the unmarked remainder's absence, so
the consolidated feed cannot answer the question. **XNAS.ITCH, Nasdaq's
own feed, 2023-03-28 to 2026-10-30, each session's loudest fifth ONLY**
-- the primary exactly as registered, about $70-110 of the credit. The
all-100 secondary is dropped (it decides nothing and would exceed the
credit). One venue, not the market: what is tested is Nasdaq's signed
flow, and a null says nothing about consolidated flow, which this credit
cannot buy signed.

**Secondary, deciding nothing:** the imbalance's strongest third alone;
all 100 names rather than the loudest fifth (only if the credit allows
after the primary); the hit rate.

**Stated in advance.** One historical run, no forward collection, no
futility look -- it either passes or it does not. Order flow is
documented strongest over minutes and contested at hours, so the most
likely branch is the last. The loudest names are where a small edge is
worth most against a fixed spread, which is why the test is there. No key
or credential enters the repository: the key is read from
`/etc/cfdinvest/env` as `DATABENTO_API_KEY`.

### THE KEY'S EXPIRY WARNING NEVER REACHED AN INBOX, 2026-10-20

Asked whether the Capital account could lapse unattended. Capital API keys
are valid a year by default; ours expires **2027-08-27**, recorded as
`CFD_CAPITAL_KEY_EXPIRES`. `check_credential_expiry` warned seven days
ahead -- and monitoring mails only on RED, so that warning reached the
dashboard and never an inbox.

On the owner's decision: **`KEY_EXPIRY_WARNING_DAYS = 28`**, and the daily
verification carries a `credentials` line reading the same check. It
mails WEEKLY through the window (28, 21 and 14 days left) and DAILY for
the last `KEY_EXPIRY_DAILY_DAYS = 7`; on the days between it reports ok
with the reading, so nothing is hidden, only not mailed. An unrecorded
date is unchecked, never ok. M2120-M2125.

**Demo inactivity is unconfirmed.** Capital publishes nothing found on
whether an API-only demo with no trades is archived; one third-party
source says it stays open "as long as you keep trading". No trade since
2026-10-01. The owner's plan: Capital would warn by email first, and then
one minimum-size open and close THROUGH THE DEALING PATH keeps it active
for a spread -- not an unpause, and not an order placed round the app.

### ONE CORRECT REFUSAL WAS MAILED AS A COLLAPSE, 2026-10-20

Monday's daily verification read "PROBLEM last look: refusal rate 100.0%
... 1 of 1 instrument-days blocked". Read off the box, the check was
right and the alarm was not. One name was considered all day: MPC, a
fresh long at 13:00 (engine 0.769, size 0.035, already
`high_volatility @risk_off`). From 14:17 to 14:57 the last look read it
flat, `below_min_size|high_volatility @risk_off`, on the 14:00 bar, and
**the engine's own book went to zero on MPC at 14:00** in every later run.
The check reached the engine's verdict an hour early, which is its job --
not a repeat of 2026-10-08, where the two disagreed about a regime.

The fault was the verdict: a rate on a sample of one, under a project rule
that a number below its floor makes no claim. **`daily.MIN_REFUSAL_SAMPLE
= 5`**: below it the figures stay in the detail and the finding is ok.
At five, a gate refusing three in ten reads above 60% about one day in
twenty; 2026-10-08's real fault was nine of nine and still fires. The
`not re-checked` branch reads a reason, not a rate, and is not floored.
M2110-M2112. **A cost, stated:** a collapse on a day with fewer than five
candidates is no longer flagged by the rate; the snapshots in
`persist.last_look` still record every fresh refusal 0.25 below the engine.

### THE WEEKEND WAS REPORTED AS A STALLED DEALER, 2026-10-19

The owner forwarded Monday's RED: "the account has not been examined for
3935 minutes". Read off the box, false. The last pass of Friday ran at
19:55; the monitor looked at 13:30:24 on Monday, twenty-four seconds after
the bell, before the first pass of the session (13:32) could run. Every
pass since has run on its five-minute timer.

`check_dealing_liveness` measured the gap in WALL-CLOCK minutes, so every
weekend and every overnight read as a stall the moment the market opened:
a weekly alarm clock. The lake and scheduler checks were moved to trading
time weeks ago and this one was left behind. It now counts **open-market
minutes** (`trading_days_between` x the session length); a dealer that
stalls mid-session accrues them one for one, so the 2026-09-09 fault is
caught exactly as before. The message says "minutes of open market" and
the details carry both figures.

**A second fault, found by a surviving mutation rather than by reading.**
The first version measured through `trading_age_days`, whose fallback on
an unreadable calendar is CALENDAR DAYS -- multiplied by a 6.5-hour session
that reads a two-hour stall as about 32 minutes, the unsafe direction. It
now calls the calendar directly and falls back to the wall clock, which
over-reports. M2100-M2103. One existing test compared two passes stamped
before the bell; in open-market time those are equally old, so its stamps
moved inside the session.

### A RUN IN PROGRESS WAS REPORTED AS A RUN THAT DIED, 2026-10-15

The owner forwarded a RED: "The last run started and never completed."
Read off the box, it was false. The analysis run 20261015T191633Z started
at 19:16:31 and finished at 19:16:45; the monitor read the state at
19:16:42, saw a start with no success after it, and called it dead. Every
other monitor check that day was green, and the box was healthy
throughout.

`compute_scheduler_status` -- the one owner, read by the mail and the
dashboard alike -- had no allowance for a run still going. A run takes
15-30 seconds and the monitor looks every thirty minutes, so about one
check in sixty would land inside one: a false alarm on a schedule.
**`MonitoringThresholds.run_overrun_minutes = 10`**: within it a start
with no success is `RUNNING`, past it a run that died. Ten minutes is
twenty times the slowest run and still catches a wedge like 2026-09-11's
fifty minutes inside one monitoring cycle. A recorded error is never
excused by being recent. M2090-M2093.

### HOLDING FOR DAYS LOSES LESS, AND IS NOT AN EDGE, 2026-10-13

Read the same evening, against the registration below, unchanged. 822
sessions, account-faithful, on repaired prices -- the repair moved the
shipped baseline from -0.527% to -0.528% a day, nothing:

    arm                  net/day    t     H1      H2     gross    cost   financing  vs A    t
    A  flatten (shipped) -0.528  -7.88  -0.513  -0.543  -0.086  -0.442
    B  carry, no stop    -0.299  -2.78  -0.241  -0.358  -0.071  -0.228   -0.013   +0.228 +2.31
    B3 carry, stop 3d    -0.295  -2.65  -0.271  -0.319  -0.048  -0.247   -0.013   +0.233 +2.34
    B5 carry, stop 5d    -0.341  -3.20  -0.291  -0.392  -0.109  -0.232   -0.013   +0.186 +1.91

    by year, net    A  2023 -47.6%  2024 -72.9%  2025 -78.6%  2026 -63.7%
                    B  2023  -2.0%  2024 -53.4%  2025 -64.8%  2026 -64.4%

**The middle branch: holding loses less than day trading, at t 2.3 and in
both halves, and is not an edge.** It halves the cost -- 0.442% a session
to 0.228% -- because a position held for days pays one round trip instead
of one a day, and Capital's overnight financing adds only 0.013% a
session. What it does not change is the gross, -0.086% against -0.071%:
the signal is no better at calling the side over days than over hours.
2023 is the one year B's gross was positive (+0.245% a session), and it is
net -2.0% there; every year since is a heavy loss either way.

So the overnight costs this file feared are small, the spread saved is
large, and neither matters while the side is a coin flip. Nothing is
unpaused on it, as registered.

### CAPITAL'S HISTORY WAS NOT ALWAYS SPLIT-ADJUSTED, 2026-10-13

Found by running a community "data scrub" checklist against the lake, on
the owner's question whether Claude Code skills had anything to add. The
skills themselves add nothing this project does not already do more
strictly; this one check found a real fault. The daily store (yfinance)
is clean. Capital's hourly bars, which the engine and the backtest trade
on, carried seven:

    PANW  2023-01-03..2024-12-13  at 2.0x  the 2-for-1 split left unadjusted
    AVGO  2024-07-15 13:00        at 0.1x  one bar, on its 10-for-1 split day
    NOW   2025-12-10              at 0.6x  one whole session, the days either side right
    MMM   2023-01..2024-03-28     at 1.2x  the Solventum spin-off unadjusted
    GE    2023-01-03 and to 2024-04-01     the GE HealthCare and Vernova spin-offs
    DHR   2023-01..2023-09-29     at 1.13x the Veralto spin-off unadjusted

A trend follower reads each as a crash that never happened -- moving
averages, breakout bands and volatility for weeks -- and because the
volatility and correlation regimes are market-level, it leaked into every
name in the panel.

**`ingestion.price_repair`, applied in `DataRepository.load_market`**
beside the session filter, so every caller gets repaired bars and the raw
store is untouched. Wherever the ratio of Capital's session close to the
daily store JUMPS by more than 10%, everything older is rescaled by it;
the newest bars never move. A day with no daily reference yet -- a split
today -- is reported `unverified` and left alone.
`monitoring.check_price_repairs` warns on an unverified jump in the last
fortnight and notes recent repairs. Ten mutations checked (M2070-M2079).

**My first version was wrong, and real data caught it, not the tests.**
It compared every stretch with the newest level, and the daily store is
dividend-adjusted, so for PFE, VZ, UPS and CMCSA the ratio drifts about 3%
a year: it rescaled their WHOLE history, newest bars included, by about
0.88 -- which would have put the lake 12% away from every live quote and
faked a jump in the last look. Only jumps are corrected now, and a test
holds the drift.

**Every backtest figure in this file was taken on unrepaired prices.**
Seven names in about a hundred over 3.6 years cannot plausibly turn a
book losing 0.53% a day; the repaired baseline is re-measured below
rather than assumed.

### DAY TRADING OR HOLDING FOR DAYS? PRE-REGISTERED, 2026-10-13

The owner's question: is flattening every evening the right horizon, or
should the book hold for several days, overnight costs included? The
signal's inputs describe trends of days to weeks -- 20/100-bar crossover,
55-bar breakout, 21-bar momentum, about 3 to 14 sessions -- while the
account holds about five hours, which 2026-09-26 recorded as a horizon
mismatch. Every earlier answer is unusable as a verdict: the flatten-vs-
carry arms of 2026-09-14 ran on a harness that did not reproduce the live
engine, and the six-month holding screen of 2026-09-26 charged no spread
or financing and held a fixed side. Written down before any run.

    run       the account-faithful backtest, as the weather-vane test,
              2023-07-03 to 2026-10-09, ON REPAIRED PRICES (the split
              repair of the same day), Capital's spreads and its overnight
              long and short rates per instrument
    A         as shipped: flatten every evening, time stop 0.29 days
    PRIMARY B carry: no evening flatten, NO time stop -- a position lives
              until its signal exits, which is what a trend follower's
              horizon is
    secondary B3, B5: carry with the time stop at 3 and 5 days. Reported,
              deciding nothing

    B net positive at t >= 2 over sessions, both halves positive
        -> holding has an edge: a configuration for the owner to put on
           the demo account, measured through the engine first
    B beats A, paired by session, at t >= 2, both halves, but B net is
      not positive at t >= 2
        -> holding loses less than day trading; not an edge, and nothing
           is unpaused on it
    otherwise
        -> day trading stays the least bad horizon, and the question is
           closed on this signal

**Stated in advance.** Carrying adds overnight financing (an equity long
costs about 8% a year at Capital) and gap risk, which this file's older
work found to carry most tail losses; it removes about half the spread
per day held, since a position held two days pays one round trip instead
of two. Which wins is the question.

### NO WEATHER VANE: THE BOOK LOSES ON EVERY KIND OF DAY, 2026-10-13

Read the same evening, against the registration below, unchanged. 822
sessions, 2023-07-03 to 2026-10-09, 171 universe segments; the whole book
reproduces the recorded baseline (-0.527%/day against -0.52%):

    whole book            net -0.527%/day t -7.87   gross -0.085% t -1.28
                          cost -0.442%/day          days gross > 0: 46.1%

    PRIMARY, own gross over the previous 10 sessions > 0
      traded 326 days     net -0.606% t -5.46  gross -0.159%  H1 -0.676 H2 -0.536
      skipped             net -0.471%          gross -0.032%
      beats 16.1% of random same-size day sets      -> DOES NOT PASS

    secondary, above / below each reading's trailing 60-session median
                               above: net    gross     below: net    gross
      market trendiness        -0.576%   -0.116%       -0.444%   -0.035%
      VIX, previous close      -0.635%   -0.207%       -0.394%   +0.047%
      dispersion               -0.537%   -0.106%       -0.482%   -0.044%
      |opening move|           -0.512%   -0.072%       -0.510%   -0.080%

**The "otherwise" branch: the good days cannot be told apart in advance
from this data.** The primary points the WRONG way -- days after a good
fortnight did worse than days after a bad one, below five draws in six of
random selection -- and that inversion is a cut nobody registered, so it
decides nothing either. No side of any reading is net positive; the best
cell anywhere, calm-VIX days at +0.047% gross, is a tenth of the 0.442% a
day the book pays in cost.

**What it says that is new.** A filter selects days and the book's problem
is not on any particular kind of day: it pays about 0.44% of equity a
session in cost against a gross that is near zero whatever the weather.
Sitting out half the days would halve the loss and leave the sign.

`research/day_filter.py`, eight mutations checked (M2060-M2067), each a
reading that sees the day it decides or a day sized on its own close.

### A WEATHER VANE: CAN THE GOOD DAYS BE SEEN COMING? PRE-REGISTERED, 2026-10-13

The owner's idea: the book loses when the market does not do what the
strategy expects, so is there a reading, known before the session, that
says which days to trade and which to sit out? The account's own record
says good and bad spells exist -- shorts made about +200 while the market
fell on 2026-09-08 to 09-17 and the book lost on both sides once it went
flat -- and every earlier test found the warning signs arrive after the
event. Written down before any run.

**What a filter can and cannot do.** It selects days; it cannot create an
edge. The faithful backtest loses BEFORE cost in every year, so a filter
passes only if it finds a subset of days, knowable in advance, that wins
by more than the spread. And any rule that trades less loses less, so it
is judged against picking the same number of days at random.

    run        `replay.history_segments` + `run_segments`, the account-
               faithful backtest that reproduces the live engine's entries,
               2023-07-03 to 2026-10-09, weekly re-screens, shipped config
    per day    net return (chained equity), and gross (intraday + gap) and
               cost (spread, slippage, financing, fx) as fractions of the
               previous day's equity, from the engine's own pnl frame
    decision   yes or no per session, from data complete before the first
               bar the account can open on (the 10:00 New York bar)

    PRIMARY    trade only when the book's own GROSS return over the
               previous 10 sessions summed above zero -- "it has been
               working lately". Nothing else is primary.
    secondary  reported, deciding nothing, each read as above against
               below its own trailing 60-session median:
                 market trendiness, efficiency ratio of the equal-weighted
                   candidates over the previous 5 sessions' hourly closes
                 VIX at the previous close (VIXCLS)
                 cross-sectional dispersion of the candidates' previous
                   session returns
                 the equal-weighted market's move from the previous close
                   to the 10:00 New York bar's open, in absolute size

    pass       traded days net positive at t >= 2, positive in both
               chronological halves of the traded days, AND their mean
               net beats at least 95% of 10,000 random draws of the same
               number of days -> build it as an engine setting and
               measure it through the engine before anything is adopted
    otherwise  the good days cannot be told apart in advance from this
               data, and the idea is closed on it

**Stated in advance.** The daily returns of a book that flattens every
evening are close to independent of each other, which is what makes
selecting days from one run fair; it is still a screen, so a pass buys an
engine build, not an adoption. Headlines and client sentiment are NOT
used: they have been recorded point-in-time only since 2026-09-27 and
09-28, about twelve sessions.

### THE DAILY MAIL'S "PROBLEM" WAS THE PAUSE; FRIDAY'S WAS REAL AND UNSEEN, 2026-10-11

The owner forwarded three daily verifications (10-08, 10-09, 10-10), each
reading "PROBLEM: refusal rate 100.0% against 20.7%... 20 of 20". Read
against the order store, the alarm was three faults in the check and it
missed the one real fault of the week.

**1. Under the pause the rate was 100% by construction.** `refusal_summary`
counts opened plus last-look-refused names. Since 2026-10-01 nothing
opens: a name the last look APPROVES is refused by the pause, and was
counted as neither. A pause refusal of a fresh open is now counted as the
gate clearing it (`orders.PAUSED_REASON`, one owner, written by the
bridge).

**2. The mail read seven days, not its own day.** So Saturday's mail
repeated the week, and three mails carried one figure. `_check_refusals`
now reads the day it names. Doing so exposed a third fault:
`refusal_summary`'s window was a START compared as TEXT -- the store writes
"2026-10-08 19:42", the cutoff read "2026-10-08T00:00", a space sorts
before "T", so a one-day window dropped every row of its own day. Now a
window with both ends, compared as times. The quoted "20.7%" -- a 0.35-gate
figure this file forbids against the 0.75 gate -- is gone from the message.

    re-run on the real record   10-06 ok 0/2   10-07 ok 0/7   10-08 PROBLEM 9/9
                                10-09 ok, nothing considered

**3. Friday 2026-10-09: every market unpriced, all day, silently.** 681
refusals, every one "no price". The dealing list was the 50 traded names
plus DIS, and **Capital answers HTTP 400 to `/markets?epics=` naming more
than 50** (measured: 50 priced, 51 none). `fetch_market_details` put the
error in each market's field and logged nothing. Harmless only because the
account is paused and flat: **a position held that day could not have been
closed.** Now batched at `MAX_EPICS_PER_REQUEST = 50`, a failed batch no
longer takes the others with it, and failures are logged. M2020-M2021.

**EXPLAINED THE SAME DAY: the last look is a second implementation of the
engine's configuration, and on Thursday the two disagreed.** Replayed from
the plan rows' own prices with the lake cut at each moment (Wednesday
reproduced to 0.01, Thursday's 0.000 exactly):

    COP, 2026-10-08 14:00   engine's own run          live re-check
    correlation regime      diversified               BREAKDOWN
    labour overlay          not applied               labor_risk_off
    result                  long 0.83                 flat 0.000, below_min_size

`livecheck.reevaluate` builds its own `BacktestConfig`: its panel is the
handful of CANDIDATES rather than the traded universe -- six energy-heavy
longs, which move together, so the market-level correlation regime reads
breakdown -- and it does not take `for_live_intent`'s macro dating, so a
labour cut the engine's live run does not apply is applied here. Stacked,
every size fell under the minimum and read flat. **My first explanation,
the panel alone, was wrong**: a replay on the full universe was also flat,
and a first replay that read the lake to TODAY rather than to the moment
gave a confident answer about the wrong bar. Both retracted.

**This is "one engine" broken inside the safety check, and it is the fix
owed before anything is unpaused**: the last look should take the engine's
own live configuration and universe and differ only by the provisional bar.

**FIXED 2026-10-11.** `livecheck.engine_check_config` is `_backtest_config`
then `for_live_intent` -- the two calls that configure the run the dealer
reads -- changed in exactly three fields: no `end` (it reads the bar in
progress), `hold_across_session_open` off, `breakout_band_lag` 2. The panel
is the traded universe, and the dealer now passes a quote for every priced
market rather than the candidates alone. Replayed on the box:

    2026-10-08 14:15   engine   old check   new check
    COP                0.841    flat 0.000  long 0.805
    MPC                0.887    flat 0.000  long 0.899
    XOM                0.766    flat 0.000  long 0.758
    (all six agree; 2026-10-07 unchanged, within 0.01 of the engine)

3.9s and 340MB a check. `tests/test_last_look_uses_the_engine.py` asserts
the configuration equals the engine's but for the three stated fields;
M2040-M2043 (regime, window, universe, an unstated signal difference).

**Snapshots from 2026-10-11.** `persist.last_look` keeps one row whenever a
FRESH entry is refused at least 0.25 below the engine (chases excluded): the
moment, every price used, every reading with its new `reason` and `regime`,
and the names. With the lake that is a full replay. M2030-M2034.

**Also seen, and FIXED 2026-10-12:** a stale-decision refusal was written as
"within the opening window" -- 114 rows on 2026-10-08 alone, mid-session --
the borrowing the 2026-09-25 split was meant to end. The dealer now hands
`decision_stale` to `plan_orders`, which writes
`bridge.STALE_DECISION_REASON`; the label decides nothing, and the replay
still groups it with the clock refusals, as it always had. M2050-M2052.

**Thursday 2026-10-08 as first written, before the replay.** 84 fresh (age 0) refusals,
"no longer a signal": the engine opened nine names long at ~0.84 and the
live re-check read exactly 0.000 on every one, every pass. Wednesday's
fresh decisions agreed to two decimals (COP 0.774 against 0.768), and
Monday's too. All nine were longs, which fits the live recompute's
market-level regime flipping to one that blocks longs -- a hypothesis, not
a measurement: `livequotes` keeps only `latest.json`, so the day cannot be
replayed. It cost nothing while paused. **If it recurs, it must be caught
live**, before anything is unpaused.

Mutations M2010-M2014 for the summary and the mail.

### THE CRYPTO TREND IS THE WINNERS, NOT THE RULE, 2026-10-01

Both checks below, read the same night, unchanged.

**Check 1 FAILS.** Eleven of the twelve 2018 coins had history (MIOTA
none). Equal-weighted, 2018-01 to 2026-08, at Capital's own spreads --
50bp on most, 100bp on TRX and DASH, 500bp on NEO and XMR:

    book        CAGR +1.2%  maxDD -19.9%  net +0.41bp/day t +0.53 (H1 +1.32, H2 -0.48)
                gross +1.50bp t +1.92 (H1 +1.77, H2 +0.98)   years up 4 of 9
    per coin    net t above 2: ADA alone (+2.33); TRX +1.19; every other
                coin between -1.18 and +0.53

Before costs the rule shows a small, consistent lean (gross t 1.9, both
halves positive), and Capital's alt-coin spreads take nearly all of it.
After them it is nothing. **So the BTC/ETH figure is a property of the two
coins that boomed, not of the rule** -- on coins picked before anyone knew
which would survive, most of which then fell 80-99%, trend following made
about 1% a year.

**Check 2 PASSES: the engine is not the artefact.** An independent
calculation of the same three votes from the closes agrees with the
engine's side on 99.9% (BTC) and 100% (ETH) of held days, with net returns
of the same sign (BTC +11.4bp/day at t 2.67 on a unit position, the engine
+7.3bp at its volatility-target size). The share-CFD backtests failed this
way; this one does not.

**Spot, long or flat (side arm, decides nothing):** BTC and ETH, no
financing, 0.25% a side: +24.0% a year, maxDD -34.3%, t +4.05 -- but H2
(2021-2026) t +1.19, and flat in 2018 (0.0%). The same shape as the CFD
version: strong while the two coins boomed, not significant since.

**Where this leaves crypto.** Every version is strong in 2015-2020 and
insignificant in 2021-2026, and the rule does not carry to coins chosen
without hindsight. Nothing here supports trading it.

`SignalConfig.allow_short` (default True) added for the spot arm,
M1972-M1973 checked. `research/crypto_checks.py` holds both checks.

### IS THE CRYPTO TREND REAL? TWO CHECKS, PRE-REGISTERED, 2026-10-01

The owner asked how certain the crypto result is. Concentration, already
read: without its best 3 years t falls to 1.95, without its best 50 days
(1.2%) it is -3.1% a year. So it rests on a few runs, in two coins chosen
in 2026 for having boomed. Two checks, written before either is run. They
are about hindsight and about the engine; neither can adopt anything.

**1. Coins chosen without hindsight.** The largest by market value at the
start of 2018, before anyone knew which would survive, excluding BTC and
ETH: XRP BCH ADA LTC XEM XLM MIOTA TRX DASH NEO EOS XMR -- every one with
yfinance daily history, 2018-01-01 to 2026-08-26 (a start on a crash,
which is the point). The same classic rule, one coin per run, equal-
weighted. Cost: Capital's quote where it lists the coin, otherwise three
times BTC's spread and BTC's overnight rates.

    net positive at t >= 2 and both halves positive -> trend works in crypto
                                                       beyond the winners
    otherwise                                       -> the BTC/ETH result is
                                                       the winners, not the
                                                       rule

**2. The engine against a calculation it did not make.** The same three
votes computed directly from BTC's and ETH's closes, a unit position on
their sign from the next day, spread on each change, financing per night.
It passes if its side agrees with the engine's on at least 90% of held
days and its net return has the same sign; if not, the engine result is
treated as an artefact until explained.

**Side arm, deciding nothing: spot, long or flat.** The same rule taking
only the long side, with no overnight financing and a 0.25% fee each way,
on BTC and ETH -- what owning the coin on an exchange would have done.

### TREND FOLLOWING FAILS ON 21 MARKETS; CRYPTO IS THE EXCEPTION, 2026-10-01

Read the same evening, against the registration below, unchanged. Each
market held on 50-70% of days (crypto 20-40%), against 0-9% in the invalid
run, so this time the rule is the rule.

    book (equal-weighted)  CAGR    maxDD   net/day   t      H1 t    H2 t   gross t   years up
    PRIMARY, 21 markets   -1.4%   -42.2%  -0.52bp  -1.51  -0.15   -2.26   +1.12     5 of 22
      indices             -2.5%   -55.5%  -0.89bp  -1.51  -0.38   -1.92   +0.67     4 of 22
      commodities         +0.2%   -46.9%  +0.21bp  +0.28  +0.73   -0.39   +1.69    11 of 22
      currencies          -1.5%   -29.4%  -0.56bp  -1.97  -0.56   -2.65   -0.26     4 of 22
    crypto, BTC + ETH     +21.3%  -41.2%  +5.89bp  +3.48  +3.41   +1.13   +4.15     9 of 12

    primary gross by half   2005-2015 +0.82bp t +1.52    2016-2026 -0.05bp t -0.12
    primary net by year     2008 +12.9%  2009 +8.3%  -- and negative in 17 of the
                            other 20

**The "near zero" branch.** Gross is positive at t 1.1 and not
significant, and its whole contribution is 2005-2015 -- largely 2008-09,
the crisis years trend following is known for. Since 2016 it earns nothing
gross. Net loses about 2.3% a year to spread and overnight financing (an
index long at Capital costs ~8% a year to carry), so **this engine's trend
following on indices, commodities and currencies has no edge net of
Capital's costs over the last decade.** No single market reaches net t 2
positive; the best are crude and Brent (+1.1, +0.9).

**Crypto is the exception, and it is secondary, so it decides nothing.**
Read with what it is set against:

                     trend CAGR   trend maxDD   buy-and-hold CAGR   b&h maxDD
    BTC 2015-2026      +26.8%       -42.9%           +60.7%          -83.4%
    ETH 2017-2026       +9.9%       -48.5%           +26.3%          -94.0%

It earns less than holding and roughly halves the drawdown -- the textbook
trend-following trade-off, in an asset that rose about 250-fold. Its
second half (2021-2026) is t 1.13, not significant; BTC and ETH are the two
cryptocurrencies that survived and boomed, chosen in 2026; and crypto CFDs
are, as understood here, barred to UK retail accounts. Any further step on
it needs its own registration on data this run has not seen.

`SignalConfig.market_filters` (default True; M1970-M1971 checked) is the
one engine change, and moves no recorded figure.

### TREND FOLLOWING, RUN AS TREND FOLLOWING: PRE-REGISTERED, 2026-10-01

The corrected test, on the owner's go-ahead, fixing the three causes below
and nothing chosen from a result. Written before the run.

    calendar    each market in a RUN OF ITS OWN, on its own calendar, so no
                other country's holiday can blank a window; the book is the
                EQUAL-WEIGHTED mean of the markets' daily net returns
    overlays    off: `SignalConfig.market_filters = False` (new, default
                True) bypasses the regime, correlation and macro overlays
                together -- the textbook rule has none
    signal      the three components each reduced to the side it votes:
                20/100 crossover (already a side), 55-day breakout, and
                21-day momentum with `momentum_full_scale = 0.001`, so any
                move reads as its sign. A side whenever their mean is not
                zero -- `entry_confidence = exit_confidence = 0`
    unchanged   execution_lag 1, volatility-target and conviction sizing,
                the leverage and concentration caps, Capital's spread and
                overnight rates per market, no flatten, no time stop

    PRIMARY: the 21-market book, daily net return, t >= 2 over 2005-2026
    and positive in both halves (2005-2015, 2016-2026). Same branches as
    the registration below. Secondary, deciding nothing: each asset class's
    equal-weighted book, and crypto's (BTC, ETH, 2015 on).

**Seen before this was written**, and stated so it is weighed: the
invalid run's 0.35-gate arm (gross t +0.45) and its per-class arms (gross t
+0.03 to +0.86). None was on this rule; the settings above come from the
textbook form, not from those numbers.

### THE TREND TEST MEASURED A SIGNAL THAT WAS OFF 93% OF THE TIME, 2026-10-01

Run the same evening as registered below, and **its null is NOT evidence
about trend following**, because the shipped signal on daily bars is not a
trend follower. Recorded first so the numbers cannot travel without that.

    as registered   primary   net -1.40bp/day t -1.59, gross -0.47bp t -0.53
                    gate 0.35 net t -1.50, gross t +0.45
                    indices / commodities / currencies / crypto alone:
                    every gross t between +0.03 and +0.86
    held            0-9% of days per market at the 0.75 gate; S&P 500
                    signal FLAT on 93% of days, median confidence 0.000

**Three causes, each measured on the S&P 500 inside the index run:**

1. *The 20/100 crossover never computed.* Eight indices from five
   countries share one panel, the index is the union of their calendars,
   and each series is NaN on the others' holidays -- so almost every
   100-day window holds a NaN and the component is absent throughout.
   The mixed-session failure again, at daily scale. Strength fell back on
   breakout and momentum alone.
2. *The regime overlay vetoed longs.* `combined_regime` read risk_off 56%
   of the span and `contraction_blocks_equity_long` refused equity longs on
   top: `blocked_long|...|contraction_blocks_equity_long @risk_off` is among
   the commonest reasons on the S&P 500, in a twenty-year bull market.
3. *The gate and the momentum scale are hourly numbers.* Momentum saturates
   at a 10% move over 21 BARS -- three sessions on the hourly grid it was
   set for, a month here -- and 0.75 sits above what breakout-free
   strength can reach.

**What it measured, stated plainly:** an engine built and tuned for hourly
US shares, pointed at daily bars on other markets, refuses to hold them.
Whether trend following earns on these markets is **unanswered**.

### TREND FOLLOWING ON INDICES, COMMODITIES, CURRENCIES AND CRYPTO: PRE-REGISTERED, 2026-10-01

The owner's decision, after six routes to direction on US large caps at
hours all came back at a coin flip: change the market and the horizon.
Time-series trend following across asset classes over weeks to months is
the best-documented direction effect in finance, the engine is a
multi-asset trend follower, and Capital deals all of these. Written down
before any run.

    markets    the lake's daily store, 2005-01 to 2026-08-26: indices
               ^GSPC ^NDX ^DJI ^FTSE ^GDAXI ^FCHI ^STOXX50E ^N225;
               commodities GC=F CL=F BZ=F HG=F PL=F; currencies EURUSD
               GBPUSD USDJPY AUDUSD NZDUSD USDCAD USDCHF EURGBP
    crypto     BTC-USD and ETH-USD daily, in a RUN OF THEIR OWN -- a
               seven-day calendar joined to weekday markets breaks every
               rolling window, the mixed-session failure recorded before
    engine     execution.run_backtest, the shipped signal and sizing on
               daily bars (20/100 crossover, 55-day breakout, 21-day
               momentum, the 0.75 gate, the leverage and concentration
               caps), execution_lag 1. Removed because they are day-
               trading rules: the session flatten, the time stop, the
               opening and closing windows, the screen
    costs      each market's Capital spread as read at the run, and its
               Capital overnight long and short rates, per instrument

    PRIMARY: the 21 non-crypto markets. Daily return of the book, t >= 2
    over the span, positive in both halves (2005-2015, 2016-2026), after
    spread and financing
        pass                         -> a direction source at last: build
                                        it as its own account configuration,
                                        demo first, the owner's decision
        gross positive, net negative -> real, and Capital's carry eats it
        near zero                    -> this engine's trend following on
                                        these markets has no edge here

    secondary  entry gate 0.35; each asset class alone; the long and
               short sides apart; crypto alone (2015 on). Reported, and
               they decide nothing. Crypto CFDs are, as understood here,
               barred to UK retail accounts, so a crypto result is a
               demo result

**Biases stated in advance.** Index series carry no dividends where a CFD
long is credited them: pessimistic for longs by roughly 1.5-2% a year.
Continuous futures splice contract rolls into the price, roughly what a
futures-based CFD pays. Spreads read in the evening are wider than in
session: pessimistic. Twenty-one years is several regimes, which is the
point of the horizon change.

### IT CANNOT: THE LAST HOUR'S MINUTES DO NOT CALL THE NEXT ONE TO FOUR, 2026-10-01

Read the same evening, against the registration below, unchanged. 119
sessions held, 89 scored after the warm-up, 66 names, decisions at
11:00-14:00 New York on each day's loudest fifth:

    horizon  calls  |move|   arm               hit     gross    t      net     t
    1h       4,628  0.57%    PRIMARY          49.6%  -0.015  -0.77  -0.149  -7.44
                             shuffled labels  49.4%  -0.008  -0.36
                             last-hour sign   49.2%  +0.012  +0.63
    2h       3,471  0.81%    PRIMARY          49.8%  +0.007  +0.21  -0.126  -3.59
                             W = 20           50.9%  +0.057  +1.64  -0.076  -2.20
                             shuffled labels  49.4%  -0.022  -0.55
    close    4,628  0.81%    PRIMARY          47.9%  -0.030  -0.73  -0.159  -3.80
                             shuffled labels  49.7%  -0.020  -0.42

    (% a call; median round trip 0.11-0.12%; gradient boosting 48.2-50.4%
    hit, no gross t above +0.08 on any horizon)

**The "near zero" branch, at every horizon.** The primary model is a coin
flip at one hour, two hours and the close, and no better than the same
model fitted to shuffled labels. The best reading anywhere -- W = 20 at two
hours, +0.057% gross at t 1.64, both halves positive -- is a secondary arm
that decides nothing, is half the round trip, and is one of fifteen
arm-horizon readings, which is what chance produces at the top of fifteen.
**The shape inside the last hour -- acceleration, tick surges, spread
widening, position against the hour's mean -- carries no direction for
the next one to four**, on Capital's minute bars over one regime of about
six months.

**Blocking the wrong calls, a SCREEN the same evening** on the owner's
question, post hoc and so adoptable on nothing. Conviction (distance of
the model's probability from 0.5) does not sort: the most confident fifth
hit 50.4% / 46.7% / 46.8% at 1h / 2h / close, no better than the least.
A second model, refitted each session on the first's previous 20 sessions
of out-of-sample calls, separated nothing at 1h (kept 50.8%, blocked
50.4%) or 2h (52.0% against 50.7%). **At the close it did**: kept 50.3%
and +0.102% gross, blocked 46.9% and -0.074%, its top third 51.8% and
+0.001% net (t -0.41) -- breakeven at best, one horizon of three, and the
only sessions that could test it fresh are ones not yet traded. A lead for
a forward registration, not a result.

`research/minute_direction.py`, three mutations checked (M1960-M1962):
the decision minute read as the last close, a lookback reaching forward
across a missing minute, and a window ending at the decision.

### THE LAST HOUR IN MINUTES, AGAINST THE NEXT ONE TO FOUR: PRE-REGISTERED, 2026-10-01

The owner's next question: with the last hour of live data from Capital,
can a model call direction over the next 1-4 hours? Every hourly test so
far read a bar's OUTCOME -- the last hour's return, the day so far -- and
none reached t = 1. What has never been read is the SHAPE inside the hour,
which only minute bars carry: acceleration, tick-activity surges, spread
widening, price against the hour's activity-weighted mean. That is the
closest thing to order flow in Capital's data. Written down before any
model was trained.

**The bar rises as the horizon shrinks**, because the spread does not. At
a ~0.13% round trip: about 63% right at one hour, 59% at two, 54-55% to
the close.

    data       capital_1m, the 66 names held, 2026-03-16 to 2026-09-30,
               ~140 sessions; bid, ask, spread and tick count per minute
    decisions  11:00, 12:00, 13:00 and 14:00 New York, each session
    predicted  each day's loudest fifth of the 66 by trailing 20-session
               volatility of minute returns to the previous close
    horizons   1 hour, 2 hours (not from 14:00), and to the 15:00 bar --
               the open of the minute at each end, a model per horizon
    features   only minutes stamped BEFORE the decision: returns over 5,
               15 and 60 minutes and the day so far, the overnight gap,
               acceleration, position in the 60-minute range, distance from
               the 60-minute tick-weighted mean, tick activity against its
               own last 15 minutes and against the name's usual for that
               hour, spread now against the day's, realised volatility
               over the hour and the day, the equal-weighted market's
               60-minute and day moves and the name's net of them, the hour
    training   all 66 names, all four decision times, previous W completed
               sessions only, refitted every session; W = 10, logistic
    secondary  W = 20; gradient boosting. Reported, decide nothing
    controls   shuffled labels; the sign of the last 60 minutes alone
    cost       each end's own quoted spread_bp, per call

    any horizon: net positive at t >= 2.4 across sessions (three horizons,
    so the bar is raised for the multiple looks), both halves positive,
    AND market-neutral gross positive -> a real direction source at that
    horizon: build it into the engine and measure it through the harness
    gross positive, net negative         -> real and not tradeable
    near zero                            -> the last hour's minutes do not
                                            call the next one to four

**About 110 sessions after warm-up is one regime**, and is stated here so
it cannot be discovered afterwards. Each half is about two and a half
months.

### IT CANNOT: A MODEL RETRAINED DAILY CALLS LOUD NAMES AT 49.5%, 2026-10-01

Read the same afternoon, against the registration below, unchanged.
17,378 out-of-sample calls on 871 sessions, 2023-03 to 2026-09-29, the
model refitted every session on the previous ten:

    arm                       hit     gross     t     net      t    neutral   t
    PRIMARY  W=10 logistic   49.5%  -0.018%  -0.59  -0.180%  -5.90  -0.018  -0.87
    W=5                      49.1%  -0.021%  -0.65  -0.183%  -5.59  -0.023  -1.06
    W=20                     49.8%  -0.002%  -0.05  -0.164%  -5.10  -0.008  -0.39
    loud-only training       50.5%  +0.015%  +0.43  -0.148%  -4.39  +0.010  +0.46
    gradient boosting        49.3%  -0.021%  -0.72  -0.183%  -6.20  -0.011  -0.56
    CONTROL shuffled labels  50.3%  +0.008%  +0.25  -0.154%  -4.79  +0.006  +0.29
    CONTROL 5-day momentum   50.1%  -0.014%  -0.51  -0.176%  -6.27  -0.010  -0.53

    median round trip 0.125%; primary net by year 2023 -0.24  2024 -0.18
    2025 -0.25  2026 -0.01 (% a call)

**The "near zero" branch.** The primary is a coin flip in both halves and
scores slightly BELOW the same model trained on shuffled labels; no arm,
window or model clears a single t of 1 gross. With a standard error near
0.4pp on the hit rate, a 54% model would have stood out by ten standard
errors and none is within one of 50%. **Whatever pattern is working this
fortnight does not carry into the next session's direction**, from any of
these inputs -- the fifth independent route to the same answer, after the
engine's inputs, headline sentiment, Claude on filings and Claude on the
whole picture. Not a statement about ML; a statement about what hourly
mid-prices and daily volume contain about the next five hours.

`research/rolling_direction.py`, four mutations checked (M1950-M1953):
the bar in progress at 10:00, today's own volatility, today in its own
training window, and an inert fit. scikit-learn was installed to /tmp on
the box for the boosting arm and is not a project dependency.

### A MODEL RETRAINED DAILY ON THE LAST TWO WEEKS: PRE-REGISTERED, 2026-10-01

The owner's pushback, and it is right that this has not been tested: the
book needs a side for hours, not a forecast for months, so a model can be
retrained every day on only the most recent sessions and follow whatever
is working NOW. The one direction model fitted here (20 months, 320,948
rows, -0.009 against a permutation floor of +0.001) was a single fit over
the whole span. Written down before any model was trained.

**The bar is the spread, not 50%.** A call right with probability p on a
name moving m earns about (2p - 1) x m less the round trip. Loud names
move about 1.5% from 10:00 to the close against 0.13-0.25% of cost, so
the hit rate needed is about 54-58%. 900 sessions x 20 loud names is
about 18,000 out-of-sample calls, a standard error near 0.4pp: such a
rate would show.

**The test, `research.rolling_direction`:**

    days       every session in the lake, 2023 to 2026-09-29
    predicted  each day's loudest fifth of the 100 candidates by trailing
               20-session realised volatility to the previous close (the
               same definition as the Sonnet test)
    target     sign of the move from the 10:00 New York bar's open to the
               last bar's open
    features   only what is complete by 10:00: the name's pre-market and
               overnight move, its last hour, its 1/5/10-session returns,
               position in its 10-session range, previous session's
               shape and last hour, yesterday's relative volume, its
               volatility, and the equal-weighted market's pre-market and
               1/5-session moves, and the name's moves net of the market
    training   ALL candidates over the previous W completed sessions only,
               refitted every day
    primary    W = 10, L2 logistic regression; side = the predicted sign
    secondary  W = 5 and 20; gradient boosting at W = 10; training on loud
               names only. Reported, and they decide nothing
    controls   the same model on labels shuffled within each training
               window; the five-session momentum sign alone

    net positive, t >= 2 across sessions, both halves positive, AND the
    market-neutral gross positive     -> a real direction source: build it
                                         into the engine and measure it
                                         through the harness
    gross positive, net negative      -> real and not tradeable
    near zero                         -> a model retrained on the last
                                         fortnight cannot call the side
                                         from these inputs

Market-neutral is required because the candidates were chosen in 2026, so
a model that learns "long" scores the survivors' drift; the equal-weighted
market's own 10:00-to-close move is taken off for that reading. Net is
against each bar's measured spread_bp, as in every recent test.

### THE ACCOUNT IS PAUSED: NOTHING OPENS, EVERYTHING CAN CLOSE, 2026-10-01

On the owner's decision, after a -107 GBP session on top of ten sessions
that closed -20.37 on 68 trades: "we know this is a losing strategy, so no
point continuing with it." And the reason it is a stop rather than a
shrug: **the demo balance cannot be reset**, so once it is gone so is the
venue this research runs on. It is treated as money that runs out.

**`strategy.opens_paused = true`.** `plan_orders` refuses every open and
every resize that GROWS a position, as `opening is paused`. Closes,
shrinking resizes and the flatten pass untouched -- a pause that could
stop a close would be the 2026-09-10 halt that blocked its own remedy.
Applied after the loop, so the engine and the last look still form and
record every intent: the record goes on saying what the strategy would
have done, which is the only evidence a paused account can produce. Data
collection (headlines, labels, client sentiment, minute bars) is
untouched. Five mutations checked (M1940-M1945).

**A reversed book was asked about first and does worse.** Priced from the
account's own 118 completed trips, each still paying its spread: actual
-31.77 USD, reversed -848.31. Before spread the engine's side was +408 --
slightly right, not wrong -- and a reversal pays the spread too, so it
turns a small gain into a loss and adds the bill. The day that prompted
it (1 Oct, six shorts and one long opened at 14:19 into a rising market)
would have won reversed, by about 41 GBP: one market bet, not seven calls.

**RETRACTED 2026-10-02: "-31.77", "-848.31", "+408" and "slightly right".**
Those were read through `completed_trips` while it mis-paired SPGI (see
the entry on trip pairing): a leg opened 2026-09-10 was paired with a
2026-09-29 close for a phantom +176.43, and the trips around it shifted
with it. Re-read with the pairing fixed, the same 118 trips: actual
-260.46, reversed -637.05, gross before spread **+188.30**; with
2026-10-01's eight added, gross is **-30.25** -- a coin flip, not slightly
right. Reversing still loses every cut (-460.19 against -520.70 as traded,
whole record), so the conclusion stands and the reason for it is now the
right one: the book loses the spread, on a side that is right about half
the time.

**Unpaused only by putting a strategy that has passed a pre-registered
test on the account.** Nothing measured qualifies today.

### SMALLER NAMES ON CAPITAL: WHAT A SPREAD READING MUST SHOW, 2026-10-01

The lead: Lopez-Lira & Tang find a language model's read of news calls
next-day returns, more strongly the smaller the company. Our 100
candidates are almost all above $50bn. Capital lists 617 US share CFDs;
by yfinance market cap on 2026-09-30, 123 are under $2bn and 156 are
$2-10bn, all at 20% margin with shorting allowed. **Their spreads are not
yet known**: the read on 2026-09-30 was taken at 21:12 UTC, after the
close, when even our own names showed 37bp against about 7bp in session.

**Fixed before the in-session read (one-off, 2026-10-01 15:00 UTC,
read-only, written to /tmp on the box):**

    bands      under $300m  excluded whatever the spread
               $300m-$2bn   small
               $2bn-$10bn   mid
    measure    median round-trip spread, (offer-bid)/mid, per band,
               TRADEABLE names only
    pass mark  median under 15bp -> that band is worth a pre-registered
               news test; at or above 30bp -> the lead is closed for that
               band at Capital's prices; between -> reported, no build

Today's caps are fine for a cost reading. **A backtest may not use them**
-- banding by today's size picks names by how they turned out. Any test
bands each name by its size ON THE DAY, from shares outstanding in its
EDGAR filings (dated by filing) times the lake's price. Built only if a
band passes; no market-cap series is recorded meanwhile.

**THE READING, 2026-10-01 15:00 UTC: BOTH BANDS FAIL.** Median round trip,
TRADEABLE names, against the pass marks above:

    band             n   median    p25    p75   names under 15bp
    under $300m     21   144.7bp  101.3  181.3    0   (excluded anyway)
    $300m-$2bn     102    65.8bp   50.3   94.2    0   -> closed
    $2bn-$10bn     156    50.5bp   39.3   61.1    0   -> closed
    $10bn-$50bn    125    36.4bp
    over $50bn     159    25.7bp
    our candidates  78    25.3bp

**The small-cap news lead is closed at Capital's prices.** One caveat,
stated rather than used: our own candidates read 25.3bp, well above the
~7-20bp recorded on earlier days, so spreads were wide across the board
at that moment. Halving every band would still leave small caps above
30bp and mid caps in the no-build middle, so no branch changes.

### IT CANNOT: SONNET 5 CALLS THE SIDE OF A LOUD NAME AT 50.3%, 2026-09-30

Read the same evening, against the registration below, unchanged. 300
loud name-days, 62 sessions, 2026-07-01 to 2026-09-29, one request each,
$4.38 in all:

                                  mean/trade    t      H1       H2
    Sonnet's side, gross          -0.010%    -0.08   -0.001%  -0.019%
    Sonnet's side, net            -0.135%    -1.11   -0.126%  -0.145%
    hit rate 50.3%    long 35% of calls

    more confident (262)   net -0.188%  t -1.23
    less confident  (38)   net +0.038%  t +0.14
    engine alone (control, 158 name-days)   net -0.273%  t -1.72
    Sonnet agreed with the engine on 77% of those

**The "near zero" branch: given everything knowable at 10:00, Claude Sonnet
5 cannot say which way a loud name goes by the last bar.** Gross is zero to
two decimal places in both halves and the hit rate is a coin's. Its
confidence does not sort outcomes -- the more confident calls did slightly
worse -- and the split came out 262 against 38 because most answers sat on
the same value and ties went to "more confident"; neither reading supports
it. It mostly followed the engine's side, and lost a little less than the
engine alone, inside the noise.

**What it adds to the record.** The fourth independent route to one answer
in two days: the engine's inputs (2026-09-26), headline sentiment on a
leaking backfill (2026-09-27), Claude reading company filings (the filing
test), and now Claude reading the whole picture. Every direction reading
available from free data, whether by rule or by a language model, sits at
a coin flip over these hours on these names. Its reasons read well --
fading pre-market spikes, following strong trends -- which is the warning
this test was designed around: a persuasive rationale is not a forecast.

**Limits, stated.** One regime of about three months, as registered, and
no headlines (none have a clean history). The price, engine, market and
filing inputs are all in; the result is about those.

### CAN CLAUDE CALL THE SIDE OF A LOUD NAME? PRE-REGISTERED, 2026-09-30

The owner's framing, which is the project's whole open question in one
line: "we're trying to determine direction on trades we know will have
large movements." Picking the movers works; the side does not. So the test
is not "approve or reject the engine's trades" but: **given the loudest
names, and everything knowable at 10:00 New York, can Claude Sonnet 5 say
which way they go?** Written down before any review was requested.

**The window is 2026-07-01 to 2026-09-29, because of hindsight.** The
Models API gives Sonnet 5's release date as 2026-06-29; nothing after it can
be in its training data. About 63 sessions -- one regime, and each half of
the split is about six weeks, which is thin and is stated here so it cannot
be discovered afterwards.

**The sample.** Each session, the loudest fifth of the 100 candidates by
trailing 20-session realised volatility of hourly returns up to the
previous close. 300 name-days drawn from those at random, seed 20260930,
before any is reviewed.

**What Sonnet sees**, all of it knowable at 10:00 New York and nothing
later: the name, company and sector; hourly bars for the previous ten
sessions and today's pre-market bars to 10:00; thirty daily closes and
volumes; the engine's reading on its decision bar (direction, confidence,
the three trend components, the regime); the equal-weighted candidates'
move from the previous close to 10:00 and over five days; and any 8-K
filings labelled in the previous three days. **No headlines**: they have no
clean history before 2026-09-27. It must answer long or short, with a
confidence from 0.5 to 1.0 and a one-line reason. Adaptive thinking, the
model's default effort.

**The primary test.** Sonnet's side, signed, from 10:00 to the last bar's
open, net of the measured spread. Per-session means, t across sessions:

    net positive, t >= 2, both halves positive   -> Claude can call the side
    gross positive, net negative                 -> real and not tradeable
    near zero                                    -> it cannot, from this data

**Two secondary readings, fixed now:** the hit rate, and whether its
more-confident half beats its less-confident half (t >= 2). And one
control, because the engine's own side is in what it sees: the engine's
direction alone on the same 300 name-days. A result that only matches the
engine has added nothing.

### NEWS TRADING SWITCHED TO VETO BEFORE ITS FIRST TRADE, 2026-09-30

On the owner's decision, the same evening the filing test came in: the
deploy that would have switched news-driven trading on switches the VETO
on instead. `strategy.news_trading` is replaced by **`strategy.news_mode`**
-- `off`, `trade` or `veto` -- default `off`, `veto` in `config.toml`. An
unknown mode is refused by the engine and logged by the live run rather
than read as one of the others.

**The veto only refuses a trend OPEN that fresh news contradicts.** It is
composed into the engine's entry gate, which acts on opens and never on a
held position, so it can stop a trade and can never start or close one. No
news-driven trade is ever placed, and the last look is untouched: a vetoed
open is never intended, so there is nothing to re-check.

**Smoke-tested on the box, read-only, on today's data.** The engine opened
HD short at 15:00. With good news injected at 12:00 the vetoed run held
nothing in HD all day; no other name changed side, opened or closed; the
only other change was the rest of the book scaled up into the room HD
left, because the book sat at its 3.5x gross ceiling. Four mutations
checked (M1917-M1919, M1916 for the mode), against a suite first asserted
to pass unmutated -- after a heredoc broke the file twice today and made
every mutation look caught.

**What to expect, stated before it runs.** The owner's own prediction was
"the same results but inverted", and it is close to right: the veto fires
only where news contradicts an engine open, which is rare, and there the
filing data leans slightly its way (the engine's own side lost about 0.35%
a trade, at t about 1). Most of any improvement will be the book trading
less -- it loses about the spread a trade, so any rule that removes trades
loses less -- and that is not evidence the news is being read well.

### THE FILING TEST CAME IN: THE "NEAR ZERO" BRANCH, 2026-09-30

Read the same evening, against the registration below, unchanged.
1,361 8-Ks fetched for the 100 candidates from 2025-08-01, press releases
found by the SEC's EX-99.1 type (about half), labelled by Haiku 4.5 for
$2.11. 613 carried a side; **87% were good**, because press releases are
written to be. 587 name-days in 207 sessions:

                                 mean/trade    t      H1       H2
    gross                         -0.038%   -0.44   +0.045%  -0.120%
    net of measured spread        -0.194%   -2.27   -0.118%  -0.268%

    not pre-registered, market-neutral gross   -0.029%  t -0.36
    (the market's own 10:00-to-close move averaged +0.01% on those days)

**Reading a company's own filing does not call the rest of its day.**
Gross is a coin flip in both halves; net loses exactly the spread. Neither
market drift nor the long bias hides anything.

**The conditional cuts, each against its registered pass mark:**

    not yet priced by 10:00    net -0.252%  t -2.26   (priced: -0.172%, t -1.38)
        -> NOT supported. The not-yet-priced did worse, not better.
    agreeing with the trend    net -0.431%  t -2.75   H1 -0.144  H2 -0.712
    against the trend          net +0.040%  t +0.24
        -> REFUTED, in the opposite direction. When the filing agreed with
           the engine's trend the day went AGAINST both, in both halves.

The last line is the only signal in the table and it points the wrong way
for the hypothesis. It fits the pre-market reversal of 2026-09-27: an
extended move with news behind it is partly undone. **It is a lead, not a
result**: the direction was registered the other way, and it is one cut of
several. It would need its own registration and a fresh sample.

**The engine comparison was not run.** It was registered as the step
before ADOPTION, and nothing is being adopted.

**Consequence, as registered: the live news trial is expected to fail**,
since headlines are mostly later, weaker retellings of the same events and
the filing itself does not call the day. The registration says the trial
moves to the veto early. That is the owner's decision.

### COMPANY FILINGS READ BY CLAUDE: A BACKTEST, PRE-REGISTERED, 2026-09-30

The owner's question after news trading was switched on: what else would
help. The answer given was EDGAR, because it is the one text source with an
honest history -- every 8-K timestamped to the second by the SEC on
acceptance -- so the question the live news trial is asking can be answered
from history in days instead of months. Written down before any filing text
was fetched.

**The question.** Does Claude's reading of a company's own 8-K, filed
before the account can deal, call the move from 10:00 New York to the last
bar's open that day? The same window, and the same question, as the live
news trades.

**The sample.** 8-Ks accepted by EDGAR from **2025-08-01** to 2026-09-29
for every screen candidate. Not earlier, **because of hindsight**: Claude
Haiku 4.5's training data runs to about mid-2025, and a model that has read
what happened after a 2024 filing can let that colour its reading. Every
filing in the window post-dates it. Text is the press release (EX-99.1)
where there is one, else the 8-K's own document, first 6,000 characters.
Labelled by `claude-haiku-4-5` with the headline schema's `event` and
`impact`.

**The primary test.** Name-days with at least one qualifying filing --
event not in {price_move, commentary, other}, impact not neutral -- accepted
in the 24 hours before 10:00 New York. Net sign per name-day. Signed
10:00-to-last-bar-open return, net of the measured spread. Per-day means,
t across days:

    net positive, t >= 2, both halves positive   -> real: read filings live
    gross positive, net negative                 -> real and not tradeable
    near zero                                    -> reading the event does not
                                                    call the day; the live news
                                                    trial is expected to fail
                                                    too, and moves to the veto
                                                    early

**Two conditional questions, each its own pass mark (t >= 2, both halves),
fixed now and no others to be added after the results:**

    1. priced in   filings whose side the move from the previous close to
                   10:00 had NOT already gone half a typical day's move, against
                   those where it had. Hypothesis: the not-yet-priced do better.
    2. with trend  filings agreeing with the engine's direction on the decision
                   bar, against those disagreeing. Hypothesis: agreeing do better.

**Then through the engine**, before anything is adopted: the account-model
harness over the same window with the filing labels as `news_events`,
against the same run without them.

### THE ACCOUNT TRADES ON THE NEWS FROM 2026-10-01, UNMEASURED, 2026-09-30

On the owner's decision, the same evening the labels were built: "we're
looking for good trades -- how it balances between Claude and the engine
isn't that important, it's the end result that matters." The veto form
(refuse engine opens the news contradicts) is the stated fallback.

**SUPERSEDED THE SAME EVENING, before a single news trade was placed: the
account runs the veto, not this.** See the entry above.

**`strategy.news_trading = true`.** Where labelled stories about a name --
about the company itself, a real event, first seen in the 24 hours before
10:00 New York or during the session, no later than a bar's END -- net good
or bad, the name trades that way on that bar at confidence 0.80, sized by
the engine's volatility-target size. It overrides the trend signal,
including one pointing the other way, and is exempt from the breakout gate
(which asks whether a TREND confirmed) but from nothing else: the screen,
the opening and closing windows, the flatten and every cap still bind.

**In the engine, not the dealer.** `signals.news` is applied after
`generate_signals` in `run_from_analysis` and in the last look, both fed by
`persist.headline_labels.news_events`, so the run the dealer reads and the
check before an open cannot disagree. `BacktestConfig.news_events` defaults
None, so no research figure moves. Seven mutations checked (M1910-M1916).
M1913 survived the first test and the first test was wrong: the breakout
gate only bites where a signal starts from FLAT, and the fixture's engine
was already short, so a flip read as a continuing signal. A trendless
fixture now proves the exemption. A heredoc also turned a `\n` into a real
newline and the file failed to collect -- every mutation "caught" against a
file that did not load, recorded because it is green for the wrong reason.

**Smoke-tested on the box, read-only, on real data.** ABT, which the engine
held short at 0.377 on the 15:00 bar: with a synthetic good-news story
injected, the dealer's run read long at 0.800 (reason `news`), the engine's
book held it, and the last look at the live quote read long 0.80 and
approved. Neither half is inert.

**Nothing behind it is measured, and a week will not measure it.** At three
to five trades a day a forward result separates from noise in about 47
weeks (2026-09-01). The pre-registered event test reads the MARKET, not the
account, so trading on the labels does not spoil it, and it still decides:
futility 2026-12-28, decision 2027-03-29. **On a null, news trading is
switched off and removed along with the labels.**

**The forward record restarts** at the first news-enabled session, on the
balance at the 2026-09-30 close, as it did on each configuration change.

### HEADLINES LABELLED BY EVENT, PRE-REGISTERED BEFORE ANY LABEL EXISTS, 2026-09-30

On the owner's decision: "if we can't predict direction yet... we have
little left to lose". A model predicting price direction from the inputs
this project already holds was NOT built -- one was fitted over 20 months
and 320,948 rows and scored -0.009 against a permutation floor of +0.001,
and a flexible fit on inputs that carry no direction is the fastest route
to a convincing wrong number. What was built instead is an instrument: a
language model READING each stored headline, where the word-list scorer
cannot tell "Why is Intel up 33%?" (a move already made) from "Intel cuts
guidance" (news).

**`label-headlines`**, hourly in `cfdinvest-daily`, not market-gated. Claude
Haiku 4.5 (`claude-haiku-4-5`) reads the TITLE ONLY of every usable story
first seen on or after 2026-09-27 and returns, as schema-constrained JSON:

    about    company | other | both      is the story about the filed name
    event    rating_up | rating_down | guidance_up | guidance_down |
             earnings_beat | earnings_miss | deal | legal_regulatory |
             product | management | price_move | commentary | other
    impact   good | neutral | bad        what the EVENT means for the filed
                                         company -- not the headline's tone

Appended to `headlines/labels.jsonl` with the model id, the prompt version
and the time labelled; the stories themselves are untouched. **No
hindsight is available to it**: every story labelled was first seen after
the model's training data ends, and it sees only the title.

**The test, fixed now.** Stories first seen in the 24 hours before 10:00
New York, `about == company`, `event` not in {price_move, commentary,
other}, **and published no more than three days before they were first
seen** -- AMENDED the same evening, before any label had been read: the
first forty labelled on the box included an April earnings beat and an
Airbnb Q2 beat "first seen" in September, resurfaced by the feed, and an old
event is not news for the session it reappears in. Stories whose date
cannot be read are not labelled. Per name per session, the sign of (good - bad) events. On the
loudest fifth by predicted volatility, signed by that sign, against 10:00
to the last bar's open, net of the measured spread. Same branches as the
headline test:

    net positive, t >= 2, both halves positive   -> a real direction source
    gross positive, net negative                 -> real and not tradeable
    near zero                                    -> reading the news better
                                                    does not call the day

Futility look 2026-12-28 on the signed mean, gross: at or below zero it
stops, and the job, its code and its labels are removed. Decision
2027-03-29. The labels decide nothing about trades before then.

### A HEADLINE FILED UNDER A BANK IS OFTEN ABOUT SOMEBODY ELSE, 2026-09-28

Found on the owner's first look at a day of the forward record, and fixed
before the pre-registered headline test can ever be read. Scoring a story
against the name it is filed under assumes it is ABOUT that name. For the
banks it frequently is not: "Bank of America Just Cut Its Price Target on
UPS", "Nike Downgraded by Bank of America", "Bank of America Corp DE Buys
371,826 Shares of Skeena Resources". Each names BAC, so the `incidental`
flag keeps it, and each would score Nike's or UPS's news as BAC sentiment.

**`about_another`**, a new flag in `news_rss.classify`: the filed firm
appears as an ACTOR on another stock -- rating it, being the venue of its
rating, or holding it in a fund. Anchored on the firm's own name, so a
rating OF the firm ("Goldman Sachs price target raised") is kept. Measured
over the 22,710 stories held:

    newly flagged    193 of 20,548 that passed every other flag
      BAC            153 of 330   -- mostly holdings filings, not ratings
      WFC             30 of 171
      JPM             10 of 248
      any other name   0

**CORRECTED, same evening: I told the owner BAC's stories were "mostly
other companies' ratings from Bank of America analysts", and first measured
159 of 330 by "names another candidate".** That count was inflated by
crude matching -- "Price Target" matches Target (TGT) -- and the true
mechanism is mainly the holdings filings. The rule's first version caught
only 15 for BAC and one false positive ("ServiceNow Drops 23%... Time to
Hold"), both found by reading its hits on the archive rather than its tests.

**The reader applies the rules; the record is not rewritten.**
`usable_headlines` re-runs `classify` on every row and keeps the UNION with
the flags stored at collection, so a new rule reaches stories collected
before it and nothing can lift an exclusion. `reclassify_headlines` was not
used: rewriting the archive would race the hourly append on the forward
record. **The pre-registered headline test below reads through
`usable_headlines`**, or it reads the mis-filings. Five mutations checked
(M1880-M1884), all caught.

### CLIENT SENTIMENT IS RECORDED FROM TODAY, 2026-09-28

On the owner's decision, the proposal in the entry below is built.
`record-client-sentiment` asks Capital every thirty minutes, around the
clock, for the share of its clients long and short on every traded, held,
ever-selected and candidate name, and appends one row per market to
`client_sentiment/YYYY-MM.jsonl` under the account root: the time the
reading was taken, the ticker, `long_pct`, `short_pct`. It runs in
`cfdinvest-quotes`, the unit that already reads the broker, and it asks and
never deals.

~~Once started it is not stopped, under this file's own rule.~~
**SUPERSEDED the same evening, on the owner's instruction**: this is an
experiment, not a permanent series. Futility look 2026-12-28, decision
2027-03-29; on a null the job, the code and the data are removed. See the
hard constraint. Until then nothing prunes it. A market the broker does not answer for is written with nulls,
never a number: 0% long is a confident claim that the crowd is all short,
and an absence folded in as that would manufacture the extreme the reading
is for. One refused identifier retries its batch a market at a time, so it
cannot lose the rest. Four mutations checked (M1870-M1873).

**The test it exists for, pre-registered so it cannot be chosen
afterwards.** For each name, the long share at the last reading before
10:00 New York, against that name's own trailing 20-session median --
because the level is always long-heavy (85-92% on the first day) and only a
DEPARTURE from a name's usual crowd can be a signal. Signed contrarian --
the crowd unusually long predicts a fall -- against 10:00 to the last bar's
open, on the loudest fifth by predicted volatility, net of the measured
spread. After about six months of sessions:

    net positive, t >= 2, both halves positive   -> a real direction source
    gross positive, net negative                 -> real and not tradeable
    near zero, or positive un-signed             -> the crowd is not wrong
                                                    here, or is right

### VOLUME PREDICTS HOW FAR, NOT WHICH WAY; CLIENT SENTIMENT IS AVAILABLE, 2026-09-28

The owner asked whether volume is still captured and whether it says
anything, with or without a big move. **Real exchange volume is collected**:
the daily `1d` store carries shares traded (NVDA ~80-90M a day), from 2005,
refreshed nightly. Capital's hourly `volume` is a count of price updates,
414x off, and is not used here. Relative volume = a day's shares against the
name's own 20-session median, known after the close, so it can only inform
the NEXT session. Account's window, New York clock, 930 sessions. A SCREEN.

    direction, next session signed by today's move
      quiet <0.7x     continues 50.5%      busy 1.3-2x    50.0%
      ordinary        49.8%                very busy >2x  49.2%
      big moves only  48.2-53.2% in every band, no |t| above 0.95

    size, next session as a multiple of the name's own normal
                      all      big moves
      quiet <0.7x    0.88x      0.97x
      ordinary       0.97x      0.91x
      busy 1.3-2x    1.11x      1.10x
      very busy >2x  1.28x      1.32x

    the engine's calls by the name's relative volume the session before
      every band -0.021% to +0.022%, no |t| above 0.9

**Volume forecasts magnitude, monotonically, and direction not at all** --
the pattern this file records for every input since 2026-08-28. It also
refines the entry below: the day after a big move averages 1.04x because a
big move on heavy volume is followed by a livelier day (1.32x) and one on
ordinary volume by a quieter one (0.91x).

**What is left for direction.** Every free technical reading on this
universe at hours -- trend, momentum, breakout, reversal, pre-market,
after-hours, the market's morning, big moves, volume -- forecasts size and
not side. Note the distinction the owner's question turned on: what the
project predicts well is MAGNITUDE; the engine's `strength` is trend
conviction, which was measured on 2026-09-26 not to predict outcomes.

**Capital serves client sentiment, free, and nothing records it.**
`GET /clientsentiment/{epic}` or `?marketIds=a,b,c` returns the share of
Capital's clients long and short -- read on 2026-09-28: NVDA 90.2% long,
TSLA 88.3%, AAPL 91.8%, MU 85.4%. Retail positioning is a documented
contrarian indicator. The level is always long-heavy, so any signal is a
name's positioning against its own usual level, and the API serves only the
current reading: like the headlines, it can only be tested by recording it
forward. Proposed to the owner; not started, because starting a series is
permanent under this project's rules. **SUPERSEDED 2026-09-28: it is not;
an experimental series ends on its decision date.**

### A BIG MOVE DOES NOT QUIETEN A STOCK, AND EXCLUDING IT WOULD NOT HELP, 2026-09-28

The owner asked the magnitude mirror of the last question: after a big move,
is a stock less likely to move, and should it be excluded for a few
sessions? "Big" is the top 5% of absolute moves across names that day, in
the account's window, New York clock. A SCREEN.

    each name's move as a multiple of its OWN trailing 60-session median
                         d+0    d+1    d+2    d+3    d+5    d+10
    after a big move    3.13x  1.04x  0.99x  0.97x  1.02x  0.97x
    every name-day      0.99x  0.99x  0.99x  0.99x  0.99x  0.99x

**The aftermath is ordinary by day two** -- a touch livelier on day one, 51%
of next moves above the name's normal against 50%, and neither quiet nor
persistently wild after that. Volatility clusters in most markets; here a
big session is a one-off that does not change the name's character.

    the engine's calls, full history, by a big move in the last N sessions
      last 1   with +0.033% (n 2,174)   without +0.003%
      last 3   with +0.023% (n 5,919)   without +0.001%
      last 5   with +0.006% (n 8,824)   without +0.003%
      every |t| below 0.7

**Excluding them would remove calls that did slightly BETTER**, inside the
noise but in the wrong direction for the rule.

**CORRECTED the same evening, on the owner's reading: "carries no
information about its size" overstated it.** The next session IS a little
larger than the name's normal -- 1.04x against 0.99x -- and back to normal
by the one after. So a big move says almost nothing about size (a move
about 5% above the name's usual, for one session) and nothing about
direction (the entry below). "Back to normal" means the name keeps moving
by its USUAL amount, not that it moves less; neither a quiet spell nor a
run of big moves follows. Nothing here supports excluding or favouring a
name after a big move.

### YESTERDAY'S WINNING TRADE DOES NOT WIN AGAIN, 2026-09-28

The owner asked whether a trade that closes at the flatten as a winner is
worth prioritising the next session -- same name, same side -- over
alternatives. Measured in the account's own window, 10:00 New York to the
last bar's open, New York clock. A SCREEN.

    every candidate, 930 sessions, yesterday's winning side today
      all name-days            n 92,555   -0.013%   t -0.95   same side 49.9%
      market-neutral                      -0.007%   t -0.89   same side 50.0%
      largest fifth of moves   n 18,511   -0.021%   t -0.75   same side 50.3%
      top 5% of moves          n  4,631   -0.040%   t -0.95   same side 49.6%

    the engine's own calls, six months, next day same name and side
      yesterday's winners      n  4,478   +0.069%   t +0.95   H1 +0.077  H2 +0.019
      yesterday's losers       n  4,478   +0.000%   t +0.04
      all its next-day calls   n  8,968   +0.019%   t +0.47

**A winning direction is a coin flip the next day**, however large the win.
The engine's winners lead its other calls by about 0.05% a trade, inside
the noise, shrinking across halves, and a third of one round trip's cost.
It agrees with the per-name finding of 2026-09-27: there is no name on
which this signal is reliably right, so a winner's name carries no
information about tomorrow.

**BIG WINS ONLY, and the next five days rather than one**, on the owner's
follow-up. Every candidate's top 20%, 5% and 1% of moves: the same side won
47-51% on each of days 1-5, no |t| above 1.8. The engine's own calls over
the FULL history, 50,599 calls in 800 sessions:

    top tenth of wins (>1.79%)   d+1 +0.107% t +2.0 but wins 47%;  d+2..5 noise
    top fifth of wins (>1.26%)   d+1 -0.007%;                      d+2..5 noise
    small wins, losers, all      every day within |t| 1.1

    top tenth, next day   H1 +0.149  H2 +0.065  w/o best 2 days +0.084
                          2023 +0.394  2024 +0.097  2025 -0.040  2026 +0.125

**Not a pattern.** The one t of 2 is a tail on a minority of winning
trades, not the side repeating; the top fifth that contains it is flat, so
the next band down loses; 2025 is negative; it sits below one round trip's
~0.13% once its two best days go; and one t of 2 in about twenty-five cells
is what chance produces. A six-month screen had read the same cell at
+0.180% (t 1.2): the full history is six times the sample and roughly halves
it.

### "EXPERT IN A FEW STOCKS": PER-NAME SKILL DOES NOT PERSIST, 2026-09-27

The owner's idea: rather than a wide book, become expert at predicting a
small number of names. The trap is hindsight -- the fixed eight were chosen
in 2026 -- so every candidate was traded through the account-faithful
harness over 2023-07 to 2026-09, ranked on the FIRST half only, and judged
on the second. Each name's realised P&L as a share of the equity it was
traded on; split 2025-02-12; ten names a run.

    rank correlation, H1 result against H2 result       -0.180
    best  5 on H1   +0.051 -> +0.018   (all names H2 -0.009)
    best 10 on H1   +0.040 -> -0.028
    best 20 on H1   +0.029 -> -0.012
    positive in both halves   15 of 100, against 19.3 expected by chance

**Last period's best names were slightly WORSE than a random pick.** The
best-five figure rests on MU (+0.082 then +0.080) and CDNS; one name in a
hundred holding its sign is what chance produces. On this signal there is
no stock it is quietly good at: expertise in a few names would need
information specific to those names, which is what the headline record is
now collecting.

### MINUTE BARS HAD STOPPED FOR SIX MONTHS; HEADLINES RECORDED AGAIN, 2026-09-27

**THE MINUTE SERIES WAS SILENTLY STOPPED, breaking "once collected, never
stopped".** `ingest-minute` ran every night, rewrote its files and reported
success, and most of the 66 `capital_1m` series had not gained a bar since
2026-04-02; MU stopped 2026-08-07 and INTC 2026-08-28. Found while checking
what finer data existed for the owner's questions, not by any check.

The cause, measured against the live API: asked for minute bars from
20:00, Capital returns the 60 bars to 20:59 and stops at the overnight gap.
The walk then asked again FROM 20:59, got that one bar back, saw nothing
new and ended. Asked from 20:59:01 the server answers with the next
session. So every night the ingest resumed at its tail, reached the first
gap, added nothing and reported success. `fetch_prices` now steps one
second past the newest bar. `tests/test_the_price_walk_crosses_a_gap.py`
serves bars the way Capital does, gap and all; M1850-M1851 caught.

**Most of the hole is recoverable**: Capital serves 180 days of minute bars
and the tails sit just inside it. A catch-up was run by hand after the
deploy rather than leaving the nightly job to walk forward while the oldest
days age out. 5-minute bars need no series of their own: they aggregate
from 1-minute. The old `capital_5m` store was a one-off backfill.

**Headlines are recorded again, on the owner's decision.** The 2026-08-31
branch is restored from git history rather than rewritten, with three
changes, each mutation-checked (M1860-M1862):

* **hourly and never market-gated**, rather than twice a day -- the record
  exists to say when a story became visible;
* **`first_seen` on every story**, the time this store first held it, which
  no later event can move -- `published` is a day-level date for 91% of
  older stories and is what leaked on 2026-09-27;
* **never pruned** by the scheduled job -- it is now the forward record, and
  observation stores are append-only. **QUALIFIED 2026-09-28**: never
  pruned piecemeal, and deleted whole if the experiment fails -- futility
  look 2026-12-28, decision 2027-03-29, per the hard constraint.

It sits in `cfdinvest-daily`, the housekeeping unit, not beside the intraday
ingest: a paced fetch of ~110 names must not delay the lake the dealer reads.
Coverage is traded, held, ever-selected and every screen candidate.

**The test it exists for**, pre-registered here so it cannot be chosen
afterwards: sentiment of stories FIRST SEEN in the 24 hours before 10:00
New York, per name, signed, on the loudest fifth by predicted volatility,
against 10:00 to the last bar's open, net of the measured spread. The lead
it tests read +0.18% a trade at t 1.7 on a backfill. After about six months
of sessions:

    net positive, t >= 2, both halves positive   -> a real edge, build it
                                                    into the engine properly
    gross positive, net negative                 -> real and not tradeable
    near zero                                    -> the backfill lead was the
                                                    search engine's hindsight

**And after-hours moves say nothing for the session either.** Split from the
pre-market: 16:00-20:00 New York the day before, 59 names, 741 sessions.
Against the first half-hour it reverses slightly (-0.029%, t -2.9), the same
open reversal as pre-market; against 10:00 to the last bar it is nothing --
continuation 49.8-50.9% in every cut, no |t| above 1.2 -- and the overnight
leg and the two legs agreeing say nothing either.

### 24-HOUR HEADLINE SENTIMENT: A LEAK, AND ONE LEAD ON THE LOUD NAMES, 2026-09-27

The owner asked whether the previous 24 hours' sentiment, per stock and for
the market, calls the next few hours. The 2026-08-31 news programme had
tested headline sentiment against TRIP P&L on the flawed engine, never
against this question, and the archive was deleted. Rebuilt for this test
in the scratchpad only -- the old Google News RSS fetcher from git history,
WEEKLY windows (up to 100 stories each) over six months, the 50 traded
names, 27,318 headlines kept after the old boilerplate flags and
`advisor.sentiment.is_price_report`. Scored with `score_headline`. Outcome:
10:00 New York to the last bar's open, the account's window.

**RETRACTED BEFORE IT WAS REPORTED AS A RESULT: "+0.133% a trade, t 3.69;
the loudest fifth +0.301%, t 3.24; market sentiment change t 2.53".** That
was leakage. **91% of the rebuilt headlines carry a DAY-level stamp --
exactly 03:00 New York** -- so a story dated the session day may have
appeared during it, and describe the very move it was scored against. The
terms that paid were rally, surges, jumps, record, outperform: price
descriptions the price-report filter misses. Checks by headline age could
not catch it, because the wrong stamp makes a same-day story look seven
hours old. A 24-48h placebo already read +0.031%.

**On news knowable before the open** -- day-stamped stories dated the
previous day or earlier, plus precisely-timed ones before 10:00:

                                   n     mean     t     H1      H2    w/o best 2 days
    all names, signed            2,795  +0.025%  +0.44  +0.009  +0.027   +0.003
    all names, market-neutral    2,795  +0.040%  +0.81
    loudest fifth, signed          802  +0.179%  +1.68  +0.196  +0.181   +0.132
    loudest fifth, market-neutral  802  +0.192%  +1.78  +0.213  +0.183   +0.142

**The broad effect is gone. On the loud names a lead survives**: above the
~0.13% round trip, both halves positive, holds without its best two days,
55% the right way -- and not established at t 1.7 over one six-month
regime. It is the first lead that fits the owner's own frame -- the names
that will move most, with the side taken from news.

**A bias the backfill cannot remove.** A search engine returns a past
window's stories ranked by relevance NOW, so stories followed by a big move
may be the ones returned. Only headlines recorded AS THEY APPEAR, with the
fetch time, are point-in-time. So the honest next step is a forward record,
not a further backfill. Nothing here is adopted and nothing is collected
yet: the news branch was deleted on the owner's decision on 2026-08-31, and
restarting collection is also the owner's decision, which this project's
rule makes permanent once taken. **SUPERSEDED 2026-09-28: it does not;
collection restarted as an experiment with a decision date.**

### PRE-MARKET MOVES PARTLY REVERSE AT THE OPEN -- REAL, AND TOO SMALL, 2026-09-27

The owner asked whether a stock's own pre-market move says which way it goes
after the open. Capital quotes 57 of the candidates from 08:00 UTC and the
raw files keep those bars; **`load_market` trims every bar to session hours**,
so the engine has never seen them and this test reads the raw files.

Previous session's close to the 09:00 New York bar's close, against what
follows, signed by the pre-market direction (positive = it continues).
39,030 name-days, 60 names, 928 sessions, New York clock:

    into the first half-hour, 09:00 -> 10:00
      all                  -0.032%   t -3.12   continues 48.4%   H1 -0.058  H2 -0.016
      market-neutral       -0.025%   t -3.29
      by |pre-market|      0.08% -0.003   0.25% -0.008   0.46% -0.031
                           0.83% -0.040   1.89% -0.078

    the session the account trades, 10:00 -> the last bar
      all                  -0.020%   t -1.09   continues 48.9%
      every size bucket    |t| <= 1.4, continues 48-50%

**The first statistically real direction effect this investigation has
found**: a pre-market move is partly undone by 10:00, in both halves,
market-neutral, and growing with the size of the move. **It is not
tradeable.** Fading even the largest fifth earns under 0.08% against a
round trip of ~0.13%, in exactly the hour -- pre-market and the open --
where spreads are widest. And by 10:00, where the account can first deal,
the information is spent.

### A SMALL UNIVERSE, AND THE MARKET'S OWN DIRECTION, 2026-09-27

The owner's framing, restated so it is not lost: the aim is not to find
long-term winners but to pick what will move most, long or short, in the
next few hours. Picking the movers works -- the loudest fifth moves twice as
far as the quietest -- and a CFD still pays only on the right side, so the
open question is always direction.

**A small universe, through the account-faithful harness** (2023-07 to
2026-09, deployed engine, 169 weekly re-screens):

    universe        CAGR    maxDD   gross (intraday+gap)   spread   slippage
    screen 50      -74.0%  -98.7%          -0.652          -2.833   -0.716
    screen 20      -48.6%  -88.2%          -0.250          -1.418   -0.386
    screen 10      -29.2%  -67.6%          -0.100          -0.719   -0.225
    screen 5       -10.9%  -33.4%          +0.107          -0.330   -0.116
    fixed 8        -20.1%  -51.8%          +0.115          -0.625   -0.175
      (MU INTC AMD LRCX AMAT TSLA CAT BKNG, chosen in 2026 with hindsight)

    screen 5 by year   2023 -16.5%   2024 -9.4%   2025 +0.5%   2026 -9.5%

**Gross rises monotonically as the universe narrows and turns slightly
positive at five names** -- the screen ranks mostly on volatility, so this
is the loudest names -- and it is still a third of the spread alone.
Smaller is less bad; it is not an edge net of cost. The fixed eight carry
hindsight and do no better than the screen's five.

**The market's own direction within the day: absent.** If the whole
market's afternoon were predictable, the loud names could be traded in that
direction and their size would amplify a small edge. The documented form is
the S&P 500's first half-hour predicting its last. 928 sessions, the
equal-weighted 100 candidates, session times from the New York clock:

    move to 10:00 -> 10:00 to the last bar   corr -0.074  same sign 49.5%  t -1.00
    move to 10:00 -> the last hour            corr -0.001  same sign 51.7%  t +1.00
    strongest 30% of mornings -> the rest     mean -0.060%  t -1.43, both halves negative

If anything a strong morning is partly undone, consistently across all four
years, at 0.02-0.06% a trade against ~0.13% of cost. Not tradeable.

**What the data cannot see, and would have to be bought.** Every direction
reading so far comes from mid-quote prices and reporting dates. Absent:
signed order flow (trades at the bid or the ask; Capital's volume is a tick
count 414x off), options-market flow and skew, and earnings surprises
against consensus. The first two are the best-documented short-horizon
direction sources and both are paid feeds; order flow is strongest over
minutes and is professionally contested at hours.

**Finer data on disk is not being collected.** `capital_5m` holds 12 names
from 2025-01 to 2026-08-28 and `capital_1m` 66 names to about 2026-04-02 --
backfills, not running series, so the "once collected, never stopped" rule
is not breached. Nothing finer than hourly is being recorded now.

### OPTION 1: REVERSAL AND EARNINGS DRIFT ARE ABSENT TOO, 2026-09-27

Two more candidates for a different source of edge, each a SCREEN over the
whole lake -- all 100 candidates, 929 sessions from 2023-01-03 -- priced at
the 19:00 bar's open where the account flattens, market-neutral. Neither
earns a run through the harness.

**Short-term reversal.** A name's return over the past N sessions against
the next M. Every information coefficient is slightly negative, the
reversal direction, and none reaches |t| 1.1 (overlap-adjusted). Buying the
bottom fifth and selling the top fifth makes about +0.1% per 3-5-session
trade before cost, t under 0.75 -- below one round trip's spread before
overnight financing -- and flips sign by year: past-5/next-5 read -0.24%
in 2023 and +0.44% in 2026. The mild reversal seen over six months on
2026-09-26 is not a stable effect.

**Post-earnings drift.** The reaction measured across both sessions a
report can land on (the stored dates carry no time of day), then the drift
over the next M sessions, signed by the reaction:

    events 1,494   median |reaction| 4.19%
    next  1   -0.046%  t -0.68   continue 51%   H1 +0.069  H2 -0.161
    next  3   -0.002%  t -0.02   continue 49%   H1 +0.112  H2 -0.116
    next  5   -0.069%  t -0.58   continue 50%   H1 +0.145  H2 -0.283
    next 10   +0.082%  t +0.51   continue 51%   H1 +0.458  H2 -0.293

No horizon differs from zero, every one flips sign between halves, and there
is no gradient with the size of the reaction -- the largest quarter, median
10.6%, drifts -0.19%. The best-documented anomaly in equities is absent in
these large, heavily followed names, which is where the literature says it
has faded.

**Where option 1 now stands.** Four candidates on this universe at hours to
days -- the trend signal, magnitude selection, reversal, earnings drift --
all at zero before cost. Every directional reading this project can make
from hourly mid-quotes and reporting dates on 100 US large caps sits inside
the noise, and the cost of a round trip does not. That is a statement about
this universe and these horizons, not about the engine.

### OPTION 1, FIRST CANDIDATE: TRADE ONLY WHERE MOVES ARE BIG -- FAILS, 2026-09-26

The owner's option 1 is a different source of edge. This project can
forecast how far a name moves and not which way. A CFD cannot trade
magnitude directly, but a trip's cost is fixed in basis points while the
move scales with volatility, so any directional edge should be worth more
in loud names.

**The screen said yes, weakly.** Six months of engine signals, 13:00
decisions held to the 19:00 open: predicted-loud names moved 1.53% against
0.75% for quiet ones, at no higher spread (11.8bp against 12.7bp), and gated
calls rose with predicted volatility -- -0.14, -0.13, -0.05, -0.06, +0.21%.
It failed its split at the top 20% (+0.57% then -0.27%) and survived only
at the top 10%: n=107, +0.24% net, both halves positive. It agreed in
direction with the 2026-08-28 finding that momentum pays better in
predicted-high-volatility names.

**Through the harness over 3.25 years it does not survive**, account model,
169 weekly re-screens:

    arm                          CAGR    maxDD   intraday  gap    spread
    baseline, 50 names          -74.0%  -98.7%   -0.722  +0.070  -2.833
    screen target 20            -48.6%  -88.2%   -0.318  +0.068  -1.418
    entries in top 10% of vol   -24.7%  -60.8%   -0.418  +0.003  -0.374
      (screening overlay on the engine's own volatility reading)

    by year, top 10%   2023 -9%   2024 -27%   2025 -24%   2026 -20%

**Both lose less only because they trade less.** Gross -- intraday plus gap
-- stays negative in every arm; the top-10% arm is -0.415 before a basis
point of cost. The six-month screen's +0.35% was one regime, scored from
the hour's open. Magnitude selection is not a source of edge for this
signal: it concentrates the same coin flip into fewer, louder trades.

### THE BACKTEST WORKS, AND THE STRATEGY HAS NO EDGE, 2026-09-26

The owner's instruction: get the backtest working, then investigate a
different source of edge. The first half is done, and it answers the second
half's premise.

**THE ANCHOR MOVED FROM A LOST SCRIPT TO THE ACCOUNT.** `research.replay`
runs the live period through the engine and compares its entries, bar for
bar, with what the live engine recorded wanting to open -- every plan row
with `entered_bars_ago == 0`, and every approved open. That cannot have
been measured wrong, where the 2026-09-08 battery could never be told apart
from a broken harness. `harness.RECORDED` stays, marked retired.

**Over 2026-09-11 to 2026-09-25, after the fixes below:**

    live engine entries 88      harness entries 96
    identical (bar, name, side)          70
    chases (account opened late on an entry the harness has on time)  17
    unexplained                           1   (MPC, 09-16 15:00)
    harness entries the live engine never intended   0

And every one of the 30 retained live runs reproduces from a fresh run on
the same bar and names: 0 directions different, max confidence diff 0.000.

**WHAT IT TOOK: four divergences, each found by pulling one mismatch apart.**

1. *The volatility regime is market-level.* It aggregates across the names
   in the panel, so adding GE flipped QCOM from long 0.803 to flat on
   09-25 14:00. Each day must run on the universe traded that day --
   `selection_segments`. The strategy consequence is noted below.
2. *Research filled the session's opening bar* on the previous evening's
   signal, which live never does. `research_backtest` refuses it.
3. *The engine's closing window measured to the last bar's START.* It
   refused the 18:00 entry live takes, and on daily bars refused every
   entry. **And in a live run it took the newest bar as the session's
   close**, so an hour after an entry that entry was refused retroactively,
   the engine's book dropped it, and the account closed it "on signal":
   AXP, PGR, GS, SCHW, DHR, WFC and TMO on 09-24, the churn that day's entry
   blamed on signals dying. The live runs' trade logs show no position.
   Fixed in the engine: the day in progress ends no earlier than a normal
   session would. **This changes what the account does.**
4. *The engine resized held positions every bar.* The keep decision ran
   before the decayed trim and confidence sizing, which then multiplied the
   HELD units -- AMAT opened at 18.87 and was 2.36 an hour later; 277 of 438
   harness trades in nine days were resizes where the account made 7 in
   three weeks. The dealer keeps full size inside its 3.0 threshold. The
   keep now follows the sizing, which ends the compounding trim recorded
   on 2026-09-15. At 3.0 the trim no longer moves a held position -- as it
   never has on the account.

Plus, for the account model only: at the gross ceiling the dealer refuses
the weakest new opens rather than rescaling the book (61 resizes on 09-22
under scaling), so `research_backtest` sets `leverage_cap_selects`. The
replay checks the ENGINE, which scales, so it overrides that back
(`DECISION_OVERRIDES`). And `research_backtest` now refuses an override
the engine has no field for -- a misspelled one had silently made an arm
identical to its baseline.

**WHAT IT DOES NOT MODEL, measured rather than assumed.** On 43 trips both
took, the account paid a median **25.5bp more on entry** than the harness,
beyond the modelled spread: it deals at :05-:17 after the last look has
watched the move confirm, the harness at the hour's open. The last look is
not modelled -- `entry_recheck` keeps 28 of the account's 66 opens and is a
poor stand-in. Returns correlate 0.75 trip for trip.

**THE BASELINE, 2023-07-03 to 2026-09-25**, 169 weekly re-screens, 83
names, the account model at the shipped configuration:

    as modelled       CAGR -74.0%   maxDD -98.7%   -0.52%/day   t -7.65
    + 25bp entry      CAGR -93.6%   maxDD -100%    -1.06%/day   t -15.4

    by year           2023 -47%   2024 -73%   2025 -79%   2026 -58%
    halves            -0.520%/day   -0.513%/day

    components (summed daily fractions of equity)
      intraday -0.722   gap +0.070   spread -2.833   slippage -0.716

**Negative in every year and identical across halves, and negative BEFORE
cost.** That is the forward record, the opened-against-rejected screen, the
score screen and the holding-period test all saying one thing, now from a
harness that makes the live engine's decisions. It also retires the
2026-09-08 battery's +191.0% as an artefact of the lost script: a faithful
harness lands at -74%.

**The strategy consequence of divergence 1 is open.** Whether a name trades
depends on which other names the screen picked, through the market-level
volatility regime. Nobody chose that and it is unmeasured.

**NOT PUSHED.** Divergences 3 and 4 are engine changes and a push deploys.
Divergence 4's live effect is small -- the dealer already kept full size --
but divergence 3 stops the account closing positions an hour after opening
them, which changes what it holds. That is the owner's decision.

### WHAT THE SCORE MEASURES, AND WHETHER HOLDING LONGER HELPS, 2026-09-26

The owner asked what confidence is built from, whether something better
exists, and -- mid-way -- whether the book should hold for a day or two
rather than flatten each evening.

**What it is.** `confidence = |strength| x agreement` (the environment term
is off). `strength` is the equal-weighted mean of three components, each in
[-1, +1], on HOURLY bars with every window at its code default -- nothing in
`config.toml` overrides them:

    crossover   sign of the 20-bar mean against the 100-bar     ~3 vs ~14 sessions
    breakout    close outside the 55-bar high/low band          ~8 sessions
    momentum    21-bar return, saturating at 10%                ~3 sessions

Every input describes a trend lasting days to weeks. The account holds for
about five hours and flattens daily. That is a horizon mismatch, and the
2026-08-30 entry already records that every intervention slower than the
hold failed.

**THE SCREEN.** Six months of the engine's own session bars (the latest
run's index, 2026-03-30 to 2026-09-25, 125 sessions, 50 names). One reading
per name per day at the 13:00 decision bar, entered at the 14:00 open.
Components recomputed with `trend.trend_components` and checked against the
run's confidence first: rank correlation **0.935**. Skill is the per-day
rank correlation across names (IC) against the market-neutral return,
averaged over days.

    to the 19:00 open, market-neutral      IC       t
    engine strength (signed)            +0.012   +0.55
    crossover 20/100                    +0.007   +0.36
    breakout 55                         -0.002   -0.11
    momentum 21-bar                     +0.017   +0.75
    direction alone                     +0.026   +0.97
    direction x confidence (traded)     +0.012   +0.43
    return 1 / 3 / 7 / 35 bars          +0.020 / +0.020 / +0.015 / +0.014
    today so far, open to 13:00         +0.010   +0.50
    range of the last bar               +0.015   +0.72

**Nothing reaches t = 1.** Not the score, not any component, and not the
faster readings that would match the holding period. Reweighting inputs
that carry no skill cannot produce any, so "rebalance the weights" has
nothing to work with on this evidence, and neither does a swap to short-
horizon price criteria.

**AND HOLDING LONGER IS WORSE, NOT BETTER.** The same entry, exit at the
19:00 open N sessions later. Trading the engine's own direction, raw
returns so the market's own trend counts, t divided by sqrt(N+1) for the
overlapping windows:

    held          mean per day   t       days up   H1        H2
    same day        +0.035%    +0.87     56.5%   +0.067%   +0.003%
    1 night         -0.077%    -0.67     53.7%   -0.080%   -0.075%
    3 nights        -0.263%    -0.95     41.3%   -0.065%   -0.458%
    5 nights        -0.394%    -0.81     44.5%   -0.189%   -0.597%

    market-neutral IC at 1 / 3 / 5 / 10 nights: negative for every
    component, -0.005 to -0.045, none past |t| = 0.9

No horizon is significant, but the sign turns negative after one night and
deepens, in both halves. Over these six months these names mean-reverted
over days rather than trending, so a signal built to follow multi-day trends
would have lost more by holding for them. **The daily flatten stays**: it
is the least bad horizon on this record, not a proven good one.

**Limits, stated.** A screen, not the engine: the direction is held fixed
for N sessions where a real carry book would exit on a flip or the time
stop, and spread and overnight financing are not charged -- both of which
would make carrying look worse, not better. Six months is one regime. And
the same-day +0.035% is below the ~0.15% round-trip spread, which is the
whole forward record restated: the entries carry no measurable edge over
the window the account trades.

### OPENED AGAINST REJECTED: NO BETTER, NO WORSE, 2026-09-26

The owner asked whether the account picks the wrong trades more often than
the right ones. Every candidate since 2026-09-08 scored identically --
entry at a price, exit at the open of the 19:00 bar, signed by the engine's
direction, one row per instrument-day -- so opened and refused are
comparable.

**RETRACTED BEFORE IT WAS REPORTED: opened 66.7% against cleared-not-opened
24.6%.** The first version entered every candidate at the OPEN of the hour.
The dealer acts at :05-:17, after the last look has watched the price since
:00, so that scoring handed the opens the favourable move the check selected
on and the refusals the adverse move that refused them. A look-ahead in the
scoring, not a finding -- caught because opens scored at 66.7% on bars while
the same trades win 39% on real fills.

**Scored from the `price` on each plan row, at the pass itself**, with the
excursion read only over bars starting after it:

    group                      n    win   gross    net   median  never in profit
    opened                    67  47.8%  +0.115  -0.059  -0.034       19.4%
    refused, last look fresh  28  60.7%  +0.245  +0.054  +0.218       17.9%
    refused, last look chase  22  63.6%  +0.090  -0.069  +0.188       18.2%
    refused, age unknown      58  48.3%  -0.057  -0.215  -0.007       25.9%
    refused by the clock     131  45.0%  +0.104  -0.100  -0.059       26.7%

    (% of entry price; refused groups include names opened later that day)

**The account is not systematically picking worse than it rejects -- and it
is not picking better either.** Every group sits near a coin flip, and a
win rate on 67 has a standard error near 6pp, so none of these differ. The
fresh last-look refusals reading a little better than what opened is 28
instrument-days and is not evidence the check is costing money; it is also
not evidence it is earning any.

**The eight never-in-profit trips are ordinary.** 19.4% of opens never got
0.15% into profit, against 18-27% of everything refused. A trade that is
wrong from the start is the base rate of a coin-flip entry, not a selection
fault that a better filter would remove.

**The engine's own confidence does not sort outcomes over this window
either** (bar-open entry, which is unbiased for candidates nothing selected
intrabar; 606 instrument-days with a direction):

    confidence   <=0.30  0.30-0.45  0.45-0.60  0.60-0.75  >=0.75
    n               101        302         76         43      84
    win           52.5%      50.0%      59.2%      44.2%   47.6%
    gross        -0.030     +0.030     +0.220     -0.162  +0.043

No monotone relation, and the 0.75 band that the gate admits is
indistinguishable from the whole population (50.8%, +0.032). Three weeks is
thin, and a trend follower's selection is expected to show over trends
rather than sessions -- but on this record the gate is choosing which trades
to take without choosing better ones.

### ENTRY, TOO EARLY, TOO LATE: THE OWNER'S THREE, MEASURED, 2026-09-26

The owner framed the failure points as selection and entry, closing too
early, and closing too late. Each measured on the 76 shipped-arm trips from
the best (MFE) and worst (MAE) point reached between entry and exit, off the
lake's hourly high and low. The entry and exit bars are partial, which
inflates both excursions and makes a take-profit optimistic.

    excursions   MFE median 0.59%  p75 1.14%    MAE median 0.78%  p75 1.15%

    1) entry     never in profit (MFE < 0.15%)   8 trips   -137.50
                 26% of all losses
    2) too early winners capture a median 46% of their best;
                 11 of 31 keep under a third
    3) too late  reached >= 0.5% and closed at a loss   16 trips  -117.96
                 peaked at a median 0.65%, closed at -0.38%

**The finding under all three is the excursion size.** A typical trip swings
0.6% for it and 0.8% against it inside four hourly bars, several times the
edge a trip carries. So exits mostly act on noise, and "too early" and "too
late" are both true at once -- winners are cut before their best while other
trips give their whole gain back -- because an exit rule cannot tell a dip
from a turn at that scale.

**Stops lose at every level tried**, on real fills, confirming every earlier
measurement from the corrected-engine side:

    stop 0.50%  -668.01    0.75%  -439.96    1.00%  -369.81    1.50%  -72.51

**A take-profit is the one exit lever with a positive reading, and it is a
lead rather than a result:**

    take-profit 0.50%  -29.34   0.75%  +7.13   1.00%  +24.94
                1.50%  +74.77 (fires 11)       2.00%  -14.18 (fires 4)

Hump-shaped, eleven firings at its best point, a negative neighbour at 2%,
and priced optimistically. It agrees in direction with the 2026-09-04
corrected-engine screen, where banking at +2% of notional read +7.5pp inside
the 9.3pp floor. Under "one engine" it cannot be added to the dealing path
without engine support, and it cannot be measured properly while the harness
does not reproduce.

**AND IT DOES NOT SURVIVE ITS CONCENTRATION CONTROL**, run the same day:

    level   change   -best    -best2    H1       H2
    0.75%    +7.13   -36.75   -70.47   -29.03   +36.16
    1.00%   +24.94   -29.51   -57.74   +57.65   -32.71
    1.50%   +74.77    -0.81   -49.85   +69.65    +5.12

One trip carries every level; without it each is zero or negative, and 0.75%
and 1.00% change sign between halves. **So nothing on the live record says
how to exit better.** Stops lose, a take-profit is one trip, and signal exits
beat holding to the flatten (2026-09-26). What is left is entry -- the eight
trips that never got into profit -- and that is a question about selection
rather than exits.

### WHERE THE MONEY LEAKS, READ OFF THE ACCOUNT, 2026-09-26

The owner asked what the data shows about how to stop losing. Every cut of
the 76 shipped-arm trips, each with its concentration control, because the
harness does not reproduce and the account is the only trustworthy record.
Screens throughout; nothing is adopted on one.

**THE LOUDEST LINE WAS BETA, AND IT WOULD HAVE BEEN THE WORST CHANGE TO MAKE.**

    long   n=26   net -106.64   win 30.8%   without best two -152.35
    short  n=50   net +196.88   win 46.0%   without best two  +14.30

Robust to the control, and the obvious reading -- go short-only -- is wrong.
The book flattens daily, so the control is INTRADAY drift: the median
open-to-close move across the traded universe, per session. It was negative
on 8 of 14 sessions, heavily so from 09-08 to 09-17, roughly flat since.

    09-08..09-17  market falling   short +203.21 win 61.9%   long   +6.40
    09-18..09-25  market flat/up   short   -6.33 win 34.5%   long -113.04

**The short side's entire profit arrived while the market was falling, and
went when it stopped.** A trend follower short in a falling market is the
design working, not a selection edge. In the flat stretch the book lost on
BOTH sides at 30-35%, which is the real reading: no edge in either direction
once there is no trend to follow. This file already says direction is
genuinely unpredictable here; this is that, on real fills.

**THE EXITS ARE DOING THEIR JOB -- a clean negative.** Trades closed on
`signal` lost -104.53 and trades held to the flatten made +194.77, which
invites "stop exiting early". That comparison is selection: a trade whose
signal dies is a loser by construction. Asked as a counterfactual instead,
each signal-closed trip re-priced at the flatten against the broker's own
bid or offer for its side:

    as actually exited   -104.53      held to the flatten   -149.99
    per trip   mean -2.53   median +1.57   holding better on 11 of 18
    without the best one / two     -69.56 / -93.58

Holding usually gains a little and occasionally loses a lot, and the early
exits pay for themselves by cutting those. **The exit rule is not the leak.**

**Hold time and exit type are outcomes, not levers.** 4h+ trips made
+198.57 and 1-2h trips lost -95.09, but a trip lasts because its signal held;
the split cannot be traded on.

**15:00 UTC entries look bad** -- n=16, win 18.8%, -195.35 without the best
two -- and the cohort overlaps Thursday's churn round trips, which the fixed
last look now suppresses. Thin, confounded, and not acted on.

**What this leaves.** Every selection cut available on 76 trips is now read:
the cost of an instrument, the direction, the exit, the hour. None is a
lever. What the record shows is the shape this file has described since
2026-09-04 -- entries with a small real edge, a cost per trip about the size
of the deficit, and a trend follower that earns in trends and bleeds when
there are none. Deciding between the remedies for that -- a regime filter,
fewer and longer trades, a different gate -- needs a backtest, because the
forward record separates from noise in about 47 weeks. **The harness that
does not reproduce is the binding constraint on making money, not any
setting.** **Resolved the same day**: see the harness entry above.

### THE COST GATE STAYS OFF, AND I HAD RECOMMENDED THE OPPOSITE, 2026-09-25

**RETRACTED: my recommendation, made on 2026-09-23 and again on 2026-09-25,
to switch the cost gate on.** I called `max_spread_multiple` "built, unused,
and aimed at what the numbers say is the problem". It is not unused by
accident. `universe/screen.py` records in the field's own docstring that it
was switched OFF because it was **measured to lose money at every
threshold**:

    gate     excluded   net kept   net given up
    1.5x           10    101,265         17,181
    2.0x            6    107,842         10,604
    2.5x            1    116,598          1,848
    none            0    118,446              0

"A name is usually dear BECAUSE it moves, and movement is what this strategy
is paid for." I recommended reversing that twice without opening the file
that explained it. The recommendation never reached this file or the code;
it lived in conversation, which is where this file says the damaging
corrections tend to live.

**That measurement predates the 2026-09-04 look-ahead correction**, so by
this file's own rule it does not bind either -- which leaves the gate
unsupported in BOTH directions, and switching it on would change what the
account trades on no evidence at all.

**So the forward record was asked**, the only corrected-era evidence there
is. 76 shipped-arm trips, each joined to its instrument's recorded spread
median, cut at 15.87bp. Trip P&L is fill-to-fill, so it already PAYS the
spread:

    cheap  n=40   net  -37.00   per trip -0.93   win 45.0%   median  9.93bp
    dear   n=36   net +127.24   per trip +3.53   win 36.1%   median 20.98bp

    without best two    cheap -112.59    dear -55.33
    spearman, spread vs trip P&L   +0.049 on n=76, standard error ~0.115

**It points the same way as the docstring.** The dear names made money and
the cheap ones lost it. The dear-side advantage is two trips -- SLB +87.81
and UPS +100.64 -- and the correlation is nothing, so this is not evidence
FOR expensive names. But it is plainly no evidence for a gate, and a gate at
any of the levels above would have refused exactly those two, the best
trips on the record. **The gate stays `None`.**

**What survives of the cost argument I kept making.** The arithmetic that
cost per round trip is about the size of the per-trip deficit still stands
as arithmetic. What does not follow from it is that DEAR NAMES are the cost
problem -- here they are where the profit was. Cost is a property of
turnover and holding period at least as much as of the instrument, which is
what the 2026-09-12 and 2026-09-15 turnover entries measured, and none of
that is a screen setting.

### THE REFUSAL NAMES ITS WINDOW, 2026-09-25

The reporting defect found on Friday's reading, fixed the same night.
`open_allowed` is False for two unrelated reasons and both wrote "within the
opening window"; seventy of Friday's 167 such rows were the CLOSING window.
A refused open now carries `too near the session close to open` when that is
why, read from `session_ending` -- the same calendar answer that closed the
window, handed through from `session_end_windows` rather than re-derived.

**Split by the calendar rather than by the hour, and that is the reason it
was split at all.** A neutral label would have fixed the false statement
and still merged the two, leaving an hour-based heuristic to count them
apart -- and US clocks change on 1 November, moving the session an hour in
UTC, so that heuristic would mis-assign silently within five weeks.

`session_ending` decides nothing: `open_allowed` has already refused, and a
test fails the build if the label ever refuses an open on its own. Neither
reason is in `LAST_LOOK_REASONS`. Three mutations checked (M1810-M1812), all
caught.

**Two stale claims of mine were corrected on the way**, both created by the
2026-09-23 split and both still standing until tonight: the `closing_soon`
exemption in `tests/test_engine_models_dealing.py` said the engine expresses
that window as `close_delay_minutes`, which stopped being true when the
flatten got its own constant; and Friday's entry said the reason string fed
`LAST_LOOK_REASONS`, which it never did.

### THE PRE-REGISTERED READING RESOLVED: BRANCH ONE, 2026-09-25

Three outcomes were written into this file BEFORE Friday's session. The gap
collapsed, which was the first of them.

    >=0.75 band      n    engine     live       gap
    Tue, armed     180     0.796    0.448    -0.348
    Thu, disarmed    9     0.851    0.514    -0.337
    Fri, FIXED       5     0.797    0.794    -0.003

    every row on Friday
      AMD    open   engine 0.766  live 0.753  gap -0.014
      CMCSA  open   engine 0.849  live 0.845  gap -0.004
      QCOM   open   engine 0.803  live 0.800  gap -0.003
      AMAT   open   engine 0.795  live 0.794  gap -0.001
      LRCX   open   engine 0.769  live 0.773  gap +0.004

    collapsed (gap < -0.10)      0 of 5
    agreeing (|gap| <= 0.05)     5 of 5
    inverted (gap > +0.10)       0 of 5

    implied lost component, 3 x |gap|:  +0.041 to -0.012
    against 1.009 to 1.116 on Thursday, where saturation is 1.000

**The third branch is excluded as well as the second.** No reading came in
materially ABOVE the engine, so `band_lag = 2` is not overcorrecting and the
check is not now approving what the engine would refuse. That mattered more
than it sounds: an overcorrected check is worse than the defect it replaced,
because it fails OPEN.

**And the other bands did not move**, which is what says the fix is narrow
rather than a rescaling: `<0.40` reads -0.014 and `0.40-0.60` reads -0.001,
against +0.019 and +0.002 the day before.

**THE CHECK REFUSED NOTHING THE GATE HAD SELECTED.** Checked directly rather
than inferred from a median, because "the median agrees" and "nothing good
was refused" are different claims:

    'no longer clears the bar' refusals        85
      entered_bars_ago   2: 40   3: 30   4: 15
      at age 0                                  0
      engine confidence   median 0.432   MAX 0.476
      at or above the 0.75 gate                 0

Every refusal is a CHASE, and every one is far below the gate. So with the
band lag corrected the check approved 5 of 5 names the engine selected and
refused only decayed holds the engine was still intending. That is the job
description.

**THE CHURN IS GONE, which was the second thing an armed session was meant
to answer.**

    2026-09-24  opens 16 across 9 names   re-entries 7   closes 18
    2026-09-25  opens  5 across 5 names   re-entries 0   closes  5

Seven re-entries to none. The three largest losses on Thursday were all
churn round trips, so this is the mechanism that produced them being
switched off rather than a quieter market.

**AND THE STALE-INTENT LOOP IS BACK, exactly as predicted.** Disarming
removed it for free on 2026-09-23 -- a chase exists because the open was
refused -- so re-arming restores it, and the 85 chase refusals above are it.
It remains what this file has recorded since 2026-09-19: log volume, not
money. No chase created a blocked instrument-day then and none is claimed to
now.

**A REPORTING DEFECT, found while reading the refusals and not yet fixed.**
167 rows read `within the opening window`, by hour:

    13: 64   14: 33   17: 8   18: 21   19: 41

The 13:00 and 14:00 rows are the opening window. **The 17:00 to 19:00 rows
are the CLOSING window wearing the opening window's name**, because
`plan_orders` refuses on `open_allowed` and `schedule.app` sets that flag
False for both reasons. Seventy rows a day are labelled as something they
are not, in the store this project reads its refusal rates out of. It
changes no behaviour and it will be misread the first time somebody counts
opening-window refusals, which is the shape of half the retractions in this
file. Not fixed tonight: the reason string feeds `LAST_LOOK_REASONS`'
classification and splitting it needs its own test.

**RETRACTED 2026-09-25, same evening: the reason string does NOT feed that
classification.** `within the opening window` is deliberately absent from
`LAST_LOOK_REASONS` -- it is a limit, not the gate -- and
`test_a_limit_refusal_is_not_the_last_look` already asserts so. I stated the
dependency without opening the file, and it was the reason given for not
fixing a defect. **FIXED the same night**; see the next entry.

**THE MONEY, and the reading above does not improve it.**

    Fri  4757.91 -> 4736.00   -21.91   5 trips, 1 winner, realised -29.02 USD
      QCOM  -16.13 flattened   CMCSA -7.11 signal   AMAT -5.18 signal
      LRCX   -0.91 signal      AMD   +0.31 signal

    week 4805.16 -> 4736.00   -69.16   -1.44%
      Mon +3.96   Tue -44.14   Wed -1.72   Thu -5.35   Fri -21.91

    whole record  104 trips  win 39.4%  ratio 0.79x  breakeven 44.1%

**Five trips is nothing and a one-in-five day is nothing**, but the honest
summary of the week is that a diagnostic succeeded and the account still
lost money. The two are separate results and the first must not be allowed
to colour the second.

### THE FIX: THE LIVE CHECK'S BAND EXCLUDED THE WRONG BAR, 2026-09-24

The mechanism measured earlier today turns out to be an off-by-one in which
bar the breakout band excludes, and it is deterministic rather than a
reading about the market.

    donchian_bounds:  upper = high.rolling(55).max().shift(1)

    engine   decides on completed bar N   band = max(high[N-55 .. N-1])
    live     appends a provisional bar
             for the hour in progress,
             so its last row is N+1       band = max(high[N-54 .. N])

**The live band includes bar N's own high.** For a name that just broke out,
bar N's high IS the new band top -- and `close[N] <= high[N]` by definition,
so a quote equal to the decision bar's close cannot exceed it. **The
component reads zero on an unchanged price.** It is not measuring that the
breakout failed; it is asking whether the bar in progress is itself a NEW
breakout, which is a different question and is almost always no.

That is why the loss was exactly one saturated component, every time, on
exactly the names a 0.75 gate admits -- and why the 2026-09-14 entry found
all six names clearing the gate had a live breakout, 6 of 6. The two
findings are the same fact from opposite ends.

**`SignalConfig.breakout_band_lag`, defaulting to 1.** The live check is the
only caller that sets it, to 2, which puts its band where the engine's was.
An unchanged price then reproduces the engine's reading; a price that has
genuinely fallen back INSIDE the band still reads zero, which is the
distinction the check exists to make. Expressed in the engine's own signal
code and read from config, so no second implementation of the rule exists.

**THE ENGINE IS UNTOUCHED.** The default is 1, so no recorded figure moves.
Whether the engine's own one-bar breakout EVENT should instead be a
persistent STATE is a separate question with its own sweep, and nothing here
answers it.

**When the fix is correct, stated as a bound rather than assumed.** It
depends on the provisional bar sitting exactly one bar past the engine's
decision bar. Both of `ProvisionalRepository`'s paths maintain that -- the
update path writes into the lake's in-progress bar, the append fallback adds
one bar after the lake's newest completed one -- given that the engine
decided on the lake's newest completed bar, which `for_live_intent`
guarantees. A run one bar stale would leave a gap of two and the fix would
undercorrect by a third of a component; `decision_is_stale` already refuses
opens past two bar spacings, so that window is narrow and guarded.

**Five mutations checked (M1800-M1804), all caught.** The case is synthetic
and the answer is known by construction -- quiet bars with a band of real
width, one breakout bar, then an hour in progress at an unchanged price --
which is the form this file asks for on exactly this kind of off-by-one.
Two of my own fixture faults are recorded rather than quietly fixed: the
first version gave the quiet period ZERO band width, so `upper == lower` and
every price broke out one way or the other, and its "fell back inside the
band" case read -1, a breakdown, rather than the 0 it asserted. A fixture
that cannot express the case it is named for proves nothing.

**THE CHECK IS RE-ARMED, ON THE OWNER'S DECISION THE SAME EVENING.**
`last_look` is true again, one session after it was switched off.

I argued for leaving it disarmed: the readings are recorded either way, so
Friday would have verified the fix at zero risk to what the account trades,
and arming a filter on a computation nobody has yet seen work on real data
is how this project shipped an inert gate twice in one afternoon on
2026-09-10. **The owner's counter is that an armed session answers two
questions instead of one** -- whether the gap closes, AND what a working
check does to the re-entry churn that tripled the trade count today -- with
a weekend to read it before Monday. That is a better use of one session, and
the argument against it was about my confidence in the fix rather than about
any cost the owner had not already weighed.

**The failure mode is visible and cheap.** If the fix is wrong the account
goes quiet again, which shows up in the open count within a pass and is
reversed by one line. What it costs is a session, not a position.

**The reading is pre-registered here so it cannot be chosen afterwards.**
Tomorrow's rows, in the `>=0.75` band:

    gap collapses from -0.337 to near zero, and the two clusters merge
        -> the diagnosis is right and the check can be re-armed on evidence

    gap persists near -0.337
        -> the band lag is not the whole cause and the diagnosis is
           incomplete, whatever the synthetic case shows

    gap inverts, live reading materially ABOVE engine
        -> lag 2 is overcorrecting and the check would now approve what the
           engine would not, which is worse than the defect it replaced

Nothing is concluded before that, and the gate is not touched meanwhile.

### THE LAST LOOK LOSES A SATURATED BREAKOUT, 2026-09-24

The mechanism, established. It was a hypothesis yesterday and it is now
measured, on the account's own rows rather than on a reconstruction.

**WHY THE ACCOUNT'S ROWS AND NOT THE COMPONENT SCRIPT.**
`scratchpad/components.py --source broker` ran live today and was **INERT
for the second time**. Its "engine" arm reads the whole lake up to the bar
IN PROGRESS; the account's engine reads the newest COMPLETED bar over a
bounded six-month window through `for_live_intent`. So both of its arms were
the same wrong computation, every delta read ~0.000, and the one name in the
>=0.75 band agreed to +0.005. **A comparison whose two sides are identically
wrong reports agreement**, which is the 2026-09-10 no-op trap in a third
costume. The zeros are not evidence of health and are recorded as void.

**What the account recorded instead.** Approvals carry a reading from today,
so for the first time the distribution is not left-truncated -- and the check
is DISARMED, so nothing selects which names appear:

    ticker  engine   live    gap    3 x |gap|
    UPS     +0.754 +0.382 -0.372      1.116
    WFC     +0.861 +0.514 -0.347      1.042
    SCHW    +0.901 +0.556 -0.344      1.033
    GS      +0.777 +0.438 -0.340      1.019
    AXP     +0.791 +0.454 -0.337      1.012
    PGR     +0.842 +0.506 -0.336      1.009
    AMT     +0.769 +0.774 +0.004     -0.013
    TMO     +0.780 +0.789 +0.009     -0.026
    DHR     +0.831 +0.859 +0.029     -0.086

**`trend_strength` divides by three whatever the components read**, so
losing one costs exactly a third of its magnitude. `3 x |gap|` is therefore
the magnitude of what was lost, and the component is bounded in [-1, +1].

    six collapsed   median 1.026   min 1.009   max 1.116   sd 0.040
    three agreed    median -0.026
    in between      NONE

**The lost component is SATURATED**, to within three per cent, and nothing
tuned it to that. A noisy check spreads gaps continuously; a check losing one
saturated component produces two clusters and a hole, which is what this is.

**And the three that agree are not the 2/3-ceiling names.** A name whose
breakout is already zero cannot exceed (1+1+0)/3 = 0.667 and so could not
clear the gate at all. All three read ABOVE 0.667 -- 0.769, 0.780, 0.831 --
so their breakout is live and it SURVIVES the recompute. Six lose it, three
keep it; what separates them is not established.

**THIS CLOSES THE QUESTION THE OWNER ASKED ON 2026-09-23**, "not much
activity today", end to end. The 2026-09-14 entry established that the 0.75
gate is a breakout gate -- all six names clearing it had a non-zero breakout,
6 of 6 -- because a flat breakout caps strength at 0.667. The live check then
loses that breakout on about two names in three. **So the account was
refusing most of exactly what the gate selects, for a reason inside the
check rather than in the market.** The gap read -0.348 armed and -0.337
disarmed, so it was never an artefact of which names refusal selected.

**The measured case FOR the check is not overturned**, and is not quoted
either: refusing on a live quote removed 197 of 2,139 round trips whose
refused cohort won 36.0% against 50.4%, measured 2026-08-27 on a 0.35 gate,
before the feed switch and the corrected cost model. What is now established
is that at 0.75 the check refuses on a reading it computes wrongly.

**The fix is not taken tonight.** Making the live recompute see the breakout
the engine sees would re-arm a filter with a real measurement behind it, and
it changes what the account trades for the third time in two days. One
session of data stands behind the current configuration.

### DAY ONE OF THE NEW CONFIGURATION, 2026-09-24

Against the watch-list written down before the session.

**1. TRADE COUNT: +231%, PREDICTED +45%. WRONG AGAIN, AND THE METRIC COULD
NOT HAVE SAID OTHERWISE.**

    shipped-arm mean before today   4.8 opens/day
    today                          16

    16 opens across 9 distinct names
    re-entries (a name opened twice in one session)   7
    closes 18   signal 7   flattened 11

**The count is CHURN, not new names.** Seven of sixteen opens were second
entries into a name the account had closed earlier the same session. I
predicted +45% from `refusal_summary`'s 25 blocked instrument-days over
seven days -- and **that metric counts names that never opened at all**, so
it is structurally incapable of seeing a re-entry the check suppressed: a
suppressed re-entry looks like a name that DID open, earlier the same day.

So the figure was right for the question it answers and wrong for the one I
asked it. **Two wrong predictions in two days from the same store**, 8.8x
too high on Tuesday and 3.3x too low today, in opposite directions -- which
is worse than one error, because it means the reasoning was not anchored to
what the field measures either time.

**The re-entries are SMALL**, which is what keeps the cost from matching the
count: DHR re-opened at 0.2 units against 14.5, TMO 0.2 against 3.5, SCHW
2.3 against 39.1. The decayed trim shrinks the second entry. The spread bill
therefore scales with notional rather than with the 3.3x headline.

**2. THE READINGS: the gap persists with the check disarmed.** -0.337 today
against -0.348 yesterday, on rows nothing selected. That is the pre-
registered test passing: had the gap closed, the collapse would have been an
artefact of measuring refusals only, and disarming would have been wrong.

**3. HIT RATE: 43.8% today, 40.4% over 99 trips.** Breakeven needs 44.5% at
current sizes. Today is the first session at or near it, on 16 trips, which
is nothing.

**4. RETURNS: flat.**

    balance   4763.26 -> 4758.00    -5.26
    realised (USD, fill-to-fill)    -6.08   16 trips, won 7 lost 9
    mean win +18.80  mean loss -15.30  ratio 0.81x

**And one trip carries it**: UPS +82.21 of a -6.08 total, so without it the
day is -88.29. The same concentration this file records at every timescale,
now at daily resolution on a single session.

**The three biggest losses are all churn round trips** -- DHR -48.87, TMO
-33.81, AXP -32.18, every one opened 14:17 and closed on `signal` at 15:18
or 16:19. Opened large, signal died inside an hour, closed at a loss,
re-entered small. That is the cost of the re-entries showing up in the P&L
rather than in the spread bill, and it is the thing to watch before the
count.

**CORRECTED 2026-09-26: the signal did not die.** The engine's closing
window took a live run's newest bar as the session's close, so an hour
after an entry that entry sat "an hour from the close" and was refused
retroactively; the engine's book dropped a position the account held and
the next pass closed it "on signal". The live runs' own trade logs for AXP
and PGR that afternoon show no position at all. Fixed in the engine; see
the 2026-09-26 harness entry.

**THE SESSION-END SPLIT WORKED AS CONFIGURED.** The flatten fired at
19:32:27 -- the first pass after 19:30 -- closing eleven positions, against
a calendar close of 20:00. The last open was 17:15 and a name wanting to
open at 19:17 was refused. An hour now separates the last permitted open
from the flatten where yesterday there was nothing.

### THE OWNER'S TIMING HYPOTHESIS, MEASURED AGAINST THE ACCOUNT, 2026-09-23

Proposed: open only in the first two hours of the session, then hold until at
most thirty minutes before the close. **The forward record says the opposite
about the first half, and cannot answer the second half at all.**

**WHY THE ACCOUNT AND NOT A SWEEP.** The research harness does not reproduce
the recorded battery and this file forbids reading a parameter claim off it
until it does. The account's own fills are not hostage to that. They are also
55 trips, which cannot decide anything -- so this is a SCREEN and is labelled
one, and the rule stands that nothing is adopted on one.

    opened within 2h of the open   n=31  total   +7.92  mean +0.26  win 29.0%
    opened later                   n=24  total +117.42  mean +4.89  win 58.3%

    median held   first 2h  273 min      later  122 min

**AND THE CONCENTRATION CONTROL REVERSES THE EARLY WINDOW ENTIRELY.** This
book's profit is concentrated enough that one trip can manufacture either
side, so each side is re-read without its best days:

    first 2h   without best   -87.76   without best two  -174.66
    later      without best   +72.34   without best two   +32.99

The early window's small positive is one trip; strip it and it is deeply
negative. The later window survives both trims. **The proposal would have
removed 24 trips worth +117.42 and kept 31 worth +7.92.**

**THIS INDEPENDENTLY REPRODUCES A FINDING THIS FILE HAD WRITTEN OFF.** "Late
entries are the good ones", 2026-09-01: a trade opened with two bars left
averaged +11,851 at 52.2% against +810 at 45.1% opened early. That was
measured on the FLAWED engine, and this file lists it among the results made
uncertain by the look-ahead correction. It has now appeared again in the
corrected era, on real fills at real spreads confirmed by a counterparty,
by a completely different method. **Two independent routes to one effect is
materially better evidence than either alone**, and it is the same standard
this file applied to the morning filter when the sixteen-feature model
agreed with the sweep.

It also explains the shape rather than just reporting it: an early entry is
held a median of 273 minutes and a later one 122, so the early cohort is
paying more exposure for a worse win rate. And the morning filter -- SKIP the
first N bars, the mirror image of this proposal -- measured +81.4pp before it
was closed as the last look showing through. Three readings now point the
same way.

**THE SECOND HALF CANNOT BE MEASURED AND THAT IS THE USEFUL PART.** Moving
the flatten from 19:00 to 19:30 needs the price at 19:30 against 19:00. The
decision lake is HOURLY -- the 19:00 bar spans 19:00-20:00, so 19:30 is
inside a bar and invisible -- and `livequotes` holds only `latest.json`, a
snapshot with no history. **Nothing on the box can answer it.** The engine
cannot either: it models the flatten as exiting at the open of the session's
last bar, which is 19:00, so a half-hour finer is below its resolution.

What the flatten is doing today, for what it is worth on 48 observations:

    closed by the flatten     n=48   total +149.01   mean +3.10   win 41.7%
    closed by anything else   n= 7   total  -23.67   mean -3.38   win 42.9%

That is not an argument either way about 19:30. It says the flatten is not
obviously destroying value, and nothing finer.

**So the honest route to the owner's second question is to start collecting.**
A 5-minute series on the traded names would answer it in a few weeks, and
would also settle `MIN_SESSION_MINUTES = 30.0`, which this file has carried as
"provisional and unmeasured" since 2026-09-10 and which the livecheck
docstring says is "measurable from the 5-minute lake -- not yet done". Once
started it is not stopped, which is this project's own rule and the reason to
start it deliberately rather than as a side effect. **SUPERSEDED 2026-09-28:
a series collected for one question ends when the question is answered.**

**NOTHING IS CHANGED.** The proposal is not adopted, and neither is its
opposite: the early-window cut is a 55-trip screen and this file's own rule
is that a finding is re-measured through the engine as `ExecutionConfig`
settings before it ships -- which the harness currently cannot do
trustworthily. What HAS changed is that "open early, hold long" now has
evidence against it from two independent directions rather than one
discredited one.

### THE CONFIGURATION CHANGED, ON THE OWNER'S DECISION, 2026-09-23

"We know the current configuration isn't working and it's a virtual account.
Let's change it to something sensible and see what happens rather than losing
more time on a known-poor system." Three changes, all in the dealing path,
none of them touching a rule the engine owns.

**1. THE LAST LOOK IS OFF, AND STILL REPORTING.**
**SUPERSEDED 2026-09-24: it was re-armed the following evening**, once the
band-lag defect behind the evidence below was found and fixed. It was off
for one session. `strategy.last_look`
defaults **True** -- a safety check that is off unless somebody switches it
on is not a safety check -- and `config.toml` switches it off, the way live
dealing needs its own variable.

The evidence is the band table recorded above: agreement to within 0.006 in
every confidence band below the gate, and -0.348 at and above it on n=180.
The check only ever runs on names the engine wants to OPEN, and those are
>=0.75 by construction, so it is suspect across its whole domain of
application rather than at one edge of it.

**The reading is still taken and still written to the row.** Reported, not
enforced -- the same pattern as `entered_bars_ago` and the decayed trim.
Switching the check off must not switch off the evidence that says whether
doing so was right, which is exactly why this file declined to silence the
stale-intent loop: "the noise it removes is the only thing making the
divergence visible". The decision remains falsifiable.

**It removes the stale-intent loop for free**, without a second rule. A chase
exists BECAUSE the open was refused, so a name that opens on its first pass
is never chased. `tests/test_stale_intent_is_visible.py` still holds; nothing
started enforcing an age.

**And it aligns the engine with the account for the first time.**
`ExecutionConfig.entry_recheck` defaults False and is not wired into
`_execution_config`, so with the live check ON the backtest modelled a system
one filter short of the one that dealt. That divergence is now closed in the
direction of agreement rather than by adding a filter.

**2. THE FLATTEN AND THE NO-OPEN WINDOW ARE TWO CONSTANTS.**

    flatten_minutes_before_close = 30   flatten at 19:30
    close_delay_minutes          = 90   stop opening at 18:30

They were one, and the last permitted open fell on the same instant as the
flatten. `schedule.app.session_end_windows` now answers the two questions
separately, and 0 falls back to the opening constant so an unchosen
configuration behaves as before.

**NEITHER IS MEASURED AT ITS NEW VALUE.** 30 is the owner's figure and cannot
be measured on this box: the decision lake is hourly, the 19:00 bar spans
19:00-20:00, so 19:30 is inside a bar; the engine models the flatten as an
exit at the open of the session's last bar; and `livequotes` holds only a
snapshot. A 5-minute series would settle it and none is collected.

What supports widening rather than narrowing is the entry-timing reading
recorded above: late entries are the better cohort and the old boundary was
truncating them.

**3. NOTHING ELSE MOVED, DELIBERATELY.** The gate stays at 0.75, the
breakout dilution stays, the universe stays. 0.75 sits on diluted strength
and this file records that the gate and the dilution must not be changed
apart; changing three things in the dealing path already makes attribution
hard, and changing what the engine selects as well would make it impossible.

**MY OWN WARNING AGAINST THIS WAS WRONG BY A FACTOR OF SIX, AND IT NEARLY
DECIDED IT.** I told the owner that switching the last look off would take
opens from 24 to about 212 over three days, "8.8x", and argued against it on
that basis. That conflated refusal EVENTS with INSTRUMENT-DAYS -- the error
this file documents in three separate places, including "raw rows
triple-count a name refused twice before it opens" and the whole 2026-09-19
retraction about the loop creating no instrument-days. `refusal_summary`
reports **25 blocked instrument-days over seven days** against roughly 56
opens a week, so the real figure is about **+45%**. An argument built on a
number is only as good as the number, and this one was six times too big in
the direction that defended the status quo.

**THE FORWARD RECORD RESTARTS FROM TODAY'S CLOSE**, at 4,763.26, for the same
reason it restarted on 2026-09-01 and 2026-09-08: the account is trading a
different configuration. Week 39's -41.90 belongs to the old one.

**WHAT TO WATCH, in the order it should appear.**

1. *Trade count.* Expect roughly +45% on opens, not 9x. A materially larger
   jump means the instrument-day arithmetic above is wrong again.
2. *Whether the readings keep collapsing.* `live_confidence` is still
   recorded on every open and refusal. If the >=0.75 gap stays near -0.348
   with the check disarmed, the check was wrong and disarming it was right.
   If it closes, something else changed and the change needs re-reading.
3. *Hit rate.* 39.8% over 83 trips. The book needs about 44.3% to stop
   losing at current sizes and about 47% for roughly 20%/yr -- which is the
   number that matters, because the owner's aim is gains rather than
   breakeven.
4. *Returns.* Still 47 weeks before a forward result separates from noise,
   and this restart resets that clock again.

**AND THE THING THAT DECIDES THE SIZE OF ANY GAIN IS NOT ANY OF THESE.** The
book runs a mean gross leverage of **0.858x against its own 3.5x cap**, so it
is using about a quarter of the size it is permitted. Leverage multiplies
expectancy and does not create it, so the order is: get expectancy positive,
establish it is not noise, then size into it. Sizing into a negative
expectancy is the fastest way to lose the account, and the caps are what have
been preventing that.

### THE PRE-REGISTERED READING CAME IN, AND IT IS THE BAD BRANCH, 2026-09-23

Asked why the account was quiet, why the week was drifting down, and why the
open trades closed early. Three questions, three separate answers, and the
first is the serious one.

**THE READING, taken on the field shipped 2026-09-19 and pre-registered the
same day so the verdict could not be chosen afterwards.** 727 refusals
carrying a live reading, three sessions, shortfall measured against each
row's OWN recorded bar:

    engine band      n    live     gap
    <0.40           69   0.393  +0.006
    0.40-0.60      397   0.455  -0.000
    0.60-0.75       23   0.667   0.000
    >=0.75         180   0.448  -0.348

**Agreement to a thousandth in every band except the top, which collapses by
a third.** That is the 2026-09-10 provisional-bar signature almost exactly:
it read **-0.324** that day, on n=2, and **+0.001** after the fix. This is
n=180.

The pre-registration named two outcomes. "Clustered just under the bar" is
marginality and expected of a gate at the 90th percentile; **1.6% of fresh
refusals sit within 0.05 of the bar**, so it is not that one. "Collapsing
toward a third of the engine's" is the failure returning; the ratio here is
0.567 of engine, not a third, but the GAP matches 09-10 to two decimals.

**Flat across the hour** -- -0.344 at :10-19 through -0.350 at :50-59 -- so
it is not a thin provisional bar early in an hour, which was the obvious
benign explanation and is now excluded.

**Split by entry age, because pooling could not answer it.** A chase is a
name the engine entered hours ago whose signal has had a session to decay, so
a large shortfall there says nothing about the live check:

    fresh (age 0)   n=188   engine 0.787   live 0.455   live/engine 0.567
    chase (age >0)  n=481   engine 0.448   live 0.450   live/engine 1.000

The chases agree PERFECTLY. The check is not globally broken; it disagrees
only where the engine reads high, which is the same statement as the band
table arrived at from a second direction.

**THE SAMPLE IS THE REFUSALS, AND THAT IS A DEFECT I INTRODUCED.** The field
was populated in the `refuse()` path alone, so a name the gate APPROVED
recorded nothing. The >=0.75 row above is therefore that band's left tail by
construction -- names selected FOR having read low -- and two pictures
survive it: a continuous check whose noise pushes marginal names under, or a
bimodal one that either agrees or loses a third. Those mean opposite things.
**24 names opened in the three days**, so something clears the bar, which
already rules out the total blockage of 2026-09-10 (where the highest reading
in the whole book was 0.656) and rules out nothing else.

`tests/test_the_refusal_records_how_far.py` NAMED this risk and did not cover
it: `test_an_approval_also_carries_its_reading` asserts that `holds` returns
a reading on approval, and its docstring says reading only refusals "would
describe the left tail... and call it the whole distribution". Then only the
refusal path was wired. A check on what went in where the failure was in what
came out -- the fifth appearance of that shape this month.

**FIXED the same day.** The approval carries `entered_bars_ago`,
`engine_confidence`, `live_confidence` and `confidence_bar` too, and
`refusal_summary` reports `cleared_median` and `cleared_sample` beside the
shortfall. The two halves make the distribution readable: a continuous check
cuts its own distribution at the bar, a collapsing one leaves a hole through
it. Five mutations checked (M1780-M1784), all caught, the bridge wiring
exercised through the real `plan_orders` because **M1771 survived a source
check on this very field**.

**THE MECHANISM IS A HYPOTHESIS AND IS NOT MEASURED.** On 2026-09-14 all six
names clearing 0.75 had a NON-ZERO breakout, 6 of 6, while breakout is
exactly zero on 83% of names; `trend_strength` counts a zero breakout in the
denominator at full weight, which is what makes (1+1+0)/3 = 0.667 a hard
ceiling under a 0.75 gate. And `advisor/livecheck.py` says in its own
docstring that the provisional bar understates range, "which matters only to
the breakout component", calling that the conservative direction. If the live
recompute loses a breakout the engine had, strength falls about a third for
exactly the names that can clear the gate and agrees everywhere else -- which
is the whole table. Consistent with it: the 23 names already pinned at 0.6667
agree to 0.000, having nothing left to lose.

Read off the lake the same evening, which supports the structure without
testing the mechanism: median breakout is **+0.000 in every band below 0.75**
and **-1.000 in the >=0.75 band**.

**The decisive run needs a live session and has not been made.** An offline
attempt was **INERT and is recorded as such**: with the market shut the
provisional bar was not appended at all (`provisional=False`), so both arms
were identical and every delta read +0.000. That is the 2026-09-10 trap --
"the first calibration fed the lake's own close in, so the update was a no-op
by construction and every gap read exactly 0.000, which reads as a fix
working perfectly". The zeros mean nothing and are not evidence of health.
`scratchpad/components.py --source broker` runs the two arms differing only
in the repository, at the next open.

**NOTHING IS CHANGED IN THE GATE.** 0.75 sits on diluted strength and this
file records that the gate and the dilution must not be changed apart.

### THE FLATTEN FIRES AN HOUR EARLY, 2026-09-23

Reported by the owner as "the open trades seemed to close very early today",
which they did.

    18:30:21  WFC  open   82.39
    19:00:31  WFC  close  82.26   flattened before the session close

**Thirty minutes of exposure for a full round trip.** Verified against the
calendar the dealing pass itself uses rather than assumed: `next_close` is
**20:00 UTC**, the market was still open at 19:50 UTC, and the flatten ran at
19:00:31. (The owner reads BST and saw 20:00; 19:00 UTC and 20:00 BST are the
same instant, and the bell is 21:00 BST.)

**One constant is doing two jobs.** `close_delay_minutes = 60` documents
itself as "Refuse to OPEN within this many minutes of the session close" and
has its own measurement behind it in that role -- 7.6pp of return, inside the
floor, for drawdown 10.5% to 7.3%. But `schedule/app.py` computes
`closing_soon` from it and `bridge.plan_orders` uses that same flag to
trigger `flatten_before_close`. So the no-open window and the flatten fire on
**the same boundary**, with no gap between them: an open permitted at 18:59
is flattened seconds later. This file's description, "stops opening 60
minutes before the close, flattens at the bell", is wrong -- it flattens 60
minutes before the bell, and the account has spent the last hour of every
session flat since 2026-09-06.

**It is not currently costing much and it is not yet changed.** The engine
models the flatten as exiting at the open of the session's LAST bar, which on
a seven-bar session is 19:00 -- so account and backtest happen to agree
today, by coincidence between a clock setting and the bar grid rather than
because anything ties them. Moving `close_delay_minutes` would move the
account and not the model. That is "one owner per threshold" broken, and the
fix is a separate setting for the flatten with its own measurement, not a
quiet edit: changing it changes what the account holds.

### THE WEEK IS ONE DAY, AND SO WAS THE LAST ONE, 2026-09-23

The owner's read -- "same story last week though, I see a pattern forming" --
measured rather than agreed with. **The pattern is real and it is symmetric,
which is the part that changes what it means.**

Shipped configuration only (week 37 on; week 36 ran a different universe and
sector cap and must not be pooled):

    week 37   net  +81.15   biggest day Tue  +60.65  =  75% of net
    week 38   net  +97.16   biggest day Thu +106.18  = 109% of net
    week 39   net  -52.96   biggest day Tue  -58.89  = 111% of net

One day carries the week in all three. **It carried two of them UP.** Net
over the shipped arm is **+125.34** across 12 days, two weeks up and one
down. This is the concentration this file already records at every other
timescale -- six months of 43 carry nine-tenths of the compounding, ten per
cent of weeks are the whole result -- arriving at daily resolution, where it
should be expected rather than read as a new failure.

**No weekday signal.** Tuesdays look terrible pooled (-249.58) and that is
almost entirely week 36's -234.36, a different configuration. On the shipped
arm Tuesdays are -15.22 over three days.

**The one cut that points somewhere: the busier the day, the worse it goes.**

    busy days (>= median trips)   n=6  trips 43  net  -44.47   per trip  -1.03
    quiet days                    n=6  trips 12  net +169.82   per trip +14.15

    dropping each side's best day    busy  -65.12   quiet  +63.64
    dropping each side's best two    busy  -73.32   quiet   +2.99

**The quiet-day advantage is two days and does not survive; the busy-day loss
DEEPENS as the best days are stripped.** That is the direction this file
already predicts -- the shipped configuration is believed net-negative
because cost exceeds gross, so more trading should mean more loss -- and it
is 12 days, which is a lead and not a result. The pooled version of this cut
was nearly reported and would have been worthless: the two worst days in the
whole record are both busy AND both in week 36, so it would have been the
configuration split wearing another name.

**THE TRIP SUM AND THE BALANCE DISAGREE BY ABOUT 112, AND MY FIRST FIGURE
FOR IT WAS WRONG IN TWO WAYS.** Both errors were mine and both flattered the
finding, so they are recorded before the residual is.

**RETRACTED WITHIN THE HOUR: "-142.87 unexplained, against 173 close rows and
three unpriced".** Neither number was right.

* `completed_trips` returns P&L **in the instrument's currency**, and says so
  in its own docstring -- "deliberately not converted... nothing here needs
  the absolute figure, only the sign". This is a book of US equities in a
  sterling account, so a USD sum was set against a GBP balance change.
* The "173 close rows" was counted without filtering `kind == "result"`, so
  it counted the plan row AND the result row for every action. The real
  figures are **89 confirmed closes, 3 without a level**, out of 181 result
  rows against 6,474 plan rows.

Restated, with the lake's own GBPUSD of 1.3242 rather than an invented rate:

    whole record   trips -124.93   balance -236.74   residual -111.81
    shipped arm    trips  +94.66   balance  -17.53   residual -112.19

**The two residuals are the same number**, so the pre-2026-09-08 era
reconciles to about zero and essentially the whole shortfall sits in the
shipped era -- roughly 2 per trip over 55 trips. Candidates, none tested:
6 closes that find no open and 3 opens that find no close, 6 resizes which
the pairing does not represent at all, and financing, which is in NEITHER
figure because a trip is fill-to-fill. Bounded and open rather than
diagnosed.

**What survives is that the fill-to-fill figure is sound for RELATIVE cuts**
-- which is all its docstring ever claimed -- and unusable as a sterling
total. The balance remains the only quotable forward number.

**The win/loss ratio has crossed below 1.0 for the first time**, which is the
tripwire this file has carried since the look-ahead was corrected: 2.33x in
week one, 1.13x on 09-12, **0.80x on means over 83 trips**. On medians it is
0.99x, so the inversion is carried by a few large wins rather than by the
whole distribution, exactly as last week.

### THE DEPLOY RE-EXEC HAS NEVER WORKED, 2026-09-19

Found by reading the box after deploying the session guard, not by the
suite, and it is the more serious of the two findings that afternoon.

    cfdinvest-deploy.service
      Active: failed (Result: exit-code)
      Process: ExecStart=/bin/bash .../deploy.sh (code=exited, status=126)

**126 is "found but not executable".** Line 188 runs the pulled script as a
program -- `exec "${REPO_DIR}/deployment/deploy.sh"` -- and
`deployment/deploy.sh` is mode **100644** in git, at every commit checked,
INCLUDING 6618a01, whose entire subject was fixing this same re-exec. The
pinned copy at the top of the file works only because it `chmod +x`es
itself first.

**It fails only on commits that change deploy.sh**, because every other
deploy skips the branch entirely. That is why it sat unnoticed: the
condition for the bug is the condition for the code path.

**What it cost, twice, on 2026-09-19.** Both deploys fetched, reset to the
new revision, logged "deploy.sh changed in this pull -- re-running the new
one", and stopped. Units were not reinstalled, services were not restarted,
and the verification block -- the half this project added precisely because
"a deploy that does not check what it produced is a deploy that can fail
quietly" -- never ran. The box carried the new code only because every
service is `Type=oneshot` against an editable install, so the timers pick it
up regardless. The dashboard, which is `Type=simple`, was not restarted.

**IT ALSO EXPLAINS A SILENCE THAT WAS BLAMED ON SOMETHING ELSE.** The
session guard's new permit-path log line did not appear after its own
deploy, which read as the guard failing to log. The guard was never reached:
the re-exec'd copy never started.

**RETRACTED at 2026-09-14: "the fix carries the starting revision across the
re-exec".** The carrying is implemented correctly and the path it runs on
dies at 126, so `psutil` was installed that day by the *next* deploy rather
than by the fix. `tests/test_deploy_installs_dependencies.py` asserted the
script's TEXT -- that the variable is exported and read -- which is a check
on what went in where the failure was in what came out. Same shape as the
five recorded on 2026-08-29, and it is why that entry's own conclusion,
"tested two ways, because neither alone is enough for a shell script", was
still one way short: neither way ran the re-exec.

Fixed by going through the interpreter, `exec /bin/bash "...deploy.sh"`,
which is how the systemd unit already invokes the script and does not depend
on a file mode that git on Windows will not reliably carry. Guarded by
`test_the_reexec_actually_executes`; M1723 checked by restoring the old form
and confirming the test fails.

**The verification is the deploy that carries it**, since that commit
changes `deploy.sh` and therefore takes the re-exec path -- and the session
guard's permit line appearing afterwards proves both fixes at once. Evidence
from the box rather than from the suite, which is the only kind this
particular bug was ever going to produce.

### THE DEPLOY WAITS FOR THE CLOSE, 2026-09-19

Built on the owner's instruction, after the 2026-09-16 finding that a push
to main deploys within seconds and nothing enforced "do not deploy during a
session" -- a rule this file has carried since 2026-09-10, when nine deploys
cost roughly four dealing passes, and which had already been broken twice on
2026-09-14 at 19:25:00Z and 19:39:33Z, thirty-five and twenty-one minutes
before the close.

**Three parts, and the third is what makes it safe rather than worse.**

    the question   `cfdinvest-schedule market-open` answers in its EXIT
                   CODE: 0 open, 1 closed, 3 could not tell. It calls
                   `scheduler.open_assets`, which the dealing pass already
                   asks before every pass -- a caller, not a second opinion.

    the guard      `deploy.sh` proceeds only on exactly 1. Open refuses, no
                   universe refuses, an unreadable calendar refuses.

    the visibility `check_deploy_is_current` reports the box as behind the
                   repository, so a deferred deploy is not a silent one.

**UNKNOWN IS NOT CLOSED.** A guard that waves the deploy through when it
cannot read the calendar is the inert gate this file records twice in one
day -- first so strict nothing could pass, then so inert everything did --
and it is the same shape as the margin guard that "disables itself when a
field is missing reads as protection while providing none".

**THE PLACEMENT IS LOAD-BEARING AND IS THE WHOLE ARGUMENT.** The guard sits
AFTER the fetch and BEFORE the reset. A guard alone would trade "a deploy
landed mid-session" for "the box quietly runs last week's code", and the
second is worse -- it is the 2026-09-12 MemoryHigh finding word for word:
"the repository, the tests and the deploy all described one configuration
and the machine ran another." Refusing after the fetch moves origin/main on
disk while HEAD stays put, so the divergence is real, local and visible;
refusing before it would leave the two identical and the deferral silent.

That is also why `read_deployed_revisions` does NOT fetch. The deploy has
already fetched by the time a refusal happens, so the comparison is
answerable from disk -- and a health check that reached the network would
report the box unknowable whenever the network was, for a reason that has
nothing to do with the box.

**The override is deliberate and differently worded**, the way live dealing
needs a second variable: `CFDINVEST_DEPLOY_INTO_OPEN_MARKET=1`. The rule has
always carried its exception -- the 2026-09-10 deploys were recorded as
correct precisely because what was running was placing wrong trades -- and a
guard with no way past it would have blocked the one deploy that mattered.
The refusal prints the override, the revision the box is staying on, and
that monitoring will report it until a deploy succeeds.

`check_deploy_is_current` is a WARNING rather than critical. Being a commit
behind is normal for the minutes between a push and the deploy, and all
session if the guard refused. What it must never be is invisible.

**A MUTATION SURVIVED, AND THE TEST WAS WRONG RATHER THAN THE MUTATION.**
M1762 removed the guard's invocation, replacing it with `true # market-open`
-- and the test passed, because it asserted `"market-open" in source` and
the substring was still there, in a comment. That is the
`entered_bars_ago` / `entered_bars_ago_renamed` trap again, and the
unit-file assertion that once passed against a commented-out line. It is the
third appearance of the same shape and it was found by the mutation rather
than by reading. The check now requires an uncommented line that invokes the
command. Six mutations, all caught after the fix.

**What this does not do.** It does not stop the webhook firing, and does not
try to: the listener writes a request, the deploy decides. One choke point
is better than two places that could disagree about what a session is, and
`deploy.sh` is the one every path goes through -- webhook or hand.

### THE STALE-INTENT LOOP IS REAL, LARGE, AND COSTS NOTHING, 2026-09-19

Asked to look at it as the last open item. Measured at last, using the
`entered_bars_ago` field added on 2026-09-12 for exactly this and left
unread since. **The loop exists and is bigger than anyone guessed. It also
explains none of what it has been credited with.**

Refusal events joined to the intent line of their own pass, five sessions,
`LAST_LOOK_REASONS` deciding which refusals belong to the gate:

    last-look refusal events                     790
      age 0   a fresh signal the quote refused   233   29.5%
      age >0  the engine chasing an entry        557   70.5%

    age of the chase, completed bars   1:163  2:143  3:138  4:113
                                       median 2, max 4

**Seven in ten refusals are the same decision being re-taken.** Per day the
inflation runs 2.3x to 4.8x -- on 2026-09-18, 80 fresh refusals produced 291
chases.

**AND IT CREATES NOT ONE ADDITIONAL BLOCKED INSTRUMENT-DAY.**

    instrument-days refused only while STALE      0
    instrument-days refused only while FRESH     10
    both in the same day                         20

    fresh refusal came first                     20 of 20, no exceptions
    hours from first fresh refusal to last chase median 4.6, max 4.7

Every chase is an ECHO. The engine enters on a bar, the last look refuses it
there, and the engine then holds a position the account never got while the
account re-attempts the same open for the rest of the session. The decision
was taken once, at age 0; everything after it is repetition.

**So the claim this file has carried since 2026-09-10 is WRONG, and it was
repeated on the morning of 2026-09-19 before this was measured.** That claim:
the last look's blocked-outright rate -- 20.7% in week one, 47.1% on 09-12,
52.8% this week -- is "what the stale-intent loop is measuring".

It is not. `refusal_summary` collapses passes to INSTRUMENT-DAYS, and the
loop does not create instrument-days; it only repeats within one. The
cross-check is exact and comes from two independent readings: 10 fresh-only
plus 20 both is 30 refused instrument-days, and `refusal_summary`
independently reports 19 blocked plus 11 opened-anyway, also 30.

**The refusal rate is therefore unexplained again**, and it is the real
open item. 30 of 36 instrument-days refused, with `not re-checked`
appearing zero times -- so the gate is forming opinions and refusing on
them, and the cause is not the loop.

**RETRACTED SAME DAY: "against 18.7% modelled" is a comparison this file
forbids, and it was made four times before anyone checked.** The sentence
above originally carried it. Fifteen hundred lines further down this file
already rules on it: "the 2026-09-03 last-look figures -- 18.7% modelled,
20.7% measured -- describe the 0.35-gate configuration on a check that has
since been shown unable to reach 0.75. They must not be quoted against the
current setup."

So **52.8% has nothing established to be high against.** No modelled
refusal rate exists for a 0.75 gate, and the measured one from the
account's first week was taken on the 0.35 configuration, on a check later
shown unable to reach 0.75 at all. Quoting them together compares two
different systems, which is the error this file spends most of its length
guarding against, committed here in the act of writing the guard.

**AND A HIGH RATE IS WHAT THE 0.75 GATE PREDICTS**, from figures already
recorded rather than from anything new. The 2026-09-14 entry measures the
gate at roughly the **90th percentile** of the strength distribution, with
a median confidence of 0.34 among names carrying a direction. Everything
clearing 0.75 is therefore in the extreme tail and marginal by
construction, and a marginal reading is one a small adverse move in the
live quote knocks below the bar. A re-check against a bar in progress
should refuse most of what a 90th-percentile gate admits. That is a
mechanism, not a measurement, and it is the hypothesis to test rather than
the answer.

**ONE NUMBER WOULD SETTLE IT AND IT IS NOT KEPT.** `livecheck.holds`
computes the live confidence, compares it against the bar, and returns
`(False, "no longer clears the bar")` -- discarding the reading. So the
record says THAT a name fell below the bar and never HOW FAR. The two
outcomes look identical in the store and mean opposite things:

    clustered just under 0.75    marginality, expected of this gate,
                                 not a defect
    collapsed to 0.3-0.5         the 2026-09-10 provisional-bar failure
                                 returning, where every live reading came
                                 in a third low and the gate had a pass
                                 mark the check could not reach

This is the same shape as `entered_bars_ago` before 2026-09-19: a number
that reaches a decision and not the record, so the question can only be
answered by re-running the check rather than by reading what happened.

**BUILT the same day.** `livecheck.holds` now returns
``(ok, why_not, live_confidence)``, and a refusal row carries three numbers
rather than none:

    engine_confidence   what the engine decided on
    live_confidence     what the re-check actually read
    confidence_bar      THE GATE IN FORCE AT THAT MOMENT

**The bar is on the row because of this very retraction.** A reading
without its threshold cannot be read later, which is exactly how 18.7% and
20.7% came to be quoted against a 0.75 gate they predate. A row carrying
its own bar cannot be misread that way whatever the gate does next, and
`refusal_summary` computes `shortfall_median` against each row's own bar
rather than against today's configuration -- so a future gate change
cannot silently corrupt every earlier refusal.

``None`` is never ``0.0``. Zero is a confident statement that the signal
died, and the summary would fold it in as a full-bar collapse --
manufacturing the failure the field exists to detect.

Five mutations checked. **M1771 survived first time**: every test built an
`Intent` directly, so the bridge's wiring was never exercised and a field
that is always ``None`` is the same as no field. It is now tested through
the real `plan_orders`, which is stronger than the source assertion that
would otherwise have been reached for -- source checks failed twice on
2026-09-19 alone, M1762 passing against a call replaced by
``true # market-open``.

Changing `holds` broke two existing tests that unpacked two values. They
are adapted rather than weakened, and one now asserts the new property that
an absent reading reports ``None``.

**What it will say, and the reading is pre-registered here so it cannot be
chosen after the fact.** Shortfall clustered just under the bar is
marginality -- what a gate at the 90th percentile of the strength
distribution should produce, and not a defect. A large shortfall, with live
readings collapsing toward a third of the engine's, is the 2026-09-10
provisional-bar failure returning. A week of sessions separates them.
Nothing is concluded before that, and the gate is not touched meanwhile:
0.75 sits on diluted strength and this file records that the gate and the
dilution must not be changed apart.

**WHAT ENFORCEMENT WOULD BUY: NOTHING.** Refusing an open on a non-zero age
is the obvious fix and was left unenforced pending this measurement. It
would remove 557 repeated refusals and **zero trades** -- no stale-only
instrument-day exists, so none could have opened later. The objection
recorded against it (that it suppresses entries in a book whose profit is
concentrated in a few trips, which this week's two-trips-for-86%-of-gross-
wins keeps alive) turns out not to apply either, because there is nothing to
suppress.

**It is not adopted, and the reason is the reverse of the old one.** Not
because it is risky -- it is measurably free -- but because it is worth
nothing and the noise it removes is the only thing making the divergence
visible. Silencing a symptom nobody has explained is how a gate ends up
inert. `tests/test_stale_intent_is_visible.py` keeps failing the build if it
is enforced without somebody saying so, and that guard now has a measurement
behind it rather than a caution.

**THIS IS NOT THE LARGEST OPEN ITEM IN THE DEALING PATH, AND CALLING IT THAT
WAS WRONG.** It is an observability item: log volume, not money.

**What the measurement DID surface, and it is new.** For a median of 4.6
hours -- most of a session -- **the engine's book and the account's book
disagree**: the engine holds positions the account never got. Everything the
engine then computes is computed over that phantom. The concentration cap
measures a share of a gross that includes it, the leverage cap sums a
notional that includes it, and `persist.intent` divides by an equity curve
that has been compounding it. The account is sized against a book it does
not hold.

Whether that costs anything is **not measured**. It is the question worth
asking next, and it is a different question from the one this entry closes.

**THE PHANTOM BOOK: TWO OF THREE CHANNELS WERE WRONG, AND THE THIRD IS
NARROWER THAN CLAIMED.** Measured 2026-09-19, same day, on the owner's ask.
The claim was that because the engine holds positions the account never got,
"the account is sized against a book it does not hold". Three channels were
named for it and two do not exist.

* *The bridge is not sized against it.* `plan_orders` computes
  `wanted_notional = share x exposure_per_unit_size x BALANCE` -- the
  account's own -- and its gross accumulates over the broker's positions.
  This file already says so in the 2026-09-10 retraction: "every position
  figure comes from `positions`, which is the broker's own answer."
* *The share does not shrink when the engine holds more names.*
  `_target_units` sizes each position independently and "no slot count
  divides the equity", so share_i carries no dependence on the rest of the
  book.
* *The concentration cap cannot transmit it either*, and this is the one
  that had to be read rather than assumed:

      ceiling = max_leverage x equity x concentration

  The per-name ceiling is a share of the gross CEILING, not of gross held --
  the function's docstring says exactly that, "so the limit does not tighten
  as the book empties". A phantom changes gross and therefore changes
  nothing here. The cap is NOT inert (removing it doubles SLB's target, from
  -0.109 to -0.220 of equity); it simply does not depend on the rest of the
  book.

**What survives is the gross cap alone, and it binds on 2.25% of bars** --
20 of 889 in the live window, pinned exactly at 3.500 against a mean
leverage of 0.858. That matches the 0.7-5% recorded on 2026-09-07. On those
bars the whole book is scaled, so composition does reach the account.

**AND THE FRAMING ITSELF WAS WRONG, WHICH MATTERS MORE.** The live intent
run is an 889-bar simulation from scratch; the account holds whatever it
managed to open since 2026-08-27. The engine's book has NEVER matched the
account's and was never meant to -- the refusals do not create a divergence,
they make a structural one visible. Sizing what that costs needs an engine
that tracks actual fills, which is the shadow book, deleted on 2026-08-30 on
measured grounds. So this is not a defect with a fix; it is the architecture,
and the one narrow channel through it is 2.25% of bars.

**Two method notes.** The first comparison produced two "different" arms
returning books identical to the decimal -- the signature of an inert arm --
because `max_leverage` is an input to BOTH caps, so raising it a hundredfold
disabled the concentration cap as a side effect. It was not a second
intervention, it was the first one twice. And before reading any of it the
shipped configuration was run three times unchanged: 0 names differing,
largest move 0.00000000. A difference between two runs is not a measurement
until identical runs are known to agree.

**What was built.** `Intent.entered_bars_ago` is carried onto every
last-look refusal and `record_plan` writes it, so `refusal_summary` now
reports `fresh_events`, `chase_events` and `age_unknown_events` from the
STORE rather than from a timestamp join against the journal. Absence is
counted as unknown rather than fresh: every row written before today has no
age, and reading that gap as "no chases" is the reassuring half of a
distinction this file insists on. Five mutations checked, each caught by the
test it was aimed at. The field is recorded and still never acted on --
`tests/test_stale_intent_is_visible.py` continues to fail the build if a
non-zero age starts refusing an open.

Two things that made the measurement possible are worth keeping. The join is
by timestamp because `entered_bars_ago` is logged and **not** written to the
order store -- adding it to the refusal row would make this reproducible
from the record instead of from a scratch parse of the journal, which is the
cheap improvement here. And `journalctl` returns nothing to the service
user, so the first run reported "no intent lines" rather than a permission
error: a silent empty result, read correctly only because the count was
zero rather than small. The journal is now dumped by root and read by the
service user, which also keeps the 2026-09-15 lesson -- research on this box
runs as `cfdinvest` -- intact.

### A TIDY-UP FAILED AND CALLED IT A FAILED RUN, 2026-09-15/16

Reported as a flood of error mail. The run was fine, the account was never
at risk, and the alarm was true about the thing it measured and false about
everything a person would infer from it.

**The sequence, from the journal, three milliseconds apart:**

    19:53:36.028  Persisted 10 artefact(s) to .../runs/20260915T195329Z
    19:53:36.031  Scheduled run 20260915T195329Z failed
                  run_pipeline -> _prune_old_runs -> item.unlink()
                  PermissionError: .../runs/20260911T200634Z/trades.parquet

`_prune_old_runs` is called from inside `run_pipeline`'s try block **after**
`_persist`. So the run did its whole job -- analysis, regimes, signals,
execution, and the artefacts the dealer reads on disk -- and then the
tidy-up raised, skipping `_record_finish`. `last_success` never advanced.

    39   "RUN FAILED" mails on the afternoon of the 15th
    120  monitoring alerts over the next 14 hours, one every 30 minutes
    0    positions at risk
    0    stale decisions -- every run persisted normally throughout

`check_scheduler_health` then said "The last run started and never
completed. Everything on the dashboard is from an earlier run." Both
sentences were false, and it is the kind of false that sends somebody to
look at the wrong thing during a session.

**THE CAUSE WAS MINE, FROM FOUR DAYS EARLIER.** The 2026-09-11 leak hunt ran
the pipeline three times in one process to measure retained memory. It was
run as **root**, so it left 43 artefacts owned by root -- three run
directories at 20:05:48, 20:06:11 and 20:06:34, plus four monitoring
snapshots. They sat harmlessly until retention reached back far enough to
delete them, which happened on the 15th.

**Research on the box runs as the service user.** `sudo -u cfdinvest -E` was
used for every measurement this week and was not used on 09-11. The cost was
not the files; it was that they were a delayed-action fault in the one
process that must not fail.

**THE SECOND HALF IS WORSE AND WAS NEARLY MISSED.** The loop had no
per-directory handling, so the first undeletable file abandoned the entire
sweep. Retention did not partially work -- it stopped. **143MB was reclaimed
the moment it could run again**, and `runs/` went 223MB to 86MB. A
housekeeping job that silently stops is precisely the failure its own
docstring warns about: "a VM fills its disk after a few months and the
failure surfaces as something unrelated."

**AND THE RIGHT CONTRACT ALREADY EXISTED, ONE MODULE OVER.**
`persist.retention.prune_runs`, which the standalone `prune-runs` job calls,
documents itself as **"Never fails the caller"** and returns its error in the
result. So one responsibility is implemented twice with different contracts,
and the weaker one sat on the critical path. That duplication is **recorded
rather than resolved**: the two also disagree about policy -- `RunConfig.
keep_runs` deletes, while `retention.DEFAULT_KEEP_FULL` slims and
`DEFAULT_KEEP_RUNS` deletes -- so collapsing them changes what is kept, and
that is a decision rather than a bug fix.

**What was done on the box**, market shut, nothing touching the account or
its config:

    chown 43 root-owned artefacts back to cfdinvest   runs/ and monitoring/
    cfdinvest-schedule prune-runs                     slimmed 6, freed 143MB

The chown hands them to the owning user so the app's own retention removes
them on its own schedule, rather than deleting data by hand.

**What was changed in code.** `_prune_old_runs` now
catches `OSError` per directory, carries on to the next, and returns the
refusals with the error each raised; `run_pipeline` logs one warning naming
them and finishes the run normally. A warning rather than a failure, because
the artefacts are written and the decision is fresh -- what is wrong is the
disk.

`tests/test_housekeeping_cannot_fail_a_run.py`, five mutations checked:
re-raising, `break` instead of `continue`, ignoring the keep window,
swallowing the refusal silently, and the call site dropping the result.
All five caught by the test each was aimed at. The undeletable file is
monkeypatched rather than chmod'ed, so the test means the same thing on
Windows, where a read-only bit does not reproduce a POSIX denial.

**THE MUTATION HARNESS RESTORED THE WRONG BASELINE, AND IT IS THE THIRD
TIME THIS CLASS HAS APPEARED IN A WEEK.** It restored with `git checkout --`
against a fix that was not committed, so the first mutation silently
reverted the fix and the next three reported "anchor not found" while one
reported a pass against the *old* code. A harness that restores the wrong
baseline is the same error as a mutation that does not mutate, and it fails
the same way: green for the wrong reason. It now restores from a pristine
copy, and every mutation was re-run against it.

**RETRACTED WITHIN THE HOUR: "NOT DEPLOYED" IS NOT A STATE THIS PROJECT
CAN BE IN.** This entry said the fix was committed and not deployed, and the
commit message for 4d52e3b ends with the words "Not deployed." Both are
false. `deployment/webhook_listener.py` deploys on **every push to main** --
`should_deploy` is "a push to main, and nothing else" -- and it had already
deployed the fix **two seconds after the push**, before either sentence was
written:

    06:41:30  === deploy starting ===        (webhook, ~30s after the push)
    06:41:32  Now at 4d52e3b (was 348999d)
    06:45:04  === deploy starting ===        (the deliberate deploy)
    06:45:06  Now at 4d52e3b (was 4d52e3b)   <- already there

The same is true of every commit this week. Checking the box immediately
after a push and reading `dca86dd` proved nothing except that the webhook
had not fired *yet*; it fired seconds later. So "committed, not deployed,
your call" -- said repeatedly this week -- was never available, and saying
it was the assistant describing a workflow the deployment does not have.

**THERE IS NO SESSION GUARD, AND THE RULE HAS ALREADY BEEN BROKEN TWICE.**
This file states "Do not deploy during a session" as a lesson that cost five
dealing passes on 2026-09-10. Nothing enforces it. Read off the deploy log:

    2026-09-14T19:25:00Z  9a655b7   35 minutes before the close, market OPEN
    2026-09-14T19:39:33Z  9a655b7   21 minutes before the close, market OPEN

Both were pushes of a docs-and-tests commit, so nothing behavioural shipped
into a live session and no pass is known to have been lost -- the units are
`Type=oneshot` now, so a restart no longer costs the nine minutes the
2026-09-10 entry measured. That is luck rather than design: the same
mechanism would ship an engine change mid-session just as readily.

**The distinction worth keeping.** "Recorded rather than adopted" is still
real and still safe -- `leverage_cap_selects`, `entry_recheck`,
`max_opens_per_pass` and the decayed trim are all code that deploys and
changes no behaviour, because they are defaults nothing wires in. What does
not exist is **"changed but not deployed"**. A push is a deploy, and the
only thing standing between a commit and a live trading host is whether the
market happens to be open.

**BUILT 2026-09-19** on the owner's instruction: the guard is in
`deploy.sh`, between the fetch and the reset, refusing unless a market is
positively closed, with a differently-worded override and a monitoring
check that reports the box as behind the repository until a deploy
succeeds. See the 2026-09-19 entry.

**The alarm clears by itself at market open** and was not silenced by hand.
`last_success` is a true record of the last successful run; writing a
success that did not happen to stop the mail would be falsifying the one
store that says whether this machine is working. The first `run-intraday`
after 13:30 UTC records success and the monitor goes quiet.

**Checked and benign, because it looks alarming in the log.** The intent
line reads "Engine intends 11 position(s) on **equity 7861497.74**" against
an account balance of £4,747. That is the engine's own compounded research
equity used only as a denominator -- `persist.intent` computes `share =
units x price / (equity x exposure_per_unit_size)` and the dealing path
applies the resulting SHARE to the broker's real balance. Not a fault.

**What the account actually did on the 15th:** `opened 0, resized 0, closed
0, refused 11, balance 4747.13` on every pass through the afternoon. All
eleven intents were entered on an earlier bar and refused by the last look.
That is the stale-intent loop this file already records as safe, noisy and
unfixed -- unrelated to the mail, and still the largest open item in the
dealing path.

### THE TURNOVER GAP WAS TWO DIFFERENT STRATEGIES, 2026-09-15

Chased the residual the flatten measurement left behind -- the
reconstruction trading four to five times the recorded 577 round trips.
Most of it is a comparison error, the rest is still open, and on the way
the engine turned out to be running a rule nobody described.

**FIRST, THE TURNOVER IS NOT ANOMALOUS.** There is no churn to explain:

    names held per bar        2.03      bars per session      7.0
    mean hold                 5.0 bars  trips per session     2.81
    2.03 * 7.0 / 5.0                                       -> 2.83 predicted

The arithmetic closes to two decimal places. A book doing more trips is a
book holding more names, and nothing else is happening.

**SECOND, THE RECORDED 577 DESCRIBES A TEN-NAME BOOK.** Commit 2e76500 is
docs-only, so the sweep script is gone -- but the configuration at that
commit is not. `universe.max_target` **did not exist** (added two hours
later at 8228691, as 25), so `resolve_target` fell through to the size
curve, which peaked at 10 (82.3) with `size_preference = "largest"` and an
8pp floor putting 12 (73.8) outside it. The reconstruction ran twenty-five.

    arm                     trips   vs record   cost/gross     gross      cost
    RECORDED 2026-09-04       577          --        37.2%       n/a       n/a
    cap5/t25                2,604       4.51x       862.4%    12,247   105,621
    cap5/t10                1,337       2.32x       320.6%    28,010    89,803
    cap5/t8                 1,151       1.99x       219.4%    38,397    84,249
    cap5/t10 PINNED         1,352       2.34x       332.0%    29,429    97,714

Matching the universe halves both gaps. **It closes neither**, and 2.32x on
the count with 8.6x on the cost share is what is left.

**GROSS FALLS AS THE UNIVERSE WIDENS** -- 38,397 to 12,247 -- while cost
rises only a quarter. So the cost share is driven by collapsing gross
rather than by trading more, which is the opposite of what a turnover
explanation predicts, and it reproduces from a new direction the
2026-09-12 finding that the size curve's ordering reverses.

**A PREDICTION WAS STATED AND FAILED.** The last structural difference
between the two experiments was that a research run from the production
config pins ONE list across the span while the harness re-selects weekly
across forty distinct names. Predicted, before the run: pinning lands well
under 1,337 trips and well under 320%. Measured: **1,352 and 332.0%** --
fractionally *worse* on both. Re-selection is not the remaining cause, and
recording the failed prediction is the point of having made it.

The sizing sequence in the engine loop is byte-identical between 2e76500
and today, so what remains are the five engine commits that landed after
the sweep, the lake having been re-ingested since, and whatever the lost
script did. **The battery still does not reproduce and is still the top
open item.** **SUPERSEDED 2026-09-26**: the harness is now anchored to the
account instead, and reproduces the live engine's own decisions; the
battery stays unreproduced and is retired as an anchor.

**CAGR IS UNREADABLE ON THESE ARMS.** Every one ends with equity at or
below zero, so `arm_metrics` reports `nan` and only trips, gross and cost
mean anything. That is itself a statement about the reconstruction.

**AND THE ENGINE IS RUNNING A RULE NOBODY DESCRIBED: THE DECAYED TRIM
COMPOUNDS.** Four lines of the loop, in this order:

    resize       = needs_resize(units, target_units, threshold=3.0)
    keep         = (new_held == held) & (new_held != 0) & ~resize
    target_units = np.where(keep, units, target_units)      <- target := HELD
    target_units = _trim_decayed(target_units, units, confidence, config)

`rebalance_threshold` is 3.0, so a held position is almost never "drifted",
so `keep` is True and the third line **replaces the freshly computed target
with what is already held**. The trim then multiplies that by 0.5. Next bar
the held figure is the trimmed one and it is halved again.

The threshold cannot stop it and makes it worse: `needs_resize` measures
drift relative to CURRENT units, so as a position shrinks its distance from
full conviction grows, and once the ratio passes 3.0 the position is
restored to full size and the decay restarts. Over 11,058 held-bar pairs:

    shrank past half   29.2%   <- 0.375x, being conviction 0.75 x trim 0.5
    halved              2.2%
    roughly unchanged  25.8%
    grew               34.3%   <- the restore

    units at exit / at entry              median 0.1844
    trips exiting under 10% of entry size          29.2%

**The median trip exits holding 18% of the size it entered with.** The rule's
own commit says the opposite in as many words: "Trimming to half leaves a
position that continues to run."

**Confirmed on the live persisted run**, not only in a research arm --
three consecutive bars of one position, 0.75 conviction times 0.5 trim:

    2026-08-07 14:00   6945.28   1.617x
    2026-08-07 15:00   2604.48   0.375x
    2026-08-07 16:00    976.68   0.375x
    2026-08-07 17:00    366.25   0.375x

**THE ACCOUNT DOES NOT DO THIS, AND THAT IS THE PART THAT MATTERS.**
`bridge.plan_orders` scores the same step with the same `needs_resize` at
the same threshold: 0.375x is a drift of 0.625 against 3.0, so the intent
is `action="none", reason="inside the rebalance threshold"` and no order is
placed. **The engine's book decays toward nothing while the account holds
full size**, so the backtest models a fraction of the exposure the account
carries. That is the direction that understates gross, and this file
records the reconstruction generating gross worth 4.7% of average equity
where the record generates 250%.

It also explains a cost channel measured today and not previously priced:
**resizes are 58% of the entire spread bill in every arm**, 1.4x what the
round trips themselves cost, while drift rebalancing is switched off.

**IT WAS LATENT UNTIL THE GATE MOVED.** The trim's threshold is
`entry_confidence` by deliberate design -- "one owner, and raising the entry
bar raises this with it". It was swept at 0.35, where a held position's
confidence often recovers above the bar and the trim stops firing. At the
0.75 shipped on 2026-09-04, against a median confidence of 0.34 among names
with a direction, it essentially never recovers. **This is the third time
the same mechanism has been found in eight days** -- the breakout gate's
0.667 ceiling, the last look's unreachable pass mark, and now this. The
gate moved and nothing re-checked what moved with it.

**WHY FOUR PASSING TESTS MISSED IT.** `tests/test_entry_gate.py` covers this
rule four ways and every one calls `_trim_decayed` ONCE with
``target == units``. The function is correct in isolation; the defect is the
order of the calls around it, and a test of the function can never reach it.
A check on what went in, where the failure was in what came out.

**SUPERSEDED 2026-09-26: the order IS now corrected**, together with the
same fault in confidence sizing, because the backtest cannot describe the
account otherwise. See the 2026-09-26 harness entry and
`tests/test_a_held_position_keeps_its_size.py`, which replaces the file
named below.

**NOTHING IS CHANGED.** Correcting the order moves every recorded figure in
this file, including the sweep that chose `decayed_multiplier = 0.5` -- that
table measured the compounding version, so it describes a rule nobody
stated. `tests/test_the_decayed_trim_compounds.py` asserts the behaviour
that runs today so it cannot change quietly in either direction, the way
`entered_bars_ago` is reported and not enforced. Four mutations checked.

**ONE MUTATION DID NOT MUTATE, AND IT IS THE SECOND TIME.** M1730 was meant
to apply the trim to the fresh target instead of the held units. The first
attempt INSERTED that call and left the original in place, so the original
went on compounding and all five tests passed -- a surviving mutation
reporting an inert test that is not inert. Moving the call rather than
adding one fails three tests, and incidentally demonstrates the fix:
under that order the position settles at half and stays there.

**A FIGURE RECORDED YESTERDAY NEEDS ITS ARM NAMED.** This file says "the
time stop now closes 4.7% of positions against the 88% it once did". That
is true of the FLATTEN arm, where the bell closes everything before a
0.29-day stop can fire. In the carry arm it closes **69.4%** of positions.
The 4.7% describes what the account does, since the account flattens; as a
statement about the corrected engine it is wrong.

**Today's arms are a new series and must not be compared with the
2026-09-12 table.** That entry records 1,171 trades for cap5/t25 carry and
says it was run with `environment_in_confidence` True; the flag reads False
in `config.toml` at every commit checked, including 2e76500. The
discrepancy is unexplained and both numbers stay where they are rather than
one being quietly adopted.

### THE 0.75 GATE IS A BREAKOUT GATE, 2026-09-14

Asked why the app opened two positions from a hundred tracked names. The
answer is not the screen, not the last look and not caution. It is that a
flat breakout component dilutes `strength` by a third, and the gate was
raised to a level that dilution puts out of reach.

**The chain, each step measured.**

    100 candidates -> 50 traded -> 40 with a direction -> 5 intended -> 2 opened

    distinct names clearing 0.75 at ANY bar, out of ALL 100:   9
    the best single bar (13:00):                               6
    median confidence among names with a direction:         0.34

So deleting the screen entirely would have offered nine candidates, not
thirty. The binding constraint is the gate, and the gate sits at roughly the
**90th percentile** of the strength distribution.

**`confidence` is `|strength|` for three-quarters of the book.**
`environment_in_confidence` ships False, so support is 1.0, and agreement is
1.0 for 53 of 68 names. The same six names clear on either measure.

**AND STRENGTH IS DILUTED BY A COMPONENT THAT ABSTAINS.**

    crossover   non-zero on 105 of 105 names
    momentum    non-zero on 105 of 105
    breakout    EXACTLY ZERO on 87 of 105 (83%)

`trend_strength` renormalises over components that are `notna()`, so a
breakout reading of **0.0 is present and counts in the denominator at full
weight**. `component_agreement` does the opposite and says so in its own
docstring -- zero "treated as abstaining... so a flat breakout does not
dilute a genuine agreement between the other two". **The two functions hold
opposite conventions for the same value**, and only one of them dilutes.

The consequence is arithmetic:

    crossover +1.0, momentum +1.0, breakout flat -> (1+1+0)/3 = 0.667
    the gate                                                   0.75

**A name with maximal trend and maximal momentum cannot clear the gate
unless the breakout component is live.** Measured on the same bar: all 6
names clearing 0.75 had a non-zero breakout, 6 of 6. Had zeros abstained as
agreement treats them, median strength would be 0.556 rather than 0.371.

**This is the `environment_in_confidence` failure in a new place**, and this
file already states its shape: "no signal can score above 0.5 in a volatile
market however strong it is, and any gate above 50% silently forbids
trading". Same mechanism, different factor, and it arrived the same way --
the gate moved and nobody re-checked what the scale could reach.

**It was harmless until 2026-09-04.** At `entry_confidence = 0.35` a 0.667
ceiling is irrelevant. Raising the gate to 0.75 made the dilution binding,
and the sweep that justified 0.75 was itself measured on diluted strength,
so it could not have seen this.

**The gate and the dilution are entangled and must not be changed apart.**
0.75 on diluted strength is roughly 0.50 on undiluted -- and 0.55 measured
at cost/gross 98.5% against 0.75's 37.2%. So "fixing" the dilution alone
lowers the effective gate into a range already measured as far worse. The
honest experiment is to correct the convention AND re-sweep the gate, and
the likely outcome is a higher nominal number giving the same selectivity:
no change in behaviour, but a knob that means what it says.

**What is genuinely untested** is the rule this has silently imposed: that
this book may not take a strong trend without a breakout. Nobody chose that,
it has never been measured, and it is not obviously wrong.

**Trade count is not arbitrary -- it tracks how far the tail reaches.**

    day          median   p90     cleared 0.75
    2026-09-08    0.394   0.727        8
    2026-09-09    0.465   0.746        7
    2026-09-10    0.420   0.558        2
    2026-09-11    0.388   0.472        1
    2026-09-14    0.371   0.739        6

The median barely moves; the p90 does, and the count follows it exactly. The
gate fires on days when signals are strong and stays quiet when they are
not, which is the behaviour the owner asked to protect when raising the
question -- and the reason not to reach for a lower bar.

**AGREEMENT EARNS ITS PLACE, AND IT MAY BE THE FIRST LOSING SUBSET THIS
PROJECT HAS FOUND.** 374 signals over five days, decision bar to session
close:

    agreement 1.000   n=325   mean +0.413%   win 66%
    agreement 0.500   n= 48   mean -0.314%   win 38%
    difference                     +0.746pp

Divided components LOSE. Every selection idea in this file has died on
"no band is unprofitable" -- the confidence bands, the sixteen-feature
model, the news programme. This one has a band that is, and it is already
computed on every bar.

It is currently used only to HALVE confidence. If divided signals genuinely
lose, halving is too generous and refusing is the rule to test.

**Both readings are screens and neither may be adopted on one.** They are
overlays over persisted runs, scored decision-bar-to-close rather than over
the engine's real holding period, on five days. The rule is that a finding
is re-measured with the rule expressed as `ExecutionConfig` settings and
applied by the engine before it ships, and three findings in one weekend were
once measured one way and implemented the other.

**Agreement is effectively binary**, which is worth knowing before anyone
tunes it: 0.5 is arithmetically impossible with three voters, and 48 of 374
observations sit at exactly 0.5 with one at 0.667. Two components vote,
almost always -- because the third is the one that abstains.

**The settings behind all of this are stale and the owner said so before the
measurement did.** `component_weights` is `{crossover: 1.0, breakout: 1.0,
momentum: 1.0}` -- never tuned. `breakout_window` is 55 hourly bars, about
eight sessions. Both predate the intrabar look-ahead correction, and this
file already lists the breakout lookback among the parameters "still fitted
to the flawed engine".

### The macro gate, measured at last, 2026-09-12

Asked to measure it and then decide. The answer is that **the gate as this
file has described it does not run**, and the cut it rests on **points the
wrong way** — so it is not adopted, not switched on, and not deleted either.

**FIRST, THE DESCRIPTION IN THIS FILE WAS WRONG ABOUT THE MECHANISM.**
Written here twice, and in a code comment I added the same day:
"`allow_short` permits a short only in a `crisis` combined regime or when
macro reads `contraction`". That expression is real and it runs **only in
`mode="gate"`**. The shipped config is `regime_mode = "tilt"`, where
`allow_short` is REPLACED by a tilt read off the combined regime and the
macro term is discarded.

So the thing the owner objected to — a monthly, lagged, year-over-year FRED
label vetoing what the book may short — **is already inert in production**.
The consequence written down was right and the route was wrong, which is the
more dangerous shape: a reader checking the claim would have found that line
of code and believed it. Corrected in `signals/filters.py` and in
`schedule/app.py`.

**Macro still reaches the decision, by the other route.** It is an input to
`classify_combined`, whose rules key off `contraction`, `stagflation` and
`overheating`. Measured on the shipped configuration, removing macro
entirely changes the live book on **3 of 5** recent session bars — on
2026-09-04 the difference between holding one short and none.

**THE CUT IT RESTS ON IS BACKWARDS.** 5,590 completed round trips, paired by
`backtest.metrics.round_trips` rather than by anything written for this, and
grouped by the macro label standing at each trip's ENTRY:

    shorts entered under contraction     n=1450   mean  -23   win 29.7%
    shorts entered under anything else   n=1074   mean  -15   win 34.1%
                                         difference -8, t = -1.39

The trades the term PERMITS are worse than the ones it would refuse, on both
mean and win rate.

**And the mirror says it is not directional at all.** Longs under
`contraction` average **-17 against -15** elsewhere. Both sides are
marginally worse under the same label, so it marks a period rather than a
direction — the mirror test this file already uses to retire hypotheses, and
it wins again here.

`contraction` also covers **3,836 of 6,713 bars, 57% of the span**, so it
would not be a selective gate even switched on.

**Over the full span the three arms are inside the noise floor:**

    arm                              CAGR    maxDD   trades      L/S
    shipped (macro in price bars)  -77.4%   -99.6%   25,829  10953/9188
    no macro (market data alone)   -79.5%   -99.7%   25,852  11340/8867
    dated   (own monthly calendar) -73.6%   -99.3%   24,545   9920/9035

    per year   2023  2024  2025  2026
    shipped     -83%  -77%  -72%  -78%
    no macro    -84%  -80%  -77%  -77%
    dated       -78%  -76%  -72%  -67%

5.9pp between best and worst against an 8pp floor. The correctly dated arm
is best in 4 of 4 years and both halves, which is more consistent than a coin
flip and still inside the floor.

**THE FIGURES ABOVE SIT ON A HARNESS THAT DOES NOT REPRODUCE**, and that is
the honest limit of all of it. The baseline is -73.6% where +191.0% was
recorded, so every band loses money and only the RELATIVE ordering within a
run is worth reading. `t = -1.39` on overlapping trips is nothing in either
direction. **This is an absence of support, not evidence of harm.**

**The decision: nothing changes.** The macro input stays, the gate-mode veto
stays off, and neither is altered on a null.

* Adopting the veto is unsupported — the one cut it rests on is negative and
  its mirror kills the mechanism.
* Removing macro entirely is equally unsupported — that arm was the *worst*
  of the three, also inside the floor. "No evidence either way" is not a
  reason to change a live input, which is how `leverage_cap_selects` was
  handled on 2026-09-07.
* What would settle it is a harness that reproduces the battery, which is
  already the top open item and blocks every parameter claim in this file.

**What the owner's objection turns out to be worth.** It was right about the
principle and the system was already safe in practice: in tilt mode nothing
backward-looking outranks the day's own signals, because the veto never
fires. The residual influence runs through one of four inputs to a combined
regime, and it shows no directional skill. If `regime_mode` is ever moved
back to `gate`, that veto comes alive and **nothing measured here justifies
it** — recorded next to the code so the next reader of that line sees it.

### The live decision is bounded at six months, 2026-09-12

The owner's instruction, made three times before it was acted on: this is
not a long-term platform. It predicts the next few hours from recent
movement, and a price from 2023 cannot inform that. Each time I answered by
defending the full-span run as the thing a short window must match, which is
the premise that should have been doubted.

**The live run was bounded by nothing.** `[market] start = "2005-01-01"` and
no window, so it read **6,467 bars over 3.69 years and grew by seven every
session**. 3.69 years was never chosen; it is what "no window" evaluates to
against this lake, and it would have gone on lengthening.

**Six months was the owner's figure and it is now measured.** Five recent
session bars, final-bar target as a SHARE OF EQUITY -- what `persist.intent`
carries -- against the whole-lake run on the same bar, universe pinned to
that day's recorded selection, macro dating fixed on both sides:

    window   bars   reproduces the whole-lake decision
     12m     1750   5 of 5
      9m        -   5 of 5
      6m      890   5 of 5
      4m        -   5 of 5
      3m      442   5 of 5
      2m      308   5 of 5   <- and must not be trusted
      1m      155   0 of 5

**Two months reproduces and is still wrong**, which is why the number comes
from the warm-up rather than the sweep's edge. `breakdown_baseline_window` is
252 bars over a 63-bar `correlation_window`, so 315 bars must exist before
the longest input does. Two months is 308. It passed five dates from below
its own floor, which is the shape of a result that reverses on the sixth --
this file has been caught by exactly that before. Six months is 890 bars,
2.8x the warm-up.

**The cost, which is what the owner asked for on 2026-09-11.** One live pass,
50 names:

    full   6,467 bars   17.4s   867MB peak   42% of the 2G ceiling
     12m   1,759 bars    7.0s   568MB        28%
      6m     896 bars    4.9s   565MB        28%
      3m     448 bars    4.2s   562MB        27%

3.6x faster, and since ~560MB is the interpreter and libraries the
analysis's own footprint falls from about **307MB to about 5MB**. Three
months buys a further 0.7s for half the margin, so it is not taken.

**The macro calendar fix ships with it because neither is safe alone.**
`_macro_lookback` resolves to `periods_per_year` = 1,764, so the growth and
inflation classifiers do a year-over-year change counted in PRICE BARS and
need about 12.4 months of them. Below that every macro label reads `unknown`,
and `allow_short` permits a short only on `contraction` or `crisis` with
`allow_when_unknown` False. **Shortening the window alone would have silently
stopped the book shorting** -- half of a two-sided strategy -- and the run
would have looked healthy doing it.

**Research is untouched**, which is the same split `INTENT_EXECUTION_LAG`
already makes and the reason no recorded figure moves. A backtest needs 3.65
years to MEASURE across many periods; the dealer needs recent bars to
PREDICT the next few hours. Same engine, two uses; only the second is
bounded, and `RegimeConfig.macro_on_own_calendar` still defaults False.

**The suite found a defect in the first version, and it is the useful part.**
Six months is a statement about RECENCY, so it only means the same thing at
the interval it was measured on -- 890 bars hourly, about 126 daily.
`test_run_once_through_the_cli` runs at `1d` and reported `no data to trade`:
an empty book from a starved panel, indistinguishable from an empty book from
a quiet market. `_intent_window_start` now takes the LONGER of six months and
whatever the warm-up needs at the interval in hand, so production is
unchanged and a coarser resolution still gets its longest input. A second
defect in the same helper: estimating bars-per-session by rounding gave 6
where the lake holds 7.06, stretching the production window to 6.8 months and
quietly overriding the figure that had been measured.

**Verified on the deployed code, on the box**, rather than on a script that
built the window itself -- `for_live_intent`'s own output against the
unbounded run, same bar, same pinned universe: **5 of 5 identical**. Absolute
name counts differ from those recorded on 2026-09-04 because the lake has
been re-ingested since, so the two are not comparable; what is compared here
is bounded against unbounded on identical inputs.

Eight mutations checked by breaking them. **Two of my mutations were wrong
first time** and are recorded as such: one landed in `_completed_bar_end`,
which carries the same three lines earlier in the file, and one added an
unused constant and proved nothing. A mutation that does not mutate reports a
surviving check as an inert test.

**What is still the owner's call.** Whether a monthly, lagged,
year-over-year macro label should gate this book at all. It is now correctly
dated rather than resolving to `unknown`, but the gate itself has never been
measured on its own terms, and this file's own 2026-08-30 finding -- every
intervention slower than the four-hour hold failed -- is an argument against
it rather than a measurement of it.

### The split stopped ingesting, and nothing could have said so, 2026-09-12

Asked whether the system still works the same way after the architectural
change, and what figures prove it. It did not, the answer was two days from
costing a session, and the figures are the point of this entry.

**THE SPLIT BROKE THE ONE ORDERING THE SINGLE LOOP EXISTED TO PROVIDE.**
`ingest-intraday` and `run-intraday` were both gated on **`run-intraday`'s**
last-run time. In one sequential loop that was safe: both came back from a
single `jobs_due` call and both ran before either timestamp moved. Split into
`cfdinvest-ingest` and `cfdinvest`, on independent one-minute timers, they
ask independently -- and whichever asks first records `run-intraday` and
closes the gate on the other for the whole fifteen-minute cadence.

Replayed minute by minute over a session, `jobs_due` being pure:

    job               one loop    split, over all 24 interleavings
    ingest-intraday         26    0..26      <-- starved in half of them
    run-intraday            26    26
    every other job     as-is     identical

**Twenty-six ingestions a session become zero**, and it is not even
consistently broken: it depends on which timer systemd happens to fire first,
and once the analysis unit wins it stays won, because the gate is shut every
minute thereafter. The lake would stop being refreshed intraday while the
analysis went on reading it.

**The consequence is the 2026-09-11 stall arrived at from the other side.**
Not a wedged process this time -- a healthy one, reading bars that stopped
arriving. `decision_is_stale` would refuse opens on the ageing decision bar,
so the account would have sat flat through a session with every unit
reporting `Result=success`.

**And every check in place said fine.** That is the finding worth keeping:

    all four units                Result=success, ExecMainStatus=0
    the job partition             exact, 13 of 13 owned, 7 mutations caught
    an idle tick                  0.76s, 127MB
    jobs actually run since        2 of 13

The last row is the one that matters and it is the one nobody had. The unit
files were installed at 09:57 UTC on 2026-09-12 and the market has been shut
since; in 689 invocations the split has run **`poll-live-quotes` and
`advisor-alert`, 45 times each, and nothing else**. The three intraday jobs
have never executed under this architecture at all. The first time they would
have was 13:30 UTC on Monday 2026-09-14.

**A structural check cannot see this, and that is why a behavioural one now
exists.** `test_jobs_are_partitioned.py` proves every job has an OWNER. It
passed throughout. A job can be owned by a unit that never becomes due, and
the partition stays perfect while the work stops.
`tests/test_split_runs_the_same_work.py` replays a whole day through both
architectures and compares what actually ran, under every interleaving.

**The fix states the ordering the loop got for free.** Ingestion keeps its
own clock; the analysis is owed once ingestion has written something newer
than the last analysis read. It cannot starve on a *failing* ingest, because
`_command_daemon` records a job's timestamp whether or not it raised -- only
on an ingest unit that is not running at all, which is a condition worth
halting for rather than dealing through.

**The cost is one tick of latency.** Analysis no longer rides in the same
call as ingestion, so it lands on the following minute. That is a real
behavioural change and five existing tests asserted the old shape -- each
handed `jobs_due` a mid-session state in which ingestion had never run. They
assert the requirement now (signals refresh intraday, spreads on the run's
tick) rather than the implementation that used to satisfy it.

**One mutation survived and it is recorded rather than quietly dropped.**
Claiming `ingest-intraday` in two units changes no count, because each job
now keys off its own last-run time and whichever unit asks first records it.
That is true of a simulation where units take turns and *not* a guarantee
about concurrent processes, so the claim was struck from the new test's
docstring and double-claiming stays where it was already owned, structurally,
by the partition test.

**What is still not proven.** Everything above is the scheduler's decision
layer, which is pure and therefore fully testable without a market. It says
the right jobs run at the right cadence in the right order. It says nothing
about whether a job behaves the same in its own process -- and the only
evidence for that is Monday's session.

### The battery, narrowed from 240pp to 56pp, 2026-09-12

The harness went from "does not reproduce" to "reproduces the shape and not
the magnitude", and four factors were measured on the way. It still does not
reproduce, and the shipped universe still rests on a figure nothing
regenerates -- but the search is now bounded rather than open.

**Reconstructed, with `environment_in_confidence` True:**

    arm                                CAGR     gross  trades   maxDD  cost/gross
    cap5/t25 carry (the 09-04 shape)  -7.6%    +4,048   1,171  -26.9%       723%
    cap5/t30 flatten (rec. +116.0%)   -9.3%    +1,401   1,117  -33.9%      2268%
    cap8/t50 flatten (rec. +191.0%)  -14.9%      -916   1,737  -47.6%      4793%

    recorded 09-04 gate 0.75         +48.4%       n/a     577  -13.1%      37.2%

**GROSS IS POSITIVE on the carry arm**, which is the first thing that
matches: this file records "gross P&L is positive in every arm -- the entries
predict; the signal is real", and the reconstruction now agrees. Trade count
is within 2x of the recorded 577 and drawdown within 2x of -13.1%, against
25,829 trades and -99.6% before. The signal handling is right.

**What was measured and what each was worth.**

* *The screen's membership as an entry gate*, which a run from the
  production config does not apply: 38,877 trades to 25,829, about 7pp.
* *Measured spreads against the 5bp constant*: **28pp**. Real, and a finding
  on its own.
* *`environment_in_confidence`*: **62pp, and a 15x change in trade count.**
  The gate is `confidence >= 0.75` and this decides whether confidence
  includes the 0.5 high-volatility multiplier. With it, `combined.py` says
  "no signal can score above 0.5 in a volatile market however strong it is,
  and any gate above 50% silently forbids trading". It ships as False, so
  0.75 is routinely cleared now and was a near-veto when the figures were
  taken. **Two eras of recorded figures, two meanings of the same number.**
* *The session flatten*: it **hurts** here -- cost/gross triples, 723% to
  2268% -- where this file records flattening as worth +55.4pp. That
  disagreement is the largest single piece of the residual.

  **RETRACTED 2026-09-14. The flatten is worth 1.7pp and is not the
  residual.** That comparison set the flatten against an arm differing in
  more than the flatten. Run properly -- ONE membership mask, two arms
  differing only in whether a position may live past the bell, same gate,
  same costs, same names:

      arm                 trips     CAGR    maxDD  med bars  max  8+ bars
      flatten at bell     3,234   -53.8%   -94.4%       4      6      0%
      carry overnight     2,607   -52.1%   -93.6%       5     34     16%

  1.7pp, inside the 8pp floor, and drawdown identical rather than halved.

  **And it takes two recorded findings with it.** Carry unlocks exactly the
  cohort the flatten makes impossible -- 16% of trips at eight bars or more,
  up to 34 -- and the book is no better for it. So "trips held 8+ bars earn
  GBP528k... 20% of trips produce all the profit" does not survive here
  either; that reading is from 2026-08-30, the flawed-engine era, and has
  never been re-measured since the time stop's look-ahead was corrected.
  Neither has "+55.4pp with drawdown roughly halved".

  Both are screens on a harness that does not reproduce, so neither recorded
  figure is REFUTED -- but neither can be quoted, and the flatten is no
  longer a lead worth chasing.

  **What survives as the lead is turnover, and it is large.** Both arms trade
  far more than anything recorded: 3,234 and 2,607 round trips against the
  577 recorded for gate 0.75 on 2026-09-04. Four to five times. At a measured
  7.14bp that is most of the 0.2586 percentage points per trade separating
  the reconstruction from the record -- and "the trade count is orders out"
  is how the 2026-08-31 harness error was caught.

  Also confirmed in passing, and it agrees with the corrected engine: the
  time stop now closes **4.7%** of positions against the 88% it once did.

  **QUALIFIED 2026-09-15: that is the FLATTEN arm only.** The bell closes
  everything before a 0.29-day stop can fire, so 4.7% describes what the
  account does rather than what the engine does. In the carry arm the time
  stop closes **69.4%** of positions.

**Eliminated by measurement rather than argument**, each with the reading
that ruled it out: exposure (mean leverage 0.71 against the recorded 0.89),
`spread_panel` and `entry_gate` being None (both resolve at run time), and
the flatten as the cause of negative gross (gross was negative both with and
without it before the confidence fix).

**The residual, stated precisely.** At similar leverage and a similar trade
count, the recorded book generates gross profit worth about 250% of average
equity over the span; the reconstruction generates 4.7%. That is roughly
100x per trade, and it is a sizing or holding-period difference rather than
a selection one -- the names and the entry count are close, the money per
trade is not. Not isolated.

**And the ordering reverses, which matters more than the level.** The
battery's case for the shipped universe is that bigger is better: cap5/t30
at 116.0% against cap8/t50 at 191.0%. The reconstruction puts cap8/t50
**worse** than cap5/t25 (-14.9% against -7.6%). If that holds, the argument
for widening the universe is not merely unreproducible, it points the other
way.

**So `max_per_sector = 8` and `universe.max_target = 50` remain unjustified
and are still not changed here.** Changing the universe changes what the
account trades, and doing it on a reconstruction that itself misses by 56pp
would be replacing one unverified number with another.

### The 2026-09-08 battery does not reproduce, 2026-09-12

A sweep harness now exists in the repository -- `cfdinvest/research/harness.py`
-- and the first thing it establishes is that the figure which chose the
shipped universe cannot be regenerated.

**What the harness does.** It rebuilds the screen's membership over history
and passes it as `entry_gate`, which is what a sweep must do and what a run
from the production config does not: in production the traded list IS today's
recorded selection and the run decides about one bar, while over 3.65 years
the screen RE-SELECTS. `compose_entry_gates` names this exactly -- "a
universe screen is another" contributor -- and records a past bug where a
caller's gate was silently discarded, which made a universe sweep "return an
identical number at every size".

It loads prices and spreads once (`select_universe` reloads the lake per
call, 4.5-5.4s, about 75 minutes an arm), applies the session flatten, keeps
the shipped `execution_lag`, and **refuses to report an arm until its
baseline reproduces a recorded figure** within the project's own 9.3pp floor.

**The results, cap 8 / target 50, against a recorded +191.0% at -6.6%:**

    production config, no screen gate        -84.2%   -99.9%   38,877 trades
    + screen membership as entry_gate        -77.4%   -99.6%   25,829
    + spreads at the 5bp constant            -49.3%   -91.8%   25,829

    85 distinct names across 192 rebalances

**Five explanations tested and eliminated**, each measured rather than
argued: the session flatten (0.6pp), `spread_panel` being None (not a defect
-- the engine falls through to the frame's own `spread_bp`), `entry_gate`
being None (the runner composes the breakout mask at run time), the missing
screen gate (7pp of return, a third of the turnover), and measured spreads
against the 5bp constant (**28pp** -- real, and worth knowing on its own).

**240pp still unexplained, and the drawdown says it is not a setting.** The
recorded arm draws down 6.6%; every reconstruction draws down 91.8% or
worse. That is not a parameter apart, it is a different simulation. This
file already says of that number: "the one figure here that should not be
believed... treat 6-9% as what the model can see, not as a risk estimate."

**So `max_per_sector = 8` and `universe.max_target = 50` are currently
unjustified.** They were adopted on 2026-09-08 on an arm nothing can now
regenerate, by a harness that was never kept. That is a statement about the
EVIDENCE, not about the settings: the account may well be running a fine
configuration, and nobody can presently show it. The shipped values are NOT
changed here -- changing the universe changes what the account trades, and
that is the owner's decision on strategy grounds rather than a side effect
of a failed reproduction.

The same applies to the 2026-09-07 size-curve retraction one entry earlier:
that table was withdrawn for being swept over the raw ranking, and the
2026-09-08 battery which replaced it is now unreproducible. Two successive
universe measurements have failed, by different routes.

**What the harness is for now.** Finding the remaining 240pp is a bounded
search -- the arms are cheap once membership is cached -- and until it is
found, no parameter claim may be read off it. That is the harness working
as designed rather than a reason to bypass it.

### Backtesting, read on 2026-09-12

**THERE IS CURRENTLY NO REPRODUCIBLE BACKTEST OF THE SHIPPED
CONFIGURATION.** That is the state, and it is worse than "a sweep failed".

**The harness that justified the shipped universe is not in this
repository.** The 2026-09-08 battery -- `max_per_sector = 8` and
`universe.max_target = 50` adopted on cap 8 / t50 returning 191.0% at 6.6%
-- was produced by a scratch script. There is no `research/`, no `scripts/`,
and nothing outside `cfdinvest/` and `tests/` mentions
`select_within_sector_cap` or `reachable_size`. So the figure that chose the
universe the account trades cannot be regenerated by anything here.

"One engine, and it is the production one" covers the ENGINE, and the engine
is shared and corrected. It does not cover the HARNESS, and the harness is
what produced every headline figure in this file.

**What a run built from the production config returns:**

    _backtest_config, shipped settings   -84.2% at -99.9% on 38,877 trades
    the same, plus the session flatten   -84.8% at -99.9% on 35,293 trades
    recorded 2026-09-08, cap 8 / t50    +191.0% at   6.6%

Verified as correct before reading anything into that: universe 50 names,
`execution_lag` 1, `entry_confidence` 0.75.

**Three explanations were tested and ELIMINATED**, which is the useful half:

* *The missing session flatten.* This configuration day trades and the
  flatten is not a config field -- `for_live_intent` implements it as
  `execution.overnight_profit_take = -10,000`. So a plain research run
  carries positions overnight. Applying it moves -84.2% to -84.8%. **Not the
  cause.**
* *`spread_panel = None` with `use_measured_spreads = True`.* This looked
  like the live path charging a flat 5bp instead of measured spreads. It is
  not: the engine falls through to the analysis frame's own `spread_bp`
  panel at run time. Measured spreads ARE charged. **Not a defect at all.**
* *`entry_gate = None`, so the breakout gate is inert.* It is not.
  `backtest/runner.py` builds the mask from `breakout_lookback` and composes
  it into `entry_gate` during the run; `None` on the config is the pre-run
  state. **Not an inert gate.**

**The cause of -84% is UNKNOWN and is not guessed at here.** Two candidates
remain untested: the battery re-ran the SCREEN daily, where this run pins
one 50-name list across 3.65 years, and `open_delay_minutes` is 0 in the
research config where production refuses the first half hour. Neither is
established, and writing down a plausible cause as though it were measured
is the failure this file exists to prevent.

**What follows, and it is uncomfortable.** Every parameter claim in this
file is a difference between two runs of a harness. Most of those figures
also predate one correction or another -- the intrabar look-ahead, the
screen's sector cap, the cost model -- and this file already says "do not
quote a CAGR from this file". The 2026-09-08 battery was the one measurement
taken on the corrected engine over books the screen actually produces, and
it is the one that cannot be re-run.

So the shipped universe rests on a number nothing currently produces, and
the regime question asked on 2026-09-12 stays unanswered for the same
reason.

**The fix is a harness IN the repository**, reconstructing what the battery
did -- the screen's daily selection, the flatten, the shipped lag -- which
asserts it reproduces a recorded figure before any arm may be read, and
which is committed so the next person can re-run it. That is the rule this
file already states for sweeps; what was missing is that nothing enforced
the harness being kept. Not built.

### The forward record, read on 2026-09-12

Asked whether performance has diverged, and by how much. Read from the
ACCOUNT'S OWN RECORD -- real fills at real spreads confirmed by a
counterparty -- because the research harness does not currently reproduce
the battery that justified this configuration, so there is no trustworthy
modelled side and any "modelled against actual" figure would be arithmetic
on a broken number.

Against this file's own watch-list, in its order.

**1. Positions held.** Flat, which is correct outside a session for a book
that flattens at the bell. Nothing to read on a Saturday.

**2. The last look's refusal rate has diverged, and the cause is already
written down.**

    first week, 2026-09-03    6 blocked outright of 29 considered   20.7%
    seven days to 2026-09-12 16 blocked outright of 34 considered   47.1%

Against 18.7% modelled -- **a comparison retracted on 2026-09-19, because
both that figure and the 20.7% below were taken on the 0.35-gate
configuration and this file elsewhere forbids quoting them against the
current setup. No modelled refusal rate exists for a 0.75 gate, so neither
47.1% nor the 52.8% measured a week later has anything established to be
high against.** What follows was written believing otherwise.

This file says a sustained rate far above 20.7% is
the gate misfiring rather than protecting -- and the reasons say it is not:
`no longer clears the bar` 28, `no longer a signal` 4, and **zero `not
re-checked`**. A broken check fails closed and shows up as that third
reason dominating. The gate is forming opinions and refusing on them.

The recorded cause is the stale-intent loop of 2026-09-10: the engine goes
on intending positions it entered on an earlier bar that the account never
got, so every later pass attempts an open the last look correctly refuses.
Safe, noisy, and still not fixed.

**RETRACTED 2026-09-19: it is NOT what this number is measuring.** The rate
above is instrument-days, and the loop creates none -- it only repeats
within a day. Measured: 70.5% of refusal events are chases and 0 of 30
refused instrument-days were refused only while stale. The elevated rate is
unexplained again. See the 2026-09-19 entry.

**3. The win/loss ratio is correcting, which is the one the file says must
happen before any return figure means anything.**

                        week one (09-04)    now (09-12)
    trips                         23             41
    win rate                    30.0%          43.9%
    mean win                   +16.27         +26.38
    mean loss                  -37.88         -29.76
    loss/win size ratio          2.33x          1.13x

All four moved in the predicted direction. The 2.3x inversion was the live
signature of the time stop's look-ahead -- it made winners big by exiting
losers before they fell -- so removing it should invert the profile, and
halving the ratio in a fortnight is that happening. It has NOT inverted:
below 1.0 is what the design predicts and 1.13x is not there yet.

**4. Returns say nothing, and 41 trips does not change that.**

    opening 2026-08-27    5,000.00
    latest  2026-09-11    4,753.96    -246.04   -4.92%
    against the 09-08 configuration mark of 4,780.79   -26.83   -0.56%

Three days on the shipped arm and about a fortnight overall, against the 47
weeks this file measures as the point where a forward result separates from
noise. Quoting either figure as performance would be quoting noise.

It is also **consistent with the corrected engine rather than divergent from
it**: the 2026-09-04 finding is that the shipped configuration is believed
net-negative, and the account was kept running precisely because it is the
only instrument that can test that. A loss is the predicted outcome. What
would be evidence against the corrected engine is the account MAKING money,
and it is not.

**The realised total understates the loss, by design.**

    realised across 41 trips     -209.62
    balance change               -246.04
    unexplained                   -36.42

`record_departure` refuses to invent an exit price, so a close placed
outside the app yields no P&L rather than a wrong one -- TGT's -49.47 on
2026-09-10 is excluded for exactly that reason. So -209.62 is a FLOOR on
realised losses and not the total, and the gap is the cost of the
out-of-band closes rather than a bookkeeping error.

**Margin, answered for the first time with a sample.** 89 observations since
2026-09-03: peak utilisation 54.4%, latest 0.0, and **factor_changes 0**.
The question of whether Capital moves a margin factor under an open position
now has a measured answer over this window: it has not been observed to.
That is a statement about nine days, not about the venue.

### What changed on 2026-09-11

The day the architecture changed, and the day it turned out the alarm had
never been switched on.

**THE ACCOUNT DID NOT DEAL FOR NINETEEN HOURS AND NOTHING SAID SO.** Last
dealing pass 19:43 the previous evening; the market opened at 13:30 and
nothing happened. The daemon was `active` the whole time, and busy.

`run-intraday` began at 13:35 and was still inside ONE call at 14:24, in
uninterruptible sleep, thrashing against its memory cgroup. A stack dump
named it exactly:

    _to_long              persist/writers.py:256
    write_analysis_frame  persist/writers.py:277
    _persist_extras       schedule/runner.py:399

`write_analysis_frame` stacks the rolling CORRELATION panel, which is every
asset against every other and therefore QUADRATIC in the universe. Measured
from the lake rather than guessed:

    instruments                109
    session bars             6,464
    cells        6,464 x 11,881 = 76,798,784
    as float64                614 MB
    stacked to long, string labels alone         3.8 GB

It is a sweep-time cache, written on the fifteen-minute trading cadence.
`trade-capital` ran after it in the same tick, so it was never reached.

**I raised the memory limit before taking the dump, and that was wrong.**
3.55GB at 14:19 became 5.59GB four minutes later and carried on thrashing.
A limit is not a diagnosis. The dump took thirty seconds and named the
function.

**And it reframes 2026-09-09.** The unit file records the pipeline "peaking
at 1801MB against MemoryHigh=1800M". That was not a peak, it was the
ceiling. The run had been memory-starved for days and each raise simply let
it grow into the new room.

`ANALYSIS_PANEL_GROUPS` now excludes correlations. Nothing is lost but a
convenience -- they are derived from `returns`, which IS written.
Afterwards: **941MB peak, zero throttle events, the run in 26 seconds.**

**THE ALARM EXISTED, RAN OUT OF PROCESS, AND WAS NEVER SWITCHED ON.**
`check_dealing_liveness` was written after the 2026-09-09 stall and its
docstring describes this one exactly -- "the process stayed alive, the unit
stayed active, Restart=always never fired... and nothing anywhere said so".

It runs inside `monitoring-snapshot`, which the daemon schedules at
**03:05 UTC**. `market_open` is False every time it runs, so the condition
it detects is unobservable at the only moment it looks. Worse, it runs
inside the daemon's own sequential loop -- a monitor inside the thing it
monitors stops when that thing stops.

The out-of-process version already existed. `cfdinvest-monitor.service`
runs `monitor --alert` every 30 minutes on its own timer. On the box that
timer was `disabled`, `inactive`, and had last run on **2026-08-26**.

It could not be enabled: `cfdinvest.service` declared
`Conflicts=cfdinvest-pipeline.service cfdinvest-monitor.service`, so
starting it would have stopped the dealer every half hour. That line is
over-broad -- the stated reason, ingestion running twice against one lake,
is true of the PIPELINE service and false of a monitor that reads, alerts
and finishes in about a second. **One word in a Conflicts line disabled the
alarm for both stalls.**

Fixed, enabled, and proven not to stop the dealer by triggering it by hand.

**THE ARCHITECTURE CHANGED, ON THE OWNER'S DIAGNOSIS.** Their framing:
opening, monitoring and closing trades should be very light; the analysis
should look at a bounded window; nothing should need much CPU or RAM.

The defect was concrete. The daemon runs its jobs SEQUENTIALLY, so the
lightest and most time-critical work queued behind the heaviest -- and when
the pipeline wedged, the account could not be CLOSED at all.

    cfdinvest.service         every 1 min  ingest, pipeline, spreads, daily
    cfdinvest-dealer.service  every 5 min  DEALING ONLY
    cfdinvest-monitor.service every 30 min health, out of process, alerting

All three are `Type=oneshot`. Nothing is resident; each starts, does what is
owed and exits. The one-minute figure is not a job cadence -- every job owns
its own, and this only decides how often "what is owed?" is ASKED.

`trade-capital` is a command of its own with its own market gate, removed
from the daemon's JOBS and due-logic so exactly one thing deals. It
computes no rule -- it reads the units `persist.intent` owns -- which is
what keeps it inside "one engine, and it is the production one".

**Separation creates one new risk and it is guarded.** A stale run may not
OPEN and must never stop a CLOSE: `decision_is_stale` refuses opens on a
decision bar older than two bar spacings. Two rather than one because the
newest COMPLETED bar is already up to one spacing old when written.

**Proven rather than argued.** With the daemon frozen by SIGSTOP -- state
`Tsl`, unit still `active`, the exact signature of the morning's stall --
the dealer read the run, reconciled against the broker, ran the freshness
checks and the last look, and completed a full pass in about a second.

**AND THEN THE ANALYSIS STOPPED BEING RESIDENT TOO, which is the half I had
wrongly treated as blocked.** I had the periodic analysis waiting on the
six-month window measurement. They are independent and conflating them was
my error: the window question is how much CPU and RAM ONE RUN needs, and the
leak is about process LIFETIME. A pass that exits every minute cannot
accumulate 5.7GB over sixteen hours however many bars it reads. So the
window failing does not block this, and nothing was waiting on it.

It needed **no code change at all**. `daemon.jobs_due` is already pure and
already reads what ran last from `persist.scheduler_state` on disk, so a
tick that starts cold computes exactly what the loop would have; and
`--max-ticks` already existed, built for tests and dry runs. The change is
`Type=oneshot`, `ExecStart=... daemon --max-ticks 1`, and a timer that fires
one minute after each pass FINISHES rather than after each pass starts, so a
slow pass delays the next instead of queueing behind itself.

    measured on the box, a tick with nothing due   0.76s, 127MB peak
    a full intraday run, after the panel fix       26s, 941MB peak
    MemoryMax                                      2G, and NO MemoryHigh

`--max-ticks` being documented as "for tests and dry runs" is now a hazard
rather than a note: the production unit depends on it, and a tidy-up that
removed it would restore the resident loop silently. So the guard is against
the PARSER rather than the help text, and
`tests/test_analysis_is_periodic.py` fails the build on any of seven
mutations -- `Type=simple` restored, `--max-ticks` dropped from either the
unit or the parser, `Restart=always` on a oneshot, the timer pointed
elsewhere, `MemoryHigh` reintroduced, or the interval measured from the
start of a pass instead of its end. All seven were checked by breaking them.

**`Type=oneshot` and `--max-ticks` are two halves of one guarantee.** Either
alone is inert: systemd waits on the process, so a oneshot running a loop
that never returns simply activates forever and looks healthy -- the exact
signature of both stalls.

**THE DAEMON LEAKS ~360 MB/HOUR, AND THE PIPELINE IS NOT WHAT LEAKS.**
Measured from a clean start, every ten-minute sample higher than the last:
900MB at 17:23 to 1796MB at 19:53, linear. A ratchet plateaus; this does
not.

That closes the morning's diagnosis. The daemon had been up sixteen hours,
so ~5.7GB had accumulated against a 3GB ceiling -- the correlation panel
was simply the allocation that could not fit.

Running the pipeline three times in one process retains +511MB, +23MB,
+6MB: **converging to nothing.** So the leak is in the recurring jobs
around it, not in `run_pipeline`. Not yet identified. A `tracemalloc` run
did not finish -- it made a 26-second pipeline take over 900 seconds.

**Also fixed today.** The fallback provisional bar was motionless --
`open = high = low = close = quote` -- and fired whenever ingestion was
more than one bar behind, which on an hourly grid is the first ~20 minutes
of every hour. Measured at 16:04 with the lake at 15:00: ABT 0.789 -> 0.457,
LMT 0.774 -> 0.415, REGN 0.777 -> 0.438. Every intended name refused,
uniformly ~0.34 low. It now opens at the last completed close so the range
is the real move since. Verified live in the append window at 17:06:
+0.016, -0.006, +0.021.

**And the live corrections became properties of the RUN rather than of one
command.** `_command_run_continuous` called `run_pipeline` directly and
applied none of them, so a run it persisted would have reached the dealer
at `execution_lag = 1` over an untrimmed panel -- the TGT fault and the
TMUS fault at once, from a path nobody would check. Latent, never live,
found while checking a definition. `for_live_intent` now owns them and a
test parses the module and fails the build on any caller that persists a
run without them.

**Trading:** -22.01 GBP realised over five closes, two of them gains. The
three losses were all "flattened before the session close" -- positions the
clock closed, not positions the strategy gave up on. The account ended
FLAT, record and account agreeing on size and side, which is the first time
this week the close worked as designed.

**THE DOCUMENTATION PASS FOUND CODE, NOT JUST PROSE.** Asked to make the
docs lean and correct. Two of the findings are not documentation at all.

**`schedule/paper_alert.py` was still in the tree** -- 115 statements, the
email describing what the paper book just did, for a book deleted on
2026-08-30. **Zero percent covered and no importers anywhere**, which is how
it survived twelve days. It was found by measuring coverage to check a
figure in the README, not by looking for it. Deleted.

**And a test fixture referenced two things that do not exist.**
`tests/test_ui.py`'s `dashboard_with_a_position` imports
`cfdinvest.advisor.papertrade` and patches `sources.load_paper_book`; the
module was deleted and the function does not exist. It never failed because
**no test requests the fixture**, so pytest never executes it. A fixture
nothing uses is not coverage, which is precisely what its own docstring was
written to warn about. Deleted.

**Six figures were wrong, and they were wrong in the direction that
flatters.** Every one re-measured rather than adjusted:

    tests            "~2,500" / "~2,830"        3,528
    coverage         "88%"                      85%
    schedule/app.py  "73% covered"              54%  -- the worst in the
                                                project, and the file that
                                                carries dealing, the live
                                                corrections and the
                                                staleness guard
    a persisted run  "about 31MB"               54MB
      of which       "98%, mostly correlation   85%, and correlations were
                      rows"                     removed today
    light artefacts  "under half a megabyte"    8.0MB, sixteen times that
    monitoring       "nine checks"              twelve

The run-size figures were measured at a 10-name universe and never revisited
when it became 50. The consequence is operational rather than cosmetic: the
light artefacts are what retention deliberately KEEPS, and at 21 runs a
session that is about 170MB a day, so "roughly 11GB a year becomes roughly
280MB" no longer holds. No replacement figure is stated, because the right
one depends on a retention window nobody has re-chosen against these sizes.

**And the headline of the two most-read files described a component deleted
twelve days earlier.** `CLAUDE.md` and `README.md` both opened "a multi-asset
CFD backtesting engine, a **forward-testing shadow book**, and a
manual-trading assistant". `README.md` then contradicted itself: line 3
advertised the book, line 209 correctly said it was removed on 2026-08-30.

**Left open.**

* **THE LEAK IS NOT A LEAK, AND THERE IS NOTHING IN THE CODE TO FIX.**
  Chased since 2026-09-09 and settled on 2026-09-12 by measurement. The
  answer is a negative result and it retires the item.

  The split made this tractable: each job can now be run ALONE in one
  process, which is what the earlier hunt could not do -- it got as far as
  "somewhere in the recurring jobs" and stopped.

  Per call, after two warm-up calls, RSS read from /proc with a collection
  between each:

      record-spreads     +0.25 MB, then +0.0, +0.8, +0.2, +0.0   PLATEAUS
      ingest-intraday    +362 MB on call one, then -1.5, +27, -20, +6, +0.8
      poll-live-quotes   +3.3 mean, oscillating
      advisor-alert     +10.5 MB, MONOTONIC: 311.7 327.5 340.9 363.9
      run-intraday       already exonerated: +511, +23, +6, converging

  `record-spreads` is the control and it is what makes the rest readable: a
  job that merely caches plateaus at exactly +0.0. The method can tell a
  cache from a leak.

  **`advisor-alert` looked like the leak and is not.** It runs every five
  minutes, so +10.5 MB a call implies ~126 MB/hour, which would have been
  most of the story. Taken apart:

      live Python objects        75,842 -> 75,857 -> 75,858    FLAT
      bytes held by live ndarrays and DataFrames         0.0 MB
      log handlers               3, 3, 3                       FLAT
      uncollectable (gc.garbage) 0
      types growing monotonically   none, past the second call

  Fifteen objects and nine megabytes is not an object leak, and zero held
  array bytes means nothing numpy or pandas can see is retained. So the
  memory is freed at the Python level and not returned to the OS -- and it
  is held in TWO allocators, which is why one tool never found it:

      glibc malloc_trim(0)              recovers ~35 MB every call
      pyarrow pool.release_unused()     recovers ~40-52 MB every call

  **pyarrow's backend is mimalloc, not glibc**, so `malloc_trim` could never
  have touched it. Parquet reads go through that pool on every call --
  `advisor-alert` loads the signals frame each time -- and its
  `total_allocated_bytes()` is 0.0 MB throughout, so it references nothing
  either; it is simply holding pages.

  A residual of about 13 MB a call survives BOTH reclaims, with the object
  count flat. Nothing in Python holds it. That is fragmentation and arena
  growth, not a forgotten reference.

  **So "fix the leak" has no code change behind it.** A process that exits
  returns everything, and every process became `Type=oneshot` on 2026-09-11
  and 2026-09-12. The architecture change was not a mitigation for an
  unfound bug -- it was the correct fix, and this is why.

  Stated before the numbers were seen, so it could not be read to taste:
  "if RSS falls back after a trim and stays flat, the growth was never a
  reference leak". The first half held and the second did not, which is why
  the hunt continued to pyarrow rather than stopping at glibc.

  **What this says about the 2026-09-11 reading.** "900MB at 17:23 to 1796MB
  at 19:53, linear -- a ratchet plateaus, this does not" was a true
  observation and the wrong inference. In ONE process running twelve jobs
  with very different allocation patterns, arenas fragment against each
  other and the high-water mark climbs for hours before flattening. It looks
  linear precisely because it is many caches and two allocators ratcheting
  at once, not one thing growing without bound.

  **If a long-running process is ever needed again**, the levers are
  `MALLOC_ARENA_MAX`, a periodic `malloc_trim(0)`, and
  `pyarrow.default_memory_pool().release_unused()`. None is shipped, because
  nothing is resident and unmeasured configuration is how thresholds drift.

* **THE SIX-MONTH WINDOW IS BLOCKED BY ONE THING: A YEAR-OVER-YEAR MACRO
  CALCULATION MEASURED IN PRICE BARS.** Diagnosed on the owner's push-back,
  and their argument is what got it right.

  The measurement, on five recent mid-session bars, full span against six
  months, comparing the final bar's target as a SHARE OF EQUITY:

      end bar    full   six months   verdict
      09-04         5            2   DIFFERENT NAMES: BKNG, LMT, NOC
      09-08         9            9   same names, sizes differ (to 2.4x)
      09-09         9            9   same names, one size differs 2.4x
      09-10         6            6   IDENTICAL
      09-11         4            4   IDENTICAL

  **I read that as "six months is not safe" and that was the wrong
  conclusion.** It takes the full-span run as ground truth, which is exactly
  the premise worth doubting: this book flattens at the bell, its time stop
  is 0.29 days, and every session starts flat, so there is no carried state
  and no mechanism by which 2023 informs the next four hours. The owner's
  objection -- there is not a single stock where 3.5-year-old data helps
  predict tomorrow's direction -- is the right frame, and the disagreement is
  evidence about a DEPENDENCY rather than about a window.

  Bisected by stage on the 09-04 bar:

      analysis panels   close     IDENTICAL across 55 columns
                        macro     IDENTICAL across 12 columns
      regimes           growth_regime     full 'contraction'  short 'unknown'
                        inflation_regime  full 'stable'       short 'unknown'
      signals           BKNG/LMT/NOC      full 'short'        short 'flat'

  Prices identical. Macro inputs identical at the decision bar -- INDPRO
  year-on-year 0.003375 and CPIAUCSL 0.000737 in BOTH runs, to six decimals.
  Only the LABEL differs, and an unknown macro regime turns 20 of 55 names
  flat.

  **The cause, measured rather than reasoned:**

      periods_per_year          1764   (7 hourly bars x 252 sessions)
      bars in six months         891
      needed: year + momentum   1827   about 12.4 months

  `_macro_lookback` resolves to the frame's own `periods_per_year`, so the
  growth and inflation classifiers do a genuine YEAR-over-year change -- and
  they do it in PRICE BARS on the PRICE calendar. A six-month price window
  cannot resolve it at any warm-up, because the macro panel is reindexed to
  that calendar and the 1,764-bar shift falls off the start however much
  macro history is loaded. Proved by loading macro with `start=None`: the
  leading NaNs went 348 to 0 and 327 to 0, the year-on-year resolved on 639
  of 891 rows instead of 291, and **not one decision changed.** That change
  was reverted rather than kept, because its stated reason was disproved.

  **And this is what the label DOES**, which is the part that matters:

      allow_short = combined.isin(short_regimes) | macro.isin({"contraction"})

  A short is permitted only in a `crisis` combined regime or when the macro
  label reads `contraction`, and `allow_when_unknown` is False. So whether
  this book may go short on an ordinary day is decided by a year-over-year
  change in monthly FRED data published in arrears -- over a live intraday
  signal that had BKNG, LMT and NOC as shorts. That is the owner's second
  point exactly: backwards-looking data outranking the near-live data
  collected through the day.

  **RETRACTED, same session: I claimed `periods=252` meant the year-on-year
  really spanned about seven weeks.** It does not. `classify_growth` defaults
  to 252 but the pipeline passes 1,764, so it is a true year. The seven-week
  figure came from calling the function by hand at its default, and the
  disagreement I found between `regimes.components` and
  `classify_macro(analysis.macro)` -- 'contraction' against 'expansion' -- is
  that same default, not two owners for one quantity. Recorded because it was
  one step from being written down as a bug in a file whose whole discipline
  is not doing that.

  **RESOLVED 2026-09-12, and the fix took three attempts.**

  `RegimeConfig.macro_on_own_calendar` classifies on a MONTHLY grid indexed
  by PUBLICATION date, where a year is twelve rows. Measured on the same five
  bars:

      full span    5, 9, 9, 6, 4 held   macro contraction throughout
      six months   5, 9, 9, 6, 4 held   macro contraction throughout
      identical on a non-empty book: 5 of 5, against 2 of 5 before

  The full-span column is UNCHANGED from the shipped behaviour, and on 09-04
  the six-month run GAINED BKNG, LMT and NOC rather than the full run losing
  them -- it reaches the same answer by seeing more, which is the difference
  between a fix and a wash.

  **The second attempt scored 5 of 5 and was wrong**, which is the part worth
  keeping. It reindexed monthly labels onto the hourly calendar, matching
  almost no rows, so every bar fell through to `unknown` -- on BOTH runs,
  including the full span where the regime had resolved. Agreement because
  neither side can see anything is the worst kind of green, and it would have
  shipped as a fix. The acceptance test is not "do they agree"; it is "does
  the full-span answer survive AND does the short run resolve".

  The first attempt failed differently: "the series' own calendar" is the
  UNION of every series' dates, and DFF, DGS10 and VIXCLS are daily, so the
  index came out daily with 13,403 rows and a twelve-row shift moved back
  twelve DAYS onto a NaN.

  Publication dating is not cosmetic: indexing by observation date would
  back-date the August figure to before it was knowable, a lookahead in the
  one place nobody checks, since the bar panel gets this right through
  `publication_aware_ffill` and this panel bypasses it.

  **The flag defaults False.** On these five dates the live decision does not
  move -- the full-span column is identical either way -- but across 3.65
  years the labels differ materially (unknown 1,827 bars to 0, stagflation 84
  to 586, overheating 0 to 294), so every recorded research figure would
  move. Turning it on, and then shortening the window it unblocks, are the
  owner's decisions and are recorded as ready rather than taken.

  *Strategy, and it is the owner's.* Whether a monthly, lagged,
  year-over-year label should gate a book whose median position lives four
  hours. This file already records the answer from 2026-08-30 -- "every
  intervention slower than the hold failed... a label computed over a
  multi-day window cannot inform a decision about the next four hours" -- and
  a year-over-year macro series is the slowest label in the system. That is
  an argument and a prior measurement, not a measurement of THIS gate, and
  the gate has never been measured on its own. It needs the battery before it
  is removed, because removing it changes which trades the account may take.

* **A PLAIN RESEARCH RUN NO LONGER REPRODUCES THE BATTERY THAT JUSTIFIED THE
  SHIPPED CONFIGURATION, AND THAT BLOCKS EVERY SWEEP.** Found on 2026-09-11
  while trying to answer whether the regime layer earns its place.

  `_backtest_config` at the shipped settings -- universe 50, `execution_lag`
  1, `entry_confidence` 0.75, verified by printing them -- returns:

      as built                        CAGR  -84.2%   maxDD -99.9%   trades 38,877
      plus the session-end flatten    CAGR  -84.8%   maxDD -99.9%   trades 35,293
      recorded 2026-09-08, cap8/t50   CAGR +191.0%   maxDD  -6.6%   trades ~3,219

  Eleven times the trades and the wrong sign. The trade count being orders of
  magnitude out is exactly how the 2026-08-31 harness error was caught, and
  this file's own rule is that a sweep must reproduce a recorded figure
  before any arm is read. **So no arm was read, and the regime question is
  UNANSWERED rather than answered either way.**

  Two candidates and neither is established. Either the battery's harness did
  something `_backtest_config` does not -- the daily screen re-selection is
  the obvious suspect, since "the screen's daily selection IS the strategy"
  and this run pins one 50-name list across 3.65 years -- or something has
  regressed since 2026-09-08. The first would mean the production config path
  and the research path disagree, which is the shadow-book failure wearing
  new clothes; the second would mean the shipped configuration is justified
  by a figure nothing currently produces.

  **Until it is reconciled, no measured claim about a parameter can be made**,
  because every one of them is a difference between two runs of this harness.

  Two things found on the way that do NOT depend on the broken P&L, because
  they are read off the regime labels rather than the equity curve:

      macro label, over 6,467 bars of the full span
        contraction   2,724   42.1%   <- the ONLY value that permits a short
        unknown       1,827   28.3%
        expansion     1,392   21.5%
        slowdown        440    6.8%
        stagflation      84    1.3%
        overheating       0    0.0%

  The 1,827 unknown bars are exactly `periods_per_year` 1,764 plus the
  63-bar momentum -- the warm-up, to the bar, which independently confirms
  the diagnosis above. So for the first 28% of any run the book cannot short
  at all unless the combined regime reads `crisis`, and that is a property of
  the window rather than of the market.

* **RESOLVED 2026-09-12, and it was worse than "two owners".** The box was
  running `MemoryHigh=5G` and `MemoryMax=6G` on `cfdinvest` while the
  shipped unit set `MemoryMax=2G` and no `MemoryHigh` at all -- left over
  from raising the limit by hand during the 2026-09-11 stall.

  `systemctl set-property` writes to `/etc/systemd/system.control/`, which
  OUTRANKS the unit file and survives deploys, reboots and `daemon-reload`.
  So the repository, the tests and the deploy all described one
  configuration and the machine ran another.

  **And MemoryHigh is the specific directive that caused the 2026-09-09
  stall** -- it throttles instead of failing, so the process never dies,
  `Restart` never fires, the unit stays `active`, and the account silently
  stops dealing. `tests/test_analysis_is_periodic.py` asserts the FILE does
  not set it, and that test passed for a day while production did.
  **Only the box can check the box.**

  Cleared with `systemctl revert`, and `deploy.sh` now fails when any
  `MemoryHigh` is in force or any `system.control` override exists for a
  cfdinvest unit, so it cannot come back quietly.
* `MIN_SESSION_MINUTES = 30.0` remains provisional and unmeasured.

### What changed on 2026-09-10

The day the last look turned out not to be looking, and a permitted action
turned out to jam the dealer. Both were found by measurement rather than by
reading, and the first was found only because a suspiciously perfect number
was treated as a bug.

**THE LAST LOOK COULD NOT REACH ITS OWN PASS MARK, AND THEN COULD NOT MOVE
AT ALL.** Two faults in one component, the second introduced while fixing
the first.

*The original.* `ProvisionalRepository` appended the broker's quote as a new
bar with open, high, low and close all equal -- zero range by construction.
Every range-scaled input read that bar as motionless, which barely moves a
weak signal and collapses a strong one. Measured across the 50-name universe
against the engine's own reading on the same bar:

    engine band   n    mean engine   mean live      gap
    >= 0.75       2        0.816       0.492     -0.324
    0.60-0.75     1        0.650       0.656     +0.006
    0.40-0.60    17        0.469       0.475     +0.006
    < 0.40       26        0.316       0.306     -0.010

Agreement to a hundredth everywhere except at the top, where it collapsed by
a third. **Not one of the 46 could reach 0.75; the highest live reading in
the book was 0.656.** The gate had a pass mark the check could not reach, so
the account could barely open a position -- and the ones that did get
through were the pathological cases where the dilution inverts.

It went unnoticed because the last look was validated at `entry_confidence`
0.35, where a shift of 0.32 rarely crosses the line -- the 18.7% modelled
against 20.7% measured recorded on 2026-09-03 was taken on that scale.
Raising the gate to 0.75 on 2026-09-04 silently moved the mark onto a scale
the check could not reach.

*The one I introduced while fixing it.* The fix updates the bar in progress
instead of appending, and `load_market` then returned on
`if not rows: return frame` -- so once every name took the update branch,
`rows` was empty on every pass and the whole check returned the lake
untouched. **The quote never reached the computation.** Between 6a81863 and
9638b1f the last look approved whatever the engine proposed, which is
fail-open in the one place this project has been careful to keep
fail-closed.

**The measurement that hid it was mine.** The first calibration fed the
lake's own close in as the live price, so the update was a no-op by
construction and every gap read exactly 0.000 -- which reads as a fix
working perfectly. Re-run against real broker quotes it read 0.000 again,
and that was the tell: the quotes differed from the lake on all 50 names, so
zero was impossible. The decisive test is not a value but a response:

    moving every quote by 5%, before the second fix    0 of 50 readings move
    after                                             45 of 50 readings move
                                                      mean absolute move 0.322

The six that do not move read confidence 0.000 and direction flat -- names
with no signal, where there is nothing to re-check and the gate refuses them
anyway. Two of those (CAT, WMT) sit at 0.15 in the engine against 0.00 live,
a real difference at the bottom of the range where nothing can open.

After both fixes, band by band, against real quotes:

    engine band   n    mean engine   mean live      gap
    >= 0.75       1        0.803       0.804     +0.001
    0.60-0.75     1        0.641       0.643     +0.002
    0.40-0.60    20        0.463       0.464     +0.000
    < 0.40       24        0.318       0.308     -0.010

The gate is reachable again: the highest live reading is 0.804 against 0.656
before.

**This is the inert-gate failure again, and it arrived twice in one day
wearing opposite signs.** First a gate so strict nothing could pass, then
one so inert everything did. Both reported plausible numbers.
`tests/test_livecheck_responds.py` therefore asserts the *property* -- two
quotes that differ must produce panels that differ -- rather than a value,
because a test asserting "the close equals the quote" passes against a write
that lands on a throwaway copy.

**THE CONCENTRATION CAP WAS DEFEATED, AND NOTHING NOTICED.** Found at 19:00
on the owner's observation that the day's trades looked like poor choices
made from misinterpreted data. They were, and not in the way either of us
first thought: the names were fine and the SIZING was not.

Read off the account at 19:05, with the cap set to 20% of gross:

    name   legs   notional GBP   share of gross
    SPGI      3          5,275           100.0%

    gross 5,275 = 1.10x equity, comfortably inside max_leverage 3.5

One name, the whole book, against a cap that never fired once.

**Capital nets only OPPOSING trades.** The account is in netting mode --
confirmed by the owner on 2026-09-03 and verified with a real order on
2026-09-04 -- and that means a BUY closes a SELL. It does not mean two
SELLs merge. Same-direction opens on one epic stay separate positions with
separate deal ids:

    17:36:52  SPGI SELL 1.99 @ 414.93
    18:18:36  SPGI SELL 8.64 @ 413.14
    18:40:14  SPGI SELL 8.67 @ 412.13     total 19.30 units

`_command_trade_capital` builds its view as ``{p.epic: ... for p in held}``
-- a dict keyed by epic -- so three legs collapsed to whichever came last.
**Every downstream limit was then measuring 8.67 units where the account
held 19.30**, including the concentration cap, which is why it passed a
book that was 100% one name.

**And the collapse is what CREATED the legs.** Each pass saw a third of the
position, measured it against the target and topped it up again. The three
legs are the bug's own footprints; left running it would have kept adding.

**A close shut one leg**, which is the half that had to be fixed during the
session. `close_position` takes a single deal id, so the flatten before the
bell would have closed 8.67 units and carried 10.63 overnight -- in the
configuration whose entire purpose is not to hold overnight, on a record
that would have said flat. `_other_legs` now closes the rest, each one
recorded so the order store still matches the account.

**It missed by four minutes.** The flatten ran at 19:01:57 under the old
process; the fix restarted the service at 19:05:36. That pass closed TMUS,
HD, LULU and one SPGI leg and left two.

**The sizing half is NOT fixed, deliberately.** The collapsed dict still
under-states what is held. Fixing it changes what the engine believes it
owns, which changes sizing on every pass, and that is a measured change
rather than a third edit to the dealing path minutes before a close.

**What this says about the other limits.** `max_leverage` sums notional
across the dict, so it under-states gross the same way -- it read 1.10x
where the real figure was the same only because SPGI was the only name
left. With several multi-leg positions it would read low and permit more.
`reconcile` compares epics rather than sizes, so it cannot see this at all;
that is recorded on 2026-09-04 as a known blind spot and this is the first
time it has cost anything. Anything in this file that describes the
concentration cap as binding was measured in a backtest, where one
instrument is one position by construction, and has never been tested
against a venue that splits a holding.

**The day's realised loss was not the selection.** -66.62 GBP, entirely two
positions closed within minutes of opening: TGT at eight minutes (a hand
closure, mine, on the owner's instruction -- the short would have been
roughly flat if held: 156.10 against 156.06 at 19:00) and TMUS at twenty
minutes (the engine exiting on a half-filled bar). Measured against the
four names that cleared the gate at 13:00 and were missed, the two that
were taken moved BETTER -- +1.18% against +0.35% held from 13:00. The fault
was holding period and sizing, not choice of name.

**THE PLUMBING, FIXED — five changes, one fault.** Done after the close on
the owner's instruction, with the market shut so a restart cost nothing.

The fault, once: **the record and the account view both modelled ONE
POSITION PER INSTRUMENT, and Capital models one per order.** Everything
below follows from that, and fixing four of five would have left the
account wrong in the fifth way.

    _aggregate_positions   the broker's legs summed per instrument, every
                           deal id carried. Sizes summed SIGNED so an
                           opposing pair nets rather than doubles.
    open_orders            rows replayed per DEAL ID and summed per epic,
                           so a close removes the leg it names. A close
                           naming no known leg still clears the epic --
                           after a resize the recorded id is the ORDER's,
                           and believing a leg is open when it is not is
                           the direction that halts dealing.
    _other_legs            a close shuts every leg on the instrument.
    actionable             **a halt stops OPENING and lets closing through.**
    record_arrival         the mirror of `record_departure`.
    _resulting_position    an open records the side the BROKER filled.

**The halt change has the most reach and is the one to argue with first.**
It permits an order on a book the app has just admitted it cannot
reconcile. The argument for it is that this module already makes it about
margin, in these words: closes are never refused, because a book short of
margin is exactly the one that most needs to reduce. A close commits no
capital, needs no sizing, cannot breach a limit, and acts on a deal id the
BROKER supplied rather than on anything the record believes. Every argument
for halting is an argument about taking on exposure.
`test_a_halted_report_places_nothing_whatever_the_order` asserted the old
contract and is rewritten rather than deleted, carrying what it cost.

**The side bug was found by running the new reader against the LIVE record,
not by a test.** Sizes agreed at 17.31 units and the side did not: the
record said SPGI BUY where the account held SELL, because
`_resulting_position` derived the side from the sign of the intent's target
and the console script that wrote those rows passed an unsigned magnitude.
`reconcile` compares epics, so the record disagreed with the account about
the side of a live position and reported clean. That is the fifth time this
week the real thing on real data found what the suite could not, and it is
why the rule exists.

**Verified on the box afterwards**, which is the whole point:

    record   SPGI 17.31 SELL, 2 legs
    account  SPGI 17.31 SELL, 2 legs
    reconcile -> unexplained: none, missing: none

**A sixth change, on the owner's objection, and it caught a bug in itself.**
Asked whether the system should evaluate a carried position before closing
it -- what if SPGI is a candidate again tomorrow? Closing a trade only to
immediately open a new one does not make sense.

It does not, and the completed-bar rule shipped hours earlier is what would
have caused it. `intended_positions` reads `positions.iloc[-1]`, and on a
session's last bar that book is FLAT BY CONSTRUCTION because the flatten is
modelled. Before this session's first bar completes, the newest COMPLETED
bar IS the previous session's last, so the intent reads "hold nothing" when
it means "yesterday ended flat". SPGI, carried overnight at 0.901 on its
last completed bar, would have been closed about 13:35 and bought back
about 14:05 -- the spread twice, to arrive where it started.

`decision_is_a_previous_session_close` declines to act on it, and waits at
most one bar. It decides nothing about the position: once this session's
first bar completes, `plan_orders` does what it always did -- target
against held, `none` when they agree, a close when they do not. That
machinery was being denied the chance to run.

**The first version of the rule asked the wrong question and its own test
caught it.** It tested whether the bar was the last of its session, which
cannot be told apart from "the last bar we happen to have, because
ingestion stopped at 15:00" -- so a stale lake would have silently stopped
the account ever closing anything. The rule is now about the harm: an
earlier day AND a flat intent, so acting would EMPTY the book on another
day's view. A stale bar still holding positions keeps the old behaviour.

The test fixture was wrong too, and in the same family: it held a position
on every bar, which is not a book this engine can produce. Testing against
a shape the code cannot see proves nothing -- the same mistake that let the
completed-bar trim ship inert twice the same afternoon.

**What is NOT fixed, and should be read as the honest state.**

* **Nothing tells the owner when the app is wrong.** Every fault this week
  was found because the owner noticed something or because I went digging.
  A daily verification -- what the page showed, what the engine intended,
  what the account did, what was refused and why, the position at the close
  -- would have surfaced every one of them on day one in a form nobody has
  to ask me about. That is worth more than any single fix here and it is
  not built.
* **The stale-intent loop is now COUNTABLE, and it is smaller than it
  looked.** Measured 2026-09-12, before changing anything.

  Raw refusal events by day, from the order store:

      2026-09-08   60        2026-09-10   62
      2026-09-09   77        2026-09-11   15

  A fourfold drop on 09-11 -- the first full day after the last look could
  reach its own 0.75 pass mark, the multi-leg fix, and the dealer moving
  into its own process. `not re-checked` appears on no day, so the gate is
  forming opinions rather than failing. Eight of 24 refused names do recur
  on a later day, which is the loop's signature.

  **A per-day RATE is not quoted, because the reading was wrong.** The first
  attempt showed 100% on two days; its opens-detection failed, so the
  denominator was refusals alone. BKNG demonstrably opened on 2026-09-08.
  The counts above are sound and the rates were discarded.

  `intended_positions` now carries **`entered_bars_ago`** per row: completed
  bars since the ENGINE entered that position, zero meaning it opened on the
  newest completed bar. That separates the two things a refusal can mean --
  the engine chasing an entry the account never got, against a signal that
  decayed and a gate doing its job -- which reading order rows cannot.

  **MEASURED 2026-09-19: the loop is 70.5% of refusal EVENTS and 0% of
  refused INSTRUMENT-DAYS, so it explains none of the rate below.** Every
  chase echoes a fresh refusal earlier the same day, 20 of 20. Enforcement
  would remove 557 repeated refusals and zero trades. See the 2026-09-19
  entry; the paragraph below is what was believed before it.

  **Reported, NOT enforced, and deliberately.** Refusing to open on a
  non-zero age is the obvious fix and it suppresses entries in a book where
  20% of trips produce all the profit. Nothing yet measures how many
  refusals are the loop, the evidence already says most of the problem went
  with the 09-10 and 09-11 fixes, and a Saturday with the market shut is no
  place to change what the account trades on a hypothesis.
  `tests/test_stale_intent_is_visible.py` fails the build if it starts being
  enforced without somebody saying so; five mutations checked.

  One of those mutations failed first time and is worth keeping: the test
  asserted `"entered_bars_ago"` appeared in the source, which is a SUBSTRING
  of `"entered_bars_ago_renamed"`, so it passed against the field being
  renamed away. Anchored with the colon. Same trap as the unit-file
  assertion that once passed against a commented-out line.
* `MIN_SESSION_MINUTES = 30.0` is still provisional and unmeasured.
* **The account carried SPGI overnight**, 17.31 units short. The flatten at
  19:01 ran four minutes before the multi-leg fix restarted the service,
  and the reconciliation halt then blocked every later close. Tomorrow's
  first pass should shut it: before 14:00 UTC the newest completed bar is
  the previous session's last, where the book is flattened, so the intent
  is "hold nothing" and opens are impossible.

**AND THE HALT BLOCKED THE CLOSE THAT WOULD HAVE FIXED IT.** The third
consequence of the same root cause, an hour after the first two, and the
one that says something about the design rather than about a bug.

At 19:22 the bridge halted on `unexplained: SPGI` -- a position in the
account and not in the record. It was right that they disagreed. The reason
is the same collapse: the flatten at 19:01 wrote ONE close row, `open_
orders` is keyed by epic, and that row removed the instrument from the
record while two legs were still open. Record flat, account not.

**`plan_orders` halts before it plans**, so no intent of any kind is
produced -- including the close. The `_other_legs` fix deployed at 19:05
would have flattened both legs and never got the chance to run. A guard
against acting on a misunderstood account prevented the one action that
reduces exposure, thirty minutes before the bell, in the configuration
whose whole purpose is to be flat overnight.

**This project already knows the answer and applies it elsewhere.** The
margin guard refuses opens and never refuses closes, for a reason written
into `plan_orders`: "a book short of margin is exactly the one that most
needs to reduce". A book the app does not understand is exactly the one
that most needs to be reducible. The reconciliation halt should stop
OPENING and let closing through -- the halt's own message already says
"Existing positions were left alone. Nothing was closed", which reads as
reassurance and is the defect.

Not changed tonight. It is a change to the one guard standing between a
misread account and a series of wrong orders, and it goes in with tests and
a measured look at what a halt should permit, not at 19:50 with the market
closing.

**How it was resolved, on the owner's decision.** The record was corrected
to match the account rather than the position closed by hand: every value
read from the broker -- size, direction, level, deal id -- one row per leg,
so nothing was averaged and no price that never traded was written. That
cleared the halt and let the app do its own closing, which is what the
owner has asked for throughout.

`record_departure` exists for the other direction and this is its mirror.
That the mirror had to be improvised at the console is itself the finding:
the record can be behind the account in both directions, and only one of
them had a way back.

**THE ROOT CAUSE, STATED ONCE.** The record models ONE POSITION PER
INSTRUMENT. Capital models one position per order, merging only opposing
trades. Every guard built on the record inherits that mismatch, and today
it produced three separate failures in six hours: a concentration cap that
measured a third of the book, a flatten that closed a third of a position,
and a halt that blocked its own remedy. Fixing the sizing dict alone would
close one of the three.

**WHICH BAR DOES THE DEALER DECIDE ON? Asked twice, answered wrongly twice,
and the second answer was mine.** The owner's read was "TMUS was a bad
choice, it should never have been chosen". They were right that something
was wrong and right to say so before I had finished measuring -- and the
specific claim turned out not to hold: on completed data TMUS clears at
0.779. What was wrong was the BASIS of the decision, not its answer. The
retraction below is part of the entry rather than a footnote to it.

**RETRACTED WITHIN THE HOUR, and the retraction is the point.** This first
said "TMUS read 0.398, 0.464 and 0.415 across today's three completed
hourly bars", and that 0.415 is not a completed reading. It is the 15:00
bar at thirty-one minutes old, taken from the 15:31 run and mistaken for
the finished value. **Completed, the 15:00 bar reads 0.779, and TMUS clears
the gate legitimately.** So the position the account holds is correct, and
"TMUS should never have been chosen" is NOT supported.

The correct completed sequence, and the same bar read repeatedly as it
filled in:

    completed bars    13:00  0.398    14:00  0.464    15:00  0.779

    run                newest bar   age of that bar   TMUS confidence
    20260910T144601Z   14:00        complete                    0.445
    20260910T151118Z   15:00        11 min                      0.771   <- opened
    20260910T153148Z   15:00        31 min                      0.415   <- exited
    20260910T155248Z   15:00        52 min                      0.770   <- opened again
    20260910T165458Z   15:00        complete                    0.779

**What survives is the churn, and it is enough on its own.** One bar drove
three account actions -- open, exit, re-open -- inside forty minutes, on
readings of 0.771, 0.415 and 0.770 that are the same hour being sampled
before it finished. That the hour happened to END above the gate is luck,
not correctness: at 15:31 the engine exited a position it would have kept
had it waited, paying a spread each way to find out.

Eleven minutes of an hour is not an hour. The decision was invalid however
the bar closed, and a rule that is right by coincidence is the shadow-book
failure with better manners.

I nearly wrote the wrong number into this file permanently, an hour after
writing the section above about doing exactly that. The figure was read
from a run whose newest bar was still in progress -- which is the very
fault the entry is about.

`INTENT_EXECUTION_LAG = 0` was shipped on 2026-09-09 to stop the dealer
acting on an eighteen-hour-old signal -- the TGT trade -- and it does. But
the newest bar is the bar IN PROGRESS, so the two faults are one question
with two wrong answers: lag 1 gives a bar eighteen hours stale at the open,
lag 0 gives a bar eleven minutes old. Every figure this project holds was
measured on completed bars.

**The intent run now stops at the newest bar that has FINISHED.**
`repository.slice_range` is inclusive, so an end of 14:00 keeps the 14:00
bar and drops the partial 15:00. The lag stays at 0, so the dealer acts on
the newest bar it is given, and the page reads the same run -- page and
dealer still agree, which is what the lag change was for. No new threshold
and no new clock: the rule is that a decision uses data that exists.

**The first hour falls out rather than needing a rule**, which is what says
the shape is right. Before 14:00 UTC no bar of the session has finished, so
the newest completed bar is the previous session's last -- and the book is
flattened there, so the intent is "hold nothing" and nothing can open. The
first entry becomes possible when the 13:00 bar completes at 14:00, thirty
minutes after the 13:30 open: the cadence the owner asked for on
2026-09-09, arrived at from the data rather than from `open_delay_minutes`,
which stays at 0 and is now redundant rather than wrong.
**QUALIFIED 2026-09-26: redundant for the live path and wrong for a
backtest.** A research run decides on bar N and fills at N+1, so with a
delay of 0 it filled every session's opening bar on the previous evening's
signal -- a trade the account never takes. `research_backtest` now refuses
the opening bar.

**IT SHIPPED INERT TWICE, AND THAT IS THE MORE USEFUL HALF OF THIS ENTRY.**

    16:04  deployed.  The run at 16:13 still had a newest bar of 16:00.
    16:22  deployed.  The run at 16:34 still had a newest bar of 16:00.
    16:45  deployed.  Trimmed.

First, `--interval` defaults to `None`, which does not mean "no bars" but
"whatever `market.interval` says" -- so the trim read `None` on every
scheduled run and took the deliberate "leave it alone rather than guess"
path. Second, `market.interval` is **`capital_1h`**, a LAKE STORE NAME kept
distinct so Capital's hourly bars never collide with yfinance's `1h`;
`pd.Timedelta("capital_1h")` is a ValueError, and the same safe fallback
fired again.

**Every test passed through both**, because every test handed the helper a
frequency string of its own choosing. The live path never passes one. So
the test that matters reads the SHIPPED CONFIGURATION and asserts that
whatever `market.interval` declares resolves to a bar span -- "test the
property, not the constant" applied to a fixture rather than a threshold:
the input has to come from where the live path gets it.

`capital_prices.resolution_for` is the existing single owner of the
store-name mapping and is used rather than a second parser.

Both inert deploys were caught by reading the run on the box, minutes
apart, rather than by trusting a green suite. This is the project's oldest
failure -- a gate reporting success while doing nothing -- committed twice
in ninety minutes by the person writing about it.

**And the deploying itself cost the session.** Each deploy restarts the
daemon, and a restart runs ingestion, macro, earnings and filings before it
can deal again -- about nine minutes. Nine restarts today, and **five
dealing passes ran where roughly nine were due**:

    13:36  opened TGT, refused 4        <- the broken last look
    14:18  NOT TRADING (TGT jam)
    14:46  NOT TRADING (TGT jam)
    15:12  opened TMUS, refused 5       <- an eleven-minute bar
    15:32  closed TMUS, refused 5
    16:14  refused 5
    16:34  refused 5

**Do not deploy during a session.** The fix is worth less than the passes it
costs, unless what is running is actively placing wrong trades -- which was
the case today, and is the only reason these went out.

**What the refusals were, and why they were right.** BLK, HD, HON and SPGI
all cleared the gate at 13:00 and collapsed within the hour -- 0.815 to
0.471, 0.787 to 0.445, 0.763 to 0.398, 0.846 to 0.517. The engine entered
them in simulation at that bar and went on intending them; the account was
jammed and flat, so every later pass tried to OPEN them fresh and the last
look correctly refused. Those trades existed for one pass and were gone by
14:00. The 83% refusal rate on those passes is not the gate misfiring: it
is the account trying to buy yesterday's opportunity.

**A HAND CLOSURE JAMMED THE DEALER FOR A WHOLE SESSION AND NOTHING COULD
CLEAR IT.** The account opened nothing all day and the last look was not
why. Every pass from 13:36 halted on:

    Capital: NOT TRADING -- the account and the record disagree
    - missing: TGT. Opening nothing until a person has looked.

**CORRECTED 2026-09-10, and the correction matters.** This first said the
OWNER closed TGT by hand. They did not, and they said so. Read off the
broker's own activity log rather than assumed the second time:

    13:36:14  WORKING_ORDER  EXECUTED  USER  SELL 28.7  -> POSITION @ 156.10
    13:44:55  WORKING_ORDER  EXECUTED  USER  BUY  28.7  -> closed @ 158.43

    transaction: "Trade closed", -49.47 GBP, 13:44:55 UTC

`source` is USER on every row, so it was neither a broker stop-out nor a
margin close, and the app's own record holds no `close` plan or result for
TGT at all -- so the dealing path never placed one either. **It was closed
by ME, through the API, on the owner's instruction to close it.** Going
round the dealing path instead of through it is what left no record.

So the benign cause here was not a person at a screen. It was the assistant
placing an order by a side channel, and that is a worse habit than the one
originally written down, because it is entirely avoidable: a close the app
places should go through the app.

The **permitted action** the design must survive is still real -- the
owner's stated mode is that the app manages things except for an emergency
closure -- and it is now joined by a second cause with the same signature.
Either way no result row was written, the record went on believing TGT was
held, and the bridge refused to open anything for the rest of the day.

The guard was doing exactly what it says. The fault is that it had no way
back, and that the jam was indistinguishable from routine: one warning line
every fifteen minutes while the book sat flat through a trading session.

**The two directions are not symmetrical and are now treated differently.**
An UNEXPLAINED position is money at risk nobody chose and still halts
everything. A MISSING position is the record being behind the account, and
the account is the truth about what is held.

What makes healing the second safe was checked rather than assumed:
**`placed` is read by `reconcile` and by nothing else in `plan_orders`.**
Every position figure -- sizing, exposure, the leverage and concentration
caps -- comes from `positions`, the broker's own answer. So a record behind
the account cannot produce a wrong order; it can only stop the account
trading. The bridge's docstring claimed a missing position means "the engine
is reasoning about a position that does not exist", and that is **not true
of this code**. The claim is struck.

`persist.orders.record_departure` writes the close that happened, with the
exit price **absent rather than invented** -- this app did not place the
close, and `completed_trips` already skips a close with no level, so an
unknown exit yields no P&L rather than one computed against zero. The row
carries `reconciled: True` so a hand closure can never be read as a close
the app placed, and so the two causes can be counted apart: a rising count
of these is an order path recording fills it is not getting, which is worse
and looks identical from here.

**It worked on the first pass after the deploy, at 15:12 UTC:**

    15:12:01  1 position(s) in the record are not on the account (TGT).
              Recording them as closed
    15:12:04  opened 1, resized 0, closed 0, refused 5, balance 4775.99

    TGT   close    reconciled
    BLK   refused  no longer clears the bar
    HD    refused  no longer clears the bar
    HON   refused  no longer clears the bar
    MRK   refused  no longer clears the bar
    SPGI  refused  no longer clears the bar
    TMUS  open

The session's first position, and the last look discriminating rather than
blocking everything or approving everything.

**What to watch, and it is not reassuring yet.** Five refusals to one open
is 83% on this pass against 18.7% modelled and 20.7% measured in the
account's first week. One pass is not a rate, and the engine's run bar was
14:00 while the pass dealt at 15:12, so an hour of price movement separates
the two readings -- which is the gate doing its job. But this file's own
watch-list says a sustained rate far above 20.7% is the gate misfiring
rather than protecting, and the refusal rate is the first thing to read
tomorrow.

**Left open.** The departure row carries no exit price, because
`record_departure` refuses to invent one. The broker's activity log HAS it
-- 158.43, against the 156.10 open -- so this trip could be paired properly
rather than dropped from `completed_trips`. Reading the close back from the
broker when a position departs is the right fix and is not built; until it
is, an out-of-band close costs the forward record one trip, and the forward
record is the only trustworthy evidence this project holds.

`MIN_SESSION_MINUTES = 30.0` in the maturity guard is still
provisional and unmeasured. And the 2026-09-03 last-look figures -- 18.7%
modelled, 20.7% measured -- describe the 0.35-gate configuration on a check
that has since been shown unable to reach 0.75. They must not be quoted
against the current setup.

### What changed on 2026-09-08

The first live session of the day-trading configuration, and the day the
size curve turned out never to have described this account.

**The account opened its first trade at 15:22 UTC**, and the record of how
it got there is the useful part:

    14:41  BKNG   refused   no longer clears the bar
    15:02  BKNG   refused   no longer clears the bar
    15:22  BKNG   open
    15:22  CMCSA  refused   no longer clears the bar
    15:22  INTC   refused   no longer clears the bar
    15:22  ISRG   refused   no longer clears the bar
    15:22  LLY    refused   no longer clears the bar

That is the last look working: refused twice, then opened when the live
quote still agreed, with four other candidates refused on the same pass.
Earlier refusals were `within the opening window` -- `open_delay_minutes`
correctly declining to deal before 14:00.

**The owner's observation was that nothing was happening, and that the
25-name cap was holding it back. It was, and it is measurable exactly.**
Clearing the 0.75 gate is a property of the instrument and the bar, not of
the universe size -- the screen decides which names are ELIGIBLE and the
gate then decides which of those open. So counting how many of all 100
candidates clear it says what the cap costs, with no alternative history to
simulate:

    bar (UTC)          clears 0.75   inside the 25   refused by the cap
    2026-09-08 13:00            17               6                   11
    2026-09-08 14:00             4               1                    3

**The mechanism is that the screen and the gate select on different
timescales.** The screen ranks on liquidity, volatility and continuity --
slow properties recorded once a day -- while the gate asks whether an
instrument has a signal on this bar. Nothing makes those coincide, so
narrowing the eligible set by the slow criterion discards names the fast one
would have taken. That reframes the size curve: widening buys FEWER MISSED
SIGNALS rather than diversification, which is what the idle rate falling
from 65% of bars at 25 names to 43% at 100 was describing all along.

**Raising the cap to 70 put the account on EIGHT names.** `max_per_sector`
is 5 and there are nine sectors, so the screen can fill at most 38 of the
hundred candidates. It returned 38, `traded_universe` refuses a selection
whose size does not match the intended target -- refuses *whole*, by
design -- and fell back to `market.tickers`. Minutes only, and solely
because the change was verified afterwards; no dealing pass ran in the
window. Reverted to 30, which the screen could deliver.

**THE ROOT CAUSE IS LARGER THAN THE INCIDENT, AND IT INVALIDATES EVERY SIZE
CURVE THIS PROJECT HAS RECORDED.** The screen does not take the top N of its
ranking. It walks the ranking skipping names whose sector is already full,
and reaches further down. Every sweep that produced a size curve took the
raw ranking's first N.

    harness top-30   MU INTC AMD LRCX AMAT PLTR NOW KLAC ORCL QCOM TSLA COIN
                     PANW AVGO ANET SHOP IBM META CRM TXN INTU CAT ADBE MSFT
                     NVDA CSCO AMZN GOOGL UBER BKNG

    screen's real 30 MU INTC AMD PLTR LRCX TSLA CAT LLY BKNG ISRG NKE GS MPC
                     LULU SLB CMCSA MRK TMO TMUS DHR DE COP XOM WMT HON SPGI
                     UPS EOG LMT PGR

**Eight names in common.** The harness held twenty-two technology names; the
account holds a book across nine sectors. Two different strategies wearing
one number, and the error is at every point rather than only at the large
sizes:

    target   raw top-N   screen (cap 5)     error   overlap
        12       82.5%           67.2%    -15.2p     6/12
        16      104.9%           75.9%    -28.9p     6/16
        20      130.5%           89.0%    -41.5p     6/20
        25      159.2%          101.2%    -58.1p     7/25
        30      179.7%          116.0%    -63.7p     8/30

The overlap sits at six to eight names however large the target grows,
because the ranking's head is almost entirely technology: the screen fills
its five-per-sector allowance immediately and then diverges completely.
Asking for more names adds divergence rather than agreement.

**Swept jointly -- the cap and the target together, because the cap decides
which targets are reachable at all:**

    cap      t8     t12     t16     t20     t25     t30     t40     t50     t70    t100
      3   48.9%   61.1%   71.8%   81.5%   94.3%      --      --      --      --      --
      5   52.9%   67.2%   75.9%   89.0%  101.2%  116.0%      --      --      --      --
      8   57.0%   79.9%   94.3%  100.8%  120.2%  137.3%  167.4%  191.0%      --      --
     12   57.0%   82.5%  104.7%  121.4%  129.8%  155.0%  191.6%  226.3%  270.3%      --
   none   57.0%   82.5%  104.9%  130.5%  159.2%  179.7%  240.9%  297.6%  401.3%  490.4%

    reachable   cap 3 -> 26 names   cap 5 -> 38   cap 8 -> 54   cap 12 -> 70

**The uncapped row reproduces the retracted curve to the decimal**, and that
is what identified the error: taking the ranking's first N is precisely what
an uncapped screen does. So the old figures were measuring
`max_per_sector = None` while the account has run 5 throughout. They were
not stale. They never described this account.

**The battery, on four points of the grid:**

    arm                       CAGR   maxDD   lev      H1      H2   2023  2024  2025  2026
    shipped   cap 5 / t30   116.0%    7.2%  0.71    105%    128%   128%   84%  102%  189%
    moderate  cap 8 / t50   191.0%    6.6%  0.89    171%    213%   249%  110%  175%  312%
    loose    cap 12 / t70   270.3%    7.7%  1.06    230%    316%   306%  170%  255%  479%
    extreme  none / t100    490.4%    7.6%  1.31    384%    621%   435%  348%  450% 1131%

    leverage-matched control, against the shipped universe re-run at each
    arm's own mean leverage -- the test that retired `rebalance_threshold`:

    moderate  cap 8 / t50   control 142.3%   arm 191.0%    +48.7pp
    loose    cap 12 / t70   control 164.4%   arm 270.3%   +106.0pp
    extreme  none / t100    control 190.2%   arm 490.4%   +300.3pp

    block bootstrap, 4,000 paths at 20 bars, against the shipped arm's
    MEDIAN path: 99.9%, 100%, 100% of paths ahead.

**`max_per_sector = 8` and `universe.max_target = 50` are adopted.** Every
arm is positive in both halves and in 4 of 4 calendar years; cap 8 / t50 has
the lowest drawdown of any arm at 6.6%; and the differential survives the
leverage control, which is what says the universe is doing the work rather
than the dial.

**The concentration objection was mine and it was wrong.** Raising the cap
widens the book rather than tilting it, because the target rises alongside:

    shipped   cap 5 / t30    30 names, 7 sectors, largest technology 17%
    moderate  cap 8 / t50    50 names, 8 sectors, largest technology 16%
    loose    cap 12 / t70    70 names, 9 sectors, largest technology 17%
    extreme  none / t100    100 names, 9 sectors, largest technology 33%

Only the uncapped corner concentrates -- and there the screen selects all
100 candidates, so it stops being a selection at all and the ranking does
nothing. That is why cap 12 / t70 and none / t100 are not taken despite
measuring better.

**What is NOT established is the drawdown, and it is the one figure here
that should not be believed.** The bootstrap reports P(drawdown > 25%) at
**0.0% across 4,000 paths** with a worst path of 16.3%. Part of that is
real: this file records gaps as 83% of tail losses, and the book now
flattens before the bell, so the channel is gone -- the earlier bootstrap of
the carry-overnight book gave p50 45.4% and p90 59.3%, and collapsing to
6.6% is mechanically what removing overnight exposure does. But a resampling
can only redraw risk its sample contains, and a correlated shock happens
about once in 3.65 years. **Treat 6-9% as what the model can see, not as a
risk estimate.**

**Three structural fixes, so this class of error cannot recur.**
`select_within_sector_cap` now holds the selection rule and both the screen
and any harness call it -- research and production cannot disagree about
what the screen selects. `reachable_size` answers what a sector map and cap
can fill, and `tests/test_reachable_universe.py` fails the build when
`max_target` exceeds it. And `effective_sector_cap` resolves the ambiguity
that caused the incident: `universe.max_per_sector = None` does **not** mean
"no cap", it means "leave `ScreenConfig`'s default of 5 in force". The first
version of the reachability guard read the value literally, concluded a
hundred names were selectable, and waved through the very target that broke
the session. It survived its mutation, which is the only reason it was
found.

**Two judgements of mine were wrong today and both are worth keeping.** I
argued the change should wait for the weekend to protect a clean first week
of forward record; the owner's counter was that a book taking zero trades
produces no forward evidence either way, so there was no clean week to
protect. And I argued against relaxing the sector cap on concentration
grounds, which the composition table above refutes.

**Also fixed, from the owner reading the Instruments page.** It showed
"Instruments held 25 / Chosen by the curve (largest)" beside a caption
saying "peak 70 at 215.7%; 2 size(s) within 8pp: 70, 100". Both halves were
individually correct and the page was false: the metric came from
`resolve_target`, which applies the ceilings, and the caption from
`operating_size` with none. `explain_target` now computes the decision once
and returns the reasoning with the answer, and a test fails the build if the
page recomputes. Writing its mutations found that `max_target` was applied
only on the viability ceiling's success path, so an outage that emptied the
margin store would have bypassed the cap entirely -- correct by coincidence,
since the fallback is smaller than the cap in every shipped configuration.

### Where things stand, 2026-09-08 evening

Supersedes the 2026-09-04 evening block, which was correct when written and
describes a configuration the account ran for one session.

    engine      corrected. No rule decides on a bar's close and fills at its
                open; tests/test_no_intrabar_lookahead.py guards it.
    gate        entry_confidence 0.75
    universe    50 names, chosen BY THE CURVE rather than by a hand-set stop
                for the first time. max_per_sector 8, max_target 50, and
                cap 8 fills 54 so the target is reachable.
    dealing     DAY TRADING. Opens from 30 minutes after the open, stops
                opening 60 minutes before the close, flattens at the bell.
                **"FLATTENS AT THE BELL" WAS NEVER TRUE**, corrected
                2026-09-23: the flatten was derived from the same constant
                as the no-open window, so it fired SIXTY MINUTES before the
                bell and the book sat flat for the last hour of every
                session from 2026-09-06 onwards. Split into two constants
                on 2026-09-23 -- opening stops at 18:30, the flatten runs
                at 19:30, against a calendar close of 20:00 UTC.
    book        4,780.79 GBP. First trade of the new configuration opened
                15:22 UTC, BKNG, after the last look refused it twice.
    forward     restarts today, again -- the configuration changed twice
                during the session, so the record starts from the close.

**Every performance figure in this file above the 2026-09-08 entry is
measured on a universe the screen cannot select.** That includes the size
curves, and it includes anything that quoted them. The `cap 8` row of the
joint grid is the only measurement this project holds that was taken on
books the screen actually produces, and it has had the battery. Nothing
else has.

**What to watch, in the order it should appear.**

1. *Whether the count of open positions rises.* The whole case for 50 names
   is fewer missed signals -- 65% of bars idle at 25, 43% at 100. If the
   book still sits flat most of the session, the mechanism is not what the
   measurement says it is.
2. *The last look's refusal rate.* Five refusals to one open on the 15:22
   pass. Modelled at 18.7% and measured at 20.7% in the account's first
   week; a sustained rate far above that is the gate misfiring rather than
   protecting.
3. *The win/loss ratio.* Losses ran 2.3x wins under the flawed engine, which
   was the look-ahead's signature. It should invert before any return figure
   means anything.
4. *Returns.* Months. About 47 weeks before a forward result is
   distinguishable from noise, which has not changed.

**Left deliberately undone, in priority order.**

* `position_capacity` caps ELIGIBILITY by how many SIMULTANEOUS positions
  the balance can fund. Those differ by a factor of thirty -- at target 100
  the book holds a median of three. The premise is wrong, not just the
  inputs.
* `risk.capacity.NOISE_FLOOR_PP` is 8.0 while the research floor is 9.3pp.
  Two owners for one threshold.
* The deployment runs **Python 3.11.0rc1**, a release candidate, against a
  suite that passes on 3.14 -- and prod is ahead of dev on pandas, pyarrow,
  streamlit and yfinance. `deployment/RUNBOOK-python-3.14.md` has the plan;
  it is a Saturday job.
* Every remaining parameter is still fitted to the flawed engine: exposure,
  the hysteresis band, the earnings blackout, the breakout lookback,
  conviction sizing, the decayed trim. The gate, the universe and the sector
  cap are the only three re-derived.

### What changed on 2026-09-07

**The owner's question: a book with free cash should not open lower-quality
trades just because it can.** It does not, and checking why turned up
something else.

`_target_units` sizes each position independently -- `signal size x
exposure_per_unit_size x equity / price` -- and nothing normalises across the
book. No slot count divides the equity, nothing scales up to deploy idle
cash, and free cash is never a trigger to open anything. If three names clear
the 0.75 gate the book holds three and the rest stays cash; a fourth eligible
name does not shrink the first three. So the universe target says how many
names may be *considered*, not how many must be held and not how the money is
split. That is also why the size curve rises with universe size: more
eligible names means more independent opportunities found, not the same
capital spread thinner.

**The mirror case was wrong, in two ways, and both were divergences from the
dealing path.** At the ceiling `_apply_leverage_cap` scaled the WHOLE book
proportionally, holdings included, so a trade that just scraped the entry bar
was never refused -- it opened and every existing position was trimmed pro
rata to fund it, conviction-blind, paying spread to shrink the good ones.

    order    bridge.plan_orders defers surplus opens (line 434) and THEN
             applies the gross ceiling (462), so survivors are sized against
             the room the refusals freed. The engine capped and then deferred.
    scope    the bridge shrinks only `open` and `resize` intents, so a held
             position at `none` passes through untouched. The engine scaled
             everything.

**Each comment cited the other as its authority and the order between them
was inverted.** `test_engine_models_dealing.py` could not catch it because
the parameter exists on both sides; only the sequence differed. The engine
moved to match the account, and the bridge's false claim about it is struck.

**The cap fires, and selecting instead of scaling is worth nothing
measurable.** The first detector said the cap never binds -- 0.0% of bars at
the ceiling -- which was the detector being too tight rather than a null.
Counted at the call:

    target   bars   gross cap fires   concentration fires   worst single cut
        25  6,404      44   0.7%          834   13.0%              56.6%
        50  6,404     131   2.0%        1,287   20.1%              69.8%
        70  6,404     194   3.0%        1,534   24.0%              73.0%
       100  6,404     319   5.0%        1,780   27.8%              75.9%

So the dilution is real and severe when it happens -- one bar in a hundred at
25 names, cutting up to 57% of the book -- and rare enough that the aggregate
is noise. Across eleven universe sizes `leverage_cap_selects` moves the
result by -5.3pp to +1.9pp with the sign flipping, every value inside the
9.3pp floor. **No evidence either way.**

`ExecutionConfig.leverage_cap_selects` therefore exists, is applied by the
engine, is tested with six mutations checked, and **defaults to False** --
the behaviour every recorded figure was measured on. It is the right rule and
it is not worth turning on for return. The concentration cap is what actually
binds here, 13% to 28% of bars against the gross cap's 0.7% to 5%.

**The find is the size curve, and it was describing the wrong book.** Its
value at 25 names is 103.8, which is exactly what the same harness reports
for the CARRY-OVERNIGHT arm. The account has flattened at the bell since
2026-09-06, so the table that chooses the universe size was fitted to the
book the account stopped running two days earlier.

> **RETRACTED IN FULL, 2026-09-08.** Both columns below. The diagnosis in
> this entry was right about the carry-overnight book and missed the larger
> fault: BOTH tables were swept over the raw ranking's first N, which is
> what an UNCAPPED screen selects, while the account runs
> `max_per_sector = 5`. The re-measured column reproduces the uncapped row
> of the joint cap/target grid to the decimal. On the shipped cap the
> harness's top thirty and the screen's real thirty share EIGHT names, so
> neither column ever described this account -- at 25 the true figure is
> 101.2%, not 159.2%. See the 2026-09-08 entry. Nothing below this line may
> be quoted.

    target  shipped  re-measured   maxDD  Calmar   lev   cost    worst year
         8     40.5        57.0     7.6%    7.46  0.54  20.8%       +38%
        10     48.4        69.8     7.6%    9.12  0.58  22.4%       +46%
        12     54.5        82.5     7.6%   10.79  0.62  22.8%       +62%
        16     70.8       104.9     7.6%   13.72  0.68  24.2%       +77%
        20     93.1       130.5     7.6%   17.15  0.74  24.2%       +92%
        25    103.8       159.2     7.3%   21.82  0.78  24.2%      +114%
        30    110.7       179.7     7.4%   24.41  0.84  25.8%      +128%
        40    139.4       240.9     6.6%   36.31  0.92  26.9%      +159%
        50    161.7       297.6     6.6%   45.31  1.00  29.4%      +207%
        70    215.7       401.3     6.6%   60.63  1.14  32.0%      +282%
       100    209.7       490.4     7.6%   64.66  1.31  34.7%      +348%

**The shape changed, and that is the consequence.** The old curve peaked at
70 and turned over at 100. This one is monotone across the whole range with
no peak, so "largest within the noise floor" now selects **100 -- the entire
candidate pool** -- where before it selected 70. Drawdown does not pay for
it: 6.6% to 7.6% with no trend. Every size is positive in every year. What
rises is the cost share, 20.8% of gross to 34.7%, and mean leverage, 0.54x to
1.31x.

**Nothing in the return curve argues for a stop any more.** `max_target` is
the only thing that does, which makes it load-bearing where it used to be a
tidy-up. Shipping is unchanged: at a ceiling of 25 both the old and new
curves select 25, so the account holds what it held.

**The viability ceiling still does not bind, and that is what keeps the
constant alive.** It is designed to answer exactly this from the balance and
the broker's minimum deal sizes, and `position_capacity` is optimistic in two
ways that compound -- it sizes against `max_leverage` 3.5x where the book
runs about 1.3x even at a hundred names, and takes the ninetieth-percentile
minimum ticket rather than one it might actually be handed. On the recorded
balance it computes **83 slots**, above every curve entry but 100. So
removing `max_target` today would not hand the decision to the balance; it
would hand it to the curve.

**At 100 names the account could not hold the book at all.** A slot is worth
about 62 against a dearest recorded minimum ticket of 137, so the dear names
could not be opened, let alone sized by conviction. The curve and the account
now disagree by a factor of four to six, and every figure above 25 in
`size_curve` describes a book this balance cannot fund. That is the fifth
time the engine has modelled something the account does not do, and the first
time it has been the *sizing* rather than a gate.

**Two thresholds that should be one.** `risk.capacity.NOISE_FLOOR_PP` is 8.0
and `operating_size` reads it, while the research floor re-derived for the
corrected book is 9.3pp. Both are in use, they disagree, and "one owner per
threshold" says they must not. It changes nothing at a ceiling of 25 -- only
25 is within either floor -- so it is recorded rather than changed blind.

**The engine was blind to the account balance, and now is not.** The owner's
requirement: whether it is 1,000 or 100,000 or 1,000,000, the app should
decide the best approach rather than be told a number. That could not be
answered, because every cost the engine charges is a fraction of notional and
nothing else responded to scale. Measured, with the increments switched off:

    balance        t8      t12      t16      t25      t40      t70     t100
      1,000     57.0%    82.5%   104.9%   159.2%   240.9%   401.3%   490.4%
    100,000     57.0%    82.5%   104.9%   159.2%   240.9%   401.3%   490.4%
  1,000,000     57.0%    82.5%   104.9%   159.2%   240.9%   401.3%   490.4%

Identical to the decimal. A model that cannot tell a thousand pounds from a
million cannot be asked which of them should hold more names.

`ExecutionConfig.min_deal_sizes` closes the bottom end -- the 63 increments
recorded on the account, in units, running 0.001 to 1.0, applied last in the
sizing chain where `bridge._round_down` sits. Down, never up; an open under
one increment is refused; a held position is never closed by the rounding;
a deliberate close survives; an unrecorded increment leaves the name
unconstrained rather than refusing it. Six mutations checked.

**THE TOP END IS STILL BLIND AND CANNOT BE FIXED FROM THIS LAKE.**
`slippage_fraction` is a scalar, so a million-pound order pays the same basis
points as a thousand-pound one. Market impact needs average daily volume, and
Capital's volume field is a tick count about 414x off the real figure. So
100,000 and 1,000,000 read identically above, and that is a statement about
the model rather than about the strategy. Anything about capacity at size is
**not measured** and must not be inferred from these figures.

**RETRACTED THE SAME DAY, and the retraction is the useful part.** Earlier in
this entry: "at 100 names on the recorded balance a slot is worth about 62
against a dearest minimum ticket of 137, so the dear names could not be
opened at all". That divides exposure by the TARGET -- and the target is how
many names the screen may CHOOSE FROM, not how many are held.

    target   flat    p25   med   p75   p90   p99   max   held/eligible
         8  81.5%      1     1     2     2     5     6            12%
        12  76.7%      1     1     2     3     6     9             8%
        16  72.1%      1     1     2     4     7    11             6%
        25  65.2%      1     1     3     5     8    14             4%
        40  56.6%      1     2     3     6    11    19             5%
        70  46.8%      1     2     5     7    15    26             3%
       100  42.6%      2     3     5     9    17    36             3%

**At target 100 the book holds a median of THREE positions and is flat on
42.6% of bars.** The two quantities differ by a factor of thirty, so the slot
arithmetic answered a question nobody asked -- and `position_capacity` has
the same flaw in its premise, capping eligibility by how many simultaneous
positions the balance can fund.

**That table also answers the owner's objection directly.** "Having 100 x
low-value trades open isn't ideal" -- it does not do that. The count already
varies with conditions rather than filling to capacity: p25 of one or two
positions against a p99 of five to seventeen, because the 0.75 gate decides
how many qualify on the bar and nothing normalises across the book. Widening
the universe buys *fewer idle bars* (flat 81.5% down to 42.6%) and genuine
diversification when it matters (the largest position is 100% of gross at the
median below 40 names, and 50% at 100) rather than more simultaneous trades.

**Measured properly, the constraint does not bind at any balance tested.**
The whole-run comparison is misleading here -- a 5,000 book at these rates is
a 500,000 book within two years, so the minimum deal size binds at the start
and then stops mattering. The first six months, at target 100:

    balance   increments   return    ending   active bars   held med   per posn
      1,000     modelled   120.3%     2,203           540          3        447
      1,000      ignored   120.2%     2,202           540          3        455
      5,000     modelled   119.9%    10,997           540          3      2,269
      5,000      ignored   120.2%    11,010           540          3      2,273

Same active bars, same median holding, 0.1pp of return. **Nothing is refused
for being too small, down to a 1,000 balance.**

So `universe.max_target` is not holding back a book the account cannot fund.
It is holding back one nobody has decided to run yet, which is a different
and more honest reason to keep it. The decision is now the owner's on
strategy grounds rather than blocked on arithmetic.

**What remains genuinely unknown before removing it.** The 490.4% at 100
names is one path on one dataset with no battery -- no leverage-matched
control, no block bootstrap, no per-quarter cut -- and the cost share rises
from 20.8% of gross to 34.7% across the range, which is the direction that
has killed every other idea in this file. A monotone curve with no peak is
also exactly what a measurement looks like when the thing that should stop it
is unmodelled, and one such thing is known to be unmodelled here: capacity at
size.

**Left where it is, deliberately.** `leverage_cap_selects` stays False and
`min_deal_sizes` is not wired into `_execution_config` -- both are modelling
switches, and a shipped figure must not move because a new field appeared.
`max_target` stays 25, now on strategy grounds rather than arithmetic: the
balance can fund the wide book, and whether it should run one is a decision
about risk appetite that has not been taken and is not taken here.

### What changed on 2026-09-03

**A stale figure was justifying a live parameter, and correcting it reversed
the claim.** `config.py`, `execution/engine.py` and `config/config.toml` all
said confidence scores **+0.248** rank correlation against realised trip P&L
where "a purpose-built sixteen-feature model managed +0.129" — quoted to
explain why sizing follows the score the strategy already produces rather
than a model fitted to outcomes.

Both numbers were read on the **fill bar**, which is the basis retracted on
2026-08-30. `execution_lag` is 1, so the engine gates on the previous bar's
value, and the gap is not small:

    confidence against trip P&L    decision bar (correct)   +0.023
                                   fill bar (retracted)     +0.160

Sevenfold. The figure had survived the 2026-08-30 retraction because that
retraction was written about *buckets and thresholds* and these two
correlations lived in a docstring nobody re-read — which is precisely the
failure the retraction rule exists to prevent, appearing again in the same
file that states it.

**Rebuilt properly, the model beats confidence rather than halving it.**
Sixteen features on the decision bar, directional ones signed by the side
the engine actually took, walk-forward with the model refitted each quarter
on everything before it and every prediction made from information the
daemon would genuinely have had. Two quarters skipped and said to be
skipped, for a training set under 400 trips; 3,419 trips scored.

    walk-forward, no lookahead      vs P&L   vs return   vs win
    16-feature model               +0.0777     +0.0698   +0.0767
    confidence alone               +0.0202     +0.0145   +0.0415

So the claim was not mis-scaled, it was **backwards**: the model is roughly
four times better against P&L, not half as good.

**It changes nothing, and the reasons are the interesting part.**

*Nothing to filter.* No band of the model's estimate loses money out of
sample. The bottom fifth earns **+1.6M at a 42.7% win rate**:

    band       n   mean p    total P&L   mean P&L   win rate
       1     684    0.415   +1,613,641     +2,359      42.7%
       2     684    0.468   +7,116,477    +10,404      46.3%
       3     683    0.501   +6,833,517    +10,005      49.8%
       4     684    0.538   +6,669,275     +9,750      52.0%
       5     684    0.599   +6,387,677     +9,339      53.4%

This is the same wall every selection idea in this project has hit, reached
by a new route: a better *ranking* is only worth having if some subset is
unprofitable, and none is. It is why raising the entry gate costs money.

*And its skill points the wrong way.* Win rate climbs monotonically 42.7% to
53.4% while **mean P&L falls** from +10,404 to +9,339 across bands two to
five. The model was trained to predict whether a trip wins, and in this book
win rate runs against money above the bottom band — 20% of trips produce all
the profit, so a model that is right more often trades the fat tail away.
That is now the stated reason sizing follows confidence rather than a fitted
classifier, replacing an assumption with a measurement.

**A two-half screen said the opposite, and was wrong for an instructive
reason.** Splitting the trips in half and testing each on a model trained
on the other showed a bottom band **losing −155,385**, which read as the
first losing entry subset this project has found. Half of that construction
is lookahead — H1 trips scored by a model trained on H2 is training on the
future — and the losing band did not survive the walk-forward. Recorded
because the two-half split is the obvious thing to reach for and it
manufactured exactly the finding being looked for.

**The most useful thing to come out of it is independent confirmation of a
lead already recorded.** `hours into session` is the strongest feature in
the model and the most stable — the largest mean coefficient across the walk
and the same sign in **100%** of quarterly refits, alongside `from 12-bar
high` and `signal size`. That is the "skip the first N bars" morning filter
of 2026-09-01, found by a completely different method: there it was a sweep
returning +81.4pp at skip-4 with −8.5pp of drawdown, here it is what a
classifier leans on hardest when asked which entries work.

Two independent routes to one effect is materially better evidence than the
sweep alone, and it does not clear the filter for adoption. The sweep's
objections stand: the return response is not monotone, the skip-2 dip is
unexplained, and a time-of-day rule is exactly what fits to one 3.65-year
period. What has changed is that it is now the **best-supported untested
idea in the project**, and it needs the battery the sizing change got —
leverage control, block bootstrap, per-year and per-quarter cuts, universe
robustness — expressed as `ExecutionConfig` settings and applied by the
engine.

`confidence` itself is a mid-ranking feature in that model, sign-stable in
85% of refits. It predicts, modestly, on the correct bar. It is simply not
the best thing available, which is what the retracted figure claimed.

**The morning filter is closed, and the thing that closed it was a live gate
nothing had written down.** The owner's question did it: if entries pile up
at the boundary bar rather than disappearing, surely some of them should have
been abandoned because conditions changed — a last check before dealing.

That check already existed. `advisor/livecheck.py`, added 2026-08-27 and
wired in as `bridge.plan_orders(recheck=True)`, recomputes the signal against
the broker's live quote standing in as the bar in progress and refuses the
open if the direction no longer matches or confidence no longer clears
`entry_confidence`. It is fail-closed: an instrument absent from the readings
is refused as *not re-checked*, so a broken check opens nothing rather than
approving silently.

**The engine modelled none of it, and this file had no record it existed.**
Third time now — `open_delay_minutes` on 2026-09-01, and the shadow book
before that.

**It bites, and nothing surfaces that it does.** Read off the account's own
order records over its first week, collapsed from 15-minute passes to
instrument-days, because raw rows triple-count a name refused twice before
it opens:

    instrument-days that opened                        23
    instrument-days the last look refused               7
      of those, opened later the same day               1
      blocked outright                                  6   = 20.7%

    reasons: no longer clears the bar 7, no longer a signal 3

No email, no dashboard row, no log line — which is why it looked like nothing
was being rejected. 29 instrument-days fixes nothing about the rate; it
establishes that the gate fires.

**Modelled in the engine, it is worth +140.6pp — and it absorbs the morning
filter entirely.** `ExecutionConfig.entry_recheck` refuses an entry whose
direction no longer matches the decision or whose confidence no longer clears
the bar on the bar being dealt on. Unshifted, entries only, for the same
reason as the opening delay.

                              CAGR    maxDD   trades   Calmar
    recheck off, delay 30   327.1%    45.4%    3,957     7.21
    recheck on,  delay 30   467.7%    44.4%    3,219    10.53

The gate removes **18.7%** of entries in the model against **20.7%** measured
live — and the model *should* refuse slightly less, because live builds a
provisional bar carrying the quote as open, high, low and close while the
engine compares against a completed bar with a real range. A flat provisional
bar dilutes momentum. The two agreeing to two points from opposite directions
of an argument made before the numbers were seen is the strongest
corroboration available here.

    delay   recheck off   recheck on   gain, off   gain, on   absorbed
      120        365.8%       471.2%     +38.7pp     +3.5pp        91%
      240        409.1%       461.3%     +82.1pp     -6.3pp       108%
      300        427.1%       479.8%    +100.0pp    +12.1pp        88%

**88% to 108% absorbed, and every residual is inside the 8pp noise floor.**
So the morning filter was measuring the last look through a keyhole. Refusing
the first N bars only takes signals that persisted through the session; the
last look only takes signals that still stand at the moment of dealing.
**They are one effect**, and the clock is the crude version of it.

`open_delay_minutes` stays at 30 and the morning filter is **not adopted**.
It also explains the thing that could not be explained on 2026-09-03: why
entering a trend five hours later performed better. It was never the later
price. It was the confirmation.

**What was built, and what was deliberately not.** `entry_recheck` exists on
`ExecutionConfig`, defaults to **False**, is applied by the engine, and is
tested with four cases mutation-checked four ways — dropping the direction
test, dropping the confidence test, comparing the fresh signal against
itself, and making the mask inert all fail the suite.

It is **not** wired into `_execution_config`, and that was a reversal made
after wiring it. `_engine_rows` reads the persisted run, so the daemon's live
intents come from the same `_backtest_config` a research run uses. Setting
`entry_recheck` there would apply the engine's filter to live intents and
then the bridge's own live-quote check on top — two sequential filters where
production has one, making the account materially more selective than it is
today. Worse, in the live run the engine's version would compare the last two
*completed* bars, which corresponds to nothing the bridge does.

So the field models the combined live system correctly **in a backtest** and
would misdescribe it in the daemon. Turning it on in production is a separate,
deliberate decision about what the account does, not a modelling correction,
and it is not taken here.

**Consequences for every figure in this file.** Anything measured with
`entry_recheck` off — which is everything above this entry, including the
327.1% baseline — describes a book taking about a fifth more entries than the
account takes, and by the gate's own measurement those are the losing ones.
The honest research baseline for the system as it actually deals is
**467.7% at −44.4%**. The shipped configuration is unchanged and the account's
behaviour is unchanged; what changed is knowing which number describes it.

**The gate is now visible, and finding out why it was not is the useful
part.** The dealing mail was never missing the refusals — it has always
carried a "Not opened" line grouped by reason. It was suppressed: the mail
returns early when a pass places nothing, so a pass where the last look
refused everything sent no mail at all. A gate blocking a fifth of candidate
opens was invisible because of a branch written to keep quiet passes quiet.

`persist.orders` now owns the reading. `LAST_LOOK_REASONS` is the single
definition of which of the bridge's refusals belong to the gate rather than
to a cap — `not re-checked` included, because that is the gate failing to
form an opinion rather than declining a trade, and a run where it dominates
is a broken check that must be distinguishable on sight.
`refusal_summary` collapses passes to instrument-days and reproduces the
manual query on the live record exactly (29 considered, 6 blocked, 1 opened
later). `last_look_refusals_today` reports a name the first time it is
refused on a given day and not again, read from the store rather than from
state, so the mail cannot repeat every fifteen minutes.

The Broker page carries a **Refused before opening** panel, and the mail now
sends when the gate blocked something new even if nothing was placed. Four
mutations checked: counting rows instead of instrument-days, reporting no
record as a quiet gate, reporting every pass instead of once a day, and
counting a cap's refusal as the gate's.

**Superseded on the same page:** the spread tile read "Assumed by the model
10.0 bp". It charges **5.0bp** round trip, retracted in this file on
2026-08-28 and still standing on the page a person reads before dealing.

**The rule that would have caught all three is now enforced, and it found a
fourth immediately.** "Measure through the engine" caught none of these,
because in every case the measuring was fine and the *modelling* was
incomplete. Some of these rules cannot live in the engine at all — the last
look needs a live broker quote, which does not exist at backtest decision
time — so the engine's job is to model them, and nothing obliged it to.

`tests/test_engine_models_dealing.py` now fails the build when a parameter of
`bridge.plan_orders` has no `ExecutionConfig` counterpart. The check is total
rather than selective: **every** parameter must be classified, either mapped
to the engine field that models it or declared not-a-gate with a stated
reason, so a new parameter of any kind fails until somebody has answered "does
the engine model this?" — the question nobody asked three times. The mapping
is resolved against a real `ExecutionConfig`, so a renamed or deleted field
fails here rather than silently un-modelling a rule the account still applies.

Running it found `max_opens_per_pass = 3` unmodelled. `bridge.plan_orders`
opens at most three positions per pass and defers the rest by conviction; it
fired 11 times in the account's first week. `concentration` was flagged by a
first pass and is a false alarm — the engine models it under a different
name.

**And it does not matter, which is the useful half of the result.**

    arm                        CAGR    maxDD   trades   vs no budget
    budget off               467.7%    44.4%    3,219
    3 per bar                479.1%    44.3%    3,199        +11.5pp
    6 per bar                465.6%    44.4%    3,218         -2.1pp
    12 per bar               467.7%    44.4%    3,219         +0.0pp

The reading that matters is the last one. Production runs a dealing pass every
**fifteen minutes** and the engine bar is an **hour**, so a budget of 3 per
pass permits up to 12 opens per bar — and at 12 the gate is *exactly* inert,
identical to no budget on every figure and on all 3,219 trades. Modelling it
at 3 per bar is roughly four times tighter than the account and its +11.5pp
rests on 20 trades out of 3,219, inside the 8pp floor and measuring a
constraint nobody runs.

So the gap was real and the consequence is nil. Recorded at length anyway,
because the cheap version of this entry — "found another unmodelled gate,
worth +11.5pp" — is exactly the shape of the wrong numbers this file keeps
having to retract, and the difference is entirely in noticing that a pass and
a bar are not the same unit.

`ExecutionConfig.max_opens_per_pass` defaults to `None` and is not wired into
`_execution_config`, for the same reason `entry_recheck` is not: the daemon's
live intents come from that config, and applying the budget there would
throttle opens the bridge is already throttling.

**Margin is now read, recorded and bounded — and it was none of those.**
The owner asked whether Capital's variable margin is covered. It was not, in
three separate ways:

* `marginFactor` is fetched per instrument on every dealing pass and was
  **discarded** — written into a snapshot row and never used.
* The dealing path sizes from `balance`, while `available` (what is left
  after committed margin) sat unread beside it on the same object.
* `max_margin_usage_pct = 0.50` exists but belongs to `livehelper`, the
  *manual* helper. Nothing enforced it on the automated path. Utilisation was
  **66.6%** on 2026-09-01 and **44.2%** on 2026-09-03, so the account had
  been past that limit with nothing to notice.

Capital varies its factors — tiered by position size, raised in volatile
conditions and around events — so a factor can rise **under a position that
is already open**, increasing required margin without the book changing at
all. Nothing in the app could see that happen.

**The series had to start before the question could be asked.** The API
serves a current value with no history, so a change that happened yesterday
is gone; `persist/margin.py` records factors when they move plus a daily
heartbeat, and account utilisation every pass. The heartbeat is the point —
without it a gap means "unchanged" or "unobserved" and only one is evidence.
`factor_changes` is the direct answer to whether the broker moves it, and
`usage_summary` reports the sample alongside, because an empty list after a
short run is not an answer. A factor that moves also logs a warning: it is
the mechanism that can force a close.

**The guard fails closed.** `plan_orders` gains `available` and
`max_margin_usage`; an open whose margin would breach the ceiling is refused,
and so is one where headroom is unreadable or the broker quotes no factor. A
margin guard that disables itself when a field is missing reads as protection
while providing none — which is this project's own inert-gate failure wearing
a different hat. Closes are never refused: a book short of margin is exactly
the one that most needs to reduce.

**The engine has a margin model at last, and it is deliberately crude.**
`margin_factors` (per instrument, because the case a constant cannot express
is a factor rising on semiconductors and not on staples), `default_margin_
factor = 0.20` (the FCA retail requirement, a real number rather than a
guess), and `max_margin_usage`. A missing factor falls back rather than to
zero: zero means "requires no margin", which sizes without limit — absence
treated as permission.

It bounds what the book may **commit** and does not simulate a **close-out**,
so it answers "would the account have had room" and still not "would it have
been liquidated". That needs the broker's close-out level and a path
simulation. Every drawdown figure in this file therefore remains an upper
bound on what a funded account would survive.

**`max_margin_usage` is unset**, and turning it on changes what the account
does — at 0.50 it would have refused opens on 2026-09-01. Deliberately not
inherited from `RiskLimits.max_margin_usage_pct`, because that number belongs
to the manual helper and one number answering two questions is how this
project has been caught before.

The new enforcement check earned itself immediately: it failed on `available`
and `max_margin_usage` the moment they were added, before either was wired.

**A units bug, found by reading the account rather than the code.** Capital
returns `marginFactor` as a **percentage** — every one of the eight
instruments reads **20.0**, being 20% and 5x — and `CapitalMarket` documented
that from the start. Both consumers written on 2026-09-03 treated it as a
fraction, so the ceiling would have multiplied a notional by 20.0 instead of
0.20, demanded twenty times the position in margin, and **refused every open**
on an account showing 44% utilisation.

The tests passed, because they were written with the same wrong unit. That is
the third form of this project's oldest failure: a correctly-implemented
wrong measurement, checked against a fixture that agrees with it. It surfaced
only because the account was queried directly to see whether every instrument
quotes a factor at all — the check was about *coverage* and the units fell
out of it.

Converted once, at the boundary: `CapitalMarket.margin_fraction`. No consumer
holds the percentage, the fake in the tests carries the broker's own unit,
and a test asserts the conversion against the real client type so the fake
cannot drift back into agreeing with a bug. `None` stays `None` — an unquoted
requirement is unknown, and the gate refuses rather than assuming.

It cost nothing because the ceiling is unset. Had it been set to the 0.80
that was written into `config.toml` as an illustration, the account would
have stopped opening positions entirely and the cause would have looked like
a margin problem rather than an arithmetic one.

**Resizing is implemented, disabled, and was broken.** Asked whether open
positions can be resized, and whether it would help under a margin squeeze.

The `resize` action exists end to end -- the bridge produces the intent, the
dealing pass places it -- and `rebalance_threshold = 3.0` disables it, so no
resize intent has ever reached the account. Which is fortunate, because the
side came from `target_units` where the size came from the delta. Trimming a
long from 100 units to 60 has a positive target, so it sent **BUY 40** and
took the position to **140**: doubling down in the exact circumstance
somebody had asked it to cut. Armed behind a config flag, and the first
person to lower that threshold would have found it. Fixed to take the side
from the delta, which also handles shorts -- held −100 reducing to −60 is a
delta of +40, and buying back is how a short shrinks.

**Capital has no partial close, and the account is in netting mode.**
`close_position` sends `DELETE /positions/{dealId}` with no size, so it shuts
the position in full; a reduction has to go as an opposing order on the same
epic. The owner confirmed the setting on 2026-09-03: **Normal**, where
"trades in different direction will close existing trade first", as opposed
to Hedging where both would stay open and both would pay overnight funding.

That is the answer that unblocks resizing for margin defence -- an opposing
order genuinely reduces and genuinely releases the margin, rather than
opening a second position and doubling it. It is a fact about the account
that nothing in the repository can tell you, which is why it is written here.

**Verified with a real order on 2026-09-04**, because a setting in a UI and a
behaviour at the venue are different claims. BKNG was held SELL 21.123; an
`Intent` was built exactly as the bridge builds one, the side taken by the
dealing pass's own expression, and `BUY 1.123` was placed at 192.94:

    account before   SELL 21.123        record   SELL 21.123
    account after    SELL 20.000        record   SELL 20.000
    BKNG positions on the account: 1    -- netted, not hedged
    margin released  35.40 against 43.34 predicted (prices moved)

A short being *reduced* is the case the old code got wrong -- target −20 is
negative, so it would have sent SELL and taken the short to −22.246. It sent
BUY. And the record now says SELL 20.0 where before yesterday's fix it would
have said BUY 1.123: wrong size, inverted side, and invisible to `reconcile`,
which compares epics rather than sizes.

**One imperfection, recorded rather than fixed.** After a resize the record's
`deal_id` is the *order's* id, not the surviving position's. Harmless today
because the bridge takes `deal_id` from the broker's own positions when it
builds a close, never from the record -- and a bug the day anything closes
from the record instead.

**And it exposed two more latent bugs in the same disabled path.** Trimming a
long from 100 units to 60 sends SELL 40, and `record_result` stored the
ORDER: `units` from `result.size` and `direction` from `result.direction`. So
the record would have said the position was **40 units SHORT** where the
account held **60 LONG** -- wrong in size and inverted in side.

`reconcile` could not have caught it. It compares which epics are held
against which are recorded, not how much of each, so the divergence would
have been silent while every downstream reader believed it. The result row
now carries `position_units` and `position_direction` -- what the account
holds after the order, computed from the filled size so a partial fill
records what happened rather than what was asked for -- and `open_orders`
prefers them, falling back for rows written before today, where the order and
the position agreed anyway.

**For drift rebalancing it stays rejected**, on the measurement already
recorded: 0.5 returns 178.9% against 254.9%, and 1.0's apparent +11.5pp is
about half exposure with the remainder failing the split (+19.1pp then
+2.6pp). Turnover is what got dearer when spread was measured properly.

**For margin deleveraging the question is genuinely open, and the reason is
uncomfortable.** Every test this project holds against reducing into stress
-- the four automatic pauses, the stops, the weekend flattening, the overnight
exits, the proportional trim -- was run in a backtest with **no margin model
and no close-out**. They measured return in a world where the harm
deleveraging prevents cannot happen. "It costs money to reduce" is true and
does not answer "would the account have survived".

The trim tests are also the wrong shape for this. They paid a premium on
every gap to catch a rare one, and lost by about 2.3x. A margin-triggered
reduction fires only when utilisation actually breaches, is not restored
automatically, and pays spread on the delta rather than on the whole book --
so the "insurance premium exceeds the average payout" argument does not
transfer. It needs its own measurement, and that needs a close-out model the
engine does not have.

**One thing still outstanding.** The last look's docstring measurement — 9.5% refused, refused
trips averaging −0.331% against +0.011% kept, t=+4.63 — dates from
2026-08-27, before the Capital feed switch, the corrected cost model and
conviction sizing. Direction and existence stand; the magnitudes are on a
superseded basis and should not be quoted as current.

### What changed on 2026-09-04

**Overnight profit-taking, the last untested member of its family, and the
owner's conditional version of it survives.** The observation that started it:
a short in AMAT stood at **+141.77** on Thursday's last bar and **+2.43** on
Friday morning, an overnight gap of +18.3 points costing 131 on 7.3 units.
The book went 5,005.75 to 4,809.60 the same night.

The counter-fact is in the same position's own history. The two preceding
nights gapped *favourably* -- -3.06 (+22.37) and -7.70 (+56.25), the largest
single move in its life. Over three nights the overnight exposure netted
-52.4, and Thursday's +56 looked exactly like Friday's -131 the evening
before.

**The threshold alone is monotonically harmful**, exactly as the
holding-period table predicts -- trips held 16+ bars earn 18.7M, so
truncating a winner costs:

    bank at   CAGR     vs baseline
      +1%     95.5%      -372.2pp
      +2%    270.1%      -197.6pp
      +3%    386.1%       -81.5pp
      +5%    437.2%       -30.5pp
      +8%    508.2%       +40.5pp

The +8% arm is not evidence: it fires 74 times in 3,219 trades, its H1 is
-8.0pp, and pushing further gives -13.0, +5.6, -4.1 and +13.3 at
10/12/15/20% -- every one negative in H1 and positive in H2, which is a
period rather than a rule, and at +20% only 8 trades separate it from the
baseline.

**Conditioning it on the trend having stalled reverses the result.** The
owner's actual hypothesis was the combination, not the threshold: bank a gain
only once it has stopped paying. `overnight_profit_stall_bars` requires no
gain over the last N completed bars in the direction held.

    arm                 vs base   trades   H1 diff   H2 diff   maxDD
    +2% / 2 flat        +34.2pp     +275   +26.2pp   +42.2pp   44.1%
    +2% / 3 flat        +56.5pp     +224   +59.4pp   +53.1pp   41.0%
    +3% / 2 flat        +45.0pp     +195   +50.4pp   +39.6pp   43.4%
    +3% / 3 flat        +57.1pp     +153   +19.2pp   +99.1pp   37.5%
    +5% / 2 flat        +54.9pp      +97   +14.5pp   +99.8pp   44.0%
    +5% / 3 flat        +44.6pp      +81   -13.8pp  +111.8pp   41.8%

Positive in both halves for five of the six, drawdown improving rather than
worsening, and mean leverage falling 1.71 to 1.61-1.65 -- the second effect
the owner predicted, since a position banked at the close carries no margin
overnight. `+2% / 3 flat` is the most balanced; `+3% / 3 flat` has the best
drawdown at -6.9pp and Calmar 14.00 against 10.53.

**RETRACTED before it was believed: the first measurement said +165.0pp and
+161.3pp.** That version decided on `close[bar]` while the engine fills at
`open[bar]`, so it used the bar's own outcome to choose an exit at the bar's
start. A rule gated on a price threshold is precisely the kind that benefits
from that, and it was carrying about four-fifths of the effect: +165.0pp
became +34.2pp on the previous completed bar. The corrected rule decides on
`close[bar-1]`, which is what the daemon genuinely has at the last bar of a
session.

**The same flaw exists in the time stop**, which also tests `price_now`
against `entry_price` and fills at the open. It is pre-existing, it is in the
shipped baseline, and it is *not* changed here -- but it means the time
stop's measured contribution is an upper bound, and the parameter this file
calls "the most load-bearing in the book" has never been measured without it.

**Not adopted.** It has passed the split and nothing else. It still needs the
battery conviction sizing and the morning filter got: leverage-matched
control, block bootstrap, per-year and per-quarter cuts, universe robustness.
And one question specific to this rule -- whether it is the **time stop in
disguise**, since a stalled position at 0.29 days is one the time stop would
close shortly anyway, and the two would then be measuring the same exit.


**The battery, run on the owner's push-back.** The response to "it has passed
one test" is to run the others, not to defend the shelf. On `+2% / 3 flat`:

    leverage-matched control   +81.5pp   against exposure 3.5 at the same
                                         mean leverage (1.64 vs 1.61)
    split-half                 +59.4pp / +53.1pp
    block bootstrap            beats the baseline median on 60.7% of paths,
                               worse drawdown on only 26.8%
    per calendar year          +57, +44, +225, **-53**  -- 3 of 4
    universe robustness        +11.0, +56.5, +39.4, +35.9 at targets
                               8/10/12/16 -- 4 of 4
    the time stop in disguise  no

The leverage control is the strongest part and the one that retired
`rebalance_threshold`. Throttling exposure alone *loses*: the baseline at
exposure 3.5 returns 442.6% against 467.7%. The arm returns 524.1% while
carrying less leverage than the baseline, so the +81.5pp differential is the
rule rather than the dial. Conviction sizing's equivalent was +35.8pp.

Drawdown improves rather than being paid: bootstrap p50 41.9% to 37.0%, p90
53.8% to 48.2%, and only 26.8% of paths draw down past the baseline's median
against conviction sizing's 56.3%. This is the first intervention in this
family to improve return, drawdown and leverage at once; every other one lost
on at least one.

**The weakness, stated plainly: 2026 is -53pp**, and it is the most recent
year and the closest to what the account trades now. It is a partial year of
eight months and -53pp against a base of 349% is a 15% relative shortfall
rather than a reversal, but conviction sizing was 3 of 3 and the morning
filter 4 of 4, and this is 3 of 4 with the miss in the worst place. Target 8
is also only +11.0pp, barely past the floor.

`+3% / 3 flat` has the better headline drawdown (37.5%) and is **2 of 4** on
years -- 2023 at -32pp as well as 2026. It is the worse candidate despite
looking better on the single-path figure, which is the distinction between a
realisation and a distribution.

**Not the time stop in disguise**, though the test came out weaker than
intended. `time_stop_days` of 0.29 and 0.50 produce *identical* books,
because the panel is session-restricted: consecutive bars inside a day are an
hour apart and the first bar of the next session is about 0.75 days from the
last of the previous one, so both thresholds fire on exactly the same bar.
The real comparison is therefore two points, not three. At 1.00 the benefit
falls to +17.7pp on a much worse book (186.6%), which is 9.5% in relative
terms against 12.1% at the configured value. A rule doing the time stop's job
would grow more valuable as the time stop slowed; this one does not.

**The confidence version of the owner's idea fails, and the way it fails is
the useful part.** Asked what confidence showed for AMAT into Thursday's
close:

    09-03 13:00   430.50   short   0.885
    09-03 15:00   435.58   short   0.477
    09-03 18:00   435.77   short   0.490
    09-03 19:00   436.01   short   0.490   <- last bar
    09-04 13:00   459.60   flat    0.000   <- after the gap

Confidence at the close was **0.490 against a 0.35 entry gate**, direction
still `short`. An absolute confidence check would not have fired. The signal
died *because of* the gap, not before it -- the same shape as NVDA and AVGO
sitting at the 21st percentile of their own correlation history the day
before they fell 11% together. A shock does not announce itself; it creates
the reading afterwards.

What *was* visible is that confidence halved from 0.885 and then sat flat at
0.477-0.499 for five bars while price sat flat at 435.58-436.01. The warning
was the flatness in both series, not the level in either -- which is the
stall condition and not a confidence threshold. A third variant, **decay from
the peak**, is neither of the two measured and remains untested.

**On AMAT itself the rule fires**: at Thursday's session-end decision bar
(the 18:00 close, 435.77) the short from 455.43 was up 4.32% and had moved
-0.04% over three bars. It would have banked about +141 against the +2.43
the position now shows. It would also have fired on Wednesday, forgoing the
+56.25 favourable gap that followed, and the Friday gap has already largely
reverted -- 459.60 at the open back to about 453.7 -- which is why one
position over three nights argues both ways and the aggregate is what
decides.


**Decay from the peak, confidence delta and flatness: all null, and one of
them points the wrong way.** The owner asked whether a combination of the
three signals anything usable. Screened over **4,211 positions held into a
session close**, with the outcome being the OVERNIGHT LEG ALONE -- that close
to the next session's open, signed by the side held -- rather than trip P&L,
which would contain the gain being measured.

    feature            rho vs the overnight leg
    decay_share                +0.0380      n=3,159
    decay_from_peak            +0.0303
    conf_delta3                +0.0234
    flat3                      +0.0217
    gain                       -0.0114
    conf_decay                 +0.0038
    move3                      -0.0043
    conf                       +0.0067

Nothing above 0.04 on a standard error near 0.016. The mean overnight leg is
-0.0092% and the median -0.0468%, so holding overnight does cost a little,
which was the premise -- but no candidate sorts it.

**Decay from the peak points the OPPOSITE way to the intuition.** Positions
that have given nothing back do *worse* overnight than positions that have
already come off their high:

    decay_share      n     mean gap   share losing
    band 1 (none)  1,264    -0.1061%      52.8%
    band 2           631    +0.0006%      51.7%
    band 3           632    +0.1113%      46.8%
    band 4           632    +0.0508%      49.2%

A position still at its peak is the extended, crowded one, and it is the one
that reverts. A position that has already given back has already reverted.
That is the reverse of "bank it before it fades" and it is worth keeping,
because the intuition is strong and wrong.

`conf_delta3` is the only one pointing the right way, and it is really "rising
confidence is good" rather than "falling confidence is bad": bands 1-4 sit
between -0.031% and -0.048% and only band 5 differs at +0.111%.

**That screen measured the wrong window, and the owner caught it.**
`conf_delta3` reads the three bars ending at the close. AMAT's collapse ran
0.885 to 0.477 between 13:00 and 15:00 and the score then sat at 0.477-0.499
for four hours, so the delta read **+0.008** -- a perfectly stable signal, on
a position that had halved earlier the same day. Re-measured within the
session, the owner's case does appear:

    cut                          n      overnight   next full day   losing
    halved within the session  230       -0.2194%       -0.5504%     50.4%
    halved, and in profit       44       -0.4026%       -1.0629%     50.0%
    everything else          3,139       -0.0532%       -0.0097%     51.5%

Halved-and-in-profit loses 7.6x what everything else does overnight and
clears the 0.24% round trip. **And it fails all three robustness checks**,
in the same pattern that retired the volatility-conditioned gap insurance:

    excluding the worst gap       -0.4026% becomes -0.1276%, below cost
    excluding the worst two       becomes +0.0023% -- holding was profitable
    mean against median           -0.4026% against -0.0502%, a tail
    first half / second half      +0.7437% then -1.5490%, sign reversed

One night carries it: AMD on 2026-07-29, gapping -12.227%. The 230-strong
wider cut reverses too, +0.3198% then -0.7587%. The quintiles were already
incoherent -- `conf_ratio_session` band 3, barely changed at 0.956, is the
worst at -0.215%.

**This is the fourth independent route to one conclusion**, after the
automatic pauses, the overnight exit and the proportional trim: gap losses
are not spread across identifiably risky nights, they are concentrated in a
few unforecastable events, and to catch the one that matters you pay the
premium on all the others. Confidence decay is a real reading and an
unusable one -- 12 events a year, right half the time, profitable only
through a tail.

It also weakens the stall rule further. That rule's stated mechanism is gap
avoidance, and gap avoidance has now failed from four directions.

**And the arithmetic settles it regardless of ranking.** The worst band loses
**0.106%** overnight against **22-26bp** to exit and re-enter. Even perfectly
selected, the premium exceeds the payout -- the same wall the weekend trim,
the overnight exit and the proportional trim all hit.

**This leaves the stall rule working for a reason that is not the stated
one, and that is the important consequence.** `+2% / 3 flat` passed the whole
battery -- +81.5pp against a leverage-matched control, both halves, 4 of 4
universes, better drawdown -- on the hypothesis that it avoids bad overnight
gaps on stalled winners. This screen says flatness does not predict the
overnight leg at all (`move3` rho -0.0043, and its quintiles are
non-monotone). So whatever the +56.5pp is, it is not that.

Candidate explanations, none measured: banking and re-entering resets
`entry_price` and `opened_at`, which changes what the time stop and the
decayed-position trim do afterwards; or it is a composition effect from
freeing a slot; or path and compounding. The earlier "time stop in disguise"
test was weaker than it looked -- `time_stop_days` 0.29 and 0.50 give
identical books -- so that possibility is not closed.

**A rule that works for an unknown reason is the shadow-book failure with
better statistics.** The morning filter looked worth +100pp on a mechanism
that turned out to be the last look showing through. This is the same shape
and it is not adopted until the mechanism is established.


**Why the stall rule works: not for the stated reason, and not for any reason
established.** The rule's whole case was that it avoids bad overnight gaps on
stalled winners. The engine's own five-component decomposition says it does
the opposite:

    component        baseline    +2% / 3 flat        change
    gap           -32,760,664     -46,492,280   -13,731,615
    intraday     +111,499,558    +160,630,876   +49,131,318
    spread        -16,172,507     -24,949,482    -8,776,976
    slippage       -5,353,428      -8,367,239    -3,013,811

**Gap losses get 13.7M WORSE.** The entire gain is intraday, paid for partly
with worse gaps and 8.8M more spread. And **81% of banked positions are
re-opened within four days** -- it does not sit out the night, it closes and
buys the same thing back.

**The reset hypothesis was tested and is also wrong.** Re-entry resets
`entry_price` and `opened_at`, and the time stop measures from entry, so the
obvious explanation was that stalled winners get a fresh clock. That predicts
a large fall in time-stop exits. Measured: 2,278 to **2,356**, a rise of 78.
Signal exits rose 312 to 509, so time stops fall as a *share* of closes from
88.0% to 82.2% while rising in absolute terms. The prediction failed.

**What is established is that the benefit is contingent on the time stop's
exact value, and reverses:**

    time_stop_days   baseline   with rule   difference   relative
            0.29       467.7%      524.1%      +56.5pp     +12.1%
            0.75       467.7%      524.1%      +56.5pp     +12.1%
            1.50        96.7%       86.8%       -9.9pp     -10.3%
            3.00        22.7%        8.7%      -14.0pp     -61.7%

A +56.5pp effect that becomes -14.0pp when an unrelated parameter is loosened
is a **configuration coincidence rather than an edge**. It earns only in the
narrow corner where the time stop is about one session long, which is where
it happens to be set. (0.29 and 0.75 remain identical for the session-grid
reason: the next session's first bar is about 0.75 days from the previous
session's last, so both fire on the same bar. Three distinct points, not
four.)

Remaining untested candidate: re-entry re-sizes a stale position to current
equity and current conviction, which is drift rebalancing achieved by
close-and-reopen rather than by resize -- and `rebalance_threshold = 3.0`
disables the direct version deliberately, on a measurement that used
continuous resizing rather than a session-boundary round trip.

**Not adopted, and the reason is now specific rather than cautious.** It does
the opposite of what it claims, earns through a channel nobody can explain,
and inverts when a neighbouring parameter moves.

**And it points at the more valuable piece of work.** The rule's entire value
sits on top of the time stop -- and the time stop carries the intra-bar
look-ahead found the same day: it tests `price_now` against `entry_price`
while filling at the open. So the parameter this file calls "the most
load-bearing in the book" has a compromised measurement, and anything
conditioned on it, this rule included, cannot be trusted until it is
re-measured cleanly.

**A book-level exposure gap, found while checking the owner's AMAT
observation.** The claim that the book was "partly self-hedged" by holding
long MU against short AMAT was wrong and is retracted. The sizes were 4:1 --
AMAT 7.3 units at 436.01 for 3,183 of notional against MU 0.8 at 958.25 for
767 -- so MU offset **19%** of AMAT's loss, -172 against +33. That is not a
hedge; it is a net short semiconductor position of about 2,416, roughly half
the account's equity, with a small long leg inside it.

The general form is worse. Read on 2026-09-04 the book was **four shorts and
one long**: gross notional 9,800 at 2.05x equity, comfortably inside the 3.5x
cap, and **net directional exposure -8,202, or -1.72x equity**. Nothing in
the system measures net direction. `max_leverage` caps gross,
`concentration` caps one name at a share of gross, `max_per_sector` counts
names. The book may be entirely one-way and no limit notices.

That is not automatically wrong for a trend follower -- being one-way in a
trending market is the design -- but it is unmeasured, and the correlation
work of 2026-08-31 does not cover it. That work concluded a correlation cap
prices what was visible beforehand and beforehand there was nothing to price.
Net directional exposure is not a forecast; it is an accounting fact known at
every pass.

`overnight_profit_take` and `overnight_profit_stall_bars` default to `None`
and `0`, are applied by the engine, and are not wired into
`_execution_config`.






### Where things stand, 2026-09-04 evening

The account restarts from a clean slate on Monday. Everything below is
deployed and verified on the box.

    engine      corrected -- no rule decides on a bar's close and fills at
                its open. tests/test_no_intrabar_lookahead.py guards it.
    gate        entry_confidence 0.75, was 0.35
    universe    25 names from the screen, was 10
    dealing     DAY TRADING. Opens from 30 minutes after the open, stops
                opening 60 minutes before the close, and flattens everything
                at the bell. It carried 94% of its entries overnight before.
    book        FLAT. 4,780.79 GBP, no margin in use, no open positions
    forward     restarts Monday from 4,780.79

**The overnight carry was never a decision.** ``time_stop_days`` of 0.29 is
6.96 hours against a session of about six hours of bars, so a position opened
in the first openable hour could not reach its stop before the close -- it
reached it at the next session, past the gap. That parameter was fitted on
the flawed engine, so nobody ever chose the exposure that cost the AMAT
trade. Flattening is worth +55.4pp with drawdown roughly halved, on LESS
leverage, and every earlier test of it lost only because it competed with an
exit that could see the fill bar.

The 25 names are the first genuinely diversified book this project has
traded: MU, INTC, AMD, PLTR, LRCX, TSLA, CAT, LLY, BKNG, ISRG, NKE, LULU,
GS, SLB, CMCSA, MPC, MRK, TMUS, DHR, TMO, DE, XOM, COP, WMT, HON. Energy,
healthcare, retail, telecoms, financials and industrials, against the
previous eight which were five semiconductors and three others -- the "one
bet wearing several tickers" this file records as the live risk the
concentration cap cannot see. That is the mechanism behind the size curve's
improvement rather than a coincidence of it.

**Week one closed at -4.38%**, on a configuration measured wrongly. It is a
record of the old setup and not a baseline for the new one.

**What to watch, in the order it should appear.**

1. *The win/loss ratio.* Losses ran 2.3x wins all week where the design says
   winners should be larger. That inversion is the live signature of the
   look-ahead -- it made winners big by exiting losers before they fell -- so
   it should correct first, and before any return figure means anything.
2. *Trade frequency.* Roughly three a week at this gate against nine before.
   A fortnight is six trades. Uninformative on returns; resist reading them.
3. *How the book builds.* At 25 names with `max_opens_per_pass = 3` it takes
   several passes to fill, and that interaction is unmeasured. Worth reading
   the first day's order records rather than assuming.
4. *Returns.* Months. The win-rate tripwire needs 50 completed trips, which
   at this rate is well into the new year.

**Left deliberately undone, in priority order.**

* `position_capacity` sizes against `max_leverage` and the 90th-percentile
  minimum ticket. It should use realised leverage and the dearest ticket:
  measured, 70 names would put the dear instruments at 1x their minimum deal
  size where the model requires 4x. Fixing it lets the viability ceiling bind
  on its own and `universe.max_target = 25` can be deleted rather than
  maintained by hand.
* Every remaining parameter is still fitted to the flawed engine: exposure,
  the hysteresis band, the earnings blackout, the breakout lookback,
  conviction sizing, the decayed trim. The gate and the universe are the only
  two re-derived.
* The overnight profit take stays shelved. It measured +7.5pp against a
  9.3pp floor, and the bridge plumbing for it was reverted rather than left
  half-built.
* The 9.3pp floor itself is derived from one method (selection lag) on one
  configuration. Every figure now being compared against it inherits that.

### A working configuration on the corrected engine, and its caveats

**The gate is roughly half where it should be.** Swept on the clean engine,
with `cost/gross` as the criterion because every arm at the shipped gate
loses and CAGR would merely rank them by speed:

    gate    gross      cost   cost/gross   trades     CAGR
    0.35   +98,151   188,605      192.2%    3,366   -47.5%
    0.45  +130,774   190,742      145.9%    2,178   -22.2%
    0.55  +175,807   173,233       98.5%    1,371    +0.7%
    0.65  +274,245   173,990       63.4%      986   +21.0%
    0.75  +512,433   190,482       37.2%      577   +48.4%

Monotone, and **gross rises as well as cost falling** -- selectivity is not
just saving spread, it is removing trades that lost money gross. The gate and
the hysteresis band compound; holding longer does not, and makes things
sharply worse (time stop 2.0 takes the cost share to 385.6%). The direction
is fewer, better, and *not* longer, which is what the owner said short-term
CFD trading should look like.

    gate  band        cost/gross  trades   CAGR   maxDD  Calmar
    0.75  0.02/0.01        37.2%     577  48.4%   13.1%   3.69
    0.75  0.10/0.04        26.4%     243  33.6%    6.0%   5.60
    0.65  0.20/0.08        27.5%     132  16.3%    5.6%   2.91
    0.55  0.10/0.04        42.9%     462  27.3%   22.7%   1.20

**The overnight profit take works here, and only here.** Against the gate
0.75 book:

    arm                    cost/gross    CAGR
    no profit take              37.2%   48.4%
    bank at +2% notional        33.5%   55.9%     +7.5pp
    bank at +5%                 37.3%   47.1%
    bank at +10%                37.5%   46.6%
    +2% after 3 flat            37.0%   48.6%
    +5% after 3 flat            37.0%   48.5%

+2% of notional is +10% return on margin at 5x, which is the threshold the
owner proposed. Two reversals from the flawed engine: the plain threshold was
-198pp there and is +7.5pp here, and the stall condition -- which was
essential before -- now adds nothing. Both follow from the time stop no
longer exiting before falls.

**It is not implementable as written.** The rule fires on the last bar of a
session, which completes only after the market closes, so the daemon would
see it too late to act and would exit a day later -- after the gap it exists
to avoid. That is the same defect as `open_delay_minutes` and the last look:
a rule that works in a backtest and cannot work live. It needs to fire on the
second-to-last bar, or be implemented in the bridge.

**The live account corroborates the correction, from a third direction.**
After a week: equity 4,763.38, -4.73%, 23 trips, 30% wins, mean win +16.27
against mean loss -37.88. The engine's design says winners should be LARGER
than losers -- they run 7 bars against 4 at 2.4x the size -- and live they are
2.3x smaller. That inversion was flagged on 2026-09-04 as unexplained and now
has an explanation: the look-ahead was what made winners big, because it
exited losers before they fell. Remove it and the profile inverts, which is
exactly what the account has done all week. The owner's own read -- "a
strategy struggling to stand still that slips backwards when it fails" -- is
what a 192% cost share feels like from the inside.

**What none of this has yet.** One grid search on one dataset, no battery,
and no noise floor. The 8pp floor was derived for a 300-500% book by varying
the screen's selection lag alone; on a 48% book the equivalent is unknown,
and until it is measured the +7.5pp cannot be called signal.

### The corrected engine: a real edge, and costs twice its size

**Item 2 of 2026-09-04, first pass.** With the look-ahead removed, the
question is not which time stop is best but whether the strategy makes money
at all. It does not, and the reason is specific.

    arm                        gross P&L    total cost        net   cost/gross
    as shipped                   +98,151       188,605    -90,454       192.2%
    no time stop                 +44,370       133,880    -89,510       301.7%
    exposure 1.0                 +48,519       113,665    -65,145       234.3%
    entry gate 0.5              +158,449       189,617    -31,168       119.7%

**Gross P&L is positive in every arm.** The entries predict; the signal is
real. The book then pays between 1.2x and 3x that signal in spread and
slippage. On the flawed engine the cost share was 35%.

**The time stop is now nearly inert**, which is the cleanest confirmation
available that its measured value was the bug:

    time stop   None -46.1%   0.29 -47.5%   0.5 -47.5%
                1.0  -45.9%   2.0  -50.2%   5.0 -48.7%

Four points of spread across the whole range *including removing it*. This
file calls it "the most load-bearing parameter in the book"; corrected, it
barely does anything.

**Stops remain monotonically harmful** -- -75.4% at 1.5 ATR rising to -60.6%
at 4 ATR -- which refutes a prediction made before the numbers were seen. The
reasoning was that the time stop had been doing illegitimately what a stop
does legitimately, so a real stop might finally earn its keep. It does not.
Recorded because the prediction was stated in advance and was wrong.

**Selectivity is the lever, and it reverses a recorded finding.** Raising
`entry_confidence` from 0.35 to 0.5 lifts gross from +98,151 to +158,449
while cost stays flat, taking the cost share from 192% to 120% and cutting
the net loss by two thirds. This file records the opposite -- "+1.6pp at 0.40
and -12pp at 0.45, the gate stays at 0.35" -- measured on the flawed engine,
where an exit that could see the bar rescued marginal trades and taking more
of them was nearly free. Without it, trade selection is what matters.

**The target for item 2 is therefore explicit: get cost below 100% of
gross.** It is 119.7% at the best arm so far, so roughly a fifth of the way
to go, from higher selectivity, fewer names, longer holds or lower turnover.
None of those has been swept on a clean engine.

**What the account should do, decided 2026-09-04: keep running, unchanged.**
Not because the configuration is good -- it is now believed net-negative --
but because the corrected engine makes a falsifiable prediction about it and
the account is the only instrument that can test it. If the account makes
money over the coming months, the corrected engine is wrong and everything
above needs revisiting. That reframes the forward record from "how is the
strategy doing" to "is the simulator telling the truth", which is the more
valuable question and cannot be answered any other way. It costs nothing: the
account is demo and no capital is at risk. Stopping it would destroy the test
and gain nothing.

### The state of every performance figure, as of 2026-09-04

**CONFIRMED 2026-09-04 by direct measurement.** The signed open-to-close
move, read from the trade log against the raw price panel:

    population                          n        mean      median
    bars a position was simply held  24,282   +0.1010%   +0.0624%
    bars the TIME STOP exited on      2,278   -0.9199%   -0.7948%
    difference                                -1.0209%   per exit

On an ordinary held bar a position gains 0.10%; on a time-stop exit bar it
loses 0.92%. The median is -0.79%, so half of all time-stop exits land on
bars that fall more than three-quarters of a percent -- a bias, not a tail.
No rule of the form "held long enough and has not made money" can select bars
that are about to fall 1% unless it uses the fall. Spread-free by
construction, reading raw open and close only, so the
``entry_price``-includes-spread confound is excluded.

**The live account never had this.** In production the engine runs over
completed bars and the daemon deals during the following one; filling at the
open of a bar whose close is already known exists only in the backtest. So
the account has been trading the honest version throughout, and its
roughly-flat first week is consistent with the corrected expectation rather
than with the advertised one.

**Do not quote a CAGR from this file.** The
time stop decides on the fill bar's close and fills at its open, it is 88% of
all exits, and correcting it takes the engine from +467.7% to -47.5%. That is
one afternoon's finding and one implementation of "correct", so the magnitude
is unverified -- but the *direction* is not in question, because judging on a
bar's close and filling at its open cannot understate performance.

**What is now uncertain**

* Every CAGR, drawdown, Calmar and trade-count figure in this file: 467.7%,
  327.1%, 307.6%, 254.9%, 130.5%, 76.3%, and every arm compared against them.
* Every parameter chosen by a sweep, which is nearly all of them --
  ``entry_confidence`` 0.35, ``confidence_sizing_strength`` 0.75, the screen
  target of 10, ``exposure_per_unit_size`` 4.0, ``time_stop_days`` 0.29,
  ``earnings_blackout_days`` 1, ``breakout_lookback`` 12. They were fitted
  against an engine that lets its dominant exit see the future.
* Every rejection measured the same way: the profit-take thresholds, the
  overnight exits, the weekend flattening, the proportional trim,
  ``rebalance_threshold``, the morning filter. The evidence against them came
  from the same simulator as the evidence for the strategy.

**What is unaffected**, because it is read from data or from the account
rather than produced by the simulator's P&L:

* The live account's own record: 6 of 29 candidate opens blocked by the last
  look, the margin factors at 20.0, netting confirmed by a real resize, the
  order and position record now agreeing.
* Structural measurements over the price data: the median position at a
  session close is **45.5% of equity** and the largest decile 70.1%; AMAT
  peaked at +5.48% and never reached 8%; 7.4% of trips ever reach +5% at a
  close; four of eleven traded names have **zero** overnight quotes while
  seven have nine bars a night.
* The cost arithmetic, which is a ratio and survives any rescaling: an
  overnight profit-take saves 7.64% of equity at its best threshold and pays
  17.45% in spread, losing by about 2.3x -- the same ratio the weekend trim
  lost by. Two nights carry the entire saving and the median night in the
  cohort *gains* 0.020%.

**What follows from that.** The forward record on the demo account is now the
only trustworthy evidence this project has, because it is real fills at real
spreads confirmed by a counterparty. It is also about eleven months from
being distinguishable from noise, which was true before today and matters
much more now.

The account's behaviour is unchanged and nothing has been adopted. What has
changed is that the number justifying it is in question.

**The one measurement that would settle it** is an isolated synthetic case
where the correct answer is known by construction -- a handful of bars, one
position, a time stop that must or must not fire -- rather than a difference
between two runs of the full harness. Everything else waits on that.

### The time stop sees the future, and it may be the whole edge

**Found 2026-09-04, and it is the most serious finding in this file.** The
time stop tests THIS bar's close against ``entry_price`` and the engine fills
at THIS bar's OPEN. ``fill_mode`` is ``"open"`` and
``time_stop_threshold`` is **0.0**, so on every time-stop bar the engine asks
"is this position up?" using the close, then exits at the open. A position
that fell during the bar is exited *before* the fall that was just observed;
one that rose is kept, having already seen the rise.

Time stops are **88% of all closes** -- 2,278 of 2,590.

    arm                     closes   time stops     CAGR    maxDD
    as shipped               2,590        2,278   467.7%    44.4%
    judged on the fill       2,765        2,459   -47.5%    93.9%

**+467.7% to -47.5%.** And the corrected arm fires MORE time stops, not
fewer, so it is not drifting toward the no-time-stop case that this file
records at -58.6%; it is a real correction.

Sweeping the parameter does not rescue it:

    time_stop_days   as shipped   corrected
            0.15         569.3%      -38.8%
            0.29         467.7%      -47.5%
            0.50         467.7%      -47.5%
            1.00         186.6%      -45.9%

**Consequences.** Every return figure this project holds was measured on this
engine -- 467.7%, 327.1%, 307.6%, 254.9%, and every sweep, arm and control
compared against them. They are all suspect. So, symmetrically, is every
NEGATIVE result: the monotonic harm from profit-taking thresholds, the failed
overnight exits, the weekend flattening, the proportional trim. The evidence
against those was produced by the same engine as the evidence for the
strategy.

The honest statement is that **under a corrected time stop the shipped
configuration loses money**, and whether any configuration works is unknown,
because every other parameter was fitted against the flawed one.

**What is not yet ruled out.** ``entry_price`` is the *effective* fill,
including spread, while ``reference`` is the raw fill reference. At a
threshold of exactly 0.0 that half-spread bias closes marginal positions. It
is present in both arms so the comparison should be fair, but it is the
obvious candidate for an artefact and the verification has to isolate it.
Two earlier "corrections" today produced implausible numbers before the third
was right, which is reason for caution about this one.

What is **not** in doubt is the direction: judging on a bar's close and
filling at its open is look-ahead, and it touches 88% of exits.

**The one thing this makes more attractive rather than less.** The strategy
is already mostly intraday -- median hold about four bars, 80.5% of trips
closed within a trading day -- and its exits are the compromised part. An
end-of-day close is not an addition to that mechanism but a **replacement**
for it, and it requires no price comparison at all: "the session is ending,
close" cannot look ahead. Every measurement rejecting end-of-day closing was
made on the flawed engine and has to be redone on the corrected one.

``ExecutionConfig.time_stop_uses_completed_bar`` defaults to ``False``, which
is the flawed behaviour, deliberately: flipping it would move every recorded
figure silently as a side effect of a bug fix.

### What changed on 2026-09-01

**The shipped baseline is 327.1%/yr at −45.4%**, after two changes on the
same day: conviction sizing raised to 0.75, and the engine taught to model
the opening delay it never had.

**`open_delay_minutes` is now an `ExecutionConfig` field the engine reads.**
It had lived only in `schedule/app.py` since the bridge was written, so
production refused to open in the first half hour while the backtest happily
took those trades — 228 of them, on the opening bar, that the account would
never have placed. Modelling it is worth **+19.5pp** (307.6% to 327.1%) at
+1.3pp of drawdown, because the trades being removed were the weak ones.

That is a **modelling correction, not a strategy change**: the account's
behaviour is unchanged, since the daemon was already refusing those opens.
What changed is that the backtest stopped describing a strategy nobody runs
— which is the shadow-book failure in miniature, and the reason this is
worth more than the 19.5pp it happens to be worth.

Applied to entries only, and not shifted by `execution_lag` unlike the rest
of the entry gate: that mask travels with the signal bar, while this is a
fact about the bar being dealt on, and the live path asks the same question
when it places the order rather than when it forms a view. Both
`ExecutionConfig` constructions in `_execution_config` carry it, including
the fallback taken when the broker table cannot be read — a fallback that
dropped it would model a different strategy exactly when something else had
already gone wrong, and a test asserts the two counts match.

**Earlier note, superseded:** the baseline was 307.6%/−44.1% between the
sizing change and this one. `confidence_sizing_
strength` moved from 0.5 to 0.75 on the owner's decision, after it passed
every control this project runs — the leverage-matched control, an
independent split-half, per-year and per-quarter cuts, a 4,000-path block
bootstrap of both arms, and four universe sizes. The evidence and the
refuted reason for the old value are recorded under the sizing entry below.

Any figure in this file quoting **254.9%/−41.4% as "the baseline" describes
the configuration before that change** and is left standing because it was
correct when measured. The current one is 307.6%/−44.1%, and a harness
asserting reproduction should assert against that.

The forward record on the demo account restarts from today for the same
reason: the account is now trading a different configuration from the one it
ran on 31 August.

**Late entries are the good ones, and `open_delay_minutes` is not modelled
in the engine.** Asked whether opening near the close is wasteful — pay the
spread, carry the overnight gap and financing, little session left to earn
it back. The worry has the right shape and the data goes the other way.

    bars left   trips      total P&L      mean  win rate  held overnight
            0     429         17,886        42     56.2%           100%
            1     443      2,758,022     6,226     54.4%            86%
            2     586      6,944,751    11,851     52.2%            78%
            3     662      6,102,413     9,218     48.5%            69%
            4     907      4,524,889     4,989     48.7%            73%
            5     662      3,642,298     5,502     44.1%            47%
            6     494        400,274       810     45.1%            38%

A trade opened with two bars left averages +11,851 at a 52.2% win rate; one
opened early averages +810 at 45.1% — and the late ones earn it *despite*
being held overnight far more often. Only the final bar is weak, 429 trips
averaging +42. Gating late entries is destructive: −11.7pp for the last bar,
−77.3pp for the last two.

**A modelling gap, found on the way and worth closing on its own.**
`open_delay_minutes = 30` lives only in `schedule/app.py`, so production
refuses to open in the first half hour while **the engine does not model it
at all** — the backtest fills from 13:00 UTC on trades production would
never take. The shipped baseline therefore describes something the live
system does not do, and the "skip the first bar" arm at +27.9pp is roughly
production's actual behaviour. Backtest and account currently disagree about
when trading starts.

**And skipping more of the morning is the strongest new lead**, on the risk
side especially:

                              CAGR    maxDD   H1 diff   H2 diff
    baseline                307.6%    44.1%
    skip first 1 bar        335.5%    44.2%     +32.0     +23.7
    skip first 2 bars       309.0%    42.0%      -2.3      +5.4
    skip first 3 bars       371.7%    36.7%     +88.7     +40.5
    skip first 4 bars       389.1%    35.6%     +80.4     +83.0
    skip first 5 bars       360.8%    32.2%     +30.9     +78.0

Drawdown falls **monotonically** from 44.1% to 32.2%. Skip-4 is +81.4pp of
return and −8.5pp of drawdown, balanced across halves, and would take Calmar
from 6.97 to 10.93.

**Not adopted, and treated as a lead rather than a result.** Skip-4 means no
entries before 17:00 UTC, the last three hours only — a drastic structural
restriction found by sweeping. The return response is not monotone and the
skip-2 dip is unexplained, which is the shape of noise rather than a clean
effect. A time-of-day filter is also exactly what fits to one 3.65-year
period. It needs the battery the sizing change got — leverage control,
bootstrap, universe robustness — before it is more than a lead.

**Capital's 5x cap and higher leverage — the first answer here was wrong and
is corrected below.** Asked whether a pro account's 10x would help.

**RETRACTED**: "the 5x cap is not binding, so 10x would change nothing."
That measured the backtest's MEAN book leverage of 1.75x and concluded there
was slack. It answered a different question from the one asked. Capital's 5x
is a *margin factor* — 20% margin per position — while 1.75x is *book
leverage*, gross notional over equity. They are not the same quantity, and
the mean is not the peak.

**Measured on the live account, 2026-09-01:**

    balance                4,970.90
    max_leverage (ours)          3.5     ceiling 17,398
    actual gross              22,374     4.50x balance, 29% OVER the ceiling
    margin in use              3,312     66.6% of balance
    gross-limit refusals in three days:  0

    margin needed for that book   at  5x:  4,475  = 90% of balance
                                  at 10x:  2,237  = 45% of balance

So the account runs at **4.50x gross with two-thirds of its margin
committed**, which is not slack. The backtest agrees once the right
statistic is read: p90 3.47x and max 4.15x against a 1.75x mean.

**The gross ceiling has never fired**, and the mechanism is structural
rather than a bug. `bridge.plan_orders` shrinks only intents whose action is
`open` or `resize`; a position sitting at `none` passes through untouched,
and `rebalance_threshold = 3.0` disables resizing. So the cap bounds *new*
exposure while a book that drifts above it stays there. That is the same
deliberate choice as `max_open_positions` — never liquidate into a drawdown
— but the consequence is that the stated 3.5x is not what actually runs, and
that is worth knowing rather than assuming.

**10x would help, for survivability rather than return.** It would not let
the strategy take more risk: at 10x the margin cap permits 5x gross while
`max_leverage` still binds at 3.5x. What it buys is roughly double the
buffer before a forced close-out — 45% margin utilisation against 90% for
the same book. That matters because modelled p90 drawdown is 60%, and being
closed out partway through a drawdown the strategy would otherwise recover
from converts a survivable loss into a permanent one.

**This is the one risk in the system that nothing measured has priced**, and
the reason is plain: the backtest has no margin model. It can hold 4.5x
gross through a 44% drawdown because no counterparty ever asks it for
variation margin. A live account can be closed out first. Any figure in this
file describing drawdown tolerance is therefore an upper bound on what the
account would actually survive.

*The exposure sweep below stands and is unaffected — it asks whether the
strategy WANTS more exposure, which is a separate question from whether the
broker would fund it.*

Asked whether higher leverage would help.

    gross leverage as shipped
      mean 1.75x   p50 1.67x   p90 3.47x   p99 3.60x   max 4.15x
      bars at or above  5x:  0.00%
      bars at or above 10x:  0.00%

The book never reaches 5x. What binds is **our own `max_leverage = 3.5`**
together with the per-instrument concentration cap, both well inside the
broker's limit. Raising the broker's ceiling buys headroom the system does
not use, and the demo account's size would not qualify for pro terms anyway.

**And more exposure would not help if it were taken.** Sweeping
`exposure_per_unit_size`, which is available today with no change of
account:

    exposure  mean lev     CAGR   maxDD  Calmar  p90 DD  P(DD>75%)
         2.0      1.37   260.4%   35.4%    7.35   51.5%       0.1%
         4.0      1.75   307.6%   44.1%    6.97   59.9%       0.7%
         6.0      1.95   315.8%   48.0%    6.58   64.4%       1.7%
         8.0      2.09   298.4%   50.4%    5.92   67.8%       3.2%
        12.0      2.22   264.1%   54.6%    4.83   72.4%       6.7%

Return is **hump-shaped rather than linear**: it peaks near 6.0 and falls
away, so tripling exposure from 4 to 12 *reduces* return to 264% while
pushing drawdown to 54.6%. The +8.2pp from 4.0 to 6.0 sits on the 8pp floor
and is not evidence.

Realised leverage is also heavily damped — exposure 2 to 12 moves mean gross
only 1.37x to 2.22x — because the caps bind long before the nominal setting
does. Asking for more exposure mostly does not produce it.

**Calmar declines monotonically as exposure rises** (7.35, 6.97, 6.58, 5.92,
4.83), so the risk-adjusted optimum sits *below* the configured value. The
genuine choice is exposure 2.0 at 260.4%/−35.4% against 4.0 at
307.6%/−44.1%: 47pp of return for 8.7pp of drawdown, both outside the noise
floor. That is a preference about risk appetite rather than a measurement
saying one is right, and it is left at 4.0 pending the owner's view.

Ruin is not near at any of these — P(drawdown > 90%) is 0.0% except at
exposure 12.0 where it is 0.1% — precisely because the caps damp the dial.

**The momentum lead is closed on its third appearance, and my own screen was
what made it look alive.** It surfaced as an 85.2% control arm on
2026-08-30, again as the strongest series in the lake at +0.0844 earlier
today, and has now been tested properly.

*The correlation was direction leaking in.* +0.0844 was RAW momentum against
trip P&L, and this book runs both ways, so it conflated "longs do well when
price has risen" with "shorts do badly when price has risen". Signed by the
direction the engine actually took it is +0.0376 at best.

    lookback   raw rho  signed rho   agrees    P&L agree   P&L disagree
           5   +0.0390     +0.0188      62%   19,442,150     +4,948,383
          10   +0.0663     +0.0200      74%   21,520,275     +2,870,258
          20   +0.0879     +0.0376      95%   22,707,022     +1,683,510
          40   +0.0269     +0.0179      89%   22,605,946     +1,515,589
          65   -0.0005     +0.0082      91%   25,387,548       -903,238

At 20 bars, where the raw signal looked strongest, **momentum agrees with the
engine 95% of the time** — it describes a trend follower rather than
extending one, which is the 93.3% figure already in this file arrived at
independently. And the disagreements are **profitable at four of five
lookbacks**, so a momentum gate removes money.

*The one candidate was tested rather than dismissed*, because one arm of five
looking good is what a multiple comparison produces. 65-bar disagreements
lose 903k, so momentum agreement was expressed as an `entry_gate` and run
through the engine:

    arm                            CAGR    maxDD   trades       H1       H2
    baseline                     307.6%    44.1%    4,185   301.2%   314.5%
    momentum agree, 65 bars      309.4%    43.6%    3,906   250.7%   378.3%
    momentum agree, 40 bars      318.9%    43.6%    3,851   281.1%   360.8%
    momentum agree, 20 bars      302.0%    44.4%    4,048   298.8%   305.6%

20 bars is simply worse. The two that look positive on the whole period lose
badly in the first half and win in the second — 65 bars swings −50.5pp then
+63.8pp — which is a period rather than a parameter, by the same test that
retired `rebalance_threshold`.

`breakout_lookback = 12` already occupies this ground, and `signals/
breakout.py` already carries a withdrawn standalone case for it. Momentum
adds nothing the engine does not have.

**The mark at the change, recorded now because it is not recoverable later.**
At 16:55 UTC on 2026-09-01, immediately after the deploy: balance
**GBP 4,917.79**, being −82.21 against the GBP 5,000 opening (−1.64%), of
which −291.67 realised and +209.46 unrealised, across 9 open positions.

`CFD_CAPITAL_OPENING_BALANCE` stays at 5,000 and is not touched — it answers
"if I gave you five thousand, would you make or lose money", which is a
question about the account rather than about a strategy version. Anything
asking how *this* configuration has done should measure from 4,917.79, and
that figure exists nowhere else.

Almost all of the −291.67 realised was accrued before today, much of it
while the account was still mirroring the shadow book's rule set. It is not
evidence about the strategy now running.

### What changed on 2026-08-31

The day the strategy was retuned onto the feed it actually deals on, and the
day the news programme was closed. Both halves are worth reading; the second
is six negative results and they cost more than the first.

**The baseline, rebuilt from one source of truth.** Decisions come from
`capital_1h` now rather than yfinance, on the owner's instruction: the trades
open at Capital's prices, so the decisions should be made on Capital's bars.
Switching the feed appeared to cost 41 points, and most of a morning went on
why. It was not the feed. `capital_1h` carries no `GBPUSD=X`, so every USD
instrument was converting at 1.0 — a regression introduced with the switch,
and one I had been filtering out of my own console output as a routine
warning. With a vendor-interval fallback for the FX pairs the honest baseline
is **23.7%/yr at −45.7%**.

Three changes then raised it, each expressed as `ExecutionConfig` settings
and applied by the engine rather than by an overlay:

    baseline                              23.7%   −45.7%
    screen selects 10 from a pool of 100  82.3%
    entry size floor removed             130.5%   −40.3%
    conviction sizing, strength 0.5      254.9%   −41.4%   Calmar 6.17

The screen arm holds every name it selects, so it does not contradict
yesterday's "eligible must equal held" — it widens what the screen may
*choose from*, not the gap between chosen and held.

Conviction sizing is the one that invites scepticism, so it carries the
control yesterday's lesson demanded before the claim rather than after. A
uniform leverage increase matched to the same mean exposure returns 198.9%,
so the differential — putting more into high-confidence signals specifically
— is worth 56 points beyond what the exposure buys. Split-half is +106.6pp
and +151.9pp, positive in both.

**The news programme is closed.** Six formulations, all null, against
confidence's +0.20 on the same trips:

    news count against direction, per instrument   5 of 104 — the chance rate
    news count against trip P&L                    +0.011
    headline sentiment level                       −0.003 to +0.015
    sentiment change against the instrument's own
      trailing baseline                            +0.011 / +0.020
    confirmation inside confidence's dead middle
      bands                                        −0.011 to +0.007
    per-publisher track record, split-half         below chance

The last deserves its detail, because "only trust sources with a record of
being right" is the most reasonable-sounding of the ideas and it is testable:
the publisher is stored with every story. Twelve publishers had the volume to
speak. Two held their sign across a May split with second-half |rho| above
0.05 — MarketBeat at −0.058 then −0.056, TradingKey at −0.011 then −0.161.
Neither is a track record. MarketBeat's readings sit inside one standard
error of zero at both n=243 and n=375, and two identical readings of nothing
are still nothing; TradingKey's first half is noise whose sign is arbitrary.
And the count settles it: with sign-agreement a coin flip, chance alone
predicts three or four survivors out of twelve. **Two survived. The publisher
split performs below randomness.**

The stratification matters most. Confidence sorts its top and bottom
quartiles well (rho +0.22 and +0.19) and says nothing in the middle two
(+0.003 and −0.038) — which is precisely where a second opinion would earn
its keep, and precisely where news was measured and found empty.

**And the one surviving positive turned out to be subsumed.** News was
found to predict *magnitude* on 104 of 104 instruments, which was the last
argument for keeping the archive: the engine forecasts magnitude too, from
realised volatility, and that forecast is live — it is what the 0.50
volatility multiplier prices. Two independent estimates of one quantity are
only worth having if they disagree and the second is right when they do.

Adjudicated on 65,906 observations across 882 bars, both estimates ranked
cross-sectionally at each bar against the realised move over the next four:

    against the realised move   all obs   disagree    agree
    engine volatility rank      +0.2742    +0.2618   +0.2914
    news count rank             +0.0985    −0.1318   +0.2824
    the two against each other  +0.2266

News is not a second opinion, it is an echo. The two agree far more than
they disagree, and news's apparent skill lives entirely in the agreement
zone, where it scores +0.282 against volatility's +0.291 — a noisy proxy for
a quantity already measured directly. Both disagreement directions favour
the engine: engine-loud / news-quiet realised rank 0.614, news-loud /
engine-quiet 0.439, with the engine closer on 55.9% of disagreements. The
mechanism is not mysterious — volatile names generate headlines.

**The apparent inversion on that subset was mine, not the market's**, and it
is recorded because it nearly became a finding. News reads −0.132 there,
which invites reading the disagreement itself as a contrarian magnitude
signal. It is not one: the subset is *defined* by volatility being low on
one side, and low volatility already predicts a small move at +0.26, so the
negative reading is volatility arriving through the selection. Held still
inside volatility deciles, news does not fall toward zero — it changes sign,
positive in all ten, pooling to +0.032 against an unconditional +0.099.
Regressing volatility out gives +0.042. This is the same shape as the
2026-08-30 contamination that read +0.433 and collapsed to +0.04:
**correlate against what remains, not against the total.**

No significance figure is quoted on that residual. 65,906 observations look
decisive until you notice the four-bar forward windows overlap across 882
bars, leaving nearer 200 independent time points; the naive standard error
is not the right one and the honest statement is that the residual is small
and its error bar unknown.

So the magnitude result stands as a fact about news and is worthless as an
input: two-thirds of it is volatility in disguise and the remainder is ~0.03
beside a direct estimate of +0.274, feeding a consumer that does not exist.
It was the last thing keeping the archive.

**Two related ideas were not built, deliberately.** Detecting genuinely
serious headlines — the aircraft-accident, tariff-announcement, price-rise
class — and separating reported fact from rumour are both the same bet with
a harder classifier in front of it, and both would need article bodies this
project does not collect. Sharpening a filter is the right move when a signal
is *attenuated*. Six formulations returning nothing, including one aimed at
confidence's blind spot, says the signal is *absent*. No amount of filtering
recovers what is not there.

**The branch is removed in full.** Owner's decision, 2026-08-31, on the
standing instruction to keep the system light and free of functionality
nothing consumes. Deleted: `ingestion/news_rss.py`, `persist/headlines.py`,
the twice-daily `record-headlines` job and its schedule constants, its row
in `ui/vitals.py`, `tests/test_headlines.py`, and the 16MB archive on the
deployment. No display indicator was shipped: a reading wired to nothing,
placed beside the one score that does predict, on the page where trades are
sized by hand, is an invitation to act on measured noise.

`advisor/sentiment.py` stays. It predates this work, the manual-trading
helper reads it on demand from yfinance, and it decides nothing.

The archive is rebuildable rather than lost — the six months were backfilled
through monthly RSS windows, not accumulated, so if a use ever appears the
data comes back for the cost of one run. What does not come back cheaply is
the reasoning above, which is why it is written here at length for a
component that no longer exists.

**The drawdown review trigger was set from one path, and the path was a
mild one.** `review_drawdown_fraction` was 0.45, chosen as the single
backtest's worst drawdown plus a margin, with a docstring still citing a
stale −39.5% and a warning that told the reader 45% was "past the 45% that
backtesting ever produced". Backtesting produced 41.4%.

Block-bootstrapping the book's own bar returns through
`backtest.montecarlo.resample_returns`, 4,000 paths at each block size:

    block    p50     p75     p90     p95     p99   worse than 41.4%
        1   49.0%   56.4%   63.9%   68.7%   77.8%        80.7%
        5   47.3%   54.5%   61.4%   65.8%   75.1%        74.7%
       20   45.4%   52.0%   59.3%   63.3%   72.9%        68.3%
       50   43.2%   49.0%   55.4%   59.3%   66.9%        59.0%
      100   41.9%   47.8%   54.1%   58.2%   66.6%        52.9%

**Between 53% and 81% of modelled paths drew down worse than the backtest
did**, and the median modelled drawdown is 42% to 49%. So 0.45 was not
3.6 points above the worst case; it sat between the median and the 75th
percentile of the model's own range, and would have fired on an ordinary
bad patch while claiming to mean the opposite.

Trade-level resampling was **not** used, on that module's own warning: it
destroys volatility clustering and its drawdown distribution is "a floor on
how bad things get, not an estimate of it". Using it would have understated
the tail and set the trigger lower still. Worth noting that here the i.i.d.
shuffle produces *wider* drawdowns than the block bootstrap, the reverse of
`backtest.montecarlo`'s stated intuition, because this book's realised
sequence was favourable and scrambling it destroys the recovery ordering.

**One number was answering two questions, which is why it could not be set.**
"Has the book fallen far enough to look at" is a fact about the account;
"is this worse than the model can produce" is a fact about the model. They
call for different responses — watch it, versus re-measure it — so they are
now two thresholds over the same reading: `review_drawdown_fraction` at 0.50
(halving is worth a person's attention, and the message says plainly that it
is *inside* the model's range) and `unmodelled_drawdown_fraction` at 0.60
(near the 90th–95th percentile at blocks 20–50, so about one modelled path
in ten). Both stay warnings and neither is wired to execution: four
automatic pauses were tested causally here and all four lost money.

Deliberately not the 99th percentile. This trigger stops nothing and only
asks a person to look, so being seen occasionally in a genuinely bad stretch
is the point, and a threshold nobody ever reaches is not a safeguard.

The most useful thing to come out of it is not the threshold. **It is that
the strategy's drawdown risk is materially worse than its backtest shows** —
a median modelled drawdown near 45% against a realised 41.4%, and a 90th
percentile around 60%. Any risk statement quoting 41.4% as the worst case is
quoting the luckiest half of the distribution.

`review_flat_months = 3` was checked at the same time and is fine: 4 of 41
rolling three-month windows are negative, so it fires about a tenth of the
time rather than routinely.

**Month to month the book is wildly varied, and the gains are extremely
concentrated.** Asked on 2026-09-01 and never measured before — the file
carried yearly figures and nothing shorter, while a month is the unit a
person actually checks in on.

    2023          +13.8   +3.1  -10.2   +8.9  +36.2   -2.4   -0.6  +13.9   +0.6  +54.6  +25.8  = +237.7%
    2024   +18.2   -6.1   +5.1  +18.1   -6.9   +7.2   +3.8   +6.5  +23.0   -1.0   -0.5   +9.5  = +101.1%
    2025   -35.1  +39.7   +7.6   +2.9   +5.7  +59.3  +44.7  +19.1  +13.6  +18.2  +25.6   -1.1  = +385.8%
    2026   +25.4   -2.2   -3.8  +20.7  +46.6   -2.9   +9.9   -4.8                             = +111.9%

Best month +59.3%, worst −35.1%, median +7.6%, sd 18.5 against a mean of
11.8. The interquartile range alone spans −0.8% to +19.9%. **The worst month
sits inside the best year** — January 2025 lost 35.1% and 2025 returned
385.8% — which is the single most useful fact here for reading a bad patch.

Concentration is the finding. Total growth over the span is 69.9x; drop the
best month and it is 43.9x, the best three 19.4x, the best six **7.0x**. Six
months out of 43 carry roughly nine-tenths of the compounding. That is the
monthly echo of the trip-level result already recorded — 20% of trips
produce all the profit — and it means the return depends on being in the
market when a handful of months arrive rather than on grinding.

It is rarely negative for long: 30 of 43 months positive, the longest run of
consecutive losing months is **two**, 3 of 41 rolling three-month windows are
negative (7%) and 1 of 38 six-month windows (3%). So a single down month
carries no information — nearly a third of them are down — while a negative
three-month stretch is genuinely unusual, which is what makes
`review_flat_months = 3` the right horizon.

One path, and the block-bootstrap work says the realised sequence was a mild
draw, so the true month-to-month spread is likely wider than this. The 2026
row is eight months.

**The overnight gap is mostly not a gap: Capital quotes through it, and the
engine cannot see those bars.** The strongest open lead in the project, found
2026-09-01 on the owner's observation that the book sits idle while the
shares keep moving.

`gap` means the move from the previous close to this bar's fill, on the
position held into the bar — verified as overnight rather than intrabar:
88.8% of all |gap| P&L lands on the first bar of a session, and the median
discontinuity on a held position is 0.862% there against 0.008% on later
bars. Net across the run it is **−5.8M on session opens against +0.2M on
every other bar**, so this book systematically pays to hold overnight and
earns during the session.

But Capital trades 57 of the 100 candidates from 08:00 to 00:00 UTC rather
than 13:30 to 20:00, `marketStatus` reads TRADEABLE, **and the lake already
holds those bars** — MU's raw file has 14,087 rows spanning 08:00–23:00 and
`restrict_to_session` hands the engine about 6,400 of them. More than half
the data is discarded, in exactly the window that produces the losses.

One ordinary NVDA night shows what is being thrown away. Session close
129.91, then 129.46 / 130.26 / 130.44 / 131.28 through the evening, a dead
zone from 00:00 to 07:00, then 132.43 / 132.17 / 132.41 / 133.82 / 133.53
through the morning, opening at 132.67. A continuously quoted path at
8–12bp against 8.2–8.5bp in session, booked as an unavoidable jump.

Measured over 6,406 nights on the largest extended-hours names: the median
session-close-to-session-open move is 0.52% to 1.37%, of which the quoted
leg is 0.682% and the genuinely unquoted leg 0.500% — so **about 58% of the
overnight move happens while the broker is dealing**. (The two legs exceed
the total because they are medians of absolute moves that partly offset.)
Out-of-session spread runs 1.4x to 2.2x the in-session figure for the
majors.

The likely prize is exits more than entries: a position that reverses at
22:00 currently bleeds until 13:30.

**MEASURED AND CLOSED, 2026-09-01.** The owner asked for it to be tried,
with the focus on exits rather than entries — cut losses before they become
big ones. It fails three ways, and the second is the one that settles it.

*Widening the decision panel destroys the strategy.* On the extended index
the control — wider panel, dealing restricted to the regular session, which
is what production does today — returned **−33.0% at −82.6% with cost at
176.6% of gross**, against a recorded 254.9%. 56% of the out-of-session panel
is NaN and every bar-counted lookback rescales, exactly as `repository`
warns. So the panel stays as it is, and the owner's own correction is right:
the decision view must not change, only the ability to close.

*Exits-only is a bad decision, not merely an expensive one.* Screened as an
overlay on the unchanged book: for every position held into a night, walk
the quoted extended bars and close at the first one showing a loss beyond a
threshold.

    cut at  closed   gross if cut   gross saving       spread          net
      0.5%   1,936     -3,057,561     +1,148,385   -5,570,277   -4,421,892
      1.0%   1,223     -4,220,957        -15,011   -4,021,204   -4,036,215
      2.0%     477     -5,251,530     -1,045,584   -1,949,640   -2,995,224
      3.0%     238     -5,370,717     -1,164,771   -1,015,471   -2,180,242
      5.0%      51     -4,824,890       -618,944     -232,594     -851,538

Above about 1% it is worse **with execution free**. Positions down 2% at
22:00 are on average better off by the next open than if they had been
closed: the overnight move substantially mean-reverts. Only the tightest cut
helps gross at all, by 1.1M, and pays 5.6M of spread to do it.

*And in the tail it would not have helped.* The DeepSeek weekend, which is
the worst week in the record: MU's last quote was Friday 19:00 at 102.99 and
its first quote after was Monday 09:00 at 95.85, already **−6.93%**. NVDA
−9.32%, PLTR −5.67%. The gap arrived across a weekend, where no broker
quotes. Acting at the first available price would also have sold the bottom
— PLTR ran −8.87% at 10:00 and −3.26% by 14:00 — while spreads that night
were 20–39bp against 9–17bp in session, so the cost doubles exactly when the
urge to act is strongest.

This is a screening overlay and nothing was adopted from it, but no engine
work is warranted: a rule that loses at zero cost does not become profitable
when charged for. It also leaves the same conclusion the file already
reached from the other direction — stops are monotonically harmful because
they convert prospective winners into realised losers, and an overnight stop
is simply a stop with a wider spread.

Untested and deliberately left so: overnight *profit-taking*, and overnight
entries. Both are different hypotheses and neither follows from this one.

**And the book that took the hit was right, which is worth recording because
the instinct is to assume otherwise.** Asked what was held into that weekend
and whether the system chose well.

    name    side    units    notional   conf   Fri->Mon        P&L
    PLTR    long   7390.5     583,738   0.60      -3.6%    -21,026
    UBER    long   7096.6     486,647   0.37      -0.1%       -674
    SHOP    long   4798.8     516,859   0.38      -1.5%     -7,966
    NVDA    long   2696.1     307,964   0.37     -11.0%    -42,437
    AVGO    long   1229.5     240,733   0.39     -11.5%    -34,685
                                                 total    -106,788
    gross 2,135,941 = 2.56x equity, or −12.8% of the book over one weekend

Every name was in a confirmed uptrend going in — AVGO +8.5% over a
fortnight and +42.2% over three months, PLTR +17.1% and +76.1%, NVDA +4.7%
and +1.5%. A trend follower long that complex was doing exactly what it is
built to do. There was no price information about what was coming, news
predicts direction at the chance rate, and the book exited in order over the
following week: UBER Monday, SHOP Tuesday, AVGO Wednesday, NVDA and PLTR by
Friday. No panic and no doubling down.

**Weekend leverage is not the flaw either.** Over 36,619 gaps, weekend moves
are 1.08x the median weeknight move and **0.84x at the 99th percentile** —
p95 3.73% against 3.69%. Risk does not scale with the length of the closure,
because information arrives in discrete releases rather than continuously.
So 2.56x into that Friday was ordinary leverage meeting an extraordinary
weekend, and flattening into weekends is not justified by weekends being
special. That also disposes of the overnight-flattening re-measurement
flagged earlier the same day.

**The one criticism that survives is correlation.** NVDA and AVGO fell 11.0%
and 11.5% together because they are the same trade, and PLTR is adjacent:
three of five positions were one bet wearing three names. It passed every
check the project has — no name breached the 20%-of-gross concentration cap,
and `max_per_sector = 5` did not bind because the sector map files
semiconductors and software separately.

**You cannot cut losing trades, and the reason closes that question for
good.** Asked how to reliably cut losers, since they look like a drag. They
are one — 2,099 losers cost 23.6M against 2,076 winners earning 38.7M, 61%
of gross — but they are not cuttable.

    once a trip is already down at bar N
      bar   down trips   end up losing   mean final   return if held on
        1        2,015           51.1%       +3,006             +0.13%
        2        1,420           44.3%       +6,518             +0.10%
        3        1,212           41.7%       +8,377             +0.14%
        4          981           38.2%      +11,314             +0.04%

**A position that is currently down has positive expected P&L** — +3,006 at
bar one, rising to +11,314 by bar four — and a positive return from that
moment to its own exit at every bar checked. Cutting destroys value wherever
you could do it. Same conclusion the minute study reached from features.

The drag is also not where it feels. By duration: 1–2 bars loses 5.3M on
1,621 trips, 3–4 loses 1.7M, 5–7 loses 2.4M, while 8–15 earns 5.9M and 16+
earns 18.7M. The median loser is already held **two bars** — the engine cuts
as fast as it can. The 5.3M is the cost of having *opened* those trades, not
of holding them. The drag is at entry.

**And no confidence band loses money**, which retires an idea and completes a
retraction. On the decision bar:

    band          n     total P&L      mean   win rate
    0.21-0.37   836    +2,095,532    +2,507      45.8%
    0.37-0.42   835    +1,984,586    +2,377      50.9%
    0.42-0.49   835    +2,946,305    +3,529      49.3%
    0.49-0.67   835    +3,236,911    +3,877      50.5%
    0.67-1.00   835    +4,870,056    +5,832      52.0%

The top band earns 2.3x the bottom and **every band is profitable**, so there
is nothing to cut — which is why raising the entry gate costs money. The
2026-08-30 figure of "the bottom bucket loses GBP76k at 41.6%" was measured
on the fill bar; on the decision bar that bucket **earns 2.1M at 45.8%**. The
retraction was right and the corrected picture is materially different.

**Screened every per-instrument series the lake holds, used or not**, against
trip P&L on the decision bar (n=4,176, so a standard error near 0.015):

    return, previous 20 bars     +0.0844      bar range (high-low)/close  -0.0601
    bars since session open      +0.0719      spread (bp)                 -0.0443
    hour of day (UTC)            +0.0703      realised volatility         -0.0147
    return, previous bar         +0.0450      volume (tick count)         +0.0102
    return, previous 5 bars      +0.0318      price level                 -0.0028
    entry confidence             +0.0250      average pairwise corr       +0.0231

Momentum over 20 bars is the strongest thing in the lake and beats
confidence, which is consistent with the crude momentum control already
recorded at 85.2% with no losing year and still not followed up. Confidence's
reading is attenuated by construction — positions are already sized by it, so
P&L embeds it — and momentum and hour-of-day carry no such circularity.

**`confidence_sizing_strength = 0.75` is the strongest candidate found and
passes both controls.** Sizing is the only lever that acts before a trade is
known to be bad, and the sweep is monotone: 0.0 gives 128.8%, 0.5 gives
257.6%, 0.75 gives 307.6%, 1.0 gives 325.2%, 1.5 gives 346.5%.

    arm                                CAGR       H1       H2   maxDD    lev
    strength 0.5 (configured)        257.7%   235.0%   282.3%   41.9%   1.66
    exposure 1.058x, strength 0.5    272.0%   243.3%   303.3%   41.3%   1.69
    strength 0.75                    307.7%   301.2%   314.5%   44.1%   1.75

    differential   whole +35.8pp   H1 +57.9pp   H2 +11.3pp

Positive in both halves and both above the 8pp floor, with the
leverage-matched control taking only 14.3pp of the 50pp, so about 36pp
belongs to the rule. Calmar 6.15 to 6.98. **Not adopted without the owner's
decision**, because it is a live parameter and changing it restarts the
forward test. The honest caution is that the differential decays hard across
halves, +57.9pp to +11.3pp, and H2 only just clears the floor.

**Validated further on 2026-09-01, and it survives every test this project
knows how to run.** Asked whether more could be done locally before deciding.
Three tests, each able to kill it.

*Every period.* Ahead in **3 of 3 full years** — 2024 +34.5pp, 2025 +32.9pp,
2026 +15.9pp — and in 10 of 14 quarters, the four exceptions being −4.7,
−0.2, −0.2 and −8.1. The quarterly edges are small and compound into the
annual ones, which is what a real per-trade effect looks like.

*Distributions rather than point estimates*, the test that retracted two
arguments about `rebalance_threshold` in an afternoon:

    arm      ret p10   ret p50    ret p90   DD p50   DD p90
    0.50       1870%    10518%     51492%    45.0%    58.8%
    0.75       2887%    17062%     88028%    46.4%    59.9%

0.75 beats 0.50's median return on **63.5%** of resampled paths against a
50% coin flip, and **even the tenth percentile improves**, 1870% to 2887%.
Drawdown is modestly worse — p50 +1.4pp, with 56.3% of paths beyond 0.50's
median — so the gain is not free, but it is small beside the return.

*Not fitted to the universe size.* At targets 8, 10, 12 and 16 the
difference is +47.4pp, +50.0pp, +32.9pp and +42.7pp: positive everywhere and
everywhere clear of the floor.

Set beside the change refused two days earlier, which is the useful
comparison:

                            rebalance 1.0        strength 0.75
    leverage control     half was exposure     +35.8pp differential
    split-half            +19.1 then +2.6      +57.9 then +11.3
    bootstrap return              56.2%                  63.5%
    bootstrap drawdown     coin flip 48.5%     56.3%, modestly worse
    every year                  untested                 3 of 3
    universe robustness         untested                 4 of 4

What remains is irreducible rather than untested: it is one dataset, and
drawdown is genuinely a little worse.

**`confidence_sizing_floor` is inert.** 0.0, 0.10, 0.25 and 0.50 return
identical results to the decimal. With a non-negative strength and confidence
at or above the entry bar the multiplier is always at least 1.0, so the floor
can never bind. It is dead configuration, and this file's own warning about
inert arms reporting clean nulls applies to it.

**Scaling down into a gap rather than closing was also measured, and it
fails on arithmetic rather than logic.** The owner's proposal, and the
best-formed of the family: trim every position proportionally into the
weekend, restore on Monday. It is not selective, so the mean reversion that
kills every stop does not apply to it, and it is a resize rather than a
round trip, so it does not reset the time stop or the cooldown.

    weekends only, 183 gaps
      gap P&L held through          -536,405
      notional held into gaps    912,015,189
      one crossing of the spread     996,695   (10.93bp)

      scale to   loss avoided   spread paid          net
          0.50        268,203      -996,695     -728,492
          0.00        536,405    -1,993,390   -1,456,985

**The entire weekend gap loss over 3.65 years is smaller than one crossing
of the spread**, and trimming costs two. Over every gap the average loses
9.5bp of notional against 22–26bp to trim out and back. Both sides scale
linearly with the fraction, so no scale factor changes the answer; it loses
by about 2.3x throughout.

**Conditioning on a signal does not rescue it**, and the way it fails is
instructive. Ranked by the engine's own volatility estimate — the one input
here with measured power over magnitude, at +0.274 — the top decile appears
to pay: mean gap −38.24bp against 26.08bp to trim. It does not survive.

    top decile, 88 gaps: mean −38.24bp, median −16.00bp, cost 26.08bp
      worst five           −1257, −626, −600, −444, −439
      excluding the worst  −24.24bp   (now below the 26.08bp cost)
      excluding worst three −10.38bp
      gaps that lose at all      55%
      first half +60.34bp        second half −67.24bp

One observation carries it. Remove the single worst gap and the average loss
falls below the cost of trimming; only 55% of the "dangerous" decile loses
anything; and the sign reverses across halves, which is the same test that
retired `rebalance_threshold`.

**The general form, which is the useful part:** gap losses are not
distributed across identifiably risky nights, they are concentrated in a few
unforecastable events. To catch the one that matters you must pay the
premium on all eighty-eight, and the other eighty-seven do not lose enough
to cover it. That is why every member of this family fails — the automatic
pauses, the stops, the correlation cap, the overnight exit and now the
proportional trim. **The tail is rare, large and unforecastable, so any
per-gap insurance premium exceeds the average payout.**

**And the correlation thread is closed too, on the sharpest possible
grounds: the correlation was not there beforehand.** The owner's framing was
that a static map cannot express something time-varying — semis and software
are one trade sometimes and separate at others. Both halves measured off the
engine's own rolling correlations.

The description is exactly right. Semis against software runs a median 0.32
with a p10 of 0.03 and a p90 of 0.56 — sometimes unrelated, sometimes nearly
one position. And the sector split is real on average: semis correlate 0.57
with each other against 0.32 with software, a genuine 0.25 gap, so the
taxonomy is not wrong, only too slow.

But it is not actionable, and this is the part that settles it:

    pair          24 Jan   median    p90   percentile of own history
    NVDA/AVGO       0.47     0.64   0.79        21%
    NVDA/UBER       0.12     0.39   0.64        19%
    SHOP/UBER       0.26     0.46   0.70        21%
    PLTR/SHOP       0.65     0.49   0.71        83%

NVDA and AVGO — the pair that fell 11.0% and 11.5% together — sat at **0.47
against their own median of 0.64, the 21st percentile**. Two of ten pairs
were in the top fifth. A correlation cap inspecting that book on the Friday
would have called it well diversified.

A common shock does not reveal existing correlation, it creates it. Any cap
prices what was visible beforehand, and beforehand there was nothing to
price. Worse, the two available readings pointed opposite ways that day:
cross-group correlation was above its median (0.42 against 0.32) while
semis-within was below its (0.46 against 0.57), so whichever the cap was
built on it would have said the wrong thing.

The older reason still stands underneath: the sector cap was measured on
2026-08-28 to buy nothing it was credited with, a rank-matched control
ignoring sector entirely beating it 0.75 against 0.65.

**The obstacles, kept because they still apply to anyone reopening this:**

* **Mixed calendars are a known killer here.** 57 candidates have extended
  hours and 43 do not. This file already records what happened when
  instruments with different sessions were joined into one hourly panel: the
  index became the union of two calendars, the shares went NaN outside their
  own session, and every signal in the book died. That is precisely this
  shape, and it is why `restrict_to_session` exists.
* **Every figure the project holds is measured on session bars** — the
  254.9% baseline, all five parameter sweeps, the 8pp noise floor. Extending
  roughly doubles the bar count and invalidates all of it.
* **Costs are already 35% of gross**, and more bars means more decisions at
  one and a half to two times the spread.

**Losses come from gaps; gains come from trading.** Asked what happened in
the best and worst weeks, and the answer generalises. Read from the engine's
own per-bar decomposition, whose five components sum to the equity change to
the pound in every week checked.

    bucket        weeks        total       gap  intraday   spread  slippage
    worst 10%        19   -8,708,225      83%        3%      10%        3%
    worst 25%        47  -10,911,932      78%        3%      14%        5%
    best 25%         47   20,653,333      17%       94%      -8%       -3%
    best 10%         19   16,008,018      29%       80%      -7%       -2%

(The middle 50% is omitted: its total is near zero, so component shares blow
up and say nothing.) At the level of individual weeks, 45% of losing weeks
lost more to gaps than to intraday moves against only 28% of winning weeks
that gained more from gaps.

The worst week in the record makes it concrete. 25–31 January 2025, −21.0%:
gap −170,184 of a −175,296 move, while **intraday was positive at +6,815**.
During the hours the book could act it made money; the whole loss arrived
between one bar's close and the next bar's open. The best week, 10–16 May
2025 at +43.1%, was 66% gap and 40% intraday with every position long.

Three things follow.

**The tail risk is structural rather than a signal failure.** Nothing about
the entry or exit logic went wrong in the worst week. The book was hit while
it could not react.

**It supplies the missing mechanism for stops being monotonically harmful**,
which this file records as a measured fact without explaining why. A stop
cannot protect against a gap through it — the engine carries `gap_through`
on every trade row. Against gap risk a stop pays its cost and buys nothing.

**Costs bite hardest when losing.** Spread is 10–14% of the loss in bad
weeks and a −7% drag on gains in good ones, because bad weeks are
high-turnover weeks.

The same correlated cluster drives both extremes — NVDA, AVGO, MU and PLTR
held long made the best week and lost the worst — which is the strategy's
exposure rather than a defect in it.

**One open question, flagged and not acted on.** The obvious response is to
cut overnight exposure, and that was measured and rejected: flattening
before every non-trading day cost 10.3pp of CAGR for no drawdown reduction
and 275 extra round trips. But that was measured on 2026-08-29 on yfinance
bars at a flat 5bp — the superseded basis — and it was not in the
five-parameter re-measurement queue. With gaps now shown to carry 83% of
tail losses and spread charged at 2.3x the figure that rejection assumed, it
is a legitimate candidate for re-measurement. It is not obviously going to
help: gaps also supply 29% of the best decile's gains, so removing that
exposure removes both sides of it.

**Weekly, the same shape harder, and it puts a number on how long a forward
result takes to mean anything.** 190 complete weeks: 54% positive — a coin
flip — median +0.6%, quartiles −3.3% to +9.3%, middle 90% spanning −10.9% to
+19.1%, best +43.1% and worst −21.0%, mean +2.9% at a standard deviation of
10.0.

The monthly smoothing is pure aggregation rather than mean reversion.
Signal-to-noise is 0.29 weekly against 0.64 monthly, and 0.29 × √(52/12) =
0.60 — near enough the observed figure that week-to-week returns are
effectively serially independent.

Concentration is worse at this resolution: 102.7x total, 23.9x without the
best five weeks, 8.6x without the best ten, **1.8x without the best twenty**.
Ten per cent of weeks are the whole result.

    after  1 week    t = 0.29
    after  4 weeks   t = 0.58
    after 13 weeks   t = 1.05
    after 52 weeks   t = 2.11   distinguishable from zero

**About 47 weeks — eleven months — before a forward result is distinguishable
from noise.** That is the honest answer to "how are we doing" at any short
horizon, and it applies to the demo account's forward record as much as to a
backtest.

The concrete case, worth keeping because it is the causal argument against
every safety valve tested here: the longest losing run in the record is
**seven consecutive negative weeks, ending 7 February 2025**, bracketing the
−35.1% January. The year that followed returned +385.8%, the best in the
span. Stopping during that run would have missed it.

**The currency pairs now come from Capital too, and that closes the feed
switch.** They were the last input still taken from yfinance intraday,
against the standing instruction of one source of truth — and not a small
one, since they convert every price in a book of dollar instruments held in
a sterling account.

It looked like a vendor limitation for a day. The lake spells them
`GBPUSD=X`, Capital calls the same market `GBPUSD`, so every request
returned nothing and the log line — "the broker does not quote them" —
read as fact. It quotes all five, with hourly history from 2023-01-03, the
same start as the equity bars.

Measured through the engine before adopting, on the screen-gated harness:
**257.6%/−41.9% against the recorded 254.9%/−41.4%**, a 2.7pp drift inside
the 8pp floor, with the trade count unchanged at 4,178. So the switch
changes nothing measurable, which is the outcome that makes it safe rather
than the outcome that makes it interesting.

What it does improve is coverage. The yfinance `1h` pair ran 2024-08-26 to
2026-08-26 — under two years, not even reaching the start of the backtest,
and five days stale. Capital's runs 2023-01-02 to now. The runner's
`REFERENCE_FALLBACK_INTERVAL` path fired once in the old run and fires zero
times in the new one.

Two failures on the way, both recorded because the second was caused by
fixing the first badly. The pairs stopped being fetched *at all* once the
decision feed moved to `capital_1h`, because the yfinance branch was never
reached — their bars were two days stale and decaying toward the 1.0
conversion this project has already paid eleven points of drawdown for. The
first fix routed them back to yfinance so *somebody* would fetch them: right
for the symptom, wrong for the cause, and retired within the hour.

**The five parameters that predated the corrected cost model are
re-measured.** Every figure justifying them came from yfinance bars at a
flat 5bp; decisions now come from `capital_1h` and spread is charged per bar
at roughly 2.3x that. All five swept as `ExecutionConfig` settings applied
by the engine, screen-gated at target 10, one parameter varying at a time.
The baseline reproduced the recorded 254.9%/−41.4% to the decimal, which is
what licenses reading the rest.

    time_stop_days        none −58.6%/97.5% · 0.29 254.9% · 1.0 96.1% · 2.0 17.6%
    earnings_blackout     0 days 215.9%/52.5% · 1 day 254.9%/41.4% · 2 250.8% · 3 252.8%
    stops.enabled         off 254.9%/41.4% · 4 ATR 241.4% · 3 ATR 175.5% · 2 ATR 106.6%
    decayed_multiplier    1.0 263.5% · 0.75 262.4% · 0.5 254.9% · 0.25 250.8%
    rebalance_threshold   3.0 254.9%/41.4% · 1.0 276.8%/45.5% · 0.5 178.9% · 0.25 152.3%

**Four are confirmed and one is left alone on weaker grounds than before.**
The time stop is the most load-bearing parameter in the book: removing it
does not cost return, it destroys the account, with cost running to eleven
times gross profit because nothing closes a position any more. The earnings
blackout is now load-bearing on *both* counts — switching it off costs 39pp
of return and 11.1pp of drawdown — which it could not have been before,
because until 2026-08-28 it had never once executed. Stops remain
monotonically harmful, tighter strictly worse, exactly as measured under the
old cost model. The decayed-position multiplier is the flat one: every
adjacent step sits inside the 8pp floor and the whole range spans 12.7pp, so
it is close to inert on return and stays at 0.5 because nothing says to move
it, which is a weaker justification than it used to have.

**`rebalance_threshold = 1.0` is measured better and not adopted — and the
first two reasons for refusing it were both wrong.** Recorded at length
because a right answer reached the wrong way is one that reverses the next
time somebody re-derives it, which is the 2026-08-30 lesson in a new place.

*Retracted*: "the entire gain is handed back in drawdown, 41.4% to 45.5%,
and Calmar goes 6.17 to 6.08." That compared two single realisations.
Block-bootstrapping both arms puts their drawdown distributions on top of
each other — p50 45.4% against 45.0%, with 1.0's paths landing beyond the
configured arm's median **48.5% of the time, a coin flip**. The 4.1pp was
sequencing noise inside a distribution many times wider than it. The Calmar
figures are removed from the config table rather than corrected, because
they were arithmetic on that noise.

*Retracted*: "45.5% sits above `review_drawdown_fraction`." That threshold
was itself set from a single path, and is now 0.50.

**The real reason is the leverage control, which should have been run
first.** The two arms differ by *eleven round trips out of 4,179* — a large
effect from a tiny cause, which this file already defines as something to
investigate rather than believe. What actually changes is exposure: mean
leverage 1.65 to 1.69, with held names and flat bars identical.

    3.0 (off, configured)   254.9%   H1 228.3%   H2 284.1%   maxDD 41.4%
    exposure 1.023x, off    265.2%   H1 233.3%   H2 300.4%   maxDD 40.8%
    1.0 (rebalancing on)    276.7%   H1 252.5%   H2 303.0%   maxDD 45.5%

    differential            H1 +19.1pp   H2 +2.6pp   whole +11.5pp

About half the headline gain is bought with exposure, and the half belonging
to the *rule* does not survive the split: +19.1pp then +2.6pp, the second
inside the 8pp floor and indistinguishable from nothing. A first-half-only
effect is a period, not a parameter. **`rebalance_threshold` stays at 3.0.**

The exposure arm is also **not** adopted, and it is the more tempting of the
two: positive in both halves and drawing down slightly *less*. But +10.3pp
barely clears the floor, its own halves are +5.0pp and +16.3pp, and raising
leverage on a funded account because one backtest liked it by ten points is
precisely the overfitting this file exists to prevent.
`exposure_per_unit_size` stays where it is.

The general lesson, which outlives this parameter: **a difference between
two backtests is not a measurement until you know how wide the distribution
is that both were drawn from.** Two of the arguments above stood for a day
only because nobody had asked.

The old note that drift rebalancing at 0.5 "beat it in 9 of 10 out-of-sample
windows" is now **refuted rather than superseded**: at measured spreads 0.5
returns 178.9% against 254.9%. Drift rebalancing buys precision with
turnover, and turnover is precisely what got dearer.

**A harness error worth recording, because it looked like a result.** The
first version of this sweep passed the raw hundred-name candidate list as
the traded universe with no `entry_gate`. It returned −75.9% at −99.5% on
294,530 trades, and every parameter below it would have read as a rounding
error. That is the pool-100 configuration this file already records as
destructive at −78.7%; the screen's daily selection *is* the strategy, and a
sweep that omits it measures a different system. Caught by the trade count
being two orders of magnitude out, which is the "treat a surprising number
as a bug" rule doing its job. The corrected harness asserts its baseline
reproduces a recorded figure before any arm is read.

### What changed on 2026-08-30

Twelve measurements, ten of them negative, and the negatives are the more
useful half. Two things are settled, most of a day's ideas are dead, and
two leads are worth real work.

**Eligible must equal held.** The strongest result, and mechanical rather
than statistical. Damage scales monotonically with the gap between the
candidate pool and the slots available: pool 10 with no limit returns 86.4%
on 3,861 trades; pool 16 holding 10 returns 63.4% on 9,394; pool 50 holding
10 returns -53.7% on 30,118; pool 100 holding 10 returns -78.7% on 44,383.
The last arm has *zero* universe churn -- with target equal to pool size the
screen selects everything every day -- and still does seventeen times the
baseline turnover, because the limit alone rotates ten slots among a hundred
candidates as relative signal strength shifts. Every name eligible but
unheld is a candidate to rotate in, and each rotation pays a round trip.

This retires the older note that "all 49 eligible with 8 slots returned
13.6% against 7.5%". That configuration now destroys the account. The
screen's `target` is the only capacity control; `max_open_positions` stays
unset as a safety bound rather than a tuning parameter.

**There is no optimal universe size, only a robust band.** Every year wants
a different number -- 2023 peaks at 10, 2024 at 4, 2025 at 16, 2026 at 20 --
and no year's answer is inferable from the ones before it. What 8 to 12 has
is that it never loses: no losing year at any size in that band, worst year
between +8% and +15%, while 16 and above lose 23% to 40% in 2024. Choose it
for robustness, not optimality. The returns are lumpy rather than smooth: at
ten names the good years made 186.7% and 172.8% while the flat ones made
15.5% and 9.3%.

**The median position lives four hours.** Measured: median hold 4 session
bars, mean 6.2, winners 8.8 against losers 3.3, and 80.5% of trips closed
within one trading day. That single number explains most of the day's
failures. Every intervention operating at the holding horizon worked --
entry confidence, the breakout filter. Every intervention slower than the
hold failed -- regime-conditional sizing, sideways pausing, churn demotion,
cadence tuning. A label computed over a multi-day window cannot inform a
decision about the next four hours; by the time it is confident, the
position it would have governed has closed and two more have been and gone.

**Twenty per cent of trips produce all of the profit.** Trips held 8 bars or
more earn GBP528k; those held two bars or fewer lose GBP164k; the 672 in
between earn GBP11k. Win rate climbs monotonically with duration from 30.5%
to 97.7%. The strategy is a search process paying GBP164k in small losses to
find GBP528k, which is why stops are monotonically harmful -- they convert
prospective long winners into short losers -- and why "cut losses quicker"
has no room to operate: the one-bar losers already exit as fast as possible.

**Confidence predicts and is used at half strength.** On the screened path
the bottom bucket loses GBP76k at a 41.6% win rate and the top earns GBP411k
at 67.8%. **RETRACTED IN PART, 2026-08-30 (evening).** Those buckets were
built from the confidence on the *fill* bar, not the bar the decision was
made on -- ``execution_lag`` is 1, so the engine gates on the previous bar's
value and the analysis read one bar later. That is why the bottom bucket
spans 0.00-0.37 when the entry gate is 0.35, which should have been
impossible and was noticed only when the owner asked. The *ordering* is not
in doubt -- a mirror arm that cut the top bucket instead returned 51.7%
against 85.1% for cutting the bottom -- but the bucket boundaries, the
per-bucket totals and the 0.37 threshold derived from them are all one bar
out and must be re-measured before being quoted. But the middle three buckets are indistinguishable, which is why
raising the *gate* fails -- it cuts good trades with bad, +1.6pp at 0.40 and
-12pp at 0.45. **The gate stays at 0.35.** Sizing does not have that
problem: it can shrink the bottom bucket without discarding the middle. That
is the best-supported untested idea in the project.

**What was measured and rejected.** Regime-conditional universe size loses
to a constant (78.6% against 86.4%) while doing 2,400 more trades, though
the trend labels do carry information -- the rule beat its own mirror by
18.2pp. Pausing when sideways costs 3.3pp and *worsens* drawdown; the mirror
shows trending bars worth only 1.27x sideways ones, and the trade count
moves by one, so it reshuffles entry timing rather than avoiding a regime.
Mean reversion loses in every year at every threshold. Minute-resolution
features cannot inform exits: at 34,818 decision points sampled every five
minutes, every feature's worst quartile still gains between +0.32% and
+0.49% from that moment, so closing on any of them destroys value.

**The volatility multiplier is justified.** Raising it above 0.5 worsens
drawdown monotonically (-34.4% to -41.9%) and halves H2 performance.
Independently, the minute study found realised volatility to be the one
clean monotone gradient it contains -- quiet positions gain +0.779% from
here against +0.317% for volatile ones -- which is the same effect the
multiplier already prices. **Leave it at 0.50.**

**Two leads.** ~~A breakout filter on the entry bar improves return 74.4% to
76.7% and drawdown -34.4% to -31.2%, monotone across four lookbacks.~~
**RETRACTED 2026-08-30 (evening): that was measured on a harness rule the
implementation does not match.** The harness gated the first bar of a signal
run; the engine gates every entry, and returns 63.0% rather than 78.1% on
the same parameters. See ``signals/breakout.py``. What survives is a
drawdown reduction in combination with a size cut, monotone in lookback, and
that finding is itself entangled with the normalisation flaw below. And a
crude momentum signal -- written as a *control* arm for the mean-reversion
test -- returned 85.2% with no losing year, earning 115.6% and 97.9% in the
two years the trend strategy went flat. It carries 6.8x the spread cost and
none of the machinery the baseline has, so it is a lead rather than a
result, but it is the strongest thing to come out of the session.

**A normalisation flaw, found at the end of the day and not yet resolved.**
The confidence size-cut arms were normalised so that mean size over bars
with a *non-zero signal* matched the baseline. But 18% of those bars sit
below the 0.35 entry gate and can never open a position, so normalising
across them scales the bars that *can* open by about 1.12 -- the arm runs
more real exposure than the baseline it is compared against. Return and
drawdown both rising (85.1% at -35.9% against 74.4% at -34.4%) is what that
would look like. **RESOLVED, and then the resolution was itself wrong.** Four arms, all
measured, in the order they were run:

    baseline                    74.4%   -34.4%   2,500 trades
    cut <0.37, normalised       85.1%   -35.9%   2,881 trades
    cut <0.37, NOT normalised   74.4%   -28.2%   2,420 trades
    CONTROL: 1.12x, no cut      71.9%   -44.0%   3,050 trades

The un-normalised arm returning exactly the baseline looked like proof that
the whole +10.7pp was exposure, and that was written here as a retraction
before the control had run. The control refutes it: uniform 1.12x leverage
returns 71.9%, *worse* than baseline. Exposure alone does not buy the gain.

What the arms actually separate:

* **Trimming low-confidence bars**: return unchanged, drawdown -6.2pp. A
  clean risk improvement, and it costs nothing.
* **Amplifying the rest** -- which the normalisation did as a side effect --
  +10.7pp of return for +7.7pp of drawdown.
* **Amplifying everything uniformly**: -2.5pp return, +9.6pp drawdown.
  Strictly worse on both.

So the effect is *differential*: it comes from putting more into
high-confidence signals specifically, not from more exposure. Confidence
ordering does convert into money, which was the original claim.

Two things are worth keeping about how this went. The 85.1% was correct and
the reasoning behind it was not -- it was credited to selection when the
mechanism was a mixture, and a mixture nobody had separated. And the
retraction was written from an argument rather than from the control that
was already queued to test it, which is the same haste in the opposite
direction. **Neither a finding nor its retraction should be recorded ahead
of the measurement that settles it.**

The bucket boundary of 0.37 remains untrustworthy -- it came from an
analysis measured on the fill bar rather than the decision bar -- and is
being re-derived by sweeping thresholds directly.

**On method, because a third of the tests had to be re-run.** Three arms
were inert and reported clean nulls: a demotion multiplying a score that did
not yet exist, a sweep whose parameter lived on a different config object,
and mean-reversion arms sized below the hysteresis floor so nothing could
open. One test was contaminated -- correlating the early part of a trip
against a total that contained it, producing rho +0.433 and an apparent
GBP114k saving that fell to rho +0.04 when corrected. And two mirror arms
beat their treatments, meaning the hypotheses were worse than their
inversions.

The common shape is yesterday's: **a check on what went in, where the
failure was in what came out.** Assert the trade count, not the signal
count. Correlate against what remains, not against the total. Run the
mirror, and believe it when it wins.

### What changed on 2026-08-29

The day the universe started choosing itself, and a run of safeguards that
turned out not to be running.

**`universe.follow_screen` is on.** The daemon trades the screen's latest
recorded selection rather than `market.tickers`. The constraint that had
blocked this was never really about the screen: acting on the ranking meant
rewriting configuration, which is forbidden, so the answer was to read the
other way round. `market.tickers` is never written, stays the fallback, and
the selection comes from `selections.jsonl` — an observation, appended, as
the house rule requires. `universe/traded.py` is the single owner; a test
fails the build on any scheduler path reading the configured list directly.

**The screen runs daily, not monthly.** Monthly was right while the
selection was only a report — consecutive rankings correlate +0.97 to +0.99
and daily buries the drift among near-identical rows. It became an
instruction as well, and an instruction a month behind its conditions is the
worse problem. Cadence costs nothing in return (daily 74.4% against
monthly's 74.9%). Legibility is handled at the read side: every screen is
recorded and `universe history` collapses unchanged runs.

**A selection can be two days old and belong to a different book.** The
screen's target derives from `len(market.tickers)`, so narrowing the traded
list left a fresh record holding twenty names, ten of them never measured
under the current strategy. Refused when the size does not match, and
refused whole rather than truncated — the first eight of a twenty-name
ranking is not the selection the screen would have made asking for eight.

**Nine positions were stranded on the demo account.** Market detail and the
session calendar were fetched for `market.tickers` while the rows to act on
come from the shadow book, which deliberately holds departed names. So
AAPL, GOOGL, META, MSFT, ORCL, ADBE, XOM, NKE and COST sat open with no
mechanism that could ever close them, refused for "no price" every quarter
hour. The traded list says what may be *opened*; what may be *closed* is
whatever the broker says is open. Intraday ingestion covers held names too,
or the exit would have been decided on bars that stopped arriving.

**The position limit closes nothing.** `max_open_positions` was zeroing
surplus incumbents while its own comment called that letting them run. It
now bounds opening only: the book may sit above the limit and drains as
positions exit on their own terms. This matters because capacity is about
to be computed from the balance, so the limit falls whenever the account
does — and the old behaviour would have liquidated positions in a drawdown.

**Two spread stores, and the screen read the empty one.** `capital_1h` bars
are a research archive nothing on a deployment writes; `record-candidate-
spreads` had been filling `persist.spreads` beside it. The resolver now
prefers the archive and falls through to the recorded observations. That
job also ran at 03:00 UTC — 23:00 in New York — so every candidate reading
was taken with the exchange shut. Moved to 16:00 UTC *and* gated on the
market being open, because fixing the hour did not fix the day.

**Confidence predicts, and the gate is already right.** Entry confidence
separates trips monotonically across five buckets — win rate 33.6% to 67.5%,
mean P&L −£260 to +£796, rank correlation +0.25. It is a product of three
factors rather than a probability, so 0.35 sits near the 23rd percentile of
bars where a view exists. Raising it looked worth +15.5pp on a fixed
universe and is worth +1.6pp on the screened path that actually runs, where
the screen already removes what the gate would. **It stays at 0.35.** The
untested lever is confidence-weighted *sizing*, which keeps the trades
instead of discarding them.

**Universe size has a real optimum near ten**, and it is one of the few
curves this project has produced that survives its own noise floor: 52.5%
at four names rising to 86.4% at ten, then falling to 26.0% at twenty-four,
monotone in both directions and far outside the ±14.6pp that changing only
a rebalance start day can manufacture. Drawdown worsens the whole way, from
−18.5% to −58.5%. Rank *within* the selection still predicts nothing
(ranks 1–4 earned £476,774 against 5–8 at £484,668), so the screen is a
threshold rather than a gradient — it separates worth-trading from not at
around rank ten and does not order the good set.

**Hold across weekends.** Flattening before every non-trading day costs
10.3pp of CAGR (74.4% to 64.1%) for no reduction in drawdown, and forces
275 extra round trips. The return gap is inside the noise floor; the extra
spread bill is arithmetic.

**`max_spread_multiple` is `None`, so no cost gate binds.** The profile
demotion is live but withholds itself until an instrument has 25 spread
readings, which the deployment will not reach until late September.

**A recurring failure, recorded because it happened six times in one day.**
A check written by whoever made the change tends to test the change rather
than the requirement. The profile demotion measured a clean zero and read as
"free" when it had never executed; a calendar assertion was satisfied by the
wrong call site; the position limit's comment contradicted its code; three
fixtures asserted "nothing owed twice a day" while describing a monthly
cadence; a progress monitor greped only for success, so a crash looked
identical to progress; and the spread job's hour was verified while its day
was not. In every case the evidence could not distinguish success from
failure, and was read as success. Prefer functional assertions over
structural ones, and when checking a fix, check the property rather than the
edit.

### What changed on 2026-08-28

A long day of measurement. Most of it produced negative results, and those
are the more useful half — several are things that looked good enough to
ship and did not survive being pushed.

**The universe is eight names, and sector no longer constrains anything.**
`max_per_sector` is off: it was measured to buy nothing it was credited
with. Capping a sector at N names also drops the worst-ranked names in a
crowded sector, and a rank-matched control ignoring sector entirely beat
it, 0.75 against 0.65. Capping sector *weight* — which has no rank effect
to borrow — did nothing at any level. Sweeping the name count directly
gives a monotone curve peaking around eight. **Superseded 2026-08-29**:
measured over a wider range the curve peaks near *ten* and falls away
sharply past twelve; eight sat mid-slope. `max_per_sector` is also back at
five.

**The screen ranks on volatility, and refuses what it cannot afford.**
Weights moved to 0.20 liquidity / 0.70 volatility / 0.10 continuity:
volatility is the only one of the three that predicts next-month movement,
and the rank correlation is monotone in how much weight it carries (0.084
at none, 0.235 at the old 0.35, 0.336 at all of it). A cost gate
(`max_spread_multiple = 2.5`) then refuses instruments above 2.5x the
universe's own median spread, trailing 90 days and never whole-history —
INTC ran 0.85x, 3.63x, 5.02x and 1.45x across four years, so a static
figure bans a name for a period it has already left. The gate became
load-bearing when the ranking moved: ranking harder on movement pulls in
volatile names and volatile names are dear.

**Departing positions run out; they are not liquidated.** A name dropped
from the traded list keeps its signals (`app._with_held`) so it exits on
its own reversal or time stop, while `papertrade_run._open_universe` stops
it being re-entered. Shipped once reading only the confirm layer, which is
empty in this deployment — inert, and the test mocked the very source that
was empty. It reads the paper book across every cohort as well now.

**One owner for the thresholds, and the earnings blackout runs at last.**
`run_paper_pass` carried its own literals — a 1-day time stop, a 14-day
cooldown, a 2-day blackout — and was never passed the configured values, so
the shadow book ran a materially different strategy from the backtest that
justifies it. Worse, the engine's blackout had never once bitten:
`_execution_config` read earnings dates from the OS application-data
directory rather than the lake, found none, and treated that as nothing to
black out. Both fixed; the blackout is 1 day, chosen on risk grounds and
explicitly not on return, which reverses between halves of the span.

**Costs are charged as quoted.** `spread_panel` and `dealing_mask` are back
from `capital-prices-archive`. Per-bar measured spreads cost about nine
points of CAGR against the flat 5bp — not the forty-four the archived note
records, because that was measured on a universe containing INTC at 28.73bp
and SMCI at 41.61bp, both of which the cost gate now refuses.
**STALE, corrected 2026-09-25: the cost gate refuses nothing.**
`max_spread_multiple` was set back to `None` after being measured to lose
money at every threshold -- see `universe/screen.py` and the 2026-09-25
entry -- so INTC and SMCI are refused by nothing today.

**`max_open_positions` exists in the engine and nothing configures it.**
Capacity was previously a side effect of the universe size. Separating them
measured better — all 49 eligible with 8 slots returned 13.6% against 7.5%
for a monthly list of eight, ahead in both halves — but the daemon still
keys off `market.tickers`, so pointing it at all 49 is the unfinished half.
**Closed 2026-08-29**: the daemon follows the screen, and the limit now
bounds opening without ever closing a position.

**The honest baseline is 76.3%/yr at −25.8%**, on Capital session bars over
3.65 years with per-bar measured spreads, positive in both halves. Read
`memory` notes before quoting anything else: the 139.8% headline came from
yfinance's 730-day window, and Capital's bars are mid-quotes with tick-count
volume, so no volume or order-flow analysis on them means what it appears to.

**What was measured and rejected.** Recorded because each cost hours and
would otherwise be tried again: spread-timed entry (saves £2-4k of £142k —
the 30-minute open delay already banks it); longer holds and multi-week
holds (monotonically worse, and it is edge decay rather than carry); stops
of every asymmetry (worse than none, monotonically tighter-is-worse);
hysteresis and swap caps on universe turnover (the list already changes only
8.6 times a year); Form 4 insider transactions (real — purchases predict
+1.04% next session at p=0.0009 — but 12.7 events a year on this book, a
frequency mismatch no amount of collection fixes).

**Direction appears genuinely unpredictable here, and that is a finding.**
News, earnings, attention, order-flow proxies and absorption all predict
*how far* an instrument will move and none predicts *which way*. The
magnitude forecast is good — predicted-loud names move 2.18x as far as
predicted-quiet, and 44.6% of nominated top-quintile movers land there
against a 19.6% base rate. Momentum does pay conditionally, 5x better in
predicted-high-volatility names than in general and negative in the quietest
quintile — but it agrees with the engine's own direction 93.3% of the time,
so it describes the existing design rather than extending it. Nothing at
entry separates winners from losers; the edge is structural, winners running
7 bars against losers' 4 at 2.4x the size. Anything that truncates that —
stops, tighter time stops — costs more than it saves.

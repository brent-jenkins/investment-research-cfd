# Findings

What ten weeks of building and testing a short-horizon CFD strategy found,
from 2026-08-24 to 2026-11-04, plus the statistical-arbitrage and currency-carry tests
run on its archive on 2026-12-22 and 23. The short version: **the strategy had no
edge, and nothing tried in its place found one.** This file is the summary.
`CLAUDE.md` holds the full record, with every figure, every
pre-registration and every retraction, in the order they happened.

None of this is financial advice. Every trade was placed on a demo account.

---

## What was built

- **A backtesting engine** for CFDs. It models spread, slippage, overnight
  financing, FX conversion, stops and the broker's minimum deal sizes.
- **An automated dealer.** It traded a Capital.com demo account from
  2026-08-27, taking its positions from that engine's output and nothing
  else.
- **A manual-trading helper**, for a broker with no API.

The strategy was a trend follower on about a hundred US large-cap shares,
using hourly bars. Its signal combined three inputs: a 20/100-bar
moving-average crossover, a 55-bar breakout and 21-bar momentum. It opened
positions during the session and flattened everything before the close.

## The result

**The demo account went from £5,000.00 to £4,531.50.** Opening was paused
on 2026-10-01 and never resumed.

The backtest was checked against the live account before its verdict was
trusted. Over two weeks the account's engine recorded 88 entries it wanted
to make:

- 70 matched the backtest's entries exactly, by bar, name and side.
- 17 were the same trades opened late by the account.
- 1 is unexplained.
- The backtest made no entries that the live engine never intended.

On that faithful backtest, from July 2023 to September 2026, the strategy:

    lost 0.52% of equity a day (t = -7.65), in every year and both halves
    lost money BEFORE costs: gross slightly negative, costs about 0.44% a day

**The problem was not costs eating a small edge. There was no edge for
costs to eat.** A trade's direction was right about half the time, and
every round trip paid the spread: about 0.13% for these names, more at the
open.

## Seven routes to the direction of a trade, all a coin flip

Picking which names would move most worked. The busiest fifth moved about
twice as far as the quietest. Picking which way they would move never did.

| Source of direction | Sample | Result |
| --- | --- | --- |
| The engine's own inputs (crossover, breakout, momentum) | 6 months, 50 names | nothing reaches t = 1 |
| Headline sentiment, recorded live from 2026-09-27 | 475 calls | gross -0.17% a call; stopped for futility |
| Claude Haiku reading each company's own 8-K filing | 587 name-days | gross -0.04% (t -0.44) |
| Claude Sonnet given everything knowable at 10:00 New York | 300 name-days | 50.3% right |
| A model refitted every day on the last two weeks | 17,378 calls | 49.5% right; worse than the same model on shuffled labels |
| The last hour's minute bars, against the next 1-4 hours | 4,628 calls | 48-50% right at every horizon |
| Nasdaq's signed order flow, whether trades hit the bid or lifted the offer | 17,877 calls | identical to the same signs shuffled |

Each was registered in writing before its data was read: the test, the pass
mark and what each outcome would mean. Nothing was chosen after seeing a
result.

## Changing what it traded did not help either

- **Fewer names.** Losses shrank as the universe narrowed, but the book
  was never positive after costs. At five names it was still a third of
  the spread short.
- **Low, middling or high volatility.** Each band was run separately with
  15 names spread across sectors. All three lost money before costs, in
  every year.
- **Names it had been good at.** The best performers in the first half of
  the period did slightly *worse* than average in the second half (rank
  correlation -0.18).
- **Holding for days instead of hours.** This halved the cost, because a
  position held for days pays one round trip instead of one a day.
  Overnight financing added only 0.013% a session. It left the gross
  unchanged, so the result was still a loss of 0.30% a day.
- **Choosing which days to trade.** No reading known before the open
  picked out the good days: not recent performance, the VIX, market
  trendiness, dispersion or the opening move.
- **Smaller companies.** The research literature finds news signals
  strongest in small caps. On Capital, their spreads were 50-66bp a round
  trip, which closed that idea before any test.
- **Trend following on 21 other markets** (indices, commodities and
  currencies, on daily bars, 2005-2026). Before costs it showed a small
  positive, almost all of it from 2005-2015. After costs it lost money.

## Real effects that were too small to trade

- **Pre-market moves partly reverse by 10:00 New York.** This is
  statistically real (t -3.1, in both halves and net of the market's own
  move). The reversal is smaller than one round trip, and it happens in
  the hour when spreads are widest.
- **Volume and regulatory filings predict how far a share moves, never
  which way.** The same was true of every input tested.
- **Bitcoin and Ethereum trend following made about 21% a year.** On the
  twelve largest coins of January 2018, chosen before anyone knew which
  would survive, it made 1.2%. The result came from the two winners, not
  from the rule.

## After the close: statistical arbitrage, pairs and carry

Run on the archived data on 2026-12-22, each test written down before it
ran. Stat arb was the one family that never needs to know which way the
market goes, which is the thing every earlier test found unpredictable.

- **Sector-neutral residual reversal** (a share that has run ahead of its
  sector falls back). Absent on these names: -0.07% a trade before costs,
  slightly worse than the same trades with their signs shuffled. Two legs
  of spread then cost about 0.3% a trade.
- **Pairs chosen on the last year's prices.** A small lean before costs,
  never significant. On Capital's terms the financing on a seven-week hold
  cost more than the spread, and every variant lost. Changing the number of
  pairs or how they were ranked did not help. Re-choosing those settings
  every month roughly tripled the loss.
- **Twenty years of correlation pairs, at the cost of owning the shares.**
  Positive in 2006-2014, negative on balance since 2015, and never
  significant after costs. The edge the literature describes was there
  once and has gone. On CFD terms every variant lost about 1.4-1.8% a
  trade.
- **Blocking shorts.** The CFD engine run long-or-flat lost about half as
  much (0.27% a day against 0.53%), almost entirely because it traded half
  as much. It still lost money in every year. Pairs with only the laggard
  bought, which is all Trading 212 Invest allows, earned less than simply
  holding the laggard's sector.
- **Currency carry** (long the three highest-yielding major currencies
  against the three lowest, monthly, 2006-2026, run 2026-12-23). About
  1.7% a year before costs, not significant, with 2008 costing a fifth of
  the book. Capital's overnight fee, about 4% a year on each position, is
  larger than the whole interest differential: -2.6% a year net.

## If trading were free: the before-cost figure for every test

Most of these results were lost to costs, so the obvious question is
whether a cheaper broker would rescue any of them. This table answers it
from the recorded figures, with every cost set to zero. Each figure is
the test's own "gross" reading, taken from its entry in `CLAUDE.md`, and
none is re-estimated here. A t-statistic of about 2 is the usual minimum
for an effect to be distinguishable from chance.

**Losing or flat before any cost.** No broker can help these.

| Test | Before costs | t |
| --- | --- | --- |
| The CFD engine as shipped, 2023-2026 | -0.08% a day | -1.2 |
| The same, long or flat only | -0.04% a day | -0.9 |
| Holding positions for days instead of hours | -0.07% a day | not recorded |
| Fifteen names by volatility, quiet / middling / loud | -0.04 / -0.03 / +0.005% a day | -1.3 / -1.2 / +0.1 |
| A share against its sector (residual reversal) | -0.07% a trade | -0.5 |
| A model refitted daily on the last fortnight | -0.02% a call | -0.6 |
| The last hour's minute bars, next hour | -0.02% a call | -0.8 |
| Claude Sonnet 5 choosing the side of loud names | -0.01% a call | -0.1 |
| A company's own 8-K filings, read by Claude | -0.04% a call | -0.4 |
| Live headlines, 26 sessions | -0.17% a call | -0.9 |
| Nasdaq's signed order flow, first half-hour | +0.02% a call (the same signs shuffled: +0.02%) | +1.6 |

**Positive before costs, but too weak to rely on.** A free broker would
leave these looking like noise.

| Test | Before costs | t |
| --- | --- | --- |
| Pairs chosen on the last year, 2024-2026 | +0.89% a trade | +0.9 |
| The best of fifteen pair settings | +1.64% a trade | +2.3, an isolated spike among its neighbours |
| Pairs over twenty years, 10 / 20 / 40 pairs | +0.40 / +0.45 / +0.63% a trade | +1.0 / +1.3 / +2.1 |
| Trend following on 21 index, commodity and currency markets | positive | +1.1, and -0.1 since 2016 |
| Trend following on 12 coins chosen in 2018 | +1.5bp a day | +1.9 |
| Currency carry, eight major currencies | +0.14% a month | +1.1 |
| The long-only laggard of a pair, above simply holding its sector | +0.20% a trade | +0.6 |

The twenty-year pairs need one more line: their second half, from 2015,
was negative even at the cost of owning the shares (0.10% a round trip
and 0.5% a year to borrow). That is roughly what the cheapest
mainstream share broker charges, so it is the cheap-broker case,
already tested.

**Real before costs, and too small to trade even cheaply.** The
pre-market reversal is the only effect found with a convincing
t-statistic: a share's move before the open partly reverses by 10:00 New
York (t -3.1). Fading the largest fifth of those moves earns under 0.08% a
trade, before costs, in the hour when spreads are widest. It was measured
on mid-prices and never tested as a strategy.

**What a cheaper platform can and cannot change.** The cheapest retail
routes remove the costs that dominated here. Owning shares outright has
no overnight financing, borrowing large US shares to short them is
cheap, and futures carry no financing markup. But costs only decide the
result when there is something before costs to keep, and in these tests
there almost never was. The only consistently positive figure across
this project and its Trading 212 predecessor was the market's own rise,
which no strategy here improved on.

## What these tests rule out, and what they do not

**Within the data and venues available to this project, the tests found
no substantial edge, and the evidence for that is strong.** Three things
support it.

- **The tests could see a real edge.** A model that called the side of a
  share right 54% of the time would have stood out by about ten standard
  errors (the standard error on the hit rate was near 0.4 percentage
  points). Every model sat within one standard error of 50%.
- **The tests were checked to be working.** Every test was run again with
  a version that could see the answer in advance, and every one of those
  scored strongly positive. The nulls describe the market, not broken
  test equipment.
- **The same answer came by many routes.** More than thirty
  pre-registered tests covered direction, which shares to trade, time of
  day, holding period, pairs and carry. Seven separate ways of predicting
  direction all landed at a coin flip.

**What they do not cover, and why each stays open:**

1. **Smaller companies.** At Capital, shares of $300m-$2bn cost a median
   0.66% a round trip and $2-10bn cost 0.51%, which ruled them out before
   any test. A share broker would be cheaper, but a fair test needs
   company lists chosen without hindsight, which this archive lacks.
2. **Data the project never had:** consolidated order flow, options
   prices, analysts' earnings forecasts, and fundamentals recorded as they
   were known at the time.
3. **Holding for months to years** on value, momentum or quality rankings.
   Its fair test also needs a survivor-free list. The Trading 212 project's
   long-only work landed at about the index.
4. **Premiums paid for bearing a risk**, such as merger arbitrage (buying a
   takeover target and earning the gap to the offer price) or selling
   options. Currency carry was the one tested, and it failed. These are
   rewards for accepting occasional large losses, not edges. A strategy
   built on one should be judged on its worst year as well as its
   average.

**Why a substantial edge was unlikely anyway.** A lasting edge needs
information other traders lack, costs lower than theirs, or being paid
to carry a risk they avoid. A retail account using free public data has
the first two only by accident, and professional firms compete hard for
exactly that data. Any new idea should be registered and tested the same
way, not assumed to work or to fail.

## Lessons about method, which outlive the strategy

1. **A correctly implemented wrong measurement looks exactly like a right
   one.** The engine's most-used exit looked at a bar's close and then
   filled at that same bar's open. Fixing that one look-ahead took the
   headline backtest from **+467.7% a year to -47.5%**. Every figure
   produced before the fix had to be withdrawn.
2. **One engine, or two strategies.** A separate paper-trading book
   re-implemented some of the rules and left out others. For a while the
   demo account traded that book's rules, which no backtest described.
   Anything that decides a position now goes through one function.
3. **Anchor the simulator to real fills.** The backtest was trusted only
   once it reproduced the live account's own entries bar for bar. Before
   that, a harness that could not be reproduced had produced +191% a year.
   The faithful one produced -74%.
4. **Write the test down before reading the data.** Every late test here
   named its pass mark and the action for each outcome in advance. That is
   what makes a null result trustworthy rather than a thing to tune away.
5. **Hindsight is in the universe as well as in the model.** The shares
   were chosen in 2026, from companies that had already done well. That
   flatters any backtest that leans long, so it made the results here look
   better, not worse. The crypto test above shows the size of the effect.
6. **Retract a wrong figure everywhere it was written.** A withdrawn
   number that survives in a docstring is worse than no number, because
   the next reader cannot tell it from a measured one.

## The repository

The code is kept as it stood at the close, under the MIT licence, plus
the scripts for the tests above in `cfdinvest/research/statarb/`. Its 3,923
tests run offline. `CLAUDE.md` explains the system's principles and records
every finding in sequence. Each package's README explains the failure that
package exists to prevent. Nothing in the repository runs or deals any more.

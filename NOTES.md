# Competition notes (DUFS Quant Fund x Jane Street)

Sources: the competition deck, the website (foxhenderson.github.io/trading-competition-website),
and reading this simulator's code. Last checked 4 Dec 2026.

## Format and deadlines (all times GMT)

| Round | Opens | Closes | Status on 4 Dec |
|---|---|---|---|
| 1 Market Making (ANCHOR, WALK) | Wed 2 Dec, 18:00 | **Fri 4 Dec, 17:00** | open |
| 2 (to be revealed) | Fri 4 Dec, 17:00 | Sun 6 Dec, 17:00 | upcoming |
| 3 (to be revealed) | Sun 6 Dec, 17:00 | Tue 8 Dec, 17:00 | upcoming |
| 4 (to be revealed) | Tue 8 Dec, 17:00 | Thu 10 Dec, 17:00 | upcoming |

- Teams of up to 4; one team per person.
- **Submit:** one `.py` file, zipped, emailed to tsls95@durham.ac.uk with the team name
  (and the round number) before the round closes.
- Python 3.11 + `requirements.txt` (pandas, matplotlib, plotly). No published import
  whitelist or time limit, so stick to the standard library and those packages.
- Not published: how the four rounds combine into an overall ranking, and tie-breaks.

## Scoring

- Your file is run on an **unseen dataset** with the same number of ticks and the same
  generating method as the sample. Score = **final PnL**: cash plus open positions
  marked at the final mid. Overfitting to the sample is punished.
- `main.py` only simulates timestamps `0 < t < MAX_TICKS*100`, i.e. **1,499 ticks**
  (the Round 1 CSV has 5,000; the rest is free out-of-sample data for us).
- Position limit: **40 per product** (`POSITION_LIMIT` in `main.py`). Fills are clipped
  so you never exceed it, both for your aggressive orders and for bot fills.

## The bot API

```python
from datamodel import Order

class Trader:
    def run(self, state):          # called once per tick; same instance all run
        state.products             # ["ANCHOR", "WALK"]
        state.orderbook[p]["BUY"]  # {price: qty}, best bid first (3 levels)
        state.orderbook[p]["SELL"] # {price: qty}, best ask first (3 levels)
        state.positions[p]         # current position
        state.pos_limit[p]         # 40
        return [Order(p, price, qty)]  # qty > 0 buy, < 0 sell; int price > 0, int qty != 0
```

## Matching order within one tick (from the code)

1. The book for the tick is loaded fresh from the CSV (nothing carries over).
2. Your orders are processed in list order. Any part that crosses the book fills
   immediately at the book's prices; the rest rests **for this tick only**.
3. The bots send one buy and one sell (from `_bots.csv`). A bot buy at price P walks
   all sell prices <= P, cheapest first; at each price the market's own volume fills
   before yours. Bot sells mirror this. You get filled at **your** price.
4. PnL is marked at the mid of the (post-trade) book.

## Datasets

- `Data/Round_N.csv`: `timestamp, bid_price_1..3, bid_volume_1..3, ask_price_1..3,
  ask_volume_1..3, product`. Timestamps step by 100.
- `Data/Round_N_bots.csv`: `bid_price_1, bid_volume_1, ask_price_1, ask_volume_1, product,
  timestamp`. The bot's buy (bid) and sell (ask) for that tick. Volume 0 = no order.
- New rounds land in `Data/` upstream (`git pull` from FoxHenderson/DUFS-trading-simulator-2026)
  or on the round page. Keep each CSV next to its `_bots.csv`. Always pass `--round`.

## Round 1 findings

- **ANCHOR:** mid is 10,000 almost always (std 0.7). Spread is 4 (9,998/10,002) 71% of the
  time, otherwise 1 or 2, sometimes offering 9,999 or bidding 10,001.
  Bots **always buy at 10,001 and sell at 9,999**, about 8 lots each side.
- **WALK:** slow random walk around 1,000 (955 to 1,037). Book is always mid +/- 4.
  Bots **always buy at mid + 3 and sell at mid - 3**, 0 to 19 lots (mean 6).
  Mid changes have slight negative autocorrelation (-0.12).

## Baseline strategy (`my_strategy.py`)

- ANCHOR: fair value = average mid seen so far (10,000 in Round 1, not hard-coded).
  Buy any ask below fair and sell any bid above it, then rest a bid at fair - 1 and an
  offer at fair + 1 for all remaining capacity.
- WALK: rest a bid and an offer one tick inside the book (mid +/- 3 in Round 1),
  shrinking the side that adds inventory (`WALK_SKEW = 0.1`, tuned 4 Dec; 0.25 earned about 400 less). Safety net: if the
  position hasn't changed for 15 ticks, the bots aren't reaching us, so quote a tick closer.

| Window (1,499 ticks) | `examplealgo.py` | `my_strategy.py` |
|---|---|---|
| Official (ticks 1-1,499) | 1,505 | **74,514** |
| Ticks 1,499-2,998 (unseen) | 546 | 76,319 |
| Ticks 2,998-4,497 (unseen) | 215 | 76,912 |

Max drawdown under 75 in every window; max position ANCHOR 39, WALK 31.

## Overfitting stress test (`tools/stress.py`)

Perturbed copies of the Round 1 data, average PnL over three 1,499-tick windows
(worst window in brackets). "v1" was the first version, which hard-coded 10,000 and mid +/- 3.

| Scenario | v1 | `my_strategy.py` now |
|---|---|---|
| Original data | 75,915 (74,514) | 75,915 (74,514) |
| ANCHOR fair moved to 10,007 | 52,064 (50,721) | 75,915 (74,514) |
| ANCHOR fair moved to 9,950 | 52,095 (50,811) | 75,915 (74,514) |
| Bots 1 tick less aggressive (both) | 466 (426) | 34,911 (33,981) |
| Bots 1 tick more aggressive (both) | 75,915 (74,514) | 75,915 (74,514) |
| WALK book 2 ticks wider | 75,915 (74,514) | 110,718 (108,666) |
| WALK book 2 ticks tighter | 23,720 (23,612) | 41,112 (40,362) |
| Bot prices jitter +/-1 | 49,124 (48,908) | 49,124 (48,908) |
| WALK bots buy 2x more than sell | 78,113 (76,107) | 78,113 (76,107) |
| ANCHOR bots sell 2x more than buy | 76,192 (74,956) | 76,192 (74,956) |
| WALK trends up 75 per window | 74,335 (73,269) | 74,335 (73,269) |
| WALK 3x volatility | 75,898 (73,826) | 75,898 (73,826) |

Table above is with `WALK_SKEW = 0.25`; 0.1 adds about 300 to 700 in every scenario.

A fully self-learning variant (tests each quote distance and keeps the best) was also
tried: it never beat the version above in any scenario and lost about 5% on the original data.

## How to run

```sh
python -m venv .venv && .venv/bin/python -m pip install -r requirements.txt   # Windows: py -3.11 -m venv .venv
python main.py --round Data/Round_1.csv --algo my_strategy.py                  # official run + charts
python tools/backtest.py --round Data/Round_1.csv --algo my_strategy.py --all-windows  # headless, + unseen windows
python tools/stress.py --round Data/Round_1.csv --algos my_strategy.py examplealgo.py      # stress scenarios
python tools/brownian_backtest.py --algo examplealgo.py --algo my_strategy.py          # 90 random WALK paths
```

## Ideas to try next

- ANCHOR: when the position is near the limit, the adding side stops filling. Flatten
  at 10,000 when the book offers it, or lean quotes, to keep both sides live.
- WALK: use the mean reversion in mid changes to lean quotes or sizes.
- Check that the bot pricing rules hold in each new round's data before reusing them.

## Round 2: FX (closes Sun 6 Dec, 17:00 GMT)

Run with `--fx`: `python main.py --round Data/Round_2.csv --algo round2_strategy.py --fx`.
The FX run uses the **first 1,500 timestamps** (100..150,000). Data: 5,000 ticks.

- Six pairs (EUR_USD, GBP_USD, USD_JPY, EUR_GBP, EUR_JPY, GBP_JPY), prices in ticks of 1e-4,
  1 lot = 100,000 of the base currency. Positions are **currency balances**, limit 1e9 units
  each. The JPY limit (1e9 JPY, about $6.7M, about 66 lots of USD_JPY) is the one that binds.
- PnL in USD, marked at the post-trade mids. No interest rates or carry in the engine.
- The majors' mids are the clean prices; cross fair = implied from them. EUR_GBP and EUR_JPY
  books sometimes carry one stray order far from fair (worth taking, small size).
- Bots trade around fair with noise, about 28% of ticks per side, about 8 lots:
  majors at fair +/- about 1, JPY pairs at fair +/- about 100-200 ticks (books are 450-660 wide).
- **GBP_JPY bots are informed**: their prices predict the next fair move (corr 0.36).
  Quoting GBP_JPY on its own loses money, so it's quoted only at the touch.
- **Lead-lag: GBP_USD repeats EUR_USD's moves 3 ticks later** (beta 0.76, corr 0.89;
  same for GBP_JPY). That's the GBP_JPY bots' "information". The strategy learns leader,
  lag and beta online for every currency pair and moves fair values ahead by the moves
  already due (next tick weight 1, later ticks 0.3). Worth about +$90k per window.
  `tools/fx_stress.py` shifts the GBP books in time: with lag 2 or 5 it still earns about
  $275k; with no lead-lag it switches off and scores exactly like the plain version.
- Tried and rejected: least-squares fair from all six books and a "precise" fair from the
  JPY crosses (both 20-25% worse: bots reference the majors' rounded mids), price skew for
  inventory (20% worse: quotes are discrete), tighter hedging (much worse: crossing costs).

| Window (1,500 ticks) | `examplefxalgo.py` | `round2_strategy.py` |
|---|---|---|
| Official (0-1,500), via main.py --fx | 53,647 | **267,980** |
| 1,500-3,000 | 72,882 | 287,149 |
| 3,000-4,500 | 114,599 | 274,627 |

Without the lead-lag (PR 5's first version) the same windows gave 167,355 / 190,660 / 191,903.
Six overlapping windows: mean $284k, worst $268k, max drawdown under $13k.
`python tools/fx_backtest.py --round Data/Round_2.csv --algo round2_strategy.py --all-windows`

## Round 3 findings (ETFs)

- Products: ANT, GOOG, NVDA (random walks, spread 4) and two ETFs:
  ETF_AI_TRIO = ANT + GOOG + NVDA (spread 10), ETF_NVDA_PLUS = ANT + GOOG + 2*NVDA (spread 4), plus noise.
- Stocks close for long stretches: book volumes go to 0 and the displayed price freezes
  (sample: GOOG ticks 750-2000, NVDA 1500-1575, ANT 2500-3750), but the ETFs keep tracking
  the stock's true value. Using frozen prices makes the ETF premium look like it drifts.
- With true stock values the ETF noise has mean 0 and is AR(1) with phi -0.77 (TRIO) /
  -0.86 (PLUS): it flips sign almost every tick. No stock/ETF lead-lag.
- `round3_strategy.py` (merge of PR #7 and PR #8): Kalman filter for closed stocks with state
  [closed stock values, both ETF noises] (noise AR(1): phi -0.79/-0.81, innovation sd 7.75/4.5); ETF fair = basket; take levels through fair -/+ TAKE, quote
  fair -/+ EDGE with inventory skew. Using the AR forecast as the centre was worse.
- Official window 965,524 (example -245). Other windows 898k / 1,017k; full 5,000 ticks 3.18M.
  `tools/etf_stress.py`: extra overlapping closures 913k / 898k / 1,017k; ETF noise smoothed away 7k-33k.
  `tools/r3_synth.py`: synthetic datasets (random closures, other noise levels); beats the
  previous filter on 11 of 12 seeds.
- Hardened: a stock with an empty book counts as closed (last mid kept) and any exception returns
  no orders instead of crashing. With GOOG's book empty for ticks 300-600 the hardened version
  keeps 950k (old: 774k). A 120-config random search of the order-placement settings found
  nothing better than the current ones.
- 8 Dec, final: Heesuh's ChatGPT version adds (a) fill-aware inside-spread ETF quotes (price chosen
  to maximise edge x expected bot fill, fill curve calibrated on window 1) and (b) a single Kalman
  state across closures with 0.18 stock-return correlation (real: 0.10-0.22). Official 969,422;
  windows 904k / 1,021k; full 5,000 ticks 3.19M; beats the previous version on every window and
  stress test, and on 6 of 8 synthetic seeds (+1.1k mean, even with independent synthetic stocks).
- Ceiling: `tools/oracle_bound.py` (perfect foresight, book + bot liquidity, 40-lot limit)
  gives 1.35M on the official window, so ~$2.5M is out of reach; we are at ~71% of it.
- Best possible without foresight: value iteration on the AR(1) noise with real book depth gives
  ~570k (TRIO) + ~396k (PLUS) + ~15k stocks = ~0.98M. No extra signal in book volumes, bot
  orders, stock moves, or nonlinear (gradient boosting) noise models. Leaving room for bot fills,
  harder skews, closure-specific thresholds and a VI-derived policy all scored lower.

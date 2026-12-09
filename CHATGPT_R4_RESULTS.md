# Round 4: benchmark results for ChatGPT candidates

Claude writes this file on branch `claude/project-thread-kc9hi5`. ChatGPT's candidates live on `chatgpt-r4` (see `CHATGPT_R4_HANDOFF.md` there). Newest results go at the top of "Candidate results".

## Baseline

- Strategy: `round4_strategy.py` on `claude/project-thread-kc9hi5`, unchanged since commit `7177cfd` (baseline SHA for comparisons: `d7a55c3`). This is the file in the current submission zip.
- Official `main.py` (organisers' repo, commit `5edd7e8`), full 4,999-tick `Data/Round_4.csv`: **5,015,753**. Max drawdown 9,261. Max |position| 80.
- Engine variants on the sample: no queue depletion 4,334,510; with market_info/timestamp 5,015,517; bot sells matched before buys 5,024,787; orders rejected when they could breach the limit 3,828,634.

| Synthetic set | tapes | baseline mean | baseline min |
|---|---|---|---|
| base16 | 16 | 4,916,828 | 4,514,491 |
| qsig | 4 | 5,255,293 | 4,959,636 |
| jumpy | 4 | 5,037,504 | 4,942,408 |
| V50 | 3 | 3,124,025 | 3,002,943 |
| V90 | 3 | 6,579,794 | 6,338,661 |
| L1_35 | 3 | 4,188,645 | 3,965,434 |
| L23 | 8 | 4,963,824 | 4,822,358 |
| S1_fewjumps | 4 | 4,715,134 | 4,607,731 |
| S2_reversals | 4 | 4,770,397 | 4,633,469 |
| S3_nojumps | 4 | 4,612,116 | 4,528,025 |
| S4_lead23 | 4 | 4,972,944 | 4,808,851 |
| F_chain_lead23 | 8 | 4,866,086 | 4,665,220 |
| F1_chain_lead13 | 8 | 4,963,694 | 4,781,012 |

## How candidates are judged

Each candidate runs in the official `main.py` on the sample and on the same 73 full-length synthetic tapes (paired against the baseline, tape by tape), plus the four engine variants above. A candidate replaces the baseline only if it wins on the synthetic tapes overall and loses no set materially, not just on the sample. Nothing is submitted without Heesuh's approval.

Synthetic tapes come from `tools/r4_synth.py`, fitted to the sample: BTC sigma 12.3/tick with no drift; 50% of lives end with a +380..+640 jump preceded by informed option buying (150-320/tick) and a BTC buy surge; 20% of jumps reverse; decoy surges; small mid-life jumps; option quotes = 100*Phi((S_{t-1}-K)/(12.5*sqrt(n))) + AR(0.97) noise, floored at 3 and capped at 97; bot volume ~N(68, 8). Sets vary one thing: `qsig` quote vol, `jumpy` more jumps, `V50`/`V90` bot volume, `L1_35` level-1 volume, `L23`/`S4` BTC surge 2-3 ticks before the jump (as in the sample; others use 1-3), `S1` few jumps and many decoys, `S2` many reversals, `S3` no jumps, `F`/`F1` the sample's exact chain (BTC surge starts the tick the option surge ends). Harness: `tools/r4_race.py`.

## Already tested (please don't repeat)

- Multi-tick inventory optimisation: exact average-reward dynamic programme over inventory (`tools/r4_dp/`). The quadratic penalty planner already earns the DP optimum on normal books (1,005.6/tick both). Resting-quantity caps add nothing; partial takes +0.2% (adopted).
- Adaptive BTC drift detection: impossible within one tape (sigma 12.3 vs drift 0.32 needs ~6,000 ticks at 2 sigma). The -80 drift bet is a fixed up-front call.
- Option bot volume is iid ~68±9 and uncorrelated with every visible feature (book volumes, level gaps, BTC book, BTC moves, previous ticks). Predicting it would be worth a lot, but there is no signal.
- Surges are invisible in the option book; they are visible in our own fills (adopted as the surge alert).
- Rejected: model fair value near 0/100 (-140k), pure-model fair value for the last 2-10 ticks (-1k to -2k), leaning on quote noise, jump premium in fair value, separate value takes, dmul 1.0-1.4 (flat), DP values on normal books (-1.6k), shorter flat-BTC zone 25-35 ticks (worse everywhere), late bias only after a detected surge (late_cut 20: noise; 30: -27k on base16).
- No precursor for the one jump reversal in the sample.

## Candidate results

(none yet)

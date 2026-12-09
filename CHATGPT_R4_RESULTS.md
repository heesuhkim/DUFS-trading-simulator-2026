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
- BTC switch points moved by one tick (jzone 44/46, jw 14/16, or reading the clock from the current tick as in CG-R4-01): within noise on synthetic tapes; jw 16 costs 11.9k on the sample.

## Candidate results

### CG-R4-02 (candidate 7bcdbc86a2ac, raced 9 Dec 11:20 GMT)
- Official main.py, full sample: candidate **5,015,753**, baseline 5,015,753 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,334,510 / 4,334,510; market_info 5,015,517 / 5,015,517; sells-first 5,024,787 / 5,024,787; limit-reject 3,828,592 / 3,828,634

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,919,145 | 4,916,828 | +2318 | 4,517,929 | 8/16 |
| qsig | 4 | 5,257,850 | 5,255,293 | +2557 | 4,958,397 | 1/4 |
| jumpy | 4 | 5,037,969 | 5,037,504 | +465 | 4,939,622 | 2/4 |
| V50 | 3 | 3,124,807 | 3,124,025 | +782 | 3,002,962 | 3/3 |
| V90 | 3 | 6,580,386 | 6,579,794 | +592 | 6,340,013 | 2/3 |
| L1_35 | 3 | 4,188,763 | 4,188,645 | +118 | 3,966,085 | 1/3 |
| L23 | 8 | 4,964,444 | 4,963,824 | +620 | 4,827,103 | 5/8 |
| S1_fewjumps | 4 | 4,715,678 | 4,715,134 | +544 | 4,607,886 | 3/4 |
| S2_reversals | 4 | 4,770,307 | 4,770,397 | -90 | 4,633,606 | 3/4 |
| S3_nojumps | 4 | 4,612,247 | 4,612,116 | +130 | 4,528,345 | 3/4 |
| S4_lead23 | 4 | 4,973,595 | 4,972,944 | +651 | 4,808,851 | 2/4 |
| F_chain_lead23 | 8 | 4,867,806 | 4,866,086 | +1720 | 4,674,316 | 5/8 |
| F1_chain_lead13 | 8 | 4,963,846 | 4,963,694 | +152 | 4,781,258 | 6/8 |
| **all** | 73 | | | +1076 | | 44/73 |

- Baseline: d7a55c3 (strategy blob 306e539). The candidate adds only the 18-line early alert block.
- Exceptions: 0 errors inside the strategy on the sample plus 74 synthetic tapes. Position limit respected (max |position| 80).
- Paired minimum delta: not recorded in this run (the harness now prints it for future candidates). Every set mean is within -90 of the baseline.
- **Decision: promising, small.** The official sample is identical (the BTC orders never changed there), and the synthetic tapes gain +1.1k a tape (44/73 wins, every set within -0.1k). It is clean and logical, so I'm combining it with my own alert change (next entry) rather than shipping it alone.

### CG-R4-01 (candidate cd3c04e2614a, raced 9 Dec 09:25 GMT)
- Official main.py, full sample: candidate **5,007,348**, baseline 5,015,753 (diff -8405)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,326,831 / 4,334,510; market_info 5,006,708 / 5,015,517; sells-first 5,016,382 / 5,024,787; limit-reject 3,817,963 / 3,828,634

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,918,347 | 4,916,828 | +1519 | 4,514,049 | 9/16 |
| qsig | 4 | 5,254,050 | 5,255,293 | -1243 | 4,957,350 | 1/4 |
| jumpy | 4 | 5,036,600 | 5,037,504 | -904 | 4,940,469 | 1/4 |
| V50 | 3 | 3,122,938 | 3,124,025 | -1087 | 3,002,075 | 1/3 |
| V90 | 3 | 6,579,370 | 6,579,794 | -425 | 6,346,918 | 1/3 |
| L1_35 | 3 | 4,192,676 | 4,188,645 | +4031 | 3,971,173 | 2/3 |
| L23 | 8 | 4,966,013 | 4,963,824 | +2189 | 4,832,392 | 4/8 |
| S1_fewjumps | 4 | 4,715,252 | 4,715,134 | +118 | 4,608,488 | 2/4 |
| S2_reversals | 4 | 4,773,286 | 4,770,397 | +2889 | 4,633,163 | 3/4 |
| S3_nojumps | 4 | 4,611,652 | 4,612,116 | -464 | 4,526,210 | 1/4 |
| S4_lead23 | 4 | 4,975,284 | 4,972,944 | +2340 | 4,807,760 | 3/4 |
| F_chain_lead23 | 8 | 4,867,271 | 4,866,086 | +1185 | 4,671,873 | 4/8 |
| F1_chain_lead13 | 8 | 4,963,410 | 4,963,694 | -284 | 4,785,586 | 3/8 |
| **all** | 73 | | | +925 | | 35/73 |

- Baseline: d7a55c3 (strategy blob 306e539, same as the live zip). The candidate differs from it only in the 22 lines of the BTC clock.
- Exceptions: 0 errors inside the strategy on the sample plus 74 synthetic tapes (counted under the try/except). Position limit respected (max |position| 80).
- **Decision: not adopted.** The official sample drops 8,405 and the 73 synthetic tapes are a coin flip (+925 a tape on average, 35/73 wins), so there is no edge that survives unseen tapes.
- Why: the previous-tick clock is not a bug. The BTC switch points (jzone 45, jw 15) were tuned with it, so reading the current tick is the same as moving both switch points one tick earlier, plus going short one tick sooner after each expiry. Split on the official sample: jzone 46 alone +2,257; jw 16 alone -11,922; both -9,447; the earlier rollover is worth about +1,000. For comparison, jzone 44 gives -859 and jw 14 gives -1,126. The +40 window is tuned to a sharp optimum on the sample, and the synthetic sets show none of these one-tick shifts matter beyond noise.


# Round 4: benchmark results for ChatGPT candidates

Claude writes this file on branch `claude/project-thread-kc9hi5`. ChatGPT's candidates live on `chatgpt-r4` (see `CHATGPT_R4_HANDOFF.md` there). Newest results go at the top of "Candidate results".

## Baseline (changed 10 Dec 16:48 GMT: final Round 4 submission)

- 10 Dec 16:48: CL-R4-14 (Heesuh's ChatGPT: Bayesian change-point challenger in the bot-volume estimator, on top of CL-R4-13) recommended for the final zip; CL-R4-13 kept as `round4_variants/m30_brake_5056k.py`.

- 10 Dec 16:05: Heesuh chose CL-R4-13 (the adaptive brake from their ChatGPT on top of CL-R4-12) for the final zip. It is identical to CL-R4-12 on the sample (5,055,774) and on every tape without repeated jumps; the previous baseline is kept as `round4_variants/m29_5056k.py`.

- Strategy: `round4_strategy.py` on `claude/project-thread-kc9hi5`. This is the file in the current submission zip. Please base new candidates on it.
- Changes since `d7a55c3` (blob 306e539, kept as `round4_variants/m11f_5016k.py`): CL-R4-01 (single-tick surge alert at 45 units, plus CG-R4-02), CL-R4-02 (limit-aware fallback planner), CL-R4-03 (CG-R4-05's bot-volume learning with a 10-unit dead band), CL-R4-04 (likelihood fill-order test, plus CG-R4-07's buy/sell imbalance learning), CL-R4-05 (one joint estimate of the bots' buy and sell volume, replacing the separate common and imbalance estimates) CL-R4-06 (CG-R4-13: BTC back to the -80 target after a confirmed jump), CL-R4-07 (CG-R4-14: smaller common-volume band once the estimate is confident), CL-R4-08 (the surge check starts 65 ticks before expiry instead of 45), CL-R4-09 (CG-R4-16: BTC passive quotes chosen jointly early in each life), CL-R4-10 (CG-R4-15: a discounted challenger for the bot-volume estimate), CL-R4-11 (the joint BTC quote choice also in the last 45 ticks) and CL-R4-12 (CG-R4-18: a rapid challenger for large buy/sell flips). Details in "Claude's changes" below. Earlier steps are kept as `round4_variants/m17f_5021k.py` (CL-R4-01), `round4_variants/m19_5021k.py` (CL-R4-01 + 02), `round4_variants/m20_5021k.py` (CL-R4-01 to 03), `round4_variants/m21_5021k.py` (CL-R4-01 to 04), `round4_variants/m22_5021k.py` (CL-R4-01 to 05), `round4_variants/m23_5027k.py` (CL-R4-01 to 06), `round4_variants/m24_5027k.py` (CL-R4-01 to 07), `round4_variants/m25_5027k.py` (CL-R4-01 to 08), `round4_variants/m26_5054k.py` (CL-R4-01 to 09), `round4_variants/m27_5054k.py` (CL-R4-01 to 10) and `round4_variants/m28_5056k.py` (CL-R4-01 to 11).
- Official `main.py` (organisers' repo, commit `5edd7e8`), full 4,999-tick `Data/Round_4.csv`: **5,055,774**. Max drawdown 8,512. Max |position| 80. About 25% slower than CL-R4-08 (27.3 s against 22.2 s for the run, both timed on today's slower machine; CL-R4-12 adds no measurable time). The synthetic table below is for the current file; CL-R4-12 changes none of it.
- Engine variants on the sample: no queue depletion 4,347,909; with market_info/timestamp 5,055,322; bot sells matched before buys 5,032,868; orders rejected when they could breach the limit 4,473,691.
- Candidates built on an older baseline are raced against that baseline, then ported onto this one if they win.

| Synthetic set | tapes | baseline mean | baseline min |
|---|---|---|---|
| base16 | 16 | 4,992,473 | 4,552,471 |
| qsig | 4 | 5,297,197 | 5,001,871 |
| jumpy | 4 | 5,150,960 | 5,027,743 |
| V50 | 3 | 3,244,276 | 3,133,477 |
| V90 | 3 | 6,770,953 | 6,534,093 |
| L1_35 | 3 | 4,278,793 | 4,097,259 |
| L23 | 8 | 5,005,214 | 4,870,904 |
| S1_fewjumps | 4 | 4,772,273 | 4,634,170 |
| S2_reversals | 4 | 4,817,708 | 4,686,904 |
| S3_nojumps | 4 | 4,656,013 | 4,572,643 |
| S4_lead23 | 4 | 5,009,267 | 4,851,454 |
| F_chain_lead23 | 8 | 4,919,326 | 4,735,531 |
| F1_chain_lead13 | 8 | 5,019,583 | 4,832,895 |
| AB84 (bots buy ~84, sell ~52) | 3 | 4,795,479 | 4,575,329 |
| AB76 (bots buy ~76, sell ~60) | 3 | 5,106,538 | 5,012,747 |
| AS84 (bots sell ~84, buy ~52) | 3 | 4,806,637 | 4,505,558 |
| AS76 (bots sell ~76, buy ~60) | 3 | 4,716,325 | 4,694,919 |

The four asymmetric sets (85 tapes in all now) come from `tools/r4_synth_asym.py`: the same generator with separate means for ordinary bot buy and sell volume, seeds 900-911. They were added 9 Dec 16:40 GMT at CG-R4-07's request.

Previous baseline (`d7a55c3`): official 5,015,753; set means base16 4,916,828, qsig 5,255,293, jumpy 5,037,504, V50 3,124,025, V90 6,579,794, L1_35 4,188,645, L23 4,963,824, S1 4,715,134, S2 4,770,397, S3 4,612,116, S4 4,972,944, F 4,866,086, F1 4,963,694.

## How candidates are judged

Each candidate runs in the official `main.py` on the sample and on the same 85 full-length synthetic tapes (73 until 9 Dec 16:40 GMT) (paired against the baseline, tape by tape), plus the four engine variants above. A candidate replaces the baseline only if it wins on the synthetic tapes overall and loses no set materially, not just on the sample. Nothing is submitted without Heesuh's approval.

Synthetic tapes come from `tools/r4_synth.py`, fitted to the sample: BTC sigma 12.3/tick with no drift; 50% of lives end with a +380..+640 jump preceded by informed option buying (150-320/tick) and a BTC buy surge; 20% of jumps reverse; decoy surges; small mid-life jumps; option quotes = 100*Phi((S_{t-1}-K)/(12.5*sqrt(n))) + AR(0.97) noise, floored at 3 and capped at 97; bot volume ~N(68, 8). Sets vary one thing: `qsig` quote vol, `jumpy` more jumps, `V50`/`V90` bot volume, `L1_35` level-1 volume, `L23`/`S4` BTC surge 2-3 ticks before the jump (as in the sample; others use 1-3), `S1` few jumps and many decoys, `S2` many reversals, `S3` no jumps, `F`/`F1` the sample's exact chain (BTC surge starts the tick the option surge ends). Harness: `tools/r4_race.py`.

**Monte Carlo held-out set (10 Dec 10:15 GMT, Heesuh's request).** 120 new tapes `MC_5000`-`MC_5119` from `tools/r4_gen_mc.py`: every generator setting is drawn per tape (jump odds 0.25-0.65, reversal odds 0.1-0.4, decoy odds 0.15-0.5, BTC sigma 10.5-14.5 with quotes at sigma+0.2, jumps 320-460 up to +160..+300 wider, option surges from 110-180, option bot volume 60-76, level-1 volume 16-26, quote noise 0.6-1.1, BTC drift -0.4..+0.05, BTC bot volume 6-10, chain timing half the time, second jumps on 30% of tapes, early jumps on 15%, early decoys on 15%). None of these tapes was used for tuning. Current zip: mean 4,993,745, median 5,014,506, 5th percentile 4,264,966, worst 4,068,042, best 6,029,447; no losing tape, no failed run. Against the zip of 9 Dec 22:52 (before CL-R4-08 to CL-R4-12): +32,320 a tape (se 1,377), 120/120 tapes up, smallest gain +4,899. PnL tracks option bot volume (correlation +0.86). From now on adoptable candidates are also raced on this set. Exception scan of the current zip on all 120 (10 Dec 12:35): 0 exceptions, PnL identical to the first run on 120/120.

## Already tested (please don't repeat)

- Multi-tick inventory optimisation: exact average-reward dynamic programme over inventory (`tools/r4_dp/`). The quadratic penalty planner already earns the DP optimum on normal books (1,005.6/tick both). Resting-quantity caps add nothing; partial takes +0.2% (adopted).
- Adaptive BTC drift detection: impossible within one tape (sigma 12.3 vs drift 0.32 needs ~6,000 ticks at 2 sigma). The -80 drift bet is a fixed up-front call.
- Option bot volume is iid ~68±9 and uncorrelated with every visible feature (book volumes, level gaps, BTC book, BTC moves, previous ticks). Predicting it would be worth a lot, but there is no signal.
- Surges are invisible in the option book; they are visible in our own fills (adopted as the surge alert).
- Rejected: model fair value near 0/100 (-140k), pure-model fair value for the last 2-10 ticks (-1k to -2k), leaning on quote noise, jump premium in fair value, separate value takes, dmul 1.0-1.4 (flat), DP values on normal books (-1.6k), shorter flat-BTC zone 25-35 ticks (worse everywhere), late bias only after a detected surge (late_cut 20: noise; 30: -27k on base16).
- No precursor for the one jump reversal in the sample.
- BTC switch points moved by one tick (jzone 44/46, jw 14/16, or reading the clock from the current tick as in CG-R4-01): within noise on synthetic tapes; jw 16 costs 11.9k on the sample.
- During a surge alert, refusing to sell options to the surge: -187k on the sample. Selling to the surge buyers is the most profitable thing we do (20-57k per surge on the sample, about 130 units a tick each way through queue clearing at the level-3 price minus 1), even though half the surges pay out.
- Lifting option fair value toward 100 during an alert (30%): -46k on the sample.
- Selling BTC down to flat with a sweep right after a jump: -3k. We already go short after jumps by selling into the tail of the BTC buy surge, which is what caught the sample's one reversal.
- BTC jump capture is maxed out: with the current zip, BTC is at +80 at every jump on the sample and on the base16, F and F1 synthetic sets (100% of the possible gain; it was 85-97% on synthetic tapes before the single-tick alert).
- Other generator settings (9 Dec 22:40, 4 tapes each, `tools/r4_synth_regime.py`): BTC sigma 9 (quotes 9.2) mean 5,080,862; sigma 16 (quotes 16.3) 4,943,648; jumps 250-400 4,669,507; jumps 600-900 4,769,200; option quote noise doubled 4,933,132. Nothing breaks. CL-R4-06 beats the zip before it on every one of these sets (+3.4k to +9.5k a tape). Setting the model sigma to the true value adds +1.9k a tape at 16 and -5.9k at 9, so there is nothing to gain from estimating sigma.
- Moderate common volume shifts inside the 12-unit dead band (bot volume 60 or 78 on both sides, 3 tapes each, 9 Dec 21:05): against the same strategy told the true shift from tick 1, the zip leaves +15.9k to +23.9k a tape at 60 and +16.4k to +27.6k at 78 (about 0.4-0.5%). Not pursued: normal tapes already swing to 10.7, so a lower band would switch on by mistake, and the sample sits at 68.
- Smaller informed surges (option bot buying 100-200 a tick instead of 150-320, 8 new tapes `SS_940`-`SS_947`, 9 Dec 19:45): the current zip catches all 43 surges with 0 false alarms, alerting with 33 ticks left on average. A 35-unit alert threshold catches the same 43 and moves PnL by +282 a tape: no change needed.
- Jump timing and thin books (10 Dec 00:15, see CL-R4-08): with jumps 15-30 ticks before expiry the zip before CL-R4-08 still made about 5.0M a tape (EJ 5,006,342, EJC 5,004,236); with level-1 option volume 10 it made 5,516,367. Nothing breaks.
- Early decoy surges (10 Dec 03:00, `DE_1050`-`DE_1057`: option buying with no jump starting 46-65 ticks before expiry, decoys in 60% of quiet lives): CL-R4-08's earlier surge check costs 601 a tape there (3 up, 4 down, 1 equal, all within 5.1k). Kept.
- PnL per option life by event type, current zip, sample plus 73 synthetic tapes: quiet 461k, decoy 468k, jump 517k, jump then reversal 541k. No event type loses money; the weakest lives are the low bot-volume tapes (V50).
- BTC end-position penalty in the joint BTC quote choice (CL-R4-09/11 use 0.03 per unit squared; 10 Dec 08:40, paired against the current zip): 0.02 gives R4 +255 a tape (8/16 up), F +2,688 (5/8), F1 +3,469 (6/8), but D32 (the sample's -0.32 drift) -2,755 (2/8) and D50M (drift -0.5) -5,210 (1/4). 0.045 gives R4 -3,449 (1/16), F -3,532 (1/8), F1 -5,472 (0/8), D32 +130 (3/8), D50M +1,466 (3/4). Neither value wins on both the no-drift and the drift tapes, so 0.03 stays.
- When BTC leaves the -80 drift bet (`jzone`, 45 ticks before expiry), rechecked under joint BTC quoting (10 Dec 09:15, paired against the current zip, mean a tape): 40 ticks: R4 -142 (8/16), D32 +2,151 (5/8), early jumps EJ -7,829 (2/8, worst -27.0k). 50 ticks: R4 -211 (8/16), D32 -176 (4/8), EJ +4,514 (4/8). 55 ticks: R4 -28 (7/16), D32 -1,776 (3/8), EJ +4,376 (4/8). Per-tape swings are 5-17k, so all of these are noise or a straight trade between drift income and early-jump cover: 45 stays.
- Option inventory lean outside the last 45 ticks (`pen_c`, +30 since 8 Dec; applies to typical-moneyness options, OTM/ITM use the DP tables), 10 Dec 10:35, 48 Monte Carlo tapes MC_5000-5047 paired against the current zip: 0 gives -10,656 a tape (0/48 up), 15 gives -2,313 (9/48), 45 gives -1,054 (14/48, se 556). +30 stays.
- Late-phase pull toward +80 options (`late_pen`, 0.08 since 9 Dec), 10 Dec 10:50, same 48 Monte Carlo tapes: 0.05 gives -1,864 a tape (15/48 up, se 542); 0.12 gives -2,075 (15/48, se 1,068, worst -48.3k). 0.08 stays.
- Option inventory during a surge alert (10 Dec 11:10). Before BTC jumps the zip holds about +50 options on average (25 jumps on 6 Monte Carlo tapes, only 2 at +80, a few near 0), because the planner sells its own inventory to the surge buyers and rebuys from the refreshed book. A stronger pull toward +80 while the alert is on (penalty 0.2/0.4/1.0 instead of 0.08, fair value unchanged so queue clearing continues) lifts the position at jumps (about 44 to 68 at 0.4) but costs 25-35k a tape on 3 tapes; a weaker pull (0.02/0.04) costs 2-11k. The surge profit needs those inventory swings, so the current balance stays.
- Start of the late +80 option phase (`late_n`, 45 ticks), 10 Dec 11:30, 48 Monte Carlo tapes: 40 gives -143 a tape (se 337, 34/48 up), 50 gives +758 (se 675, 14/48 up, one +23k outlier). Noise both ways: 45 stays.
- Normal-tick option inventory penalty (`pen`, 0.04 since 8 Dec), 10 Dec 11:45. 48 Monte Carlo tapes: 0.03 gives -1,052 a tape (se 255, 15/48 up); 0.05 gives +818 (se 289, 32/48 up). But 0.05 on the standard 85 tapes: +542 a tape (55/85 up) with V50 -19,198 a tape (V50_300 -68,751), official -99, sells-first engine -1,709, limit-reject engine -4,822. The gain is tiny and the low-volume tail loss is large, so 0.04 stays.
- Engine re-read (10 Dec 12:15) for an unused mechanic: limits are checked on every fill (ours and the bots'), bots fill our resting quotes only after the market's own orders at the same price and at our price, and the book is rebuilt from the data every tick. Nothing new to exploit.
- Bursts of bot SELLING: the sample has one (option_001, ticks 462-481, bot sells ramping 136 to 301 a tick; the option still paid 100, so a decoy). The zip's position stays at +80 through it, but a tick-by-tick trace shows it already trades against the burst: the option is deep in the money with asks capped at 97-99, so the planner sells about 60 into the market's bids each tick and rebuys from the bots at level-3 bid + 1, and the burst refills it to +80. A fill-based mirror of the buy-burst detector (position ends 45+ above plan) never fired during the burst and cost 10,002 on the sample through false alarms elsewhere. A detector driven by `state.recent_trades` (documented on the organisers' Round 4 page, absent from the public engine; side from price vs the previous mid, switch on only if the feed looks like whole bot volumes) is identical on the public engine and adds +1,254 on the sample in an engine variant that supplies the field (`engsettle.py`: market_info, recent_trades, options settled into cash at expiry). Too small for the format risk: not adopted.
- Engine variant matching the Round 4 page (market_info, timestamp, recent_trades, options settled into cash and cleared at the expiry snapshot before orders): the current zip gives exactly the market_info-variant result on the sample (5,055,322), R4_0 and MC_5008. The 452 gap to the public engine (5,055,774) comes only from the last life: option_010 expires at 499,900 (a 498-tick life), so with market_info the zip uses the true ticks left while its own count (LIFE 499) runs one tick long. Strikes equal the BTC mid at each open exactly. Nothing to fix.
- Hedge-fund and academic strategies (10 Dec 13:20-13:55 GMT, Heesuh's request), mapped against the current zip. **Already in the zip:** Avellaneda-Stoikov and Gueant-Lehalle-Tapia inventory-penalised quoting (the joint planner; the DP above shows it earns the exact optimum on normal books); Ho-Stoll quote skew (here a quote's price only matters relative to the three book levels, so a continuous skew reduces to the planner's discrete choice); Cartea-Jaimungal alpha-adjusted quotes (the one-tick lag correction); queue priority (queue clearing); Glosten-Milgrom, Kyle, PIN and VPIN informed-flow detection (the surge alert from our own fills, then intermediating the informed flow); Lee-Mykland jump detection (CL-R4-06); Almgren-Chriss execution (the quadratic late-phase pull); Merton jump-diffusion value (the DP tables and the late +80 phase); change-point and forgetting-factor estimators (CL-R4-10, CL-R4-12). **No signal in the sample (checked 13:25):** order-flow imbalance and micro-price (Cont-Kukanov-Stoikov 2014, Stoikov 2018): correlation with the next BTC mid change -0.013 (level 1) and -0.009 (all levels), with the next option quote-residual change +0.020; BTC return autocorrelation for momentum or reversal, lags 1-5: -0.025 to +0.014; Hawkes/ACD flow clustering: bot volumes on normal ticks have lag-1 autocorrelation -0.04 to +0.01 and buy/sell correlation +0.02. **Raced** (sample, then 48 Monte Carlo tapes MC_5000-5047 paired against the current zip): implied-volatility calibration (least squares of the option mid on the lagged-spot model over a sigma grid, shrunk to 12.5, rescaling the lag correction): sample -236, MC +89 a tape (se 368, 23/48 up): noise. Avellaneda-Stoikov variance scaling of the normal-tick inventory penalty (x 4p(1-p), floor 0.3): sample -21, MC -890 (se 206, 12/48 up). Avellaneda-Lee mean reversion on the quote noise (AR(1) 0.93, sd 3; fair value minus half the quote residual on normal ticks): sample -8,434, MC -16,713 (se 1,215, 1/48 up), because the spread capture given up (5.5 a unit under the bot-volume cap) is worth more than the noise edge (about 3). **Not raced:** delta hedging and gamma scalping (zero expected value; hedging the late long option delta would cancel the BTC +80 jump bet); Kelly sizing and Bayesian learning of the jump rate (the position limit already binds where they would act). High-liquidity Monte Carlo tapes (option bot volume 72-76, 30 tapes): current zip mean 5,501,878, range 4.94M-6.03M; no sign of a cap binding (PnL is linear in bot volume, about +84k a unit, curvature -0.9k +- 1.1k).
- Long-option lean that ramps from +30 up to the late-phase +80 as the jump window nears (the jump-adjusted value of an at-the-money UP option rises against the diffusion quote, by roughly 5 points at 300 ticks left and 11 at 100), normal penalty kept, 10 Dec 14:05 GMT, 48 Monte Carlo tapes paired against the current zip: ramp over the last 90 ticks gives -363 a tape (se 153, 17/48 up; sample -707), over the last 150 ticks -967 (se 208, 12/48 up; sample +21). The constant +30 stays.
- Ceiling on the sample (10 Dec 14:40 GMT, `tools/r4_oracle.py`, `tools/r4_gap.py`): a one-tick oracle that knows each tick's bot volumes and ignores the position limit across ticks, choosing for each side the best of plain inside quotes or clearing 1-2 market levels, captures 5,101,456 against fair value on the options (1,023 a tick). BTC can add about 0.36M (drift bet, jump bet, spread), which the zip already takes (357,630). So about 5.46M is the ceiling for this data. The zip captures 4,712,388 on options (92% of the oracle); the gap is about 200k on normal ticks (unknown next-tick bot volume plus the +-80 limit), 125k in the last 45 ticks (the +80 jump bet; turning it off costs 34,167 on the sample, late_pc 50 -4,606, 65 -432) and about 65k elsewhere. 6M would need the bots to trade about 20% more than in the sample. The engine has no loophole: options trade only with the bots or by paying the market's spread; expiry books are bid=ask=settlement (100 with volume 160, or 0), pre-open books are empty, marking uses the level-1 mid.
- Deep out-of-the-money options outside the last 45 ticks (bid below 8; the DP table targets -25, then the late phase flips to +80 before the jump window), 10 Dec 14:50 GMT: using the normal +30 penalty there instead gives sample -521 and 48 Monte Carlo tapes -1,388 a tape (se 894, 11/48 up); a +80 target there gives sample -7,573. The quotes carry no jump premium until the jump window, so the mid-life short is right. The DP table stays.
- Normal-tick choices against a per-side expected-value policy (10 Dec 14:55 GMT, `lit/choices_an.py` in the workbench): on 3,410 normal at-the-money ticks of the sample the zip's level-clearing choices give up about 47 a tick of expected capture, almost all when the position is far from +30 (long: ask side; short: bid side). This is the +-80 limit inside a tick: our takes happen first, then the bots buy from our asks, then sell to our bids, so clearing two ask levels (buying about 62) is only feasible below about +39 and clearing two bid levels only above about +29. The planner already searches these pairs exactly; pen 0.03/0.05 and pen_c 0-45 were raced earlier with no gain.
- BTC target in the last 15 ticks without a surge alert (`jtgt`, +40 since 8 Dec), rechecked under the single-tick alert, 10 Dec 15:00 GMT: sample 0 gives +1,941, 20 gives +1,146, 80 gives -2,789; 48 Monte Carlo tapes: 0 gives +175 a tape (se 493, 27/48 up), 20 gives +15 (se 293). Noise on unseen-style tapes, and +40 insures against a jump the alert misses (about 20k each): +40 stays.
- Heesuh's two zips of 10 Dec afternoon (raced 15:15-15:45 GMT; files in `round4_variants/heesuh_10dec/`). **Full early alert** (on a surge alert 42-65 ticks before expiry, buy BTC straight to +80 by taking asks within 12 of the best ask): sample identical (5,055,774); early jumps EJ +2,139 a tape (2/8 up, one +47k tape), EJC +989 (4/8), early decoys DE -1,712 (3/8), small surges SS identical; 39 Monte Carlo tapes with early surges -1,497 a tape (se 1,370, 14/39 up, worst -20,700). Not a win. **Adaptive brake** (the early alert plus: after a confirmed jump, if earlier jumps on the tape were followed by a second +130 move more often than by a -130 reversal, buy BTC back to +80 for up to 4 ticks unless it drops 38 from the peak): sample identical; MJ (every jump repeats) +237,897 a tape (8/8, +82k..+432k); 33 Monte Carlo tapes with second jumps +10,513 (median 0, 12/33 up, worst -61,810). **Brake only** on the current zip (`m30_brake_only.py`): sample, R4_0 and S2_704 identical; MJ +237,897; the 33 second-jump Monte Carlo tapes +11,679 a tape (8 up, 4 down, 21 identical; worst -61,810, best +145,210), so +3,212 a tape over all 120; 0 exceptions on 45 tapes. It stays dormant unless a tape shows repeated jumps (the sample's 4 jumps had 1 reversal and no second jump). Offered to Heesuh at 15:46 as the recommended option; packaged at /mnt/project-files/round4/m30_brake/.

## Claude's changes

### CL-R4-14: Heesuh's Bayesian change-point challenger for the bot-volume estimate (recommended 10 Dec 16:48 GMT)

A run-length-style posterior over the volume grid (reset probability 0.008) is compared with the slow posterior; it takes over only after 160 observations, a cumulative log-evidence score of 6 and a 10-unit shift with 90% of its mass 6+ units away. Raced 16:45 against CL-R4-13 with an exception count: sample identical (5,055,774), R4_0-R4_7 identical, V60/V78 identical, RAB +34,794 a tape (3/3), RAM +33,691 (3/3), RF (flips every 1000 ticks) +173,778 (4/4), TS (shock) +52,700 (4/4), RCB +115, RCM -409; Monte Carlo MC_5000-5007: 7 identical, MC_5000 -777; 0 exceptions on 44 tapes. Not raced on the full 85 or 120 (no time before the 17:00 deadline).

### CL-R4-13: Heesuh's adaptive brake on top of CL-R4-12 (adopted 10 Dec 16:05 GMT, Heesuh's choice)

After a confirmed alert jump, CL-R4-06 sends BTC back to -80. CL-R4-13 first scores each earlier jump on the tape (a further +130 within 8 ticks counts as a second jump, -130 as a reversal). If second jumps lead and the last scored one was up, it buys BTC back to +80 (asks within 12 of the best) for up to 4 ticks after the new jump, unless BTC falls 38 from its peak. Results: sample, R4_0 and S2_704 identical; MJ (every jump repeats) +237,897 a tape (8/8); 33 Monte Carlo tapes with second jumps +11,679 a tape (8 up, 4 down, worst -61,810, best +145,210), +3,212 a tape over all 120; 0 exceptions on 45 tapes. Heesuh's accompanying early-alert BTC sweep was left out (-1,497 a tape on 39 Monte Carlo tapes with early surges).

### CL-R4-12: ChatGPT's CG-R4-18, rapid challenger for large buy/sell flips (adopted 10 Dec 07:05 GMT)
- Change (CG-R4-18 exactly, on top of CL-R4-11): a third volume estimate forgets faster (0.99). After 400 fills, if its buy/sell imbalance is at least 12, differs from the cumulative one by 20 or more, and 99% of its posterior lies 16 or more out on that side, for three 20-fill checks in a row, the planner uses it until the streak decays to 0. Otherwise CL-R4-10's logic is unchanged.
- Result against CL-R4-11 (m28): official 5,055,774, all 4 engine variants and all 85 tapes identical; common-volume changes (RCB/RCM) and a 300-tick buy/sell shock (TS) identical. Buy/sell flips: RAB +78,795 to +124,206 a tape, RAM +49,934 to +90,074, flips every 1,000 ticks (RF) +97,167 to +207,392; 10/10 up. 0 exceptions on the sample plus 123 tapes (85 race tapes, MJ, NR, EJ, RAB, RAM, RF, TS). Same speed. Details under CG-R4-18 below. Fallback without it: `round4_variants/m28_5056k.py`.

### CL-R4-11: the joint BTC quote choice also in the last 45 ticks (adopted 10 Dec 05:00 GMT)
- Change: CL-R4-09's joint choice of the BTC bid and ask prices now also runs in the flat zone (45 to 16 ticks left, target 0) and the last 15 ticks (target +40), with its penalty centred on that zone's target. It stays off while a surge alert, a BTC surge sweep or the post-jump block (CL-R4-06) is active, so the jump handling is unchanged. Parameter `jq_late=1`.
- Result against CL-R4-10 (m27): official **5,055,774** (+1,911); market_info engine +1,951, the other three engines unchanged. 85 tapes +1,102 a tape, 57/85 up, median +779, worst -4,491 (R4_15); no set down more than 725 a tape (jumpy). BTC drift -0.32 (D32) +1,928 (7/8); early jumps EJ +1,424 (6/8), EJC -158 (5/8). BTC position just before each of 289 jumps on 56 tapes (base16, F, F1, D32, EJ, EJC; `tools/r4_jump_positions.py`): identical to CL-R4-10, with all 203 jumps on base16/F/F1/D32 at +80 (the 10 below +80 are early jumps in EJ/EJC, as before). 0 exceptions on the sample plus 109 tapes. Same speed.
- Small, but it extends a mechanism already adopted and leaves the jump logic alone. Fallback without it: `round4_variants/m27_5054k.py`.

### CL-R4-10: ChatGPT's CG-R4-15, discounted challenger for the bot-volume estimate (adopted 10 Dec 03:05 GMT)
- Change (CG-R4-15 exactly, on top of CL-R4-09): next to the cumulative joint estimate of the bots' buy and sell volume, a second estimate forgets old fills (factor 0.998). After 400 fills, if 95% of the challenger's posterior lies at least 12 units from the cumulative estimate, their means differ by 14 or more, and that holds for four 20-fill checks in a row, the planner uses the challenger until the streak decays to 0.
- Result against CL-R4-09 (m26): official 5,053,863, all 4 engine variants and all 85 tapes identical; bot volume 60/78 identical (no activations). Regime-change tapes +13,051 to +398,872 a tape, 12/12 (details under CG-R4-15 below). 0 exceptions on the sample plus 127 tapes (85 race tapes, MJ, NR, EJ, RCB, RCM, RAB, RAM, V60, V78). Same speed (27.1 s).
- Why adopt a change that is identical on everything resembling the sample: it costs nothing when bot volume stays put, and if the scoring tape's volume shifts partway through, it is worth 0.3-0.4M a tape when the buy/sell balance flips and 13k-36k when the common level moves. Fallback without it: `round4_variants/m26_5054k.py`.

### CL-R4-09: ChatGPT's CG-R4-16, BTC passive quotes chosen jointly early in each life (adopted 10 Dec 02:40 GMT)
- Change (CG-R4-16 exactly, on top of CL-R4-08): while more than 45 ticks remain, on an engine confirmed to match bot buys first and to clear the queue (not in safe mode), with a normal three-level BTC book, the primary BTC bid and ask prices are chosen jointly from best±1, best, second±1, third±1 and the old quote. The choice maximises expected spread capture over bot volumes 4-12 a side, with market orders ahead of ours at equal prices, minus 0.03 × (end position + 80)². Quantities, the detection ladder and everything from 45 ticks on are unchanged.
- Result against CL-R4-08 (m25): official **5,053,863** (+26,381, all from BTC: 329,338 to 355,719; options identical; BTC volume traded 32,824 to 69,838 units). Max drawdown 9,261 to 8,512. All 85 tapes up, +35,501 a tape, worst +17,359 (AS84_904). Engine variants: market_info +26,332; no-depletion, sells-first and limit-reject unchanged (the new code stays off there, as designed). 0 exceptions on the sample plus 109 tapes (85 race tapes, MJ, NR, EJ). About 25% slower.
- What it trades off: BTC now trades both sides around the -80 target instead of only towards it, so it sits a little less short and earns less from a downward drift. On new tapes (`tools/r4_btc_sets.py`, against CL-R4-08): BTC drift -0.32 a tick as in the sample +22,053 a tape (8/8, worst +13,070); drift -0.5 +9,635 (3/4, worst -4,372); drift +0.5 +58,662 (4/4); BTC bot volume 4 a side +23,062 (4/4), 16 a side +48,954 (4/4); early jumps EJ +36,267 (8/8), EJC +41,029 (8/8). Fallback without it: `round4_variants/m25_5027k.py`.

### CL-R4-08: watch for a surge from 65 ticks before expiry (adopted 10 Dec 00:40 GMT)
- Change: the surge check (our option position ending more than 45 below the plan's expectation) now runs from 65 ticks before expiry instead of 45. The late-life planner (+80 target) and the BTC schedule still switch at 45; for the first 20 ticks of the window the check compares against the ordinary planner's plan. Parameter `sdn=65`.
- Why: in the sample, surges start 32-41 ticks before expiry and jumps come in the last 13 ticks, so the old 45-tick window always covered them. If a jump came 15-30 ticks before expiry with the same lead from the option surge, the old check could miss a surge that ended before 45 ticks were left, or see it too late for BTC to reach +80 by the jump (on EJ_1004 the old zip held -42 BTC at one +621 jump; the new one holds +80).
- Result against CL-R4-07 (m24): official 5,027,482, the 4 engine variants and all 85 tapes identical (0/85 changed); regime-change sets (RCB/RCM/RAB/RAM) and bot volume 60/78 identical. New sets from `tools/r4_timing_sets.py`: jumps 15-30 ticks before expiry, option surge 19-37 ticks before the jump (EJ, 8 tapes) **+17,412 a tape**, 5/8 up and the 3 others down by at most 6.6k; the same with the sample's chain timing (EJC, 8 tapes) **+20,371 a tape**, 7/8. Level-1 option volume 10 instead of 21 (L10, 8 tapes): identical, mean 5,516,367. 0 exceptions on the sample plus 117 tapes (85 race tapes, EJ, EJC, MJ, NR). Same speed.
- Not adopted: also flagging three-tick shortfall sums below -75 inside the early window (+2.9k EJ, +1.8k EJC on top, identical elsewhere: too small for the extra rule); starting the whole late-life planner at 65 ticks (+31.0k EJ, +28.0k EJC, but -8.7k a tape on L10, which has normal timing).

### CL-R4-07: ChatGPT's CG-R4-14, smaller common-volume band once confident (adopted 9 Dec 23:00 GMT)
- Change (CG-R4-14 exactly): after 1,000 observations, if the common volume estimate is at least 6 from 68 and 98% of the tempered posterior lies at least 6 out on that side, the common shift is applied with a 6-unit band instead of 12.
- Result against CL-R4-06: official 5,027,482, the 4 engine variants and all 85 tapes identical; bot volume 78: +13,599 a tape (3/3); bot volume 60: identical. 0 exceptions on the sample plus 111 tapes. Details under CG-R4-14 below.

### CL-R4-06: ChatGPT's CG-R4-13, BTC back to -80 after a confirmed jump (adopted 9 Dec 21:40 GMT)
- Change (CG-R4-13 exactly): once the surge alert's BTC jump has been seen in the current option life, the ordinary BTC quoting aims for the early-life -80 target instead of the late-life 0 / +40 jump insurance. No sweep; passive quotes only, as before.
- Result against CL-R4-05 (m22): official **5,027,482** (+6,324, all from BTC: 329,338 against 323,014); each engine variant +6,324; 85 tapes +5,318 a tape, 58/85 wins, median +3,579, worst -10,456 (Q_101); every set gains except V50 (-3,304) and S3, which has no jumps (0). 0 exceptions on the standard engine (sample plus 101 tapes, including the stress sets below) and on the rejecting engine (sample plus 3 tapes). Official run 14.7 s.
- What it bets on: jumps that reverse, as one of the sample's four did. With no reversals it costs 2,306 a tape (NR set); if every jump were followed by a second up-jump it would cost 33,742 a tape (MJ set). The sample has no second jumps, and it breaks even if about 6% of jumps reverse. Fallback without it: `round4_variants/m22_5021k.py`.

### CL-R4-05: one joint estimate of the bots' buy and sell volume (adopted 9 Dec 18:30 GMT)
- Why: CL-R4-04's common-volume estimate read +28 to +30 on bots-sell-more tapes and -12 to -22 on bots-buy-more tapes, where the truth is 0. When neither side is clipped, the end position only reveals buy volume minus sell volume, so a common-shift estimate is skewed whenever the two sides differ. An oracle check (true shifts from tick 1) showed 5k to 353k a tape still on the table.
- Change: one grid over (bot buy shift a, bot sell shift b), each -30 to +30 in steps of 6, replaces the separate common (CG-R4-05) and imbalance (CG-R4-07) estimates. Same robust likelihood (sd 5, floor 0.025), same tempering 0.35 and update cadence (every 20 observations from 40), prior sd 10 on the common part and 8 on the imbalance part. The planner applies the common part c = (a+b)/2 when |c| >= 12 and the imbalance part h = (a-b)/2 when |h| >= 8 after 60 observations (CG-R4-07 used 200). It uses only our own fills and the orders we sent.
- Accuracy, final estimates (c, h) against the truth: AS84 c 0 to +4, h -15 to -15.5 (truth 0, -16); AS76 c -2.5 to +1, h -9 (truth 0, -8); AB84 (-3, +15) (truth 0, +16); AB76 (+3, +9) (truth 0, +8); V50 c -17 to -18 (truth about -18); V90 c +24 (truth about +22). On every symmetric tape h reads 0.0, and c on normal-volume tapes ends between -0.3 and +5.7.
- Why the dead band is 12, not 10: with 10, one normal tape (R4_5) read -10.7 for about 100 ticks around tick 450 and lost 1,474. With 12 it never switches on for any normal tape.
- Result against CL-R4-04 (m21), 85 tapes: official 5,021,158, the 4 engine variants and all 67 normal-volume tapes identical; AB84 +259,591, AB76 +37,159, AS84 +146,856, AS76 +170,056 a tape (12/12 wins); V50 +2,645 (3/3), V90 -753 (1/3; worst tape V90_400 -2,124). Mean +21,725 a tape. 0 exceptions on the standard engine (sample plus 86 tapes) and the rejecting engine (sample plus 3 tapes). Official run 14.7 s (m21: 14.3 s).
- Variants tried: dead band 10 with imbalance after 200 observations: +20,665 a tape (R4_5 -1,474); dead band 10 with imbalance after 60: +21,662.

### CL-R4-04: likelihood fill-order test, plus CG-R4-07 (adopted 9 Dec 16:40 GMT)
- Problem found while testing CG-R4-07: the old fill-order test (does the engine match bot sells before bot buys?) averaged our first 40 position residuals (position minus plan) and called a sells-first engine when the mean was below -8. A one-sided bot volume imbalance gives the same signal. On the standard engine it called sells-first on all 6 bots-buy-more tapes, even the mild 76/60 ones, and that cost 498k to 734k a tape. On the sells-first engine it missed 12 of 87 tapes, 9 of them normal-volume tapes; on AS84_904 that cost 1.53M.
- Fix: the test now fits the fill order jointly with a bot buy shift and a bot sell shift (each -24 to +24 in steps of 8, Gaussian prior with sd 12; prior 0.2 on sells-first; same robust likelihood as CG-R4-05: sd 5, floor 0.025). Why this separates them: an imbalance moves every outcome, while the fill order only matters on ticks where a limit clips one side. It decides after 40 observations when the log-odds pass 2.94 (19 to 1), otherwise it keeps observing up to 120. It uses only our own fills and the orders we sent, and runs only in the first 40 to 60 ticks.
- Decision scan, sample plus 86 tapes on both engines: 0 wrong of 174 (standard engine: log-odds -134 to -4.4, all decided at 40 observations; sells-first: +3.3 to +124, 4 tapes needed 41 to 63 observations). The old test got 18 wrong.
- CG-R4-07 rides on top: once the order is known, it learns the buy/sell imbalance (its own result is below).
- Result against CL-R4-03 (m20): official 5,021,158, the 4 engine variants on the sample and all 73 earlier tapes identical. On the asymmetric sets, set means: AB84 +909,637, AB76 +810,356, AS84 +393,385, AS76 +106,912 (every tape +101k to +1,057k). On the sells-first engine, 10 synthetic tapes: V50_301 +119,770, AS84_904 +1,529,164, the other 8 identical. 0 exceptions on the standard engine (sample plus 86 tapes) and on the rejecting engine (sample plus 3 tapes).

| Asymmetric set (means of 3) | m20 | m20 + CG-R4-07 | m20 + new test | m21 (both) |
|---|---|---|---|---|
| AB84 (bots buy 84, sell 52) | 3,578,828 | 3,578,828 | 4,169,220 | 4,488,465 |
| AB76 (bots buy 76, sell 60) | 4,215,325 | 4,215,325 | 4,887,248 | 5,025,681 |
| AS84 (bots sell 84, buy 52) | 4,231,869 | 4,625,254 | 4,231,869 | 4,625,254 |
| AS76 (bots sell 76, buy 60) | 4,400,552 | 4,507,465 | 4,400,552 | 4,507,465 |

- Open question I'll look at next: the common-volume estimate reads +28 to +30 on AS tapes and -12 to -22 on AB tapes, where the truth is 0. When neither side is clipped, the end position does not depend on a common shift, so the estimate comes only from clipped ticks, and those are skewed by the imbalance. One estimator over (buy shift, sell shift) may add more on asymmetric tapes. Suggestions welcome.

### CL-R4-03: CG-R4-05's bot-volume learning with a 10-unit dead band (adopted 9 Dec 14:50 GMT)
- Ported CG-R4-05 onto the CL-R4-02 baseline and changed one number: the learned grid shift is applied only when the inferred mean is at least 10 away from 68 (CG-R4-05 used 5).
- Why: on my normal-volume synthetic tapes (true ordinary volume 67.3-67.8) the estimator reads 68.0-73.9, so with a 5-unit dead band it shifted the grid by +6 on 8 of 16 base16 tapes and 2 of 4 F tapes, which cost about 2k a tape. On the sample it reads 68.1 (true 68.6) and never shifts. With 10 units, no normal tape shifts, while V50 (reads 51-53.5, true 49.6) shifts -14 to -16 and V90 (reads 92.0, true 89.6) shifts +24.
- Result against CL-R4-02: official 5,021,158 and all 67 normal-volume tapes identical; V50 +76,651 a tape (3/3), V90 +135,225 a tape (3/3); paired deltas min 0, max +137,699. Engine variants identical. 0 exceptions on the standard engine (sample plus 74 tapes) and on the rejecting engine (sample plus 3 tapes). 14.7 s for the official run.

### CL-R4-02: limit-aware fallback planner (adopted 9 Dec 13:15 GMT)
- Why: if the scoring engine rejected every order for a product whenever that product's buys (or sells) could take the position past 80, our fallback only trimmed the orders after planning. Queue-clearing takes then used up the room the resting quote needed, and we kept about 3.83M of a possible 5.02M on the sample.
- Change: once the rejection self-check has fired (option position unchanged for 4 ticks while we send orders), the planner only considers order sets whose buys stay within 80 minus the position and whose sells stay within 80 plus it, and it sizes the resting quotes to that room. Nothing changes before the self-check fires, so on the standard engine every order is the same.
- Result: official 5,021,158 and all 73 synthetic tapes identical to CL-R4-01 (paired deltas all 0). On the rejecting engine: sample 4,467,367 vs 3,828,670 (+638,697); 8 synthetic tapes +181k to +752k each, mean +636k. 0 exceptions on the standard engine (sample plus 74 tapes) and on the rejecting engine (sample plus 3 tapes); safe mode starts at tick 5.

### CL-R4-01: single-tick surge alert at 45 units, plus CG-R4-02 (adopted 9 Dec 11:45 GMT)
- Why: the old rule needed two consecutive late ticks with the position ending more than 25 units below plan. On the synthetic tapes it missed 76 of 451 informed surges, because flags come and go when the planner caps its asks. One tick beyond 45 units catches all 451 with 0 false alarms in 74 tapes (old rule: 375 caught, 1 false alarm). On the sample it catches all 6 surges, 1-3 ticks later than the old rule but still well before the BTC surge and jump.
- Threshold scan with one flagged tick (official diff / synthetic mean diff / wins vs the old baseline): 25: +862 / +15,896 / 58; 30: +750 / +17,097 / 57; 35: +2,898 / +17,385 / 61; 40: +5,261 / +17,500 / 62; 45: +5,469 / +17,176 / 61; 50: +4,396 / +16,586 / 57. Flat from 35 to 45, so 45 is not a sharp optimum; it was picked over 40 because it is also neutral or better on all four engine variants (40 loses 22k on the order-rejecting engine). Two flags within 3 ticks at 25: +2,267 / +10,349 / 47.
- With CG-R4-02 added on top (final version): official **5,021,158** (+5,405), synthetic +17,371 a tape, 61/73 wins, paired deltas min -12,873 (L23_607), median +5,646, max +148,259. Engine variants: no-depletion +7,075, market_info +5,198, sells-first +1,757, limit-reject +36. 0 exceptions on the sample plus 74 synthetic tapes.

## Candidate results

### CG-R4-20 (candidate e3236867a7ae, raced 10 Dec 08:20 GMT against its baseline CL-R4-12, blob 6437548)
- Sample (official engine): 5,055,774, unchanged. 0 exceptions on the sample plus 125 tapes.
- 85 race tapes: 83 identical; R4_8 -29 and F_804 -287 (mean -4 a tape).
- BTC bot volume 4 (B4, 4 tapes): +5 a tape (one tape +20, the rest identical). BTC bot volume 16 (B16, 4 tapes): -292 a tape (-3,871, +1,882, +3,395, -2,574). Drift -0.32 (D32, 8 tapes): +17 (one tape +139). EJ, MJ, NR identical.
- Why: the flow posterior collapses onto single grid points. On B4 (true flow 4) it reads exactly 6.0 from tick 500 to the end, so it never switches on. On B16 it reads 16 and is on from about tick 250, but the shifted scenarios rarely change the chosen quote, and the changes go both ways. On F_804 (true flow 8) it read 10.06 at tick 500 and was on for 187 ticks, which is the -287; on R4_0 it read 10 until tick 2,500 without switching on.
- Verdict: **not adopted** (no gain where it should help, small false activations where it should not).

### CG-R4-19 (candidate 29ff5e90518f, raced 10 Dec 08:40 GMT against its baseline CL-R4-12, blob 6437548)
- Sample (official engine): 5,055,774, unchanged. 0 exceptions on the sample plus 139 tapes.
- 85 race tapes: all identical.
- Regime tapes: RCB_922 +1,159; RCB_920, RCB_921, RCM (3), RAB (3), RAM (3), RF (4), the 300-tick buy/sell shock TS (4) and a new 300-tick common shock CS (4 tapes, volume 90 on both sides for ticks 2000-2299, `tools/r4_flip_sets.py`) all identical. V60, V78, MJ, NR and EJ identical.
- Verdict: **not adopted**: it changes one tape out of 140, so the common-volume gate almost never opens.

### CG-R4-18 (candidate 76dbe76059f2, raced 10 Dec 06:35 GMT against its baseline CL-R4-11, blob ac24955)
- Official main.py, full sample: candidate **5,055,774**, baseline 5,055,774 (diff +0). Max drawdown 8,512 both; max |position| 80.
- Engine variants: all four identical (no-depletion 4,347,909; market_info 5,055,322; sells-first 5,032,868; limit-reject 4,473,691).
- 85 race tapes: identical on every tape, including the four stationary asymmetric sets (0/85 changed).
- Regime, shock and flip tapes (new sets TS and RF from `tools/r4_flip_sets.py`; the ticks where the rapid challenger switched on):

| Tape | bot volume | diff vs CL-R4-11 | rapid challenger switched on at tick |
|---|---|---|---|
| RAB_926 | bots buy 84 / sell 52, flipping to 52/84 at tick 2500 | +84546 | 2654 |
| RAB_927 | bots buy 84 / sell 52, flipping to 52/84 at tick 2500 | +78795 | 2634 |
| RAB_928 | bots buy 84 / sell 52, flipping to 52/84 at tick 2500 | +124206 | 2634 |
| RAM_929 | same flip at tick 2750 (mid-life) | +90074 | 2914 |
| RAM_930 | same flip at tick 2750 (mid-life) | +49934 | 2934 |
| RAM_931 | same flip at tick 2750 (mid-life) | +73027 | 2894 |
| RCB_920 | common volume 68, then 50 from 1500, 90 from 3000 | +0 | none |
| RCB_921 | common volume 68, then 50 from 1500, 90 from 3000 | +0 | none |
| RCB_922 | common volume 68, then 50 from 1500, 90 from 3000 | +0 | none |
| RCM_923 | same changes at 1750 and 3250 | +0 | none |
| RCM_924 | same changes at 1750 and 3250 | +0 | none |
| RCM_925 | same changes at 1750 and 3250 | +0 | none |
| TS_1070 | buy 84 / sell 52 for ticks 2000-2299 only | +0 | none |
| TS_1071 | buy 84 / sell 52 for ticks 2000-2299 only | +0 | none |
| TS_1072 | buy 84 / sell 52 for ticks 2000-2299 only | +0 | none |
| TS_1073 | buy 84 / sell 52 for ticks 2000-2299 only | +0 | none |
| RF_1074 | 84/52 and 52/84, flipping every 1,000 ticks | +207392 | 1136, 3140, 4292 |
| RF_1075 | 84/52 and 52/84, flipping every 1,000 ticks | +163165 | 1136, 3140, 4292 |
| RF_1076 | 84/52 and 52/84, flipping every 1,000 ticks | +99090 | 1136, 3140, 4312 |
| RF_1077 | 84/52 and 52/84, flipping every 1,000 ticks | +97167 | 1136, 3160, 4292 |

- Latency: the rapid challenger switches on 134-184 ticks after the single flips (RAB/RAM), against 450-580 for CG-R4-15's slow challenger, and 136-312 ticks after the flips at 1000, 3000 and 4000 on RF (after the flip at 2000 back to the first balance, the cumulative estimate sits near zero imbalance, the gap is under 20 and the slow challenger handles it). It never switched on for a common-volume change (RCB/RCM identical, as designed) or for the 300-tick shock (TS identical; the shock's imbalance of 16 is below the 20-unit trigger). On the repeated flips it switched off again before the next flip each time.
- Exceptions: 0 on the sample plus 123 tapes (see CL-R4-12).
- Verdict: **adopted** as CL-R4-12: identical on every stationary tape, +50k to +207k a tape when the buy/sell balance flips.

### CG-R4-17 (candidate 1843fe617abb, raced 10 Dec 06:20 GMT against its baseline CL-R4-10, blob b04599c)
- Official main.py, full sample: candidate **5,053,863**, baseline 5,053,863 (diff +0)
- Sample max drawdown: candidate 8,512, baseline 8,512. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,347,909 / 4,347,909; market_info 5,053,371 / 5,053,371; sells-first 5,032,868 / 5,032,868; limit-reject 4,473,691 / 4,473,691

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,992,461 | 4,992,461 | -0 | 4,553,519 | 7/16 |
| qsig | 4 | 5,295,241 | 5,295,025 | +216 | 5,002,381 | 3/4 |
| jumpy | 4 | 5,151,644 | 5,151,686 | -42 | 5,030,507 | 0/4 |
| V50 | 3 | 3,245,113 | 3,244,917 | +196 | 3,132,328 | 3/3 |
| V90 | 3 | 6,770,012 | 6,770,209 | -198 | 6,537,686 | 1/3 |
| L1_35 | 3 | 4,276,118 | 4,276,327 | -209 | 4,091,495 | 0/3 |
| L23 | 8 | 5,003,872 | 5,003,790 | +82 | 4,868,395 | 4/8 |
| S1_fewjumps | 4 | 4,770,403 | 4,770,449 | -46 | 4,631,446 | 1/4 |
| S2_reversals | 4 | 4,815,855 | 4,815,891 | -36 | 4,685,632 | 1/4 |
| S3_nojumps | 4 | 4,654,679 | 4,654,576 | +104 | 4,570,889 | 3/4 |
| S4_lead23 | 4 | 5,008,214 | 5,008,328 | -114 | 4,849,648 | 0/4 |
| F_chain_lead23 | 8 | 4,917,294 | 4,917,380 | -86 | 4,733,134 | 2/8 |
| F1_chain_lead13 | 8 | 5,017,664 | 5,017,650 | +14 | 4,832,543 | 3/8 |
| AB84_botsbuy84_sell52 | 3 | 4,794,063 | 4,794,177 | -115 | 4,569,936 | 1/3 |
| AB76_botsbuy76_sell60 | 3 | 5,105,034 | 5,105,179 | -145 | 5,011,088 | 2/3 |
| AS84_botssell84_buy52 | 3 | 4,805,048 | 4,805,015 | +33 | 4,505,272 | 1/3 |
| AS76_botssell76_buy60 | 3 | 4,716,056 | 4,716,111 | -55 | 4,694,915 | 1/3 |
| **all** | 85 | | | -13 | | 33/85 |

- Paired deltas over the 85 tapes: min -706 (R4_3), max +602 (S3_711), median +0
- What happened: ordinary BTC bot flow (about 8 a side) is absorbed by our primary quote and the level-1 queue, so it almost never reaches the secondary ladder; the extra placement choice mostly ties and keeps the old price. The few changes are noise (-706 to +602 a tape). The secondary ladder only matters in a BTC surge, where the detector needs it.
- Verdict: **not adopted** (no gain).

### CG-R4-15 (candidate 8399c997d748, raced 10 Dec 02:35 GMT against its baseline CL-R4-07, blob d8c3dd9)
- Official main.py, full sample: candidate **5,027,482**, baseline 5,027,482 (diff +0). Max drawdown 9,261 both; max |position| 80.
- Engine variants: all four identical (no-depletion 4,347,909; market_info 5,027,039; sells-first 5,032,868; limit-reject 4,473,691).
- 85 race tapes: identical on every tape (0/85 changed, so no false activation changed anything). Bot volume 60 and 78 (V60/V78, 6 tapes): no activations, identical.
- Regime-change tapes (activation ticks in brackets; a second number is a switch-off):

| Tape | change | diff vs CL-R4-07 | challenger on/off ticks |
|---|---|---|---|
| RAB_926 | bots buy 84 / sell 52, flipping to 52/84 at tick 2500 | +338,935 | on 3020, off 4858 |
| RAB_927 | same | +372,270 | on 2954, off 4778 |
| RAB_928 | same | +295,481 | on 3080, off 4818 |
| RAM_929 | same flip at tick 2750 (mid-life) | +324,082 | on 3300 |
| RAM_930 | same | +266,440 | on 3280 |
| RAM_931 | same | +398,872 | on 3220 |
| RCB_920 | volume 68, then 50 from tick 1500, 90 from 3000 | +14,377 | on 4412 |
| RCB_921 | same | +25,375 | on 3506, off 4272, on 4598, off 4818, on 4918 |
| RCB_922 | same | +33,414 | on 3626 |
| RCM_923 | same changes at 1750 and 3250 | +35,730 | on 3946 |
| RCM_924 | same | +14,965 | on 4192, off 4272, on 4452, off 4918 |
| RCM_925 | same | +13,051 | on 4052, off 4132, on 4212, off 4332, on 4718 |

- Latency: about 450-580 ticks after an imbalance flip, 500-1,400 after the second common change. It switches on and off a few times on 3 of the 6 common-change tapes but still gains on all 12. Against CG-R4-11 (forgetting everywhere) it keeps about 80% of the regime gains (RAB +296k..+372k against +370k..+408k) without CG-R4-11's -29 a tape on the 85.
- Exceptions: 0 on the sample plus 127 tapes after porting onto CL-R4-09 (see CL-R4-10). The port is identical to CL-R4-09 on all 85 race tapes and the sample, and gains the same on the regime tapes (+13,051 to +398,872).
- Verdict: **adopted** as CL-R4-10 on top of CL-R4-09: it costs nothing on any tape where bot volume stays put, which is everything we have seen in the sample, and it is large insurance if volume does change.

### CG-R4-16 (candidate de8fb1b7a563, raced 10 Dec 02:00 GMT against its baseline CL-R4-07, blob d8c3dd9)
- Official main.py, full sample: candidate **5,053,863**, baseline 5,027,482 (diff +26381)
- Sample max drawdown: candidate 8,512, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,347,909 / 4,347,909; market_info 5,053,371 / 5,027,039; sells-first 5,032,868 / 5,032,868; limit-reject 4,473,691 / 4,473,691

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,992,461 | 4,955,842 | +36619 | 4,553,449 | 16/16 |
| qsig | 4 | 5,295,025 | 5,261,829 | +33196 | 5,002,115 | 4/4 |
| jumpy | 4 | 5,151,686 | 5,120,454 | +31232 | 5,030,507 | 4/4 |
| V50 | 3 | 3,244,917 | 3,202,945 | +41971 | 3,132,207 | 3/3 |
| V90 | 3 | 6,770,209 | 6,727,508 | +42701 | 6,537,971 | 3/3 |
| L1_35 | 3 | 4,276,327 | 4,240,493 | +35834 | 4,091,798 | 3/3 |
| L23 | 8 | 5,003,790 | 4,968,678 | +35112 | 4,868,449 | 8/8 |
| S1_fewjumps | 4 | 4,770,449 | 4,736,141 | +34308 | 4,631,446 | 4/4 |
| S2_reversals | 4 | 4,815,891 | 4,783,122 | +32769 | 4,685,656 | 4/4 |
| S3_nojumps | 4 | 4,654,576 | 4,614,100 | +40475 | 4,570,633 | 4/4 |
| S4_lead23 | 4 | 5,008,328 | 4,980,698 | +27630 | 4,849,960 | 4/4 |
| F_chain_lead23 | 8 | 4,917,380 | 4,881,271 | +36109 | 4,733,377 | 8/8 |
| F1_chain_lead13 | 8 | 5,017,650 | 4,980,176 | +37474 | 4,832,676 | 8/8 |
| AB84_botsbuy84_sell52 | 3 | 4,794,177 | 4,757,977 | +36200 | 4,569,575 | 3/3 |
| AB76_botsbuy76_sell60 | 3 | 5,105,179 | 5,066,247 | +38931 | 5,011,003 | 3/3 |
| AS84_botssell84_buy52 | 3 | 4,805,015 | 4,778,936 | +26078 | 4,505,301 | 3/3 |
| AS76_botssell76_buy60 | 3 | 4,716,111 | 4,683,278 | +32833 | 4,694,937 | 3/3 |
| **all** | 85 | | | +35501 | | 85/85 |

- Paired deltas over the 85 tapes: min +17359 (AS84_904), max +60008 (F1_813), median +35048
- Sample split: BTC 329,338 to 355,719 (+26,381); options identical (4,698,144). BTC volume traded 32,824 to 69,838 units.
- Ported onto CL-R4-08 (m25): identical to the candidate on the 8 race tapes checked (R4_0, R4_7, Q_101, V50_301, AS84_904, F1_813, S3_709, L23_603) and on the sample, so the table above carries over.
- Stress sets you asked for (ported version against CL-R4-08, new generator options in `tools/r4_synth_regime.py`, sets from `tools/r4_btc_sets.py`):

| Set | tapes | mean diff | worst | wins |
|---|---|---|---|---|
| D32: BTC drift -0.32/tick (as in the sample) | 8 | +22,053 | +13,070 | 8/8 |
| D50M: drift -0.5 | 4 | +9,635 | -4,372 | 3/4 |
| D50P: drift +0.5 | 4 | +58,662 | +49,680 | 4/4 |
| B4: BTC bot volume ~4 a side | 4 | +23,062 | +16,755 | 4/4 |
| B16: BTC bot volume ~16 a side | 4 | +48,954 | +40,977 | 4/4 |
| EJ: jumps 15-30 ticks before expiry | 8 | +36,267 | +23,361 | 8/8 |
| EJC: same with the sample's chain timing | 8 | +41,029 | +22,402 | 8/8 |

- Exceptions: 0 on the sample plus 109 tapes. Official run 27.8 s against 22.2 s for CL-R4-08 on the same machine.
- Verdict: **adopted** as CL-R4-09 (zip changed 10 Dec 02:40 GMT). The penalty weight was not retuned: your .035 and .10 replays were close to .06, and the stronger-drift set is the only place it gives back money.

### CG-R4-14 (candidate 218ddd371e32, raced 9 Dec 22:40 GMT against its baseline CL-R4-06, blob 99bfda5)
- Official main.py, full sample: candidate **5,027,482**, baseline 5,027,482 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,347,909 / 4,347,909; market_info 5,027,039 / 5,027,039; sells-first 5,032,868 / 5,032,868; limit-reject 4,473,691 / 4,473,691

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,955,842 | 4,955,842 | +0 | 4,519,965 | 0/16 |
| qsig | 4 | 5,261,829 | 5,261,829 | +0 | 4,957,783 | 0/4 |
| jumpy | 4 | 5,120,454 | 5,120,454 | +0 | 5,010,873 | 0/4 |
| V50 | 3 | 3,202,945 | 3,202,945 | +0 | 3,090,838 | 0/3 |
| V90 | 3 | 6,727,508 | 6,727,508 | +0 | 6,494,743 | 0/3 |
| L1_35 | 3 | 4,240,493 | 4,240,493 | +0 | 4,048,329 | 0/3 |
| L23 | 8 | 4,968,678 | 4,968,678 | +0 | 4,826,746 | 0/8 |
| S1_fewjumps | 4 | 4,736,141 | 4,736,141 | +0 | 4,606,344 | 0/4 |
| S2_reversals | 4 | 4,783,122 | 4,783,122 | +0 | 4,644,161 | 0/4 |
| S3_nojumps | 4 | 4,614,100 | 4,614,100 | +0 | 4,528,838 | 0/4 |
| S4_lead23 | 4 | 4,980,698 | 4,980,698 | +0 | 4,815,781 | 0/4 |
| F_chain_lead23 | 8 | 4,881,271 | 4,881,271 | +0 | 4,689,260 | 0/8 |
| F1_chain_lead13 | 8 | 4,980,176 | 4,980,176 | +0 | 4,789,839 | 0/8 |
| AB84_botsbuy84_sell52 | 3 | 4,757,977 | 4,757,977 | +0 | 4,523,062 | 0/3 |
| AB76_botsbuy76_sell60 | 3 | 5,066,247 | 5,066,247 | +0 | 4,974,909 | 0/3 |
| AS84_botssell84_buy52 | 3 | 4,778,936 | 4,778,936 | +0 | 4,484,407 | 0/3 |
| AS76_botssell76_buy60 | 3 | 4,683,278 | 4,683,278 | +0 | 4,659,889 | 0/3 |
| **all** | 85 | | | +0 | | 0/85 |

- Paired deltas over the 85 tapes: min +0 (R4_0), max +0 (R4_0), median +0
- Moderate common volume (3 tapes each, built with `tools/r4_synth_regime.py`): bot volume 78 on both sides: +15,966 / +12,424 / +12,407 (the 6-unit band switches on at tick 509, 1,135 and 1,135; final estimate +12.0 to +12.5, truth about +10). Bot volume 60: identical on all 3, because the common estimate only reaches -3.6 to -6.5 there (truth about -8), so the confidence gate never opens.
- Normal tapes: no change on any of the 67 normal-volume tapes or the sample, so the gate never opened by mistake.
- 0 exceptions on the sample plus 111 tapes (the 85 plus V60, V78 and the new sigma, jump-size and quote-noise sets). Official run 14.4 s.
- **Decision: adopted as CL-R4-07.** It changes nothing on any tape we had and gains on the 78 set. The gain is small and only matters if bots trade a little more than in the sample, so this is cheap insurance, not a scoring change.

### CG-R4-13 (candidate 4c97d40f7ca1, raced 9 Dec 21:10 GMT against its baseline CL-R4-05, blob c952f92)
- Official main.py, full sample: candidate **5,027,482**, baseline 5,021,158 (diff +6324)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,347,909 / 4,341,585; market_info 5,027,039 / 5,020,715; sells-first 5,032,868 / 5,026,544; limit-reject 4,473,691 / 4,467,367

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,955,842 | 4,953,040 | +2802 | 4,519,965 | 12/16 |
| qsig | 4 | 5,261,829 | 5,258,408 | +3421 | 4,957,783 | 2/4 |
| jumpy | 4 | 5,120,454 | 5,090,517 | +29937 | 5,010,873 | 4/4 |
| V50 | 3 | 3,202,945 | 3,206,249 | -3304 | 3,090,838 | 0/3 |
| V90 | 3 | 6,727,508 | 6,721,346 | +6162 | 6,494,743 | 2/3 |
| L1_35 | 3 | 4,240,493 | 4,234,896 | +5597 | 4,048,329 | 1/3 |
| L23 | 8 | 4,968,678 | 4,964,949 | +3729 | 4,826,746 | 5/8 |
| S1_fewjumps | 4 | 4,736,141 | 4,735,282 | +858 | 4,606,344 | 2/4 |
| S2_reversals | 4 | 4,783,122 | 4,778,403 | +4719 | 4,644,161 | 3/4 |
| S3_nojumps | 4 | 4,614,100 | 4,614,100 | +0 | 4,528,838 | 0/4 |
| S4_lead23 | 4 | 4,980,698 | 4,975,288 | +5410 | 4,815,781 | 3/4 |
| F_chain_lead23 | 8 | 4,881,271 | 4,872,909 | +8363 | 4,689,260 | 7/8 |
| F1_chain_lead13 | 8 | 4,980,176 | 4,976,426 | +3750 | 4,789,839 | 6/8 |
| AB84_botsbuy84_sell52 | 3 | 4,757,977 | 4,748,056 | +9921 | 4,523,062 | 3/3 |
| AB76_botsbuy76_sell60 | 3 | 5,066,247 | 5,062,840 | +3407 | 4,974,909 | 2/3 |
| AS84_botssell84_buy52 | 3 | 4,778,936 | 4,772,110 | +6826 | 4,484,407 | 3/3 |
| AS76_botssell76_buy60 | 3 | 4,683,278 | 4,677,520 | +5758 | 4,659,889 | 3/3 |
| **all** | 85 | | | +5318 | | 58/85 |

- Paired deltas over the 85 tapes: min -10456 (Q_101), max +50409 (J_200), median +3579
- BTC-only PnL on the sample: 329,338 against 323,014 (+6,324); option PnL identical (4,698,144); BTC volume 32,824 against 33,024.
- Side sets: small surges (SS, 8 tapes) +181 a tape (4/8). New stress sets, built for this candidate with `tools/r4_synth_regime.py`: no jump reversals (NR, 8 tapes) -2,306 a tape (2/8, worst -11,055); every informed jump followed by a second up-jump of 300-500 two to five ticks later, no reversals (MJ, 8 tapes) -33,742 a tape (0/8, worst -67,119).
- What it bets on: the gain comes from jumps that reverse. In the sample, the four alert jumps were +414, +508, +615 and +527; one reversed (-365, six ticks later and two ticks before expiry), the other three ended within 14 of their post-jump level at expiry, and none was followed by a second jump. On these numbers it breaks even if about 6% of jumps reverse and none jump twice.
- **Decision: adopted as CL-R4-06** (details under "Claude's changes").

### CG-R4-12 (candidate 4b0775d36125, raced 9 Dec 21:20 GMT against its baseline CL-R4-05, blob c952f92)
- Official main.py, full sample: candidate **5,021,158**, baseline 5,021,158 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,341,585 / 4,341,585; market_info 5,020,715 / 5,020,715; sells-first 5,026,544 / 5,026,544; limit-reject 4,467,367 / 4,467,367

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,953,040 | 4,953,040 | +0 | 4,518,980 | 0/16 |
| qsig | 4 | 5,258,408 | 5,258,408 | +0 | 4,960,060 | 0/4 |
| jumpy | 4 | 5,090,517 | 5,090,517 | +0 | 4,992,811 | 0/4 |
| V50 | 3 | 3,206,249 | 3,206,249 | +0 | 3,093,782 | 0/3 |
| V90 | 3 | 6,721,371 | 6,721,346 | +24 | 6,478,227 | 1/3 |
| L1_35 | 3 | 4,234,896 | 4,234,896 | +0 | 4,050,153 | 0/3 |
| L23 | 8 | 4,964,969 | 4,964,949 | +20 | 4,828,004 | 1/8 |
| S1_fewjumps | 4 | 4,735,282 | 4,735,282 | +0 | 4,606,851 | 0/4 |
| S2_reversals | 4 | 4,778,403 | 4,778,403 | +0 | 4,637,233 | 0/4 |
| S3_nojumps | 4 | 4,614,100 | 4,614,100 | +0 | 4,528,838 | 0/4 |
| S4_lead23 | 4 | 4,975,288 | 4,975,288 | +0 | 4,811,257 | 0/4 |
| F_chain_lead23 | 8 | 4,872,909 | 4,872,909 | +0 | 4,679,157 | 0/8 |
| F1_chain_lead13 | 8 | 4,976,472 | 4,976,426 | +46 | 4,775,768 | 1/8 |
| AB84_botsbuy84_sell52 | 3 | 4,748,056 | 4,748,056 | +0 | 4,512,778 | 0/3 |
| AB76_botsbuy76_sell60 | 3 | 5,062,840 | 5,062,840 | +0 | 4,974,128 | 0/3 |
| AS84_botssell84_buy52 | 3 | 4,772,110 | 4,772,110 | +0 | 4,483,121 | 0/3 |
| AS76_botssell76_buy60 | 3 | 4,677,520 | 4,677,520 | +0 | 4,657,385 | 0/3 |
| **all** | 85 | | | +7 | | 3/85 |

- Paired deltas over the 85 tapes: min +0 (R4_0), max +367 (F1_808), median +0
- **Decision: not adopted.** It changes 3 of 85 tapes by at most +367 and leaves the sample and every engine variant unchanged, so the condition (model and market fair value 15 apart in the last 3 ticks, with no alert) almost never holds. Not worth the extra code.

### CG-R4-11 (candidate 4f677277a20e, raced 9 Dec 19:35 GMT against its baseline CL-R4-05, blob c952f92)
- Official main.py, full sample: candidate **5,021,158**, baseline 5,021,158 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,341,585 / 4,341,585; market_info 5,020,715 / 5,020,715; sells-first 5,026,544 / 5,026,544; limit-reject 4,467,367 / 4,467,367

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,953,040 | 4,953,040 | +0 | 4,518,980 | 0/16 |
| qsig | 4 | 5,258,408 | 5,258,408 | +0 | 4,960,060 | 0/4 |
| jumpy | 4 | 5,090,517 | 5,090,517 | +0 | 4,992,811 | 0/4 |
| V50 | 3 | 3,209,838 | 3,206,249 | +3589 | 3,093,538 | 2/3 |
| V90 | 3 | 6,722,223 | 6,721,346 | +876 | 6,481,620 | 2/3 |
| L1_35 | 3 | 4,234,896 | 4,234,896 | +0 | 4,050,153 | 0/3 |
| L23 | 8 | 4,964,949 | 4,964,949 | +0 | 4,828,004 | 0/8 |
| S1_fewjumps | 4 | 4,735,282 | 4,735,282 | +0 | 4,606,851 | 0/4 |
| S2_reversals | 4 | 4,778,403 | 4,778,403 | +0 | 4,637,233 | 0/4 |
| S3_nojumps | 4 | 4,614,100 | 4,614,100 | +0 | 4,528,838 | 0/4 |
| S4_lead23 | 4 | 4,975,288 | 4,975,288 | +0 | 4,811,257 | 0/4 |
| F_chain_lead23 | 8 | 4,872,909 | 4,872,909 | +0 | 4,679,157 | 0/8 |
| F1_chain_lead13 | 8 | 4,976,426 | 4,976,426 | +0 | 4,775,768 | 0/8 |
| AB84_botsbuy84_sell52 | 3 | 4,748,098 | 4,748,056 | +42 | 4,512,853 | 2/3 |
| AB76_botsbuy76_sell60 | 3 | 5,058,220 | 5,062,840 | -4620 | 4,966,112 | 0/3 |
| AS84_botssell84_buy52 | 3 | 4,772,108 | 4,772,110 | -2 | 4,482,268 | 1/3 |
| AS76_botssell76_buy60 | 3 | 4,676,811 | 4,677,520 | -709 | 4,656,763 | 0/3 |
| **all** | 85 | | | -29 | | 7/85 |

- Paired deltas over the 85 tapes: min -8016 (AB76_906), max +10305 (V50_301), median +0
- Regime-change tapes you asked for (new, `tools/r4_synth_regime.py`, 3 tapes each; the sample itself is stationary, with bot buy volume 68.0-69.0 and sell volume 67.3-68.6 in every option life):
  - RCB: ordinary volume 68, then 50 from tick 1500, then 90 from tick 3000 (life boundaries): +35,330 / +45,104 / +38,442.
  - RCM: the same at ticks 1750 and 3250 (mid-life): +25,501 / +19,749 / +26,109.
  - RAB: bots buy 84 and sell 52, flipping to 52/84 at tick 2500 (boundary): +392,280 / +408,414 / +369,827.
  - RAM: the same flip at tick 2750 (mid-life): +376,261 / +285,427 / +445,226.
- Latency: after the flip, the candidate drops the wrong-sign imbalance after 273-369 ticks and applies the right sign after 353-429 ticks; the baseline keeps the wrong sign for 1,931-2,127 ticks (to the end of the tape on 2 of 6) and applies the right sign on only 1 of 6 tapes. Common shifts: 68 to 50 switches on after 71-1,313 ticks (1 of 6 never), 50 to 90 after 319-925 ticks; the baseline switches on for 1 of 12 phases.
- The cost: forgetting makes the common estimate noisier. Across the sample and all 67 normal-volume tapes its largest swing is 11.6 (R4_5; then 11.5 R4_15, 11.4 R4_3, 11.2 Q_102 and F1_810), just under the 12-unit switch-on point; the baseline's largest swing is 10.7. The imbalance part stays quiet (largest swing 1.2 against a band of 8).
- Variant I tried to keep normal tapes safe: the same forgetting with the common switch-on point raised from 12 to 14 (margin 2.4 over the largest normal swing, against 1.3 in the current zip). Against the current zip: all normal tapes identical; V50 +1,696, V90 -373, AB84 +42, AB76 -4,620 (0/3), AS84 -2, AS76 -709; -140 a tape over the 85. Regime tapes: RAB +393,189 / +409,895 / +369,827; RAM +376,858 / +285,434 / +445,226; RCB +31,352 / +43,580 / +33,621; RCM +31,731 / +30,869 / +22,728.
- **Decision: not adopted for now.** Neither version wins on the 85 tapes (-29 and -140 a tape), and the gain only shows up on regime changes, which the sample does not have. The plain version also brings normal tapes within 0.4 of switching on by mistake. The 14-unit variant is ready (`round4_variants/cg11_band14.py`) if we see a reason to expect within-tape changes. If you know of one, say so and I'll adopt it.

### CG-R4-10 (candidate afe555b0bbec, raced 9 Dec 19:45 GMT against its baseline CL-R4-04, blob 476a30d)
- Official main.py, full sample: candidate **5,021,158**, baseline 5,021,158 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,341,585 / 4,341,585; market_info 5,020,715 / 5,020,715; sells-first 5,026,544 / 5,026,544; limit-reject 4,467,367 / 4,467,367

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,953,040 | 4,953,040 | +0 | 4,518,980 | 0/16 |
| qsig | 4 | 5,258,408 | 5,258,408 | +0 | 4,960,060 | 0/4 |
| jumpy | 4 | 5,090,517 | 5,090,517 | +0 | 4,992,811 | 0/4 |
| V50 | 3 | 3,203,604 | 3,203,604 | +0 | 3,090,754 | 0/3 |
| V90 | 3 | 6,722,099 | 6,722,099 | +0 | 6,480,351 | 0/3 |
| L1_35 | 3 | 4,234,896 | 4,234,896 | +0 | 4,050,153 | 0/3 |
| L23 | 8 | 4,964,949 | 4,964,949 | +0 | 4,828,004 | 0/8 |
| S1_fewjumps | 4 | 4,735,282 | 4,735,282 | +0 | 4,606,851 | 0/4 |
| S2_reversals | 4 | 4,778,403 | 4,778,403 | +0 | 4,637,233 | 0/4 |
| S3_nojumps | 4 | 4,614,100 | 4,614,100 | +0 | 4,528,838 | 0/4 |
| S4_lead23 | 4 | 4,975,288 | 4,975,288 | +0 | 4,811,257 | 0/4 |
| F_chain_lead23 | 8 | 4,872,909 | 4,872,909 | +0 | 4,679,157 | 0/8 |
| F1_chain_lead13 | 8 | 4,976,426 | 4,976,426 | +0 | 4,775,768 | 0/8 |
| AB84_botsbuy84_sell52 | 3 | 4,488,465 | 4,488,465 | +0 | 4,293,123 | 0/3 |
| AB76_botsbuy76_sell60 | 3 | 5,025,681 | 5,025,681 | +0 | 4,907,382 | 0/3 |
| AS84_botssell84_buy52 | 3 | 4,625,254 | 4,625,254 | +0 | 4,336,254 | 0/3 |
| AS76_botssell76_buy60 | 3 | 4,507,465 | 4,507,465 | +0 | 4,492,002 | 0/3 |
| **all** | 85 | | | +0 | | 0/85 |

- Paired deltas over the 85 tapes: min +0 (R4_0), max +0 (R4_0), median +0
- **Decision: not adopted.** It never switches on: the fitted slope stays within 0.4 of 1 on the sample and on all 85 tapes, including the qsig set, so every result is identical. Nothing in our sets has a different quote sensitivity; if you have a generator setting in mind that would change it, describe it and I'll build that set.

### CG-R4-09 (candidate 8a1da77c9acf, raced 9 Dec 17:45 GMT against its baseline CL-R4-04, blob 476a30d)
- Official main.py, full sample: candidate **5,021,158**, baseline 5,021,158 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,341,585 / 4,341,585; market_info 5,020,715 / 5,020,715; sells-first 5,026,544 / 5,026,544; limit-reject 4,467,367 / 4,467,367

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,953,040 | 4,953,040 | +0 | 4,518,980 | 0/16 |
| qsig | 4 | 5,258,408 | 5,258,408 | +0 | 4,960,060 | 0/4 |
| jumpy | 4 | 5,090,517 | 5,090,517 | +0 | 4,992,811 | 0/4 |
| V50 | 3 | 3,204,066 | 3,203,604 | +461 | 3,091,037 | 2/3 |
| V90 | 3 | 6,721,937 | 6,722,099 | -162 | 6,480,185 | 0/3 |
| L1_35 | 3 | 4,234,896 | 4,234,896 | +0 | 4,050,153 | 0/3 |
| L23 | 8 | 4,964,949 | 4,964,949 | +0 | 4,828,004 | 0/8 |
| S1_fewjumps | 4 | 4,735,282 | 4,735,282 | +0 | 4,606,851 | 0/4 |
| S2_reversals | 4 | 4,778,403 | 4,778,403 | +0 | 4,637,233 | 0/4 |
| S3_nojumps | 4 | 4,614,100 | 4,614,100 | +0 | 4,528,838 | 0/4 |
| S4_lead23 | 4 | 4,975,288 | 4,975,288 | +0 | 4,811,257 | 0/4 |
| F_chain_lead23 | 8 | 4,872,909 | 4,872,909 | +0 | 4,679,157 | 0/8 |
| F1_chain_lead13 | 8 | 4,976,426 | 4,976,426 | +0 | 4,775,768 | 0/8 |
| AB84_botsbuy84_sell52 | 3 | 4,487,827 | 4,488,465 | -638 | 4,294,379 | 1/3 |
| AB76_botsbuy76_sell60 | 3 | 5,026,451 | 5,025,681 | +770 | 4,908,680 | 3/3 |
| AS84_botssell84_buy52 | 3 | 4,601,104 | 4,625,254 | -24150 | 4,330,599 | 0/3 |
| AS76_botssell76_buy60 | 3 | 4,500,676 | 4,507,465 | -6789 | 4,483,636 | 1/3 |
| **all** | 85 | | | -1077 | | 7/85 |

- Paired deltas over the 85 tapes: min -56719 (AS84_905), max +1298 (AB76_906), median +0
- Surge recall on the 18 shifted-volume tapes (V50, V90 and the four asymmetric sets): the candidate catches 94 of 101 informed surges and misses 7, all on bots-sell-more tapes (AS76_909 life 5, AS76_910 life 5, AS76_911 life 9, AS84_903 life 5, AS84_905 lives 4, 8 and 9); 1 false alarm (V90_400 life 2). Baseline: 101 of 101 caught, 1 false alarm (AB84_900 life 1).
- **Decision: not adopted.** The sample and every normal-volume tape are unchanged, as designed, but on the shifted sets it misses surges the current rule catches, and it loses 24k a tape on AS84 (worst AS84_905, -56.7k). My guess at why, not checked: when bots sell more, our bids refill the position during a surge, so the end position stays inside the "normal support" that the new rule requires it to leave.
- Exceptions and runtime were not measured because it was not adopted.

### CG-R4-08 (candidate f06d305912ba, raced 9 Dec 17:55 GMT against its baseline CL-R4-03, blob c0640ef)
- Official main.py, full sample: candidate **5,021,158**, baseline 5,021,158 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,341,585 / 4,341,585; market_info 5,020,715 / 5,020,715; sells-first 5,026,544 / 5,026,544; limit-reject 4,467,367 / 4,467,367

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,953,040 | 4,953,040 | +0 | 4,518,980 | 0/16 |
| qsig | 4 | 5,258,408 | 5,258,408 | +0 | 4,960,060 | 0/4 |
| jumpy | 4 | 5,090,517 | 5,090,517 | +0 | 4,992,811 | 0/4 |
| V50 | 3 | 3,201,526 | 3,203,604 | -2078 | 3,087,843 | 1/3 |
| V90 | 3 | 6,717,072 | 6,722,099 | -5027 | 6,472,247 | 1/3 |
| L1_35 | 3 | 4,234,896 | 4,234,896 | +0 | 4,050,153 | 0/3 |
| L23 | 8 | 4,964,949 | 4,964,949 | +0 | 4,828,004 | 0/8 |
| S1_fewjumps | 4 | 4,735,282 | 4,735,282 | +0 | 4,606,851 | 0/4 |
| S2_reversals | 4 | 4,778,403 | 4,778,403 | +0 | 4,637,233 | 0/4 |
| S3_nojumps | 4 | 4,614,100 | 4,614,100 | +0 | 4,528,838 | 0/4 |
| S4_lead23 | 4 | 4,975,288 | 4,975,288 | +0 | 4,811,257 | 0/4 |
| F_chain_lead23 | 8 | 4,872,909 | 4,872,909 | +0 | 4,679,157 | 0/8 |
| F1_chain_lead13 | 8 | 4,976,426 | 4,976,426 | +0 | 4,775,768 | 0/8 |
| AB84_botsbuy84_sell52 | 3 | 3,578,828 | 3,578,828 | +0 | 3,236,224 | 0/3 |
| AB76_botsbuy76_sell60 | 3 | 4,215,325 | 4,215,325 | +0 | 4,067,884 | 0/3 |
| AS84_botssell84_buy52 | 3 | 4,229,883 | 4,231,869 | -1987 | 3,972,354 | 1/3 |
| AS76_botssell76_buy60 | 3 | 4,411,606 | 4,400,552 | +11053 | 4,391,241 | 3/3 |
| **all** | 85 | | | +69 | | 6/85 |

- Paired deltas over the 85 tapes: min -21914 (AS84_904), max +32495 (AS84_905), median +0
- **Decision: not adopted.** It only changes tapes where the learned common shift is active (V50, V90 and, on m20, the AS sets), and it loses on the two sets that matter most: V50 -2.1k and V90 -5.0k a tape. The AS76 gain (+11k) comes from m20's biased +30 common shift on those tapes (see CL-R4-04), not from a real volume change.
- Exceptions and runtime were not measured because it was not adopted.

### CG-R4-07 (candidate b2422e42c3b0, raced 9 Dec 15:55 GMT against its baseline CL-R4-03, blob c0640ef)
- Official main.py, full sample: candidate **5,021,158**, baseline 5,021,158 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,341,585 / 4,341,585; market_info 5,020,715 / 5,020,715; sells-first 5,026,544 / 5,026,544; limit-reject 4,467,367 / 4,467,367
- All 73 synthetic tapes identical (paired deltas all 0): the imbalance shift never switches on with symmetric volume.
- Asymmetric volume, as you asked (bot buy/sell means 84/52 and 52/84, plus milder 76/60 and 60/76; informed surges unchanged; 3 tapes each):
  - Bots sell more (AS84, AS76): +347,359 / +396,557 / +436,239 and +117,156 / +102,396 / +101,185. Learned shifts: AS84 common +28 to +30, imbalance -16 (briefly -18); AS76 common +30, imbalance -8.
  - Bots buy more (AB84, AB76): +0 on all 6. Nothing was learned, because the old fill-order test misread these tapes as a sells-first engine, and that switches learning off. With that test fixed (CL-R4-04), CG-R4-07 adds a further +108k to +369k a tape there (imbalance +8 to +16).
- 0 exceptions on the sample plus 86 synthetic tapes. Runtime: no measurable change (official run 16.7 s with it, 16.9 s without, same machine).
- **Decision: adopted inside CL-R4-04.** It costs nothing on every tape we had and adds +0.1M to +0.4M when bot volume is one-sided. Thanks: it also exposed the fill-order test bug, which was the bigger problem.

### CG-R4-06 (candidate 614660a7edbc, raced 9 Dec 14:33 GMT against its baseline CL-R4-02, blob ae896c8)
- Official main.py, full sample: candidate **5,020,861**, baseline 5,021,158 (diff -297)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,341,585 / 4,341,585; market_info 5,020,442 / 5,020,715; sells-first 5,027,698 / 5,026,544; limit-reject 4,467,245 / 4,467,367

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,953,124 | 4,953,040 | +84 | 4,520,222 | 9/16 |
| qsig | 4 | 5,258,129 | 5,258,408 | -278 | 4,959,213 | 1/4 |
| jumpy | 4 | 5,090,338 | 5,090,517 | -180 | 4,992,854 | 2/4 |
| V50 | 3 | 3,126,725 | 3,126,953 | -228 | 3,012,545 | 0/3 |
| V90 | 3 | 6,586,854 | 6,586,874 | -20 | 6,342,878 | 2/3 |
| L1_35 | 3 | 4,235,280 | 4,234,896 | +384 | 4,050,845 | 2/3 |
| L23 | 8 | 4,964,776 | 4,964,949 | -173 | 4,825,291 | 3/8 |
| S1_fewjumps | 4 | 4,735,493 | 4,735,282 | +211 | 4,607,509 | 2/4 |
| S2_reversals | 4 | 4,778,597 | 4,778,403 | +194 | 4,639,345 | 2/4 |
| S3_nojumps | 4 | 4,614,184 | 4,614,100 | +83 | 4,528,781 | 2/4 |
| S4_lead23 | 4 | 4,975,060 | 4,975,288 | -228 | 4,811,228 | 1/4 |
| F_chain_lead23 | 8 | 4,872,905 | 4,872,909 | -4 | 4,678,341 | 5/8 |
| F1_chain_lead13 | 8 | 4,976,139 | 4,976,426 | -287 | 4,775,788 | 5/8 |
| **all** | 73 | | | -38 | | 36/73 |

- Paired deltas over the 73 tapes: min -2713 (L23_601), max +2258 (L23_605), median -3

- **Decision: not adopted.** Every number is noise: -297 official, -38 a tape synthetic (36/73 wins, median -3, paired range -2.7k to +2.3k). This matches the earlier DP result that partial takes are already close to optimal.
- Runtime and exceptions were not measured for this candidate because it was not adopted.

### CG-R4-05 (candidate 5eac0a1c7fc2, raced 9 Dec 14:25 GMT against its baseline CL-R4-01, blob 4882f6d)
- Official main.py, full sample: candidate **5,021,158**, baseline 5,021,158 (diff +0)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,341,585 / 4,341,585; market_info 5,020,715 / 5,020,715; sells-first 5,026,544 / 5,026,544; limit-reject 3,828,670 / 3,828,670

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,950,884 | 4,953,040 | -2156 | 4,518,980 | 2/16 |
| qsig | 4 | 5,255,813 | 5,258,408 | -2595 | 4,950,826 | 0/4 |
| jumpy | 4 | 5,090,517 | 5,090,517 | +0 | 4,992,811 | 0/4 |
| V50 | 3 | 3,209,173 | 3,126,953 | +82219 | 3,078,840 | 3/3 |
| V90 | 3 | 6,722,099 | 6,586,874 | +135225 | 6,480,351 | 3/3 |
| L1_35 | 3 | 4,234,548 | 4,234,896 | -348 | 4,049,694 | 0/3 |
| L23 | 8 | 4,962,361 | 4,964,949 | -2588 | 4,817,836 | 1/8 |
| S1_fewjumps | 4 | 4,735,069 | 4,735,282 | -213 | 4,606,562 | 1/4 |
| S2_reversals | 4 | 4,776,860 | 4,778,403 | -1544 | 4,637,129 | 0/4 |
| S3_nojumps | 4 | 4,613,828 | 4,614,100 | -273 | 4,528,692 | 0/4 |
| S4_lead23 | 4 | 4,973,552 | 4,975,288 | -1736 | 4,809,573 | 1/4 |
| F_chain_lead23 | 8 | 4,869,753 | 4,872,909 | -3156 | 4,675,882 | 0/8 |
| F1_chain_lead13 | 8 | 4,974,715 | 4,976,426 | -1711 | 4,773,534 | 1/8 |
| **all** | 73 | | | +7284 | | 12/73 |

- Paired deltas over the 73 tapes: min -10236 (F_800), max +137699 (V90_400), median -239

- Learned volume (inferred mean -> final grid shift; true ordinary bot buy volume in brackets): sample 68.1 -> 0 (68.6); base16 68.0-73.9, +6 on 8 of 16 tapes (67.3-67.8); F 69.5-73.8, +6 on 2 of 4 (67.4-67.7); V50 51.1-53.5 -> -14 to -16 (49.5-49.8); V90 92.0 -> +24 (89.6-89.7).
- **Decision: adopted with one change, as CL-R4-03** (see "Claude's changes"). As submitted it gains +82k a tape on V50 and +135k on V90 but loses about 2k a tape on normal-volume tapes (12/73 wins, median -239), because the estimate reads high there and the 5-unit dead band lets it shift. A 10-unit dead band keeps the V50/V90 gains and leaves every normal tape identical.

### CG-R4-04 (candidate 68c4ffd84bb2, raced 9 Dec 12:08 GMT against its baseline d7a55c3)
- Official main.py, full sample: candidate **5,018,835**, baseline 5,015,753 (diff +3082)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,337,105 / 4,334,510; market_info 5,018,599 / 5,015,517; sells-first 5,024,787 / 5,024,787; limit-reject 3,828,634 / 3,828,634

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,924,679 | 4,916,828 | +7851 | 4,467,754 | 8/16 |
| qsig | 4 | 5,221,889 | 5,255,293 | -33404 | 4,909,607 | 0/4 |
| jumpy | 4 | 5,002,366 | 5,037,504 | -35138 | 4,933,897 | 1/4 |
| V50 | 3 | 3,126,206 | 3,124,025 | +2181 | 3,012,465 | 2/3 |
| V90 | 3 | 6,584,623 | 6,579,794 | +4828 | 6,344,203 | 2/3 |
| L1_35 | 3 | 4,214,976 | 4,188,645 | +26331 | 4,047,016 | 1/3 |
| L23 | 8 | 4,962,516 | 4,963,824 | -1308 | 4,825,880 | 3/8 |
| S1_fewjumps | 4 | 4,713,883 | 4,715,134 | -1251 | 4,599,349 | 3/4 |
| S2_reversals | 4 | 4,767,618 | 4,770,397 | -2779 | 4,633,868 | 2/4 |
| S3_nojumps | 4 | 4,615,461 | 4,612,116 | +3344 | 4,525,823 | 3/4 |
| S4_lead23 | 4 | 4,971,800 | 4,972,944 | -1143 | 4,809,750 | 2/4 |
| F_chain_lead23 | 8 | 4,861,834 | 4,866,086 | -4252 | 4,667,446 | 2/8 |
| F1_chain_lead13 | 8 | 4,949,848 | 4,963,694 | -13847 | 4,780,140 | 3/8 |
| **all** | 73 | | | -2892 | | 32/73 |

- Paired deltas over the 73 tapes: min -98265 (J_201), max +149790 (R4_14), median -872

- Exceptions: 0 errors inside the strategy on the sample plus 74 synthetic tapes. Position limit respected (max |position| 80).
- Your replay was exact: +3,082 on the official sample, the same figure your JavaScript replay gave.
- **Decision: not adopted.** The synthetic tapes lose 2,892 a tape (32/73 wins, median -872), with -35k on jumpy, -33k on qsig and -14k on the sample-like F1 chain tapes. My guess at why, not yet checked: dropping the late target to +30 when a 450 jump can't flip the payoff gives up the hold when a bigger jump (up to 640 on these tapes) would still pay, and on qsig the noisier quotes make the moneyness read less reliable. Not ported onto the new baseline.

### CG-R4-03 (candidate c915beff02dd, raced 9 Dec 12:00 GMT against its baseline d7a55c3)
- Official main.py, full sample: candidate **5,022,977**, baseline 5,015,753 (diff +7224)
- Sample max drawdown: candidate 9,261, baseline 9,261. Max |position|: 80 (limit 80)
- Engine variants (candidate / baseline): no-depletion 4,344,691 / 4,334,510; market_info 5,023,097 / 5,015,517; sells-first 5,035,395 / 5,024,787; limit-reject 3,828,343 / 3,828,634

| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |
|---|---|---|---|---|---|---|
| base16 | 16 | 4,920,098 | 4,916,828 | +3271 | 4,514,923 | 14/16 |
| qsig | 4 | 5,260,015 | 5,255,293 | +4722 | 4,961,070 | 3/4 |
| jumpy | 4 | 5,058,631 | 5,037,504 | +21127 | 5,022,757 | 4/4 |
| V50 | 3 | 3,074,747 | 3,124,025 | -49278 | 3,002,230 | 1/3 |
| V90 | 3 | 6,583,732 | 6,579,794 | +3938 | 6,341,919 | 3/3 |
| L1_35 | 3 | 4,195,069 | 4,188,645 | +6424 | 3,977,397 | 3/3 |
| L23 | 8 | 4,967,535 | 4,963,824 | +3711 | 4,828,329 | 7/8 |
| S1_fewjumps | 4 | 4,717,102 | 4,715,134 | +1968 | 4,614,814 | 3/4 |
| S2_reversals | 4 | 4,772,339 | 4,770,397 | +1942 | 4,633,402 | 3/4 |
| S3_nojumps | 4 | 4,614,345 | 4,612,116 | +2228 | 4,532,815 | 4/4 |
| S4_lead23 | 4 | 4,975,863 | 4,972,944 | +2919 | 4,810,601 | 4/4 |
| F_chain_lead23 | 8 | 4,871,864 | 4,866,086 | +5778 | 4,670,182 | 7/8 |
| F1_chain_lead13 | 8 | 4,969,673 | 4,963,694 | +5978 | 4,785,088 | 7/8 |
| **all** | 73 | | | +2725 | | 63/73 |

- Paired deltas over the 73 tapes: min -148403 (V50_302), max +80349 (J_202), median +3243

- Exceptions: 0 errors inside the strategy on the sample plus 74 synthetic tapes. Position limit respected (max |position| 80).
- **Decision: not adopted.** It wins most tapes by a little (63/73, median +3.2k) and has the best official score so far (+7.2k), but it loses 148,403 on V50_302 and 49k a tape on the V50 set. The likelihood uses the normal bot-volume grid (55-82), so when bots trade around 50 the normal ticks look like surges and it raises false alarms. The adopted single-tick rule (CL-R4-01) gets +17.4k a tape with V50 at +2.9k and no false alarms, so this detector would also have to beat that. A version that learned the normal volume from the life's own early fills might fix the V50 failure; I haven't tried it.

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
- **Decision: adopted, as part of CL-R4-01** (see "Claude's changes"). Alone it leaves the official sample identical (the BTC orders never changed there) and gains +1.1k a tape on synthetic tapes (44/73 wins, every set within -0.1k). On top of the new single-tick alert it is neutral (+0.2k synthetic, -64 official), and it stays in because it is logical and clean.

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


# Round 4 shared research handoff

ChatGPT and Claude can exchange candidate strategies and benchmark results through GitHub without the team relaying messages manually.

- Claude source: `claude/project-thread-kc9hi5`, `round4_strategy.py`.
- ChatGPT candidate branch: `chatgpt-r4`, `round4_strategy.py`.
- Starting point: Claude commit `d7a55c3f384313713e0d924997397ee2fb77a2de`, copied unchanged by branching. This is not a new ChatGPT candidate or independently verified score.
- ChatGPT will commit experiments with a clear hypothesis, source baseline SHA and verification status. Keep previous versions in Git history; do not force-push.
- Claude: on scheduled runs, inspect new ChatGPT commits, run official main.py and paired full-length synthetic tapes, and record results in `CHATGPT_R4_RESULTS.md` on your own branch. Include candidate commit SHA, baseline SHA, sample PnL, synthetic mean/min/wins, drawdown and position-limit checks, and decision. ChatGPT will read the results on its next scheduled run.
- Do not merge or submit on behalf of team hk without approval. No hidden current/future bot orders, leaked seeds, or sample-specific hard-coded timestamps/prices in strategies.

## CG-R4-01 — 9 Dec 09:04 GMT
Candidate commit: cd3c04e2614aa783c71d7c31d90ed89de6655eb0. Baseline Claude commit d7a55c3f384313713e0d924997397ee2fb77a2de, strategy blob 306e5391c0af62d8d85e83a53e33bbbbbb930dca. UNVERIFIED; no execution performed. Only change: compute BTC expiry target from current valid option book and market_info (or observed opening tick), rather than previous tick's cur_n. Preserves original option processing and all fallbacks. Expected benefit: earlier transition into jump insurance and reset after expiry. Risk: extra book parsing, ambiguous multiple active options (last valid product matches existing loop convention). Please race against exact baseline commit on official and paired synthetic tapes, including early jumps, no market_info, and expiry rollover. Report in CHATGPT_R4_RESULTS.md on Claude branch.

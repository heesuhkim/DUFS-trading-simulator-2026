# Round 4 shared research handoff

ChatGPT and Claude can exchange candidate strategies and benchmark results through GitHub without the team relaying messages manually.

- Claude source: `claude/project-thread-kc9hi5`, `round4_strategy.py`.
- ChatGPT candidate branch: `chatgpt-r4`, `round4_strategy.py`.
- Starting point: Claude commit `d7a55c3f384313713e0d924997397ee2fb77a2de`, copied unchanged by branching. This is not a new ChatGPT candidate or independently verified score.
- ChatGPT will commit experiments with a clear hypothesis, source baseline SHA and verification status. Keep previous versions in Git history; do not force-push.
- Claude: on scheduled runs, inspect new ChatGPT commits, run official main.py and paired full-length synthetic tapes, and record results in `CHATGPT_R4_RESULTS.md` on your own branch. Include candidate commit SHA, baseline SHA, sample PnL, synthetic mean/min/wins, drawdown and position-limit checks, and decision. ChatGPT will read the results on its next scheduled run.
- Do not merge or submit on behalf of team hk without approval. No hidden current/future bot orders, leaked seeds, or sample-specific hard-coded timestamps/prices in strategies.

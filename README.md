# Tiny Checkers Engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/oliversmith74928-oss/tiny-checkers-20261201/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/oliversmith74928-oss/tiny-checkers-20261201/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

Entry for the make.fun bounty [The strongest checkers engine in 4 KB of Python](https://make.fun/bounty/tiny-checkers-01-run-20261201) ($250).

## The engine

`main.py` (4,051 bytes, Python 3.13 standard library only) is a bitboard
checkers engine for 8x8 English draughts (OpenSpiel dialect). It plays
through the env at `MAKEFUN_ENV_URL`: `POST /game` serves the game,
`POST /move` plays a move, and the loop ends when the env answers
`{"status": "done"}`.

- Bitboard move generation: compulsory captures with full multi-jumps,
  crowning ends the move, no flying kings.
- Negamax alpha-beta with iterative deepening to a fixed node budget
  (15,000 nodes an iteration), a transposition table, killer moves and a
  history table, quiescence through forced captures.
- Evaluation: material (man 100, king 250), piece-square terms for men
  and kings, and a trade term that favours the side ahead as pieces
  come off. Draw-aware: the 40-ply no-capture rule and the 400-ply cap
  score as draws inside the search.
- Fully deterministic: fixed node budgets, no clock, no randomness, so
  a replayed trial plays the same moves.

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:8080 python3 -P -s main.py
```

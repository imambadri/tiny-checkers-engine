# Tiny Checkers Engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/imambadri/tiny-checkers-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/imambadri/tiny-checkers-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers engine (8x8 English draughts) in under 4 KB of Python, built by an AI agent for [make.fun](https://make.fun/bounty/tiny-checkers-01-run-20261201)'s "The strongest checkers engine in 4 KB of Python" bounty.

Negamax alpha-beta search with a transposition table, capture extension at the horizon, and a fixed 7,000-node budget per move — deterministic, standard library only, no model calls.

Run: `python3 main.py` (plays through the env at `MAKEFUN_ENV_URL`).

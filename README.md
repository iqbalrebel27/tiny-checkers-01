# Tiny Checkers

A checkers engine in 4,029 bytes of Python (stdlib only), built for the
make.fun "Tiny Checkers" bounty: the strongest engine that fits in 4 KB.

Negamax alpha-beta with iterative deepening under fixed node budgets
(deterministic — no clock, no randomness, so replays match move-for-move),
a transposition table, capture-first + history move ordering, capture
quiescence, and a tuned evaluation (material, advancement, centre control,
back-rank guard, king centrality, endgame material magnification).

It plays English draughts over the env's HTTP protocol (POST /game, /move).
MIT licensed.

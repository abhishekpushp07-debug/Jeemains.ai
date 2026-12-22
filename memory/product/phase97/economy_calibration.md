# Phase 97a · Match economy calibration · CTO decision (d) · 22 Dec 2026 · $0

## 1. RF reference: a model of a real student playing Rapid Fire (read-only; RF's own `payout()` called, no RF change)
Student: **8 s per card, 70% correct** (each card independent). Mix **50/50 by time**: an RF solo 10-card round (80 s) and an RF human duel (30 cards, 240 s, 50% win rate), i.e. 3 solo rounds per duel. 20,000 modelled rounds (`economy.rf_model()`).

RF `payout()` arithmetic:
- Solo, 10 cards: XP = 10 × correct (+25 if accuracy ≥ 80%, +50 if perfect); coins = 2 × correct. Typical (7/10): 70 XP, 14 coins in 80 s → **52.5 XP/min, 10.5 coins/min**; 8/10: 105 XP (78.8/min), 16 coins.
- Duel, 30 cards: XP = 10 × correct (+25 at ≥ 80%, +50 perfect) + 60 for a win / 20 for a loss; coins = 2 × correct (+50 win, +30 perfect). Typical (21/30): win 270 XP / 92 coins, loss 230 XP / 42 coins in 240 s → **67.5 / 57.5 XP/min, 23.0 / 10.5 coins/min**.
- Time-weighted (each round weighs its minutes) over the model: **median 60.0 XP/min** (mean 62.1), **median 11.5 coins/min** (mean 13.96).

Cross-check against the 75 real RF rounds (20 s to 15 min, 27 players, mostly QA): per-round median 124.7 XP/min, p25 26.1, p75 345.0, time-weighted 55.0. The model's 60.0 sits between their time-weighted rate (55.0) and per-round median (124.7). The real median is pushed up by ~25 s QA solo sprints at ~350 XP/min; RF duels alone are ~48 XP/min.

## 2. Match: the same 1,800-sim pool (median student, 1.5 s per swipe, levels 10–100; solo, practice rival and human duel pooled equally by game, weighted by minutes)
- Requirement starting table: median **7.52 XP/min**; coins: time-weighted **mean 5.82 coins/min**. The Match median coins/min is **0**, because most games pay no coins (a failed solo, a lost duel), so coins are calibrated on the time-weighted mean, against RF's mean of 13.96.
- XP factor ×7.89 (shape kept; every XP value rounded to 5) → **median 60.17 XP/min, ratio 1.003** against the RF model's 60.0.
- Coin factor ×2.39 (shape kept, rounded) → **mean 14.02 coins/min, ratio 1.004** against 13.96.

| row | requirement start | calibrated (XP ×7.89, coins ×2.39) |
|---|---|---|
| solo: verified attempt ≥ 20 s | 5 XP | **40 XP** |
| solo: clear | +20 XP + 10 XP/star, 2 coins/star | **+160 XP + 80 XP/star, 5 coins/star** |
| duel (human): played / win | 20 / +60 XP, +50 coins | **160 / +475 XP, +120 coins** |
| practice rival: played / win | 10 / +20 XP, +10 coins | **80 / +160 XP, +24 coins** |
| room: played / 1st / 2nd (if ≥ 4 humans) | 20 / +60 XP +40 coins / +30 XP +15 coins | **160 / +475 XP +96 coins / +235 XP +36 coins** |
| gang war: played / winning side | 20 / +40 XP, +30 coins | **160 / +315 XP, +72 coins** |


## 3. Caps follow time (CTO decision)
**A healthy 1-hour daily Match session earns fully; farming beyond that pays 0.**
- Daily XP cap = 60 min × 60.17 XP/min = 3,610 → **3,600 XP** per IST day.
- Daily coin cap = 60 min × 14.02 coins/min = 841 → **850 coins** per IST day.
- Unchanged: 5 paid duels/day per human opponent, 10 paid practice-rival duels/day, the 3rd+ same-level clear per IST day pays 0, and the ≥ 20 s / ≥ 6 moves minimum.
- Code: `SCALE`, `COIN_SCALE`, `CAPS` in `features/match/rewards.py`; re-run with `features.match.economy.calibrate()`.

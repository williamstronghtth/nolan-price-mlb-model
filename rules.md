# How We Bet — Nolan Price's MLB Model

## The Setup
- **Bankroll:** $1,000
- **Platform:** Hard Rock Bet (primary), Kalshi (comparison)
- **Season:** 2026 MLB, started Mar 28
- **Record:** 0-3, -$25

---

## Two Models, One Goal

### Moneyline Model (ML v2)
**Bet the underdog moneyline when the market is wrong about the pitching matchup.**

The model scores each game out of 14 points. If a game scores **8.0 or higher**, it's a bet. The biggest points come from:
- The dog's pitcher is better than the market thinks (SIERA gap)
- The favorite's pitcher is actually bad (SIERA > 4.0)
- The favorite is missing star hitters from the lineup
- The dog has a strikeout arm (K% > 22%)

**Bet size:** 10% of bankroll ($100 at full scale, $5-20 during testing)

### Run Line Model (RL v2)
**Bet the run line when our expected margin disagrees with the market by 5%+.**

Uses team strength + pitching matchup to estimate "who wins and by how much," then compares to Kalshi's spread prices. If we think a team covers -1.5 at a higher rate than the market says, that's edge.

**Filters:** No September games. No hitter-friendly parks (Coors, Wrigley, etc.)

**Bet size:** 5% of bankroll ($50 at full scale, $5 during testing)

---

## Daily Process

| Time | What Happens |
|------|-------------|
| **11:00 AM ET** | Nolan scrapes FanDuel odds, pitchers, umpires → runs both models → pings Chris on Telegram |
| **Chris decides** | Take it or pass. Text Nolan what you bet. |
| **Nolan logs it** | Bet goes in BET-JOURNAL.md with odds, stake, model score |
| **Next morning** | Results auto-update. P&L tracked. |

---

## The Rules

1. **Chris approves every bet.** Model pings, Chris decides. Nolan never places bets.
2. **Edge or nothing.** If the model says pass, we pass. No gut bets.
3. **Small bets first.** $5-20 until we have 50 bets tracked. Then scale up if WR ≥ 60%.
4. **Track everything.** Every bet, every pass, every shadow pick. The bets we don't make teach us too.
5. **Stop-loss triggers:**
   - 5+ losing streak → pause and review
   - 10% drawdown ($100) → minimum bets only
   - Win rate < 55% after 30 bets → pause the model
6. **MC simulations: 1,000 runs max.** All Monte Carlo simulations cap at 1,000 iterations. Sufficient for stable win % and totals estimates; keeps runtime fast. Never run 10,000 sims.

---

## Where The Edge Comes From

The market prices favorites based on **team reputation and pitcher name.** Our model prices based on **actual pitcher skill (SIERA), lineup composition, and umpire tendencies.**

The gap is biggest when:
- A mid-rotation guy with good SIERA faces a "name" pitcher with bad SIERA
- The favorite's lineup is missing key bats
- The dog is a competitive team (.490+ W%) getting plus money

That's where we bet. Everything else is a pass.

---

## What We're Built On
- 7 books studied, 233 rules extracted
- 12,118 games backtested (2022-2025)
- Walk-forward validated — no lookahead, no overfitting
- p < 0.001 significance on ML v2 backtest

*Updated: 2026-03-30*

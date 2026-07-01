# V7 — MLB Run Line Betting Model

## The Edge

This model identifies high-quality MLB run line bets using a **quality gate** system. It generates signals across all bet types (moneylines, totals, run lines), ranks them, and only executes the run line bets that are stronger than every other signal that day.

**The philosophy:** Don't just find edges — only bet the edges that are the best thing on the board.

---

## Performance (Backtested Sep 2022 – Aug 2025)

| Season | Bets | W | L | Win% | Profit | ROI |
|--------|------|---|---|------|--------|-----|
| 2022 | 4 | 2 | 2 | 50.0% | -$74 | -22.2% |
| 2023 | 38 | 26 | 12 | 68.4% | +$149 | +4.4% |
| 2024 | 42 | 29 | 13 | 69.0% | +$326 | +8.1% |
| 2025 | 19 | 15 | 4 | 78.9% | +$557 | +29.7% |
| **Total** | **103** | **72** | **31** | **69.9%** | **+$958** | **+23.9%** |

**3 out of 4 seasons profitable.** Model improves with more data.

---

## How It Works

### Step 1: Generate Signals
The model analyzes every MLB game using historical data:
- **Moneyline signals** — home/away win probability vs market odds
- **Totals signals** — over/under based on venue, team, pitcher history
- **Run line signals** — historical cover rates, margin patterns

### Step 2: The Quality Gate
Each signal gets a **score = edge × confidence**.

All signal types compete for the top 3 slots per day. This is the key — the competition filters out weak bets. Only the strongest signals survive.

### Step 3: Execute Run Lines Only
Of the top 3 daily signals, we only bet the ones that are **run lines**. Moneylines and totals serve as a quality filter — if a run line signal can't beat them for a top-3 slot, it's not worth betting.

Most days, no run line makes the cut. That's by design. **Patience is the edge.**

---

## The Rules

1. **Run lines only.** No moneylines. No totals. Run lines.
2. **Quality gate.** Only bet run lines that rank in the day's top 3 signals across all types.
3. **Score ≥ 0.05** (edge × confidence). Below this, pass.
4. **Max 3 signals per day.** Even if 5 look good, take the best 3.
5. **One bet per game.** Never double up on the same game.
6. **$80 per bet on a $1,000 bankroll** (8%). Scales proportionally — if bankroll grows to $1,200, bet $96. If it drops to $800, bet $64.
7. **Never risk more than 12% of bankroll** on a single bet.
8. **$1,000 starting bankroll per season.** Reset each year.
9. **No bet without an edge.** If the model says pass, you pass.

---

## Bankroll Management

| Bankroll | Bet Size |
|----------|----------|
| $500 | $40 |
| $800 | $64 |
| $1,000 | $80 |
| $1,200 | $96 |
| $1,500 | $120 |
| $2,000 | $160 |

**Formula:** Bet = $80 × (Current Bankroll ÷ $1,000)

Bets scale up as you win and scale down as you lose. This protects you during losing streaks and maximizes gains during hot months.

---

## What to Expect

- **~40 bets per season** (roughly 1 every 4-5 game days)
- **~70% win rate**
- **Not daily action.** Some weeks you'll bet 3-4 times. Some weeks zero.
- **April is volatile.** Small sample, model is still calibrating. Expect rough starts.
- **July-September is prime time.** Model has the most data and performs best.
- **You will have losing months.** Even at 70%, a 3-bet month can go 1-2. That's variance, not a broken model.

---

## What This Model Does NOT Do

- ❌ Predict game winners (moneylines lose money)
- ❌ Predict totals (over/under is a coin flip)
- ❌ Generate daily action (patience required)
- ❌ Guarantee profits every month
- ❌ Work without discipline

---

## The Books Behind It

This model was built from the principles of 11 books:

- **Superforecasting** (Tetlock) — Only bet your best forecasts
- **Fortune's Formula** (Poundstone) — Kelly criterion, never overbet
- **Statistical Rethinking** (McElreath) — Propagate uncertainty, don't overfit
- **Evidence-Based Technical Analysis** (Aronson) — Walk-forward testing, survive the quality filter

**Key insight from all 11 books:** The edge isn't in predicting more games. It's in knowing which predictions to trust.

---

## Quick Reference Card

```
┌─────────────────────────────────────────┐
│         V7 — MLB RUN LINE MODEL         │
├─────────────────────────────────────────┤
│  Bet Type:     Run Lines Only           │
│  Win Rate:     69.9% (backtest)         │
│  Volume:       ~40 bets/season          │
│  Base Bet:     $80 on $1,000 bankroll   │
│  Sizing:       8% of bankroll           │
│  Max/Day:      3 (usually 0-1)          │
│  ROI:          +23.9% on capital        │
│  Seasons:      3/4 profitable           │
│                                         │
│  Rule #1: Quality over quantity.        │
│  Rule #2: No edge = no bet.            │
│  Rule #3: Let the bankroll compound.    │
└─────────────────────────────────────────┘
```

---

*Built by Nolan Price. The Hoover Home Team, 2026.*

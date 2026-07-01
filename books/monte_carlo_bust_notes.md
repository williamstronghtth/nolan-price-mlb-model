# Monte Carlo or Bust — Joseph Buchdahl
## Book Notes (Skimmed — skipped by Chris, key insights extracted)

### Status: SKIPPED (2026-03-31)
No chapter-by-chapter breakdown. Key principles extracted from full scan.

---

## Key Insights

### 1. Risk of Ruin (True vs Theoretical)
- **Theoretical failure probability** (ensemble) dramatically underestimates real risk
- Example: +5% EV bettor, odds of 2, 5-unit stakes on 100-unit bankroll
  - Theoretical risk of losing 100 units after 1,000 bets: ~1%
  - **True risk of ruin** (going bust at ANY point within 1,000 bets): **12.36%**
  - That's 12x worse than the theoretical number
- Only Monte Carlo simulation reveals the true risk — simple math won't cut it
- **Rule: Always use Monte Carlo to assess ruin risk, never theoretical formulas alone**

### 2. Taleb's Ensemble vs Time Probability
- 100 bettors each betting 100 days → if #28 goes bust, #29 is fine (ensemble)
- 1 bettor betting 100 days → if you bust on day 28, there IS no day 29 (time)
- Published expected yields from tipsters conflate these two — treat with caution
- **"No 'next day' after ruin"** — true expected returns must discount busted histories
- **Rule: Our bankroll is finite. Survival comes before optimization.**

### 3. Stake Sizing Rules
- To hold ruin probability under 1%: stakes ≤ 1-2% of bankroll
- Longer odds require even smaller stakes (odds of 10 → 1% stakes still risky)
- Risk of ruin grows much faster than theoretical failure as stakes increase
- **Our position: 10% per bet is aggressive but acceptable at $1K with high-confidence picks only**

### 4. Sharpe Ratio for Betting
- Sharpe Ratio = expected yield / standard error in possible yields
- Better metric than raw yield for comparing bettors
- Horse racing tipsters show higher yields than football tipsters, but risk-adjusted (z-score), they're equivalent
- **"Walmart" strategy** (many bets, moderate edge) vs **"Harrods" strategy** (few bets, high edge)
  - Walmart: 1,000 bets × 2% EV → SR = 0.63, lower loss probability
  - Harrods: 100 bets × 20% EV → SR = 2.04, but only ~30 bets available in practice
  - Best tradeoff: ~4% EV sweet spot (maximizes profit × Sharpe Ratio)
- **Rule: Prefer moderate-edge, higher-volume approach over rare huge-edge bets**

### 5. Staking Methods
- **Unit-loss** (flat stakes): simple, every bet same size — what we use
- **Unit-win**: stake varies so profit is constant per win — reduces variance but overweights short odds
- **Kelly Criterion** (referenced): optimal growth but requires knowing true probabilities
- Buchdahl's recommendation: flat stakes with disciplined sizing is safest
- **Our position: Flat stakes, 10% of bankroll per bet. Simple and disciplined.**

### 6. Monte Carlo Methodology
- 10,000+ iterations minimum for reliable ruin estimates
- Simulations reveal path-dependent risks that closed-form math misses
- Greater number of runs eliminates luck influence
- **R_MC3 (from earlier reading): 50,000 innings (5,555 games) sufficient for convergence within 1%**

### 7. Closing Line Value
- Price movements from open to close provide proxy for expected value
- In Pinnacle football data: ~30-39% of opening prices held theoretical EV
- Larger EV available at longer odds, but with far fewer opportunities (power law)
- **Confirms our approach: beat the closing line = evidence of edge**

---

## What This Book Confirmed About Our Model
1. ✅ 10% max bet size — aggressive but workable at our scale
2. ✅ Pass when no edge — ruin comes from overbetting, not from passing
3. ✅ Monte Carlo over simple math — we already chose MC for run projections
4. ✅ ML v2 threshold (8.0/14) — moderate confidence, decent volume = good Sharpe approach
5. ✅ Bankroll discipline is non-negotiable

## No New Rules Added
Book is bankroll management philosophy. All relevant principles already captured in our model.

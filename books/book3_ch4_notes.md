# Book 3: Analyzing Baseball Data with R
## Chapter 4: The Relation Between Runs and Wins
### Authors: Max Marchi and Jim Albert

## Key Findings — The Core Runs-to-Wins Framework

### Linear Model: 10 Runs ≈ 1 Win
- Simple linear regression: Wpct = 0.500 + 0.000623 × RD
- A team with 0 run differential wins ~81 games (exactly .500)
- **Each additional 10 runs in run differential = ~1 additional win**
- RMSE = 0.0251 → model is accurate within ~4 wins for 2/3 of teams, within ~8 wins for 95%
- Problem: breaks down at extremes (a +805 RD team predicted to win >100% of games)

### Pythagorean Formula: The Superior Model
- Wpct = R² / (R² + RA²)
- Has desirable boundary properties: always between 0 and 1
- A team that scores 162 runs and allows 0 correctly predicted to win all games
- RMSE = 0.0255 — essentially identical to linear model for normal teams, but correct at extremes
- **Best-fit exponent = 1.903** (not exactly 2, but close — the original James estimate was remarkably good)

### The Incremental Runs Per Win Formula (Caola's Derivation)
- IR/W = (R² + RA²)² / (2 × G × R × RA²)
- For average teams (5 R/G scored and allowed): **IR/W = 10 runs per win**
- BUT this varies by team context:
  - Low-scoring environment (3.5 R/G each): IR/W ≈ 7 runs per win
  - High-scoring environment (6 R/G each): IR/W ≈ 12 runs per win
  - **A run is worth MORE in a low-scoring environment** — this is mathematically proven, not just intuition
- Asymmetric: a run scored ≠ a run prevented (except when R = RA)

### Pythagorean Residuals Reveal Team Characteristics
- **Teams that over/underperform their Pythagorean record = "lucky/unlucky"**
- 2008 Angels: won 100 games with only +68 run differential (expected: 88 wins, residual +12 wins)
- 2006 Indians: won 78 games with +88 run differential (expected: 90 wins, residual -12 wins)
- **Positive correlation between one-run game wins and Pythagorean overperformance** — teams that win close games disproportionately outperform their Pythagorean prediction
- This is WHERE closer quality matters: teams with elite closers (GF>50, ERA<2.50) overperform Pythagorean by **+0.8 wins on average**

### How Pythagorean Residuals Connect to Betting
- A team significantly overperforming its Pythagorean record is "due for regression" — their W-L record overstates their true quality
- A team underperforming its Pythagorean record is better than their record shows — potential buy-low
- The residuals are predictive: overperformance in one-run games is partially luck, partially closer quality
- **The Red Sox 2011 case: +138 run differential predicted 95 wins, actual 90 → cost them the Wild Card. The Pythagorean formula saw the weakness the standings didn't**

### Close Games and the Close-Game Win Margin
- 2011 Red Sox: won games by average 4.3 runs, lost by average 3.5 runs
- This "winning big, losing close" pattern → underperformance of Pythagorean
- The reverse — "winning close, losing big" → overperformance
- **The pattern of HOW a team wins and loses matters as much as their total run differential**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three major additions: (1) The Pythagorean formula (Wpct = R^k / (R^k + RA^k), k≈1.9) is now the primary team-level projection tool — superior to linear models at all ranges. (2) Pythagorean residuals are a regression signal: teams significantly over/underperforming their Pythagorean record will regress toward expected wins. Overperformers are sell signals; underperformers are buy signals. (3) The incremental runs-per-win varies by run environment: ~7 in low-scoring, ~10 in average, ~12 in high-scoring. A run is worth more in a pitchers' park — all player value conversions must use environment-specific IR/W, not a flat 10. |
| NEW RULES | R109, R110, R111 |

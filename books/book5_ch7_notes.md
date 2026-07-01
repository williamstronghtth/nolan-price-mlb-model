# Book 5: Sharp Sports Betting
## Chapter 7: Testing W-L Records for Significance
### Author: Stanford Wong

## Key Findings — How to Know If Your Edge Is Real

### The Three-Step Process
1. **Form the hypothesis** BEFORE looking at data (or use one set of data to form, then throw it out)
2. **Test against fresh data** that was NOT used to formulate or modify the hypothesis
3. **Interpret using rarity thresholds** — not just "more than 50%"

### The Cardinal Rule: Never Test with the Data You Used to Build
- "You must throw out all games used to formulate or modify your hypothesis"
- Games used to build the system → OUT
- Games used to tweak the system → OUT
- Only games NOT USED AT ALL are valid for testing
- **This is the #1 mistake in sports betting system development — testing on the same data you used to build**
- The roulette analogy: finding patterns in 100 past spins is trivial. Predicting the NEXT 100 is impossible without real edge.

### Two Standard Errors (5% Significance) Is NOT Enough for Betting
- Standard science uses 2 standard errors (p < 0.05)
- **For sports betting: 2 standard errors is way too loose**
- Why: "Examine a hundred possible relationships and you will find five that are significant at the two-standard-error level by chance alone"
- Data mining produces false positives at a 5% rate — and sports bettors examine HUNDREDS of potential angles
- **Wong's minimum: 1:1000 rarity (approximately 3.3 standard errors)**
- **Ideal: 1:10,000 rarity**
- If testing on historical data without a separate test set: minimum 4 standard errors (2 to develop + 2 to test)

### The Significance Thresholds (Table 4 Key Numbers)

| Sample Size | 1:100 Rarity | 1:1000 Rarity | 1:10,000 Rarity |
|---|---|---|---|
| 20 | 15-5 (75%) | 18-2 (90%) | not possible |
| 50 | 33-17 (66%) | 36-14 (72%) | 38-12 (76%) |
| 100 | 62-38 (62%) | 66-34 (66%) | 69-31 (69%) |
| 200 | 119-81 (59.5%) | 125-75 (62.5%) | 130-70 (65%) |
| 250 | 147-103 (58.8%) | 150-100 (60%) | 156-94 (62.4%) |
| 500 | 278-222 (55.6%) | 285-215 (57%) | 291-209 (58.2%) |

**Key insight: at 60% winners, you need 250 games to reach 1:1000 significance. At 55% winners, you need ~500 games.**

### Applied to Our Model
- Peta went 1,087-1,008 in the regular season (51.9%)
- That's 79 excess wins on 2,095 decisions
- SD = √2095 = 45.8
- Standard errors = 79/45.8 = **1.72** — NOT even 2 standard errors!
- **BUT: Peta made +30.18% return because of the money line structure (baseball juice is low)**
- Win rate alone doesn't capture the value — dollar-weighted returns are the better measure
- Still, for VALIDATION purposes, we need a large sample before concluding our model works

### Data Mining Warning — "Angles" Are Usually Noise
- "Most of what look like strong relationships in past data fail in attempts to predict future games"
- If a pattern gives 60% winners in a small sample, keep gathering data
- If added games revert to 50%, the initial results were noise
- "The fact that the first fifteen games went 14-1 no longer matters" once you add 5 losers and you're 15-5
- **Always evaluate the FULL sample, not cherry-picked subsets**

### The Growing Significance Test
- If you have a real edge, MORE data makes significance go UP
- If significance plateaus or drops as you add data, the "edge" was noise
- At 60% win rate: 100 games → ~1.5 SD. 250 games → 1:1000 significance.
- **This is our long-term validation test: does the model's significance INCREASE as we add months of data?**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Never validate the model using data that was used to build it. Build on historical data → test on a SEPARATE holdout set or live forward-testing. Any system that wasn't tested on fresh data is unproven. (2) Require 1:1000 rarity (not 2 standard errors) before concluding the model has real edge. At 55% win rate, this requires ~500 bets. At 60%, ~250 bets. Our first season (~2,000 bets) will provide sufficient sample IF the edge is real. (3) Track cumulative significance over time: if the model's standard-error score increases as we add months of data, the edge is real. If it plateaus or drops, we're fooling ourselves. This is the ultimate reality check. |
| NEW RULES | R195, R196, R197 |

# Book 6: Squares and Sharps, Suckers and Sharks
## Chapter 6: Monkeys Throwing Darts
### Author: Joseph Buchdahl

## Key Findings — The Data That Proves Most Bettors Are Just Guessing

### The Pyckio Dataset: 1,073,029 Picks from 6,044 Tipsters
- All tips using Pinnacle Sports prices (efficient market, low margin ~2.5%)
- **Aggregated yield: -2.17%** — almost exactly the bookmaker's margin
- Random simulation yield: -2.27% — "no statistically significant difference"
- Distribution of t-scores for 2,690 tipsters with 30+ bets: **indistinguishable from chance** (p = 0.21)
- **"Luck is accounting for 99.2% of the variation in observed risk-adjusted betting performances"**
- Persistence test (split-half correlation): r = 0.043, R² = 0.019 — **essentially zero persistence**
- Tipsters who did well in first half: regressed to average in second half. And vice versa.
- 45 tipsters achieved p < 0.01. Random simulation produced 38. **Not statistically different.**
- Best real performer: t = 4.06 (701 tips, 12.6% yield). Random simulation produced t = 4.05 (171 tips, 24.1% yield).

### The bwin Dataset: 40,499 Bettors, 7.8 Million Bets
- Aggregated losses: -9.64% on total stakes (bwin has ~10% margin)
- Only 13.4% showed any profit
- Distribution: bell-shaped with negative skew
- Average stake: just €7.89 — recreational bettors, not professionals
- Only 245 players (<1%) showed profit >€1,000 over 8 months
- **The longer they bet, the more likely they lose** — classic regression to the mean

### Sports-Tipsters.co.uk: 201,849 Picks from 341 Advisory Services
- **Services that SELL their picks for money**
- Aggregated yield: 1.07% (actual stakes) / 1.11% (level stakes) — barely positive, mostly from best-price shopping
- 13 services achieved p < 0.01. Monte Carlo simulation: 2% of runs produced 13+. **Within range of chance.**
- 8 of those 13 subsequently showed "slow and protracted stalling of profitability" — classic regression

### The Financial World: Same Story
- Kahneman's wealth advisers: 25 advisers, 8 years of data. Persistence correlation: **r = 0.01** — dice rolling
- Duke/Ohio State study: 13,300 CFO stock market forecasts had **zero meaningful correlation** with actual outcomes (slightly NEGATIVE)
- CFOs' 80% confidence intervals: correct only 36% of the time (needed 4x wider range)
- Wall Street Journal Dartboard Contest: professionals won 61 of 100 vs monkey portfolios — but only beat the index 51% of the time
- Mutual funds: Morningstar showed above-average funds in 1989 became below-average by 1994, and vice versa — "powerful symmetrical regression to the mean"
- **Only 24% of active mutual fund managers outperform their index**

### Why The Market Is Effectively Random
- "The more people who express an opinion about an outcome probability, the better the chance that it will be accurate — wisdom of the crowd"
- Closing prices represent the largest number of opinions → best approximation of truth
- Inefficiencies exist but "usually not for very long or not in any consistently predictable pattern"
- **"An economist and his friend come upon a $100 bill on the ground. 'Don't bother, if it were real, someone would have already picked it up.'"**
- The more profitable a discoverable pattern is, the less likely it is to survive

### The Regression Reality for Bettors
- Pinnacle margin (~2.5%): ~35% profitable after ~178 bets. After thousands: ~10%.
- bwin margin (~10%): ~13% profitable after ~50 bets. Long term: approaches zero.
- Fair odds (no margin): ~50% profitable, regardless of time. But no edge either.
- **"Is it luck or skill? Given the substantial size of these data sets, these analyses unequivocally reveal that, if any sharp bettors really exist, they are outnumbered by squares many hundreds of times over."**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Two rules: (1) The default assumption must be that our model has NO edge until proven otherwise. Pyckio's million-bet dataset shows 99.2% of performance variation is luck. The burden of proof is on US to demonstrate we're in the 0.8%, not on the data to prove we aren't. Track t-scores monthly (R209) — if after 500+ bets our t-score isn't above 2.0, we must seriously consider that we're throwing darts. (2) Performance persistence is the ultimate test of skill. Split our betting record in half and correlate the two halves. If the correlation is near zero (like Pyckio's r = 0.043), we're guessing. If it's meaningfully positive (r > 0.20), we may have real skill. Run this test quarterly. Profitable periods followed by regression = luck. Consistently profitable periods with positive correlation = potential skill. |
| NEW RULES | R212, R213 |

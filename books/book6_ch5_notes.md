# Book 6: Squares and Sharps, Suckers and Sharks
## Chapter 5: The Harder I Work, the Luckier I Get
### Author: Joseph Buchdahl

## Key Findings — The Definitive Luck vs Skill Chapter

### The Paradox of Skill: Better Absolute Skill → MORE Luck in Outcomes
- As absolute skill levels improve across all competitors, RELATIVE skill differences shrink
- Smaller relative skill differences → luck becomes MORE influential in determining outcomes
- **MLB batting averages:** Standard deviation dropped from 0.05 (1870s) to ~0.025 (modern era)
- A .400 batting average appeared 27 times historically, 14 before 1900, NONE since 1941
- Not because batters are worse — because pitchers improved equally. The arms race eliminated outliers.
- **"If everyone gets better at something, luck plays a more important role in determining who wins"** (Mauboussin)
- Applied to betting: as more sharps enter the market with better models, the market gets more efficient, and luck increasingly determines who profits

### The Two-Jar Model: Skill + Luck = Outcome
- Draw from a skill jar and a luck jar, add the numbers
- Short term: luck dominates. Long term: skill emerges (law of large numbers)
- **Key question: not WHETHER something is a game of skill, but WHEN it BECOMES one**
- Speed of skill emergence depends on the relative weighting of luck vs skill per repetition
- More luck per repetition → need MORE repetitions for skill to emerge
- Sports betting: VERY high luck per repetition → need THOUSANDS of bets

### Betting Is a DERIVATIVE Market — Skills Don't Transfer from Sports
- "Whether those playing the primary sports on which people bet are skilful has nothing to do with whether those betting are skilful themselves"
- Odds act as a "skills handicap" — reducing the influence of prediction skill relative to luck
- "We are not merely predicting uncertain outcomes, we are assigning monetary values to opposing opinions"
- Manchester United will beat Cambridge United → obvious prediction, but the odds (1/10) eliminate most of the skill advantage
- **Betting is a RELATIVE skills market** — your skill vs the market's skill, handicapped by odds

### The t-Test: The Definitive Tool for Measuring Betting Skill
**t-score = (sample mean - population mean) / (sample SD / √n)**

Simplified for betting:
**t ≈ (r - 1) × √n / √(o - r²)**

Where r = return on investment (decimal), n = number of bets, o = average decimal odds

Key implications:
- t-score proportional to √n → need 4x more bets to double your t-score
- t-score proportional to yield → higher yield = more likely skill
- **t-score INVERSELY proportional to odds size** → same yield from shorter odds is MORE significant than from longer odds
- **A 20% yield on odds of 1.50 is MUCH more impressive than 20% on odds of 3.00** — because variance at longer odds is 2.5x higher
- p-value from t-score tells you probability of results arising by chance

### Closing Line Value: The Ultimate Skill Measure
- **"If a bettor consistently bets prices that are subsequently shorter by the time the market closes, this implies he is beating the market"**
- Closing prices = best approximation of true probability (wisdom of the crowd)
- A bettor who beats the closing price more than 50% of the time is demonstrating skill
- **This works even when the bettor is LOSING MONEY** — if he's consistently beating the close but losing due to short-term variance, he's sharp and will be profitable long-term
- "It provides the explanation for why bookmakers will restrict accounts that aren't even winning"
- Example: tennis tipster had 6.5% yield (p = 0.04, significant!) but only beat closing odds 43% of the time → LUCKY, not skilled → subsequently regressed to mean

### Premiership Football: ~80% Skill, ~20% Luck in Standings
- True Score Theory: observed variance = skill variance + luck variance
- Monte Carlo simulation: luck accounts for ~16-20% of finishing points
- Skill accounts for ~80% — the best team usually wins the league
- **BUT: this is for SPORTS PERFORMANCE, not BETTING on sports**
- Betting introduces the odds handicap, dramatically increasing luck's share

### The Sample Size Reality
- At 55% win rate on even-money bets, the t-score after 100 bets ≈ 1.0 (p ≈ 0.16) — NOT significant
- After 500 bets: t ≈ 2.24 (p ≈ 0.013) — barely significant
- After 1,000 bets: t ≈ 3.16 (p ≈ 0.001) — strongly significant
- **Shorter odds achieve significance faster** — 10% yield on 1.50 odds reaches significance in fewer bets than 10% yield on 3.00 odds
- Our first season (~2,000 bets) should be sufficient IF the edge is real

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Use the t-test as our primary statistical validation tool. t ≈ (yield) × √n / √(odds - yield²). Track t-score monthly. A t-score > 2.0 (p < 0.025) after 500+ bets is meaningful evidence of skill. Below that, we can't distinguish ourselves from luck. (2) Closing Line Value is the ULTIMATE skill measure — track whether our bet prices are consistently shorter at close. If we beat the close >50% of the time AND our average closing advantage exceeds the margin, we have demonstrable skill even during losing stretches. This is R5 (CLV = Sharpe ratio) now quantified. (3) Same yield from shorter odds is MORE significant than from longer odds. A 10% yield on -200 favorites is more impressive than 10% on +200 underdogs because longer-odds variance is 2.5x higher. When evaluating our model's performance by category, account for the odds-weighted significance, not just raw yield. |
| NEW RULES | R209, R210, R211 |

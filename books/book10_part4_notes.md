# Book 10, Part 4: St. Petersburg Wager
## Fortune's Formula — William Poundstone

### Summary
The theoretical foundation for Kelly. Traces the idea from Bernoulli (1738) through Latané (1959) to Thorp (1969). The Kelly criterion IS the geometric mean criterion IS Bernoulli's logarithmic utility — all the same idea discovered independently. Key insight: maximize the GEOMETRIC mean of outcomes, not the arithmetic mean. This is equivalent to maximizing long-run compound growth and is the mathematically optimal strategy for reinvested profits.

### Key Concepts

**1. Arithmetic Mean vs Geometric Mean — The Core Distinction**
- Arithmetic mean: add values, divide by count. Relevant for one-shot bets.
- Geometric mean: multiply values, take nth root. Relevant for COMPOUNDING bets.
- The geometric mean is ALWAYS less than or equal to the arithmetic mean
- "Fair" wagers (arithmetic mean = zero) are actually UNFAVORABLE when compounded (geometric mean < 0)
- **Bernoulli: "Nature's admonition to avoid the dice altogether"**

**2. The St. Petersburg Paradox**
- Coin flip game: win 2^n ducats on nth toss. Expected value = infinity.
- No rational person would pay more than ~$16 to play
- Bernoulli's solution: logarithmic utility — diminishing returns on large gains
- Real solution: finite wealth caps the series. A $1B-capped version is worth only $15.93.

**3. Kelly Criterion = Geometric Mean Criterion = Logarithmic Utility**
- Kelly (1956): maximize growth rate of capital
- Bernoulli (1738): maximize expected logarithm of wealth
- Latané (1959): maximize geometric mean of portfolio returns
- All three are mathematically IDENTICAL
- The geometric mean can be estimated as: arithmetic mean minus half the variance
- **This is why variance matters independently of mean return — it directly reduces compound growth**

**4. Three Wheels Example — Kelly vs Markowitz**
- Wheel 1: outcomes $2, $1 (geom mean $1.41) — KELLY'S CHOICE
- Wheel 2: outcomes $5, $0 (geom mean $0) — RUIN, despite high arith mean
- Wheel 3: outcomes $3, $0.50 (geom mean $1.22) — decent but not optimal
- Markowitz mean-variance: can't decide between them. All three are "efficient."
- Kelly: clearly picks Wheel 1. Clearly rejects Wheel 2 (zero geometric mean = certain ruin).
- After 52 weeks of compounding: Wheel 1 → $67M. Wheel 3 → $38K. Wheel 2 → $0.
- **Compounding turns small differences in geometric mean into astronomical differences in wealth**

**5. Variance DIRECTLY Reduces Compound Growth**
- Geometric mean ≈ arithmetic mean − ½ × variance (Markowitz's approximation)
- This means: two investments with the same average return but different volatility will produce DIFFERENT long-run wealth. The less volatile one wins.
- "A practical theory of investment must largely be a theory of REINVESTMENT"
- Mean-variance analysis is "a theory for Kelly's dollar-a-week gambler" — doesn't address compounding

**6. Shannon's Demon — Making Money from Randomness**
- Shannon's rebalancing scheme: 50% stock, 50% cash, rebalance daily
- Stock that randomly doubles or halves: buy-and-hold investor breaks even. Shannon's rebalancer makes money.
- Works because rebalancing = systematically buying low and selling high
- "The rebalanced portfolio achieves superior return AND superior risk-adjusted return"
- Related to Kelly because rebalancing is a form of proportional betting

**7. Diversification as Kelly**
- A gambler who "diversifies" by betting on every horse achieves higher geometric mean than betting on one
- Markowitz and Kelly AGREE on diversification
- Kelly adds: among diversified portfolios, pick the one with highest geometric mean

### Direct Applications to Our Model

1. **We must think in geometric means, not arithmetic.** Our season-long return is COMPOUNDED across 162+ games. Arithmetic mean edge doesn't tell the full story. Variance reduces compound growth directly. This is why low-variance strategies (half-Kelly, diversified bets) can produce more TOTAL wealth than high-variance ones with the same average edge.

2. **Variance reduction is as important as edge finding.** Geometric mean ≈ mean − ½ variance. Reducing variance by 1% is equivalent to increasing edge by 0.5%. This argues for: diversifying across games (R157), half-Kelly sizing (R182), and avoiding concentrated bets.

3. **Any bet with a possibility of losing your entire bankroll has geometric mean ZERO.** Wheel 2 has great arithmetic mean but geom mean = 0 → certain ruin. Our 3% max per bet (R157) ensures no single loss can approach bankroll destruction.

4. **Compounding turns small edges into massive wealth over time.** Wheel 1 vs Wheel 3: small geom mean difference ($1.41 vs $1.22) → after 52 weeks: $67M vs $38K. Over a 162-game season, consistent small edges compound dramatically. Patience > aggression.

5. **"A practical theory of investment must largely be a theory of reinvestment."** Our bankroll management isn't an afterthought — it IS the theory. Getting sizing right matters as much as getting picks right.

### Key Quotes
- "Nature's admonition to avoid the dice altogether." — Bernoulli
- Geometric mean ≈ arithmetic mean − ½ variance
- "A practical theory of investment must largely be a theory of reinvestment."
- Kelly compounding: Wheel 1 → $67M after 52 weeks. Wheel 2 → $0. Same arithmetic "quality."
- "The Kelly criterion should replace the Markowitz criterion as the guide to portfolio selection." — Thorp

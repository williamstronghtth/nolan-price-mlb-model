# Book 11, Chapter 8+9: Case Study Methodology and Results
## Evidence-Based Technical Analysis — David Aronson

### Summary
The practical "how to backtest" chapter. Aronson tested 6,402 rules on the S&P 500 over 25 years. The BEST rule earned 10.25% annualized. Sounds great — until you account for data mining bias. Using White's Reality Check (proper test), the p-value was 0.8164. The expected return of the best rule out of 6,402 WORTHLESS rules was ~11%. His "best" rule didn't even beat the expected performance of random noise. Zero rules were statistically significant at p < 0.05.

### Key Concepts

**1. The Case Study Setup**
- 6,402 binary buy/sell rules tested on detrended S&P 500
- 25 years of daily data (large sample)
- Three rule categories: trends (858), extreme values (2,808), divergence (2,736)
- Rules varied by: type, input series, parameter values, look-back spans
- Performance metric: annualized mean return on detrended data

**2. Detrending — Remove the Baseline Drift**
- Raw S&P 500 has an upward trend (~10%/year). Any "buy" rule looks good on trending data.
- Must detrend the data so that a rule with no predictive power earns 0%, not the market return.
- "A noninformative signal still earns a return when there is a trend in the market."
- For our model: MLB totals don't trend much, but we need to benchmark against the vig. A model that wins 50% at -110 odds LOSES money. The benchmark isn't 0% return — it's the cost of the vig.

**3. White's Reality Check (WRC) — The Correct Significance Test**
- Standard significance test: "Could this one rule's return occur by chance?" → p-value for ONE test.
- WRC: "Could the BEST rule's return occur by chance, given we tested 6,402 rules?" → adjusts for data mining.
- Uses bootstrap: resample the time series with replacement, re-run ALL 6,402 rules, find the best. Repeat 1,999 times. Build sampling distribution of the best-rule-of-6,402.
- Result: the best worthless rule (expected return = 0) typically shows ~11% return just from luck.

**4. Monte Carlo Permutation (MCP) — Alternative Test**
- Instead of bootstrap, randomly shuffle the time series to destroy any real signal while preserving statistical properties.
- Re-run all rules on shuffled data. Find the best. Repeat many times.
- Produces a similar sampling distribution of "best rule from noise."
- Both WRC and MCP gave the same conclusion: no rules beat noise.

**5. The Devastating Result**
- Best rule: E-12-28-10-30, earned 10.25% annualized
- Traditional p-value: would be highly significant (p < 0.01)
- WRC p-value: 0.8164 (NOT significant — worse than the median of random noise)
- "The expected return for the best rule of 6,402 competing rules with no predictive power is approximately 11 percent. It is NOT 0 percent."
- ZERO of 6,402 rules passed at p < 0.05

**6. Risk Premiums as Alternative Explanation**
- Even if no TA rule has predictive power, certain strategies may earn "risk premiums"
- Trend-following in commodities = compensation for absorbing hedge risk from producers
- Countertrend strategies = compensation for providing liquidity
- Returns from risk premiums are more durable than returns from inefficiencies

### Direct Applications to Our Model

1. **Benchmark against the vig, not against zero.** At -110 odds, you need to win 52.4% to break even. Our benchmark isn't "did the model make money?" It's "did the model beat 52.4% win rate?" Any backtest that doesn't account for the vig is meaningless.

2. **We MUST use a WRC-style or permutation test.** When we backtest our model on 2023-2025 data, the raw performance number is positively biased. We need to: (a) shuffle the date-game connections to destroy real signal, (b) re-run the model on shuffled data, (c) repeat 1,000+ times, (d) compare our actual performance to the distribution of shuffled performances. Only if our actual performance exceeds the 95th percentile of the shuffled distribution can we claim significance.

3. **Train/test split is non-negotiable.** Train on 2023-2024. Test on 2025 (unseen). NEVER look at 2025 data while building or tuning the model. Any parameter optimization, rule selection, or threshold tuning done with knowledge of 2025 results contaminates the test.

4. **Expect our "best" backtest to overstate reality.** Aronson's best rule earned 10.25% — which was actually BELOW the expected noise level of 11%. Our model's backtest performance, whatever it is, includes a data mining premium that will not repeat. Budget for 30-50% deterioration from backtest to live performance.

5. **Risk premium thinking for MLB.** Some edges might be "risk premiums" — compensation for taking unpopular positions (betting underdogs, taking unders when the public wants overs). These edges may be more durable than "informational" edges that get arbitraged away.

### Key Quotes
- "The expected return for the best rule of 6,402 competing rules with no predictive power is approximately 11 percent. It is NOT 0 percent."
- "None of the 6,402 rules had a back-tested mean return high enough to warrant rejection of the null hypothesis at a significance level of 0.05."
- "A noninformative signal still earns a return when there is a trend in the market." (Detrend!)
- "The rule with the highest observed performance is the rule that should be selected. The validity of this assumption has been demonstrated." (Data mining finds the right rule — just don't trust the performance number.)

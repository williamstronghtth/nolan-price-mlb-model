# Book 11, Chapter 6: Data-Mining Bias — The Fool's Gold of Objective TA
## Evidence-Based Technical Analysis — David Aronson

### Summary
THE chapter on why backtests lie. Data mining bias = the systematic overstatement of a rule's expected performance when that rule was SELECTED as the best from among many tested rules. The observed performance of the best rule is positively biased because it incorporates a substantial component of GOOD LUCK. This is the single biggest threat to our 322-rule model.

### Key Concepts

**1. The Monkey and Shakespeare**
- 1,125,385 monkeys typed for 11 years. One produced "To be or not to be." That monkey isn't literate — it's lucky.
- Data mining is the same: test enough rules, and SOME will look brilliant by chance alone.
- Bangladesh butter production correlated 0.70 with S&P 500. Not meaningful — just the best of hundreds of searches.

**2. Two Components of Observed Performance**
- Observed Performance = Expected Performance ± Randomness
- For financial/sports data: randomness DOMINATES. Even the best rules have weak predictive power relative to noise.
- When randomness dominates, the rule with the best observed performance was most likely the beneficiary of GOOD LUCK.

**3. The Data Miner's Mistake**
- In single-rule testing: observed performance is an UNBIASED estimate of future performance.
- In data mining (testing many rules, picking the best): observed performance is POSITIVELY BIASED.
- "The back-tested performance of the best-performing rule is positively biased. It overstates its true predictive power."
- The data miner uses observed performance for TWO purposes (selection AND estimation) when it's only valid for ONE (selection).

**4. The Maximum vs. The Mean**
- Single-rule tester observes: the mean of one sample.
- Data miner observes: the MAXIMUM mean among many samples.
- These are entirely different statistics with entirely different sampling distributions.
- Example: 50 rules with expected return = 0%. Best rule showed +37%. Traditional test: p < 0.05 (significant!). CORRECT test accounting for 50 comparisons: p = 0.45 (not significant at all).

**5. Five Factors That Determine Bias Magnitude**
- (1) Number of rules tested — more rules = larger bias
- (2) Randomness in performance — noisier domain = larger bias
- (3) Dependence among rules — more similar rules = somewhat smaller bias
- (4) Sample size — more data points per rule = smaller bias per rule
- (5) Asymmetry of the performance distribution

**6. MCP Delivers on ONE Promise, Not Two**
- Promise 1: "The rule with best observed performance is most likely to be truly best" — YES, this is proven (White's theorem).
- Promise 2: "The observed performance is a reliable estimate of future performance" — NO, it's positively biased.
- Data mining IS a valid way to FIND good rules. But you CANNOT trust the performance numbers.

**7. Out-of-Sample Deterioration Is EXPECTED**
- Not because "markets changed" or "too many people use the rule"
- Because "the rule's observed performance was inflated by good luck that won't repeat"
- "Out-of-sample performance deterioration is most probably a fall from an unrealistically high expectation rather than an actual decline in the rule's predictive power."

**8. Solutions (mentioned, detailed in later chapters)**
- Use correct sampling distribution (accounts for number of rules tested)
- Randomization tests (bootstrap, permutation)
- Walk-forward / out-of-sample validation
- Bonferroni correction or better: White's Reality Check / Hansen's SPA test

### Direct Applications to Our Model — CRITICAL

1. **Our 322 rules ARE data-mined.** We read 10 books, extracted rules that seemed promising, and kept them. This IS data mining. The rules that made it into STRATEGY.md are the "best monkeys" — they survived our selection process. Their observed historical performance OVERSTATES their future performance.

2. **The magnitude of our bias is LARGE.** We tested hundreds of potential rules and kept 322. In a domain (sports betting) where randomness massively dominates signal. Both factors maximize bias.

3. **We CANNOT trust in-sample performance.** When we backtest on 2023-2025 data and find the model is profitable, that number is positively biased. The actual expected performance is LOWER. Possibly much lower.

4. **Walk-forward validation is MANDATORY.** The only honest test: train on 2023-2024, predict 2025 WITHOUT looking at 2025 results first. Then measure. This is the out-of-sample test that can't be gamed.

5. **We must account for the number of rules tested.** If our model uses 20 input variables, the significance threshold must be adjusted for multiple comparisons. A p-value of 0.05 with 20 comparisons is roughly a p-value of 0.64 (!!). We need much stronger evidence than a naive backtest suggests.

6. **Data mining IS valid for FINDING rules — just not for ESTIMATING performance.** Our 322 rules are the right rules to test (promise 1). But the performance numbers from backtesting are upwardly biased (promise 2 fails). We must deflate our expectations.

### Key Quotes
- "The observed performance of the best-performing rule is positively biased because it incorporates a substantial component of good luck."
- "Out-of-sample performance deterioration is most probably a fall from an unrealistically high expectation."
- "The data miner's mistake is using the best rule's back-tested performance to estimate its expected performance."
- "When observed performance is primarily due to randomness, the best observed performance among a large set will be largely an effect of randomness."
- "Data mining must be considered a worthwhile research method — and it is! But the observed performance is a positively biased estimate."

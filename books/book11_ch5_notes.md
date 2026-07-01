# Book 11, Chapter 5: Hypothesis Tests and Confidence Intervals
## Evidence-Based Technical Analysis — David Aronson

### Summary
How to formally test whether a rule has genuine predictive power vs. got lucky. Covers: null hypothesis (rule has no edge), alternative hypothesis (rule has edge), p-values, significance levels, Type I and Type II errors, the bootstrap for generating sampling distributions, and confidence intervals. Key insight: confirmatory evidence is NECESSARY but not SUFFICIENT — we need falsification logic.

### Key Concepts

**1. Hypothesis Test Structure**
- H₀ (null): Rule's expected return ≤ 0 (no predictive power)
- H₁ (alternative): Rule's expected return > 0 (has predictive power)
- We ASSUME H₀ is true, then ask: "How likely is the observed performance under H₀?"
- p-value = probability of seeing this result (or better) IF the null is true
- If p-value < significance level (e.g., 0.05): reject H₀, accept H₁
- "It is the occurrence of unexpected evidence that is the basis for refuting a hypothesis"

**2. Confirmatory Evidence Is Not Sufficient**
- "If the pattern has predictive power, then past examples of success should exist. Past examples exist. Therefore, the pattern has predictive power." — THIS IS A LOGICAL FALLACY (affirming the consequent)
- Four-legged creature ≠ dog. Profitable backtest ≠ genuine edge.
- Only CONTRADICTORY evidence can falsify (denial of the consequent)
- The hypothesis test IS the formal mechanism for falsification

**3. Type I and Type II Errors**
- Type I (false positive): Rejecting H₀ when it's true — concluding edge exists when it doesn't
- Type II (false negative): Failing to reject H₀ when it's false — missing a real edge
- Significance level (α) controls Type I error rate: α = 0.05 means 5% false positive rate
- Power (1-β) controls Type II: higher power = better at detecting real edges
- There's a TRADEOFF: reducing false positives increases false negatives

**4. The Bootstrap — Building Sampling Distributions**
- Resample the rule's returns WITH REPLACEMENT from the observed data
- Compute the mean return for each resample
- Repeat 1,000-5,000 times → distribution of possible mean returns
- This distribution shows what performance COULD look like under H₀
- Compare observed performance to this distribution to get p-value

**5. Confidence Intervals — How Big Is the Edge?**
- Hypothesis test: "Is there an edge?" (yes/no)
- Confidence interval: "How big is the edge?" (range of plausible values)
- 90% CI: remove top 5% and bottom 5% of bootstrap distribution → remaining range
- Example: rule earned 7% → 90% CI = [2%, 12%]. 90% probability true return is in this range.
- "Estimation is a bolder endeavor and offers potentially more useful information"

**6. Sample Size Matters Enormously**
- Central Limit Theorem: with large samples, sampling distribution of the mean is approximately normal
- Larger sample = narrower sampling distribution = more precise estimates = smaller p-values
- With small samples, even genuinely good rules can't achieve statistical significance
- "The key lesson: the sample mean is the unknown population mean with error"

**7. The Conservative Stance**
- We ASSUME the rule has no predictive power (H₀) until overwhelming evidence says otherwise
- This is intentionally conservative — makes it hard to claim an edge
- "It is the duty of the objective TA researcher to demonstrate that a rule generates profits by virtue of predictive power rather than luck"
- Better to miss a real edge (Type II) than to trade on a fake one (Type I)

### Direct Applications to Our Model

1. **For every rule in our model, the null hypothesis is: "This rule has no edge."** We must reject this null with evidence, not just assume the rule works because it's in our model.

2. **How many bets before we can trust results?** With a true edge of 3% and standard deviation of ~50% (typical for individual bets), we need roughly:
   - ~100 bets for p < 0.10 (suggestive)
   - ~250 bets for p < 0.05 (significant)
   - ~500+ bets for p < 0.01 (highly significant)
   This means we can't validate the model in a week. We need MONTHS of data.

3. **Use confidence intervals, not just win/loss.** Don't just ask "did we make money?" Ask "what is the 90% confidence interval for our edge?" If the lower bound is still positive after accounting for the vig, we have something.

4. **Bootstrap our backtest results.** Resample our bet outcomes 5,000 times, compute mean return each time, build the distribution. This gives us honest uncertainty bounds.

5. **Be conservative — Type I errors cost real money.** Trading on a fake edge (Type I error) costs us the vig on every bet. Missing a real edge (Type II error) costs us nothing. The asymmetry demands conservatism.

### Key Quotes
- "Confirmatory evidence is necessary but not sufficient."
- "It is the occurrence of unexpected evidence that is the basis for refuting a hypothesis."
- "The sample mean is the unknown population mean with error."
- "Estimation is a bolder endeavor and offers potentially more useful information than hypothesis testing."
- "It is the duty of the researcher to demonstrate profits by virtue of predictive power rather than luck."

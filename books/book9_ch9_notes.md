# Book 9, Chapter 9: Big Entropy and the Generalized Linear Model
## Statistical Rethinking — Richard McElreath

### Summary
The theoretical chapter connecting information theory to model choice. Maximum entropy principle: choose the distribution with the biggest entropy (most ways to happen) that's still consistent with your constraints. This principle DERIVES the Gaussian, binomial, Poisson, and other common distributions — they're not arbitrary conventions. Also introduces GLMs and link functions (logit, log), and the critical insight that in GLMs, every predictor interacts with itself.

### Key Concepts

**1. Maximum Entropy Principle**
- "The distribution that can happen the most ways is also the distribution with the biggest information entropy"
- Pebble example: 10 pebbles in 5 buckets. The uniform distribution (2 per bucket) has 113,400 ways to arise. The concentrated distribution (all in one bucket) has 1 way. Entropy tracks this exactly.
- The Gaussian IS the maximum entropy distribution when you only know mean and variance
- The binomial IS the maximum entropy distribution when you only know number of trials and probability
- "Bet on the distribution with the biggest entropy" = choose the least informative distribution consistent with your constraints

**2. Why This Matters: Distribution Choice Is Not Arbitrary**
- Using a Gaussian likelihood isn't just convention — it's the mathematically most conservative choice when you only know mean and variance
- Using a binomial for count data isn't just convention — it's the maximum entropy distribution for binary outcomes
- "A likelihood is a prior [for the data]. And just like with other priors, there is no correct likelihood. But there are better and worse likelihoods."

**3. Generalized Linear Models (GLMs)**
- Same structure as linear regression, but with non-Gaussian likelihoods
- Attach linear models to any parameter of any distribution
- Key distributions beyond Gaussian: binomial (counts/proportions), Poisson (counts with no upper bound), exponential (durations/distances)

**4. Link Functions: Logit and Log**
- **Logit link:** Maps probability (0-1) onto real line (−∞ to +∞). Used for binomial models.
  - logit(p) = log(p/(1-p)) = log-odds
  - Inverse: p = exp(α+βx) / (1 + exp(α+βx)) — the logistic function
- **Log link:** Maps positive-only parameter onto real line. Used for Poisson, exponential models.
  - log(λ) = α + βx → λ = exp(α + βx)
  - Creates exponential relationship — grows without bound

**5. In GLMs, Every Predictor Interacts with Itself**
- In standard linear regression: ∂µ/∂x = β (constant — a unit change in x always produces the same change in µ)
- In logistic regression: ∂p/∂x = β/(2(1+cosh(α+βx))) — depends on CURRENT value of x
- "No regression coefficient from a GLM ever produces a constant change on the outcome scale"
- Near the boundaries (p near 0 or 1), changes in x produce vanishingly small changes in p
- "Well now every predictor essentially interacts with every other predictor, whether or not the model contains an explicit interaction"

**6. Parameter Estimates Don't Tell You Importance**
- "A big beta-coefficient may not correspond to a big effect on the outcome"
- Must compute PREDICTIONS to understand effects — can't just read coefficient table
- Absolute differences (on outcome scale) matter, not relative differences (on link scale)

**7. Information Criteria Across Different Likelihoods**
- WAIC/AIC can compare models with SAME likelihood type
- CANNOT compare models with DIFFERENT likelihood types (normalizing constants don't cancel)
- Maximum entropy handles likelihood choice; information criteria handle model complexity within a likelihood type

**8. Sensitivity Analysis**
- "When in doubt, play with assumptions"
- Try different link functions, different likelihoods, different priors → report ALL results
- "The goal of sensitivity analysis is really the opposite of p-hacking"

### Direct Applications to Our Model

1. **Our choice of distributions should follow maximum entropy.** Run totals → approximately Gaussian (sum of many small events). Win/loss → binomial. Count of strikeouts → Poisson. These aren't arbitrary — they're the most conservative choices given what we know.

2. **In our model, every factor interacts with itself.** If we model win probability using logistic regression, the effect of adding +1 FIP improvement depends on WHERE the current win probability is. Near 50%, the effect is large. Near 95%, the effect is tiny. This means our edge calculations must use the full logistic function, not linear approximations.

3. **Always compute predictions, never just read coefficients.** A β of 0.5 in a logistic regression means completely different things at different points on the probability scale. Plot predictions.

4. **Don't compare WAIC across different outcome distributions.** If we build one model using Gaussian likelihood for run totals and another using Poisson, we can't compare their WAICs directly.

### Key Quotes
- "The distribution that can happen the most ways is also the distribution with the biggest information entropy."
- "A likelihood is a prior for the data."
- "No regression coefficient from a GLM ever produces a constant change on the outcome scale."
- "A big beta-coefficient may not correspond to a big effect on the outcome."
- "The goal of sensitivity analysis is really the opposite of p-hacking."

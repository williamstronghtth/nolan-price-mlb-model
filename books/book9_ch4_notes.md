# Book 9, Chapter 4: Linear Models
## Statistical Rethinking — Richard McElreath

### Summary
The linear regression chapter. McElreath builds linear regression from scratch as a Bayesian model. Key framework: linear regression is "geocentric" — descriptively powerful but often mechanistically wrong. Covers: why Gaussian distributions are everywhere (addition, multiplication, maximum entropy), the formal model description language (likelihood + linear model + priors), fitting with MAP/quadratic approximation, interpreting posterior samples, generating predictions with uncertainty, centering/standardizing predictors, and polynomial regression (useful but dangerous).

### Key Concepts

**1. Linear Regression Is Geocentric**
- Ptolemy's epicycles were mathematically equivalent to Fourier series — they worked perfectly for prediction while being completely wrong about mechanism
- Linear regression is the same: describes patterns accurately, but "if we read its structure too literally, we're likely to make mistakes"
- Many different underlying processes produce the same linear pattern
- **For our model: our regression-based rules (Pythagorean, wOBA correlations, FIP predictions) are geocentric — they work for prediction without needing to specify the exact causal mechanism. Don't over-interpret regression coefficients as causal.**

**2. Why Gaussian Distributions Are Everywhere**
- By addition: sum of many small random fluctuations → Gaussian (Central Limit Theorem)
- By multiplication: small multiplicative effects ≈ additive → Gaussian
- By log-multiplication: large multiplicative effects → Gaussian on log scale
- Epistemological justification (maximum entropy): if all you know is mean and variance, the Gaussian is the most conservative assumption — "the least surprising distribution"
- **This is why run totals in baseball approximate Gaussian: each run is the result of many small sequential events (singles, walks, errors, etc.) that add together.**

**3. The Model Description Language**
- Outcome ~ Distribution(parameters) [likelihood]
- parameter = function(predictors) [linear model]  
- parameters ~ Distribution(hyperparameters) [priors]
- This language is UNIVERSAL: works for Bayesian and non-Bayesian, simple and complex
- Read "~" as "distributed as" (stochastic). Read "=" as deterministic.
- **This is the language we should use to describe our model formally when we build it.**

**4. Centering and Standardizing Predictors**
- Centering: subtract the mean → intercept becomes the expected value at the average predictor
- Standardizing: subtract mean, divide by SD → z-scores, one unit = one SD change
- Prevents numerical glitches with large numbers (especially in polynomial regression)
- Makes parameters more interpretable and comparable across different predictor types
- **For our model: always center pitcher stats around league average. A FIP of 3.50 means nothing without context. A FIP of -0.50 (below league average) is immediately interpretable.**

**5. Posterior Predictions: Two Kinds of Uncertainty**
- Uncertainty in parameter values (narrow band around regression line) — what we learned from data
- Uncertainty in outcomes (wide band around regression line) — inherent sampling variation
- Must propagate BOTH into predictions (connects to R288)
- "Even a very bad model can have very tight confidence intervals. They are always CONDITIONAL on the model."
- The recipe: (1) sample from posterior, (2) compute µ for each sample at each predictor value, (3) simulate outcomes using µ AND σ

**6. Polynomial Regression: Useful but Dangerous**
- Parabolic (quadratic), cubic, etc. — more flexible fits
- "While this section teaches polynomial regression, in general it's a bad thing to do"
- Hard to interpret. Parameters don't have clear meaning.
- Better fit ≠ better model (preview of overfitting, Ch 6)
- Better approach: mechanistic models from theory
- **For our model: avoid complex polynomial fits of game data. Simple linear relationships (FIP → future ERA, Pythagorean → future wins) are more robust than complex curves that overfit.**

**7. Prior Sensitivity and Strength**
- Prior strength can be quantified: σ_prior = 0.1 implies prior worth 100 observations
- σ_prior = 20 implies prior worth 0.0025 observations (extremely weak)
- With enough data, priors barely matter (likelihood dominates)
- With little data, prior choice is critical
- "In many regression problems, using prior information is more subtle, because parameters don't always have such clear physical meaning"

### Direct Applications to Our Model

1. **Our regression rules are geocentric — descriptive, not causal.** Don't say "FIP causes ERA." Say "FIP predicts ERA." The distinction matters when the mechanism changes (new pitch types, rule changes, etc.).
2. **Center all metrics around league average.** Raw numbers are meaningless without context. Everything should be expressed as deviation from league average or from the relevant baseline.
3. **Propagate both types of uncertainty.** Our game projections need both parameter uncertainty (how well do we know the pitcher's true talent?) AND outcome uncertainty (baseball has inherent randomness even with known talent).
4. **Simple linear models > complex polynomials.** Resist the urge to add more terms. Every added parameter increases overfitting risk. R226 (simple > complex) is validated by this entire chapter.
5. **The formal model description language is how we should document our model.** When we BUILD the model, write it in the likelihood + linear model + priors format.

### Key Quotes
- "Linear regression is the geocentric model of applied statistics."
- "A descriptive model that corresponds to many different process models. If we read its structure too literally, we're likely to make mistakes."
- "Using a model is not equivalent to swearing an oath to it. The golem is your servant, not the other way around."
- "Even a very bad model can have very tight confidence intervals."
- "While this section teaches polynomial regression, in general it's a bad thing to do."
- "Models built out of substantive theory can dramatically outperform linear models."

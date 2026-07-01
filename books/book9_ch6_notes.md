# Book 9, Chapter 6: Overfitting, Regularization, and Information Criteria
## Statistical Rethinking — Richard McElreath

### Summary
THE overfitting chapter. Arguably the most important chapter in the book for applied modeling. Covers: why more parameters always improve fit but worsen prediction, the Scylla/Charybdis of overfitting/underfitting, information theory (entropy, divergence, deviance), regularizing priors, AIC/DIC/WAIC, model comparison vs model selection, and model averaging. Key metaphor: navigating between the many-headed beast of overfitting and the whirlpool of underfitting.

### Key Concepts

**1. More Parameters ALWAYS Improve Fit — But Worsen Prediction**
- Brain volume example: 6th-degree polynomial fits 7 data points PERFECTLY (R² = 1.0) — predicts negative brain size at 58kg
- R² always increases with more parameters, even random ones
- "If you adopt a model family with enough parameters, you can fit the data exactly. But such a model will make absurd predictions for yet-to-be-observed cases."
- Model fitting as compression: a model with one parameter per data point = zero compression = zero learning

**2. Underfitting Is Equally Dangerous**
- Intercept-only model: ignores all associations, fits badly, predicts badly
- Underfit models are INSENSITIVE to the sample — remove any data point, barely changes
- Overfit models are HYPERSENSITIVE to the sample — remove any data point, changes wildly
- Bias-variance tradeoff: bias ≈ underfitting, variance ≈ overfitting

**3. Information Theory: Entropy, Divergence, Deviance**
- Information entropy H(p) = −Σ pᵢ log(pᵢ) — measures uncertainty in a distribution
- KL Divergence D(p,q) = Σ pᵢ log(pᵢ/qᵢ) — measures how far model q is from truth p
- Deviance = -2 × log-likelihood — a measure of model accuracy on a useful scale
- Out-of-sample deviance is what matters, not in-sample deviance

**4. Regularizing Priors**
- Skeptical priors (e.g., Normal(0, 0.5) instead of flat) tell the model "don't get too excited by the data"
- They reduce overfitting by constraining parameters to reasonable ranges
- Equivalent to non-Bayesian "penalized likelihood"
- "Using both regularization and information criteria will always beat using only one or the other alone"

**5. Information Criteria: AIC, DIC, WAIC**
- AIC = Deviance + 2k (k = number of parameters). Only valid with flat priors and large sample.
- DIC = improved AIC that works with informative priors
- WAIC = most general. Uses full posterior, works with any model. Pointwise estimation of overfitting.
- All estimate OUT-OF-SAMPLE deviance — they penalize complexity to approximate how the model would perform on new data
- "Stargazing" (selecting by p-values) is explicitly wrong for model comparison

**6. Model Comparison > Model Selection**
- Model SELECTION: pick lowest WAIC, discard others → throws away information about relative accuracy
- Model COMPARISON: use WAIC + parameter estimates + posterior predictive checks from ALL models → understand WHY one model outperforms
- Model AVERAGING: weight predictions by relative WAIC → guards against overconfidence in model structure
- "Model averaging is really prediction averaging" — NOT parameter averaging

**7. Copernicus Lesson**
- Copernican and Ptolemaic models made IDENTICAL predictions with DIFFERENT numbers of epicycles
- Copernicus won on parsimony (fewer causes), not accuracy — "We thus follow Nature, who producing nothing in vain"
- Ockham's Razor says prefer simpler when accuracy is equal, but offers no guidance when they trade off
- "Ulysses' compass" — navigate between Scylla (overfitting) and Charybdis (underfitting)

### Direct Applications to Our Model

1. **Every rule we add increases fit but risks overfitting.** 295 rules is a LOT. We must test each rule's contribution to OUT-OF-SAMPLE prediction, not just in-sample fit. R227 (out-of-sample only) + R282 (fitting is easy, prediction is hard) = this chapter's central message.

2. **Regularizing priors = our regression-to-the-mean framework.** Early-season SP projections use preseason priors that prevent overreacting to small samples. This IS regularization. It reduces overfitting by constraining parameter estimates toward league average until enough data accumulates.

3. **WAIC-style thinking for rule evaluation.** For each rule: compute in-sample fit (how well does it explain past results?) AND estimate out-of-sample penalty (how many "free parameters" does this rule add?). Rules that fit past data well but add lots of complexity may perform worse on new data.

4. **Model comparison, not model selection.** Don't just pick "the best model." Compare multiple model configurations to understand WHICH rules contribute. Sometimes a simpler model with 200 rules outpredicts the full 295-rule model.

5. **"Using both regularization AND information criteria beats using only one."** Our framework should: (a) use regularizing priors on all parameters (prevent overfitting) AND (b) evaluate out-of-sample performance (measure overfitting). These are complementary, not redundant.

6. **Sensitivity to sample = overfitting diagnostic.** If removing a few games from the training data dramatically changes model predictions, the model is overfit. Test this during quarterly reviews.

### Key Quotes
- "More complex models fit the data better but often predict new data worse."
- "If you adopt a model family with enough parameters, you can fit the data exactly. But such a model will make absurd predictions."
- "Using both regularization and information criteria will always beat using only one or the other alone."
- "Model selection discards information about relative model accuracy. Use model comparison instead."
- "Stargazing" (selecting by p-values) "is a mistake — p-values are not designed to help you navigate between underfitting and overfitting."
- "Statistics is no substitute for science."

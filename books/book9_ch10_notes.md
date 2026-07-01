# Book 9, Chapter 10: Counting and Classification
## Statistical Rethinking — Richard McElreath

### Summary
The practical count regression chapter. Works through binomial (logistic) regression and Poisson regression with real examples. The star example is UC Berkeley admissions — the famous Simpson's Paradox case where overall gender bias reverses within departments. Also covers: never convert counts to proportions (destroys information), aggregated vs disaggregated binomial, offset for exposure in Poisson, and the dangers of flat priors in GLMs.

### Key Concepts

**1. Never Convert Counts to Proportions**
- "10/20 and 1/2 are the same proportion, one-half, but have very different sample sizes"
- Converting to proportions DESTROYS sample size information
- "No one has ever observed a proportion. Instead we observe counts."
- Model the counts directly using binomial or Poisson

**2. Simpson's Paradox (UC Berkeley Admissions)**
- Overall: males admitted at higher rate than females (14% advantage)
- By department: females admitted at equal or HIGHER rate in 4 of 6 departments
- Cause: females applied to harder departments (low admission rates). Males applied to easier departments.
- Model with only gender predictor: strong male advantage (bm = 0.61, odds ratio 1.84)
- Model with gender + department: male advantage REVERSES (bm = -0.10, odds ratio 0.9)
- "Any association between an outcome and a predictor can be nullified or reversed when another predictor is added to the model"
- **For our model: this IS the confounding problem. A pitcher might look good overall but terrible in certain park/opponent contexts. Or vice versa. Always check within relevant subgroups, not just overall.**

**3. Logistic Regression in Practice**
- Chimpanzee prosociality: interaction between prosocial option and partner presence
- Key practical point: MAP estimation fails with individual-level intercepts (actors) — need MCMC
- Posterior predictions essential: can't interpret coefficients directly (R304)
- Model comparison via WAIC: simpler model sometimes wins despite interaction being real

**4. Poisson Regression**
- For counts with no known upper bound (monastery manuscripts, species counts)
- Uses log link: log(λ) = α + βx → λ = exp(α + βx)
- Offset for unequal exposure: log(λ/exposure) = α + βx → log(λ) = log(exposure) + α + βx
- The offset is just the log of the exposure variable, added to the linear model

**5. Flat Priors Can Produce Nonsense in GLMs**
- When outcome is nearly perfectly predicted, flat priors → coefficients explode to ±infinity
- Standard errors become thousands → meaningless estimates
- "Easy to fix with a very weakly informative prior, but worrisome that glm does nothing to warn us"
- **This reinforces R302: always constrain parameters.**

**6. Over-Dispersion**
- When counts vary MORE than expected from pure binomial/Poisson
- Signals that the generating process is a mixture (multiple different rates/probabilities)
- Beta-binomial and negative-binomial handle this
- **For our model: if game totals vary more than a Poisson/Gaussian would predict, there's likely a mixture of game types (blowouts vs pitcher duels) that needs modeling.**

### Direct Applications to Our Model

1. **Simpson's Paradox is everywhere in baseball.** A hitter's overall batting average can be misleading if he faces different pitch mixes in different parks. A pitcher's ERA can reverse when you account for park factors. ALWAYS condition on relevant subgroups before concluding an association is real.

2. **Model counts, not rates.** If we have "3 wins in 5 starts" and "6 wins in 10 starts," don't convert to 0.600 and treat them as identical. The second has much more information. Use binomial with n and k.

3. **Over-dispersion = mixture signal.** If game totals vary more than our model predicts, we're probably mixing different game types. Consider separate models for different game contexts (day/night, home/away, division/interleague) or use a mixture model.

4. **Check within subgroups.** Any overall pattern (pitcher A is better than pitcher B) can reverse within relevant contexts (park, opponent quality, rest days). The dragonfly eye approach (R248) should INCLUDE subgroup analysis.

### Key Quotes
- "No one has ever observed a proportion. Instead we observe counts."
- "Any association between an outcome and a predictor can be nullified or reversed when another predictor is added to the model."
- "Simpson's paradox is not a paradox. There is no violation of logic, just of intuition."
- "It is important to never convert counts to proportions before analysis, because doing so destroys information about sample size."

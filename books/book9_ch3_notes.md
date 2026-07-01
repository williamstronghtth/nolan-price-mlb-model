# Book 9, Chapter 3: Sampling the Imaginary
## Statistical Rethinking — Richard McElreath

### Summary
The practical companion to Chapter 2. Instead of working with posterior distributions mathematically, SAMPLE from them and work with the samples as data. Covers: vampire testing (base rate neglect), posterior intervals (percentile vs HPDI), point estimates and loss functions, posterior predictive distributions, and model checking through simulation. Key insight: transform calculus problems into data summary problems.

### Key Concepts

**1. Base Rate Neglect (Vampire Testing)**
- Test is 95% accurate for vampires, 1% false positive rate. Vampires are 0.1% of population.
- Positive test → only 8.7% chance of actually being a vampire
- "Whenever the condition of interest is very rare, having a test that finds all the true cases is still no guarantee that a positive result carries much information"
- Applied to statistical significance: if base rate of true hypotheses is 1%, even with 95% power and 5% false positive rate, a "significant" result has only ~16% chance of being a true finding
- **For our model: when looking for rare edges (say 5% of games have true 3%+ edge), even a good detection method will produce many false positives. This is why we need multiple confirming signals (R248, R283), not just one indicator crossing a threshold.**

**2. Sampling from the Posterior = Turning Calculus into Data Summary**
- Instead of computing integrals, draw samples from the posterior and count
- "How much probability below 0.5?" → count samples below 0.5 / total samples
- Works for ANY complexity of model — same simple counting regardless of parameter count
- "An empirical attack on the posterior allows the scientist to ask and answer more questions about the model, without relying upon a captive mathematician"

**3. Posterior Intervals: PI vs HPDI**
- Percentile Intervals (PI): equal mass in each tail. Simple, widely understood.
- Highest Posterior Density Intervals (HPDI): narrowest interval containing specified mass. Always includes the most probable values.
- For skewed posteriors, PI and HPDI can differ dramatically
- **"If the choice of interval type makes a big difference, then you shouldn't be using intervals to summarize the posterior. Plot the entire distribution."**
- **For our model: when reporting confidence in a bet, the interval matters less than the full shape. A 55% estimate with tight uncertainty (52-58%) is very different from 55% with wide uncertainty (40-70%), even though both are "55%."**

**4. Point Estimates and Loss Functions**
- Mode (MAP), mean, and median can all differ
- Which to use depends on the LOSS FUNCTION — what's the cost of being wrong?
- Absolute loss → median is optimal. Quadratic loss → mean is optimal.
- Hurricane evacuation: asymmetric loss (failing to evacuate >> unnecessary evacuation) → optimal point estimate shifts toward caution
- **For our model: our loss function is asymmetric too. Losing a 3-unit bet hurts more than missing a 0.5-unit opportunity. This argues for conservative sizing (half-Kelly, R182) — the loss function says be cautious.**
- **"Usually it's better to communicate as much as you can about the posterior distribution. Premature decisions to accept or reject hypotheses can cost lives."**

**5. Posterior Predictive Distribution — Propagate ALL Uncertainty**
- Don't use a single parameter value to simulate predictions — use the FULL posterior
- For each sampled parameter value, generate a simulated observation → average over all samples
- This "propagates parameter uncertainty into predictions" — honest about total uncertainty
- Using only a point estimate (like the MAP) produces overconfident predictions: "the predictions will cluster around the observations more tightly" than they should
- **For our model: when projecting a game total, we should propagate uncertainty in SP quality, bullpen quality, AND the inherent randomness of baseball. A projection of "8.7 runs" should really be "8.7 ± X, where X accounts for both model uncertainty and game variance." This is why we use probability estimates, not point estimates, for bet decisions.**

**6. Model Checking — Look for Ways the Model Fails**
- Generate simulated observations from the model, compare to actual data
- But don't just check in the way the MODEL expects — check in ways the model DOESN'T know about
- Globe tossing: model predicts water counts well, but fails to capture the frequency of switches between W and L (correlation between tosses)
- "Model checking is inherently subjective, and this actually allows it to be quite powerful, since subjective knowledge of an empirical domain provides expertise"
- **For our model: don't just check if our total projections match outcomes on average. Check: do we predict blowouts correctly? Do we handle day games after night games? Do we capture the bullpen-depletion effect? These are "alternative views" that stress-test the model.**

**7. Why 95%? No Good Reason.**
- Fisher's original invocation was "convenient," not principled
- "Most people don't think of convenience as a serious criterion"
- McElreath suggests 67%, 89%, 97% — prime numbers, no sacred status, avoids unconscious hypothesis testing
- **For our model: don't anchor on any specific confidence threshold. A 60% edge is worth a bet. An 80% edge is worth a bigger bet. The continuous scale (R257-R258) matters more than any binary threshold.**

### Direct Applications to Our Model

1. **Base rate neglect is why most "systems" fail.** Even a good edge-detection system produces many false positives when true edges are rare. Multiple confirming rules are the solution.
2. **Propagate uncertainty into predictions.** Don't just project "8.7 runs" — project the full distribution. This is what makes the difference between a pass and a bet at different lines.
3. **Check the model where it's WEAK, not where it's strong.** Our model will look great on average totals. The real test is: does it handle edge cases (blowouts, bullpen games, weather, day-night splits)?
4. **Loss function matters for sizing.** Asymmetric losses (3-unit loss > 0.5-unit miss) argue for conservative sizing. Half-Kelly IS the loss-function-optimal approach.
5. **The entire posterior is the estimate.** Don't reduce to a point. A tight 55% and a wide 55% demand different bet sizes.

### Key Quotes
- "Whenever the condition of interest is very rare, a positive result carries much less information than you think."
- "If the choice of interval type makes a big difference, plot the entire distribution."
- "Premature decisions to accept or reject hypotheses can cost lives."
- "Model checking is inherently subjective — expertise provides imaginative checks of model performance."
- "The most important thing to do is to improve the base rate, Pr(true), and that requires thinking, not testing."

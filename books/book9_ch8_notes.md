# Book 9, Chapter 8: Markov Chain Monte Carlo
## Statistical Rethinking — Richard McElreath

### Summary
The computational engine chapter. MCMC draws samples directly from posterior distributions without assuming Gaussian shapes. Covers: King Markov's island fable (Metropolis algorithm), Gibbs sampling, Hamiltonian Monte Carlo (HMC/Stan), diagnosing chain health (trace plots, n_eff, Rhat), wild chains from flat priors, and non-identifiable parameters. Key practical insight: when a model is hard to fit, it's usually a bad model.

### Key Concepts

**1. MCMC: Sampling Without Maximizing**
- Unlike quadratic approximation (find the peak, assume Gaussian), MCMC samples DIRECTLY from the posterior
- No assumption about posterior shape required — handles non-Gaussian posteriors
- Trade-off: slower computation, more work to specify, but vastly more flexible
- King Markov fable: visit islands proportional to population by only knowing current island + proposal island ratios → in the long run, visits match population exactly

**2. Three MCMC Algorithms**
- **Metropolis:** Simple, symmetric proposals. Works but slow for complex models.
- **Gibbs sampling (BUGS/JAGS):** Adaptive proposals using conjugate priors. More efficient but constrains prior choice.
- **Hamiltonian Monte Carlo (Stan):** Uses gradient information to make smart proposals. Most efficient for complex models. No conjugacy requirement.
- HMC is what we'd use if building a computational model

**3. Diagnosing Chain Health**
- **Trace plots:** Should look like "a fat, hairy caterpillar" — stationary, well-mixed, no trends or drift
- **n_eff:** Effective number of independent samples. Should be close to actual iterations. When very low → inefficient chain.
- **Rhat:** Gelman-Rubin convergence diagnostic. Should be 1.00. Above 1.01 = suspicious. Above 1.10 = catastrophe.
- **Warm-up period:** Initial samples discarded as chain finds the posterior. Like tuning an instrument before playing.

**4. Flat Priors Cause Wild Chains**
- With only 2 observations and flat priors → chain wanders to extreme values (negative 30 million!)
- "Weakly informative priors" (Normal(0,10), HalfCauchy(0,1)) instantly fix the problem
- "Unless you believe infinity is a reasonable estimate, don't use a flat prior"
- The prior doesn't need to be strong — just needs to exclude absurd parameter values

**5. Folk Theorem of Statistical Computing (Andrew Gelman)**
- "When you are having trouble fitting a model, it often indicates a bad model"
- Slow sampling, wild chains, non-convergence = diagnostic for model problems, not just computational problems
- Adding weak priors speeds up sampling AND improves estimates — because the model no longer wastes time exploring absurd regions

**6. Non-Identifiable Parameters**
- When two parameters can only be estimated as a sum (α₁ + α₂) but not individually → non-identifiable
- Chains wander wildly along the ridge of constant sum
- Weak priors rescue by constraining individual parameters to reasonable ranges
- "Complex models can easily become unidentified or nearly so. With many predictors, and especially with interactions, correlations among parameters can be large."

### Direct Applications to Our Model

1. **The Folk Theorem applies to us.** If our model is hard to validate, produces wildly varying predictions, or takes forever to converge during backtesting → the model itself is probably bad. Don't blame the data or the algorithm. Fix the model.

2. **Never use "flat" assumptions.** Every parameter in our model should have a reasonable range. A pitcher's ERA can't be negative. A team can't score -3 runs. Park factors don't range from 0 to infinity. Constraining parameters to reasonable ranges improves everything.

3. **Diagnose model health through trace-like checks.** When our predictions are wildly inconsistent across similar games, that's the model equivalent of a wandering chain. It means something is non-identified or over-parameterized. Simplify.

4. **Non-identifiability warning for our 300 rules.** With many correlated rules feeding into predictions, some rule effects may be non-identifiable (indistinguishable from each other). This manifests as rules that swap importance arbitrarily. Solution: combine correlated rules (R294) or use regularization (R297).

### Key Quotes
- "Unless you believe infinity is a reasonable estimate, don't use a flat prior."
- "When you are having trouble fitting a model, it often indicates a bad model." — Andrew Gelman's Folk Theorem
- "Adding weak priors can speed up sampling, because the Markov chain won't feel that it has to run out to extreme values that you, but not your model, already know are highly implausible."
- "Flat priors are flat all the way to infinity."
- "The good news is that tools for building and inspecting MCMC estimates are getting better all the time."

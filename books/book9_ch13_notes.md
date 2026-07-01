# Book 9, Chapter 13: Adventures in Covariance
## Statistical Rethinking — Richard McElreath

### Summary
Extends multilevel models from varying intercepts to varying SLOPES plus their covariance. Key insight: clusters vary not just in their baseline (intercepts) but in how they respond to predictors (slopes), and intercepts and slopes are CORRELATED. Modeling this covariance allows information transfer between parameter types. Also introduces Gaussian processes for continuous categories (space, time, phylogeny).

### Key Concepts

**1. Varying Slopes: Clusters Respond Differently to Predictors**
- Coffee robot: cafés differ not just in average wait time (intercepts) but in morning-vs-afternoon differences (slopes)
- Popular cafés: long morning waits + big afternoon improvement. Unpopular cafés: short morning waits + small improvement.
- This creates a NEGATIVE CORRELATION between intercepts and slopes
- Modeling this covariance allows: what we learn about mornings improves afternoon predictions, and vice versa

**2. Joint Multivariate Gaussian Prior**
- Varying effects (intercepts + slopes) drawn from a multivariate Gaussian with a covariance matrix
- Covariance matrix S = diag(σ) × R × diag(σ) where R is a correlation matrix
- LKJ prior on correlation matrix: LKJcorr(η) — η=1 is uniform over all correlations, η>1 concentrates around zero (skeptical of extreme correlations)
- Decomposing covariance into standard deviations + correlation matrix is cleaner and enables separate priors

**3. Two-Dimensional Shrinkage**
- With varying slopes + intercepts, shrinkage follows the CORRELATION between them
- UC Berkeley: departments with highest admission rates (intercepts) had smallest male advantage (slopes) — negative correlation
- Shrinkage pulls estimates along the inferred correlation: if your intercept is extreme, your slope gets pulled toward what the correlation predicts
- Department F: average slope but extreme intercept → slope gets pulled DOWN because of negative correlation

**4. Varying Slopes Model Comparison (UCB)**
- Model with only varying intercepts + constant male effect: ties with no-gender model
- Model with varying slopes on male: DOMINATES both (via WAIC)
- "The average slope is nearly zero. But it is the INDIVIDUAL slopes, one for each department, that matter."
- For generalizing to new departments: variation in slopes matters even when the average is zero

**5. Non-Centered Parameterization**
- Complex varying effects models often sample poorly with default (centered) parameterization
- Non-centered reparameterizes using standardized deviations × scale, improving MCMC efficiency
- "For any given multilevel model, there are several different ways to write it. These are called parameterizations."
- Choosing better parameterization is "an awesome way to improve sampling"

**6. Gaussian Processes — Continuous Categories**
- Standard varying effects: discrete categories (pitcher, team, park)
- Gaussian processes: CONTINUOUS categories (distance, time, phylogeny)
- Covariance between observations declines as a function of distance
- Enables spatial regression, phylogenetic regression, temporal autocorrelation
- Uses a kernel function (e.g., squared exponential) to define how covariance declines with distance

### Direct Applications to Our Model

1. **Pitchers have varying slopes, not just varying intercepts.** A pitcher's effectiveness varies not just in overall quality (intercept) but in HOW MUCH park factors affect them (slope). A fly-ball pitcher might be devastated at Coors while a ground-ball pitcher barely notices. Modeling this as varying slopes captures it. The correlation between pitcher quality and park sensitivity is real information.

2. **Teams have correlated intercepts and slopes.** A team's overall quality (intercept) correlates with how they respond to rest days, travel, opponent quality. Good teams might be LESS affected by travel. Bad teams might be MORE affected. The covariance captures this.

3. **"Even when the average effect is zero, variation in effects matters."** Overall male advantage in admissions was near zero. But department-level variation was large. Similarly: overall platoon advantage might be small, but it varies enormously by pitcher. The VARIATION is the signal.

4. **Gaussian processes for park factors as spatial data.** Parks at similar altitudes or in similar climates might have correlated park factors. A Gaussian process could model park factor covariance as a function of geographic distance or climate similarity.

### Key Quotes
- "Any batch of parameters with exchangeable index values can and probably should be pooled."
- "Varying slopes models are massive interaction machines."
- "The average slope is nearly zero. But it is the individual slopes that matter."
- "If we wish to generalize to new departments, the variation in slopes suggests it'll be worth paying attention."
- "How you fit the model is part of the model."

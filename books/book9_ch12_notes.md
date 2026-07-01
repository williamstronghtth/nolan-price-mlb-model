# Book 9, Chapter 12: Multilevel Models
## Statistical Rethinking — Richard McElreath

### Summary
THE multilevel models chapter — "should be the default form of regression." Multilevel models simultaneously estimate parameters for each cluster AND the distribution of those parameters across clusters. This produces PARTIAL POOLING: estimates shrink toward the population mean, reducing overfitting while preserving real variation. Demonstrated with tadpole tanks, chimpanzee actors, and Oceanic societies.

### Key Concepts

**1. The Amnesia Problem**
- Standard models with dummy variables treat each cluster independently — "anterograde amnesia"
- They forget everything about one cluster when estimating the next
- "Cafés do differ, but they are also alike. Anterograde amnesia is bad for learning about the world."
- Multilevel models REMEMBER — what we learn about one cluster informs estimates for all others

**2. Three Pooling Strategies**
- **Complete pooling:** One intercept for all clusters. Underfits. Assumes zero variation among clusters.
- **No pooling:** Separate intercept per cluster. Overfits. Assumes infinite variation (amnesia).
- **Partial pooling:** Adaptive regularization — estimates both cluster intercepts AND population distribution simultaneously. Automatically trades off underfitting and overfitting.
- Simulation proof: partial pooling estimates are CLOSER to the true values than no-pooling estimates, especially with small sample sizes per cluster

**3. Shrinkage Toward the Mean**
- Partial pooling "shrinks" extreme estimates toward the population mean
- Small clusters shrink MORE (less data → less certainty → more reliance on population)
- Large clusters shrink LESS (more data → more certainty → less reliance on population)
- This is ADAPTIVE regularization — the model learns HOW MUCH to regularize from the data itself

**4. Hyperparameters and Hyperpriors**
- α (population mean) and σ (population standard deviation) are HYPERPARAMETERS — parameters for parameters
- Their priors are HYPERPRIORS
- σ is the key: it controls HOW MUCH pooling occurs. Large σ → little pooling. Small σ → strong pooling.
- The model ESTIMATES σ from data — this is what makes the regularization adaptive

**5. Predictions at Different Levels (Focus)**
- **Retrodicting sample:** Use cluster-specific intercepts (top level). Hyperparameters had their effect during estimation.
- **Predicting within known cluster:** Same — use cluster-specific estimates.
- **Predicting for NEW cluster:** Must use hyperparameters to SIMULATE new cluster intercepts from the population distribution.
- For new clusters: simulate from Normal(α, σ) to get a distribution of possible intercepts

**6. Cross-Classification**
- Multiple clustering variables simultaneously (e.g., chimpanzee actors AND experimental blocks)
- Each gets its own varying intercept + population distribution
- "Cross-classified" because observations belong to multiple non-nested clusters

**7. Over-Dispersion via Varying Effects**
- Adding a varying intercept for EVERY observation = modeling over-dispersion
- σ_society in Oceanic tool model captures excess variation beyond Poisson expectation
- These "residual" varying intercepts are the multilevel alternative to negative-binomial/beta-binomial

### Direct Applications to Our Model

1. **Players within teams, teams within leagues = natural multilevel structure.** A pitcher's performance is clustered within team (defense, park, bullpen). Teams are clustered within division (schedule, opponent quality). Multilevel models handle this naturally by estimating both pitcher-specific effects AND the distribution of pitcher effects within teams.

2. **Partial pooling for early-season estimates.** This IS our regression-to-mean framework (R129), now formally justified. Early in the season (small n per pitcher), estimates should shrink heavily toward population mean. Late in the season (large n), estimates stand on their own data. The multilevel model does this AUTOMATICALLY.

3. **New player predictions.** When a new pitcher enters the rotation (no prior data), use the population distribution (α, σ) to generate a prior. This is exactly what PECOTA-style projection systems do — and now we know it's the mathematically optimal approach.

4. **Park factor as varying intercept.** Each park gets a varying intercept, estimated simultaneously with the population of park effects. This naturally handles parks with few games (shrink toward average) vs many games (estimate stands).

5. **"Multilevel regression deserves to be the default approach."** When we build the model, default to multilevel structure for EVERY grouping variable (pitcher, park, team, opponent) unless there's a specific reason not to.

### Key Quotes
- "Multilevel regression deserves to be the default approach."
- "Anterograde amnesia is bad for learning about the world."
- "Partial pooling tends to improve estimates about each cluster."
- "The varying effects actually provide a better estimate of the individual cluster means."
- "Priors are epistemology, not ontology. They represent the initial state of information, not how nature chooses parameter values."
- "When you are having trouble fitting [a multilevel model], it often indicates a bad model." (Folk Theorem applied)

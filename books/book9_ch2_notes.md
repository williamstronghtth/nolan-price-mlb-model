# Book 9, Chapter 2: Small Worlds and Large Worlds
## Statistical Rethinking — Richard McElreath

### Summary
The mechanical foundation of Bayesian inference. McElreath builds Bayesian updating from scratch using the "garden of forking data" metaphor — probability as counting the ways things can happen. Covers: small world (model) vs large world (reality), the garden of forking data, prior information as multiplication, converting counts to probabilities, likelihood/parameters/prior/posterior, Bayes' theorem derivation, and three computational engines (grid approximation, quadratic approximation, MCMC).

### Key Concepts

**1. Small World vs Large World**
- Columbus thought Earth was 30,000km around (small world model). Actually 40,000km (large world). His model was wrong but lucky — land was in the way.
- Small world: the self-contained logical world of the model. Within it, Bayesian inference is OPTIMAL.
- Large world: reality, where events occur that weren't imagined in the model. No guarantee of performance.
- **Key: "Large world performance has to be DEMONSTRATED rather than logically deduced."**
- **For our model: our 283 rules define a small world. The actual MLB season is the large world. Our small world is well-constructed, but we must constantly check whether it matches the large world. This is why out-of-sample testing (R227, R282) matters.**

**2. Garden of Forking Data — Probability as Counting**
- Bayesian inference = counting the number of ways each conjecture could produce the observed data
- More ways → more plausible
- Marble bag example: 5 conjectures about bag contents, observe sequence B-W-B, count paths through garden for each conjecture
- The conjecture with the MOST consistent paths is most plausible
- **This is exactly what our model does: each rule counts evidence for/against a bet thesis. More rules pointing the same way = more plausible.**

**3. Updating with Prior Information — Just Multiply**
- New count × prior count = updated count
- Mathematically identical to starting over with all data
- Works because each new observation is independent
- Prior information can come from previous data OR from domain knowledge (factory counts in marble example)
- **This IS our in-season updating framework: preseason projections (prior) × in-season performance (likelihood) = updated projection (posterior). The smoothing formula (R129) is literally this.**

**4. Formal Components of a Bayesian Model**
- **Likelihood:** Mathematical formula mapping each parameter value to the relative number of ways data could occur. "The most influential component."
- **Parameters:** Adjustable inputs we wish to estimate. "The different conjectures for causes of the data."
- **Prior:** Initial plausibility assignment for each parameter value. Engineering assumption, not subjective belief. "Should be interrogated like other assumptions."
- **Posterior:** Logical consequence of likelihood × prior, standardized. "Pr(p|data) = Pr(data|p) × Pr(p) / Pr(data)"
- Bayes' theorem is "a trivial implication of probability theory" — just compressed counting

**5. Key Philosophical Points**
- "Probability is a device for describing uncertainty from the perspective of an observer with limited knowledge; it has no objective reality" (de Finetti)
- "Randomness is a property of information, not of the world" — nothing is actually random, we just lack information
- Bayesian estimates are valid for ANY sample size (unlike frequentist asymptotics). Price = dependency on prior.
- "No law mandating we use only one prior. Try different ones. Check sensitivity."
- "The model's certainty is no guarantee that the model is a good one." Certainty is CONDITIONAL on the model.
- "There's no point in checking if the model is TRUE. We know it's not. Check its ADEQUACY for a purpose."

**6. Three Computational Engines**
- **Grid approximation:** Simple, exact, but scales terribly (10 parameters = billions of grid points). Pedagogical tool.
- **Quadratic approximation:** Assumes posterior is approximately Gaussian near its peak. Fast. Works well for many models. Equivalent to MLE + standard errors in many cases. Breaks with small samples or weird posteriors.
- **MCMC:** Draws samples from posterior instead of computing it directly. Handles complex models with thousands of parameters. The engine behind the Bayesian revolution of the 1990s.

### Direct Applications to Our Model

1. **Small world / large world distinction is our clock/cloud distinction (R235).** Every model output lives in the small world. The game result lives in the large world. We must constantly check correspondence.

2. **"The model's certainty is no guarantee the model is good."** When our model shows 60% confidence, that's conditional on the model being correct. If the model is wrong about something fundamental (e.g., park factor data is outdated), the 60% is meaningless. Always check assumptions.

3. **Priors are engineering assumptions, not sacred.** Our preseason projections are priors. They should be "interrogated like other assumptions" — tested, updated, and revised. No loyalty to priors that underperform.

4. **Sensitivity to priors decreases with more data.** Early in the season, priors (preseason projections) dominate. By August, in-season data dominates. This is exactly our blending framework (R162). The Bayesian framework tells us this is not just a good idea — it's mathematically optimal.

5. **Multiple computational approaches may give different answers.** "How you fit the model is part of the model." When different methods of evaluating a game disagree, that's information about model uncertainty, not just noise.

### Key Quotes
- "Large world performance has to be demonstrated rather than logically deduced."
- "The model's certainty is no guarantee that the model is a good one."
- "There's no point in checking if the model is true. Check its adequacy for a purpose."
- "Randomness is a property of information, not of the world."
- Posterior = Likelihood × Prior / Average Likelihood — "Multiplication is just compressed counting."
- "PROBABILITY DOES NOT EXIST" — Bruno de Finetti (meaning: probability describes observer uncertainty, not objective reality)

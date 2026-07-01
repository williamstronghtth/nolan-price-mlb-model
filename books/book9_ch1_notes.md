# Book 9, Chapter 1: The Golem of Prague
## Statistical Rethinking — Richard McElreath

### Summary
A philosophical foundation chapter. McElreath argues that statistical tests are "golems" — powerful but mindless clay robots that do exactly what they're told, without wisdom or context. The chapter dismantles three pillars of common statistical practice: (1) null hypothesis significance testing (NHST) as pseudo-falsificationism, (2) the false equation of hypotheses with models, and (3) the belief that measurement is straightforward. Introduces three core tools: Bayesian data analysis, multilevel models, and information criteria (AIC/WAIC).

### Key Concepts

**1. Statistical Models Are Golems**
- Golems: clay robots animated by "truth," incredibly powerful, but lacking wisdom. Do exactly what instructed — for better or worse.
- Statistical tests are golems: they run calculations obediently without judging whether the context is appropriate
- "Wrecking Prague" = applying a test outside its valid context. It will still produce output — just wrong output.
- The flowchart approach (decision trees for picking tests) teaches plumbing, not engineering. Works in routine contexts, fails at the boundaries of knowledge.
- **For our model: every statistical tool we use (Pythagorean formula, wOBA, FIP, RE matrices) is a golem. It will produce a number. Whether that number is meaningful depends on whether we've applied it correctly to the right context.**

**2. Hypotheses Are NOT Models — The Mapping Is Many-to-Many**
- Any given hypothesis (H) maps to multiple process models (P)
- Any given process model (P) maps to multiple statistical models (M)
- Any given statistical model (M) maps back to multiple hypotheses (H)
- **Implication: rejecting a null model does NOT reject the hypothesis. Failing to reject does NOT confirm the hypothesis.**
- Neutral evolution example: neutral model and selection model can produce IDENTICAL power-law frequency distributions. Statistical test can't distinguish them.
- "All models are false" — but some are useful. The question is not truth but usefulness.
- **For our model: when our Pythagorean projection says a team "should" win 88 games and they're at 92, that doesn't PROVE they're lucky. Multiple process models (clutch hitting, bullpen timing, schedule strength) could produce the same statistical pattern. We need multiple models to triangulate.**

**3. Falsification Is Consensual, Not Logical**
- Modus tollens (logical falsification) doesn't work in practice because:
  - Observation error: Was that really a black swan? (Ivory-billed Woodpecker — claimed sighting, no proof)
  - Continuous hypotheses: "80% of swans are white" can't be falsified by one black swan
  - Measurement matters: faster-than-light neutrinos turned out to be a loose cable
- Scientific falsification happens through community consensus, not through logical proof
- **For our model: when a rule "fails" a test, that's not automatic falsification. Maybe the sample was too small. Maybe the measurement was wrong (bad data). Maybe the context shifted. Use Bayesian updating (R229), not binary kill switches.**

**4. Three Tools for Golem Engineering**
- **Bayesian Data Analysis:** Probability as a measure of plausibility, not just frequency. "Randomness is a property of information, not of the world." Bayesian approach works even when frequentist approach fails (e.g., Galileo's telescope — deterministic noise, no sampling variation). Prior → evidence → posterior.
- **Multilevel Models:** "Parameters all the way down." Any parameter can be a placeholder for a missing model. Handles: repeat sampling, imbalanced data, variation between groups, avoids dangerous averaging. Should be the DEFAULT form of regression.
- **Information Criteria (AIC/WAIC):** Compare models on PREDICTIVE accuracy, not just fit. "Fitting is easy; prediction is hard." Overfitting = the most important statistical phenomenon you've never heard of. Future data won't look exactly like past data.

**5. Key Philosophical Points**
- "Folk Popperism" (seeking falsification) ≠ actual scientific practice
- Probability is NOT unitary — Bayesian and frequentist are different valid interpretations
- Frequentist uncertainty relies on "imaginary resampling" that is "never done and in general doesn't make sense"
- Scientists routinely misinterpret p-values as Bayesian posteriors — Bayesian framework is more intuitive
- "The only populations that can be referred to in a test of significance have no objective reality, being exclusively the product of the statistician's imagination" — Sir Ronald Fisher

### Direct Applications to Our Model

1. **Every stat we use is a golem — respect its limitations.** FIP is a golem that strips out defense/luck from ERA. But it assumes HR rate is "real" when some HR variance is luck too. Pythagorean formula assumes run distribution is roughly normal — it's not in blowouts. Know your golems' assumptions.

2. **Model comparison > null hypothesis testing.** Don't ask "is this rule statistically significant?" Ask "does adding this rule improve predictive accuracy on NEW data?" This is the AIC/WAIC approach. Out-of-sample performance (R227) is the only valid test.

3. **"Fitting is easy; prediction is hard" = the core overfitting warning.** A model that perfectly explains last season will probably fail this season. This connects directly to R226 (simple > complex) and R227 (out-of-sample only valid test). Our model must be PREDICTIVE, not just explanatory.

4. **Bayesian thinking is already our framework.** Prior (preseason projections) → evidence (in-season performance) → posterior (updated projections). McElreath validates this as the correct statistical philosophy. The smoothing formula (R129) IS Bayesian updating.

5. **Multilevel thinking for our domain.** Players are nested within teams, teams within divisions, divisions within leagues. A player's performance at Coors is a different "level" than at Petco. Multilevel models handle this naturally — and we should think in these terms even if we're not formally fitting multilevel models.

6. **Triangulate with multiple models.** The many-to-many mapping between hypotheses and models means: never rely on one statistical indicator. FIP + ERA + SIERA + K/BB rate together > any single metric. This validates our dragonfly-eye approach (R248).

### Key Quotes
- "Our golems rarely have physical form, but they too are often made of clay, living in silicon as computer code."
- "Fitting is easy; prediction is hard."
- "All models are false, so what does it mean to falsify a model?"
- "Randomness is a property of information, not of the world."
- "The only populations that can be referred to in a test of significance have no objective reality, being exclusively the product of the statistician's imagination." — Fisher
- "Multilevel regression deserves to be the default form of regression."

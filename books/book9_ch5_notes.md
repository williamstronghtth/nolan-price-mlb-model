# Book 9, Chapter 5: Multivariate Linear Models
## Statistical Rethinking — Richard McElreath

### Summary
The multivariate regression chapter. Three core problems: (1) spurious associations (Waffle House → divorce rate, actually both driven by "Southernness"), (2) masked relationships (real associations hidden by correlated predictors), (3) multicollinearity (redundant predictors that inflate uncertainty). Also covers post-treatment bias (including variables that are CONSEQUENCES of the treatment, which masks the treatment effect) and categorical variables.

### Key Concepts

**1. Spurious Associations — Multiple Regression as De-Confounding**
- Waffle House density correlates with divorce rate — but it's because both correlate with being in the South
- Marriage rate predicts divorce — but once you know median age at marriage, marriage rate adds almost nothing
- Multivariate regression answers: "What additional predictive value does X have, once I already know Y?"
- Marriage rate bR drops from meaningful to ~0 when age at marriage is included
- **For our model: always ask "what does this variable add, AFTER accounting for what we already know?" A pitcher's win total adds nothing once you know FIP/SIERA. Batting average adds nothing once you know wOBA. Including redundant variables doesn't help — it can mislead.**

**2. Masked Relationships — Hidden by Correlated Predictors**
- Primate milk: neocortex % alone barely predicts milk energy. Body mass alone barely predicts milk energy.
- But TOGETHER, both become strong predictors — because they're correlated with each other in opposite directions relative to the outcome
- One suppresses the other in bivariate regression
- **For our model: some rules may look weak individually but become strong when combined with the right partner. This is why the full multi-rule model (dragonfly eye) outperforms any single rule.**

**3. Multicollinearity — When Predictors Are Redundant**
- Leg length example: left leg and right leg both predict height perfectly. Including both → wildly uncertain estimates for each, though their SUM is precise.
- Milk data: perc.fat and perc.lactose are -0.94 correlated. Including both → both slopes near zero with inflated uncertainty.
- "The posterior distribution isn't wrong. It's telling you that the question you asked cannot be answered with these data."
- Standard deviation of posterior inflates dramatically above r = 0.9 correlation
- **For our model: don't include FIP AND ERA AND SIERA as separate predictors — they're measuring the same thing. Pick the best one (FIP for prediction, R107) or combine them into a composite. Multicollinearity wastes model capacity.**

**4. Post-Treatment Bias — Don't Control for Consequences**
- Plant experiment: treatment → reduces fungus → increases growth
- If you include fungus as a predictor, treatment effect disappears — because you're asking "does treatment matter, given that we already know about fungus?"
- The CORRECT model excludes fungus (post-treatment variable) and includes initial height (pre-treatment variable)
- "Model comparison doesn't help — the wrong model both fits better AND predicts better out of sample. It misleads because it asks the wrong question."
- **For our model: don't "control for" variables that are consequences of the thing you're measuring. Example: don't include RBI when evaluating a hitter's impact — RBI is a consequence of lineup position (R81, R84). Include things that CAUSE performance, not things caused BY performance.**

**5. Counterfactual Plots — Powerful but Dangerous**
- Hold all predictors constant except one → see isolated effect
- But in the large world, you often CAN'T change one predictor without changing others
- "An extraordinary and evil degree of control over people would be necessary to really hold marriage rate constant while forcing everyone to marry at a later age"
- **For our model: when we project "what if we replace the SP?" we're doing a counterfactual. But replacing the SP also changes bullpen usage, lineup construction, etc. Keep this in mind.**

**6. "Control" Is Sloppy Language**
- "Controlling for X" implies causal interpretation and experimental disassociation — neither of which is actually in the model
- "Statistical control" is a small-world operation — it may or may not correspond to large-world causal control
- **For our model: say "accounting for" or "adjusting for" rather than "controlling for." The distinction keeps us honest about what the model is actually doing.**

### Direct Applications to Our Model

1. **Ask "what does this add?" for every variable.** Before including any new metric, check: does it improve prediction AFTER accounting for metrics we already have? If not, it's redundant (multicollinearity) or spurious.
2. **Combine correlated metrics instead of stacking them.** When two metrics measure the same thing (FIP and SIERA), pick the best or create a composite — don't use both as separate predictors.
3. **Watch for masked relationships.** Individual rules may look weak but become powerful in combination. Test rules both individually AND in the full model.
4. **Never include post-treatment variables.** Don't predict outcomes using variables that are themselves caused by the thing you're predicting. Include causes, not consequences.
5. **Model comparison can't fix asking the wrong question.** The wrong model can fit AND predict better while giving the wrong answer (post-treatment bias). Scientific thinking > statistical procedure.

### Key Quotes
- "The posterior distribution isn't wrong. It's telling you that the question you asked cannot be answered with these data."
- "Including both in a model may lead to confusion. But if you are just interested in prediction, the model makes fine predictions."
- "No statistical procedure can substitute for scientific knowledge and attention to it."
- "Model comparison doesn't help — the wrong model misleads because it asks the wrong question, not because it would make poor predictions."
- "'Control' is sloppy language. It implies causal interpretation and experimental disassociation that are not part of the model."

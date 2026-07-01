# Book 9, Chapter 7: Interactions
## Statistical Rethinking — Richard McElreath

### Summary
Interactions allow the effect of one predictor to depend on the value of another predictor. This chapter demonstrates: survivorship bias (manatees/bombers), the Africa-ruggedness GDP reversal, symmetry of interactions, continuous×continuous interactions (tulips: water×shade), centering for interpretability, and triptych plots for visualization.

### Key Concepts

**1. Survivorship Bias (Conditioning on Survival)**
- Manatee scars: propeller scars are common among survivors → temptation to add propeller guards. But manatees killed by keels never survive to show scars. The real killer is invisible in the surviving data.
- WWII bombers: returning planes showed bullet holes everywhere EXCEPT cockpit and engines. Abraham Wald's insight: armor the UNDAMAGED parts — those are where fatal hits land.
- "Data are conditional on how they get into our sample"
- **For our model: when analyzing which SP characteristics predict wins, we only see SPs who stayed in the rotation (survivors). SPs who were terrible got demoted/released. Conditioning on "still pitching in August" biases our data toward survivors.**

**2. Interactions: Effect of X Depends on Z**
- Africa/ruggedness/GDP: outside Africa, rugged terrain → lower GDP (harder transport). Inside Africa, rugged terrain → HIGHER GDP (protected against slave trade).
- Including a dummy variable for Africa allows different intercepts (parallel lines) but NOT different slopes
- Including an interaction (γᵢ = βR + βAR × Aᵢ) allows DIFFERENT SLOPES → the reversal emerges
- WAIC strongly favored the interaction model (97% of model weight)
- **For our model: many baseball effects are interactions. Park factor effect DEPENDS ON pitcher handedness. Platoon advantage DEPENDS ON pitch mix (R122). Bullpen fatigue effect DEPENDS ON number of recent high-leverage innings. These can't be modeled as simple additive effects.**

**3. Symmetry of Interactions**
- "How much does the influence of ruggedness depend upon being in Africa?" = "How much does the influence of being in Africa depend upon ruggedness?"
- These are mathematically IDENTICAL — the model doesn't prefer one interpretation
- Which framing is more useful depends on causal reasoning, not the model
- **For our model: "Does park factor effect depend on handedness?" = "Does handedness effect depend on park?" Same model, different framing. Choose the framing that matches your causal theory.**

**4. Continuous × Continuous Interactions (Tulips)**
- Water and shade both affect blooms, but water makes shade MORE important (and vice versa)
- At low water, shade barely matters. At high water, shade dramatically reduces blooms.
- "Tulips need both water and light to produce blooms. At low water levels, shade can't have much of an effect."
- **Triptych plots**: panel of 3 plots showing the bivariate relationship at different values of the conditioning variable — best way to visualize interactions

**5. Centering Makes Interactions Interpretable**
- With un-centered predictors, main effects are meaningless (they describe the slope when other predictor = 0, which may be impossible)
- With centered predictors, main effects describe slope at the AVERAGE value of the other predictor
- Intercept becomes the grand mean of the outcome variable
- Centering also prevents numerical estimation problems
- **This reinforces R291: center everything around league average. Then interaction terms describe how effects change at AVERAGE conditions.**

**6. Don't Split Data — Model the Interaction**
- Splitting data by group (Africa/not-Africa) wastes information: (1) common parameters like σ estimated less accurately, (2) can't quantify uncertainty about the grouping variable, (3) can't do model comparison, (4) prevents information borrowing across groups
- **For our model: don't fit separate models for AL and NL, or for home and away. Fit one model with interaction terms. This borrows information across groups and is statistically superior.**

### Direct Applications to Our Model

1. **Many baseball effects ARE interactions.** Park factor × handedness. Platoon split × pitch mix. Bullpen fatigue × leverage. Rest days × SP age. These must be modeled as interactions, not simple additive effects, or we'll miss reversals like Africa/ruggedness.

2. **Survivorship bias in our training data.** We only see performance from pitchers who survived in the rotation and hitters who kept their roster spots. SPs who were terrible were already removed. This biases our "what predicts SP success" analysis toward survivors.

3. **Triptych plots for model diagnostics.** When we build the model, visualize predictions at LOW, MEDIUM, and HIGH values of conditioning variables. If the slopes don't change across triptych panels, the interaction isn't working. If they do, it IS working.

4. **Never split data by group.** One model with interactions > separate models per group. This borrows information, estimates common parameters more accurately, and enables model comparison.

### Key Quotes
- "Conditioning is one of the most important principles of statistical inference."
- "Manatees and bombers that perished look different" — survivorship bias
- "Once there are interactions in a model, the effect of changing a predictor depends upon the values of the other predictors."
- "Linear interactions are symmetric. Within the model, there's no basis to prefer one interpretation over the other."
- "The best thing to do is to plot implied predictions."

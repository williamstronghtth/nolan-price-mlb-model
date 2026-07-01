# Book 9, Chapter 11: Monsters and Mixtures
## Statistical Rethinking — Richard McElreath

### Summary
"Monster" models built by piecing together simpler components. Three types: (1) ordered categorical models using cumulative link functions (trolley problem moral judgments), (2) zero-inflated models mixing a binary process with a count process (drinking monks), and (3) over-dispersed models using continuous mixtures (beta-binomial, gamma-Poisson/negative-binomial). Key principle: when your data come from multiple processes mixed together, model the mixture explicitly rather than pretending a single process generated everything.

### Key Concepts

**1. Ordered Categorical Models (Cumulative Link)**
- Outcomes like survey ratings (1-7) are ordered but distances between categories aren't equal
- Cumulative logit link: model cumulative probabilities, not raw categories
- Each cutpoint (intercept) represents the log-cumulative-odds boundary between categories
- Predictors shift the entire distribution of cumulative probabilities
- Trolley problem: action, intention, and contact principles all independently shift moral judgments, with contact × intention having the largest interaction effect

**2. Zero-Inflated Models**
- Zeros can arise from TWO different processes: (a) the process that generates events failed to start (monks drinking), or (b) events were generated but happened to produce zero (monks worked but finished nothing)
- ZIPoisson: y ~ ZIPoisson(p, λ) where p = probability of "structural" zero, λ = rate when process is active
- Two linear models, two link functions: logit for p, log for λ
- Can recover the mixing proportion p even though we can't label individual zeros
- "Count variables are especially prone to needing a mixture treatment"

**3. Over-Dispersion**
- When observed variance exceeds what the model predicts (e.g., more variance than binomial np(1-p))
- Signals an omitted variable or a mixture of different rates/probabilities
- Beta-binomial: each observation has its own probability, drawn from a Beta distribution
- Gamma-Poisson (negative-binomial): each observation has its own rate, drawn from a Gamma distribution
- "Ignoring over-dispersion can lead to all the same problems as ignoring any predictor variable"

**4. Key Design Principle: Model the Generating Process**
- "You don't have to wait for a mathematician to legalize the model you need"
- Validate custom models by simulating dummy data and recovering known parameters
- "Transform your modeling to cope with the inconvenient realities of measurement, rather than transforming measurements to cope with the constraints of your models"

### Direct Applications to Our Model

1. **Baseball counts are almost certainly over-dispersed.** Game run totals, strikeout counts, walk counts — all likely have MORE variance than simple Poisson/binomial predict. This is because each game is a mixture of different game types (pitcher duel, slugfest, bullpen game). We should use negative-binomial or similar over-dispersed models rather than plain Poisson when modeling counts.

2. **Zero-inflation applies to rare baseball events.** No-hitters, shutouts, errors, stolen bases — all have excess zeros from structural reasons (pitcher too good to hit, catcher too good to steal on, defense too clean to error). A ZI model separates "the event couldn't have happened" from "it could have but didn't."

3. **Mixture thinking for game totals.** A game total of 3 could come from a genuine pitcher's duel (both SPs dominant) OR from a rain-shortened game OR from defensive dominance. Different processes, same count. A mixture model that separates these processes would be more honest than treating all low-scoring games identically.

4. **Ordered categories for line value assessment.** Instead of modeling edge as continuous, we could model it as ordered categories: strong pass / lean pass / lean bet / standard bet / strong bet. This cumulative approach naturally handles the non-linear relationship between probability and sizing.

### Key Quotes
- "By piecing together parts of different creatures, it's easy to make a monster."
- "Count variables are especially prone to needing a mixture treatment."
- "Ignoring over-dispersion can lead to all the same problems as ignoring any predictor variable."
- "Transform your modeling to cope with the inconvenient realities of measurement, rather than transforming measurements to cope with the constraints of your models."
- "You don't have to wait for a mathematician to legalize the model you need."

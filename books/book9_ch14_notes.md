# Book 9, Chapter 14: Missing Data and Other Opportunities
## Statistical Rethinking — Richard McElreath

### Summary
Two practical applications of Bayesian inference: (1) incorporating measurement error into models, and (2) imputing missing data. Both work by the same principle: replace known values with probability distributions and let Bayesian updating handle the rest. Key insight: information flows in ALL directions — measurement uncertainty affects regression parameters, and regression parameters affect measurement estimates (bidirectional shrinkage).

### Key Concepts

**1. Measurement Error: Replace Data with Distributions**
- Standard approach: treat observed values as truth. Problem: ignores that some measurements are more uncertain than others.
- Bayesian approach: replace each observation with a distribution (mean = observed value, SD = standard error)
- D_OBS,i ~ Normal(D_EST,i, D_SE,i) — the observed value is drawn from a distribution around the true value
- D_EST,i then enters the regression as the "outcome"
- Result: information flows BOTH ways. Uncertain measurements are shrunk toward the regression line. The regression parameters are also adjusted to account for uncertainty.

**2. Shrinkage from Measurement Error**
- Divorce rate example: states with more measurement error (small populations) get shrunk MORE toward the regression prediction
- "Ignoring measurement error tends to exaggerate associations between outcomes and predictors"
- States with extreme age-at-marriage AND high measurement error → their divorce rates get pulled toward the regression line
- With measurement error modeled: coefficient for age-at-marriage HALVED (from -1 to about -0.5)
- **This is a huge practical finding: ignoring measurement error inflates effect sizes**

**3. Error on Predictors Too**
- Same approach works for predictor variables with measurement error
- Replace the predictor with a distribution, estimate the true value as a parameter
- Can even have error on BOTH outcome and predictor simultaneously
- The model propagates all uncertainty appropriately

**4. Bayesian Imputation of Missing Data**
- Missing values = parameters to be estimated
- Assign a distribution to the missing variable (e.g., Normal(μ_nc, σ_nc)) and let the model estimate the values
- The regression and the imputation model share parameters → information flows between them
- "The only courage required is to jointly model all of the data"
- Result: can use ALL cases, even those with missing values, getting more information from the data

**5. Missing at Random vs Not at Random**
- Missing at Random (MAR): missingness doesn't depend on the missing value itself → standard imputation works
- Missing Not at Random (MNAR): missingness depends on the missing value → need to MODEL the missingness process
- "If you can make a model of how missingness arises in the data, you can use Bayesian inference to figure out what the data say about the model"

**6. The Pancake Principle: No Cleverness Required**
- Bertrand's box paradox: most people get it wrong intuitively, but cold application of conditional probability gives the right answer
- "There's no need to be clever when you can be ruthless"
- Same principle applies to measurement error and missing data: state your assumptions, let probability theory derive the implications
- "Assumptions are not oaths. You can try different assumptions to explore the sensitivity of inference to them."

### Direct Applications to Our Model

1. **Baseball stats have measurement error — and it varies by sample size.** A pitcher's FIP over 30 IP has much more measurement error than FIP over 200 IP. Currently we treat both as equally precise. Incorporating measurement error would: (a) shrink imprecise estimates toward the regression prediction, and (b) prevent small-sample outliers from distorting our model.

2. **Ignoring measurement error INFLATES our effect sizes.** McElreath showed the age-at-marriage coefficient was cut in HALF when measurement error was included. Our model's estimated effects (park factors, platoon splits, bullpen fatigue) may all be overstated if we ignore the uncertainty in the inputs.

3. **Missing data is everywhere in baseball.** Pitcher hasn't faced a team yet (no matchup data). New park (no park factor history). Player called up mid-season (partial data). Instead of dropping these cases, impute the missing values from the population distribution — using the same multilevel framework (R309-R310).

4. **Bidirectional information flow.** When we model measurement error, the regression informs our beliefs about the TRUE values of each data point, and the data points inform the regression. This is the Bayesian version of "regression to the mean" — uncertain observations get pulled toward the model's prediction.

### Key Quotes
- "There's no need to be clever when you can be ruthless."
- "Ignoring measurement error tends to exaggerate associations between outcomes and predictors."
- "The only courage required is to jointly model all of the data."
- "Assumptions are not oaths. You can try different assumptions to explore sensitivity."
- "Information flows in both directions — the uncertainty in measurement influences the regression parameters, and the regression parameters influence the uncertainty in measurements."

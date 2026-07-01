# MODEL PRINCIPLES — Non-Negotiable Rules

## These rules override ALL other decisions. Check them BEFORE implementing anything.

---

### 1. TEST BEFORE YOU TRUST
Every new feature, theory, or change must be validated against historical data BEFORE inclusion in the model. No exceptions.
- **Source:** Aronson R324 (walk-forward only), Tetlock R234 (forecast-measure-revise)
- **How:** Backtest the feature independently. Does it improve out-of-sample performance?
- **Violation example:** Adding platoon advantage at equal weight without checking if it had any edge (it didn't — 0.4% across 12,122 games)

### 2. WEIGHT BY EVIDENCE, NOT BY DEMOCRACY
Features that predict outcomes strongly get heavy weight. Features that don't get zero weight. Never give equal weight to unequal evidence.
- **Source:** McElreath R297 (model averaging by predictive power), Tetlock R248 (diagnostic value)
- **How:** Each feature's weight should be proportional to its demonstrated edge in backtesting
- **Violation example:** Giving platoon (0% edge) the same weight as bullpen (75% edge at extremes)

### 3. COMPLEXITY MUST EARN ITS PLACE
Every added feature increases overfitting risk. A new feature must PROVE it improves out-of-sample results, not just in-sample fit.
- **Source:** McElreath R296 (more parameters = better fit, worse prediction), Aronson R323 (data mining bias multiplies)
- **How:** Compare V(n) vs V(n+1) on holdout data. If V(n+1) isn't better, keep V(n)
- **Violation example:** Adding 6 new features without backtesting V11 against V10

### 4. THE MODEL THAT WORKS STAYS
Never replace a profitable model until the replacement has proven itself out-of-sample. Keep the working version locked and unchanged.
- **Source:** Aronson R325 (White's Reality Check), Poundstone R321 (survival motive)
- **How:** V10 stays locked in production. V11 must beat V10 in backtest before deployment
- **Violation example:** Shipping V11 to production because it "should" be better without running the numbers

### 5. KNOW WHAT YOU DON'T KNOW
Acknowledge gaps honestly. When data is missing, say so. When a feature can't be tested, mark it as theoretical. Never pretend certainty you don't have.
- **Source:** Tetlock R238 (calibration precision separates pros from amateurs), McElreath R288 (propagate ALL uncertainty)
- **How:** Every feature gets a confidence tag: VALIDATED (backtested), THEORETICAL (book-supported but untested), or UNPROVEN
- **Violation example:** Claiming lineup/injury impact is worth -4.0 points based on Book 4's theory without validating it against our data

### 6. CHECK THE BOOKS FIRST
Before implementing any baseball-specific feature, review what Books 1-5 (the baseball books) say about it. They contain 160+ rules from peer-reviewed sabermetric research.
- **Source:** The entire model is built on book knowledge
- **How:** grep the book notes for the relevant topic before building
- **Violation example:** Building a platoon model at the starter level without checking that Book 1 Ch 3 already proved batter/pitcher matchup history is noise

### 7. INDEPENDENT VALIDATION OR IT DOESN'T COUNT
If a feature can't be validated independently of the data used to discover it, it's not real. In-sample performance proves nothing.
- **Source:** Aronson R326 (expect 30-50% deterioration from backtest to live), McElreath R315 (half of science may be wrong)
- **How:** Walk-forward testing. Train on years 1-3, test on year 4. If it doesn't work out-of-sample, it's noise.
- **Violation example:** Testing a feature on 2021-2025 data, seeing it works, and deploying it without a holdout year

### 8. FEWER BETS, HIGHER QUALITY
When in doubt, bet less. The edge is in selectivity, not volume. V7 proved this: 40 bets at 70% beats 200 bets at 62%.
- **Source:** Poundstone R318 (no edge = no bet), Tetlock R266 (perspiration > inspiration)
- **How:** If the composite score is borderline, PASS. The next game is tomorrow.
- **Violation example:** Lowering thresholds to get more volume and watching the win rate drop below profitability

### 9. THE MARKET IS SMART BUT NOT PERFECT
Respect the closing line. If our model disagrees with the market by 15%+, we're probably wrong — not them. The edge is in the 3-8% mispricing zone, not in claiming the market is wildly off.
- **Source:** PaperMLB STRATEGY.md kill switch, Book 5 R179-R193 (market mechanics)
- **How:** If composite score implies the market is off by more than 15%, skip the bet or reduce size
- **Violation example:** Betting heavily against a -300 favorite because our model says they're only -150

### 10. DOCUMENT EVERYTHING
Every decision, every test result, every rule change gets written down. Future-you needs to know why past-you made that choice.
- **Source:** Tetlock R261 (postmortems — honest about wins too), R266 (perpetual beta requires a trail)
- **How:** Memory files, commit messages, PRINCIPLES.md, model/rules.md
- **Violation example:** Changing a weight and not recording why

---

*Last updated: 2026-03-25. These principles are derived from 326 rules across 11 books.*
*When a principle and a shortcut conflict, the principle wins.*

---

## Alert Triggers (from Oliver Kensington's stress test)

These trigger an IMMEDIATE pause and reassessment. Do not wait for Sunday review.

1. **5+ game losing streak** — Stop betting, review last 5 picks for pattern
2. **Drawdown exceeds 10%** — Reduce to minimum bet size ($20) until recovery
3. **Win rate drops below 60% after 30+ bets** — Pause model, investigate drift
4. **Model recommends 5+ bets per day** — Something is broken, do not bet
5. **Live win rate deviates from backtest by 15%+** — Model may be overfit

## Calibration Protocol (first 50 bets)

- First 50 bets: $40 stake (half size)
- Track: predicted probability vs actual outcome for each bet
- After 50 bets: if win rate ≥ 65%, scale to $80
- After 50 bets: if win rate < 60%, pause and retrain
- Weekly review with Oliver every Sunday

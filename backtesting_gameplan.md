# Backtesting Gameplan — March 25, 2026

## The Goal
Validate our 326-rule V1 model against historical MLB data using rigorous methodology (Aronson Ch 6/8, McElreath Ch 6, Tetlock Ch 3). Determine which rule clusters have real edge vs which are noise.

---

## What I Need From Chris

### 1. Data Access
- [ ] **Kaggle account or API key** — So I can search and download MLB datasets directly (game results + historical betting lines)
- [ ] **Any datasets you already have** — If you've found or downloaded anything, drop it in the workspace

### 2. Permissions / Tools
- [ ] **Python environment** — I'll need pandas, numpy, scipy, and scikit-learn for the analysis. Confirm I can install packages if needed.
- [ ] **Internet access for data pulls** — Retrosheet files are downloadable, Kaggle needs API auth
- [ ] **Disk space check** — Historical MLB data across multiple seasons could be a few GB

### 3. Decisions (Need Your Call)
- [ ] **How many seasons?** — I'd recommend 5-7 years (2018-2024) for depth, with 2024 as our untouched holdout. But you pick the range.
- [ ] **Bet types to test first** — Totals (O/U), run lines, or both simultaneously? I'd start with totals since our model has the most rules there.
- [ ] **Risk tolerance for the backtest** — Are we testing at quarter-Kelly, half-Kelly, or full Kelly sizing? (I recommend half-Kelly per Book 10)

---

## What I'll Be Doing

### Phase 1: Data Collection & Cleaning (Morning)
- Download Retrosheet game logs for target seasons
- Pull Kaggle datasets with historical betting lines
- Merge outcomes with closing lines into one clean dataset
- Validate data quality — missing games, line discrepancies, etc.
- Pull supporting stats from FanGraphs/Savant as needed

### Phase 2: Model Implementation (Midday)
- Translate our rule clusters into testable signals:
  - **Pitching rules** (starter quality, bullpen, matchups)
  - **Hitting rules** (lineup, splits, park factors)
  - **Situational rules** (weather, travel, rest, motivation)
  - **Market rules** (line movement, value spots)
- Build composite scoring for each game
- Implement bankroll management rules (Kelly sizing)

### Phase 3: Walk-Forward Backtest (Afternoon)
- Split data: in-sample (e.g., 2018-2023) / out-of-sample (2024)
- Run model against in-sample data
- Apply **White's Reality Check** to correct for multiple rule testing
- Identify which rule clusters survive significance testing
- Detrend against the vig (benchmark is -4.5% to -5%, not zero)

### Phase 4: Validation & Report (End of Day)
- Run surviving rules against holdout season (2024) — ONE shot, no peeking
- Calculate: hit rate, ROI, Brier scores, max drawdown, Sharpe ratio
- Apply the 30-50% deterioration discount (Aronson R326)
- Produce a clear report: what works, what doesn't, what needs more data

---

## What You Need to Enable

| Item | Why | How |
|------|-----|-----|
| **Kaggle API key** | Download datasets programmatically | Go to kaggle.com → Account → Create API Token → send me the kaggle.json |
| **Python packages** | Statistical analysis | Just confirm I can run `pip install` — I'll handle the rest |
| **Time** | This is a full-day job | Phases 1-2 are independent, you can check in at Phase 3 |
| **Season range decision** | Drives everything else | Tell me how far back you want to go |
| **Bet type priority** | Focus the first pass | Totals, run lines, or both? |

---

## What Success Looks Like
- We know exactly which rule clusters have statistically significant edge after multiple-comparison correction
- We have a realistic ROI estimate (post-deterioration discount) for the 2026 season
- We have a bankroll plan with proper Kelly sizing
- We have a clear list of rules to KEEP, rules to KILL, and rules that need more data

---

## What Failure Looks Like (And Why That's Still Good)
- If zero rules survive White's Reality Check, that tells us our model needs restructuring before Opening Day — better to know now than after losing real money
- Aronson tested 6,402 rules and got zero survivors. We have 326 rules built on better foundations (books, not curve-fitting), but intellectual honesty demands we accept whatever the data says

---

*"Beliefs are hypotheses to be tested, not treasures to be guarded." — Tetlock/Book 8*

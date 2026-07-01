# Book 3: Analyzing Baseball Data with R
## Chapter 2: Introduction to R
### Authors: Max Marchi and Jim Albert

## Key Findings — Data Analysis Methodology

This chapter is primarily an R programming tutorial. The baseball-analytical content is limited but establishes important methodological principles.

### FIP (Fielding Independent Pitching) — Formal Definition
- FIP = (13×HR + 3×BB - 2×K) / IP
- Measures pitching performance dependent ONLY on plays that don't involve fielders
- This is the computational implementation of DIPS theory (R85-R91)
- Spahn's best FIP season (1952: 0.345) differed from his best ERA season (1953: 2.10) — confirming that ERA and FIP can disagree, and FIP is more predictive

### The Analytical Workflow Pattern
Every analysis in this book follows a consistent pattern:
1. **Load data** from one of the four sources (Lahman, Retrosheet, PITCHf/x)
2. **Filter/subset** to the relevant players, seasons, situations
3. **Compute derived statistics** from raw count data (wOBA, FIP, OBP, etc.)
4. **Split-apply-combine** — split data by groups (teams, players, handedness), apply analysis, combine results
5. **Visualize** patterns to identify edges

This workflow is how every rule in our model was originally discovered — someone followed this pattern on the public data.

### Key Derived Statistics Must Be Computed, Not Looked Up
- Lahman database contains ONLY count stats (AB, H, HR, BB, SO, etc.)
- ALL rate stats (AVG, OBP, SLG, wOBA, FIP, WHIP) must be COMPUTED
- This is important: it means the raw data is neutral — the analysis is where the edge lives
- Different analysts computing different derived stats from the same raw data can reach different conclusions

### Data Manipulation Principles
- **Merging datasets** across sources (Lahman ↔ Retrosheet ↔ PITCHf/x) via player IDs is foundational
- **Splitting by groups** (by team, by count, by platoon, by base/out state) is how context-dependent analysis works
- **Ordering and ranking** reveals which variables matter most for a given question
- The plyr package's split-apply-combine pattern maps directly to how we analyze baseball: split all PAs by base/out state → compute run expectancy for each state → combine into the RE matrix

### Warren Spahn Case Study — Career Analysis Methodology
- Computed FIP, WHIP, W-L% for every season
- Compared Boston vs Milwaukee splits (different environments)
- Found FIP identified different "best seasons" than ERA
- This is the same principle as R85-R91: use defense-independent measures to evaluate pitchers

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | The split-apply-combine analytical workflow is the computational foundation for every context-dependent analysis in our model. FIP formula is now formally documented: (13×HR + 3×BB - 2×K) / IP. All derived statistics must be computed from raw count data — the raw data is neutral, the analysis is the edge. Merging across data sources (Lahman + Retrosheet + PITCHf/x) via player IDs enables the multi-granularity analysis that produces our model's insights. No new betting rules, but the methodology is essential infrastructure. |
| NEW RULES | None (methodology chapter) |

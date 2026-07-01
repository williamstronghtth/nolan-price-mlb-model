# Book 3: Analyzing Baseball Data with R
## Chapter 5: Value of Plays Using Run Expectancy
### Authors: Max Marchi and Jim Albert

## Key Findings — The Computational Core of the Model

### The Run Expectancy Matrix — Computed from Actual Data
- 24 states (8 base configurations × 3 outs) → average runs scored in remainder of inning
- 2011 RE Matrix:

| State | 0 outs | 1 out | 2 outs |
|---|---|---|---|
| 000 (empty) | 0.47 | 0.25 | 0.10 |
| 001 (3rd) | 1.45 | 0.94 | 0.32 |
| 010 (2nd) | 1.06 | 0.65 | 0.31 |
| 011 (2nd+3rd) | 1.93 | 1.34 | 0.54 |
| 100 (1st) | 0.84 | 0.50 | 0.22 |
| 101 (1st+3rd) | 1.75 | 1.15 | 0.49 |
| 110 (1st+2nd) | 1.41 | 0.87 | 0.42 |
| 111 (loaded) | 2.17 | 1.47 | 0.76 |

- **"Remarkably, these run expectancy values have not changed over the recent history of baseball"** — 2002 and 2011 matrices are nearly identical
- This stability means the RE matrix is a reliable, durable tool — not era-dependent for recent decades

### Run Value = The Universal Currency
- **RUNS VALUE = RE(New State) - RE(Old State) + Runs Scored on Play**
- Every plate appearance, every play, every decision can be measured in this single unit
- Pujols GIDP with runner on 1st, 1 out → new state: 000 with 3 outs → runs value = -0.496
- Pujols grand slam with bases loaded, 0 outs → runs value = +2.38 (NOT +4, because the bases-empty state after has lower RE than bases-loaded state before)
- Total season runs value = sum of all individual play run values

### Run Values of Different Base Hits
- **Mean HR run value: 1.392** (not 4.0 — most HRs hit with bases empty where value = 1.0)
- **Mean single run value: 0.442**
- HR/single ratio: 1.392/0.442 = **3.15** — NOT 4.0 as slugging percentage assumes
- This is WHY wOBA's weights differ from SLG's 1/2/3/4 scale — the actual run values aren't linear
- Most valuable HR: bases loaded, 2 outs → 3.34 runs value (occurred 41 times in 2011)
- Most valuable single: bases loaded, 2 outs, runner thrown out trying to score on error → 2.56 runs value
- A single CAN have NEGATIVE runs value (runner on 2nd thrown out at plate = -0.56)

### Opportunity vs Success — The Two Dimensions of Player Value
- **Runs.Start** (sum of RE states for all PAs) = opportunity to produce runs
- **Runs.Value** (sum of actual run values) = what the player did with those opportunities
- Players with more opportunity (higher Runs.Start) tend to create more runs — but the spread is wide
- Some players (Napoli 2011) create 40+ runs with below-average opportunities — these are genuinely elite hitters the market may undervalue
- Lineup position determines opportunity: #3/#4 hitters get the most valuable base/out states
- BUT: a 6th-place hitter who produces 40+ runs is more impressive per-opportunity than a #3 hitter who produces the same

### Stolen Base Values — Computed from RE Changes
- 2011: 76.8% success rate on stolen base attempts
- SBs have positive but small run values (mostly 0-0.3 runs)
- CSs have negative run values — larger in magnitude than the SB gains
- The three spikes in CS negative values = caught stealing with runner on 1st at 0, 1, and 2 outs (the most common situation)

### The RE Matrix Is Stable Over Time
- 2002 vs 2011 comparison: virtually identical values
- This means our RE-based rules (R19-R23, R43, R65-R68, R73-R75) are durable — not just products of a specific era
- The matrix CAN be recomputed for any era, park, or pitcher quality if needed

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three critical additions: (1) The Run Expectancy matrix is now formally documented with 2011 values — this is the computational engine behind run values, play values, and wOBA weights. It is stable across recent eras (2002 ≈ 2011), confirming our RE-based rules are durable. (2) The actual HR/single run value ratio is 3.15, NOT 4.0 — slugging percentage's 1/2/3/4 weighting is wrong. wOBA's empirical weights are correct because they derive from actual RE changes. (3) Player opportunity (Runs.Start) must be separated from success (Runs.Value) — a player who produces high run value from low opportunity is genuinely elite, while a high-opportunity/low-production player is overvalued by counting stats. |
| NEW RULES | R112, R113, R114 |

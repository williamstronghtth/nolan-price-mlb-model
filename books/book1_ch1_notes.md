# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 1: TOOLSHED
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Concepts

### 1. Base/Out States (24 combinations)
- Everything in baseball is about **context**
- 24 base/out states define what can happen in an inning
- Inning always starts: bases empty, no outs (RE = .555 runs, 1999-2002)
- Events cause transitions between states — that's where value lives

### 2. Run Expectancy (RE)
- Expected runs from each base/out state to end of inning
- Man on 1st, no outs = .953 runs expected
- Men on 2nd & 3rd, one out = 1.467 runs expected
- RE tables change with run environment (era, park, pitcher quality)

### 3. Run Values by Event
- HR: +1.397 runs above average
- 3B: +1.070
- 2B: +0.776
- 1B: +0.474
- NIBB (walk): +0.323
- Out: -0.299
- **Context matters**: Sac bunt situations have higher starting RE than regular bunts — raw "runs to end of inning" is misleading without accounting for starting state

### 4. wOBA (Weighted On-Base Average)
- Superior to OPS for evaluating hitters
- Weights: HR 1.70, 3B 1.37, 2B 1.08, 1B 0.77, NIBB 0.62 (relative to out)
- Scaled to OBP: average ~.340, great hitter .400+, poor hitter <.300
- Directly derived from run values — mathematically rigorous
- OPS approximation: (OBP × 2 + SLG) / 3 ≈ wOBA, but wOBA is precise

### 5. Markov Chains
- State-to-state transitions — sequence of events prior to entering a state is unimportant
- Can model run distributions for ANY pitcher/team quality
- Average team (5 R/G): 70.2% of innings are scoreless from bases empty, no outs
- Elite pitcher (3.2 R/G): 78.5% of innings scoreless from same state
- **Betting edge**: Can calculate exact scoring probabilities for specific matchups

### 6. Win Expectancy
- For any game state (half-inning, score, base, out) → probability of winning
- Win values ≠ Run values — context of WHEN events happen matters
- HR win value: .1234 wins
- Sac bunts and stolen bases have outsized win impact per run (9.5-9.9 runs/win vs ~11-12 normal)
- IBB has reduced win impact — managers issue it in low-leverage spots

### 7. Random Fluctuations — THE CRITICAL INSIGHT
- **Small samples are unreliable and dangerous**
- After 100 PA: 1/3 of average hitters will have OBP 67+ points from true skill
- After 1,000 batters faced: 1/20 pitchers will have OBP-against 30+ points off (nearly a full run ERA)
- Broadcasters hyping "4-for-5 lifetime" matchups = noise, not signal
- Consistency of measured results tells us almost nothing about true consistency

### 8. Regression Toward the Mean — THE MOST IMPORTANT TOOL
- **Always regress past performance toward the mean of SIMILAR players**
- For wOBA: add ~220 average PA to actual stats
- 220 PA = break-even point where measured wOBA becomes reasonably reliable
- Players hitting .370+ wOBA in a season → averaged .406 → next year .391
- Regression predicted .394 — nearly perfect
- Regress toward mean of SIMILAR players, not all players (e.g., pitcher hitting regresses toward pitcher mean)

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Primary offensive metric is now wOBA (not OPS/AVG). All player evaluations require regression to mean of similar players. Minimum 220 PA for reliable batter data. Run environment context mandatory. Win values replace raw run values for game-state analysis. Actionable edge: fade public narrative on hot/cold streaks when market prices small-sample noise. Falsification conditions documented for when regression rules break down. |
| NEW RULES | R19 (wOBA primary), R20 (220 PA minimum), R21 (regress to similar), R22 (run environment context), R23 (win value ≠ run value), R24 (fade streaks edge), R25 (falsification conditions) |

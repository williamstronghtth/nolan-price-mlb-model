# Book 3: Analyzing Baseball Data with R
## Chapter 9: Simulation
### Authors: Max Marchi and Jim Albert

## Key Findings — The Mathematical Engine

### Markov Chain Model for Half-Innings
- 25 states (24 base/out states + 3-outs absorbing state)
- Transition probabilities computed from actual 2011 play-by-play data
- The model assumes: probability of next state depends ONLY on current state (no momentum)
- Simulating 10,000 half-innings produces run distributions that closely match reality:
  - 74.8% of innings: 0 runs scored
  - 13.3%: 1 run
  - 6.6%: 2 runs
  - 3.1%: 3 runs
  - 0.8%: 5+ runs
- **Average runs per half-inning: 0.458** (close to actual ~0.47)

### Non-Batting Plays Add Runs in Specific States
- Comparing batting-only Markov simulation to actual RE matrix:
  - Most differences are small (±0.02 runs)
  - Largest differences: runner on 3rd with 0 outs (+0.09) and bases loaded with 2 outs (+0.07)
  - **Non-batting plays (wild pitches, passed balls, steals) matter most with runner on 3rd**
- Bases loaded with 2 outs: Markov underestimates by 0.07 because wild pitches/passed balls can score runs

### Average Number of PA Per Half-Inning: 4.28
- Computed from the fundamental matrix of the absorbing Markov chain
- Bases empty, 0 outs: 4.28 PA remaining
- Bases empty, 1 out: 2.88 PA remaining
- Runner on 3rd, 2 outs: 1.51 PA remaining
- **This is useful for estimating how many batters a pitcher will face in the remainder of an inning**

### Team-Specific Transition Probabilities — Smoothing Required
- Raw team counts are noisy for rare transitions (small samples)
- Solution: smooth team probabilities toward league average: P_est = (n/(n+K)) × P_team + (K/(n+K)) × P_all
- K = 1274 for the "100 2" state (varies by state)
- **This is Bayesian shrinkage** — the same regression-to-the-mean principle from R20-R21, applied to transition probabilities
- Without smoothing, team projections are unreliable for rare states

### Bradley-Terry Model for Season Simulation
- Teams assigned talents from Normal(0, σ=0.20)
- P(A wins) = exp(T_A) / (exp(T_A) + exp(T_B)) — equivalent to Bill James's log5 method
- σ=0.20 means: a team 1 SD above average (talent +0.20) wins ~55% of games
- A team 2 SD above average (talent +0.40) wins ~60% — extremely rare

### The Critical Season Simulation Findings
1. **Average teams (talent ≈ 0) regularly win 70-90 games just from randomness** — a 70-win team could be average talent with bad luck; a 90-win team could be average talent with good luck
2. **A team with talent +0.40 (truly excellent) has only ~60% chance of winning the pennant and ~35% chance of winning the World Series**
3. **The World Series winner is usually NOT the best team** — the best talent typically doesn't win because short series have too much variance
4. **This directly confirms R105 (playoffs are ~89% luck)** — even with a full mathematical simulation, the best team rarely wins it all

### The Talent-Wins Relationship is Noisy
- Smoothed scatterplot of talent vs wins across 1000 simulated seasons: positive trend but enormous spread
- Two teams with identical talent can finish 20+ games apart purely from randomness
- **This is why single-season records are poor predictors of next-season performance** — much of the variance is luck, not talent

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) The Markov chain model produces run distributions from transition probabilities — this IS the computational engine for run expectancy, and it works (simulation matches actual within 0.02 runs for most states). Team-specific transitions can be computed but MUST be smoothed toward league average (Bayesian shrinkage). (2) The Bradley-Terry/log5 model for game win probabilities: P(A wins) = exp(T_A)/(exp(T_A)+exp(T_B)). With σ=0.20, even the best team wins only ~60% of games. Average teams regularly win 70-90 games from luck alone. (3) Season-to-season randomness is enormous: the WS winner is usually NOT the best team, average teams can look like 90-win teams, and 70-win teams can be average-talent with bad luck. Pythagorean residuals (R110) capture this randomness — regression toward expected wins is a direct consequence of the simulation results. |
| NEW RULES | R126, R127, R128 |

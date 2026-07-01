# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 12: BLUFFING IN BASEBALL (Game Theory)
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### Game Theory Equilibrium in Baseball
- Baseball strategies involve competing decisions — like poker bluffing
- When both sides optimize, an **equilibrium** is reached where neither side can profit by changing strategy
- The fact that bunt RE ≈ swing-away RE in most situations is EVIDENCE that managers have reached near-equilibrium on bunting
- This is a profound finding: the data doesn't just tell us what's optimal — it shows that competition has already forced near-optimal play in many areas

### The Sacrifice Bunt Through Game Theory Lens
- If teams never bunted → defense plays back → batters get fewer hits → RE drops → bunting becomes correct again
- If teams always bunted → defense plays way up → bunting becomes terrible
- **Equilibrium: bunt sometimes, play defense somewhere in between → both strategies yield equal RE**
- Managers who bunt "too much" (like with pitchers): defense should play more aggressively, but NOT so aggressively that it forces the manager to correct his error
- **Don't encourage your opponent to play more optimally** — the poker principle of "throwing a bone"

### The Pitchout — Game Theory in Action
- Pitchout cost varies enormously by count:
  - 0-2 count: only 23 wOBA points (cheap) → break-even: only 18% chance runner is going
  - 2-1 count: 116 wOBA points (expensive) → break-even: ~54% chance runner is going
  - 0-0 count: most common for both SB attempts and pitchouts (45% of pitchouts)
- Managers guess right on pitchouts only ~23% of the time — no manager is significantly better at guessing
- But frequency varies wildly: Jimy Williams pitched out 106 times in 2001, others only 28 times in 405 games
- **Teams should adjust steal/H&R/squeeze frequency based on opponent manager's pitchout tendencies**
- Against pitchout-happy managers: steal less. Against pitchout-averse managers: steal more.
- Teams do NOT adjust enough to opponent tendencies

### Pitch Selection and Game Theory
- Pitchers throw ~50% first-pitch strikes, even though they CAN throw ~70% strikes when they really try (3-0 count data)
- Why? If they threw more first-pitch strikes → batters swing more → get more hits → equilibrium forces pitchers to throw fewer strikes
- Batters take first pitch 71% of the time vs 56% on second pitch → first pitch is significantly under-swung at
- **Patient batters (85-90% take rate): pitchers should throw ~60% first-pitch strikes**
- **Aggressive batters (50% take rate): pitchers should throw ~35-40% first-pitch strikes**
- The correct pitch in any situation is almost NEVER one pitch 100% of the time
- More extreme counts/situations → more skewed ratios (80/20, 90/10)
- Neutral counts → closer to 50/50 randomization

### The Meta-Principle
- **You cannot evaluate any baseball strategy in isolation.** The value of bunting depends on how the defense plays, which depends on how often you bunt, which depends on how the defense plays...
- Sabermetric analyses that evaluate strategies without game theory are INCOMPLETE
- The correct frequency of any strategy depends on: (1) cost/benefit ratio of success/failure, (2) opponent's anticipated response, (3) equilibrium dynamics
- If opponent plays sub-optimally → exploit it, but don't exploit it SO much that you force them to correct their error

## The Book Says (key quotes):
> "Even if bunting is not technically correct, if it's at all close, the batting team must sometimes attempt a sacrifice to keep the defense from playing all the way back."

> "When you know or suspect an opponent manager is calling for the bunt too little or too much, alter your strategy, but not too much that you force your opponent to start managing significantly more optimally."

> "Pitchers should rarely plan on throwing only one particular pitch in any given situation. They should randomly mix their pitches."

> "What we find fascinating is that much of the analyses done by even the most astute sabermetricians, especially when it comes to strategies like the stolen base, sacrifice bunt, and hit and run, do not include elements of game theory, and therefore, their conclusions are often incorrect."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Game theory is now a meta-framework layered on top of all strategic evaluations. No strategy (bunting, stealing, IBB, pitchout, pitch selection) can be evaluated in isolation — the opponent's response and equilibrium dynamics must be considered. The near-equilibrium state of most MLB strategies means that exploitable edges come from DEVIATIONS from equilibrium — managers who bunt too much/little, pitch out too much/little, or steal in wrong game states. The model must track manager tendencies as inputs. Pitch selection game theory (count-dependent randomization) affects how we model expected outcomes at the plate appearance level. Teams/managers that systematically deviate from game theory equilibrium are the primary source of in-game strategic edge. |
| NEW RULES | R77-R80 |

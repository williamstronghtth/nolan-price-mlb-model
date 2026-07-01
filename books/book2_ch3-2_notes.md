# Book 2: Baseball Between the Numbers
## Chapter 3-2: Did Derek Jeter Deserve the Gold Glove?
### Author: James Click

## Key Findings

### Traditional Defensive Stats Are Broken
- Errors are subjective judgment calls — "ordinary effort" is interpreted differently by different scorers
- Fielding percentage misses the biggest defensive skill: **range** (getting to balls in the first place)
- A player can't make an error on a ball he doesn't reach → errors = hits from defense's perspective
- **Human memory is a terrible data-collection device** — we overweight spectacular plays and underweight routine ones

### Jeter: The Case Study in Perception vs Reality
- Jeter 1996-2003: averaged Rate of ~88 (12 runs below average per 100 games at SS)
- Cost Yankees ~140 runs over 8 seasons (~1.5 games/year)
- Many of his "spectacular" plays would be routine for a better defensive SS like Tejada or Furcal
- 2004 Gold Glove year: improved to Rate 98 (still not the best — Tejada was better)
- 2005: first above-average season (Rate 104) in 10-year career

### Fielding Runs (FR) — The Better Metric
- Clay Davenport's FR uses 5 adjustments: park factor, balls in play, GB/FB tendency, pitcher handedness, men on base
- Avoids punishing players for working with high-K pitchers (fewer chances) or in extreme parks (Fenway)
- Converts defensive performance into runs saved/lost — directly comparable to offensive runs

### The Defensive Spectrum (James, updated)
- Original: 1B—LF—RF—3B—CF—2B—SS—C (easiest → hardest)
- **Updated finding: third base and center field should be SWAPPED** — players moving from 3B to CF were 4.4 runs better
- Corrected: 1B—LF—RF—CF—3B—2B—SS—C

### Position Change Run Values (from actual multi-position players)
- SS → 3B: +1.9 runs improvement
- SS → CF: +4.6 runs improvement
- LF → 3B: -2.4 runs (harder position)
- These translate directly: if a team needs to evaluate a position change, they can estimate the run impact

### Lineup Protection for Defense = Myth (Another One)
- No correlation between changes in 3B performance and SS performance when teams change third basemen
- A-Rod's presence at 3B did NOT measurably cause Jeter's defensive improvement
- Jeter's 2004-2005 jump was real but unprecedented — no SS as bad as him had ever improved that much

### Key Insight for Our Model: Defense = Runs
- Defense contributes significantly to run prevention — a bad SS costs 12-20 runs/year vs average
- This is the equivalent of ~1-2 wins purely from one defensive position
- **When evaluating a team's run prevention, defense MUST be factored separately from pitching**
- Team defensive quality affects BABIP (R91: 17% of BABIP is defense) and therefore pitcher ERA

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Team defense is now a formal model input separate from pitching. A bad defensive player at a key position (SS, CF, 2B) can cost 15-20 runs/year (~1.5-2 wins). Use Fielding Runs (FR) or similar range-based metrics, NOT errors or fielding percentage. The defensive spectrum provides run-value estimates for position changes. When evaluating a pitcher's ERA, always consider the quality of the defense behind him (connects to R91: 17% of BABIP = defense). Teams with elite defensive CF/SS have a structural pitching advantage that may not show up in pitcher peripherals alone. |
| NEW RULES | R92 |

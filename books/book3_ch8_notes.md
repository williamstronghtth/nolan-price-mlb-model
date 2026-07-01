# Book 3: Analyzing Baseball Data with R
## Chapter 8: Career Trajectories
### Authors: Max Marchi and Jim Albert

## Key Findings — Aging Curves Computed from Data

### The Quadratic Model: OPS = A + B(Age-30) + C(Age-30)²
- Three parameters capture an entire career:
  - **A** = predicted OPS at age 30
  - **Peak Age** = 30 - B/(2C) — the age of maximum performance
  - **C (curvature)** = rate of decline from peak — more negative = steeper decline
- Mantle: Peak age 27.1, Max OPS 0.984, curvature -0.00352 (steep decline)
- This simple model fits most careers remarkably well

### Peak Age Has Gradually Increased Over Baseball History
- 1880s: average peak age ~27
- 2000s: average peak age ~29
- Gradual upward trend over 120 years
- Likely driven by: better training, nutrition, medical care, financial incentives to extend careers

### Peak Age Correlates with Career Length
- **Short careers (2,000 AB): peak ~age 27**
- **Long careers (9,000+ AB): peak ~age 30**
- This is partly selection bias: players who peak late HAVE longer careers because they remain productive
- And partly real: players with diverse skills (R102) can adapt and maintain production later

### Peak Ages Vary by Position (1985-1995 data)
- All positions: peak ages generally fall between 27-32
- Wide variability within each position — not all players at a position age the same
- The quadratic model captures position-level differences when fit to individual players
- Catchers, shortstops tend toward earlier peaks; 1B, DH tend toward later peaks (consistent with the defensive spectrum)

### Trajectory SHAPE Matters as Much as Peak Age
- **Low curvature (C near 0):** Julio Franco, Johnny Damon — nearly flat trajectories, consistent but never dominant
- **High curvature (large negative C):** Roberto Alomar, Frankie Frisch — sharp peak then rapid decline
- **Moderate curvature:** Derek Jeter, Robin Yount — typical rise-and-fall
- **For projections: a player with high curvature who has passed his peak will decline FASTER than one with low curvature**
- This connects directly to R102 (skill-profile-dependent aging): diverse skills → lower curvature → slower decline

### Similarity Scores Identify Comparable Career Paths
- Bill James similarity score: 13 statistical categories + position value
- Used to find the 5-10 most similar historical players
- Comparing a current player's trajectory to his historical comparables = a form of PECOTA
- If a player's comparables all declined sharply after age 30, expect the same

### The Three Parameters Are Sufficient for Projection
- **A (level at 30)**: how good was the player at his peak?
- **Peak Age**: when did/will he peak?
- **C (curvature)**: how fast will he decline?
- With these three numbers, you can project future seasons with reasonable accuracy
- The quadratic model slightly oversimplifies (doesn't capture injury discontinuities) but is robust for most players

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Career trajectories are modeled as quadratic curves with three interpretable parameters (level, peak age, curvature). Peak age averages ~29 in the modern era. Players with long careers peak later (~30) vs short careers (~27). (2) Trajectory curvature (rate of decline) varies dramatically between players and is predictable from skill profile — diverse skills = slower decline (low curvature), one-dimensional = rapid decline (high curvature). This is the quantitative implementation of R102. (3) Historical comparable players (similarity scores) provide the best baseline for projecting a current player's future trajectory — if his comps all declined after 30, expect decline. This is the principle behind PECOTA and all comparison-based projection systems. |
| NEW RULES | R123, R124, R125 |

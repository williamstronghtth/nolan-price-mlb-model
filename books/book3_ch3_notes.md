# Book 3: Analyzing Baseball Data with R
## Chapter 3: Traditional Graphics
### Authors: Max Marchi and Jim Albert

## Key Findings — Visual Pattern Detection in Baseball Data

### OBP and SLG Are Two Independent Dimensions of Hitting
- Scatterplot of OBP vs SLG for Hall of Famers reveals they measure DIFFERENT skills
- OBP = ability to get on base (plate discipline, contact)
- SLG = ability to advance runners (power, extra-base hits)
- A player can be elite in one and average in the other — the combination matters
- **This is why OPS (OBP + SLG) works as a quick metric** — it captures both dimensions
- But OBP and SLG are NOT equally weighted in OPS → OBP is underweighted (should be ~1.8× SLG per Tom Tango's work in Book 1)

### HOF OPS Has Been Remarkably Stable Across Eras
- Loess smoothing of HOF player OPS by mid-career year: **OPS stays roughly constant over 120 years**
- Spike during 1930s (Ruth/Gehrig era) but otherwise flat
- **Steady decline in HOF OPS variability** in recent decades — Hall of Famers are becoming more similar to each other offensively
- This suggests the talent pool has become more competitive (connects to the league difficulty concept from Book 2's Batting Practice chapter)

### The 500-HR Club OPS Ranking Reveals Power ≠ Total Value
- Ruth, Williams, Foxx top the 500-HR club in OPS — NOT the most prolific HR hitters
- Players like Ernie Banks and Reggie Jackson are near the bottom of the 500-HR club in OPS
- **Home runs alone don't capture total offensive value** — reinforces R81 (RBI is noise) and R19 (wOBA as primary metric)
- The dotchart visualization makes this instantly clear — a skill that our model should replicate: always look at the FULL offensive profile, not one counting stat

### Comparing Career Trajectories Visually (Ruth, Aaron, Bonds, A-Rod)
- Ruth: S-shaped curve (late start as pitcher, dominant middle, decline)
- Aaron: nearly linear (remarkable consistency, 30-50 HR for most of career)
- Bonds: late-career explosion (below Aaron/Ruth until 35, then surged past)
- Each trajectory tells a different story about aging, skill profile, and era
- **Visual trajectory analysis complements the PECOTA aging curves from R102**

### Strikeout-to-Walk Ratio Shows Clear Era Trend
- K/BB ratio has increased dramatically over baseball history
- Pitchers with high K/BB in early eras were outliers; now it's the norm
- **This is why era adjustment is mandatory** (R22) — raw stats from different eras are incomparable

### The Analytical Principle: Visualization BEFORE Modeling
- The chapter repeatedly demonstrates: plot the data FIRST, then model
- Outliers, trends, and clusters are visible in scatterplots before any regression is run
- Smoothing curves (loess/lowess) reveal patterns that raw numbers obscure
- **For our model: always visualize before betting** — if a trend isn't visible in a clean plot, it's probably not real enough to bet on

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | OBP and SLG are confirmed as two INDEPENDENT dimensions of hitting — both must be evaluated, and OBP is underweighted in raw OPS (should be ~1.8× SLG). This reinforces R19 (wOBA > OPS) because wOBA properly weights OBP's higher importance. Visualization before modeling is a mandatory analytical step — if a pattern isn't visible in a clean plot, don't bet on it. Era-adjusted metrics are essential because raw stat distributions shift dramatically across eras (K/BB ratio trend). |
| NEW RULES | R108 |

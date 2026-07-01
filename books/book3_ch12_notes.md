# Book 3: Analyzing Baseball Data with R
## Chapter 12: Exploring Fielding Metrics with Contributed R Packages
### Authors: Max Marchi and Jim Albert

## Key Findings — Defensive Metrics Compared

### Six Fielding Metrics — How They Correlate
Weighted correlation matrix (2009 shortstops, weighted by innings):

| | UZR | DRS | TZL | RZR | FSR | Runs |
|---|---|---|---|---|---|---|
| **UZR** | 1.000 | .794 | .731 | .618 | .502 | .241 |
| **DRS** | .794 | 1.000 | .745 | .433 | .598 | .364 |
| **TZL** | .731 | .745 | 1.000 | .565 | .487 | .288 |
| **RZR** | .618 | .433 | .565 | 1.000 | .275 | .171 |
| **FSR** | .502 | .598 | .487 | .275 | 1.000 | .018 |
| **Runs** | .241 | .364 | .288 | .171 | .018 | 1.000 |

### Key Observations from the Correlation Matrix

1. **UZR and DRS have the highest correlation (.794)** — both use Baseball Info Solutions proprietary data. They're measuring nearly the same thing with slightly different methods.

2. **TZL (Total Zone) correlates well with UZR (.731) and DRS (.745)** — impressive because TZL uses only FREE Retrosheet data. This means a defensively-adjusted model doesn't require expensive proprietary data sources.

3. **Wizardry's "Runs" has the LOWEST correlations across the board** (.241 to .364 with the big three) — this historical method using only Lahman seasonal data captures something different than play-by-play based metrics.

4. **FSR (Fan Scouting Report — subjective fan evaluations) correlates moderately** (.50-.60) with UZR/DRS — fans can detect defensive quality to some degree, but not precisely.

5. **RZR has low unweighted correlations but higher weighted ones** (.618 vs .142 with UZR) — part-time players distort RZR significantly. **Always weight by playing time when computing correlations.**

6. **TZL (freely available) is the best DER predictor** (correlation .78 with DER at team level) — higher than even UZR (.63) or DRS (.62).

### The Six Metrics Explained
1. **UZR (Ultimate Zone Rating)** — BIS proprietary data, batted ball speed/trajectory/location
2. **DRS (Defensive Runs Saved)** — BIS data, direction + batted ball type + contact type
3. **TZL (Total Zone)** — Free Retrosheet data, batted ball type + location + batter handedness
4. **RZR (Revised Zone Rating)** — Zone-based, ratio of balls in zone converted to outs
5. **FSR (Fan Scouting Report)** — Subjective fan surveys (Tom Tango's system)
6. **Wizardry Runs** — Historical method from Lahman seasonal data only

### Rule of Thumb for Defensive Metrics
- **+15 runs or more:** elite defender
- **-15 runs or more:** terrible defender
- **0:** average
- For RZR: average ~.835, elite ~.940, terrible ~.700

### Jeter vs Rollins — The Case Study
- Career defensive trajectories visualized using UZR and DRS
- Confirms the findings from Book 2 Ch 3-2: Jeter was a below-average defender for most of his career
- Rollins was consistently above average
- **Multiple metrics agreeing on a player's defensive value = high confidence in the assessment**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Use multiple defensive metrics that agree, not a single one — UZR and DRS correlate .794 but are not identical. When multiple metrics agree on a player, confidence is high. When they disagree, be cautious. (2) TZL (freely available from Retrosheet) is a viable substitute for expensive proprietary metrics — it correlates .731-.745 with UZR/DRS and is the BEST predictor of team DER. Our model doesn't need BIS data to evaluate defense. (3) Always weight defensive metrics by playing time — unweighted correlations are distorted by part-time players. This applies to all positional evaluations: a metric from 1200 innings is far more reliable than one from 200 innings. |
| NEW RULES | R138, R139, R140 |

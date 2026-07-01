# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 11: RUNNING WILD (Baserunning & Stolen Bases)
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### Runner on 1st Disrupts the Defense — +14 wOBA Points
- With runner on 1st, less than 2 outs: batter gains 14 points of wOBA vs overall average
- Cause: defense plays DP depth, 1B holds runner, infield in → more balls get through
- With 2 outs: batter loses 3 points (defense plays normal depth)
- This is a HUGE batter advantage with less than 2 outs

### Which Batters Benefit Most from Runner on 1st?
- Left-handed batters: +20 points (exploit right-side hole)
- Right-handed batters: +10 points
- Slow runners at the plate: +18 points (ironic — speed less needed with infield in)
- Fast runners at the plate: only +5 points
- **Young batters: only +1 point** — completely fail to exploit the disrupted defense
- Old/experienced batters: +10-16 points — experience matters

### The Disruptive Runner HURTS the Batter — Critical Finding
- Non-disruptive runners on 1st: batter gains 12-16 points (regardless of runner speed)
- Fast AND disruptive runners: batter gains only **2 points** — the disruption nearly eliminates the defensive advantage
- **The stolen base attempt reduces batter wOBA by 22 points** compared to runner staying put
- Mechanism: batter takes pitches to protect runner, adjusts swing, defense repositions for the steal rather than DP depth

### Stolen Base Attempt Run Values — Net NEGATIVE on Average
- Average runner: gains .737 bases per attempt, .322 outs per attempt
- Net run value: -.025 runs per attempt — a NEGATIVE
- Fast-disruptive runners: +.015 runs per attempt (barely positive)
- Fast-non-disruptive: -.015 runs (negative — stealing too often)
- Average runners: -.038 runs per attempt
- Slow runners: -.072 runs per attempt — why do they steal at all?
- **Break-even success rate (ignoring batter impact): 72%**
- **League average success rate: only 67.8%** — teams steal TOO MUCH overall

### Break-Even Rates by Game State — HIGHLY Variable
| Situation | Break-Even |
|---|---|
| Random situation (run value) | 72% |
| Average across all actual game states | 68.7% |
| Tied game, late innings (8th-9th) | 60-63% |
| Up by 1, late innings | 65% |
| Up by 2-3, late innings | 65-67% |
| Down by 1 | ~70% throughout |
| Down by 2, 7th+ innings | 75%+ |
| Down by 2+, 9th inning | ~90%! |

### Key Game State Insight
- The cost of being caught stealing is nearly 2x the benefit of a successful steal in general
- When AHEAD: steal attempts have favorable risk/reward (base = insurance)
- When BEHIND by 2+: steal is terrible — out prevents big inning, safe only adds one base
- **Teams actually understand this partially** — they steal more when ahead. But they still steal too much when behind.
- In 8th+ innings of tied games (break-even 61%), runners were safe 70% — this is the BEST spot to be aggressive

### Other Findings
- Lefty pitchers: 8 percentage point steal-success disadvantage (58.7% vs 66.4% against RHP)
- Must include pickoffs as failed steal attempts and balks as successful steals for accurate analysis
- Batter handedness: NOT a significant factor in SB success rate
- Artificial turf: +3 percentage point advantage for runner (especially slow runners: +10 pts)

## The Book Says (key quotes):
> "A runner on first with less than two outs is an enormous disruption on the defense. The batter gains 14 points to his wOBA."

> "The disruptive runner has an enormously negative influence on the batter, enough to almost completely offset the disruption caused to the defense."

> "The stolen base attempt reduces the wOBA of the batter by 22 points."

> "The most desirable steal situations are tied games in the later innings or when ahead. The least desirable: down by 2+ in the later innings."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Stolen base analysis is now game-state dependent with variable break-even rates. Teams that steal aggressively when behind by 2+ late are destroying value (break-even 75-90%). Teams that steal in tied late games are in the best risk/reward spot (break-even 60-63%). Runner on 1st with <2 outs = +14 wOBA for batter (defensive disruption) — factor into run expectancy. Disruptive/aggressive baserunners negate this advantage for the batter. SB attempt costs batter 22 wOBA points. Net: the stolen base is almost always a net negative in run value; the win value is only positive in specific late-game situations. |
| NEW RULES | R73-R76 |

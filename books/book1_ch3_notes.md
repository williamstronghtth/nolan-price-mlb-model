# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 3: MANO A MANO
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### Batter/Pitcher Confrontation Stats = Useless
- Looked at 20,208 batter/pitcher pairs, 1999-2002
- Top 30 most lopsided "batter owns pitcher" matchups → in the following season, they hit league average (.349 wOBA). The edge DISAPPEARED.
- Top 30 most lopsided "pitcher owns batter" matchups → same result. League average (.343 wOBA).
- The 7 most extreme "batter owns pitcher" cases: ALL SEVEN reversed — pitchers dominated the batters the next year.
- Luis Gonzalez absolutely destroyed Andy Ashby (OBP .556, SLG 1.471 in 18 PA) → then crumbled in the next 12 PA.
- **Even 20-25 PA of batter/pitcher history tells you essentially nothing predictive.**

### Famiglia (Pitcher-Type Comparables) — Also Noise
- Grouping "similar" pitchers (same handedness, GB/FB tendency, K/BB profile) to increase sample size
- Even with ~60 PA against a pitcher "type" — still not enough to overcome noise
- Edgar Martinez destroyed la famiglia Adams (.547 wOBA in 51 PA) → hit .398 against them the next year, which was BELOW his overall .424 wOBA
- **60 highly targeted PA are still not enough to overwhelm 1,500 random PA of career data**

### The Real Platoon Effects That DO Exist:

**1. Handedness — YES, real (40-point swing)**
- Lefty batters: +25 pts vs RHP vs LHP
- Righty batters: +14 pts vs LHP vs RHP
- Combined swing: ~38-40 points in wOBA
- A .340 hitter becomes ~.350 with platoon advantage, ~.330 without
- Switch hitters oddly prefer RHP (possibly because many are converted RHBs)
- Teams DO exploit this but perhaps not enough

**2. Groundball/Flyball Tendency — YES, real (32-point swing)**
- GB pitchers dominate GB hitters (same-type disadvantage, like handedness)
- FB pitchers dominate FB hitters
- FB hitter vs GB pitcher = best matchup for hitter (+61 pts over GB hitter vs GB pitcher)
- **Teams are NOT exploiting this** — managers don't platoon based on GB/FB tendency. Untapped edge.

**3. Strike Zone Control — NO platoon effect**
- Good eye batters beat bad control pitchers AND good control pitchers equally (relative to poor eye batters)
- No interaction effect whatsoever

**4. Contact Rates — NO platoon effect**  
- Same pattern — no interaction between batter and pitcher contact tendencies

**5. Good Pitching vs Good Hitting — NO special interaction**
- Good pitchers pull ALL hitters down by exactly the same percentage (~14-15%)
- Good hitters pull ALL pitchers up by the same percentage
- "Good pitching beats good hitting" is a myth — it's symmetric
- A .300 pitcher vs .400 hitter = same result as .400 pitcher vs .300 hitter

## The Book Says (direct quotes):
> "Given the choice between a player's 1,500 PA over three years against the rest of the league, or 25 PA against a particular opponent, look at the 1,500 PA."

> "60 highly-targeted PA are still not enough evidence to overwhelm the knowledge contained in 1,500 random PA."

> "The platoon advantage based on handedness is real. There is a 40-point swing."

> "GB/FB platoon is real. Same-type tendencies mimic handedness. Managers are NOT making use of this."

> "Good pitching beats good hitting as much as good hitting beats good pitching."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Batter/pitcher matchup history is now formally excluded from the model — it's noise. Handedness platoon (+40 pts) is a confirmed input for every game evaluation. GB/FB platoon (+32 pts) added as a NEW and underexploited edge — the market likely underweights this because managers don't use it. "Good pitching beats good hitting" narrative is dead — interactions are symmetric, model treats them as such. Pitcher-batter matchup narratives in media are now a fade signal. |
| NEW RULES | R31-R36 |

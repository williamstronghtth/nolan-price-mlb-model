# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 10: BOOTS WERE MADE FOR WALKING (Intentional Walks)
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### IBB With Equal Batters — Almost Never Worth It
- Walking a batter to set up a force/DP: at BEST break-even, usually counterproductive
- Reason: walking a batter to create a force on the lead runner means a SUBSEQUENT walk also advances the lead runner — the risk of the unintentional walk negates the benefit of the force
- Only viable equal-batter IBB: tied game, bottom of 9th, 1 out, man on 2nd &/or 3rd, first open — but even this gains only 0.3-0.8% win probability
- Early in the game: IBB to set up force INCREASES odds of big inning more than it increases odds of scoreless inning — never do it

### Walking Good Hitters — Mostly Bad
- Even a .400 wOBA hitter followed by average hitters: IBB INCREASES run expectancy in almost every situation
- Only recommended IBB situation for run expectancy: 2 outs, men on 2nd & 3rd, unprotected elite (.465+) hitter
- **Managers frequently walk hitters with 0-1 outs, runner on 2nd or 3rd only — these are almost always mistakes**

### Bottom of the 9th Changes the Math
- When you know exactly how many runs you can allow, IBB becomes more viable
- Tied, bottom 9th: walk any unprotected star hitter (.400+) when doing so doesn't advance lead runner
- 1-run lead: walk unprotected star any time there are runners on 2nd & 3rd
- 2-run lead: only walk with men on 2nd & 3rd, 2 outs, elite hitter

### Teammate wOBA — The Right Framework
- With 0 outs: consider next 3-4 batters equally (.30/.29/.29/.12 weights)
- With 1 out: consider next 2-3 batters (.44/.44/.12)
- With 2 outs: on-deck hitter dominates (.85/.15)
- **Only with 2 outs is the IBB decision primarily about batter vs on-deck hitter**
- With 0-1 outs, the IBB decision is about the CLUSTER of upcoming batters

### Protection Is Overrated
- Protected vs unprotected good hitters: 13.8% vs 15.2% walk rate — real difference
- BUT: when the ball is put in play, NO significant difference in contact wOBA (.391 vs .395)
- **Pitching around a hitter changes walk/K rates but does NOT change how well he hits when he makes contact**
- If you'd rather have a walk than his normal contact result → walk him. If not → pitch to him normally. There is no useful middle ground.

### Pitch Count Effect on IBB Decisions
- Non-walk wOBA multipliers by count: 3-0: 1.14, 2-0: 1.12, 3-1: 1.10, 1-0: 1.06
- Much smaller than total wOBA changes (which are inflated by walk probability)
- A .340 hitter at 3-0 ≈ a .388 hitter at 0-0 for IBB purposes

### Walking #8 to Get to Pitcher (NL)
- Only correct with 2 outs, men on 2nd & 3rd
- Other situations: benefit of facing pitcher in current inning is negated by losing the "pitcher leads off next inning" advantage
- Managers walk #8 hitter ~50% with 2 outs, men on 2nd & 3rd → about right
- But managers also walk #8 with runner on 2nd or 3rd only → always wrong

### DP-Prone On-Deck Hitters Change Everything
- If on-deck hitter has 2x league-average GDP rate: IBB thresholds drop dramatically
- 1 out, man on 3rd, GDP-prone hitter on deck: wOBA ratio threshold drops to ~1.0 (basically always walk)
- This is an underexploited factor

## The Book Says (key quotes):
> "The negative from putting an extra runner on base usually outweighs the positive from facing a weaker batter."

> "Walking a batter to set up a force on the lead runner is dangerous."

> "If the ball is hit into play, the pitcher's approach (pitching to vs around) has no significant effect on the hitter's stats."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | IBB analysis is now formalized: use batter wOBA / teammate wOBA ratio with the minimum threshold table by game state. Most IBBs are wrong — managers over-walk, especially with 0-1 outs. "Pitching around" a hitter is ineffective — it only changes walk/K rates, not contact quality. For betting: teams that issue excessive IBBs (especially with 0 outs or advancing lead runner) are leaking runs. The teammate wOBA framework (weighting next 2-4 hitters by outs) is the correct way to evaluate IBB decisions. Protection effect on contact quality is zero — another narrative destroyed. |
| NEW RULES | R69-R72 |

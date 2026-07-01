# Book 2: Baseball Between the Numbers
## Chapter 1-3: Was Billy Martin Crazy?
### Author: James Click

## Key Findings

### Lineup Order: Maximum Impact = ~26 Runs (2.5 Wins)
- BLOOP simulation: difference between MOST and LEAST optimal lineup = 26 runs/season
- But few managers reach these extremes — conventional lineups are already fairly close to optimal
- **Changing from conventional to truly optimal = ~10 runs (1 win) per season**
- Swapping two hitters typically gains/loses only a handful of runs over a full season
- Billy Martin pulling lineup from a hat barely cost anything — who plays matters far more than where they bat

### OBP Is King for Lineup Construction
- Descending OBP is the single most optimal lineup order
- **OBP is ~2x as important as SLG for lineup ordering**
- Best hitters (high OBP + SLG) should bat as high as possible — more PA = more value
- Bonds batting 4th instead of leadoff cost Giants ~10 runs/season (~54 fewer PA)
- Players with low OBP AND low SLG (Womack, Reyes-type) should NOT bat near top

### Best Hitters Should Bat Sequentially
- Lineups with top 3 hitters bunched together scored 8 more runs than lineups with 1-2 average hitters separating them
- Reinforces Book 1's finding that best 3 hitters should bat #1/#2/#4 (or sequential)

### Lineup Protection — DOES NOT EXIST (Performance-Based)
- Raw numbers show batters hit better with good hitters behind them
- **BUT: once you control for batter quality (since good hitters bat near other good hitters), the effect DISAPPEARS**
- Relative AVG, OBP, SLG changes by following batter quality: all within ±.010 — essentially zero
- **There is no evidence that a batter sees better pitches or performs better because of who bats behind him**

### Protection and IBB Decisions (Run Expectancy)
- Walking a batter ALWAYS increases run expectancy (reinforces R69 from Book 1)
- Only 12 of 24 base/out states have ANY threshold where IBB benefits the pitching team among actual MLB regulars
- Most common viable IBB situation: runner on 3rd, 2 outs — requires batter to be only .028/.051/.085 better than next hitter
- **Even Chad Moeller (.208/.261/.303) could "protect" Bonds with bases empty**
- In the vast majority of situations, intentionally walking ANY batter in a correctly ordered lineup is a mistake

### Bonds Case Study (2001-2004)
- Bonds didn't face disproportionately "walk-friendly" situations — his base/out distribution was league average
- Teams walked him because the math favored it given who followed him
- Kent behind Bonds (2001): only 34 IBB. Alfonzo/Feliz behind Bonds (2004): 120 IBB
- The following batter doesn't need to be as good — just good enough that extra baserunner > facing inferior hitter

## The Book Says (key passage):
> "Most of the hand-wringing and scrutiny of batting orders is for naught. Batting order simply does not make that much difference."

> "Protection is overrated. There's no evidence that having a superior batter behind another batter provides the initial batter with better pitches to hit."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Lineup protection is confirmed dead as a model input — no performance effect from who bats behind whom (reinforces R71's finding that "pitching around" doesn't change contact quality). OBP confirmed as ~2x more important than SLG for lineup optimization (reinforces R42). Maximum lineup optimization value: ~10 runs/1 win per season from conventional → optimal. This means lineup construction is a minor factor in game-level modeling — pitcher matchups, platoon effects, and bullpen deployment all matter more. IBB in a correctly ordered lineup is almost always wrong (reinforces R69). |
| NEW RULES | R84 |

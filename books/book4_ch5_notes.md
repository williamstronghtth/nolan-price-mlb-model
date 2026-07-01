# Book 4: Trading Bases
## Chapter 5: "By October, I'm a Dinosaur—I Need to Know Today!"
### Author: Joe Peta

## Key Findings — Converting Season Projections to Daily Game Picks

### The Log5 Method for Head-to-Head Win Probability
- If Team A wins at rate PA and Team B at rate PB:
  - P(A wins) = (PA × (1-PB)) / ((PA × (1-PB)) + (PB × (1-PA)))
- .600 team vs .400 team: **69.2%** win probability for the .600 team
- .600 team vs .500 team: **60.0%** 
- .600 team vs .600 team: **50.0%**
- .500 team vs .400 team: **61.8%**
- Verified against 2006-2010 actual results: predictions were within 1.5-3.5% of actual outcomes across 360 games
- **Over 162 games, 1.5% slippage = only 2-3 wins → very acceptable accuracy**

### Three Daily Adjustments to Season Projections

**1. Lineup Changes**
- Compare today's actual lineup to the projected "full-strength" lineup
- Calculate WAR difference for each substitution
- Convert WAR difference to seasonal runs impact
- Milwaukee Opening Day: Hart → Kotsay, Lucroy → Nieves = -62 runs seasonally = -6 wins
- **Every lineup change must be quantified and adjusted before calculating the day's win probability**

**2. Starting Pitcher Adjustment**
- Each day's starter ≠ the rotation average
- Method: if a pitcher with 4.48 WAR over 32 projected starts pitched ALL 160 games, he'd provide 22.4 WAR
- Compare to rotation total (15.7 WAR) → difference = +6.7 WAR = 67 fewer runs allowed
- Apply this logic to BOTH teams' starters each day
- **This is the single largest daily adjustment — starting pitchers are the biggest single-game variable**

**3. Home Field Advantage: A Flat 8%**
- Home teams have won 54% of games for 100 years — remarkably stable
- Only one decade deviated by more than ±0.5% (1930s at 55.3%)
- **No individual team has a persistent home field advantage beyond 8%** (except pre-humidor Rockies)
- Home field advantage is mean-reverting year-to-year (Swartz study at Baseball Prospectus)
- Using a flat .540 home win% is MORE accurate than using a team's prior-year home record
- **Model uses flat 8% for all non-interleague games**

### The Daily Workflow (Complete Example: Brewers at Reds, Opening Day)
1. Start with season win% for both teams (.531 MIL, .523 CIN)
2. Log5 → neutral-field win expectancy (MIL 50.8%)
3. Adjust for lineup changes (MIL loses Hart/Lucroy → drops to ~80-win pace)
4. Adjust for starting pitchers (Gallardo for MIL, Volquez for CIN)
5. Apply 8% home field advantage for CIN
6. **Final: CIN 57.6% win probability**
7. Compare to oddsmakers' line (MIL -105 / CIN -105 = implied 50/50)
8. **Edge: model says CIN 57.6%, market says 50% → bet CIN**

### The Power of Daily Adjustments
- Season projections had Milwaukee as the slightly better team
- But TODAY's game, with lineup changes + pitchers + home field = Cincinnati is a 57.6% favorite
- **Without daily adjustments, you'd miss this edge entirely**
- This is why "By October, I'm a dinosaur" — the season projection alone leaves money on the table every single day

### Key Validation: Theory vs Reality
| Matchup Type | Predicted Win% | Actual Win% | Games | Difference |
|---|---|---|---|---|
| .600 vs .400 | 71.3% | 69.9% | 136 | -1.4% |
| .600 vs .500 | 60.4% | 63.8% | 69 | +3.4% |
| .500 vs .400 | 61.8% | 63.2% | 155 | +1.4% |

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Use Log5 to convert season win percentages to single-game win probabilities: P(A) = (PA×(1-PB)) / ((PA×(1-PB)) + (PB×(1-PA))). Verified against 360 real games — accurate within 1.5-3.5%. (2) Three mandatory daily adjustments before every bet: lineup changes (WAR-based), starting pitcher (WAR-based), and home field (+8% flat). The starting pitcher adjustment is the largest single-game variable. Skip any of these and you're leaving edge on the table. (3) Home field advantage is a flat 8% for all teams — no team-specific adjustments needed. Using a flat .540 is more accurate than prior-year home records. This has been stable for 100 years across every era of baseball. |
| NEW RULES | R149, R150, R151 |

# Book 3: Analyzing Baseball Data with R
## Chapter 7: Balls and Strikes Effects
### Authors: Max Marchi and Jim Albert

## Key Findings — Count Effects, Pitch Selection, and Umpire Bias

### Run Value by Count — Quantified
| Count | Run Value | Category |
|---|---|---|
| 3-0 | +0.18 | Hitter's count |
| 3-1 | +0.12 | Hitter's count |
| 2-0 | +0.10 | Hitter's count |
| 2-1 | +0.03 | Modest hitter's |
| 1-0 | +0.04 | Modest hitter's |
| 3-2 | +0.05 | Modest hitter's |
| 0-0 | 0.00 | Neutral |
| 1-1 | -0.01 | Neutral |
| 0-1 | -0.04 | Pitcher's count |
| 2-2 | -0.03 | Pitcher's count |
| 1-2 | -0.07 | Pitcher's count |
| 0-2 | -0.09 | Pitcher's count |

- **First pitch strike vs first pitch ball = 0.075 run difference** — this alone is enormous over a season
- Getting ahead on the first pitch is one of the single most important events in a plate appearance

### Path Dependence — How You Got to a Count Matters (Sometimes)
- Counterintuitive finding: 2-2 count after starting 0-2 → BETTER for batter than 2-2 after starting 2-0
- Why: **selection bias** — PAs that survive a 0-2 count to reach 2-2 are disproportionately hard-to-strike-out batters facing pitchers who can't finish
- 80% of PAs starting 0-2 that DON'T reach 2-2 end with the batter making an out
- For 1-1 counts: path DOES matter as expected — 1-1 after 1-0 start slightly favors batter vs 1-1 after 0-1

### Batter Swing Zone Expands/Contracts by Count
- Cabrera at 0-0: swings at pitches in a specific zone centered on the strike zone
- Cabrera at 0-2: **swing zone expands dramatically** — his 40% swing contour at 0-2 ≈ his 20% contour at 0-0
- Cabrera at 2-0: does NOT shrink zone as much as expected — looks for pitches up-and-in specifically
- **Batters become less selective when behind in the count** — they swing at pitches they'd normally take

### Pitcher Pitch Selection Changes Dramatically by Count
- Verlander vs RHB pitch selection:
  - **0-0:** 53% four-seam fastball
  - **2-0:** 70% fastball (must throw strikes)
  - **3-0:** 81% fastball
  - **3-1:** 78% fastball
  - **0-2:** only 27% fastball → 28% curve, 22% slider, 16% changeup (can afford to waste pitches)
  - **1-2:** only 28% fastball → 33% curve
- **Pattern: behind in count → fastball heavy. Ahead → breaking balls and off-speed dominant**
- Pitch selection also varies by batter handedness: changeup 23% vs LHB, only 8% vs RHB; slider 17% vs RHB, only 2% vs LHB

### Umpires Adjust Strike Zone by Count (Walsh Finding)
- Umpires "favor the player who is behind in the count"
- On 3-0 counts: strike zone EXPANDS (umpire more likely to call borderline pitches as strikes → helps pitcher)
- On 0-2 counts: strike zone SHRINKS (umpire less likely to call borderline strikes → helps batter)
- This is measurable and quantifiable via PITCHf/x contour analysis
- **The "compassionate umpire" effect is real and systematic**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three critical rules: (1) First-pitch strike vs ball = 0.075 run difference — pitchers who consistently get ahead have a massive, quantifiable advantage. Track first-pitch strike% as a pitcher evaluation metric. (2) Pitch selection becomes highly predictable by count — at 3-0/3-1, expect 78-81% fastball. At 0-2/1-2, expect only 27-28% fastball. This connects to game theory (R77-R80) and is exploitable for matchup analysis. (3) Umpires systematically adjust their strike zone by count — expanding it in hitter's counts (helping pitchers) and shrinking it in pitcher's counts (helping batters). This "compassionate umpire" effect is a real, measurable phenomenon that partially explains why extreme counts don't have as extreme run values as pure probability would predict. |
| NEW RULES | R118, R119, R120 |

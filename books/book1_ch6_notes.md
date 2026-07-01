# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 6: LEFT, RIGHT, LEFT, RIGHT (Platoon Effects)
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### Average Platoon Effect: 44 Points of wOBA
- The full platoon swing is .044 wOBA — having the advantage vs not
- This is HUGE — enough to turn a bad pitcher into a good one, or a mediocre hitter into a solid one

### Platoon Splits: Variation by Player Type

**Hitters — small variation, hard to measure:**
- RHB platoon split variation: .014 wOBA (SD). Regression: pad with **2,200 PA vs LHP** → need ~5+ years to measure reliably. For practical purposes, assume average splits for RHB.
- LHB platoon split variation: .018 wOBA. Regression: pad with **1,000 PA vs LHP** → only veteran starters have reliable splits.
- Overall batting skill variation (.040) is 3-4x larger than platoon split variation → **good hitter > good platoon split, always**
- Bonds example: his "extreme" splits year-to-year were noise — career split was average for a lefty

**Pitchers — large variation, measurable:**
- RHP platoon regression: **700 PA vs LHB** to be halfway reliable
- LHP platoon regression: **450 PA vs LHB** — achievable in ~2 seasons
- Pitcher platoon variation is COMPARABLE to overall skill variation → platoon split is as important as raw talent for pitcher evaluation
- Cause: pitch type matters. **Sliders/slurves = large splits. Fastball/changeup/overhand curve/knuckleball = small splits.**
- **A bad LHP is as good against LHB as a good RHP** due to platoon effect

**Switch Hitters:**
- Average split ≈ zero, but wide individual variation
- Regression: 600 PA vs LHP to be reliable
- Vast majority benefit from switch hitting
- Some (like Valentin) would be better hitting from one side

### Actionable Findings

**Platooning = underused edge (+1 win/season per platoon):**
- Guarantees platoon advantage for all PA vs starters (~486 PA/season)
- Two equal hitters platooning > one playing every day by ~10 runs/season
- Even more if players have large platoon splits

**Pinch Hitting for Platoon Advantage = Barely Worth It:**
- Platoon gain (.044) minus PH penalty (.034) = net .010 wOBA
- Only justified when replacing a MUCH worse hitter (e.g., pitcher)

**LOOGY Usage:**
- Ideal LOOGY: above average vs LHB (wOBA <.300), average vs RHB
- A lefty specialist who can't face RHB should ONLY face LHB
- Right-handed relief specialists (good vs RHB, bad vs LHB) are also valuable and underused
- Consecutive same-handed hitters in a lineup = vulnerability (don't do it)

**Closers:**
- 6 of 22 regular closers in 2002 were ineffective vs LHB (wOBA .337-.350)
- These closers should have LOOGYs deployed ahead of them vs dangerous LHB
- Best closers have small platoon splits (Rivera, Wagner, Gagne)
- Teams paying for "closer" label on a guy who can't face lefties = mispriced

**Starting Pitchers:**
- Prefer starters with small platoon splits — large-split starters get exploited by platooning managers
- Small-split pitchers: velocity changers, overhand curve, sinker, knuckleball
- Large-split pitchers: slider/slurve reliant, low arm angle

## The Book Says (key quotes):
> "Player-to-player variations in platoon splits are more important for pitchers than for hitters."

> "A right-handed hitter needs around 2,000 PA vs LHP before his measured platoon split can be considered reliable."

> "Platooning is an effective way of increasing offensive output — about one extra win per season."

> "Pitchers' platoon splits can be reliably measured much more easily than those of hitters."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Platoon analysis is now formally split between hitters (assume average splits unless 1000+ PA data) and pitchers (measure after 450-700 PA — pitch type is a strong predictor). The .044 wOBA platoon swing is a mandatory input for every game evaluation — must know lineup L/R composition vs starter handedness AND pitcher pitch-type profile for platoon-split estimation. Teams that platoon effectively gain ~1 win/season per platoon position. Closers with large platoon splits facing dangerous opposite-hand hitters = exploitable. Starter pitch-type (slider-heavy vs changeup/sinker) predicts platoon vulnerability. |
| NEW RULES | R48-R53 |

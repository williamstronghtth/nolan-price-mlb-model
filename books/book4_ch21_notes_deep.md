# Book 4: Trading Bases
## Chapter 21: The Weighting Is the Hardest Part (DEEP READ)
### Author: Joe Peta

## The Crystal Ball Question — What One Stat Would You Want?

**If you could know ONE statistic for one player per team before the season, what would it be?**

- NOT home runs (fantasy useful, betting useless — even Bautista's 54 HR wouldn't clearly predict Toronto's win total)
- NOT the ace's ERA (too predictable — "Cliff Lee will have a 2.40 ERA" is merely confirming what everyone already knows)
- **The season-ending ERA of a mid-rotation starter who will make 30+ starts**
- WHY: the biggest edge comes from SURPRISES, not confirmations. Arroyo's 5.07 ERA (vs prior 3.84/3.88) was a gold mine. Cliff Lee's 2.40 was already priced in.
- **"The money is still green when Bruce Chen faces Tyler Chatwood"** — low-profile matchups between mid-rotation arms are where the model's edge is largest because oddsmakers are less precise on these pitchers

## The DIPS Evolution: McCracken → FIP → xFIP → SIERA

### Level 1: McCracken's Revolution (2001)
- Pitchers control ONLY: K rate, BB rate, HR rate
- Everything else (BABIP) is out of their control
- "The ability to induce weak contact is a myth"
- Bill James: "I feel stupid for not having realized this thirty years ago"

**The Phillies Proof (same park, same opponents, same fielders):**

| Starter | BABIP |
|---|---|
| Cole Hamels | .259 |
| Kyle Kendrick | .265 |
| Cliff Lee | .293 |
| Roy Halladay | .305 |
| Roy Oswalt | .321 |

Kyle Kendrick had a LOWER BABIP than Roy Halladay and Cliff Lee. "Can anyone truly believe Roy Halladay is below league average in any skill-based pitching metric?" BABIP is random.

### Level 2: FIP (Tango)
- FIP = (13×HR + 3×BB - 2×K) / IP + constant
- Uses actual K/BB/HR rates → shows what happened, skill-based
- **Limitation: HR rate is NOT stable year-to-year** — so FIP from last year doesn't perfectly predict next year

### Level 3: xFIP (Studeman)  
- Replaces actual HR rate with league-average HR rate
- Because HR rate fluctuates randomly year-to-year
- **Better predictor of future ERA than FIP or actual ERA**
- Limitation: doesn't account for ground-ball rate interactions

### Level 4: SIERA (Swartz & Seidman) — THE GOLD STANDARD
- Adds ground-ball rate as a 4th pitcher-controlled skill
- Discovers INTERACTIONS between the controlled skills:
  - **BB rate hurts GB pitchers LESS** (more DP opportunity to erase the walk)
  - **High FB rate hurts high-K pitchers LESS** (fewer runners on base when HRs are hit)
- Multiple linear regression with interaction terms
- **SIERA predicts future ERA better than ERA, FIP, or xFIP** (confirmed by Peta's own RMSE calculations AND subsequent FanGraphs research)

## The Arroyo Case Study — SIERA in Action (Both Directions)

### Phase 1: Early Season (April-May) — Bet AGAINST Arroyo
| Metric | Value |
|---|---|
| 2009-10 ERA | 3.84 / 3.88 (looks great) |
| 2010 SIERA | **4.56** (predicts decline) |
| Oddsmakers' pricing | Priced Arroyo as a 3.88 ERA pitcher |
| Model's pricing | Priced Arroyo as a 4.56 ERA pitcher |
| Edge | Bet against Arroyo when Reds are -140 favorites |
| Result | Underdogs went 5-2 in those 7 games. +$450 on $100/bet |

### Phase 2: Mid-Season (June-July) — Oddsmakers Adjust
- Arroyo's ERA balloons to 5.58 in-season
- Oddsmakers finally drop the Reds' line in his starts
- Model's edge disappears — SIERA still says mid-4s, market now agrees
- **No bets either direction** — correct action is to PASS when edge disappears

### Phase 3: Late Season (August-September) — Bet FOR Arroyo
- Oddsmakers OVERCOMPENSATED — now pricing Arroyo as a 5.58 ERA pitcher
- SIERA hadn't changed: still mid-4s (his skills never changed, just luck)
- Model now bet ON Arroyo/Reds: 5 bets, won 4
- **The same tool (SIERA) produced profits in BOTH directions on the SAME pitcher**

### The Lesson: SIERA Doesn't Change Its Mind — It Measures Skills, Not Results
- Arroyo's ERA: 3.88 → 5.58 → 5.07 (wild swings)
- Arroyo's SIERA: ~4.50 → ~4.50 → ~4.50 (stable — his skills never changed)
- The ERA swings were BABIP luck — nothing more
- SIERA saw through the noise the entire year. Oddsmakers didn't.

## The Phasing Schedule: Pre-Season → In-Season SIERA

| Month | Pre-Season Weight | In-Season SIERA Weight |
|---|---|---|
| April | 100% | 0% |
| May | ~80% | ~20% |
| June | ~60% | ~40% |
| July | ~40% | ~60% |
| August | ~20% | ~80% |
| September | 0% | 100% |

- "By the end of August, I relied solely on in-season SIERA"
- "Given that the model had its strongest performance in September, weighting SIERA more heavily earlier is something I'm going to consider"
- **Our model should consider a faster phase-in: 100% SIERA by July instead of August**

## SIERA vs SIRA (Total Runs vs Earned Runs)
- SIERA predicts earned run average; bettors care about TOTAL runs allowed
- Swartz calculated SIRA but "the ranking of pitchers barely changes"
- Peta's workaround: **assume total RA exceeds ERA by league average (~9%)**
- Simple and effective: SIERA × 1.09 ≈ expected total runs allowed rate

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Four rules from this chapter: (1) SIERA is the primary pitcher evaluation tool — superior to ERA, FIP, xFIP. It measures skills (K, BB, HR, GB%) plus their INTERACTIONS. Phase from 100% pre-season projections to 100% in-season SIERA by August (consider July). (2) The biggest betting edge comes from MID-ROTATION starters whose SIERA diverges from their ERA, not from aces (already accurately priced). Target the Arroyos, not the Verlanders. (3) SIERA enables TWO-DIRECTIONAL exploitation: bet AGAINST a pitcher when his ERA is lower than SIERA (overvalued by market), bet FOR him when his ERA is higher than SIERA (undervalued by market). Same tool, both directions, same pitcher. (4) Convert SIERA to total runs allowed by multiplying by 1.09 (league-average unearned run factor). |
| NEW RULES | R175, R176, R177, R178 |

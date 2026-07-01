# Book 2: Baseball Between the Numbers
## Chapter 3-1: When Does a Pitcher Earn an Earned Run?
### Author: Dayn Perry

## Key Findings

### ERA Is a Relic — Confirmed with Specific Examples
- Charlie Hough 1987: 3.79 ERA (above average!) but 5.02 RA (below average) — 39 unearned runs hidden by knuckleballer's passed balls being charged to catchers
- Tom Glavine ATL→NYM: nearly identical peripherals (K rate, BB rate, HR rate), but ERA jumped from ~3.50 to 4.52. Cause: Andruw Jones replaced by Jeff Duncan/Tsuyoshi Shinjo in CF. Range, not errors, was the difference — ERA couldn't detect it.
- **ERA protects pitchers from errors but not from poor defensive range — the much larger factor in modern baseball**

### DIPS Year-to-Year Stability — The Proof
- Top 10 rankings year-over-year carryover:
  - Wins: **1 of 10** carried over (10%)
  - ERA: **3 of 10** (30%)
  - RA: **3 of 10** (30%)
  - DIPS ERA: **5 of 10** (50%)
- **DIPS ERA is 5x more predictive than wins and nearly 2x more predictive than ERA**

### What Determines the Fate of a Ball in Play (Allen/Hsu/Tango Tiger Research)
| Factor | Percentage |
|---|---|
| **Luck** | **44%** |
| Pitcher | 28% |
| Defense | 17% |
| Park | 11% |

- **Luck is the #1 factor** — bigger than pitcher skill, defense, and park combined (72% vs 28%)
- Wait, no: luck (44%) vs pitcher+defense+park (56%) — pitcher is the minority shareholder in his own BABIP
- McCracken's original claim ("pitchers have no effect") was too strong, but the core insight holds: pitcher influence on balls in play is far less than assumed

### McCracken Refinements (Woolner, Davenport, Tippett)
- Knuckleballers, control artists, soft-tossing lefties DO show consistent BABIP influence
- Infield popup rate is a repeatable pitcher skill
- GB/FB tendency is pitcher-controlled and significantly affects hit rates
- Minor league pitchers are manifestly worse at BABIP than MLB pitchers → pitcher skill exists, just small

### Earned vs Unearned Run Distinction Is Broken
- Errors have declined so much that fielding differences are about range, not bobbles
- Error scoring is subjective — different scorers make different calls
- Weak pop-ups between confused fielders = charged to the pitcher (not an error)
- Knuckleballers benefit enormously from passed balls being charged to catchers
- **Run Average (RA) > ERA in all cases. DIPS ERA > both.**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | BABIP fate breakdown is now quantified: 44% luck, 28% pitcher, 17% defense, 11% park. This reinforces R86 with precise numbers and adds defense/park as additional BABIP factors. The DIPS ERA carryover data (50% top-10 retention vs 10% for wins) provides the strongest evidence yet that DIPS-based evaluation is superior for pitcher projection. For our model: when evaluating a pitcher's true quality for upcoming games, use DIPS ERA (or component rates K/BB/HR/GB%) as the primary input. ERA and W-L are noise. When a pitcher changes teams (new defense, new park), expect his ERA to shift but his DIPS to remain stable — this is a mispricing opportunity. |
| NEW RULES | R91 |

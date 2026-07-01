# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 5: BATTING (DIS)ORDER
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### The Optimal Batting Order
- Batting order is a **continuous loop** — you can't hide anyone, only defer them
- Each spot has ~2.5% more PA than the next (leadoff gets ~10% more than #9)
- Clumping best hitters together gains only ~5% more baserunners for your best bats
- **Optimal structure:**
  - **#1, #2, #4:** Three best hitters on the team
  - **#3, #5:** Fourth and fifth best hitters
  - **#6 through #9:** Descending order of quality
  - #1 and #2 slots: players with more walks
  - #4 slot: player with more extra-base power
- **The #3 hitter should NOT be your best hitter** — #2 and #4 slots are more valuable. The #3 slot gets too many 2-out PA, reducing leverage.
- Difference between optimal and suboptimal lineups: **10-15 runs per season (~1.5 wins)**

### Key Run Value Insights by Batting Slot
- Walk value is highest for leadoff hitter (most bases-empty, no-out PA)
- HR value is highest for cleanup hitter (most men-on-base PA)
- #5 batter actually has higher run values per event than #4 — but #4 gets 2.5% more PA
- #2 vs #4: virtually equal value — put more walks at #2, more XBH at #4

### Strikeouts — Not a Lineup Construction Factor
- Difference between K and non-K outs by batting slot: .002 to .005 runs
- 40 extra strikeouts for a cleanup hitter: costs only 0.2 extra runs per season
- **Strikeouts only matter for pinch hitters and relievers** (situational leverage), not for lineup construction

### Basestealing Break-Even Rates
- Runner on 1B (any outs): **73-74% success rate required**
- Runner on 2B, 0 outs: 74.5%
- Runner on 2B, 1 out: 70.8%
- **Runner on 2B, 2 outs: 83.2%** — "never make the third out at third" is REAL
- Runner on 1B & 2B, 1 out: only 63.4% needed — best time to steal
- **After a successful steal, extra-base hit values DROP by .12-.23 runs** — steals are best in front of singles hitters, not power hitters

### Baserunning
- Great baserunner takes extra base ~15 percentage points more often
- Extra base worth ~.25 runs on average
- Optimal: put fast runners in front of singles/doubles hitters
- Total impact of optimal baserunner placement: ~1.2 runs per season

### Double Play Avoidance
- Extreme DP hitter (20% rate) vs average (10%): ~0.85 runs difference between #3 and #5 slot
- NL leadoff spot: fewest DP situations — put your DP-prone but otherwise excellent hitter here
- DP-prone hitter at NL leadoff vs #2: saves ~2 runs per season

### Pitcher Batting (NL)
- **Second leadoff hitter theory is real**: batting pitcher #8 instead of #9 gains ~2 runs/season
- Not having the pitcher bat at all: saves **0.42 runs per game = 68 runs per season**
- For context: that's equivalent to adding Randy Johnson to your rotation
- Worst spots for pitcher: #2 and #4 (the most valuable lineup positions)

## The Book Says (key quotes):
> "Your three best hitters should bat somewhere in the #1, #2, and #4 slots."

> "Don't consider the strikeout when constructing your starting lineup."

> "If you need to leverage a basestealer, put him in front of a batter who hits lots of singles."

> "The second leadoff hitter theory exists."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Lineup construction now has formal rules for evaluation: 3 best hitters at #1/#2/#4, NOT #3. When analyzing team run expectancy, check if lineup is optimally constructed — suboptimal lineups leak 10-15 runs/season. Stolen base break-even rates added as hard thresholds for game modeling (73-74% from 1B, 83% from 2B with 2 outs). Strikeouts removed as a lineup construction variable. NL pitcher-batting-8th theory incorporated. DP-prone hitters at leadoff in NL = hidden value. |
| NEW RULES | R42-R47 |

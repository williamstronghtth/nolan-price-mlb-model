# Book 5: Sharp Sports Betting
## Chapter 2: Money Management
### Author: Stanford Wong

## Key Findings — The Mathematical Framework for Bet Sizing

### The Foundation: No Edge = Optimal Bet Size Is Zero
- "If you have no edge then your optimal bet size is zero"
- "Money management is not a substitute for picking winners"
- "If you lose your bankroll betting sports, it will be because you do not pick more than 52.4% winners"
- **Money management CANNOT save a bad model. It can only optimize a good one.**

### MinWin vs Bet Size — Hold Win Constant, Not Bet Amount
- **"It's not your bet size that should be held constant; it's the dollar amount of your win"**
- If MinWin = $100:
  - At -110: bet $110 to win $100
  - At -160: bet $160 to win $100
  - At +125: bet $80 to win $100
  - At 20:1: bet $5 to win $100
- This is fundamentally different from flat-dollar betting
- **For favorites: you risk MORE to win the same amount. For underdogs: you risk LESS to win the same amount.**
- This naturally controls risk: big favorites require big bets for the same win, which limits how many you can have on simultaneously

### How Edge Affects Bet Size — The Multiplier Formula
- **Optimal bet = (your edge / MinEdge) × MinWin ÷ odds ratio**
- Example: MinEdge 5%, found a 10% edge pick → bet 2× MinWin
- Example: MinEdge 5%, found a 20% edge pick at 5:1 odds → bet (20/5) × (1/5) × MinWin = 0.8 × MinWin = $80 to win $400
- Example: Minnesota at 50:1 with ~100% edge → bet (100/5) × (1/50) × MinWin = 0.4 × MinWin = $40 to win $2,000
- **High odds (longshots) get SMALL bets even with huge edge, because the bet-to-win ratio keeps the risk proportional**

### MinEdge Recommendation: At Least 2.5%, Typically 5%
- "Most sports bettors seem willing to wager with an edge as small as five percent"
- "I suggest having a MinEdge of at least 2.5 percent"
- Higher MinEdge = fewer bets but more confidence per bet
- Lower MinEdge = more bets but more variance
- **Personal choice, but MUST have one. Any bet below your MinEdge = no bet.**

### Bankroll Sizing: MinWin = 1.5-2.5% of Bankroll
- **"For a MinEdge of five percent, I suggest a MinWin no larger than 1.5 to 2.5 percent of your bankroll"**
- At $10,000 bankroll: MinWin = $150-$250
- At $1,000 bankroll (our starting point): MinWin = $15-$25
- This allows many simultaneous bets without going broke on a bad weekend
- "A bad weekend can put a serious dent in your bankroll, but it won't wipe you out"
- **This is the Kelly Criterion (Wong credits John L. Kelly's original paper)**

### Win Rate Benchmarks — Reality Check
| Win Rate (at -110) | Edge | Who Achieves This |
|---|---|---|
| 50.0% | -4.55% | Coin flip (losing to the vig) |
| 52.4% | 0% | **Break-even** |
| 53.5% | 2% | Sharp handicappers, high volume |
| 55.0% | 5% | Achievable in illiquid markets (totals, props, overnight lines) |
| 57.0% | 9% | Best of the pros (historically; harder now) |
| 60.0% | 15% | "Pinch yourself because you are dreaming" |
| 70.0% | — | "Hang onto your wallet because he's lying" |

- **Formula: Edge% = (Win% × 1.91) - 100** (for -110 bets)
- At 53.5% winners: 53.5 × 1.91 = 102.2 → 2.2% edge
- **Our model (Peta's) hit ~52% at -110 equivalent but made 30%+ because of the money line structure (baseball juice is lower)**

### Edge Estimation Caution
- "Whatever number you come up with is only an estimate"
- "Occasionally the linesmaker will know things that you do not know"
- **"Your edge as calculated is more likely to OVERSTATE your actual edge than to understate it"**
- "When deciding how much to bet, act as if your edge is LESS than the amount you have calculated"
- **This is critical: always DISCOUNT your calculated edge before sizing the bet**

### Simultaneous Bets — The Weekend Risk
- Don't put yourself where losing ALL simultaneous bets wipes out the bankroll
- When you find a juicy situation, "you must jump on it quickly before someone else notices it"
- This means you can't always plan all bets in advance — you need a rule of thumb
- **The 1.5-2.5% MinWin rule handles this: even 10 simultaneous losses at 2.5% MinWin = 25% drawdown (painful but survivable)**

### The Emotional Constraint
- "If you lose sleep worrying about a bet on a game yet to be played, you have bet too much no matter what the mathematics say"
- "If losing a bet would change your lifestyle or be a cause for anxiety or depression, you should not bet that much"
- **Math sets the UPPER BOUND. Your emotional tolerance sets the ACTUAL bound. Whichever is lower wins.**

### Flat Bets vs Varying Bets
- Flat bets: easier to track, fine if all picks have similar edge
- Varying bets: mathematically superior when you have varying confidence levels
- **Two reasons to vary: (1) different terms/odds require different bet sizes to achieve MinWin, (2) some bets have more edge than MinEdge**
- "Wanting to get even is not a valid reason for making a bigger bet"

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Four rules: (1) Hold the WIN amount constant, not the bet amount — this automatically adjusts for favorites vs underdogs. At -160, bet $160 to win $100. At +125, bet $80 to win $100. (2) MinWin = 1.5-2.5% of bankroll with 5% MinEdge. At our $1,000 starting bankroll: MinWin = $15-$25. Scale larger-edge bets as (edge/MinEdge) × MinWin ÷ odds ratio. (3) Always DISCOUNT your calculated edge before sizing — the book's edge estimate is more likely to overstate than understate. If the model says 8% edge, size as if it's 5-6%. (4) Break-even at -110 is 52.4%. At 53.5% you have a 2% edge. At 55% you have a 5% edge. Anyone claiming 70% is lying. Calibrate expectations accordingly. |
| NEW RULES | R182, R183, R184, R185 |

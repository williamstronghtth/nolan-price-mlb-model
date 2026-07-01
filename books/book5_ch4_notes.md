# Book 5: Sharp Sports Betting
## Chapter 4: Basic Math of Straight Bets
### Author: Stanford Wong

## Key Findings — The Mathematical Toolkit for Every Bet

### Break-Even Win Rate Formulas
**For negative terms (favorites):**
- Break-even % = |term| / (|term| + 100)
- At -110: 110/210 = 52.38%
- At -130: 130/230 = 56.52%
- At -160: 160/260 = 61.54%
- At -200: 200/300 = 66.67%

**For positive terms (underdogs):**
- Break-even % = 100 / (term + 100)
- At +110: 100/210 = 47.62%
- At +150: 100/250 = 40.00%
- At +200: 100/300 = 33.33%
- At +400: 100/500 = 20.00%

**These are the MOST IMPORTANT formulas in our entire toolkit — they convert any money line to the probability the book is pricing.**

### Expected Value Formula
**EV = (win probability × win amount) - (loss probability × loss amount)**

Or equivalently: **Expected ticket price = (win prob × winning ticket value) + (loss prob × $0)**

Then: **Edge = (expected ticket price / bet amount) - 1**

Example: -130 bet, 60% chance of winning:
- Expected ticket = 0.60 × $230 = $138
- Bet = $130
- Edge = $138/$130 - 1 = 6.15%

### Multiple Outcome EV (Including Pushes)
**EV = (P_win × win$) + (P_push × $0) + (P_loss × -loss$)**

Example: Chicago -3 at -110, 55% cover, 10% push, 35% don't cover:
- EV = (0.55 × $100) + (0.10 × $0) + (0.35 × -$110)
- EV = $55 + $0 - $38.50 = **$16.50 per $110 bet = 15% edge**

### The Vig at Different Price Points
| Terms | Balanced-Action Vig | Break-Even Win% |
|---|---|---|
| -105/-105 | 2.38% | 51.22% |
| -110/-110 | 4.55% | 52.38% |
| -115/-115 | 6.52% | 53.49% |

**At -105, the house edge is nearly HALF of -110.** This is why baseball's dime line (R152) is so valuable — and why -105 specials at certain sportsbooks are worth seeking out (R179).

### The Maddux Problem — Converting Fair Line to Edge
Problem 9 is directly applicable to our model:
- Book offers Braves (Maddux) at -280
- You think the FAIR line is -350
- Fair line -350 → true win probability = 77.8%
- At -280: expected ticket = 0.778 × $380 = $295.64
- Edge = $295.64 / $280 - 1 = **5.7%**

**This is EXACTLY what our model does every day: we calculate a fair line (from our projected win probability), compare to the offered line, and the gap = our edge.**

### Finding the Maximum Line You'd Accept for a Target Edge
Problem 10 is the operational inversion:
- You think the fair line is -350 (77.8% true probability)
- You want at least 10% edge
- 77.8% / 1.10 = 70.7% break-even → corresponds to a line of about -241
- **If the book offers anything better than -241, you have your 10% edge. Worse than -241, pass.**

This is how MinEdge (R183) works in practice: convert your model probability to a fair line, then calculate the worst offered line that still gives you your MinEdge.

### The Sportsbook's Perspective
- At -110 with balanced action: book earns $10 per $220 wagered = 4.5%
- "Booking bets at -110 is no guarantee of winning unless either the line splits the action or the line is good enough"
- **If the book makes a bad line and smart money piles on one side, the book can LOSE** — this is exactly the inefficiency our model exploits

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Convert every money line to implied probability BEFORE comparing to model output. Favorite: break-even% = |line|/(|line|+100). Underdog: 100/(line+100). This is the bridge between "the book says -150" and "the book thinks this team wins 60% of the time." (2) Edge = (model probability × winning ticket value) / bet amount - 1. This is the precise mathematical definition of edge that replaces gut feel. Compute it for EVERY potential bet. (3) For a target MinEdge, calculate the maximum acceptable line: max_line corresponds to break-even% = model_probability / (1 + MinEdge). If the offered line is worse than this, pass. This operationalizes R183's MinEdge concept into a specific line threshold for each game. |
| NEW RULES | R188, R189, R190 |

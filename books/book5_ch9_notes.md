# Book 5: Sharp Sports Betting
## Chapter 9: Poisson Props
### Author: Stanford Wong

## Key Findings — Poisson Distribution for Counting Props

### The Three-Step Process for Evaluating Any Prop
1. **Predict** the expected average number of events (your estimate, using historical data + matchup analysis)
2. **Assign probabilities** using the Poisson distribution (given your predicted mean, what's P(over X)? P(under X)?)
3. **Quantify your edge** by comparing the Poisson-derived probability to the offered terms

### When Poisson Applies (and Doesn't)
**APPLIES to events counted one at a time:**
- Runs scored in baseball ✓
- Strikeouts ✓
- Home runs ✓
- Field goals ✓
- Quarterback sacks ✓
- Free throws missed ✓

**DOES NOT apply to:**
- Yards (gained in chunks, not one at a time) ✗
- Points in basketball (scored 2-3 at a time) ✗
- Total penalty yards ✗
- Anything that occurs in bunches ✗

### The QB Sacks Example — Full Walkthrough
- Prop: Total QB sacks O/U 5, Over EV, Under -120
- Wong's estimate: 4.7 sacks expected
- Poisson lookup: P(≤5) = 67%, P(>5) = 33%, P(exactly 5) = 17%
- Under 5 wins: 50% of the time. Loses: 33%. Pushes: 17%.
- Break-even for under: -150. Offered at -120. **Edge: 8.7%**
- Over 5 wins: 33%. Loses: 50%. Break-even: +150. Offered at EV. **No edge — pass.**

### The "How Many vs How Many" Framework — Directly Applicable to MLB
- Props comparing two counting variables: "Will Baltimore kick more field goals than the Giants?"
- Each variable follows its own Poisson distribution
- **Appendix C provides joint probabilities: P(A > B), P(B > A), P(tie)**
- Baltimore 2.2 FG/game vs Giants 1.2 FG/game → P(BAL more) = 60%, P(NYG more) = 20%, P(tie) = 20%
- With ties going to Giants: BAL wins 60%, loses 40%. Break-even: -150. Offered at EV. **Edge: 20%!**
- Wong found it at +120 at one book → **Edge: 32%** → "I jumped all over that one"

### MLB Applications of Poisson
- **Runs scored per team follow approximately Poisson** — this is the foundation for our totals betting
- If we estimate Team A will score 4.2 runs and Team B will score 3.8 runs:
  - Combined expected total: 8.0
  - Poisson gives us P(over 8.5), P(under 8.5), P(exactly 8)
  - Compare to the posted O/U line → edge calculation
- **Player props (strikeouts by a pitcher, hits by a batter) are directly Poisson**
- Run line props (team to win by 1.5+ runs) can be estimated using the "how many vs how many" framework

### Key Practical Points
- **Your estimate of the mean is EVERYTHING** — "Garbage in, garbage out"
- If your expected mean is wrong, the Poisson probabilities are wrong, and your edge calculation is wrong
- The sportsbook's line on props often has less thought behind it than sides/totals → more edge opportunity (R193)
- **Max bets on props are small** — but edge percentages can be enormous (20-30%+)
- "I have been able to win money using the material in this chapter"

### The Trick Question (Problem 4)
- "Dilfer passing yards +32 vs 76ers + Pacers points -32" → **Poisson does NOT apply**
- Yards come in chunks (not one at a time). Basketball points come 2-3 at a time.
- **Always check the Poisson assumptions before applying it: events must be countable ONE AT A TIME**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Two rules: (1) Use the Poisson distribution to evaluate MLB totals and player props. Given our model's projected runs scored per team, Poisson gives exact probabilities for over/under any total. This is more precise than simply comparing projected total to the posted line — it accounts for the full distribution of outcomes, including pushes. (2) Props comparing two counting variables ("which team scores more runs," "pitcher strikeouts vs opponent hits") use the joint Poisson framework from Appendix C. These props are often mispriced because linesmakers spend less time on them than on sides/totals — exactly where our model's deeper analysis creates the biggest edge (R193 specialization principle). |
| NEW RULES | R199, R200 |

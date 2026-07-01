# Book 5: Sharp Sports Betting
## Chapter 8: Parlays
### Author: Stanford Wong

## Key Findings — Parlays: Mostly Bad, Except Correlated Ones

### The General Rule: Avoid Parlays
- Coin-flip handicapper's vig on parlays:
  - Straight bet -110: 4.5% house edge
  - 2-team parlay 13:5: **10.0% house edge** (more than double)
  - 4-team parlay 12:1: **18.75% house edge** (quadruple)
- "Parlaying four or more teams almost always is a bad bet"
- Parlay cards are "for suckers" (usually "ties lose" + reduced payoffs)

### The Exception: If You Have Edge, Parlays AMPLIFY It
- A 55% handicapper has 5% edge on straight bets at -110
- Same picks parlayed into 2-team at 13:5: **8.9% return** (nearly double the edge!)
- 3-team parlay at 6:1: **16.3% return** (triple the straight-bet edge!)
- **Parlays magnify both your edge AND your risk** — bigger swings, bigger returns
- "One reason for a winning handicapper to consider parlays is to get money down on a high-EV situation" — if max bet on a total is $300, you might parlay it with something else for $500

### Correlated Parlays — The Real Edge
- **Correlation = outcomes of two bets are linked. If one wins, the other is more likely to win.**
- Normal parlays assume independence between bets → sportsbook prices accordingly
- If bets ARE correlated but priced as independent → the parlay is MISPRICED in the bettor's favor
- Sportsbooks know about this and try to block it: "Don't use the word 'correlation' in a sportsbook"

### The St. Louis/Tampa Bay Example (2000 NFC Championship)
- St. Louis: best offense in NFL. Tampa Bay: best defense in conference.
- The KEY VARIABLE: Can Tampa Bay's defense stop St. Louis?
- If YES (TB defense holds): low-scoring game, Tampa covers → **TB + Under parlay**
- If NO (St. Louis offense dominates): high-scoring game, St. Louis covers → **SL + Over parlay**
- **Single random variable (St. Louis's offensive output) determines BOTH the side and the total**
- TB/Over was near-impossible (~5% probability)
- The other three combinations split ~95% probability → each individual parlay had EV well above the 28% break-even
- Wong bet both TB/Under AND SL/Over
- Result: TB 6, SL 11 → TB covered AND under won

### For Our MLB Model: Where Correlation Exists
- **Starter quality affects BOTH the side and the total** — if ace pitches well, team wins AND total goes under
- **Weather affects multiple games in the same city** — rain/cold suppresses scoring in both games of a doubleheader
- **Bullpen exhaustion carries across games in a series** — depleted bullpen today means vulnerable tomorrow
- **These correlations are NOT priced into parlay payoffs because sportsbooks assume independence**

### Practical Parlay Rules
- Only bet 2-3 team parlays at standard odds (13:5 for 2-team, 6:1 or better for 3-team)
- Require EACH leg to have positive EV on its own before combining
- The correlation must be real and directional (not just "I think these two are related")
- **Correlated parlays should be a SMALL part of the portfolio** — they amplify variance dramatically

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | One rule: Correlated parlays (side + total on the same game) can be positive EV when a single variable drives both outcomes. In MLB: elite SP starts correlate team win + under; bad SP starts correlate opponent win + over. Weather correlates unders across multiple games. If both legs have individual positive EV AND they're correlated, the parlay amplifies our edge. Use sparingly (2-3 team max), standard payoff terms only (13:5 or better for 2-team), and never as a core strategy — straight bets remain primary. |
| NEW RULES | R198 |

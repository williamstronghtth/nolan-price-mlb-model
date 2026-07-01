# Book 4: Trading Bases
## Chapter 7: Bettor Up! Opening Day for the Model
### Author: Joe Peta

## Key Findings — Day 1 Operations and Sizing Philosophy

### Opening Day Results: 15 Plays out of 17 Games
- Model found edge on 15 of 17 Opening Day games
- Only 2 games had no edge (implied odds exceeded projected odds for both sides after juice)
- Edge range: 0.13% (Phillies over Astros) to 14.13% (Cardinals over Padres)
- Mix: 7 favorites, 7 underdogs, 1 pick'em
- **The model bet UNDERDOGS it thought would LOSE** — because the payout exceeded the true odds

### The Baltimore Orioles Principle: Bet Losers When the Price Is Right
- Model gave Orioles 45.76% chance of winning (i.e., they'll LOSE more often than win)
- But implied odds from +165 money line = only 37.74%
- Edge: 8.02% — massive
- **"It's very difficult for most people, even professional traders, to invest in an outcome they don't think is going to happen"**
- The die-roll interview question: would you bet on rolling a 6 at 5-to-1 payout (no edge) vs 9-to-1 (6.67% edge)? You MUST bet more on the 9-to-1 even though you still expect to lose
- **This is the options-trader mindset: you don't need to be right more than 50% of the time — you need positive expected value**

### Sizing: Percentage-Based, Not Dollar-Based
- "It would be incorrect to conclude anyone should bet $100 a game"
- Express everything in basis points (100 bps = 1%), not dollars
- The bankroll is a "fund" — bet sizes are percentages of the fund, not fixed dollar amounts
- As the fund grows (or shrinks), bet sizes automatically adjust
- **If starting with $1,000 and up to $1,500 in July, the per-game bet size should be larger in absolute dollars (but same percentage)**

### Bet Size Must Be Proportional to Edge Size
- "Whatever answer I came up with, I should bet more on the game with the 14.13% edge than the game with the 0.13% edge"
- This is the Kelly criterion principle (mentioned but not yet detailed)
- **Two certainties about the right bet size:**
  1. It won't be a fixed dollar amount
  2. Larger edge = larger bet

### The Trading Desk Mindset Applied
- Don't think in absolute dollars ("Amgen is up 20 cents") — think in basis points of the portfolio
- A $10,000 gain is meaningless without context — what's it relative to the total fund?
- **Performance is relative. Profit is the residue of performance.**
- The Phillies bet at 0.13% edge is barely worth making; the Cardinals at 14.13% edge deserves significant allocation
- Risk management comes from finance, not gambling literature — Peta saw Lehman Brothers collapse from ignoring risk management

### Passing on Games with No Edge
- 2 of 17 Opening Day games: model found no edge on either side after accounting for juice
- **Pass. No bet.** Even when the model is running and you're eager to play, if there's no edge, you sit out.
- This is R6 in practice: "No bet without a quantifiable edge from the model"

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Two rules: (1) Bet underdogs you expect to LOSE when the payout exceeds true odds — this is the options-trader mindset. The Orioles at +165 with 45.76% model probability = 8.02% edge, even though you expect them to lose. Restricting bets to teams you expect to win leaves enormous positive-EV underdog opportunities on the table. (2) All bet sizes must be expressed as a percentage of total bankroll, proportional to edge size. Never bet a fixed dollar amount. Larger edge = larger percentage. This ensures the portfolio self-adjusts as the bankroll grows or shrinks, and properly allocates capital to the highest-edge opportunities. |
| NEW RULES | R154, R155 |

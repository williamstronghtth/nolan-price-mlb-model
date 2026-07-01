# Book 4: Trading Bases
## Chapter 16: What Las Vegas Can Learn from the Trading Floor
### Author: Joe Peta

## Key Findings — Market-Making Principles Applied to Sports Betting

### Gambling with Edge vs Gambling as Entertainment
- McDonald's Lehman trader lost $200K at blackjack then won it back by increasing bets → McDonald admired this
- Peta: "I despise that passage." The trader had no edge. He was an action junkie, not a trader.
- **"Unless you are a professional card-counter, nothing about casino table games is anything other than gambling as entertainment"**
- Gambling with edge + risk management = trading (positive EV)
- Gambling without edge = entertainment (negative EV)
- **"For the best traders on Wall Street, it's gambling WITH AN EDGE, which makes it profitable"**

### The NFL Team Shares Pool — Market-Making in Practice
- Peta created NFL team "shares" on Lehman's trading desk in 1997
- Each team had a bid-ask spread (e.g., Bears 7-8)
- Buying 500 shares of Jets at 4.5 = betting $50 on each of 16 Jets games before the season
- Final value = total wins (including playoffs)
- Markets updated weekly all season — teams could be traded, hedged, and switched
- **This structure turned a simple over/under into a continuous, tradeable, hedgeable derivative**
- The pool became so popular it survived Lehman's bankruptcy and continued at Barclays

### Key Market-Making Lessons (Directly Applicable to Our Model)

**1. Volume > any single position**
- "Getting killed in one stock doesn't matter as long as your other stocks are priced correctly and attract volume"
- Applied to betting: losing on one team doesn't matter if the overall book of bets is correctly priced
- Diversification across many games per day IS the edge

**2. Division/Conference correlations create synthetic positions**
- Being short 3 teams in a 4-team division = synthetically long the 4th team (38% of their schedule is against your shorts)
- **In baseball: betting against 4 of 5 teams in a division is essentially being long the 5th team — know your net exposure**

**3. Hedging is possible through derivative thinking**
- If you sell a team at 8 wins and they're an underdog this week, you can hedge by betting the money line on that game
- Imperfect hedges still reduce risk: bet the team + points → if they lose but cover, you win both legs
- **For our model: understanding that a portfolio of daily bets has correlation structure (same division teams, same pitchers across series) is essential for risk management**

**4. The spread guarantees profit if you balance the book**
- Sum of all team offers > total possible games in the league = guaranteed profit for the market maker
- **This is why our model bets BOTH sides (overs and unders, favorites and underdogs) — balanced books reduce risk**

### Matt Johnson's "Vomit Zone" Test
- "It's trying to make a putt from six feet to win the hole. Doesn't matter if you make them on the practice green. No one knows how they'll do until it matters."
- Johnson used the NFL pool to test how young traders handle risk with real money on the line
- **The pool wasn't about football — it was about developing risk management instincts**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Treat the daily slate of baseball bets as a PORTFOLIO with correlation structure, not as independent bets. Teams in the same division play each other — betting against 4 of 5 NL East teams is synthetically long the 5th. Multiple bets on the same day share exposure to weather, umpire crew, and league-wide factors. Understanding these correlations is essential for proper risk management. Additionally: gambling with edge + discipline = trading (our model). Gambling without edge = entertainment. Never confuse the two. A trader who loses $200K at blackjack and celebrates winning it back by increasing bets is an action junkie, not a role model. |
| NEW RULES | R166 |

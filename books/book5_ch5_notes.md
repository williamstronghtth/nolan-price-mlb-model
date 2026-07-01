# Book 5: Sharp Sports Betting
## Chapter 5: Handicapping
### Author: Stanford Wong

## Key Findings — How Edges Are Found and Where They Exist

### The Efficient Market Parallel
- "Finding profitable sports bets is similar to outperforming the stock market"
- "You must either have information not available to the general public, or a superior ability to process public information"
- Stock market has upward drift (buy and hold works). Sports betting has NO drift (random darts = guaranteed loss over time)
- **You MUST have edge. There is no passive strategy that works.**

### The Sportsbook's Actual Goal: NOT Balanced Action
- Robert Walker (MGM Mirage sportsbook director) confirmed: "I do not mind lopsided action as long as my sportsbook makes money overall on those games"
- **"Balanced action is seldom achieved. It's a myth that balancing the action is the purpose of the line"** (except Super Bowl)
- Sportsbooks INTENTIONALLY shade lines toward the popular side to extract extra margin from squares
- They ACCEPT sharp action on the unpopular side as a cost of doing business
- "Maximum profit comes at spreads that take advantage of squares without attracting too many bets from sharps"
- **Implication for our model: the market is NOT efficient. It's INTENTIONALLY biased toward the popular side. This creates persistent value on unpopular teams.**

### The Edge-Availability Spectrum
| Game Type | Edge Available | Bet Size Available | Why |
|---|---|---|---|
| Exotic/prop bets | HUGE edges possible | Very small (max bet ~$500) | Little thought goes into lines; one bet moves the line |
| Regular season, small-market | Good edges | Moderate | Less public money, linesmakers have limited time |
| Regular season, big-market | Small edges | Large | Well-analyzed, efficient |
| Super Bowl | Nearly zero edge | Unlimited | Most analyzed line in sports |

**The tradeoff: easy-edge bets have low limits. Hard-edge bets have high limits.** Our model operates in the middle: regular-season baseball games with moderate edges and moderate limits.

### Three Sources of Edge

**1. Breaking News**
- First-mover advantage on injuries, weather, lineup changes, rule changes
- Food poisoning at Arizona State → first bettors to hear moved the line 6 points
- Tim Couch injury → line moved from +9 to +13
- XFL rule changes → totals hadn't adjusted → easy over/under plays
- **Speed matters. The first to act on news captures the most value.**

**2. Superior Data Processing**
- Same data available to everyone, but better analysis = edge
- "Pick some obscure conference and learn everything about all teams in that conference. Then bet only those games."
- **Specialization beats generalization** — the linesmaker covers hundreds of games; you can deeply study a subset
- Power ratings: one number per team, subtract to predict margin
- Overcompensation is common: teams coming off televised big wins/losses are systematically mispriced
- **"If you like a team for reasons already considered by linesmakers and sharps who bet into the early line, you probably do not have a good bet"**

**3. Motivation**
- "One fertile source of good bets is player motivation"
- Linesmakers project from past performance; motivation changes future performance
- Teams that have clinched → less incentive → bet against
- Must-win situations → extra effort → bet for (but lines partially adjust for this)
- Big favorites in mismatches → often don't play to potential → dogs cover
- Discouraging losses → "Horrible Defeat Syndrome" → funk lasting weeks
- NBA: "intensity overwhelms talent" — particularly in playoffs

### Best Simple Strategy: Home Dogs
- Historical data: dogs outperform favorites (public overvalues favorites)
- Home dogs outperform road dogs
- Since 1985: home dogs covered 52.7% (small sample, but directionally correct)
- **"If a person must make a bet, my advice is to take a dog playing at home"**

### How Lines Move — The Sharp vs Square Dynamic
- **Sharps bet early**, when lines are softest → their bets move the line
- Sportsbooks hold early bettors to lower limits specifically to let sharps "fix" the line cheaply
- Sharps stop betting when the remaining edge doesn't justify the vig + risk
- "If an early line is +8 and they think it should be +4, they'll bet it off +8 but won't make the final bet from +4.5 to +4"
- **By game time, the sharp edge has been removed from the line** — late bettors are betting into an efficient market
- **Implication: bet EARLY when you find edge, not close to game time**

### Think in Probabilities, Not Winners
- "Do not try to pick the winner of the game. Instead, try to think in terms of either team's having a chance"
- "Figure out the probability each team has of winning"
- "You have a good bet only if your estimate of probability is different enough from the betting line"
- **"Remember: the object is to pick probabilities. If you do a good job of picking probabilities, the winners will come."**
- This is R159 (process over outcome) stated as a handicapping principle

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Sportsbooks intentionally shade lines toward the popular side — the market is NOT efficient, it's biased. This creates persistent value on unpopular teams, especially when public money is heavy on favorites. Underdogs are systematically better value than favorites because the line is set to extract maximum margin from squares, not to be accurate. (2) Bet early when you find edge — sharps bet early and move lines. By game time, the sharp edge is priced out. Our daily lineup/SP adjustments should be done as early as possible to capture lines before they move. (3) Specialization beats generalization. Rather than trying to find edge across all 2,430 games, deeply specialize in specific areas where linesmakers have less time/data than we do. Consider: specific pitchers, specific ballparks, specific game situations (day after night, travel patterns). |
| NEW RULES | R191, R192, R193 |

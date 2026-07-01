# Book 4: Trading Bases
## Chapter 19: Focusing on the Wrong Data (DEEP READ)
### Author: Joe Peta

## The Nine Examples — Each Maps to a Specific Model Error

### 1. Yankees Bullpen (Leverage > Save Metric)
- Model had 13% edge on Yankees — second-biggest edge all year
- 8th inning, 2 outs, bases loaded, 4-1 lead: THE most important at-bat of the game
- Girardi brings in Robertson (3rd-best reliever) instead of Rivera (best) because Rivera is "the closer" (9th-inning role)
- Robertson gives up the tying hit. Rivera comes in the 9th (now tied) and retires the side easily.
- **The wrong metric: saves. The right metric: Win Probability Added per appearance (leverage)**
- "A pitcher with an 18.00 ERA would save the game in the 9th inning more than 50% of the time with a 3-run lead" — the 9th was EASY. The 8th was HARD.
- Peta lost money on a 13% edge game because of a manager's wrong-metric decision
- **For our model: when evaluating team bullpen quality, weight by actual leverage deployment, not save totals**

### 2. Poker ("Win the most money, not the most hands")
- Poker parallel is exact: "You're not trying to win the most hands. You're trying to win the most money."
- **Applied to betting: you're not trying to win the most bets. You're trying to maximize return.**
- A 45% win rate on underdogs at +150 payout is more profitable than a 55% win rate on -200 favorites
- R154 (bet underdogs you expect to lose) is the implementation of this principle

### 3. Errors Are Meaningless → Errors Distort ERA
- Jeter can't reach the ball: no error, but the runner reaches base. ERA charged.
- Castro reaches the ball but throws it away: error, runner reaches. ERA NOT charged.
- **Same outcome on the field. Completely different statistical consequences.**
- Errors distort ERA — the one metric both traditionalists and sabermetricians use
- **For our model: use RA (runs allowed, not earned runs) or SIERA (ignores BABIP/errors entirely). NEVER rely on ERA alone.**

### 4. NASDAQ Spreads (Don't refuse lower-margin business when it's still profitable)
- Senior trader wanted to reject "less profitable" customers to protect gross margins
- But in a high-margin environment with zero marginal cost, EVERY additional customer adds to the bottom line
- **Applied to betting: don't skip small-edge bets (10-20 bps) because the margin is thin. Over 2,430 games, those small edges compound into significant returns.** 
- Peta's data showed the 10 bps tier was profitable for the year (+5.58% return on 448-387 record)
- Refusing those bets would have left significant money on the table

### 5. Lumpy 15% > Smooth 12% (But Not for All Investors)
- Returns are path-dependent: HOW you get to the end result matters for retaining investors
- "The value of the hedge fund would be worth more with lower but smoother returns"
- **Applied to our model: if we manage money for others (Chris's friends), we need to manage expectations about lumpiness. Our model will have losing months. The friend who joined in May and saw June/July losses? He needs to know that's normal.**
- Peta's solution: the percentage-based sizing system (R155, R157) naturally smooths returns compared to fixed-dollar betting

### 6. Torrealba Gets a Start (Sentiment ≠ Optimization)
- Washington benched Napoli (best hitter) and Moreland (best fielder at 1B) to start Torrealba because he "deserved it"
- Weakened the team in TWO positions simultaneously — in a World Series tied 1-1
- **Peta's nuance: "I differ from some sabermetric analysts who view team chemistry as meaningless"**
- He DOES value interpersonal skills and loyalty — just not in the World Series at the expense of winning
- **For our model: acknowledge soft factors exist but NEVER let them override the quantitative analysis. Sentiment is not an input.**

### 7-8. Amazon.bomb (Short-term vs Long-term Metrics)
- Amazon was mocked for never turning a profit — while building the most valuable company in e-commerce
- Nomura changed business strategy because of short-term margins when the long-term plan was working
- **Applied to our model: don't abandon the model after one bad month (June). The long-term edge is what matters. Changing the model to "fix" short-term underperformance is the Nomura mistake.**

### 9. Pirates Bullpen (Save Addiction Destroys Value — Again)
- Joel Hanrahan, Pirates' best pitcher, didn't throw a single pitch in 39 innings of play across three extra-inning losses
- Then pitched the 9th of an 11-5 blowout loss because "he needed the work"
- **The Pirates' best asset sat idle during the most important games of their season because of the save metric**
- This directly cost them their first winning season in 18 years

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules extracted from nine examples: (1) "You're not trying to win the most bets — you're trying to maximize return." A 45% win rate at +150 beats 55% at -200. The right metric is total return, not win percentage. Never judge the model by W-L record alone. (2) Don't skip small-edge bets — they compound over 2,430 games. The 10 bps tier produced +5.58% return on 835 bets. Refusing thin-margin bets because the edge "isn't big enough" is the NASDAQ-spreads error. (3) Errors distort ERA. Use RA (all runs) or SIERA (skills-based). A fielder who can't reach the ball does as much damage as one who reaches it and throws it away — but only one gets an error charged. ERA hides this; SIERA and RA don't. |
| NEW RULES | R172, R173, R174 |

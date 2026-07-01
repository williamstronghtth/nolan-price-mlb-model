# Book 10, Part 2: Blackjack
## Fortune's Formula — William Poundstone

### Summary
The practical history of Kelly Criterion in action. Ed Thorp uses Shannon's advice to apply Kelly's formula to blackjack with mob-connected backer Manny Kimmel. Turns $10,000 into $21,000 in 30 hours of play. The chapter details exactly HOW Kelly works in practice: proportional betting, edge-based sizing, the comparison of four money management systems, and why overbetting is catastrophic.

### Key Concepts

**1. Kelly In Practice: Thorp's Blackjack**
- Shannon suggested Kelly's formula to determine bet size
- For even-money bets: Kelly bet = edge (as fraction of bankroll)
- 1% edge → bet 1% of bankroll. 2% edge → 2%. 5% edge → 5%.
- Thorp simplified: $50 minimum, $100 at 1% edge, $200 at 2%, $500 at 5%+
- Result: $10,000 → $21,000 in ~30 person-hours (would have been $32,000 without Kimmel's emotional binge)
- Kimmel's binge: ignored Kelly, refused to leave "hot" table → lost $11,000 in 45 minutes. **Emotional override of systematic betting = catastrophe.**

**2. Four Money Management Systems Compared (500 biased coin flips, 55% edge)**
- **Fixed wager (10% of initial):** Slow, steady climb. Carries ruin risk. Linear growth.
- **Bet it all:** Quadrupled money in 2 flips → bust on flip 3. Gone forever.
- **Martingale:** Looks great until it doesn't. Catastrophic spikes from doubling losses. Bust on bet 19.
- **Kelly:** Geometric (exponential) growth. Jittery in the short run. 74x return in 500 bets. CRUSHES all others long-term.
- Key insight: Kelly starts slow, then the curve goes exponential. Fixed wager looks better for ~250 bets, then Kelly pulls away dramatically.

**3. Why Overbetting Destroys Wealth**
- Half-Kelly: $1 → $16.07 in 500 bets. Slower but smoother.
- Full Kelly: $1 → $74.46. Optimal long-run growth.
- Double Kelly (2x): $1 → $35.88 — LESS than full Kelly despite bigger bets. Wild swings.
- Triple Kelly (3x): $1 → $0.00000038. Virtual ruin despite positive edge.
- **"The man who consistently overbets, even in favorable situations, is certain to go broke."**
- Overbetting is WORSE than underbetting. Half-Kelly gives up growth but preserves capital. Double-Kelly can destroy you.

**4. Kelly Avoids Ruin Through Proportional Betting**
- Each bet is a fraction of current bankroll → you can never literally go to zero
- When you lose, bets scale down automatically → surviving to play again
- When you win, bets scale up → compound growth (geometric, not arithmetic)
- "The Kelly system manages money so that the bettor stays in the game long enough for the law of large numbers to work"

**5. No Edge = No Bet**
- Kelly says bet ZERO when edge is zero or negative
- "This is the difference between fantasy and reality. You can't expect to make any money with an unfavorable wager."
- Thorp: when casino countermeasures (shuffling, multiple decks) eliminated edge, he stopped betting

**6. Casino Countermeasures = Edge Decay in Our Domain**
- Casinos responded to Thorp: shuffling early, multiple decks ("professor stopper"), barring players, even drugging drinks and violence
- Edge DECAYS as the market (casino) adapts
- "Thorp once computed he could make $300,000/year under ideal conditions. No interference was becoming an unrealistic assumption."
- **For our model: the sports betting market adapts too. Edges that exist today may be arbitraged away tomorrow. R217 (edge decay) is validated.**

**7. Kimmel's Lesson: Emotion Is the Enemy of Kelly**
- Kimmel refused to leave when ahead $11,000: "I...will...not...leave...this...place!"
- Lost it all back plus more in 45 minutes
- The system worked perfectly when followed. EVERY failure was human, not mathematical.
- **Discipline IS the edge. The formula is free. The discipline costs everything.**

### Direct Applications to Our Model

1. **Kelly sizing is exactly what we use (R157-R158, R182).** Bet = edge / odds, scaled to bankroll. Thorp's simplified version (tiers based on edge size) is practical for our daily workflow.
2. **Half-Kelly is the safe play (R182).** Poundstone proves: half-Kelly gives up growth but massively reduces volatility. Our half-Kelly default is validated — full Kelly is theoretically optimal but practically dangerous.
3. **Overbetting destroys wealth even with positive edge.** Triple Kelly turned $1 into $0.00000038 WITH a 55% win rate. This is why our 3% max per bet (R157) is non-negotiable.
4. **No edge = no bet. Period.** Kelly's formula outputs ZERO when edge is zero. Our model must do the same — pass on every game without demonstrated edge.
5. **Emotional override is the #1 practical risk.** Kimmel lost $11,000 by ignoring the system. The formula works. Humans break it. Our deliberation/execution separation (R273) exists to prevent this.
6. **Edge decay is real.** Casinos adapted to Thorp within years. Our edges will decay too. Monitor CLV (R210, R215) for signs of edge erosion.

### Key Quotes
- "The man who consistently overbets, even in favorable situations, is certain to go broke."
- Kelly bet = edge (for even-money bets). Simple. Powerful. Ignored by most.
- "I...will...not...leave...this...place!" — Kimmel, moments before losing $11,000
- "The Kelly system manages money so that the bettor stays in the game long enough for the law of large numbers to work."
- Life magazine on Thorp: "the first sure winner in history"

# Book 6: Squares and Sharps, Suckers and Sharks
## Chapter 7: Ginsberg's Theorem
### Author: Joseph Buchdahl

## Key Findings — Why Markets Are Nearly Impossible to Beat

### Ginsberg's Three Laws of Gambling (parody of thermodynamics)
1. **You cannot win** (over the long term, relative to the benchmark, through skill)
2. **You cannot break even** (costs and commissions ensure you lose)
3. **You cannot get out of the game** (the only way to avoid ruin is infinite wealth)

### Survivorship Bias — The Hidden Epidemic
- We only see the winners. The losers disappear.
- **Buchdahl's own data:** 120 tipster services. Pre-verification yield: 17.4% (24,725 tips). Post-verification: 1.1% (90,451 tips).
- Tipsters self-select for verification AFTER a lucky streak. Their unverified histories represent luck, not skill.
- Only 4 of 120 improved after verification. The rest regressed.
- **Betadvisor.com:** 74 of 85 listed tipsters profitable (looks amazing). But of 41 active in 2013, only 12 survived to 2015. Full verified record: 118 tipsters, yield 0.27%.
- **"Tipster academies" are creation bias factories** — keep the lucky, discard the unlucky, call it skill
- Same in finance: mutual fund survivorship bias reduces returns by ~1% annually (Rohleder study)
- **Pinnacle Sports' monkey simulation:** 10,000 tipsters with 50/50 odds. After 5 years, 313 have perfect records. All by luck.

### The Wisdom of Crowds — Why Betting Markets Are So Accurate
- Betting exchange (Betfair) odds correlated with actual outcomes: **r = 0.995** (near-perfect)
- Pinnacle Sports' estimated fair prices: yield 0.08% from 66,954 bets when bet blindly — virtually perfect market
- **Four conditions for crowd wisdom: diversity, independence, decentralization, aggregation** (Surowiecki)
- All four are present in most betting markets
- The more people express opinions, the wiser the collective price becomes
- **After ~20 opinions, only ~20% of new entrants beat the collective average. After 1,000, only ~4%.**
- This is why it gets progressively harder to find value as a market matures

### BUT: Pinnacle's Wisdom Can Identify Mistakes Elsewhere
- Comparing best market prices to Pinnacle's fair prices:
  - Best price LONGER than Pinnacle fair: **+3.4% yield** from 22,281 bets
  - Best price SHORTER than Pinnacle fair: **-3.08% yield** from 44,673 bets
  - Selecting only >5% advantage: **+13.22% yield** from 1,927 bets
- **This is the operational mechanism of CLV-based betting: use the wisest market (Pinnacle/closing line) as the benchmark for identifying errors in less efficient markets**

### The Efficient Market Hypothesis (EMH) — Mostly Right
- Fama (1965): "A market in which prices always fully reflect available information is called efficient"
- EMH doesn't require ALL participants to be rational — only that errors cancel out through diversity and independence
- Even irrational markets can be efficient if irrationality isn't systematic
- **"Most short term inefficiency soon disappears once it has been discovered"** — the $100 bill on the sidewalk
- **Betting markets are "largely efficient" — not perfectly, but enough that consistent exploitation is extremely difficult**

### Favourite-Longshot Bias in Point Spreads
- Levitt (2004): 60%+ of point spread bets go on favorites, but favorites only cover 48% of the time
- Bookmakers INTENTIONALLY shade spreads slightly against favorites to exploit this bias
- Simmons & Nelson: the bias comes from "intuitive confidence" — if you FEEL a team will win, you incorrectly FEEL they'll cover the spread too
- **This is Kahneman's attribute substitution: answering the easy question (who wins?) instead of the hard one (who covers?)**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Survivorship bias is the primary reason we overestimate how many sharps exist. The tipsters and fund managers we see are the LUCKY SURVIVORS. Our model must survive the same test: if performance regresses after "going live," the pre-live results were luck. Don't count unverified/backtested results — only track from the first real bet forward. (2) Use Pinnacle closing prices (or equivalent efficient market benchmark) as the "fair price" baseline. Bets where our price beats the closing price = CLV+ = evidence of skill. Bets where closing price beats our price = CLV- = we were the square. Track CLV% as the primary skill metric. (3) The wisdom of crowds makes later bettors progressively less likely to find value. Bet EARLY (R192) — before the crowd converges on the equilibrium price. Our daily model output should be ready at market open, not pre-game. |
| NEW RULES | R214, R215, R216 |

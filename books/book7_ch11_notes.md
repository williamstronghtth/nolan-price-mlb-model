# Book 7: The Signal and the Noise
## Chapter 11: If You Can't Beat 'Em
### Author: Nate Silver

## Key Findings — Efficient Markets, Noise Traders, and the 90/10 Split

### The Stiglitz Equilibrium: SOME Profits for SOME Investors — Just Barely
- Pure EMH is "intrinsically self-defeating" — if nobody can beat the market, nobody would trade, and there'd be no market
- Stiglitz/Grossman resolution: SOME investors make JUST enough profit to compensate for their effort
- **"Although it might seem objectionable that securities analysts earn $75B/year, this pales next to ~$17 trillion in trades. They only need to beat the market by 0.5% to be revenue-positive."**
- Some hedge funds (not most) probably beat the market. Some proprietary trading desks almost certainly do. Most mutual funds don't.
- **"You have to be REALLY good — or foolhardy — to turn down just matching the market average"**

### Thaler's Two Components of EMH
- **"No Free Lunch"** = you can't consistently beat the market → MOSTLY TRUE
- **"The Price Is Right"** = market prices always reflect true value → OFTEN FALSE
- Palm/3Com paradox: same commodity traded at two wildly different prices simultaneously
- **Bubbles are "easier to detect than to burst"** — shorting is expensive and risky
- "The ultimatum we face in Bayesland — if you think the market will crash, bet on it — doesn't hold in the real world where there are constraints on trading"

### Fama's Original Insight: No Persistence in Fund Performance
- Mutual funds that performed well in one period: NO correlation with next period
- Silver's own E*Trade analysis: "literally no correlation" between 2002-2006 and 2007-2011 fund performance
- Wolfers: consensus forecasts from betting markets beat 99.5% of individual NFL handicappers
- **"Past performance is not indicative of future results" appears in brochures for a reason**

### The Manic Momentum Trap — Transaction Costs Kill Everything
- 1966-1975: stock market moved in same direction day-to-day 58% of the time (statistically significant: p < 1 in 7 quintillion)
- Manic Momentum strategy: buy after up days, sell after down days
- Before transaction costs: $10K → $25K (beat the market!)
- **After 0.25% transaction costs: $10K → $1,100** (lost almost everything)
- Then the pattern REVERSED in the 2000s (54% direction change) — strategy would have lost even MORE
- **"Strategies that seem too good to be true usually are"**

### Short-Term Unpredictable, Long-Term Somewhat Predictable
- Day-to-day stock movements: essentially random, no profitable strategy
- Long-term (10-20 years): Shiller's P/E ratio IS predictive
  - P/E = 10: ~9% annual real return ($10K → $22K in 10 years)
  - P/E = 25: ~2% annual real return ($10K → $12K in 10 years)
  - P/E > 30: negative real returns (1929, 2000)
- **But this helps only on 10-20 year time horizons — useless for daily/weekly trading**
- Greenspan said "irrational exuberance" in Dec 1996; NASDAQ still nearly quadrupled before crashing 3+ years later

### Most Investors Do Exactly the Wrong Thing
- Gallup: 67% said "good time to buy" at NASDAQ peak (Jan 2000) → market crashed 2 months later
- Only 26% said "good time to buy" in Feb 1990 → S&P 500 quadrupled over next 10 years
- **Public sentiment is a CONTRARIAN indicator**
- "Investors need to do the exact reverse of what their fight-or-flight mechanism tells them"
- Buy-and-hold $10K from 1970-2009: $63K profit. "Play it safe" (exit on -25% drops): only $18K profit.

### Wolfers's Challenge: Consensus Forecasts Beat Nearly Everyone
- Blue Chip Economic Indicators: aggregate forecast beat EVERY ONE of 70 individual economists
- NFL betting markets: consensus beat 99.5% of individual handicappers
- **Implication for us: if the market (closing line) is the consensus, we need to be in the top 0.5% to beat it consistently**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Two rules: (1) Transaction costs and market friction are the invisible killers. A statistically significant pattern (p < 1 in 7 quintillion!) was unprofitable after 0.25% transaction costs, and the pattern later reversed entirely. Every edge we find must be evaluated AFTER juice/vig, not before. An edge that disappears after accounting for the ~2% baseball juice (R152) is not an edge — it's a mirage. (2) Consensus forecasts (closing lines) beat 99.5% of individual forecasters. The closing line IS the wisdom of the crowd. We must be in the top 0.5% to consistently beat it. This is why CLV (R210, R215) is the ultimate measure — if we're not consistently beating the close, we're not in the top 0.5%, and our profits are luck. Shiller's P/E insight also applies: very long-term mean reversion IS predictable (cluster luck regression, R142-R143), but short-term movements are noise. |
| NEW RULES | R232, R233 |

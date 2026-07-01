# Book 4: Trading Bases
## Chapter 6: Betting on Baseball: A Primer
### Author: Joe Peta

## Key Findings — Why Baseball Is the Best Sports Betting Market

### The Four Structural Advantages of Baseball Betting

**1. Aligned Incentives (No Point Spread)**
- Football/basketball: point spread creates misaligned incentives — teams kneel, empty benches, dribble out clock
- Baseball: money line only — both teams are always trying to WIN, which is exactly what you bet on
- "Would you ever tie your financial interests to someone who didn't share the same incentives?"

**2. Much Lower House Edge (The Dime Line)**
- Football/basketball: standard -110 on both sides = **4.76% juice**
- Baseball: dime line means 10-cent spread between favorite and underdog prices
- At different levels:
  - Even game (-105/-105): **2.44% juice**
  - -110/+100: **2.38% juice**
  - -120/+110: **2.17% juice**
  - -150/+140: **1.67% juice**
  - 2011 average favorite -142: **1.78% juice**
- **Baseball juice is only 37.4% of football/basketball juice** (1.78% vs 4.76%)
- As favorites get bigger, juice DECREASES — the opposite of what casual bettors assume
- "I know extremely savvy traders and sports bettors who are not aware of this vast difference"

**3. More Precise Modeling**
- Baseball: individual performance is isolatable (Randy Johnson: 34% K rate for 8 years regardless of team, park, league, catcher, opponent)
- Football: "Playing behind the New England offensive line, throwing to Wes Welker, with occasional play-action fakes..." — can't isolate individual from system
- **More precise modeling + lower house edge = much better chance of positive expected value**

**4. Sample Size (2,430 Games vs 256)**
- MLB regular season: 2,430 games — 9.5x more than NFL's 256
- More games = more bets = variance smooths out faster
- "Funny things can happen in one hour; over nine and a half hours, fluctuations smooth out"
- Like owning a roulette wheel: more spins = more certain profit

### The Money Line Explained
- Favorite: -150 means bet $150 to win $100. Implied probability = 150/(150+100) = 60%
- Underdog: +140 means bet $100 to win $140. Implied probability = 100/(100+140) = 41.67%
- Total implied probability = 60% + 41.67% = 101.67% → 1.67% juice
- **Juice = total implied probability - 100%**

### True Odds Are Unknown A Priori — This Is Why Models Can Win
- Casino games: true odds are known with certainty before the event (roulette: exactly 1/38)
- Sports: true odds are only known after the fact, and even then only approximately
- **Because sportsbooks must ESTIMATE true odds, they can be wrong — and a model can detect those errors**
- Arizona at Colorado Opening Day 2011: book said Arizona 35% to win. True odds were ~50%. Nearly 4% edge.
- "That prescience can never happen at a casino table game, and it's why you can't dismiss someone's ability to overcome the house advantage"

### The Oddsmaker's Impossible Task (Wii Fit Analogy)
- Football: oddsmaker has 4.76% of margin to straddle the true odds — wide borders
- Baseball: oddsmaker has only 1.78% of margin — borders are 1/3 as wide
- **The smaller the margin, the more likely the oddsmaker's line will be wrong on one side**
- Every time the line is wrong, a sharp bettor can exploit it

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Two critical operational rules: (1) Focus on baseball over all other sports — structurally superior market: aligned incentives, 37% of football/basketball juice, more precise modeling, 9.5x more games. The average baseball bet carries only 1.78% juice vs 4.76% for football — this alone dramatically increases the probability of long-term profitability. (2) The money line's juice DECREASES as favorites get bigger — larger favorites actually cost LESS in juice percentage. This means betting on big favorites is not as expensive as casual bettors assume. Convert every money line to implied probability before comparing to your model's output. The edge = your model probability minus implied probability minus half the juice. |
| NEW RULES | R152, R153 |

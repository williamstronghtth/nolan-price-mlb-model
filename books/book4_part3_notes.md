# Book 4: Trading Bases — Part 3: Success (Chapters 19-25)
### Author: Joe Peta

## Chapter 19: Focusing on the Wrong Data
Nine real-world examples of managing to the wrong metric. Key baseball takeaways:
- **Bullpen misuse:** Girardi brought in Robertson instead of Rivera in the game's highest-leverage moment because Rivera was "the closer" (9th-inning guy). Rivera came in the next inning in a tied game — lower leverage. Managing to the "save" metric instead of the "win" metric.
- **Errors are meaningless** — plays made (assists + putouts) is what matters. Eduardo Nunez making errors while hitting well is better than Jeter making no errors but lacking range.
- **Poker parallel:** "You're not trying to win the most hands. You're trying to win the most money." Wrong metrics lead to wrong decisions in every field.

## Chapter 20: "Markets Can Remain Irrational…"
August vindication: +8.51%, YTD +16.62%. Twins went 7-21 in August. Keynes: "Markets can remain irrational longer than you can remain solvent." The profit stream is LUMPY, not smooth. Risk management during lean times allows harvesting gains when they emerge. The model's edge existed all along — it just took time to materialize.

## Chapter 21: The Weighting Is the Hardest Part — THE SIERA CHAPTER
**SIERA (Skill-Interactive ERA) is the most important sabermetric tool for baseball bettors.**
- McCracken's DIPS revolution: pitchers control only K rate, BB rate, HR rate. BABIP is random.
- FIP: K/BB/HR-based expected ERA. Shows luck/unluck vs actual ERA.
- xFIP: replaces actual HR rate with league average (HR rate isn't stable year-to-year)
- **SIERA: adds ground-ball rate interactions.** Walk rate hurts GB pitchers less (more DP). High FB rate hurts high-K pitchers less (fewer runners on for HRs).
- SIERA predicts future ERA better than ERA, FIP, or xFIP (lowest RMSE)
- **Arroyo case study:** 2009-10 ERA 3.84/3.88 (looked great). SIERA predicted 4.56 for 2011. Actual 2011 ERA: 5.07. The model bet against Arroyo early (profitable), then oddsmakers overcompensated, and the model bet FOR him late (also profitable). SIERA was right both times.
- **Peta phased from pre-season projections to in-season SIERA monthly, reaching 100% SIERA by end of August**
- In hindsight: weighting SIERA more heavily earlier would have improved results

## Chapter 22: A Winning End to the Season
Final regular-season results: **+30.18%** return. Plus 2.65% on futures. **Total: +32.83%** (before playoffs).
- September: +11.63% (best month). Twins went 6-20. Model cashed 17 of 22 bets against Minnesota.
- Full season: made money on favorites (+14.84%), underdogs (+7.18%), AND pick-ems (+6.79%)
- 5 of 7 bet-size categories profitable
- 2% bets: 26-13 (+22.7%) — highest-confidence bets crushed it
- The 20 bps level was the only persistent problem (-12.05%) — likely noise

## Chapter 23: What Does Work in the Playoffs?
- Applied cluster luck adjustments to playoff teams → Rangers emerged as clear best team (106 adjusted wins)
- Yankees and Phillies were NOT the overwhelming favorites the market priced
- Adjusted for lineup changes (healthy playoff rosters vs injured regular-season rosters)
- Found edge in 29 of 38 playoff games (76%, down from 86% regular season)
- Postseason return: **+6.17%**. Full year: **+41.03%**
- Only 2 series bets all postseason (Detroit +130 in ALDS, Texas in ALCS)
- "My shit doesn't work in the playoffs" (Beane) — but it works SOME, especially when the market overvalues popular teams (Yankees)

## Chapter 24: Launching a Fund
- Baseball betting IS hedge fund management — same analytical framework, same risk management, same performance attribution
- A baseball fund could operate legally through Nevada LLC, offshore entities, or international betting sites
- The instruments (bets vs securities) differ but the motivation (exploiting pricing inefficiencies) is identical
- Sportsbooks want balanced flow — they shouldn't care if one entity is consistently on the winning side

## Chapter 25: "Hey, Dad, Wanna Have a Catch?"
Personal closing. "How can you not be romantic about baseball?" The model worked. The airplane flew. Baseball healed his injury and gave him purpose.

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three critical rules from Part 3: (1) SIERA is the primary pitcher evaluation metric for betting — it predicts future ERA better than ERA, FIP, or xFIP. Phase from pre-season projections to in-season SIERA monthly, reaching 100% SIERA by August. (2) Cluster luck analysis applies to playoff teams too — strip cluster luck and adjust for healthy playoff rosters vs injured regular-season rosters before pricing any postseason series. The market overvalues popular teams in October. (3) The final proof: +41.03% return on the year. Made money on favorites, underdogs, and pick-ems. Made money in 5 of 7 bet-size tiers. The 2% bets went 26-13 (+22.7%). The model works. The airplane flew. |
| NEW RULES | R169, R170, R171 |

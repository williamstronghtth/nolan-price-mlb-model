# Book 5: Sharp Sports Betting
## Chapter 1: How to Place Bets
### Author: Stanford Wong

## Key Findings — Operational Mechanics That Affect Profitability

### Line Shopping = +2% Expected Value
- "If you shop at least a dozen independent sportsbooks before making your bet at the one with the best odds, the expected value of the tickets you cash will be around two percent higher"
- 2% doesn't sound like much, but on $100K of annual action = $2,000 in pure expected value
- World Series example: Fremont had Braves -122/Yanks +112. Plaza (one block away) had Braves -135/Yanks +125. That's a 13-cent difference on the same game. You could ARBITRAGE this.
- Some sportsbooks offer -105 instead of -110 during certain hours → worth 2.2% on your action
- **This is free money. No model improvement needed. Just shop.**

### Baseball-Specific Mechanics
- **Baseball bets default to "listed pitchers"** — bet has action ONLY if both announced starters throw at least one pitch
- If either starter is scratched, your bet is voided (money returned) unless you specified "action"
- If you specify "action," the line is adjusted to the opening price for the new pitcher
- **Always check starting pitcher changes before writing off a losing ticket**
- **For our model: NEVER specify "action" — we want listed-pitcher bets only because our entire edge is built on the starting pitcher adjustment (R150)**

### Baseball Totals: The o/u Suffix System
- Number alone (e.g., 9.5): both sides at -110
- Number with "o" (e.g., 9o): over is more likely → over at -120, under at even money
- Number with "u" (e.g., 9.5u): under is more likely → under at -120, over at even money
- **This matters for our totals bets: always check the suffix because it changes the juice structure**

### Run Lines = Baseball's Point Spread
- Typically ±1.5 runs
- Example: Padres +155/Rockies -170, run line: Padres +1.5 -110/Rockies -1.5 -110
- **Run lines are a different bet type than money lines — our model projects money line win probability, not spread probability. Run lines require additional analysis of margin-of-victory distribution.**

### Don't Reveal Your Side Before Hearing the Line
- "Don't disclose which team you want until you hear the line"
- "Say 'What's the line on the Giants-Rams game?' rather than 'What's the line on the Giants?'"
- The clerk might move the line a half point against you if they know your intention
- **Operational discipline at the window/phone matters**

### Max Bets and Line Movement
- Each sportsbook has different max bets by category (sides vs totals vs props)
- A max bet on a prop or obscure game WILL move the line
- If you want to bet the same side again after a max bet: walk away, come back later, the line might not have moved yet
- **For our model: understand that large bets move lines. If we grow the fund significantly, we'll need multiple sportsbooks to place bets without moving the market against ourselves.**

### Backed Off — It Happens
- Sportsbooks can refuse your action, especially if they suspect inside information
- Skillful handicappers get barred rarely but it does happen
- "One easy but important thing you can do: be pleasant. Rude people wear out their welcome faster."
- **Operational rule: be professional at the window. Long-term access to the best lines is more valuable than any single bet.**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three operational rules: (1) Line shopping across 12+ sportsbooks adds ~2% expected value to every bet — this is free edge that requires zero model improvement. At scale, 2% on total action is significant. (2) Always bet baseball with "listed pitchers" (the default), NEVER "action" — our entire model edge is built on the SP adjustment, so a pitcher scratch should void the bet, not adjust it. (3) At scale, large bets move lines. Plan for multiple sportsbook accounts from the start to avoid moving the market against ourselves and to enable line shopping. |
| NEW RULES | R179, R180, R181 |

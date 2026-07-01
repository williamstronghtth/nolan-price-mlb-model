# Book 10, Part 6: Blowing Up
## Fortune's Formula — William Poundstone

### Summary
How Long-Term Capital Management (LTCM) — run by two Nobel laureates, the smartest people on Wall Street, with the most sophisticated models — lost $4.4 billion (90% of value) and nearly crashed the global financial system. Single-word explanation: OVERBETTING. Estimated at ~2x Kelly leverage. The Kelly criterion's "survival motive" would have prevented the disaster.

### Key Concepts

**1. LTCM: The Ultimate Cautionary Tale**
- Founded by John Meriwether with Nobel laureates Robert Merton and Myron Scholes
- 30x leverage on convergence trades (buying cheap, selling expensive, waiting for convergence)
- Returns: 20%, 43%, 41%, 17% after fees in years 1-4
- 0.67% raw return per dollar, multiplied 30x by leverage
- August 1998: Russia defaults → global panic → all LTCM's "uncorrelated" trades became correlated simultaneously
- Lost $4.4 billion, ~90% of value. Partners lost ~$1.8 billion. Hilibrand went from $100M+ to $20M in debt.
- Federal Reserve organized emergency $3.625 billion bailout to prevent systemic collapse

**2. Overbetting — Always Bad**
- "Probably the best single-word explanation for what went wrong at LTCM is overbetting."
- "Overbetting (unlike leverage, fat tails, or even hubris) is ALWAYS bad."
- LTCM's leverage estimated at ~2x Kelly level (Ziemba's estimate)
- At 2x Kelly, compound return DECREASES and volatility INCREASES — worst of both worlds
- VaR told them a 20% loss was the worst 1% scenario. They lost 90%.

**3. Kelly's Survival Motive**
- "Even unlikely events must come to pass eventually. Therefore, anyone who accepts small risks of losing everything will lose everything, sooner or later."
- Kelly bettor on coin flip example: if only 45% heads instead of expected 55%, Kelly bettor loses ~10% of bankroll. Recoverable. 30x leveraged bettor loses 300% — bankrupt AND in debt.
- Kelly is "paranoid conservative" — refuses to bet entire bankroll even when chance of total loss is astronomically small
- "The Kelly bettor cannot be ruined in a single toss"

**4. Fat Tails Strike Again**
- LTCM based models on 4 years of data. Junk-treasury spread had been 3-4%. But in 1990 it hit 9%.
- "People think that if things are bounded in a certain historical range, there's necessity. Of course there's not." — Thorp
- When spread widened to 6%, LTCM called it "a one-in-a-million-year event." Two years later it widened more.
- "A decade rarely passes without a market event that some respected economist claims to be so fantastically improbable it should not have occurred in the entire history of the universe"

**5. "Diversification" That Wasn't**
- LTCM thought hundreds of simultaneous bets = diversification
- "It's not really millions of small bets. It's a few big bets." — Thorp
- Russia default made ALL trades correlated at once. "Diversified" positions moved together.
- True diversification requires INDEPENDENT risks, not just many positions

**6. VaR Is Dangerous**
- Value at Risk: "1% chance of losing X in time period Y"
- Doesn't ask Kelly's key questions: What level of risk maximizes long-run return? What is the chance of losing EVERYTHING?
- LTCM's Risk Aggregator: worst case projected $2.5B loss (half of capital). Actual loss: $4.4B (90% of capital).
- "VaR does not tell you everything you ought to know about risk"

**7. Mattone's Law**
- "When you're down by half, people figure you can go down all the way. They're going to push the market against you. You're finished."
- Being down triggers a vicious cycle: creditors demand collateral → forced selling → prices drop → more collateral demanded
- Kelly prevents this by NEVER getting down enough to trigger the cascade

### Direct Applications to Our Model

1. **LTCM is what happens when you violate Kelly.** The smartest people in the world, with the best models, overbetting by ~2x Kelly → 90% loss. If it can happen to Nobel laureates, it can happen to us. Our half-Kelly default (R182, R317) is not conservative — it's SURVIVAL.

2. **"Diversification" across correlated bets is fake.** Betting 10 games that all depend on the same weather system or the same bullpen collapse is ONE bet, not ten. True diversification requires genuinely independent risks. Check correlation before counting bets as diversified.

3. **Fat tails in 4 years of data.** LTCM used 4 years. We must use longer time frames for tail risk estimation. And even then: "people think historical ranges imply necessity. They don't."

4. **The survival motive is non-negotiable.** "Anyone who accepts small risks of losing everything will lose everything, sooner or later." Our 3% max per bet ensures no single game can trigger a Mattone's Law cascade.

5. **When you're wrong about correlations, Kelly is forgiving. Leverage is not.** Kelly bettor loses ~10% on a bad day. Leveraged bettor loses 300%. Kelly has time to learn and adjust. The leveraged bettor is gone.

### Key Quotes
- "Probably the best single-word explanation for what went wrong at LTCM is overbetting."
- "Even unlikely events must come to pass eventually. Anyone who accepts small risks of losing everything will lose everything, sooner or later."
- "It's not really millions of small bets. It's a few big bets." — Thorp on LTCM
- "When you're down by half, you're finished." — Vinny Mattone
- "A man who risks his entire fortune acts like a simpleton, however great may be the possible gain." — Daniel Bernoulli, 1738
- Warren Buffett: marveled at "ten or fifteen guys with an average IQ of maybe 170" who "got themselves into a position where they can lose all their money"

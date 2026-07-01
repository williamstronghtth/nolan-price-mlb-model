# Book 1: The Book — Playing the Percentages in Baseball
## Chapter 7: STARTING PITCHERS
### Authors: Tom Tango, Mitchel Lichtman, Andrew Dolphin

## Key Findings

### Times Through the Order (TTO) Effect — CRITICAL
- **1st time through order:** pitcher has 8-point wOBA advantage over expectation
- **2nd time through order:** roughly even (+1 point above expectation)
- **3rd time through order:** hitter has 8-point wOBA advantage over expectation
- Progression: -8, +1, +8 → steady 8-point degradation per trip through the lineup
- Mechanism: batters put more balls in play (73% → 78% by 4th time through), and when in play, results are more damaging. K rate drops, K/BB ratio drops from 1.90 to 1.70
- **This is the single most important starting pitcher dynamic for our model**

### Pitch Count — NOT a Reliable Indicator
- The "100 pitch" threshold is not magical
- 4th time through the order (after ~100 pitches): wOBA of .354 — NOT a sign of extreme fatigue
- Better pitchers get to face more batters, and better hitters remain in the game — it roughly evens out
- **Don't use pitch count as a primary fatigue indicator — use TTO instead**

### Days of Rest
- **3 days rest:** .369 wOBA (significantly worse, 1.75 SD)
- **4 days rest:** .350-.352 wOBA (current standard)
- **5 days rest:** .346 wOBA (best individual performance, 2.5 SD better than 4-day)
- **6 days rest:** .355 wOBA (WORSE than 5-day — too much rest is bad, 2.1 SD)
- BUT: 5-day rest for everyone requires a 6th starter → net team effect is zero
- **4 days rest is optimal for team-level rotation management**
- Caveat: 6-day rest data may be biased by injured pitchers getting extra rest

### "On" vs "Off" Pitchers — Asymmetric Signal
**Pitcher who retires first 9 batters in order ("Nifty Through Nine"):**
- 548 instances. Rest of game: wOBA .329 vs expected .336 — only 1 SD, NOT significant
- **You CANNOT tell if a pitcher is "on" from retiring the first 9 batters**

**Pitcher who gets hammered in first 9 batters (5+ Hammer points):**
- 663 instances. Rest of game: wOBA .378 vs expected .360 — 3.2 SD, HIGHLY significant
- **You CAN tell if a pitcher is "off" from getting hammered early**
- The effect is MASSIVE for inexperienced pitchers: .427 vs .360 expected (4.8 SD!)
- Experienced pitchers: .369 vs .360 — moderate, only 1.5 SD

### Late-Game Pitcher Assessment
- Can't reliably assess fatigue from a bad stretch of 3-5 batters late in a game — sample too small
- BUT: if a pitcher is still getting outs deep in the game (low Hammer points 3rd time through), keep him in — wOBA .321 vs expected .350 (2.6 SD significant). **Riding a hot pitcher late is real.**

### Starter vs Reliever Conversion — The 27-Point Rule
- **Same pitcher is 27 points of wOBA better as a reliever than as a starter**
- Equivalent to ~0.80 ERA difference
- Cause: relievers go all-out for short stints; starters pace themselves. Plus TTO effect.
- **When evaluating a reliever: mentally add 27 wOBA points (0.80 ERA) to put on a starter's scale**
- A reliever with 2.50 ERA → equivalent to ~3.30 as a starter
- True swingmen data: 33-point difference (even larger, 3 SD significant)

## The Book Says (key quotes):
> "As the game goes on, the hitter has a progressively greater advantage over the starting pitcher."

> "Don't bank on some magical pitch count level, such as 100 pitches."

> "You can't tell if a pitcher is on based solely on the first 9 batters. You CAN tell if a pitcher is off."

> "If a pitcher is still getting outs late in the game, keep him in there."

> "Pitchers perform best with five days of rest. Four days is optimal for team rotation management."

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Times Through Order (TTO) is now a primary model variable: 8-point wOBA degradation per trip through the lineup. This directly affects totals betting — 3rd time through the order = hitter advantage, lean overs if starter stays in. Getting hammered early = real signal that pitcher is off (especially inexperienced pitchers) — adjust in-game expectations. Reliever ERA must be adjusted by +0.80 to compare to starters. Pitch count is removed as a primary fatigue indicator; TTO replaces it. Days of rest: 3-day rest is a red flag (lean against), 5-day rest is slightly positive, 6+ is a concern. |
| NEW RULES | R54-R59 |

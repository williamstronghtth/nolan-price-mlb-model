# Side Model — Line Movement Prediction
## Status: CONCEPT — Not yet built. Needs discussion before coding.

## The Idea
Instead of predicting baseball outcomes (who wins), predict MARKET BEHAVIOR (where will the line move between open and close). Get ahead of sharp money on Kalshi.

## Why It's Different
- Main model: "Who wins?" → compete against closing line knowledge of baseball → we lose (57% vs 58%)
- Side model: "Where will the line move?" → predict market adjustment process → no one models this

## The Finding That Sparked It
- Opening line underdogs are profitable: +1.4% ROI blindly betting every dog
- When sharp money moves TOWARD the dog (line shortens): +9.2% ROI, 200-600 bets/yr
- This is consistent across all thresholds (0.5% to 3% movement)

## The Play
1. Predict which games will see the line move toward the underdog
2. Bet Kalshi at opening price before the move happens
3. We're buying at the wrong price and selling at the right price

## Potential Features (to discuss)
- Our Phase 1+2 model edge (does our disagreement predict sharp money direction?)
- Opening line price range (bigger dogs attract more sharp correction?)
- Pitcher matchup type (mid-rotation = less precise opening lines?)
- Lineup changes (announced after opening line = information gap?)
- Day of week / time patterns
- Team-specific sharp money patterns

## Data Available
- 12,589 games with opening AND closing lines from scraper
- Full Phase 1+2 model predictions
- Pitcher SIERA data
- Lineup data (2023-2025)
- Batter WAR profiles

## Key Questions Before Building
1. Can we get Kalshi opening lines historically to compare?
2. Does Kalshi move slower than FanDuel?
3. What's the timing — when do Kalshi lines open vs when do they adjust?
4. Is the +9% ROI consistent in a chronological split?
5. What does the book say about predicting market movement vs outcomes?

## NOT YET VALIDATED
- No chronological split test on the +9% finding
- No permutation test
- No significance test
- This is a hypothesis, not a proven edge

# MLB Daily Betting Workflow — Nolan Price

## Schedule (All Times ET, UTC-4 during MLB season)

### 1. Morning Model Run — 7:00 AM ET (11:00 UTC)
**Trigger:** Probable pitchers posted (usually available night before)
**Tasks:**
- Fetch today's games and probable pitchers
- Run model: team projections + SP adjustment + lineup projection + home field
- Calculate win probability for each game
- Compare to opening lines (R188-R190)
- Identify games with edge ≥ MinEdge (R183)
- Size bets per schedule (R157, R182-R183)
- Output: Bet card with picks, edge %, recommended size

### 2. Line Shopping — 7:15 AM ET (11:15 UTC)
**Trigger:** After model output
**Tasks:**
- Check lines across multiple sportsbooks (R179)
- Identify best available line for each pick
- Place bets at best line (listed pitchers only, R180)
- Log all bets: game, team, line, book, size, edge

### 3. Lineup Confirmation Check — 1:00 PM ET (17:00 UTC)
**Trigger:** Official lineups posted (~2-3 hrs before first pitch)
**Tasks:**
- Compare actual lineups to projected lineups
- If significant difference (>2% win probability swing): re-evaluate
- Check for late SP scratches (listed pitcher bets auto-void, R180)
- Adjust remaining unbetted games if needed

### 4. Injury/News Monitor — Continuous during games
**Trigger:** Every 2 hours during game times
**Tasks:**
- Monitor for in-game injuries affecting future games
- Track line movements for CLV analysis (R5)
- Note any scratches for tomorrow's probable pitchers

### 5. Post-Game Results — 11:00 PM ET (03:00 UTC next day)
**Trigger:** After last game concludes
**Tasks:**
- Record all results: W/L, actual line at close, CLV
- Update bankroll
- Log to BET-JOURNAL.md
- Track performance by: bet size tier, fav/dog, team, SP

### 6. Weekly Review — Sunday 9:00 AM ET
**Trigger:** Weekly
**Tasks:**
- Compute weekly P&L by all categories (R158)
- Decompose into skill components (R160)
- Check cluster luck on teams we're betting for/against
- Verify SIERA phasing is current (R175)
- Update CALIBRATION.md
- Report to Chris

### 7. Monthly Recalculation — 1st of each month
**Trigger:** Monthly
**Tasks:**
- Compound returns, recalculate bankroll (R162)
- Recalculate all bet sizes based on new bankroll
- Blend in-season Pythagorean with pre-season projections (R162)
- Update SIERA weightings
- Full performance attribution report (R158)
- Report to Chris

## Status: PRE-SEASON (Model Under Construction)
- Books 1-5 in progress
- Model rules documented (R1-R193)
- Cron jobs will be activated when model is ready to run
- Target: operational before Opening Day 2026

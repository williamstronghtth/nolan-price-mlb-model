# Book 4: Trading Bases
## Chapter 2: How I Discovered Cluster Luck
### Author: Joe Peta

## Key Findings — Cluster Luck: The Betting Edge

### Cluster Luck Defined
- **Cluster luck = the random clustering of hits when runners are on base vs bases empty**
- A team's hits-to-runs conversion ratio is partially skill (OBP, SLG, ISO) and partially luck (WHEN those hits happen)
- The league average: ~2 hits per run scored (stable across years: 2.00, 1.94, 1.95 from 2008-10)
- Teams that convert hits to runs at much better than their OBP/SLG/ISO predict → positive cluster luck
- Teams that convert worse → negative cluster luck

### The Tampa Bay Rays 2010: The Cluster Luck Poster Child
- 2010 Rays: .247 BA (26th in MLB), .403 SLG (14th), .333 OBP (10th), .156 ISO (8th)
- Expected runs based on regression of OBP/SLG/ISO against hits-per-run: **~724 runs**
- Actual runs scored: **802 runs**
- **Cluster luck bonus: +78 runs** — an enormous, unsustainable advantage
- Rays' hits-to-run ratio of 1.675 was the best of ANY team in the previous 5 years
- For comparison: Red Sox were materially better in every offensive category but scored only 16 more runs

### The Proof: It's Luck, Not Clutch Skill
- 2010 MLB splits (bases empty vs runners on): +12 BA / +24 OBP / +15 SLG improvement
- 2010 Tampa splits: **+39 BA / +45 OBP / +39 SLG improvement** — 3x the league average improvement
- Carl Crawford 2010 runners-on splits: +77 BA / +78 OBP / +107 SLG — turned into Alex Rodriguez in high-leverage situations
- Crawford's career splits (2002-09, 10x more ABs): +20/+27/+44 — above average but nowhere near 2010
- **Crawford's overall 2010 numbers were normal — only his distribution was extreme**
- This is textbook R26 (batter streaks = noise) and R37 (clutch hitting ≈ zero) in practice

### The Regression Methodology
- Multiple regression: dependent variable = hits per run; independent variables = OBP, SLG, ISO
- 90 team-seasons (30 teams × 3 years)
- Regression determined Tampa should have needed 1.855 hits per run; actual was 1.675
- The residual (1.855 - 1.675 = 0.180) × hits = ~78 excess runs
- **This is computationally equivalent to Pythagorean residuals (R110) but applied at the offensive component level**

### The Betting Edge
- "Cluster luck" is not repeatable — it's random year-to-year (like all luck-based phenomena)
- A team with positive cluster luck will regress next year → score fewer runs → win fewer games
- A team with negative cluster luck will regress positively → score more runs → win more games
- **Peta's prediction: 2011 Rays would score ~100 fewer runs than 2010** (cluster luck reversion + Crawford leaving)
- This was NOT the consensus opinion — the market still priced Tampa as an elite team

### Skill vs Luck Framework (Peta's Bruce Springsteen Test)
- "Skill-based performance is repeatable; results based on luck are not"
- **Home runs:** highly repeatable (skill). Same top 10 leaders year after year.
- **Doubles:** partially repeatable. League leader changes almost every year.
- **Clutch performance:** NOT repeatable. Varies wildly year to year (confirms R37, R83).
- **Cluster luck (hits-per-run ratio):** NOT repeatable. Random distribution of when hits occur.

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Cluster luck — the random clustering of hits with runners on base — is now a formally quantified, exploitable betting edge. Compute expected runs from OBP/SLG/ISO regression, compare to actual runs scored, and the residual is cluster luck. Positive cluster luck = team scored more than their hitting stats justified = will regress downward next year. Negative cluster luck = scored less = will regress upward. This is the OFFENSIVE equivalent of Pythagorean residuals (R110) and is directly bettable: fade teams with positive cluster luck, back teams with negative cluster luck, especially early in the following season before the market adjusts. The 2010 Rays had +78 runs of cluster luck — an enormous mispricing the market didn't see. |
| NEW RULES | R142, R143 |

# Book 2: Baseball Between the Numbers
## Chapter 2-1: Why Are Pitchers So Unpredictable?
### Authors: Keith Woolner and Dayn Perry

## Key Findings

### Why Pitchers APPEAR Unpredictable — Flawed Metrics
- Pitching isn't inherently more unpredictable than hitting when measured correctly
- The "unpredictability" comes from using stats that mix pitcher performance with factors outside his control
- **Year-to-year correlations tell the whole story:**

| Statistic | Year-to-Year Correlation |
|---|---|
| Groundball percentage | .807 |
| Strikeouts per batter faced | .790 |
| Walks per batter faced | .726 |
| Hits allowed per batter faced | .496 |
| Home runs per batter faced | .470 |
| ERA | .380 |
| BABIP (batting avg on balls in play) | .272 |
| Winning percentage | .204 |

### The Hierarchy of Pitcher Stats (Most → Least Reliable)

**Tier 1 — Pitcher-controlled, highly predictive:**
- K rate, BB rate, GB% → correlations .726-.807 → as reliable as batting stats like OBP/SLG
- These are the REAL pitcher skills: finding the strike zone, missing bats, keeping balls on the ground

**Tier 2 — Partially pitcher-controlled:**
- HR rate (.470), Hits allowed (.496) → influenced by park, weather, batter quality, defense

**Tier 3 — Mostly noise:**
- ERA (.380) → distorted by clustering, defense, bullpen, unearned run distinction
- BABIP (.272) → pitchers have very little control over what happens to balls in play
- W-L record (.204) → almost meaningless as a pitcher evaluation tool

### BABIP — The McCracken Revolution
- Voros McCracken proved: what happens to a ball put in play has little to do with the pitcher
- Good and bad pitchers have similar BABIPs — Roy Oswalt .310, Doug Waechter .308, Eric Milton .317, Jake Peavy .281
- BABIP bounces wildly year to year for the same pitcher — it's mostly fielder quality + randomness
- **Popularized as "pitchers have no effect on balls in play" — not quite right but close enough for practical purposes**
- DIPS ERA (Defense-Independent Pitching Stats): uses only K, BB, HR rates → eliminates BABIP noise

### What ERA Gets Wrong
- Earned/unearned run distinction is flawed — error rates have dropped so much that fielding differences are about range, not errors
- All runs treated equally (11th run = 4th run) — but 11th run is meaningless to outcome
- One blowup game disproportionately inflates ERA even if pitcher was brilliant in other 9 starts
- Bullpen performance affects ERA (inherited runners scored/stranded)

### Better Pitching Metrics
- **PERA (Peripheral ERA):** expected ERA from peripherals (K, BB, HR, H rates) — better predictor of next-year ERA than actual ERA
- **DIPS ERA:** even purer — only K, BB, HR (removes hit rate since BABIP is mostly noise)
- **SNLVAR (Support-Neutral Lineup-adjusted Value Added Above Replacement):** accounts for run support, bullpen support, opponent quality — the most complete measure
- **Component rates (K rate, BB rate, GB%):** the purest pitcher evaluation — as reliable year-to-year as batting stats

### Physical Unpredictability Is Real
- Pitching is physically destructive — shoulder and elbow damage accumulates
- Razor-thin mechanical margins — tiny changes in delivery → big performance swings
- Injury risk is real and largely unpredictable
- This IS a genuine source of pitcher unpredictability that stats can't fully capture

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Pitcher evaluation hierarchy is now formalized: K rate, BB rate, GB% are the primary inputs (year-to-year correlation .726-.807). ERA is a Tier 3 metric (.380 correlation) — use only as a rough reference, never as primary evaluation. W-L record is nearly useless (.204). BABIP for pitchers is mostly noise (.272) — when a pitcher's BABIP is extreme (high or low), expect regression. DIPS/PERA are the correct pitcher evaluation tools. When the market prices a pitcher based on ERA or W-L record, especially when his peripherals tell a different story, that's a mispricing opportunity. Pitcher injury risk remains a genuine unpredictable factor — the model must account for this with conservative projections. |
| NEW RULES | R85-R87 |

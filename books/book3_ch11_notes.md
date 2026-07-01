# Book 3: Analyzing Baseball Data with R
## Chapter 11: Learning About Park Effects by Database Management Tools
### Authors: Max Marchi and Jim Albert

## Key Findings — Park Factor Computation and Infrastructure

### Park Factors: The Computation
- PF = 100 × (event frequency at home) / (event frequency on the road) for the same team
- PF = 100 → neutral park. PF > 100 → boosts the event. PF < 100 → suppresses the event.
- 1996 Coors Field HR park factor: **158** — boosted HR frequency by 58%
- 1996 Dodger Stadium HR park factor: **71** — suppressed HR frequency by 29%
- **The range is enormous:** from 71 to 158 for home runs alone in a single season

### Coors Field Effect Over Time
- 1995-2001: Coors boosted total run scoring by up to 6 runs per game vs road games
- After humidor installation (2002): effect decreased significantly
- 2006-2008: minimal difference between Coors and other parks
- **Park effects are NOT fixed** — they change with physical modifications (humidor), rule changes, and team strategy adjustments
- Teams adjust strategy to parks: more groundball pitchers deployed at Coors → reduces the altitude advantage

### Park Factors Should Be Computed Per Event Type
- Different parks affect different events differently:
  - Fenway: boosts doubles (Green Monster), suppresses HR to right (long fence)
  - Old Yankee Stadium: boosts HR to left, suppresses triples
  - Coors: boosts everything but especially HR and triples (thin air + large outfield)
- **A single "overall" park factor misses these distinctions** — compute separate PFs for HR, 2B, 3B, BB, etc.
- The Lahman database includes 3-year rolling overall park factors (BPF/PPF) but these are blunt tools

### Park Factors Vary by Batter Handedness
- Asymmetric outfield configurations cause unequal effects on LHB vs RHB
- Green Monster (left field): more impact on RHB
- Short right-field fences (new Yankee Stadium): more impact on LHB
- **For precise player evaluation: use handedness-specific park factors**

### The Player Adjustment Formula
- Galarraga 1996: 47 HR at Coors (PF=158) → park-adjusted estimate: ~38 HR in a neutral park
- For each PA at home: divide observed rate by PF/100
- For each PA on road: keep rate as-is
- Blend the two for an overall park-adjusted rate
- **This is how the model should adjust every player stat** — raw stats are contaminated by park effects

### Infrastructure: MySQL + R Database Architecture
- Retrosheet data → MySQL database → R queries
- SQL enables selective data retrieval (don't load everything into memory)
- Game logs, event files, and PITCHf/x all loadable into MySQL
- Baseball Heat Maps (Zimmerman) provides pre-built SQL dumps — fastest path to a working database
- **For our daily model: SQL database is the backend, R/Python is the analysis layer**

### Key Caveats for Park Factors
1. **Home team ≠ ballpark always** — occasional alternate sites (Mexico, Las Vegas)
2. **Single PF ignores player differences** — LHB/RHB effects differ
3. **Published PFs ignore the players involved** — a team that deploys GB pitchers at Coors will have a lower observed PF than the "true" park effect
4. **Team strategy adaptation** partially neutralizes park extremes over time

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Park factors must be computed per event type (HR, 2B, 3B, BB, etc.), not as a single overall number — Fenway's double factor ≠ its HR factor. Every player stat in the model must be park-adjusted using event-specific PFs. (2) Park effects change over time (Coors humidor reduced the effect by 50%+) — use recent multi-year PFs, not historical ones. Update annually. (3) Handedness-specific park factors are more precise than overall PFs — LHB and RHB are affected differently by asymmetric parks. When available, use handedness-split PFs for player evaluation. |
| NEW RULES | R135, R136, R137 |

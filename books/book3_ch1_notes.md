# Book 3: Analyzing Baseball Data with R
## Chapter 1: The Baseball Datasets
### Authors: Max Marchi and Jim Albert

## Key Findings — The Data Infrastructure

### Four Levels of Baseball Data (Increasing Granularity)

**Level 1: Season-by-Season Data (Lahman Database)**
- Source: seanlahman.com — free, covers 1871-present
- 24 tables: Master (player bios), Batting, Pitching, Fielding, Teams, Salaries, Awards, HoF voting, etc.
- Contains ONLY count stats (AB, H, HR, BB, etc.) — derived stats (AVG, OBP, SLG) must be computed
- Players linked across tables by playerID; linked to Retrosheet by retroID
- Teams table includes: wins, losses, runs, runs allowed, park factors (BPF/PPF), attendance
- **Model use:** Season-level player evaluation, team-level projections, historical comparisons

**Level 2: Game-by-Game Data (Retrosheet Game Logs)**
- Source: retrosheet.org — free, volunteer-run
- One line per game with: score, lineups, starting pitchers, attendance, umpires, weather
- Available for most games since 1919
- **Model use:** Day-to-day results, rest patterns, home/away splits, weather effects

**Level 3: Play-by-Play Data (Retrosheet Event Files)**
- Source: retrosheet.org — processed via Chadwick tools (cwevent parser)
- Every plate appearance: batter, pitcher, event type, base/out state before and after, runs scored
- Available for most games since 1945, comprehensive since 1974
- **This is where Run Expectancy matrices are built** (R5 from Chapter 5)
- Fields include: EVENT_CD (event type), OUTS_CT, BASE1/2/3_RUN_ID, RUN_CT (runs on the play)
- **Model use:** Run expectancy, win probability, play value analysis, leverage calculations

**Level 4: Pitch-by-Pitch Data (PITCHf/x / MLBAM Gameday)**
- Source: MLBAM Gameday XML feeds — free since 2006, comprehensive since 2008
- Every pitch: start/end speed, break angle, break length, horizontal/vertical movement, location (px, pz)
- Plus: pitch type classification (FF=fastball, SL=slider, CU=curve, CH=changeup, etc.)
- Also includes batted ball data (later supplemented by StatCast)
- **Model use:** Pitch-type analysis, pitcher platoon splits by pitch type (R50), count effects (Ch 7), strike zone analysis

### The Data Hierarchy for Our Model
```
PITCHf/x (every pitch) → most granular, most powerful
  ↑
Retrosheet Events (every PA) → run expectancy, win probability
  ↑
Retrosheet Game Logs (every game) → game-level patterns
  ↑
Lahman Database (every season) → player/team evaluation
```

### Key Technical Details
- **Lahman playerID → Retrosheet retroID mapping** exists in the Master table — essential for linking data sources
- **Stint variable** in Lahman: tracks mid-season team changes (critical for park factor adjustments)
- **Fielding data** in Lahman: PO + A divided by G = Bill James's original "range factor" — crude but foundational
- **Teams table park factors** (BPF/PPF): 3-year rolling park factors already computed — directly usable for adjustments
- **R is the primary analytical tool used by MLB team analytics groups** — confirmed by survey responses from multiple teams

### What This Means for Building Our Model
- **All four data levels are freely available** — no paywall barrier to building a professional-grade model
- Play-by-play data (Retrosheet) is the foundation for computing run expectancy, win probability, and leverage — the core tools from Books 1-2
- PITCHf/x data enables pitch-type analysis that connects directly to platoon splits (R50), count effects, and pitcher evaluation (R85-R87)
- The Lahman database's Teams table already contains the team-level data needed for Pythagorean projections, park factors, and attendance analysis

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | The data infrastructure for our model is now mapped: Lahman (season-level), Retrosheet game logs (game-level), Retrosheet events (PA-level), PITCHf/x (pitch-level). All freely available. The play-by-play data is where our run expectancy matrices, win probability tables, and leverage calculations come from — this is the computational foundation for Rules R19-R23 (run values), R54 (TTO), R60 (leverage), R95 (Win Expectancy). The model can be built entirely on free, public data. Park factors are pre-computed in the Lahman Teams table. Player IDs can be linked across all data sources. |
| NEW RULES | R106 |

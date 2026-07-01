# Book 3: Analyzing Baseball Data with R
## Chapter 6: Advanced Graphics
### Authors: Max Marchi and Jim Albert

## Key Findings — PITCHf/x Visual Analysis

### Verlander's Fastball Speed INCREASES During Games — Contradicts Fatigue Assumptions
- Four-seam fastball speed plotted against pitch count by season
- **Speed steadily INCREASES during the game, even past 100 pitches**
- This contradicts the common assumption that pitcher velocity degrades linearly with pitch count
- Some pitchers (like Verlander) may actually ramp up as the game progresses
- The 100-pitch limit as a fatigue trigger (R55, R90) is not universally applicable — some elite pitchers maintain or gain velocity deep into games
- **Model implication: velocity tracking within a game (available via PITCHf/x/StatCast) is a better fatigue indicator than raw pitch count**

### Pitch Type Speed Profiles Are Distinct and Measurable
- Verlander's arsenal: FF (four-seam ~95 mph), FT (two-seam ~93), SL (slider ~85), CH (changeup ~85), CU (curve ~80)
- Each pitch type has a distinct, identifiable speed distribution
- Speed separation between fastball and off-speed is a measurable, quantifiable pitcher characteristic
- **Greater velocity differential between fastball and changeup = more deceptive** — this is quantifiable from PITCHf/x data
- Fastball-changeup speed gap stayed consistent (~8-10 mph) across all four Verlander seasons

### Pitch Location Analysis — The Strike Zone as a Heatmap
- px (horizontal) and pz (vertical) coordinates define exact pitch location at the plate
- Strike zone can be overlaid as a rectangle
- Pitch location patterns differ by:
  - Batter handedness (L vs R)
  - Pitch type (fastball vs curve vs slider)
  - Count (ahead vs behind)
- **Contour/density plots of pitch location reveal pitching strategy that raw stats miss**
- A pitcher who consistently locates to the edges has a different profile than one who lives in the zone center — both might have similar K rates but very different BABIP vulnerability

### Spray Charts and Hit Location — Batter Tendencies
- The ggplot2 section uses Miguel Cabrera's batting data
- Spray charts (hit location by type) reveal pull/opposite-field tendencies
- These can be conditioned on pitch type, count, and game situation
- **Spray chart analysis connects to defensive positioning** — teams that shift based on spray data gain a defensive edge (connects to R92)

### The Key Analytical Principle: Multivariate Conditioning
- The most powerful analyses condition on MULTIPLE variables simultaneously
- Not just "what speed does Verlander throw?" but "what speed, at what location, against which handedness, at what count, on what pitch count in the game?"
- PITCHf/x data makes this possible: every pitch has ~15 measurable attributes
- **The edge comes from analyzing combinations of variables, not individual stats in isolation**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three additions: (1) Velocity tracking within a game is a better fatigue indicator than raw pitch count — some elite pitchers gain velocity as the game progresses, contradicting linear fatigue assumptions. Use PITCHf/x/StatCast velocity trends, not just pitch count, when assessing in-game pitcher fatigue. (2) Fastball-changeup velocity differential is a measurable deception metric — greater gap = more effective changeup. This connects to pitcher evaluation (R85-R87) and pitch-type platoon analysis (R50). (3) Multivariate conditioning (speed + location + count + handedness) is where the real analytical edge lives — single-variable analysis misses the interactions that create exploitable patterns. |
| NEW RULES | R115, R116, R117 |

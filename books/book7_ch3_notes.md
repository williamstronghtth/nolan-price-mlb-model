# Book 7: The Signal and the Noise
## Chapter 3: All I Care About Is W's and L's
### Author: Nate Silver

## Key Findings — PECOTA, Scouts vs Stats, and the Information Advantage

### Three Tasks of a Good Baseball Forecasting System
1. **Account for context** — park factors, league strength (relatively easy)
2. **Separate skill from luck** — batting average is noisy, strikeouts are stable; go upstream toward root causes (harder)
3. **Understand aging curves** — peak at ~27, but different players age differently (hardest)

### PECOTA's Innovation: Nearest-Neighbor Analysis
- James's similarity scores were backward-looking; PECOTA made them predictive
- Instead of forcing players onto one of 26 arbitrary aging curves (Vladimir), PECOTA lets comparable players define the curve naturally
- **Compares 10,000+ player-seasons using: stats + height + weight + position + age**
- Provides a RANGE of outcomes (best/worst/most likely) — not a single point estimate
- "An endless array of outcomes can and will happen when trying to predict human performance"

### Scouts Beat PECOTA on Minor League Prospects — By 15%
- 2006 top-100 prospects: Baseball America (scouts) produced 630 wins. PECOTA produced 546 wins.
- **$336 million of value difference** — scouts' extra wins worth ~$4M each
- WHY: scouts have access to MORE information — radar gun velocity, stopwatch speed, mental makeup
- **"The fuel of any ranking system is information. More information means more fuel."**
- "The only way a purely stat-based list should beat a hybrid list is if the biases are so strong they overwhelm the benefit."

### But Scouts Have Biases Too
- Pre-Moneyball scouts were obsessed with aesthetics: "did he fill out his uniform the right way?"
- The Five Tools (power, average, speed, arm, range) are incomplete — missing plate discipline
- **"If something cannot easily be quantified, it does not matter" is the stathead's equivalent bias**
- Oakland's terrible defense cost them 8-10 wins/season because they didn't measure it
- The answer: COMBINE both approaches. "Collect as much information as possible, then be as rigorous and disciplined as possible when analyzing it." (Beane)

### The Mental Toolbox — What Stats Can't Measure (But Matters)
Sanders's five mental tools:
1. **Preparedness & Work Ethic** — daily discipline, pregame routines
2. **Concentration & Focus** — pitch-by-pitch attention
3. **Competitiveness & Self-Confidence** — overcoming self-doubt and failure
4. **Stress Management & Humility** — short memory after bad plays
5. **Adaptiveness & Learning Ability** — processing new information, adjusting approach

"Players who are successful at this game make round turns, not sharp turns. It's a controlled intensity."

### The Pedroia Lesson: Process > Narrative
- Scouts dismissed Pedroia: "not physically gifted," "short," "loopy swing"
- PECOTA ranked him 4th best prospect; Baseball America ranked him 77th
- After hitting .172 in April 2007, the Red Sox DIDN'T bench him because:
  - His swing-and-miss rate was only 8-9% (excellent)
  - "When you swing as hard as he does, there's no way you make that much contact and keep hitting .180"
  - They trusted the PROCESS indicators over the OUTCOME (.172 avg)
- Result: Rookie of the Year 2007, MVP 2008

### The Innovation Imperative
- PECOTA was best from 2003-2008, then other systems caught up
- "In the most competitive industries, the best forecasters must constantly innovate" (confirms R217)
- "It's easy to adopt a goal of 'exploit market inefficiencies.' But that doesn't give you a plan for how to find them."
- "New ideas are sometimes found in the most granular details where few others bother to look"
- **"Good innovators think very big AND very small. Rarely in the temperate latitudes where we spend 99% of our lives."**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) The best forecasting approach is hybrid: quantitative rigor + qualitative information. "The litmus test for whether you are a competent forecaster is if more information makes your predictions better." Our model should incorporate quantitative data (SIERA, wOBA, park factors) AND qualitative inputs (injury reports, lineup changes, weather, bullpen fatigue) — not one or the other. (2) Go upstream to root causes when separating signal from noise. Pitcher W-L is downstream noise. K rate is upstream signal. Hit rate is downstream noise. Swing-and-miss rate is upstream signal. Pedroia's .172 average was noise; his 8% swing-and-miss rate was signal. Always ask: what's the most upstream, least noisy metric? (3) Provide ranges, not point estimates. PECOTA's innovation was giving best/worst/most-likely scenarios. Our model should output probability distributions (via Poisson, R199), not single numbers. A projected 4.2 runs is less useful than "30% chance of 3 or fewer, 40% chance of 4-5, 30% chance of 6+." |
| NEW RULES | R223, R224, R225 |

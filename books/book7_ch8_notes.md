# Book 7: The Signal and the Noise
## Chapter 8: Less and Less and Less Wrong
### Author: Nate Silver

## Key Findings — Bayesian Thinking as the Foundation of All Prediction

### Voulgaris: How the Best Sports Bettor in the World Thinks
- Doesn't have "a system" — has a thousand LITTLE secrets, assembled one vector at a time
- Watches almost every NBA game. Hires assistants to chart defensive positioning on every play. Follows player Twitter feeds. Analyzes coach press conference language.
- **"Finding patterns is easy in any data-rich environment; that's what mediocre gamblers do. The key is determining whether the patterns represent noise or signal."**
- Forms HYPOTHESES first, then looks for data to confirm or deny them — not the reverse
- Gets about 57% of bets right — "It is just exceptionally difficult to do much better than that"
- Needs at least 54% to cover the vig + risk
- **"A small piece of information that improves his estimate from 53% to 56% can make all the difference"**

### Bayes's Theorem: The Formula
- P(A|B) = P(B|A) × P(A) / P(B)
- Or more practically: **Posterior = (Likelihood × Prior) / Evidence**
- Three inputs needed: (1) prior probability, (2) probability of evidence if hypothesis is true, (3) probability of evidence if hypothesis is false
- The prior represents your estimate BEFORE seeing new evidence
- Each new piece of evidence updates the posterior, which becomes the next prior

### The Underwear Problem — Bayesian Reasoning in Practice
- Strange underwear found. Prior probability of cheating: 4%. Probability of underwear if cheating: 50%. If not cheating: 5%.
- Posterior probability of cheating: **29%** — not 90%+ as gut instinct suggests
- **"When our priors are strong, they can be surprisingly resilient in the face of new evidence"**

### The Mammogram Problem — False Positives Dominate When Base Rates Are Low
- Breast cancer in women in 40s: 1.4%. Mammogram false positive rate: 10%. True positive rate: 75%.
- Positive mammogram → posterior probability of cancer: **only ~10%** (not 75%!)
- Why: base rate is so low that false positives vastly outnumber true positives
- **"Only 3% of Americans presented with this problem came up with the right answer"**
- This directly applies to betting: if the base rate of "real edge" is low (R212: most bettors are just guessing), a few winning bets don't prove skill

### Fisher vs Bayes — Why Frequentist Testing Is Flawed
- Fisher sought "objective" statistics free from researcher bias → developed significance testing
- Problem: it "keeps the researcher hermetically sealed off from the real world"
- Fisher's method "neither requires nor encourages us to think about the plausibility of our hypothesis"
- Result: "toads predict earthquakes" competes on a level playing field with "cigarettes cause cancer"
- **Fisher himself denied the cigarette-cancer link** — partly because he was paid by tobacco companies, partly because his own method didn't require considering plausibility
- "Arbitrary cutoffs devoid of context to determine what is significant" are "much too clumsy for gambling"

### The Bayesian Path: Less Wrong Over Time
- **"We can never achieve perfect objectivity. Instead, we can strive to be LESS subjective, LESS irrational, and LESS wrong."**
- Bayesian beliefs CONVERGE toward truth as more evidence is gathered — even from very different starting priors
- Three investors with 10%, 50%, 90% priors about a bull market: given enough data, ALL converge toward the correct answer
- **"Making predictions based on our beliefs is the best (and perhaps even the only) way to test ourselves"**

### Voulgaris's Scientific Method Applied to Betting
1. **Observe:** Cavaliers games frequently going over the total
2. **Hypothesize:** Ricky Davis is in a contract year, playing fast to improve stats
3. **Predict:** This will continue until end of season → future Cavaliers games will be high-scoring
4. **Test:** Place the bet
- **"The difference between what Voulgaris does and what a scientist might do is that he demarcates his predictions by placing bets on them"**
- Strong hypothesis → can bet aggressively with just 1-2 confirming games
- Weak/no hypothesis → need many more observations before acting (and might still be wrong)

### Big Data Makes False Positives WORSE, Not Better
- US government publishes 45,000 economic statistics → 1 BILLION possible two-variable combinations to test
- "The number of meaningful relationships is orders of magnitude smaller"
- **"There isn't any more truth in the world than there was before the Internet"**
- "Most of the data is just noise, as most of the universe is filled with empty space"
- Ioannidis: "Why Most Published Research Findings Are False" — Bayer Labs couldn't replicate 2/3 of positive findings

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Three rules: (1) Apply Bayesian reasoning to every model update: start with a prior (pre-season projection), update with new evidence (in-season performance), and the posterior becomes the next prior. NEVER start from scratch — always anchor to what we knew before. The smoothing formula P_est = (n/(n+K)) × P_team + (K/(n+K)) × P_league (R129) IS Bayesian updating in practice. (2) Form hypotheses BEFORE looking at data patterns. Voulgaris: "Finding patterns is easy; the key is determining whether they represent noise or signal." A pattern with a hypothesis (Ricky Davis is in a contract year) can be exploited after 1-2 games. A pattern without a hypothesis needs hundreds of games to verify and is probably noise. Our model should always ask: WHY would this edge exist? If we can't explain WHY, it's probably not real. (3) When base rates of real edge are low (and they are — R212), false positives dominate. A few winning bets don't prove skill, just as a positive mammogram doesn't prove cancer in a young woman. The base rate of "real betting skill" is ~1-2% of bettors (from Buchdahl's data). We need overwhelming evidence, not just a good month, to conclude our edge is real. |
| NEW RULES | R229, R230, R231 |

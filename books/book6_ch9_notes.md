# Book 6: Squares and Sharps, Suckers and Sharks
## Chapter 9: A Market for Lemons
### Author: Joseph Buchdahl

## Key Findings — Information Asymmetry, Scams, and Self-Deception

### The Lemons Market Framework
- Akerlof (Nobel Prize, 2001): when sellers know more than buyers, bad products drive out good
- "Where there's money, there's cheating" (George Sulimirski)
- **Two types of information asymmetry in betting advice:**
  1. **Deliberate:** seller knows his advice is worthless but sells it anyway (fraud)
  2. **Blind:** seller genuinely believes his lucky streak is skill (self-deception)
- "Blind information asymmetry is far more prevalent than the deliberate kind"

### How to Spot Betting Scams (Deliberate Lemons)
1. **Unverified performance records** — never trust them. "Any Asian handicap advisory service reporting win rates >65% should be assumed fraudulent"
2. **Check domain registration** — new domain + old claimed history = red flag
3. **Testimonials are worthless** — survivorship bias by definition (you never see bad ones), unchanged for years
4. **Compare advised prices to closing prices** — Netsportspicks claimed 10% yield over 10 years; when verified, closing prices showed ZERO market movement from their tips
5. **Check website traffic** — a genuinely profitable advisory with thousands of followers would show meaningful traffic
6. **The Wayback Machine** — compare current results to archived versions. Removed picks = hidden losses.
7. **"If someone is genuinely that good, why are they selling tips?"** — Voulgaris made his fortune WITHOUT selling advice

### Blind Information Asymmetry — The More Dangerous Kind
- Most tipsters genuinely believe they have skill — "an unwarranted self-serving overconfidence in their own abilities"
- "Live, Die, Repeat" cycle: launch service → regress to mean → disappear → relaunch under new name
- **Tipster networks (Betadvisor, etc.) rotate advertising to whichever tipster is currently hot** — pure survivorship bias
- Betadvisor full verified record (118 tipsters, 27,653 tips): 0.27% yield
- **Botprediction.com: 40,000 "prediction robots" that are literally just random number generators** — their performance matches the binomial distribution exactly. Zero predictive value.
- Armstrong's Seer-Sucker Theory: **"No matter how much evidence exists that seers do not exist, suckers will pay for the existence of seers"**

### The Netsportspicks Verification — A Case Study in Fraud Detection
- Claims: $300,000+ profit since 2005, ~10% yield on point spreads
- Verified for 1 month: average advised price 1.900, average closing price 1.887
- Price movement: <1%, statistically insignificant, normally distributed
- **"If a tipster appears to be so good for so long, why don't we see a trail of his activity in the market?"**
- Website traffic: "We don't have enough data to rank this website" (Alexa)
- Verification period result: -10.6% yield from 192 picks

### The Financial Parallel: LIBOR, Madoff, Land Scams
- LIBOR scandal: banks colluding to set interest rates = information asymmetry at industrial scale
- Madoff: $65B Ponzi scheme built on "consistently low-risk, high-return investments that seemed too good to be true"
- Jack's land banking: £140,000 lost to unregulated brokers selling worthless plots
- **Common thread: "if something seems too good to be true, it probably is"**

### Cooperation, Trust, and Transparency
- Properly functioning markets require: cooperation, trust, transparency (the opposite of lemons)
- When these break down (LIBOR, Madoff, tipster fraud), the market fails
- **"Capitalism is the inevitable end result of a system in which diverse and independent ideas are traded in a manner that produces socially desirable ends. When it fails, it does so not because the system is flawed but because its players are so."**

## Concrete Changes to Model

| | |
|---|---|
| CONCRETE CHANGE | Two rules: (1) Never buy betting advice. Armstrong's Seer-Sucker Theory: "No matter how much evidence exists that seers do not exist, suckers will pay for seers." If someone could genuinely pick winners at 10%+ yield, they'd be betting their own money, not selling tips. Our model IS our competitive advantage — never outsource the edge to a third party. Build it, verify it ourselves (R195-R197, R209-R213), and evolve it (R217). (2) Apply Buchdahl's fraud detection checklist to ANY external data source we use: verify against closing prices, check for survivorship bias, test for persistence, compare to random baselines. If a data source or methodology looks too good — run Botprediction's test: does its performance distribution differ from coin-flipping? If not, it's noise dressed as signal. |
| NEW RULES | R219, R220 |

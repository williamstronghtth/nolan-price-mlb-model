# RUN LINE MODEL — RULES FROM 7 BOOKS
## Compiled from 126 chapter notes, 79 relevant CONCRETE CHANGE rules


## 1. RUN SCORING FUNDAMENTALS

**[R69-R72]** `book1_ch10_notes.md`
IBB analysis is now formalized: use batter wOBA / teammate wOBA ratio with the minimum threshold table by game state. Most IBBs are wrong — managers over-walk, especially with 0-1 outs. "Pitching around" a hitter is ineffective — it only changes walk/K rates, not contact quality. For betting: teams that issue excessive IBBs (especially with 0 outs or advancing lead runner) are leaking runs. The teammate wOBA framework (weighting next 2-4 hitters by outs) is the correct way to evaluate IBB decisi

**[R73-R76]** `book1_ch11_notes.md`
Stolen base analysis is now game-state dependent with variable break-even rates. Teams that steal aggressively when behind by 2+ late are destroying value (break-even 75-90%). Teams that steal in tied late games are in the best risk/reward spot (break-even 60-63%). Runner on 1st with <2 outs = +14 wOBA for batter (defensive disruption) — factor into run expectancy. Disruptive/aggressive baserunners negate this advantage for the batter. SB attempt costs batter 22 wOBA points. Net: the stolen base

**[R77-R80]** `book1_ch12_notes.md`
Game theory is now a meta-framework layered on top of all strategic evaluations. No strategy (bunting, stealing, IBB, pitchout, pitch selection) can be evaluated in isolation — the opponent's response and equilibrium dynamics must be considered. The near-equilibrium state of most MLB strategies means that exploitable edges come from DEVIATIONS from equilibrium — managers who bunt too much/little, pitch out too much/little, or steal in wrong game states. The model must track manager tendencies as

**[R19 (wOBA primary), R20 (220 PA minimum), R21 (regress to similar), R22 (run environment context), R23 (win value ≠ run value), R24 (fade streaks edge), R25 (falsification conditions)]** `book1_ch1_notes.md`
Primary offensive metric is now wOBA (not OPS/AVG). All player evaluations require regression to mean of similar players. Minimum 220 PA for reliable batter data. Run environment context mandatory. Win values replace raw run values for game-state analysis. Actionable edge: fade public narrative on hot/cold streaks when market prices small-sample noise. Falsification conditions documented for when regression rules break down.

**[R26-R30]** `book1_ch2_notes.md`
Batter streak narratives are now confirmed noise — ignore them entirely in model. Pitcher hot streaks ARE real signal for starters (11 wOBA pts, ~0.3 ERA for 4+ starts). Cold pitcher streaks only matter if there's an injury/health concern; healthy cold pitchers revert to mean. Model now treats batter and pitcher streaks asymmetrically. New actionable edges: fade "hot lineups," back hot starters, and buy low on healthy cold pitchers.

**[R37-R41]** `book1_ch4_notes.md`
"Clutch" narratives are now formally dead in the model. Clutch skill is real but unmeasurably small (6 wOBA pts SD, requires 7,600 PA to regress). Best overall hitter = best clutch hitter, always. Closer role should go to best reliever regardless of "clutch reputation." Pinch hitter substitutions carry a 34-point wOBA penalty — must clear a high bar to justify. Market likely overvalues "clutch" closers and "clutch" hitters — fade these narratives.

**[R48-R53]** `book1_ch6_notes.md`
Platoon analysis is now formally split between hitters (assume average splits unless 1000+ PA data) and pitchers (measure after 450-700 PA — pitch type is a strong predictor). The .044 wOBA platoon swing is a mandatory input for every game evaluation — must know lineup L/R composition vs starter handedness AND pitcher pitch-type profile for platoon-split estimation. Teams that platoon effectively gain ~1 win/season per platoon position. Closers with large platoon splits facing dangerous opposite

**[R54-R59]** `book1_ch7_notes.md`
Times Through Order (TTO) is now a primary model variable: 8-point wOBA degradation per trip through the lineup. This directly affects totals betting — 3rd time through the order = hitter advantage, lean overs if starter stays in. Getting hammered early = real signal that pitcher is off (especially inexperienced pitchers) — adjust in-game expectations. Reliever ERA must be adjusted by +0.80 to compare to starters. Pitch count is removed as a primary fatigue indicator; TTO replaces it. Days of re

**[R65-R68]** `book1_ch9_notes.md`
Sacrifice bunt analysis is far more nuanced than "bunts are bad." In low run environments, bunting by weak hitters IS correct. The key variables are: (1) run environment, (2) defensive alignment expectation, (3) batter speed and bunting proficiency, (4) on-deck hitter profile. For betting: teams that over-bunt in high-scoring environments or under-bunt in low-scoring environments are misplaying. Pitcher bunting with runners on 1st & 3rd and 1 out is one of the worst strategies in baseball — wort

**[R81-R82]** `book2_ch1-1_notes.md`
RBI is formally excluded as a player evaluation metric in the model. VORP/EqA/wOBA are confirmed as the correct offensive measures (reinforcing R19 from Book 1). Strikeouts are confirmed as neutral compared to other outs (reinforcing R45). OBP is confirmed as the most important traditional stat — directly tied to avoiding outs. All player evaluations must be park and era-adjusted. When the market (odds, props, narratives) values a player based on RBI totals, that's a mispricing signal.

**[R94]** `book2_ch4-1_notes.md`
Baserunning value ceiling confirmed: ~1 win/year max between best and worst runners. The model should weight baserunning as a minor factor — far below pitching, hitting, and defense. SB value is game-state dependent (reinforces R75): late innings of close games = highest value, trailing by 2+ = worst time to steal. Extra bases on hits are more valuable than stolen bases — track team baserunning efficiency (EqBR) as a minor model input. GIDP avoidance is mostly luck — don't model individual DP ra

**[R97]** `book2_ch5-1_notes.md`
Replacement level is now the baseline for all player valuation in the model — NOT average. VORP (10 VORP ≈ 1 win) is a primary evaluation metric alongside wOBA. When evaluating a team's roster strength, compare each player to replacement level at their position, not to league average. The middle of the market is systematically overvalued — teams that overspend on mediocre players ($5-10M range) are weaker than their payroll suggests. Teams that find replacement-level-plus talent cheaply have a s

**[None (background context)]** `book2_ch9-1_notes.md`
Steroid effects cannot be isolated statistically from environmental factors — don't model them as a separate variable. The decline in offense post-testing is consistent with some steroid effect, but park/ball/strike-zone changes explain most of the era-to-era variation. For our model: use current-era baselines for all projections and don't try to "steroid-adjust" historical data. Individual Power Spikes are normal throughout baseball history — don't assume PED use from stats alone.

**[R106]** `book3_ch1_notes.md`
The data infrastructure for our model is now mapped: Lahman (season-level), Retrosheet game logs (game-level), Retrosheet events (PA-level), PITCHf/x (pitch-level). All freely available. The play-by-play data is where our run expectancy matrices, win probability tables, and leverage calculations come from — this is the computational foundation for Rules R19-R23 (run values), R54 (TTO), R60 (leverage), R95 (Win Expectancy). The model can be built entirely on free, public data. Park factors are pr

**[R108]** `book3_ch3_notes.md`
OBP and SLG are confirmed as two INDEPENDENT dimensions of hitting — both must be evaluated, and OBP is underweighted in raw OPS (should be ~1.8× SLG). This reinforces R19 (wOBA > OPS) because wOBA properly weights OBP's higher importance. Visualization before modeling is a mandatory analytical step — if a pattern isn't visible in a clean plot, don't bet on it. Era-adjusted metrics are essential because raw stat distributions shift dramatically across eras (K/BB ratio trend).

**[R109, R110, R111]** `book3_ch4_notes.md`
Three major additions: (1) The Pythagorean formula (Wpct = R^k / (R^k + RA^k), k≈1.9) is now the primary team-level projection tool — superior to linear models at all ranges. (2) Pythagorean residuals are a regression signal: teams significantly over/underperforming their Pythagorean record will regress toward expected wins. Overperformers are sell signals; underperformers are buy signals. (3) The incremental runs-per-win varies by run environment: ~7 in low-scoring, ~10 in average, ~12 in high-

**[R112, R113, R114]** `book3_ch5_notes.md`
Three critical additions: (1) The Run Expectancy matrix is now formally documented with 2011 values — this is the computational engine behind run values, play values, and wOBA weights. It is stable across recent eras (2002 ≈ 2011), confirming our RE-based rules are durable. (2) The actual HR/single run value ratio is 3.15, NOT 4.0 — slugging percentage's 1/2/3/4 weighting is wrong. wOBA's empirical weights are correct because they derive from actual RE changes. (3) Player opportunity (Runs.Start

**[R162, R163]** `book4_ch13_notes.md`
Two rules: (1) After ~40 games, begin blending in-season Pythagorean performance (cluster-luck-adjusted) with pre-season projections. By midseason, weight shifts toward current-year data. Never use raw W-L record — always use adjusted Pythagorean from actual RS/RA. (2) Oddsmakers are systematically slow to adjust for multi-player injury situations — this is a persistent, exploitable edge. When a team loses 2+ lineup regulars simultaneously, the model should project a larger win-total drop than t

**[R168]** `book4_ch18_notes.md`
Build early-season cushion as both financial AND psychological capital for inevitable drawdowns. April-May's +21.87% wasn't just profit — it was the survival fund for June-July's -12.15% drawdown. When the drawdown hits, VERIFY the thesis with data (check Pythagorean, cluster luck, individual player performance) rather than relying on gut conviction. If the data confirms the thesis → stay the course. If the data contradicts → update. The Twins' 239-239 RS/RA with a .600 record was mathematical p

**[R142, R143]** `book4_ch2_notes.md`
Cluster luck — the random clustering of hits with runners on base — is now a formally quantified, exploitable betting edge. Compute expected runs from OBP/SLG/ISO regression, compare to actual runs scored, and the residual is cluster luck. Positive cluster luck = team scored more than their hitting stats justified = will regress downward next year. Negative cluster luck = scored less = will regress upward. This is the OFFENSIVE equivalent of Pythagorean residuals (R110) and is directly bettable:

**[R144, R145]** `book4_ch3_notes.md`
The complete framework is now documented: (1) Compute cluster luck for offense AND pitching separately using OBP/SLG/ISO regression. (2) Adjust runs scored and runs allowed by removing cluster luck. (3) Apply Pythagorean formula (exponent 1.83) to adjusted RS/RA to get true-talent win total. (4) Compare true-talent wins to Vegas season win totals → the difference is the betting edge. The ±4 win threshold from Pythagorean is the actionable signal (R110 refined). Cluster luck is zero-sum across ML

**[R146, R147, R148]** `book4_ch4_notes.md`
Three additions: (1) Bullpen WAR should be projected at league average, not prior-year team performance — bullpen performance is mean-reverting and mimics randomness. Teams with elite 2024 bullpens will regress in 2025; teams with bad bullpens will improve. Don't pay a premium for "good bullpen" in preseason projections. (2) The model assembly process: adjusted prior-year standings + PECOTA batting changes + PECOTA pitching changes + bullpen-to-league-average = projected RS/RA → Pythagorean → pr

**[R199, R200]** `book5_ch9_notes.md`
Two rules: (1) Use the Poisson distribution to evaluate MLB totals and player props. Given our model's projected runs scored per team, Poisson gives exact probabilities for over/under any total. This is more precise than simply comparing projected total to the posted line — it accounts for the full distribution of outcomes, including pushes. (2) Props comparing two counting variables ("which team scores more runs," "pitcher strikeouts vs opponent hits") use the joint Poisson framework from Appen

**[R223, R224, R225]** `book7_ch3_notes.md`
Three rules: (1) The best forecasting approach is hybrid: quantitative rigor + qualitative information. "The litmus test for whether you are a competent forecaster is if more information makes your predictions better." Our model should incorporate quantitative data (SIERA, wOBA, park factors) AND qualitative inputs (injury reports, lineup changes, weather, bullpen fatigue) — not one or the other. (2) Go upstream to root causes when separating signal from noise. Pitcher W-L is downstream noise. K

**[R226, R227, R228]** `book7_ch5_notes.md`
Three rules: (1) Prefer simple models with well-understood theoretical foundations over complex models that fit historical noise better. Gutenberg-Richter (straight line) beat every complex earthquake model. In our model: the Pythagorean formula (simple, theory-grounded) should be preferred over complex multi-variable models that "explain" more historical variance but may be fitting noise. If a model addition improves in-sample fit but doesn't improve out-of-sample prediction, it's overfitting —


## 2. PITCHING & MARGIN

**[R42-R47]** `book1_ch5_notes.md`
Lineup construction now has formal rules for evaluation: 3 best hitters at #1/#2/#4, NOT #3. When analyzing team run expectancy, check if lineup is optimally constructed — suboptimal lineups leak 10-15 runs/season. Stolen base break-even rates added as hard thresholds for game modeling (73-74% from 1B, 83% from 2B with 2 outs). Strikeouts removed as a lineup construction variable. NL pitcher-batting-8th theory incorporated. DP-prone hitters at leadoff in NL = hidden value.

**[R60-R64]** `book1_ch8_notes.md`
Leverage is now a formal model input for bullpen evaluation. Teams that deploy their best reliever by save situations (9th, 3-run lead) instead of leverage situations (8th, 1-2 run lead) are leaving ~1 win/season on the table. The "closer" role as currently constructed is suboptimal — teams that use leverage-based bullpen management have a structural edge. For totals/spreads: evaluate how well a team deploys its bullpen in high-leverage spots, not just how good the closer's ERA is. Back-to-back 

**[R83]** `book2_ch1-2_notes.md`
Clutch hitting analysis deepened: 10% skill / 90% luck (R² = .10), reinforcing R37 from Book 1 but with more precise quantification. The 2% clutch skill that exists correlates with plate discipline (walk rate, K rate) — another reason our model should heavily weight OBP. WinEx framework is the correct way to evaluate player contribution (not counting stats). Famous "clutch hitters" (Jeter, Jackson, Perez) are mostly myth — their clutch ratings are zero or negative. When the market prices a playe

**[R84]** `book2_ch1-3_notes.md`
Lineup protection is confirmed dead as a model input — no performance effect from who bats behind whom (reinforces R71's finding that "pitching around" doesn't change contact quality). OBP confirmed as ~2x more important than SLG for lineup optimization (reinforces R42). Maximum lineup optimization value: ~10 runs/1 win per season from conventional → optimal. This means lineup construction is a minor factor in game-level modeling — pitcher matchups, platoon effects, and bullpen deployment all ma

**[R85-R87]** `book2_ch2-1_notes.md`
Pitcher evaluation hierarchy is now formalized: K rate, BB rate, GB% are the primary inputs (year-to-year correlation .726-.807). ERA is a Tier 3 metric (.380 correlation) — use only as a rough reference, never as primary evaluation. W-L record is nearly useless (.204). BABIP for pitchers is mostly noise (.272) — when a pitcher's BABIP is extreme (high or low), expect regression. DIPS/PERA are the correct pitcher evaluation tools. When the market prices a pitcher based on ERA or W-L record, espe

**[R88]** `book2_ch2-2_notes.md`
Leverage-based closer deployment is now quantified: average team leaves 1.6 wins/season on the table (max 4.54 wins) by using save-based vs leverage-based strategy. This directly reinforces R60-R63 from Book 1 with precise numbers. The 2.32/1.66 Leverage thresholds give us a concrete framework for evaluating whether a team is deploying its bullpen optimally. Teams with analytics-driven bullpen usage (leverage-based) have a structural 1-2 win advantage over traditional save-based teams — this is 

**[R98]** `book2_ch5-2_notes.md`
The playoff sweet spot (86-93 wins) is now a model input: teams in this range rationally overspend and have outsized incentive to win each marginal game. A win near the sweet spot is worth ~$3.5M vs ~$600K for teams far from contention. For betting: teams in the sweet spot late in the season may push harder (aggressive bullpen use, less rest for starters, trades for rentals) — this creates predictable behavioral patterns. The free-agent market systematically overpays (Winner's Curse) — teams tha

**[R99]** `book2_ch5-3_notes.md`
Walk-year effect is real (~9.4% WARP spike) and must be discounted when projecting free-agent acquisitions going forward. For betting: teams that just signed a player based on a walk-year spike should be evaluated using his pre-walk-year baseline, not his inflated walk-year stats. The model should apply regression to walk-year performances when projecting the next season. Combined with R20-R21 (regression to mean) and R98 (Winner's Curse), this creates a comprehensive framework for evaluating ro

**[R102]** `book2_ch7-3_notes.md`
Player aging is not uniform — different skill profiles age at different rates. "Old player's skills" (power + walks, low speed, low avg) decline ~20% faster than diversified players after age 26. For season projections: apply skill-profile-appropriate aging curves, not generic ones. Free agents with "old player's skills" profiles are higher bust risk on multi-year deals (reinforces R99 on walk-year effect). Players with diverse skill sets (avg + eye + some speed + some power) are safer long-term

**[R104-R105]** `book2_ch9-3_notes.md`
Playoff success has a partially predictable component: closer quality (WXRL), pitcher K rate, and team defense (FRAA). Top-10 composite teams won 8 of 10 World Series; bottom-10 won zero. For postseason betting: weight these three factors heavily over regular-season record, "momentum," or narrative. But acknowledge that 89% of playoff outcomes are luck/noise — bet conservatively in the postseason, smaller sizes. Teams with elite closers + K pitching + defense are the best playoff bets. Teams wit

**[R175, R176, R177, R178]** `book4_ch21_notes_deep.md`
Four rules from this chapter: (1) SIERA is the primary pitcher evaluation tool — superior to ERA, FIP, xFIP. It measures skills (K, BB, HR, GB%) plus their INTERACTIONS. Phase from 100% pre-season projections to 100% in-season SIERA by August (consider July). (2) The biggest betting edge comes from MID-ROTATION starters whose SIERA diverges from their ERA, not from aces (already accurately priced). Target the Arroyos, not the Verlanders. (3) SIERA enables TWO-DIRECTIONAL exploitation: bet AGAINS

**[R156]** `book4_ch8_notes.md`
The supreme rule of the model: NEVER make a bet that imperils your ability to bet tomorrow. This overrides everything — even a 14% edge doesn't justify a bet size that risks the fund's future. The Lehman Brothers lesson: profitable operations were destroyed by ONE reckless bet that risked the entire enterprise. At 30-to-1 leverage, a 3% drawdown = insolvency. Applied to our model: size every bet so that even a worst-case losing streak (20+ consecutive losses) cannot destroy the bankroll. The edg

**[R169, R170, R171]** `book4_part3_notes.md`
Three critical rules from Part 3: (1) SIERA is the primary pitcher evaluation metric for betting — it predicts future ERA better than ERA, FIP, or xFIP. Phase from pre-season projections to in-season SIERA monthly, reaching 100% SIERA by August. (2) Cluster luck analysis applies to playoff teams too — strip cluster luck and adjust for healthy playoff rosters vs injured regular-season rosters before pricing any postseason series. The market overvalues popular teams in October. (3) The final proof


## 3. PARK & WEATHER

**[R91]** `book2_ch3-1_notes.md`
BABIP fate breakdown is now quantified: 44% luck, 28% pitcher, 17% defense, 11% park. This reinforces R86 with precise numbers and adds defense/park as additional BABIP factors. The DIPS ERA carryover data (50% top-10 retention vs 10% for wins) provides the strongest evidence yet that DIPS-based evaluation is superior for pitcher projection. For our model: when evaluating a pitcher's true quality for upcoming games, use DIPS ERA (or component rates K/BB/HR/GB%) as the primary input. ERA and W-L 

**[R135, R136, R137]** `book3_ch11_notes.md`
Three rules: (1) Park factors must be computed per event type (HR, 2B, 3B, BB, etc.), not as a single overall number — Fenway's double factor ≠ its HR factor. Every player stat in the model must be park-adjusted using event-specific PFs. (2) Park effects change over time (Coors humidor reduced the effect by 50%+) — use recent multi-year PFs, not historical ones. Update annually. (3) Handedness-specific park factors are more precise than overall PFs — LHB and RHB are affected differently by asymm

**[R166]** `book4_ch16_notes.md`
Treat the daily slate of baseball bets as a PORTFOLIO with correlation structure, not as independent bets. Teams in the same division play each other — betting against 4 of 5 NL East teams is synthetically long the 5th. Multiple bets on the same day share exposure to weather, umpire crew, and league-wide factors. Understanding these correlations is essential for proper risk management. Additionally: gambling with edge + discipline = trading (our model). Gambling without edge = entertainment. Nev

**[R198]** `book5_ch8_notes.md`
One rule: Correlated parlays (side + total on the same game) can be positive EV when a single variable drives both outcomes. In MLB: elite SP starts correlate team win + under; bad SP starts correlate opponent win + over. Weather correlates unders across multiple games. If both legs have individual positive EV AND they're correlated, the parlay amplifies our edge. Use sparingly (2-3 team max), standard payoff terms only (13:5 or better for 2-team), and never as a core strategy — straight bets re


## 4. DISTRIBUTIONS & MATH

**[R103]** `book2_ch8-1_notes.md`
Team balance between pitching and hitting is now a model input. Imbalanced teams (>50% or <33% of payroll/talent to pitching) are historically weaker than balanced teams, even if their total talent level is similar. The sweet spot is ~42% pitching / 58% hitting. When evaluating a team's season projection, check the balance: a team with elite pitching but below-average offense (or vice versa) should be projected more conservatively than a balanced team with the same total VORP/WAR. Run prevention

**[R126, R127, R128]** `book3_ch9_notes.md`
Three rules: (1) The Markov chain model produces run distributions from transition probabilities — this IS the computational engine for run expectancy, and it works (simulation matches actual within 0.02 runs for most states). Team-specific transitions can be computed but MUST be smoothed toward league average (Bayesian shrinkage). (2) The Bradley-Terry/log5 model for game win probabilities: P(A wins) = exp(T_A)/(exp(T_A)+exp(T_B)). With σ=0.20, even the best team wins only ~60% of games. Averag

**[R159]** `book4_ch10_notes.md`
Process over outcome: a correct bet can lose (Kershaw game: model was right about the edge, game result was wrong). Over thousands of games, correct process produces profit regardless of individual outcomes. When a well-reasoned bet loses, evaluate the PROCESS not the result. Did the model correctly identify the edge? If yes, the loss is acceptable variance. If no, fix the process. This is R5 (CLV as true measure of edge) in practice — if you had the right side of the closing line, you had edge,

**[R165]** `book4_ch15_notes.md`
When the model identifies a team as significantly mispriced (like the 2011 Twins), maintain conviction through short-term adverse results IF the underlying thesis remains intact. The Twins' injuries hadn't healed. The lineup was still full of bench players. The thesis was unchanged. June's 17-9 run was the exact small-sample variance that R127 (average teams regularly win 70-90 games from luck alone) predicts. The model was right and early — not wrong. Track the THESIS, not the recent results. I

**[R172, R173, R174]** `book4_ch19_notes.md`
Three rules extracted from nine examples: (1) "You're not trying to win the most bets — you're trying to maximize return." A 45% win rate at +150 beats 55% at -200. The right metric is total return, not win percentage. Never judge the model by W-L record alone. (2) Don't skip small-edge bets — they compound over 2,430 games. The 10 bps tier produced +5.58% return on 835 bets. Refusing thin-margin bets because the edge "isn't big enough" is the NASDAQ-spreads error. (3) Errors distort ERA. Use RA

**[R154, R155]** `book4_ch7_notes.md`
Two rules: (1) Bet underdogs you expect to LOSE when the payout exceeds true odds — this is the options-trader mindset. The Orioles at +165 with 45.76% model probability = 8.02% edge, even though you expect them to lose. Restricting bets to teams you expect to win leaves enormous positive-EV underdog opportunities on the table. (2) All bet sizes must be expressed as a percentage of total bankroll, proportional to edge size. Never bet a fixed dollar amount. Larger edge = larger percentage. This e

**[R179, R180, R181]** `book5_ch1_notes.md`
Three operational rules: (1) Line shopping across 12+ sportsbooks adds ~2% expected value to every bet — this is free edge that requires zero model improvement. At scale, 2% on total action is significant. (2) Always bet baseball with "listed pitchers" (the default), NEVER "action" — our entire model edge is built on the SP adjustment, so a pitcher scratch should void the bet, not adjust it. (3) At scale, large bets move lines. Plan for multiple sportsbook accounts from the start to avoid moving


## 5. PLATOON & SPLITS

**[R31-R36]** `book1_ch3_notes.md`
Batter/pitcher matchup history is now formally excluded from the model — it's noise. Handedness platoon (+40 pts) is a confirmed input for every game evaluation. GB/FB platoon (+32 pts) added as a NEW and underexploited edge — the market likely underweights this because managers don't use it. "Good pitching beats good hitting" narrative is dead — interactions are symmetric, model treats them as such. Pitcher-batter matchup narratives in media are now a fade signal.

**[None (methodology chapter)]** `book3_ch2_notes.md`
The split-apply-combine analytical workflow is the computational foundation for every context-dependent analysis in our model. FIP formula is now formally documented: (13×HR + 3×BB - 2×K) / IP. All derived statistics must be computed from raw count data — the raw data is neutral, the analysis is the edge. Merging across data sources (Lahman + Retrosheet + PITCHf/x) via player IDs enables the multi-granularity analysis that produces our model's insights. No new betting rules, but the methodology 

**[R115, R116, R117]** `book3_ch6_notes.md`
Three additions: (1) Velocity tracking within a game is a better fatigue indicator than raw pitch count — some elite pitchers gain velocity as the game progresses, contradicting linear fatigue assumptions. Use PITCHf/x/StatCast velocity trends, not just pitch count, when assessing in-game pitcher fatigue. (2) Fastball-changeup velocity differential is a measurable deception metric — greater gap = more effective changeup. This connects to pitcher evaluation (R85-R87) and pitch-type platoon analys

**[R206, R207, R208]** `book6_ch4_notes.md`
Three rules: (1) Loss aversion makes us risk-seeking when behind — the exact opposite of optimal strategy. When the fund is in a drawdown, our biological response is to take BIGGER risks to get back to even. This is R164 (never play to tie) grounded in neuroscience. The rules-based sizing system must be STRICTLY maintained during drawdowns — no manual overrides to "get back to even." (2) Overconfidence → over-betting. Male traders who trade most frequently earn the least. Betting MORE games is n

**[R212, R213]** `book6_ch6_notes.md`
Two rules: (1) The default assumption must be that our model has NO edge until proven otherwise. Pyckio's million-bet dataset shows 99.2% of performance variation is luck. The burden of proof is on US to demonstrate we're in the 0.8%, not on the data to prove we aren't. Track t-scores monthly (R209) — if after 500+ bets our t-score isn't above 2.0, we must seriously consider that we're throwing darts. (2) Performance persistence is the ultimate test of skill. Split our betting record in half and


## 6. LINEUP & POWER

**[R93]** `book2_ch3-3_notes.md`
Catcher "game-calling" and "pitcher handling" is removed as a model input — no repeatable statistical evidence it affects pitcher performance. The only measurable catcher defensive skill is controlling the running game. When the market or narrative overvalues a "veteran catcher" for his pitcher-handling ability (at the cost of offense), that team is likely overpaying. CAVEAT: Modern pitch-framing data (post-2010 StatCast era) may change this conclusion — framing has since been shown to be a real

**[R149, R150, R151]** `book4_ch5_notes.md`
Three rules: (1) Use Log5 to convert season win percentages to single-game win probabilities: P(A) = (PA×(1-PB)) / ((PA×(1-PB)) + (PB×(1-PA))). Verified against 360 real games — accurate within 1.5-3.5%. (2) Three mandatory daily adjustments before every bet: lineup changes (WAR-based), starting pitcher (WAR-based), and home field (+8% flat). The starting pitcher adjustment is the largest single-game variable. Skip any of these and you're leaving edge on the table. (3) Home field advantage is a 

**[R191, R192, R193]** `book5_ch5_notes.md`
Three rules: (1) Sportsbooks intentionally shade lines toward the popular side — the market is NOT efficient, it's biased. This creates persistent value on unpopular teams, especially when public money is heavy on favorites. Underdogs are systematically better value than favorites because the line is set to extract maximum margin from squares, not to be accurate. (2) Bet early when you find edge — sharps bet early and move lines. By game time, the sharp edge is priced out. Our daily lineup/SP ad

**[R202, R203, R204]** `book6_ch2_notes.md`
Three rules: (1) Regression to the mean is a TENDENCY, not a force. Our cluster luck regression (R142-R143) identifies teams that TEND to regress, but some won't — never treat regression as certainty. Size bets accordingly. (2) We're playing people, not odds. Our edge comes less from knowing "true" probabilities and more from understanding how the crowd (squares) misprices the market. The line reflects crowd psychology. Sportsbook shading (R191), fan money (R194), and public bias toward favorite


## 7. MARKET & EDGE

**[R101]** `book2_ch7-2_notes.md`
Minor league stats must be translated (DTs/MLEs) before evaluating call-ups and rookies. Raw MiLB stats are as misleading as raw ERA for pitchers. Hot minor league streaks leading to call-ups = regression trap (reinforces R20-R21 on regression and small samples). Age-context is critical: young players at high levels are more valuable prospects than older players with better raw stats. For betting: when a team calls up a "hot" prospect mid-season, project using translated stats, not the raw numbe

**[R118, R119, R120]** `book3_ch7_notes.md`
Three critical rules: (1) First-pitch strike vs ball = 0.075 run difference — pitchers who consistently get ahead have a massive, quantifiable advantage. Track first-pitch strike% as a pitcher evaluation metric. (2) Pitch selection becomes highly predictable by count — at 3-0/3-1, expect 78-81% fastball. At 0-2/1-2, expect only 27-28% fastball. This connects to game theory (R77-R80) and is exploitable for matchup analysis. (3) Umpires systematically adjust their strike zone by count — expanding 

**[R201]** `book6_ch1_notes.md`
The evolved human tendency to find patterns in randomness is the #1 cognitive threat to our model. We are WIRED to see causation where only correlation (or pure noise) exists. Every "angle" we discover, every "trend" we identify, every "system" we build must be tested against this default assumption: IS THIS REAL, OR IS MY BRAIN FINDING PATTERNS IN NOISE? This connects to R195 (never test on training data), R196 (require 1:1000 significance), R197 (growing significance test), and R132 (streaks a

**[R209, R210, R211]** `book6_ch5_notes.md`
Three rules: (1) Use the t-test as our primary statistical validation tool. t ≈ (yield) × √n / √(odds - yield²). Track t-score monthly. A t-score > 2.0 (p < 0.025) after 500+ bets is meaningful evidence of skill. Below that, we can't distinguish ourselves from luck. (2) Closing Line Value is the ULTIMATE skill measure — track whether our bet prices are consistently shorter at close. If we beat the close >50% of the time AND our average closing advantage exceeds the margin, we have demonstrable s


## 8. OTHER RELEVANT RULES

**[R89-R90]** `book2_ch2-3_notes.md`
Rest days (3 vs 4) confirmed as NOT a significant performance factor — reinforces R56 from Book 1 but with much larger sample. Pitch count / fatigue is the real risk, not rest days. PAP risk categories provide concrete thresholds for evaluating pitcher workload risk. Teams running 4-man rotations (if managed well) gain ~2 wins. For game-level modeling: a pitcher on 3-day rest is NOT a downgrade — the market may misprice this. A pitcher coming off a 130+ pitch outing IS a legitimate concern (4%+ 

**[R92]** `book2_ch3-2_notes.md`
Team defense is now a formal model input separate from pitching. A bad defensive player at a key position (SS, CF, 2B) can cost 15-20 runs/year (~1.5-2 wins). Use Fielding Runs (FR) or similar range-based metrics, NOT errors or fielding percentage. The defensive spectrum provides run-value estimates for position changes. When evaluating a pitcher's ERA, always consider the quality of the defense behind him (connects to R91: 17% of BABIP = defense). Teams with elite defensive CF/SS have a structu

**[R95]** `book2_ch4-2_notes.md`
Win Expectancy is now confirmed as the definitive framework for evaluating in-game strategy — superior to both run expectancy and scoring probability. Sacrifice from 1st to 2nd ALWAYS decreases WE (reinforces R65-R68). ORVY framework: down by 2+ = play for big inning, down by 1 or leading = 1-run strategy has value, BUT sacrificing is not the way to achieve it. When we see teams sacrifice when trailing by 1 (the most common scenario), that's the WORST time to do it. The threshold tables give us 

**[R96]** `book2_ch4-3_notes.md`
Manager quality is removed as a significant model input. No measurable, repeatable managerial skill has been found across 6 different analytical approaches (R² ranges from 0.001 to 0.030). The only quantifiable managerial effect is NEGATIVE: over-use of 1-run strategies (bunts/SBs/IBBs) costs even the best managers ~1 win/year. For our model: evaluate ROSTER TALENT, not manager reputation. When the market adjusts lines for "good manager" or "bad manager," that's likely noise unless tied to speci

**[R132, R133, R134]** `book3_ch10_notes.md`
Three rules: (1) Most hitting streaks and slumps are random — the clumpiness test proves it. Suzuki's "streaky" 2011 was entirely consistent with random coin-flipping. Don't bet on streaks continuing or slumps ending unless you have evidence of a REAL change (injury, mechanical change, etc.). (2) Every season, multiple players will have 25-35 AB hitless streaks from pure chance — this is mathematically guaranteed. When the market overreacts to a slump, that's a buy signal if the player's fundame

**[R123, R124, R125]** `book3_ch8_notes.md`
Three rules: (1) Career trajectories are modeled as quadratic curves with three interpretable parameters (level, peak age, curvature). Peak age averages ~29 in the modern era. Players with long careers peak later (~30) vs short careers (~27). (2) Trajectory curvature (rate of decline) varies dramatically between players and is predictable from skill profile — diverse skills = slower decline (low curvature), one-dimensional = rapid decline (high curvature). This is the quantitative implementation

**[R160]** `book4_ch11_notes.md`
Decompose model performance into individual skill components — don't just track overall P&L. Are we making money because our team projections are accurate? Because our SP adjustments are sharp? Because our bet sizing is efficient? Or because we got lucky on a few big bets? Just as a PM's stock-picking skill and market-timing skill must be measured separately, our model's components must be evaluated independently. If one component is destroying value (like the PM's market exposure), restrict or 

**[R164]** `book4_ch14_notes.md`
Never "play to tie" — don't reduce exposure or change strategy because you're behind. Win probability analysis proves that strategies aimed at reducing deficits (bunting when down 2 in the 8th) DESTROY win probability vs strategies aimed at taking the lead. Applied to betting: during drawdowns, maintain the same process and sizing schedule. The percentage-based system (R155, R157) already auto-reduces bet sizes when the bankroll shrinks — don't layer additional conservatism on top of that. Emoti

**[R167]** `book4_ch17_notes.md`
Acknowledge emotional attachments to teams — they're real and they make baseball worth caring about. But NEVER let them enter the model. Bet for and against your favorite team exactly as the model dictates. If you can't bet against your team without emotional interference, exclude those games entirely (like the friend's "never bet against the Cardinals" rule). Better to skip a game than to let fandom corrupt the model's output. This is R7/R8 elevated to an operational principle: know your emotio

**[R152, R153]** `book4_ch6_notes.md`
Two critical operational rules: (1) Focus on baseball over all other sports — structurally superior market: aligned incentives, 37% of football/basketball juice, more precise modeling, 9.5x more games. The average baseball bet carries only 1.78% juice vs 4.76% for football — this alone dramatically increases the probability of long-term profitability. (2) The money line's juice DECREASES as favorites get bigger — larger favorites actually cost LESS in juice percentage. This means betting on big 

**[R182, R183, R184, R185]** `book5_ch2_notes.md`
Four rules: (1) Hold the WIN amount constant, not the bet amount — this automatically adjusts for favorites vs underdogs. At -160, bet $160 to win $100. At +125, bet $80 to win $100. (2) MinWin = 1.5-2.5% of bankroll with 5% MinEdge. At our $1,000 starting bankroll: MinWin = $15-$25. Scale larger-edge bets as (edge/MinEdge) × MinWin ÷ odds ratio. (3) Always DISCOUNT your calculated edge before sizing — the book's edge estimate is more likely to overstate than understate. If the model says 8% edg

**[R195, R196, R197]** `book5_ch7_notes.md`
Three rules: (1) Never validate the model using data that was used to build it. Build on historical data → test on a SEPARATE holdout set or live forward-testing. Any system that wasn't tested on fresh data is unproven. (2) Require 1:1000 rarity (not 2 standard errors) before concluding the model has real edge. At 55% win rate, this requires ~500 bets. At 60%, ~250 bets. Our first season (~2,000 bets) will provide sufficient sample IF the edge is real. (3) Track cumulative significance over time

**[R205]** `book6_ch3_notes.md`
The dopamine reward system makes us neurologically prone to: (1) feeling edge exists when it doesn't (near-miss effect), (2) betting more after wins because the anticipation high is addictive, (3) chasing losses because the brain treats gambling uncertainty itself as rewarding. Our rules-based system (MinEdge, sizing schedule, monthly attribution) exists specifically to override these biological impulses. When you FEEL like increasing bet size because you're on a hot streak — that's dopamine, no

**[R214, R215, R216]** `book6_ch7_notes.md`
Three rules: (1) Survivorship bias is the primary reason we overestimate how many sharps exist. The tipsters and fund managers we see are the LUCKY SURVIVORS. Our model must survive the same test: if performance regresses after "going live," the pre-live results were luck. Don't count unverified/backtested results — only track from the first real bet forward. (2) Use Pinnacle closing prices (or equivalent efficient market benchmark) as the "fair price" baseline. Bets where our price beats the cl

**[R217, R218]** `book6_ch8_notes.md`
Two rules: (1) Any edge we find will decay over time. "Every time you make a bet, you're educating the people taking the bets." Our model must continuously evolve — finding new inefficiencies, refining methods, adapting to changing markets. The model is never "done." Schedule quarterly reviews (R158) specifically to ask: "Is this edge still working? Has the market adapted?" If a previously profitable strategy flattens, it may not be bad luck — it may be that the market learned. (2) The Pareto le

**[R219, R220]** `book6_ch9_notes.md`
Two rules: (1) Never buy betting advice. Armstrong's Seer-Sucker Theory: "No matter how much evidence exists that seers do not exist, suckers will pay for seers." If someone could genuinely pick winners at 10%+ yield, they'd be betting their own money, not selling tips. Our model IS our competitive advantage — never outsource the edge to a third party. Build it, verify it ourselves (R195-R197, R209-R213), and evolve it (R217). (2) Apply Buchdahl's fraud detection checklist to ANY external data s

**[R232, R233]** `book7_ch11_notes.md`
Two rules: (1) Transaction costs and market friction are the invisible killers. A statistically significant pattern (p < 1 in 7 quintillion!) was unprofitable after 0.25% transaction costs, and the pattern later reversed entirely. Every edge we find must be evaluated AFTER juice/vig, not before. An edge that disappears after accounting for the ~2% baseball juice (R152) is not an edge — it's a mirage. (2) Consensus forecasts (closing lines) beat 99.5% of individual forecasters. The closing line I

**[R229, R230, R231]** `book7_ch8_notes.md`
Three rules: (1) Apply Bayesian reasoning to every model update: start with a prior (pre-season projection), update with new evidence (in-season performance), and the posterior becomes the next prior. NEVER start from scratch — always anchor to what we knew before. The smoothing formula P_est = (n/(n+K)) × P_team + (K/(n+K)) × P_league (R129) IS Bayesian updating in practice. (2) Form hypotheses BEFORE looking at data patterns. Voulgaris: "Finding patterns is easy; the key is determining whether

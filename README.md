# Nolan Price — MLB Betting Model

> ⚾ Rules-based MLB betting model for totals (O/U) and team spreads (run lines).
> Built on 11 books of sports betting theory, backtested across 4 MLB seasons.

## Overview

This is the production MLB betting model built by Nolan Price, analyst for The Hoover Home Team. The model focuses on:
- **Run Lines** (team spreads, ±1.5 runs)
- **Totals** (over/under runs)
- **Moneylines** (win/loss)

## Model Performance

### Run Lines v2 (Primary Model)
- **Win Rate:** 67.4%
- **ROI:** +100% over 4 years at 5% bankroll sizing
- **Sample:** ~391 bets/year (filtered, quality-gated)

### Monte Carlo Pre-Game Model
- Simulates each game 10,000+ times using SP quality, bullpen strength, lineup profiles
- Outputs win probability, projected total, confidence bands

## Repository Structure

```
/                   — Model documentation & rules
├── rules.md        — Master betting model rules
├── STRATEGY.md     — Full strategic framework
├── FOUNDATION_MODEL.md — Core model architecture
├── RUN_LINES_v1.md — Run Lines v1 spec
├── RUN_LINES_v2.md — Run Lines v2 spec (current)
├── MONEYLINE_MODEL_v2.md — ML v2 spec
├── CALIBRATION.md  — Calibration protocol
├── BANKROLL.md     — Bankroll management rules
└── production/     — Live production scripts
    ├── engine.py       — Core scoring engine
    ├── run_mc_pregame.py — Monte Carlo pre-game runner
    ├── sp_matchup_score.py — Starter pitcher scorer
    ├── auto_score_results.py — Auto-grader (previous day results)
    ├── scrape_odds_api.py — Odds scraper
    └── ...
```

## Setup

```bash
# Clone the repo
git clone https://github.com/williamstronghtth/nolan-price-mlb-model.git
cd nolan-price-mlb-model

# Install dependencies
pip install requests numpy scikit-learn

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys

# Run the pre-game model
python3 production/run_mc_pregame.py
```

## Key Rules (Summary)

See `rules.md` for the full model. Top-level principles:
1. **Edge ≥ 1.5%** to qualify for a run line bet
2. **No September bets** — rosters expand, model breaks down
3. **No high-altitude parks** (Coors, Chase) — park factor overrides model
4. **SP gap ≥ 20 pts** → run line lean toward better starter's team
5. **Both SPs < 45** → OVER lean (expect bullpen games)
6. **Closing Line Value** tracked to verify edge is real vs. lucky

## Environment Variables

Copy `.env.example` to `.env` and fill in:
- `ODDS_API_KEY` — from [The Odds API](https://the-odds-api.com/)
- `TELEGRAM_BOT_TOKEN` — for automated alerts
- `TELEGRAM_CHAT_ID` — your Telegram user ID

## Methodology

Built by systematically studying 11 books on sports betting, statistics, and market theory. Each book contributed concrete, testable rules to the model. Rules are backtested before being added to production.

Key sources: *Sharp Sports Betting*, *Mathletics*, *The Signal and the Noise*, *Trading Bases*, *The Perfect Bet*, and others.

---

*Built by Nolan Price · The Hoover Home Team · 2026*

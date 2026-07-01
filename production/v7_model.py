#!/usr/bin/env python3
"""
V7 — THE QUALITY FILTER
=========================
Insight: V3's run lines were profitable because totals COMPETED for slots,
forcing only the strongest RL signals through. 

Strategy: Generate ALL signals (RL + totals + ML), rank them, pick best 3/day,
but ONLY EXECUTE the run line bets. The other types serve as a quality gate.

If a run line signal isn't strong enough to beat out totals/ML for a top-3 slot,
it's not worth betting.

V3 stats: 384 RL bets, 1.4/day, 65.4% win, +5.5% ROI
Target: replicate that selectivity
"""

import json, os, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from data.signal_generators import generate_signals
from data.backtest_engine import american_to_decimal, get_odds_for_signal, determine_bet_result

def load_games():
    with open(os.path.join(os.path.dirname(__file__), "merged_games.json")) as f:
        return json.load(f)

def get_monthly_windows(games, min_months=12):
    months = sorted(set(g["date"][:7] for g in games))
    return [(months[i]+"-01", months[i]) for i in range(min_months, len(months))]

def kelly_stake(edge, decimal_odds, bankroll, kelly_frac=0.25, max_pct=0.03, min_bet=10.0):
    b = decimal_odds - 1.0
    if b <= 0: return 0.0
    p = min(0.95, max(0.05, 1.0/decimal_odds + edge))
    kf = (b * p - (1-p)) / b
    if kf <= 0: return 0.0
    stake = bankroll * min(kf * kelly_frac, max_pct)
    if stake < min_bet:
        return min_bet if bankroll >= min_bet * 3 else 0.0
    return round(stake, 2)

def run_v7():
    print("=" * 70)
    print("V7 — QUALITY FILTER (V3 RECREATION + 2025)")
    print("All signal types compete. Only run lines execute.")
    print("=" * 70)
    
    games = load_games()
    games_by_id = {g["game_id"]: g for g in games}
    windows = get_monthly_windows(games, 12)
    
    print(f"\nGames: {len(games)} | Windows: {len(windows)}")
    print(f"Signal types for ranking: runline + total + moneyline")
    print(f"Execute: RUN LINES ONLY")
    print(f"Filters: conf≥0.65, edge≥0.03, 3 signals/day max")
    print(f"Sizing: 25% Kelly, 3% max, $1K/season\n")
    
    season_results = {}
    current_season = None
    bankroll = 1000.0
    all_bets = []
    total_signals_generated = 0
    total_rl_qualified = 0
    
    for cutoff_date, test_month in windows:
        season = int(test_month[:4])
        
        if season != current_season:
            if current_season and current_season in season_results:
                s = season_results[current_season]
                w, l = int(s["wins"]), int(s["losses"])
                wr = w/(w+l)*100 if (w+l) else 0
                profit = bankroll - 1000
                roi = s["pnl"]/s["staked"]*100 if s["staked"] else 0
                icon = "🟢" if profit > 0 else "🔴"
                print(f"\n  {icon} SEASON {current_season}: {int(s['bets'])} bets | {wr:.1f}% win | "
                      f"${profit:+,.2f} profit | {roi:+.1f}% ROI")
            bankroll = 1000.0
            current_season = season
            season_results[season] = defaultdict(float)
            print(f"\n{'─'*60}")
            print(f"  SEASON {season}")
            print(f"{'─'*60}")
        
        end_of_month = test_month + "-32"
        relevant = [g for g in games if g["date"] < end_of_month]
        
        print(f"  {test_month}:", end=" ", flush=True)
        
        signals = generate_signals(relevant, cutoff_date)
        
        # ALL types compete — but minimum quality bar
        quality = [s for s in signals
                   if s["confidence"] >= 0.65
                   and s["edge_estimate"] >= 0.03
                   and s["game_id"] in games_by_id
                   and s["date"][:7] == test_month]
        
        total_signals_generated += len(quality)
        
        # Score ALL signals equally
        for s in quality:
            s["_score"] = abs(s["edge_estimate"]) * s["confidence"]
        
        # Best 3 per day across ALL types
        by_date = defaultdict(list)
        for s in quality:
            by_date[s["date"]].append(s)
        
        top3_per_day = []
        for d in sorted(by_date.keys()):
            day_sigs = sorted(by_date[d], key=lambda x: x["_score"], reverse=True)
            seen = set()
            count = 0
            for s in day_sigs:
                if count >= 3: break
                if s["game_id"] in seen: continue
                seen.add(s["game_id"])
                top3_per_day.append(s)
                count += 1
        
        # NOW: only execute run line bets from the top 3
        rl_from_top3 = [s for s in top3_per_day if s["bet_type"] == "runline"]
        total_rl_qualified += len(rl_from_top3)
        
        mw = ml = 0
        mpnl = 0.0
        
        for sig in rl_from_top3:
            game = games_by_id[sig["game_id"]]
            odds_am = get_odds_for_signal(game, sig)
            if odds_am is None: continue
            dec = american_to_decimal(odds_am)
            if dec <= 1.0: continue
            
            stake = kelly_stake(sig["edge_estimate"], dec, bankroll)
            if stake <= 0: continue
            
            result = determine_bet_result(game, sig)
            if result == "win":
                pnl = stake * (dec - 1)
                mw += 1
            elif result == "loss":
                pnl = -stake
                ml += 1
            else:
                pnl = 0.0
            
            bankroll += pnl
            mpnl += pnl
            
            sr = season_results[season]
            sr["bets"] += 1
            sr["staked"] += stake
            sr["pnl"] += pnl
            if result == "win": sr["wins"] += 1
            elif result == "loss": sr["losses"] += 1
            
            all_bets.append({
                "date": sig["date"], "game_id": sig["game_id"],
                "home": game.get("home_team"), "away": game.get("away_team"),
                "direction": sig["direction"], "odds": odds_am,
                "edge": round(sig["edge_estimate"], 4),
                "confidence": round(sig["confidence"], 3),
                "stake": stake, "result": result,
                "pnl": round(pnl, 2), "bankroll": round(bankroll, 2),
            })
        
        total = mw + ml
        wr = mw/(mw+ml)*100 if (mw+ml) else 0
        icon = "🟢" if mpnl > 0 else "🔴" if mpnl < 0 else "⚪"
        print(f"{icon} {total:2d} bets | W:{mw:2d} L:{ml:2d} | {wr:4.0f}% | ${mpnl:+8.2f} | Bank: ${bankroll:,.2f}")
    
    # Final season
    if current_season in season_results:
        s = season_results[current_season]
        w, l = int(s["wins"]), int(s["losses"])
        wr = w/(w+l)*100 if (w+l) else 0
        profit = bankroll - 1000
        roi = s["pnl"]/s["staked"]*100 if s["staked"] else 0
        icon = "🟢" if profit > 0 else "🔴"
        print(f"\n  {icon} SEASON {current_season}: {int(s['bets'])} bets | {wr:.1f}% win | "
              f"${profit:+,.2f} profit | {roi:+.1f}% ROI")
    
    # ===== FINAL =====
    print(f"\n{'='*70}")
    print(f"V7 FINAL — QUALITY-FILTERED RUN LINES")
    print(f"{'='*70}")
    print(f"{'Season':>6s}  {'Bets':>5s}  {'W':>4s}  {'L':>4s}  {'Win%':>6s}  {'Profit':>10s}  {'ROI':>7s}")
    print(f"{'─'*55}")
    
    grand = defaultdict(float)
    profitable = 0
    n_seasons = 0
    
    for season in sorted(season_results.keys()):
        s = season_results[season]
        bets = int(s["bets"])
        if bets == 0: continue
        n_seasons += 1
        w, l = int(s["wins"]), int(s["losses"])
        wr = w/(w+l)*100 if (w+l) else 0
        roi = s["pnl"]/s["staked"]*100 if s["staked"] else 0
        icon = "🟢" if s["pnl"] > 0 else "🔴"
        if s["pnl"] > 0: profitable += 1
        print(f"  {season} {icon}  {bets:5d}  {w:4d}  {l:4d}  {wr:5.1f}%  ${s['pnl']:+9.2f}  {roi:+6.1f}%")
        for k in ["bets","wins","losses","pnl","staked"]:
            grand[k] += s[k]
    
    gwr = grand["wins"]/(grand["wins"]+grand["losses"])*100 if (grand["wins"]+grand["losses"]) else 0
    groi = grand["pnl"]/grand["staked"]*100 if grand["staked"] else 0
    avg_bpd = int(grand["bets"]) / len(set(b["date"] for b in all_bets)) if all_bets else 0
    
    print(f"{'─'*55}")
    print(f"  TOTAL    {int(grand['bets']):5d}  {int(grand['wins']):4d}  {int(grand['losses']):4d}  "
          f"{gwr:5.1f}%  ${grand['pnl']:+9.2f}  {groi:+6.1f}%")
    print(f"\n  Profitable seasons: {profitable}/{n_seasons}")
    print(f"  Avg bets/day: {avg_bpd:.1f}")
    print(f"  Selectivity: {int(grand['bets'])} RL executed from {total_signals_generated} total signals ({int(grand['bets'])/total_signals_generated*100:.1f}%)")
    print(f"  Capital deployed: ${n_seasons * 1000:,}")
    print(f"  Total profit: ${grand['pnl']:+,.2f}")
    
    # Save
    output = {"version": "V7", "bet_log": all_bets,
              "season_stats": {str(k): dict(v) for k, v in season_results.items()},
              "summary": {"bets": int(grand["bets"]), "wins": int(grand["wins"]),
                         "losses": int(grand["losses"]), "win_rate": round(gwr,2),
                         "pnl": round(grand["pnl"],2), "roi": round(groi,2),
                         "profitable_seasons": profitable, "avg_bpd": round(avg_bpd,1)}}
    with open(os.path.join(os.path.dirname(__file__), "backtest_v7_results.json"), "w") as f:
        json.dump(output, f, indent=2, default=str)
    print(f"\n💾 Saved to data/backtest_v7_results.json")

if __name__ == "__main__":
    run_v7()

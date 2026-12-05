"""50-day average line for the forex paper bot. Replays the whole strategy every run (deterministic). Paper only.
Data: ECB euro reference rates (one daily fix), converted to EURUSD, GBPUSD, USDJPY. History comes from
sma50_seed.csv (older ECB rows, seeded once) merged with ecb_rates.csv (rows added daily); ecb_rates.csv wins
on any date in both.
Strategy: separate $10,000 paper account split equally across the three pairs ($3,333.33 each, no leverage).
Each pair is held long while its daily close is above its 50-day simple moving average (the last 50 closes,
today's included) and sits in cash while the close is at or below it. Switches happen at that day's close.
Spread cost per switch in or out: EURUSD 0.5 pip, GBPUSD 0.75, USDJPY 0.75 (half the round-trip costs used by
the breakout line). Buy and hold is tracked alongside: the same three $3,333.33 sleeves held long from START.
Trades on data dates after START; earlier rows are indicator history.
Usage: python3 sma50.py -> prints JSON summary; writes sma50_state.json"""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
START = "2026-12-03"; EQ0 = 10000.0; N = 50
PAIRS = ["EURUSD", "GBPUSD", "USDJPY"]
HALF_SPREAD = {"EURUSD": 0.00005, "GBPUSD": 0.000075, "USDJPY": 0.0075}
P = lambda f: os.path.join(HERE, f)

def load():
    by_date = {}
    for f in ("sma50_seed.csv", "ecb_rates.csv"):  # later file wins
        if os.path.exists(P(f)):
            for r in csv.DictReader(open(P(f))):
                if r.get("Date"): by_date[r["Date"]] = r
    return [by_date[d] for d in sorted(by_date)]

def prices(rows):
    return {"EURUSD": [float(r["USD"]) for r in rows],
            "GBPUSD": [float(r["USD"]) / float(r["GBP"]) for r in rows],
            "USDJPY": [float(r["JPY"]) / float(r["USD"]) for r in rows]}

def usd(pair, pnl_quote, price):
    return pnl_quote / price if pair == "USDJPY" else pnl_quote

def run(rows, start=START):
    dates = [r["Date"] for r in rows]; px = prices(rows)
    sleeve = EQ0 / len(PAIRS)
    cash = {p: sleeve for p in PAIRS}; pos = {}; trades = []; curve = []; bh_units = {}; bh_curve = []
    for i, d in enumerate(dates):
        if i < N - 1 or d <= start: continue
        for pair in PAIRS:
            c = px[pair][i]; sma = sum(px[pair][i - N + 1:i + 1]) / N
            o = pos.get(pair)
            if o and c <= sma:  # exit to cash
                pnl = usd(pair, (c - o["entry"]) * o["units"] - HALF_SPREAD[pair] * o["units"], c)
                cash[pair] += pnl
                trades.append({**o, "pair": pair, "exit_date": d, "exit": round(c, 5), "pnl": round(pnl, 2)})
                del pos[pair]
            elif not o and c > sma:  # buy with the sleeve's cash, paying half the spread on entry
                units = cash[pair] if pair == "USDJPY" else cash[pair] / c  # USD units for USDJPY, base units otherwise
                cash[pair] -= usd(pair, HALF_SPREAD[pair] * units, c)
                pos[pair] = {"entry_date": d, "entry": round(c, 5), "units": round(units, 2)}
            if pair not in bh_units:
                bh_units[pair] = {"entry": c, "units": sleeve / c if pair != "USDJPY" else sleeve}
        eq = sum(cash[p] + (usd(p, (px[p][i] - pos[p]["entry"]) * pos[p]["units"], px[p][i]) if p in pos else 0) for p in PAIRS)
        bh = sum(sleeve + usd(p, (px[p][i] - b["entry"]) * b["units"], px[p][i]) for p, b in bh_units.items())
        curve.append((d, round(eq, 2))); bh_curve.append((d, round(bh, 2)))
    return dates, px, cash, pos, trades, curve, bh_curve

def dd(curve):
    peak, m = EQ0, 0.0
    for _, v in curve: peak = max(peak, v); m = max(m, (peak - v) / peak)
    return round(m * 100, 2)

def main():
    rows = load(); dates, px, cash, pos, trades, curve, bh_curve = run(rows)
    last = curve[-1][1] if curve else EQ0; bh = bh_curve[-1][1] if bh_curve else EQ0
    ind = {}
    for p in PAIRS:
        v = px[p]; sma = sum(v[-N:]) / N if len(v) >= N else None
        ind[p] = {"close": round(v[-1], 5), "sma50": round(sma, 5) if sma else None,
                  "close_vs_sma50": None if sma is None else ("above" if v[-1] > sma else "below"),
                  "gap_pct": None if sma is None else round((v[-1] / sma - 1) * 100, 3)}
    out = {"strategy": "50-day average: hold each pair long while close > 50-day SMA, else cash; vs buy and hold",
           "start_after": START, "last_data_date": dates[-1], "days_of_history": len(dates),
           "history_ok": len(dates) >= N, "equity": last, "return_pct": round((last / EQ0 - 1) * 100, 2) + 0.0,
           "max_drawdown_pct": dd(curve), "buy_hold_equity": bh, "buy_hold_return_pct": round((bh / EQ0 - 1) * 100, 2) + 0.0,
           "buy_hold_max_drawdown_pct": dd(bh_curve), "closed_trades": len(trades),
           "holding": {p: {**o, "last": round(px[p][-1], 5)} for p, o in pos.items()},
           "in_cash": [p for p in PAIRS if p not in pos], "trades": trades, "indicators": ind}
    json.dump(out, open(P("sma50_state.json"), "w"), indent=1); print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()

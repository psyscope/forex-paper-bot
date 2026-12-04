"""EMA trend line for the forex paper bot. Replays the whole strategy every run (deterministic). Paper only.
Data: ECB euro reference rates (one daily fix), converted to EURUSD, GBPUSD, USDJPY. History comes from
ema_history.csv (ECB full history, seeded once) merged with ecb_rates.csv (rows added daily); ecb_rates.csv
wins on any date in both.
Strategy, per pair, on daily closes:
- Entry: 20-day EMA crosses above the 50-day EMA -> buy; crosses below -> sell.
- Filter: buy only if close > 200-day EMA, sell only if close < 200-day EMA.
  Skip a buy when RSI(14) > 70 and a sell when RSI(14) < 30. A skipped cross is not taken later.
- Stop: 2x recent daily volatility (mean absolute daily move over 20 days) from entry; it trails behind the
  best close since entry by the same distance and never moves back.
- Exit: stop hit on a close, or the opposite EMA cross.
- Size: 1% of equity at risk per trade. Spread cost per round trip: EURUSD 1.0 pip, GBPUSD 1.5, USDJPY 1.5.
Separate $10,000 paper account. Trades only on data dates after START; earlier rows are indicator history.
Usage: python3 ema.py -> prints JSON summary; writes ema_state.json"""
import csv, json, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
START = "2026-12-02"; EQ0 = 10000.0; RISK = 0.01
FAST, SLOW, TREND, RSI_N, VOL_N, STOP_K = 20, 50, 200, 14, 20, 2.0
SPREAD = {"EURUSD": 0.00010, "GBPUSD": 0.00015, "USDJPY": 0.015}
P = lambda f: os.path.join(HERE, f)

def load():
    by_date = {}
    for f in ("ema_history.csv", "ecb_rates.csv"):  # later file wins
        if os.path.exists(P(f)):
            for r in csv.DictReader(open(P(f))):
                if r.get("Date"): by_date[r["Date"]] = r
    return [by_date[d] for d in sorted(by_date)]

def ema(xs, n):
    k, out, e = 2 / (n + 1), [], None
    for x in xs:
        e = x if e is None else e + k * (x - e)
        out.append(e)
    return out

def rsi(xs, n=RSI_N):  # Wilder's RSI; None until n changes exist
    out, ag, al = [None] * len(xs), None, None
    for i in range(1, len(xs)):
        ch = xs[i] - xs[i - 1]; g, l = max(ch, 0.0), max(-ch, 0.0)
        if i < n: continue
        if ag is None:
            ch_s = [xs[k] - xs[k - 1] for k in range(1, n + 1)]
            ag = sum(max(c, 0) for c in ch_s) / n; al = sum(max(-c, 0) for c in ch_s) / n
        else:
            ag = (ag * (n - 1) + g) / n; al = (al * (n - 1) + l) / n
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out

def usd(pair, pnl_quote, price):
    return pnl_quote / price if pair == "USDJPY" else pnl_quote

def run(rows, start=START):
    dates = [r["Date"] for r in rows]
    px = {"EURUSD": [float(r["USD"]) for r in rows],
          "GBPUSD": [float(r["USD"]) / float(r["GBP"]) for r in rows],
          "USDJPY": [float(r["JPY"]) / float(r["USD"]) for r in rows]}
    ind = {p: (ema(v, FAST), ema(v, SLOW), ema(v, TREND), rsi(v)) for p, v in px.items()}
    warm = 3 * TREND  # rows needed before the 200-day EMA counts as valid
    eq = EQ0; pos = {}; trades = []; skipped = []; curve = []
    for i, d in enumerate(dates):
        for pair, p in px.items():
            if i < max(warm, VOL_N + 1): continue
            c = p[i]; f, s, t, r = (x[i] for x in ind[pair]); fp, sp = ind[pair][0][i - 1], ind[pair][1][i - 1]
            cross = 1 if (f > s and fp <= sp) else -1 if (f < s and fp >= sp) else 0
            o = pos.get(pair)
            if o:
                sd = o["side"]; reason = None
                if (sd == 1 and c <= o["stop"]) or (sd == -1 and c >= o["stop"]): reason = "stop"
                elif cross == -sd: reason = "opposite cross"
                if reason:
                    pnl = usd(pair, (c - o["entry"]) * sd * o["units"] - SPREAD[pair] * o["units"], c)
                    eq += pnl
                    trades.append({**{k: v for k, v in o.items() if k != "dist"}, "pair": pair, "exit_date": d,
                                   "exit": round(c, 5), "pnl": round(pnl, 2), "reason": reason})
                    del pos[pair]
                else:  # trail the stop behind the best close, never loosen it
                    o["stop"] = round(max(o["stop"], c - o["dist"]) if sd == 1 else min(o["stop"], c + o["dist"]), 5)
            if d > start and pair not in pos and cross:
                why = None
                if cross == 1 and c <= t: why = "below 200-day EMA"
                elif cross == -1 and c >= t: why = "above 200-day EMA"
                elif cross == 1 and r is not None and r > 70: why = "RSI above 70"
                elif cross == -1 and r is not None and r < 30: why = "RSI below 30"
                if why:
                    skipped.append({"pair": pair, "date": d, "side": cross, "why": why}); continue
                vol = st.mean(abs(p[k] - p[k - 1]) for k in range(i - VOL_N + 1, i + 1)); dist = STOP_K * vol
                risk_q = eq * RISK * (c if pair == "USDJPY" else 1)
                pos[pair] = {"side": cross, "entry_date": d, "entry": round(c, 5), "units": round(risk_q / dist),
                             "stop": round(c - cross * dist, 5), "dist": dist}
        if d > start:
            op = sum(usd(pr, (px[pr][i] - o["entry"]) * o["side"] * o["units"] - SPREAD[pr] * o["units"], px[pr][i])
                     for pr, o in pos.items())
            curve.append((d, round(eq + op, 2)))
    return dates, px, ind, eq, pos, trades, skipped, curve, len(dates) >= warm

def main():
    rows = load()
    dates, px, ind, eq, pos, trades, skipped, curve, ready = run(rows)
    last = curve[-1][1] if curve else EQ0
    peak, mdd = EQ0, 0.0
    for _, v in curve: peak = max(peak, v); mdd = max(mdd, (peak - v) / peak)
    wins = [t for t in trades if t["pnl"] > 0]
    indicators = {}
    for pair, (f, s, t, r) in ind.items():
        indicators[pair] = {"close": round(px[pair][-1], 5), "ema20": round(f[-1], 5), "ema50": round(s[-1], 5),
                            "ema200": round(t[-1], 5), "rsi14": round(r[-1], 1) if r[-1] is not None else None,
                            "ema20_vs_50": "above" if f[-1] > s[-1] else "below",
                            "gap_20_50_pct": round((f[-1] / s[-1] - 1) * 100, 3),
                            "close_vs_200": "above" if px[pair][-1] > t[-1] else "below"}
    out = {"strategy": "EMA trend: 20/50 EMA cross, 200 EMA trend filter, RSI(14) 70/30 skip, 2x vol trailing stop",
           "start_after": START, "last_data_date": dates[-1], "days_of_history": len(dates),
           "history_ok": ready, "equity": last, "return_pct": round((last / EQ0 - 1) * 100, 2),
           "realized_equity": round(eq, 2), "closed_trades": len(trades),
           "win_rate_pct": round(100 * len(wins) / len(trades), 1) if trades else None,
           "max_drawdown_pct": round(mdd * 100, 2),
           "open_positions": {k: {**{x: y for x, y in v.items() if x != "dist"}, "last": round(px[k][-1], 5)}
                              for k, v in pos.items()},
           "trades": trades, "skipped_crosses": skipped, "indicators": indicators}
    json.dump(out, open(P("ema_state.json"), "w"), indent=1); print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()

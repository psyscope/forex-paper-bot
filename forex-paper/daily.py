"""Daily paper run for the forex paper bot (run by GitHub Actions on weekdays). Paper only: no broker, no orders.
1. Fetch the ECB 90-day euro reference rates XML directly.
2. Sanity-check the values and add only dates newer than the newest row already in ecb_rates.csv / g10_rates.csv
   (existing rows are never changed).
3. Run sim.py (breakout line) and carry.py (carry line), then ema.py (EMA trend line) and sma50.py (50-day
   average line); a failure in either of those is noted and never stops the other lines.
4. Add one row to the table in log.md and update status.json (consecutive data failures).
Test window: runs 2026-11-23 to 2026-12-18; outside it, exits without changes unless FORCE_RUN=1.
policy_rates.csv is not refreshed here (no reliable free source a script can check); it is kept as set and edited by hand."""
import csv, datetime as dt, json, os, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist-90d.xml"
G10 = ["USD", "JPY", "GBP", "CHF", "AUD", "NZD", "CAD", "SEK", "NOK"]
RANGES = {"USD": (0.9, 1.4), "JPY": (120, 230), "GBP": (0.7, 1.0), "CHF": (0.8, 1.1), "AUD": (1.3, 2.0),
          "NZD": (1.5, 2.3), "CAD": (1.3, 1.8), "SEK": (9, 13.5), "NOK": (9, 13.5)}
FIRST, LAST = "2026-11-23", "2026-12-18"
P = lambda f: os.path.join(HERE, f)

def read_rows(f):
    with open(P(f)) as fh: r = csv.reader(fh); head = next(r); return head, [row for row in r if row]

def write_rows(f, head, rows):
    with open(P(f), "w", newline="") as fh: w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)

def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "forex-paper-bot (paper trading simulation)"})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=60).read())
    out = {}
    for c in root.iter():
        if c.tag.endswith("Cube") and "time" in c.attrib:
            out[c.attrib["time"]] = {k.attrib["currency"]: k.attrib["rate"] for k in c if "currency" in k.attrib}
    return out

def main():
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    if not (FIRST <= today <= LAST) and os.environ.get("FORCE_RUN") != "1":
        print(f"{today} is outside the test window {FIRST}..{LAST}; nothing to do."); return
    status = json.load(open(P("status.json"))) if os.path.exists(P("status.json")) else {"consecutive_failures": 0}
    prev = json.load(open(P("state.json"))); prev_c = json.load(open(P("carry_state.json")))
    note, added = [], []
    try:
        data = fetch()
        eh, er = read_rows("ecb_rates.csv"); gh, gr = read_rows("g10_rates.csv")
        last_e, last_g = max(r[0] for r in er), max(r[0] for r in gr)
        good = {}
        for d, rates in data.items():
            if all(c in rates and RANGES[c][0] <= float(rates[c]) <= RANGES[c][1] for c in G10): good[d] = rates
            elif d > last_e: note.append(f"skipped {d}: missing or out-of-range rate")
        if not good: raise ValueError("no valid rows in ECB file")
        new_e = sorted((d for d in good if d > last_e), reverse=True)
        new_g = sorted((d for d in good if d > last_g), reverse=True)
        write_rows("ecb_rates.csv", eh, [[d] + [good[d][c] for c in eh[1:]] for d in new_e] + er)
        write_rows("g10_rates.csv", gh, [[d] + [good[d][c] for c in gh[1:]] for d in new_g] + gr)
        added = new_e
        status["consecutive_failures"] = 0
        if not added: note.append("no new data")
    except Exception as e:  # keep the run going on old data, but count the failure
        status["consecutive_failures"] += 1
        note.append(f"data problem: {type(e).__name__}: {e}"[:160])
    status["last_run"] = today
    for s in ("sim.py", "carry.py"):
        subprocess.run([sys.executable, "-I", P(s)], check=True, stdout=subprocess.DEVNULL)
    prev_e = json.load(open(P("ema_state.json"))) if os.path.exists(P("ema_state.json")) else {"trades": [], "open_positions": {}}
    try:
        subprocess.run([sys.executable, "-I", P("ema.py")], check=True, stdout=subprocess.DEVNULL)
        es = json.load(open(P("ema_state.json")))
        for t in es["trades"][len(prev_e["trades"]):]:
            note.append(f"EMA exit {t['pair']} {'long' if t['side'] == 1 else 'short'} ({t['reason']}) P&L {t['pnl']:+.2f}")
        for pair, o in es["open_positions"].items():
            if pair not in prev_e["open_positions"] or prev_e["open_positions"][pair]["entry_date"] != o["entry_date"]:
                note.append(f"EMA new {pair} {'long' if o['side'] == 1 else 'short'} at {o['entry']} ({o['entry_date']})")
        status["ema_trend"] = {"file": "ema_state.json", "last_data_date": es["last_data_date"], "equity": es["equity"],
                               "return_pct": es["return_pct"], "max_drawdown_pct": es["max_drawdown_pct"],
                               "closed_trades": es["closed_trades"], "history_ok": es["history_ok"],
                               "open_positions": {p: {"side": "long" if o["side"] == 1 else "short", "entry": o["entry"],
                                                      "entry_date": o["entry_date"], "stop": o["stop"]}
                                                  for p, o in es["open_positions"].items()},
                               "ema20_vs_50": {p: v["ema20_vs_50"] for p, v in es["indicators"].items()}}
    except Exception as e:
        note.append(f"EMA line error: {type(e).__name__}"[:80])
    prev_s = json.load(open(P("sma50_state.json"))) if os.path.exists(P("sma50_state.json")) else {"trades": [], "holding": {}}
    try:
        subprocess.run([sys.executable, "-I", P("sma50.py")], check=True, stdout=subprocess.DEVNULL)
        ss = json.load(open(P("sma50_state.json")))
        for t in ss["trades"][len(prev_s["trades"]):]:
            note.append(f"50-day exit {t['pair']} P&L {t['pnl']:+.2f}")
        for pair, o in ss["holding"].items():
            if pair not in prev_s["holding"] or prev_s["holding"][pair]["entry_date"] != o["entry_date"]:
                note.append(f"50-day buy {pair} at {o['entry']} ({o['entry_date']})")
        status["sma50"] = {"file": "sma50_state.json", "last_data_date": ss["last_data_date"], "equity": ss["equity"],
                           "return_pct": ss["return_pct"], "max_drawdown_pct": ss["max_drawdown_pct"],
                           "buy_hold_equity": ss["buy_hold_equity"], "buy_hold_return_pct": ss["buy_hold_return_pct"],
                           "closed_trades": ss["closed_trades"], "history_ok": ss["history_ok"],
                           "holding": sorted(ss["holding"]), "in_cash": ss["in_cash"]}
    except Exception as e:
        note.append(f"50-day line error: {type(e).__name__}"[:80])
    st, cs = json.load(open(P("state.json"))), json.load(open(P("carry_state.json")))
    for t in st["trades"][len(prev["trades"]):]:
        note.append(f"exit {t['pair']} {'long' if t['side'] == 1 else 'short'} ({t['reason']}) P&L {t['pnl']:+.2f}")
    for pair, o in st["open_positions"].items():
        if pair not in prev["open_positions"] or prev["open_positions"][pair]["entry_date"] != o["entry_date"]:
            note.append(f"new {pair} {'long' if o['side'] == 1 else 'short'} at {o['entry']} ({o['entry_date']})")
    for r in cs["rebalances"][len(prev_c["rebalances"]):]:
        note.append(f"carry rebalance {r['date']}: {r['to'][0]}/{r['to'][1]}")
    if added: note.insert(0, f"added {', '.join(sorted(added))}")
    if os.environ.get("FORCE_RUN") == "1": note.insert(0, "manual run")
    if today >= LAST: note.append("FINAL RUN")
    opens = "; ".join(f"{p} {'long' if o['side'] == 1 else 'short'} {o['entry']}" for p, o in st["open_positions"].items()) or "none"
    row = (f"| {today} | {st['last_data_date']} | {st['equity']:.2f} | {st['return_pct']:+.2f}% | {cs['equity']:.2f} | "
           f"{cs['return_pct']:+.2f}% | {opens} | {st['closed_trades']} | {'; '.join(note) or '-'} |")
    with open(P("log.md"), "a") as fh: fh.write(row + "\n")
    json.dump(status, open(P("status.json"), "w"), indent=1)
    print(row)

if __name__ == "__main__":
    main()

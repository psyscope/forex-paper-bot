# Forex paper bot

**Paper-trading simulation only.** No broker, no real or demo orders, no money at risk.

A 4-week test (2026-11-23 to 2026-12-18) of simple forex strategies (an EMA trend line and a 50-day average line join in December). A GitHub Action (`.github/workflows/daily.yml`) runs `forex-paper/daily.py` each weekday at 06:07 UTC; a Claude routine reads the results and posts a scorecard on Fridays.

- **Breakout line** (`forex-paper/sim.py`): 20-day close breakout on EURUSD, GBPUSD and USDJPY, 1% risk per trade, $10,000 paper account. Reads `ecb_rates.csv`, writes `state.json`.
- **EMA trend line** (`forex-paper/ema.py`): 20/50-day EMA cross on EURUSD, GBPUSD and USDJPY, traded only in the direction of the 200-day EMA, skipping buys with RSI(14) above 70 and sells below 30; 2x volatility trailing stop, exit on the opposite cross; 1% risk, separate $10,000 paper account, trades on data after 2026-12-02. Reads `ema_history.csv` (ECB history since 1999, seeded once) plus `ecb_rates.csv`, writes `ema_state.json`; `status.json` carries a summary under `ema_trend`.
- **50-day average line** (`forex-paper/sma50.py`): separate $10,000 paper account split across EURUSD, GBPUSD and USDJPY; each pair is held long while its daily close is above its 50-day simple moving average and sits in cash otherwise, tracked against buy and hold of the same three. Reads `sma50_seed.csv` (older ECB rows) plus `ecb_rates.csv`, writes `sma50_state.json`; `status.json` carries a summary under `sma50`.
- **Carry line** (`forex-paper/carry.py`): long the highest-rate G10 currency against the lowest, monthly rebalance, separate $10,000 paper account. Reads `g10_rates.csv` and `policy_rates.csv`, writes `carry_state.json`.

Prices are ECB euro reference rates (one daily fix), fetched from the ECB's 90-day XML and added by each run (existing rows are never changed). `forex-paper/log.md` holds one row per run; `forex-paper/status.json` counts consecutive data failures. `policy_rates.csv` is edited by hand.

Run locally:

```
python3 -I forex-paper/sim.py
python3 -I forex-paper/carry.py
python3 -I forex-paper/ema.py
python3 -I forex-paper/sma50.py
```

Both scripts replay everything from the CSVs each time, so results are deterministic. Strategy details are in each script's docstring.

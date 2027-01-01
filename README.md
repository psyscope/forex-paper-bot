# Forex paper bot

**Paper-trading simulation only.** No broker, no real or demo orders, no money at risk.

An open-ended paper test of simple forex strategies, running since 2026-11-23 (the first 4-week review ended 2026-12-18; runs continue with no end date; a 50-day average line joins from 2026-12-04 data). A GitHub Action (`.github/workflows/daily.yml`) runs `forex-paper/daily.py` each weekday at 06:07 UTC; a Claude routine reads the results and posts a scorecard on Fridays.

- **Breakout line** (`forex-paper/sim.py`): 20-day close breakout on EURUSD, GBPUSD and USDJPY, 1% risk per trade, $10,000 paper account. From the 2026-12-31 close, once a trade's best close is twice its starting risk in profit, its stop trails one starting risk behind that best close and only moves in the trade's favour (`TRAIL_FROM`, `TRAIL_TRIGGER` and `TRAIL_DISTANCE` at the top of the script; earlier days are unchanged). Reads `ecb_rates.csv`, writes `state.json`, where a moved stop keeps the original in `start_stop`.
- **50-day average line** (`forex-paper/sma50.py`): separate $10,000 paper account split across EURUSD, GBPUSD and USDJPY; each pair is held long while its daily close is above its 50-day simple moving average and sits in cash otherwise, tracked against buy and hold of the same three. Reads `sma50_seed.csv` (older ECB rows) plus `ecb_rates.csv`, writes `sma50_state.json`; `status.json` carries a summary under `sma50`.
- **Carry line** (`forex-paper/carry.py`): long the highest-rate G10 currency against the lowest, monthly rebalance, separate $10,000 paper account. Reads `g10_rates.csv` and `policy_rates.csv`, writes `carry_state.json`.

Prices are ECB euro reference rates (one daily fix), fetched from the ECB's 90-day XML and added by each run (existing rows are never changed). `forex-paper/log.md` holds one row per run; `forex-paper/status.json` counts consecutive data failures. `policy_rates.csv` is edited by hand: it is a dated history, so after a G10 central bank decision add a new row with the date the new rate takes effect (`as_of`) and leave the old row in place. The carry line uses, for each day, the rate that was in force that day, so a rate change never rewrites past days.

Run locally:

```
python3 -I forex-paper/sim.py
python3 -I forex-paper/carry.py
python3 -I forex-paper/sma50.py
```

Both scripts replay everything from the CSVs each time, so results are deterministic. Strategy details are in each script's docstring.
